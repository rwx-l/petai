"""Single-session terminal front end."""

import argparse
import asyncio
import logging
import os
import signal
import sys
import termios
import tty
from collections.abc import Generator
from contextlib import contextmanager

from claude_agent_sdk import ClaudeSDKError

from petai.session import LOST, chat
from petai.subscription import ChatError


@contextmanager
def interrupt_key() -> Generator[asyncio.Event]:
    loop = asyncio.get_running_loop()
    stop = asyncio.Event()
    previous = signal.getsignal(signal.SIGINT)
    loop.add_signal_handler(signal.SIGINT, stop.set)
    try:
        if not sys.stdin.isatty():
            yield stop
            return

        # The SDK child shares our foreground process group. Read Ctrl+C as
        # a key while streaming so the terminal doesn't also kill Claude Code.
        fd = sys.stdin.fileno()
        original = termios.tcgetattr(fd)
        mode = termios.tcgetattr(fd)
        tty.cfmakecbreak(mode)
        mode[6][termios.VINTR] = b"\0"

        def on_key() -> None:
            keys = os.read(fd, 1024)
            if not keys or b"\x03" in keys:
                stop.set()
                loop.remove_reader(fd)

        loop.add_reader(fd, on_key)
        try:
            termios.tcsetattr(fd, termios.TCSANOW, mode)
            yield stop
        finally:
            loop.remove_reader(fd)
            termios.tcsetattr(fd, termios.TCSANOW, original)
    finally:
        loop.remove_signal_handler(signal.SIGINT)
        signal.signal(signal.SIGINT, previous)


def display(text: str) -> None:
    # A model reply must not be able to send control sequences to the terminal.
    print("".join(c for c in text if c.isprintable() or c in "\n\t"), end="", flush=True)


async def interact() -> None:
    async with chat() as session:
        while True:
            try:
                prompt = input("> ")
            except EOFError:
                return
            if prompt.strip() == "/exit":
                return
            if not prompt.strip():
                continue
            with interrupt_key() as stop:
                await session.reply(prompt, display, stop)
            print("\n[interrupted]" if stop.is_set() else "")


def main() -> int:
    parser = argparse.ArgumentParser(prog="petai")
    parser.add_argument("command", choices=["chat"], help="Chat with Claude. Use /exit to quit.")
    parser.parse_args()
    # SDK diagnostics may include raw provider payloads.
    logger = logging.getLogger("claude_agent_sdk")
    logger.addHandler(logging.NullHandler())
    logger.propagate = False
    try:
        asyncio.run(interact())
    except KeyboardInterrupt:
        return 130
    except ChatError as exc:
        print(f"petai: {exc}", file=sys.stderr)
        return 1
    except TimeoutError:
        print("petai: Claude Code timed out. Session closed.", file=sys.stderr)
        return 1
    except ClaudeSDKError, OSError:
        print(f"petai: {LOST}", file=sys.stderr)
        return 1
    return 0
