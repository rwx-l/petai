"""Check reply readiness using the same readers for live and synthetic turns."""

import json
import sqlite3
import time
from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory

from tailor import ReviewError, metrics
from tailor.conversations import file_chat, opencode_messages, visible
from tailor.review import Row


def stop_reply(
    source: str,
    path: Path,
    session: str,
    project: Path,
    final: object,
    wait: Callable[[float], None],
) -> tuple[list[Row], bool]:
    """A Stop notification may arrive before the host finishes the final line."""
    comparison = "provided" if final else "unavailable"
    for attempt, delay in enumerate((0, 0.05, 0.15, 0.3), 1):
        if delay:
            started = time.monotonic()
            wait(delay)
            metrics.note("capture.duration", time.monotonic() - started, phase="wait")
        outcome = "read_error"
        try:
            rows = file_chat(source, path, session, project)
            if not rows or rows[-1]["event"] == "user":
                outcome = "missing"
            elif final and (rows[-1]["event"] != "assistant" or rows[-1]["text"] != final):
                outcome = "mismatch"
            else:
                outcome = "ready"
                return rows, delay > 0
        finally:
            metrics.note(
                "capture.attempt", attempt=str(attempt), comparison=comparison, outcome=outcome
            )
    return [], True


def opencode_reply(messages: list[Row]) -> list[Row]:
    rows = visible(opencode_messages(messages))
    return rows if rows and rows[-1]["event"] != "user" else []


def petai_reply(path: Path, session: str, project: Path) -> list[Row]:
    rows = file_chat("petai", path, session, project)
    return rows if rows and rows[-1]["event"] == "assistant" else []


def sample(source: str) -> bool:
    """Exercise an incomplete and a completed reply without submitting either."""
    expected: list[Row] = [
        {"event": "user", "text": "Ready?"},
        {"event": "assistant", "text": "Yes"},
    ]
    if source == "opencode":
        messages: list[Row] = [
            {"type": "user", "text": "Ready?"},
            {"type": "assistant", "content": [{"type": "text", "text": "Yes"}]},
        ]
        return not opencode_reply(messages[:1]) and opencode_reply(messages) == expected

    with TemporaryDirectory() as folder:
        project = Path(folder).resolve()
        (project / ".git").mkdir()
        path = project / "sample.jsonl"
        session = "sample"
        if source == "petai":
            data: list[Row] = [{"event": "start", "id": session}, expected[0]]
            reply = {**expected[1], "status": "completed"}
        elif source == "claude":
            meta = {"cwd": str(project), "sessionId": session}
            data = [{**meta, "type": "user", "message": {"content": "Ready?"}}]
            reply = {**meta, "type": "assistant", "message": {"content": "Yes"}}
        else:
            data = [
                {"type": "session_meta", "payload": {"cwd": str(project), "id": session}},
                {"type": "event_msg", "payload": {"type": "user_message", "message": "Ready?"}},
            ]
            reply = {"type": "event_msg", "payload": {"type": "agent_message", "message": "Yes"}}
        path.write_text("".join(json.dumps(row) + "\n" for row in data) + json.dumps(reply))

        def finish_line() -> None:
            with path.open("a") as stream:
                stream.write("\n")

        if source == "petai":
            if petai_reply(path, session, project):
                return False
            finish_line()
            return petai_reply(path, session, project) == expected

        # Advance a simulated clock to the final retry without sleeping in the hook.
        elapsed = 0.0

        def advance(delay: float) -> None:
            nonlocal elapsed
            elapsed += delay
            if elapsed >= 0.5:
                finish_line()

        rows, retried = stop_reply(source, path, session, project, None, advance)
        stale, _ = stop_reply(source, path, session, project, "New reply", lambda _: None)
        return retried and rows == expected and not stale


def check_due(db: sqlite3.Connection) -> None:
    """The counter write already serialises concurrent notifications."""
    now = int(time.time())
    last = db.execute("SELECT max(checked_at) FROM capture_checks").fetchone()[0]
    if last is not None and now - last <= 7 * 86400:
        return
    for source in ("codex", "claude", "opencode", "petai"):
        try:
            passed = sample(source)
        except OSError, ValueError, TypeError, KeyError, IndexError, ReviewError:
            passed = False
        metrics.record(db, "capture.check", source=source, outcome="passed" if passed else "failed")
        db.execute("INSERT INTO capture_checks VALUES (?,?,?)", (now, source, passed))


def check_results(db: sqlite3.Connection) -> dict[str, Row]:
    rows = db.execute(
        """SELECT source, strftime('%Y-%m-%dT%H:%M:%SZ',max(checked_at),'unixepoch') AS last_run,
                  passed, count(*) AS runs, sum(1-passed) AS failures
           FROM capture_checks GROUP BY source"""
    )
    return {
        source: {"last_run": last, "passed": bool(passed), "runs": runs, "failures": failures}
        for source, last, passed, runs, failures in rows
    }
