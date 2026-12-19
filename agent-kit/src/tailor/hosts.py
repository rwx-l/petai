"""Accept completed host turns and import existing chats without running a reviewer."""

import hashlib
import json
import os
import re
import time
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from uuid import UUID

from tailor import archive, automatic
from tailor.bookmarks import storage
from tailor.conversations import file_chat, opencode_messages, visible
from tailor.project import project_root
from tailor.redaction import redact
from tailor.review import Row, obj
from tailor.rollout import check_history


def home(source: str, project: Path) -> Path:
    if source == "codex":
        root = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
        check_history(root / "config.toml")
        check_history(project / ".codex/config.toml")
        return root / "sessions"
    if source == "claude":
        return Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"
    state = Path(os.environ.get("XDG_STATE_HOME", ""))
    if not state.is_absolute():
        state = Path.home() / ".local/state"
    return state / "petai/conversations" / hashlib.sha256(os.fsencode(project)).hexdigest()


def completed_petai(session: str) -> None:
    """Called only after the host has flushed a completed, saved reply."""
    try:
        with storage() as db:
            if not automatic.enabled(db):
                return
        if not re.fullmatch("[0-9a-f]{32}", session):
            return
        project = project_root()
        path = home("petai", project) / f"{session}.jsonl"
        rows = file_chat("petai", path, session, project)
        if rows and rows[-1]["event"] == "assistant":
            automatic.submit(project, "petai", session, rows)
    except automatic.FAILURES:
        return


def completed(source: str, event: Row) -> None:
    project = project_root()
    session = str(event["session_id"])
    if event.get("hook_event_name") != "Stop" or event.get("agent_id"):
        return
    if Path(str(event["cwd"])).resolve() != Path.cwd():
        return
    with storage() as db:
        if not automatic.enabled(db):
            return
    if source == "opencode":
        if not re.fullmatch(r"ses_[a-zA-Z0-9_-]+", session):
            return
        messages = event["messages"]
        if not isinstance(messages, list):
            return
        rows = visible(opencode_messages(list(map(obj, messages))))
    else:
        rows = read_stop(source, project, session, event)
    if rows and rows[-1]["event"] != "user":
        automatic.submit(project, source, session, rows)


def read_stop(source: str, project: Path, session: str, event: Row) -> list[Row]:
    path = Path(str(event["transcript_path"]))
    if str(UUID(session)) != session or not path.is_absolute():
        return []
    if not path.resolve().is_relative_to(home(source, project).resolve()):
        return []
    expected = f"-{session}.jsonl" if source == "codex" else f"{session}.jsonl"
    if not path.name.endswith(expected):
        return []
    # Hosts may deliver Stop while the last message is still being flushed.
    final = event.get("last_assistant_message")
    for delay in (0, 0.05, 0.15, 0.3):
        time.sleep(delay)
        rows = file_chat(source, path, session, project)
        if rows and (not final or rows[-1]["text"] == redact(str(final))):
            break
    else:
        return []
    return rows


def saved(project: Path, source: str) -> Iterator[tuple[str, list[Row]]]:
    base = home(source, project)
    # Claude also creates sibling directories for chats started in subdirectories.
    # Only the transcript's cwd can distinguish them from a separate checkout.
    slug = re.sub(r"[^a-zA-Z0-9]", "-", str(project))
    for path in base.rglob("*.jsonl"):
        if path.is_symlink() or "subagents" in path.parts:
            continue
        try:
            session = path.stem
            if source == "codex":
                session = codex_id(path, project)
            elif source == "claude":
                if path.parent.name != slug and not path.parent.name.startswith(slug + "-"):
                    continue
                session = str(UUID(session))
            elif not re.fullmatch("[0-9a-f]{32}", session):
                continue
            yield session, file_chat(source, path, session, project)
        except automatic.FAILURES:
            continue


def import_history() -> str:
    project = project_root()
    counts: Counter[str] = Counter()
    for source in ("codex", "claude", "petai"):
        for session, rows in saved(project, source):
            if rows:
                with storage() as db:
                    archive.append(db, str(project), source, session, rows, history=True)
                counts[source] += 1
    return json.dumps(counts)


def codex_id(path: Path, project: Path) -> str:
    if not path.name.startswith("rollout-"):
        raise ValueError
    session = str(UUID(path.stem[-36:]))
    # Read just the header to exclude unrelated projects before extraction.
    if not path.is_file():
        raise ValueError
    with path.open() as stream:
        meta = obj(obj(json.loads(stream.readline()))["payload"])
    if project_root(Path(str(meta["cwd"]))) != project:
        raise ValueError
    return session
