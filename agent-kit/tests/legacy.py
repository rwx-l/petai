"""Build legacy pointer fixtures for backwards-readable archives without live hooks."""

import sqlite3
from datetime import UTC, datetime
from uuid import uuid7

from tailor import ReviewError
from tailor.bookmarks import OCCASIONS, storage
from tailor.project import project_root
from tailor.rollout import capture


def bookmark(kind: str, observation: str) -> None:
    """Reproduce a historical Codex pointer in the test archive."""
    note = " ".join(observation.split())
    if not note or len(note) > 160 or not observation.isprintable():
        return
    try:
        project = project_root()
        mark = capture(project)
        with storage() as db:
            # Several choices can share the last complete transcript record.
            # General observations still coalesce repeated mentions of an issue.
            db.execute(
                """INSERT INTO bookmarks
                   SELECT ?,?,?,'codex',?,?,?,?,?,?
                   WHERE ? OR NOT EXISTS (
                       SELECT 1 FROM bookmarks WHERE session = ?
                       AND (end = ? OR (kind = ? AND observation = ? COLLATE NOCASE))
                   )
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
                    kind in OCCASIONS,
                    mark.session,
                    mark.end,
                    kind,
                    note,
                ),
            )
    except KeyError, OSError, ValueError, TypeError, RecursionError, ReviewError, sqlite3.Error:
        return
