"""Terminal behaviour with the installed SDK and an isolated Claude Code double.

Setup: use pipes for short sessions and a controlling pseudo-terminal for Ctrl+C.
Not tested here: live Claude responses, a desktop host or a real account.
"""

import io
import os
import pty
import select
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from petai.cli import main


def run_cli(text: str, monkeypatch: pytest.MonkeyPatch) -> int:
    monkeypatch.setattr(sys, "argv", ["petai", "chat"])
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))
    return main()


@pytest.mark.parametrize("end", ["/exit\nignored\n", ""])
def test_exit(
    end: str, bundled: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The prompt exits cleanly on /exit or EOF and reaps only its own child.

    Why: orphaned runtimes waste resources, and broad cleanup harms other sessions.
    How: run an unrelated child alongside two turns and either exit path.
    Covers: prompts, empty input, exact stdout, termination and process ownership.
    Not covered: a signal during streaming.
    """
    with subprocess.Popen(
        [sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE
    ) as other:
        try:
            assert run_cli("one\n\ntwo\n" + end, monkeypatch) == 0
            assert capsys.readouterr() == ("> hello\n> > hello\n> ", "")
            assert other.poll() is None
            # A single child should have handled both turns and exited.
            (pid,) = Path("children").read_text().splitlines()
            with pytest.raises(ProcessLookupError):
                os.kill(int(pid), 0)
        finally:
            other.communicate(timeout=5)


@pytest.mark.parametrize("scenario", ["dropped", "incomplete", "control-error"])
def test_disconnect(
    scenario: str,
    bundled: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Connection failures are visible without disclosing provider diagnostics.

    Why: the CLI or a control response can include confidential output.
    How: end the stream early, fail the process or reject initialization.
    Covers: nonzero exit, sanitized error and no retry.
    Not covered: a real network timeout.
    """
    monkeypatch.setenv("SCENARIO", scenario)
    assert run_cli("one\ntwo\n", monkeypatch) == 1
    out, err = capsys.readouterr()
    assert "private diagnostic" not in out + err
    assert "Claude Code" in err
    prompts = Path("prompts")
    if scenario == "control-error":
        assert prompts.exists() is False
    else:
        assert prompts.read_text() == "one\n"


def read_until(fd: int, marker: bytes) -> bytes:
    data = b""
    while marker not in data:
        if not select.select([fd], [], [], 10)[0]:
            pytest.fail(f"Terminal timed out waiting for {marker!r}, got {data!r}")
        data += os.read(fd, 4096)
    return data


def test_terminal_interrupt(bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A terminal Ctrl+C interrupts the reply without killing the SDK child.

    Why: terminals normally send SIGINT to every foreground process.
    How: give the installed CLI a controlling PTY and interrupt a stalled response.
    Covers: visible streaming before completion, interrupt, follow-up and EOF.
    Not covered: a live Claude account or a terminal emulator's key bindings.
    """
    monkeypatch.setenv("SCENARIO", "interrupt")
    cli = shutil.which("petai")
    assert cli is not None
    master, slave = pty.openpty()
    # Start a new session with the slave as its controlling terminal. Substitute
    # just the bundled executable location before running the installed entry point.
    script = """
import fcntl, runpy, sys, termios, claude_agent_sdk
fcntl.ioctl(0, termios.TIOCSCTTY, 0)
claude_agent_sdk.__file__ = "__init__.py"
runpy.run_path(sys.argv.pop(1), run_name="__main__")
"""
    with subprocess.Popen(  # noqa: S603  # fixed script and installed entry point, no shell
        [sys.executable, "-c", script, cli, "chat"],
        stdin=slave,
        stdout=slave,
        stderr=slave,
        start_new_session=True,
    ) as process:
        os.close(slave)
        try:
            assert read_until(master, b"> ") == b"> "
            os.write(master, b"first\n")
            assert read_until(master, b"pending") == b"first\r\npending"
            # Ctrl+C should reach the SDK via interrupt(), leaving the child alive.
            os.write(master, b"\x03")
            assert read_until(master, b"> ") == b"\r\n[interrupted]\r\n> "
            os.write(master, b"second\n")
            assert read_until(master, b"> ") == b"second\r\nhello\r\n> "
            os.write(master, b"\x04")
            assert process.wait(timeout=5) == 0
        finally:
            os.close(master)
            if process.poll() is None:
                process.kill()
    assert Path("prompts").read_text() == "first\nsecond\n"


@pytest.mark.parametrize("status", ['{"loggedIn":false}', '{"authMethod":"api_key"}'])
def test_no_prompt_when_blocked(
    status: str, bundled: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Failed native login checks prevent the SDK session from starting.

    Why: account mistakes must stop before a user message can leave the terminal.
    How: supply input even though the CLI reports a missing login or key-based auth.
    Covers: no prompt, no SDK child and no email in the diagnostic.
    Not covered: account changes between turns.
    """
    monkeypatch.setenv("STATUS", status)
    assert run_cli("private prompt\n", monkeypatch) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert "private" not in err
    assert Path("children").exists() is False
    assert Path("prompts").exists() is False
