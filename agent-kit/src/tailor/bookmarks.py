"""Local bookmark metadata. The only copy of the evidence stays with Codex."""

import json
import os
import sqlite3
import stat
from collections.abc import Generator
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid7

from tailor import ReviewError
from tailor.project import project_root
from tailor.rollout import Boundary, capture, preview

KINDS = ("correction", "discovery", "friction", "decision")


@contextmanager
def storage() -> Generator[sqlite3.Connection]:
    base = Path(os.environ.get("XDG_STATE_HOME", ""))
    if not base.is_absolute():
        base = Path.home() / ".local/state"
    folder = base.resolve() / "tailor"
    unsafe = "Expected private Tailor storage outside the checkout."
    if folder.is_symlink() or any((p / ".git").exists() for p in (folder, *folder.parents)):
        raise ReviewError(unsafe)
    folder.mkdir(parents=True, mode=0o700, exist_ok=True)
    info = folder.lstat()
    if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise ReviewError(unsafe)

    path = folder / "bookmarks.sqlite3"
    flags = os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags, 0o600), "rb+") as stream:
        info = os.fstat(stream.fileno())
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.getuid()
            or stat.S_IMODE(info.st_mode) != 0o600
            or info.st_nlink != 1
        ):
            raise ReviewError(unsafe)

    with closing(sqlite3.connect(path, timeout=0.2)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""
            CREATE TABLE IF NOT EXISTS bookmarks (
                id TEXT PRIMARY KEY, created TEXT, project TEXT, source TEXT, session TEXT,
                kind TEXT, observation TEXT, path TEXT, end INTEGER, sha256 TEXT,
                UNIQUE(session, kind, observation COLLATE NOCASE)
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS inspections (
                id TEXT PRIMARY KEY REFERENCES bookmarks(id),
                resolved TEXT, finding TEXT, reason TEXT, method TEXT
            )
        """)
        yield db


def bookmark(kind: str, observation: str) -> None:
    """Capture is optional. A failed attempt must never take over the user's task."""
    note = " ".join(observation.split())
    if not note or len(note) > 160 or not observation.isprintable():
        return
    try:
        project = project_root()
        mark = capture(project)
        with storage() as db:
            # Older stores can already have several notes at one boundary.
            # Check inside the write so concurrent captures keep the first.
            db.execute(
                """INSERT INTO bookmarks
                   SELECT ?,?,?,'codex',?,?,?,?,?,?
                   WHERE NOT EXISTS (SELECT 1 FROM bookmarks WHERE session = ? AND end = ?)
                   ON CONFLICT DO NOTHING""",
                (
                    uuid7().hex,
                    datetime.now(UTC).isoformat(),
                    str(project),
                    mark.session,
                    kind,
                    note,
                    str(mark.path),
                    mark.end,
                    mark.sha256,
                    mark.session,
                    mark.end,
                ),
            )
    except KeyError, OSError, ValueError, TypeError, RecursionError, ReviewError, sqlite3.Error:
        return


def pending() -> str:
    with storage() as db:
        rows = db.execute("""
            SELECT id, created, project, source, session, kind, observation
            FROM bookmarks LEFT JOIN inspections USING(id)
            WHERE resolved IS NULL ORDER BY id
        """)
        return "".join(json.dumps(dict(row)) + "\n" for row in rows)


def lookup(db: sqlite3.Connection, identifier: str) -> sqlite3.Row:
    row = db.execute(
        "SELECT * FROM bookmarks LEFT JOIN inspections USING(id) WHERE id = ?", (identifier,)
    ).fetchone()
    if not isinstance(row, sqlite3.Row):
        message = "Unknown bookmark ID."
        raise ReviewError(message)
    return row


def evidence(row: sqlite3.Row, skill: str | None) -> str:
    mark = Boundary(row["session"], Path(row["path"]), row["end"], row["sha256"])
    return preview(mark, skill)


def open_bookmark(identifier: str, skill: str | None) -> Generator[str]:
    with storage() as db:
        row = lookup(db, identifier)
    # Keep the original observation and inspection accessible even if evidence is lost.
    yield json.dumps({"bookmark": dict(row)}) + "\n"
    yield evidence(row, skill)


def resolve(identifier: str, finding: str, reason: str) -> None:
    if not finding.strip() or not reason.strip():
        message = "Supply both a finding and a reason."
        raise ReviewError(message)
    with storage() as db:
        row = lookup(db, identifier)
        if row["resolved"] is not None:
            if (row["finding"], row["reason"]) == (finding, reason):
                return
            message = "This bookmark already has an inspection."
            raise ReviewError(message)
        evidence(row, None)
        db.execute(
            "INSERT INTO inspections VALUES (?, ?, ?, ?, 'inspection')",
            (identifier, datetime.now(UTC).isoformat(), finding, reason),
        )
