"""Bind a bookmark to a verifiable prefix of the active Codex JSONL rollout."""

import hashlib
import json
import os
import stat
import tomllib
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from tailor import ReviewError
from tailor.review import codex, obj, prepare


@dataclass(frozen=True)
class Boundary:
    session: str
    path: Path
    end: int
    sha256: str


def check_history(config: Path) -> None:
    try:
        with config.open("rb") as stream:
            history = obj(tomllib.load(stream).get("history", {}))
    except FileNotFoundError:
        return
    if history.get("persistence", "save-all") != "save-all":
        raise ValueError


def active_rollout(project: Path) -> tuple[str, Path]:
    session = os.environ["CODEX_THREAD_ID"]
    if str(UUID(session)) != session:
        raise ValueError
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    if not home.is_absolute():
        raise ValueError
    check_history(home / "config.toml")
    for directory in (Path.cwd(), *Path.cwd().parents):
        check_history(directory / ".codex/config.toml")
        if directory == project:
            break

    # glob() suppresses directory errors, which could hide a second match.
    sessions = (home / "sessions").resolve(strict=True)
    matches = []
    for directory, _, files in sessions.walk(on_error=raise_error):
        for name in files:
            if name.startswith("rollout-") and name.endswith(f"-{session}.jsonl"):
                matches.append(directory / name)
    if len(matches) != 1:
        raise ValueError
    path = matches[0]
    return session, path


def raise_error(error: OSError) -> None:
    raise error


def read_bytes(path: Path, end: int | None = None) -> bytes:
    flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid():
            raise ValueError
        return stream.read(info.st_size if end is None else end)


def capture(project: Path, kind: str) -> Boundary:
    session, path = active_rollout(project)
    data = read_bytes(path)
    lines = iter(data.splitlines(keepends=True))
    first = next(lines, b"")
    header = obj(json.loads(first))
    meta = obj(header["payload"])
    if header["type"] != "session_meta" or meta["id"] != session:
        raise ValueError
    cwd = Path(str(meta["cwd"]))
    if not cwd.is_absolute() or not cwd.resolve().is_relative_to(project):
        raise ValueError

    # A correction ends at the user's message even if the tool call or
    # an acknowledgement has already reached disk. Ignore unfinished writes.
    offset = len(first)
    user_end = 0
    active = False
    for line in lines:
        if not line.endswith(b"\n"):
            break
        offset += len(line)
        match json.loads(line):
            case {"type": "event_msg", "payload": {"type": "task_started"}}:
                active, user_end = True, 0
            case {"type": "event_msg", "payload": {"type": "task_complete" | "turn_aborted"}}:
                active = False
            case {"type": "event_msg", "payload": {"type": "user_message", "message": str()}}:
                user_end = offset
    if not active or not user_end:
        raise ValueError
    end = user_end if kind == "correction" else offset
    return Boundary(session, path, end, hashlib.sha256(data[:end]).hexdigest())


def preview(boundary: Boundary, skill: str | None) -> str:
    try:
        data = read_bytes(boundary.path, boundary.end)
    except (OSError, ValueError) as exc:
        message = "Bookmarked evidence is missing or inaccessible."
        raise ReviewError(message) from exc
    if len(data) != boundary.end or hashlib.sha256(data).hexdigest() != boundary.sha256:
        message = "Bookmarked evidence has changed."
        raise ReviewError(message)
    rows = (obj(json.loads(line)) for line in data.splitlines())
    return prepare("codex", codex(rows), 1, None, skill)
