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
from contextlib import contextmanager, nullcontext

from claude_agent_sdk import ClaudeSDKError
from tailor import ReviewError
from tailor.cli import add_review_arguments
from tailor.memory import preflight
from tailor.project import Skill
from tailor.review import REQUEST

from petai.activity import TurnTrace, load_skill
from petai.history import Transcript, history, new_transcript
from petai.review import prepare
from petai.session import LOST, ReplyInfo, Session, chat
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


async def saved_reply(
    session: Session,
    log: Transcript,
    turn: int,
    prompt: str,
    stop: asyncio.Event,
    skill: Skill | None,
) -> None:
    chunks: list[str] = []

    def stream(text: str) -> None:
        display(text)
        chunks.append(text)

    log.user(turn, prompt)
    status = "failed"
    info = ReplyInfo(None, {})
    try:
        context = log.context if turn == log.last_turn + 1 else ""
        context = await asyncio.to_thread(preflight, prompt, "petai") + context
        info = await session.reply(
            prompt, stream, stop, context=context, skill=skill, trace=TurnTrace(log, turn)
        )
        status = "interrupted" if stop.is_set() else "completed"
    finally:
        # A credential can straddle any two deltas. Filter only after joining them.
        log.assistant(turn, "".join(chunks), status, info.model, info.usage)


async def interact(*, save: bool, resume: str | None, skill_name: str | None) -> None:
    skill = load_skill(skill_name) if skill_name is not None else None
    async with chat() as session:
        with new_transcript(resume) if save else nullcontext() as log:
            if log is not None:
                if resume is not None:
                    print(
                        "Resuming in a fresh session. Your next message will include completed turns.",
                        file=sys.stderr,
                    )
                print(f"Saving conversation {log.id}", file=sys.stderr)
            await read_prompts(session, log, skill)


async def read_prompts(session: Session, log: Transcript | None, skill: Skill | None) -> None:
    turn = log.last_turn if log is not None else 0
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
            turn += 1
            if log is None:
                await session.reply(prompt, display, stop, skill=skill)
            else:
                await saved_reply(session, log, turn, prompt, stop, skill)
            skill = None
        print("\n[interrupted]" if stop.is_set() else "")


async def send_review(packet: str) -> None:
    # Keep historical text separate from the new operator request. The packet
    # is exactly the offline preview, including any sensitive text.
    async with chat() as session:
        with interrupt_key() as stop:
            await session.reply(REQUEST, display, stop, context=packet)
        if stop.is_set():
            raise KeyboardInterrupt
        print()


def main() -> int:
    parser = argparse.ArgumentParser(prog="petai")
    commands = parser.add_subparsers(dest="command", required=True)
    talk = commands.add_parser("chat", help="Chat with Claude. Use /exit to quit.")
    mode = talk.add_mutually_exclusive_group()
    mode.add_argument(
        "--save", action="store_true", default=True, help="Save the chat in this project (default)."
    )
    mode.add_argument(
        "--temp",
        dest="save",
        action="store_false",
        help="Skip Petai history, Tailor context and automatic bookmarks for this chat.",
    )
    talk.add_argument("--resume", metavar="ID", help="Include saved turns with the next prompt.")
    talk.add_argument(
        "--skill", metavar="NAME", help="Send one project SKILL.md with the first prompt."
    )
    view = commands.add_parser("history", help="List saved IDs or read one transcript offline.")
    view.add_argument("id", nargs="?", help="Full conversation ID to print as JSON Lines.")
    review = commands.add_parser("review", help="Prepare an offline skill review from one chat.")
    add_review_arguments(review, "Transcript file, OpenCode JSON export or Petai history ID.")
    review.add_argument(
        "--send",
        action="store_true",
        help="Send the selected evidence to Claude without redaction and print its proposal.",
    )
    args = parser.parse_args()
    if args.command == "chat" and args.resume is not None and not args.save:
        parser.error("--resume writes to the original conversation. Remove --temp.")
    # SDK diagnostics may include raw provider payloads.
    logger = logging.getLogger("claude_agent_sdk")
    logger.addHandler(logging.NullHandler())
    logger.propagate = False
    try:
        if args.command == "review":
            packet = prepare(args.source, args.target, args.start, args.end, args.skill)
            if args.send:
                asyncio.run(send_review(packet))
            else:
                sys.stdout.write(packet)
        elif args.command == "history":
            for line in history(args.id):
                print(line)
        else:
            asyncio.run(interact(save=args.save, resume=args.resume, skill_name=args.skill))
    except KeyboardInterrupt:
        return 130
    except (ChatError, ReviewError) as exc:
        print(f"petai: {exc}", file=sys.stderr)
        return 1
    except TimeoutError:
        print("petai: Claude Code timed out. Session closed.", file=sys.stderr)
        return 1
    except ClaudeSDKError, OSError:
        print(f"petai: {LOST}", file=sys.stderr)
        return 1
    return 0
