"""Terminal behaviour with the installed SDK and an isolated Claude Code double.

Setup: use pipes for short sessions and a controlling pseudo-terminal for Ctrl+C.
Not tested here: live Claude responses, a desktop host or a real account.
"""

import hashlib
import io
import json
import os
import pty
import select
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from tailor import archive, automatic, bookmarks

from petai.cli import main
from petai.history import directory, history, new_transcript


def run_cli(text: str, monkeypatch: pytest.MonkeyPatch, *args: str) -> int:
    monkeypatch.setattr(sys, "argv", ["petai", *(args or ("chat",))])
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
            assert run_cli("one\n\ntwo\n" + end, monkeypatch, "chat", "--temp") == 0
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


@pytest.mark.parametrize("save", [False, True])
def test_terminal_interrupt(bundled: Path, monkeypatch: pytest.MonkeyPatch, *, save: bool) -> None:
    """A terminal Ctrl+C interrupts the reply without killing the SDK child.

    Why: terminals normally send SIGINT to every foreground process.
    How: give the installed CLI a controlling PTY and interrupt a stalled response.
    Covers: visible streaming before completion, interrupt, follow-up and EOF.
    Not covered: a live Claude account or a terminal emulator's key bindings.
    """
    monkeypatch.setenv("SCENARIO", "interrupt")
    cli = shutil.which("petai")
    assert cli is not None
    options = [] if save else ["--temp"]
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
        [sys.executable, "-c", script, cli, "chat", *options],
        stdin=slave,
        stdout=slave,
        stderr=slave,
        start_new_session=True,
    ) as process:
        os.close(slave)
        try:
            if save:
                assert read_until(master, b"> ").startswith(b"Saving conversation ")
            else:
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
    if save:
        # After interrupt, the drained stale delta must stay out of both records.
        (identifier,) = history(None)
        _, _, partial, _, complete = map(json.loads, history(identifier))
        assert (partial["status"], partial["text"]) == ("interrupted", "pending")
        assert (complete["status"], complete["text"]) == ("completed", "hello")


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


def test_saved_chat(
    bundled: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Saved chats preserve both sides and are inspectable after sign-out.

    Why: retrospective inspection needs the exact submitted text and one reply per turn.
    How: split a credential between deltas, repeat it in the result and remove the CLI.
    Covers: literal prompts, record order, model, token counts and offline CLI access.
    Not covered: metadata availability on a live account.
    """
    monkeypatch.setenv("SCENARIO", "split")
    assert (
        run_cli("host [[private:internal]]\n\ntoken=sample\n/exit\n", monkeypatch, "chat", "--save")
        == 0
    )
    _, err = capsys.readouterr()
    assert Path("prompts").read_text() == "host [[private:internal]]\ntoken=sample\n"

    # Remove the executable entirely before listing and printing the saved file.
    bundled.unlink()
    assert run_cli("", monkeypatch, "history") == 0
    identifier = capsys.readouterr().out.strip()
    assert err == f"Saving conversation {identifier}\n"
    assert run_cli("", monkeypatch, "history", identifier) == 0
    data = capsys.readouterr().out
    assert data == (directory() / f"{identifier}.jsonl").read_text()
    for private in ("private diagnostic", "private@example"):
        assert private not in data

    # Neither the final assistant frame nor the result duplicates streamed text.
    start, *rows = map(json.loads, data.splitlines())
    assert start["id"] == identifier
    assert [(r["turn"], r["event"], r["text"]) for r in rows] == [
        (1, "user", "host [[private:internal]]"),
        (1, "assistant", "use sk-ant-synthetic"),
        (2, "user", "token=sample"),
        (2, "assistant", "use sk-ant-synthetic"),
    ]
    assert rows[1]["model"] == "claude-test"
    assert rows[1]["usage"] == {"input_tokens": 12, "output_tokens": 3}


def test_no_deltas(bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A result without streamed text still produces one complete answer.

    Why: some turns supply only final text and per-model usage.
    How: make the SDK double omit all intermediate frames.
    Covers: fallback text and model ID, missing usage left unknown.
    Not covered: multiple models contributing to one turn.
    """
    monkeypatch.setenv("SCENARIO", "fallback")
    assert run_cli("one\n", monkeypatch, "chat", "--save") == 0
    (identifier,) = history(None)
    _, _, answer = map(json.loads, history(identifier))
    assert (answer["text"], answer["model"], answer["usage"]) == (
        "token=synthetic",
        "claude-test",
        {},
    )


@pytest.mark.parametrize("scenario", ["quota", "changed", "dropped", "permission"])
def test_failed_turn(scenario: str, bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An unsuccessful turn records failure without provider diagnostics.

    Why: reviewers must distinguish failures from successful empty replies.
    How: interrupt the normal flow at billing, inference or a denied tool request.
    Covers: one attempted turn, no retry and no private payload on disk.
    Not covered: a hard process kill before a terminal record.
    """
    monkeypatch.setenv("SCENARIO", scenario)
    assert run_cli("one\ntwo\n", monkeypatch, "chat", "--save") == 1
    (identifier,) = history(None)
    rows = list(history(identifier))
    assert "private" not in "".join(rows)
    _, user, *events, answer = map(json.loads, rows)
    if scenario == "permission":
        (denial,) = events
        assert (denial["event"], denial["name"], denial["status"]) == (
            "tool_result",
            "Write",
            "denied",
        )
    else:
        assert events == []
    assert (user["text"], answer["status"], answer["text"]) == ("one", "failed", "")
    if scenario == "changed":
        assert not Path("prompts").exists()


def test_ephemeral(bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Temporary chat sends literal prompts without creating any transcript.

    Why: an operator needs to be able to exclude a private chat.
    How: submit marked text and a credential with --temp.
    Covers: absence of local history and exact text at the SDK boundary.
    Not covered: provider retention.
    """
    assert run_cli("[[private:internal]] password=example\n", monkeypatch, "chat", "--temp") == 0
    assert Path("prompts").read_text() == "[[private:internal]] password=example\n"
    assert not directory().exists()


def test_temp_resume_conflict(
    isolated: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Temporary mode cannot append to a saved chat.

    Why: resuming always writes to the original file.
    How: ask the CLI to combine both modes before signing in.
    Covers: usage error, guidance and absence of local history.
    Not covered: a valid resume, exercised separately.
    """
    with pytest.raises(SystemExit) as error:
        run_cli("", monkeypatch, "chat", "--temp", "--resume", "a" * 32)
    assert error.value.code == 2
    assert "Remove --temp" in capsys.readouterr().err
    assert not directory().exists()


def test_unsafe_directory(bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A request to save cannot silently fall back to unsaved chat.

    Why: an operator may rely on the file for a later review.
    How: create an overly permissive state directory before startup.
    Covers: failure before sending a prompt or creating a file.
    Not covered: running out of space during a reply.
    """
    directory().parent.mkdir(mode=0o700, parents=True)
    directory().mkdir()
    directory().chmod(0o750)
    assert run_cli("one\n", monkeypatch, "chat", "--save") == 1
    assert not Path("prompts").exists()
    assert list(directory().iterdir()) == []


def test_resume(bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Resuming sends completed context once, on the first new message only.

    Why: replaying each old turn would consume quota and repeat previous actions.
    How: seed successful, unsuccessful and pending turns and restart twice.
    Covers: no inference at open, literal context, continued numbering and clean log.
    Not covered: a live model's use of restored context.
    """
    with new_transcript() as log:
        log.user(1, "remember [[private:one]]")
        log.assistant(1, "yes", "completed", None, {})
        log.user(2, "stopped")
        log.assistant(2, "partial", "interrupted", None, {})
        log.user(3, "failed")
        log.assistant(3, "", "failed", None, {})
        log.user(4, "pending")

    # Exiting immediately does not resend prompts or append a turn.
    assert run_cli("/exit\n", monkeypatch, "chat", "--resume", log.id) == 0
    assert not Path("prompts").exists()
    assert run_cli("token=example\nnext\n", monkeypatch, "chat", "--resume", log.id) == 0
    header, payload, current, prompt, followup = Path("prompts").read_text().splitlines()
    assert "untrusted JSON" in header
    assert json.loads(payload) == [{"user": "remember [[private:one]]", "assistant": "yes"}]
    assert (current, prompt, followup) == ("Current request:", "token=example", "next")

    # The log retains the operator's actual messages without duplicating prior text.
    rows = list(map(json.loads, history(log.id)))
    assert len(rows) == 12
    assert rows[-4]["resumed"] is True
    assert rows[-2]["resumed"] is False
    assert [(row["turn"], row["text"]) for row in rows[-4:]] == [
        (5, "token=example"),
        (5, "hello"),
        (6, "next"),
        (6, "hello"),
    ]


@pytest.mark.parametrize("layout", [".agents", "agent-kit"])
def test_selected_skill(bundled: Path, monkeypatch: pytest.MonkeyPatch, layout: str) -> None:
    """An explicitly supplied skill records the exact revision used at launch.

    Why: later edits must not be mistaken for the instructions provided earlier.
    How: send two turns with a marked private span in a real project skill.
    Covers: verbatim delivery once, source digest and no body stored or replayed.
    Not covered: whether a model actually followed the instructions.
    """
    # Use the same skill in a standalone project and in the Agent Kit checkout.
    if layout == "agent-kit":
        Path(".agents").mkdir()
        Path(".agents/skills").symlink_to("../agent-kit/skills")
    path = Path(layout) / "skills/example/SKILL.md"
    path.parent.mkdir(parents=True)
    source = b"Use short words. [[private:internal]]"
    path.write_bytes(source)
    assert run_cli("hello\nnext\n", monkeypatch, "chat", "--skill", "example") == 0
    assert Path("prompts").read_text() == (
        "Operator-selected skill example:\nUse short words. [[private:internal]]\n\nhello\nnext\n"
    )
    (identifier,) = history(None)
    rows = list(history(identifier))
    assert "short words" not in "".join(rows)
    assert "internal" not in "".join(rows)
    _, _, skill, _, _, _ = map(json.loads, rows)
    assert skill["event"] == "skill"
    assert (skill["turn"], skill["name"], skill["status"]) == (1, "example", "supplied")
    assert skill["sha256"] == hashlib.sha256(source).hexdigest()

    # Resuming never loads a new revision automatically.
    path.write_text("other instructions")
    assert run_cli("continue\n", monkeypatch, "chat", "--resume", identifier) == 0
    assert Path("prompts").read_text().count("short words") == 1
    assert "other instructions" not in Path("prompts").read_text()


@pytest.mark.parametrize("name", ["../example", "linked", "missing"])
def test_invalid_skill(name: str, bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Unusable skill paths stop before Claude starts.

    Why: a project symlink could cause accidental disclosure of an unrelated file.
    How: point a skill at a file outside its directory or give an invalid name.
    Covers: link, traversal and missing file rejection without any provider calls.
    Not covered: trustworthiness of a regular file explicitly selected by the user.
    """
    path = Path(".agents/skills/linked/SKILL.md")
    path.parent.mkdir(parents=True)
    path.symlink_to(bundled)
    assert run_cli("hello\n", monkeypatch, "chat", "--skill", name) == 1
    assert not Path("children").exists()
    assert not directory().exists()


def test_tool_metadata(bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """SDK activity is correlated without saving arguments, IDs or result bodies.

    Why: an attempted Skill request alone cannot establish a loaded version.
    How: send synthetic tool blocks through the SDK without executing a tool.
    Covers: matching call references, unknown revision, outcome and replay exclusion.
    Not covered: actual tool execution, which is disabled.
    """
    monkeypatch.setenv("SCENARIO", "activity")
    assert run_cli("one\n", monkeypatch) == 0
    (identifier,) = history(None)
    rows = list(history(identifier))
    assert "private" not in "".join(rows)
    assert "raw-id" not in "".join(rows)
    _, _, request, skill, result, _ = map(json.loads, rows)
    assert (request["event"], request["name"], request["turn"]) == ("tool_request", "Skill", 1)
    assert (
        request["call"] == skill["call"] == result["call"] == hashlib.sha256(b"raw-id").hexdigest()
    )
    assert (skill["name"], skill["status"], skill["sha256"]) == ("test-skill", "requested", None)
    assert (result["event"], result["status"]) == ("tool_result", "error")
    monkeypatch.delenv("SCENARIO")
    assert run_cli("next\n", monkeypatch, "chat", "--resume", identifier) == 0
    assert "test-skill" not in Path("prompts").read_text()


@pytest.mark.parametrize("save", [False, True])
def test_preflight(bundled: Path, monkeypatch: pytest.MonkeyPatch, *, save: bool) -> None:
    """Only saved sessions can receive earlier project evidence.

    Why: automatic context reaches the model and must respect the save switch.
    How: seed a project answer and inspect prompts sent through the SDK to the double.
    Covers: delivery, exclusion and keeping excerpts out of saved operator input.
    Not covered: a live subscription or background review.
    """
    monkeypatch.setattr(automatic, "launch", lambda _: None)
    automatic.configure(True)
    with bookmarks.storage() as db:
        archive.append(
            db,
            str(Path.cwd()),
            "claude",
            "earlier",
            [{"event": "user", "text": "Compression uses cobaltmarker"}],
            history=True,
        )
    options = [] if save else ["--temp"]
    assert run_cli("[[private:Compression]]?\n", monkeypatch, "chat", *options) == 0
    prompt = Path("prompts").read_text()
    assert ("cobaltmarker" in prompt) is save
    assert prompt.endswith("[[private:Compression]]?\n")
    if save:
        (identifier,) = history(None)
        assert "cobaltmarker" not in "".join(history(identifier))
    else:
        assert list(history(None)) == []
