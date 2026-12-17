"""Queue one independent review per completed reply and retain its evidence."""

import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from uuid import uuid7

from tailor import ReviewError, archive
from tailor.bookmarks import storage
from tailor.recognition import Occasion, recognise
from tailor.review import Row

FAILURES = (
    OSError,
    ValueError,
    TypeError,
    KeyError,
    RecursionError,
    ReviewError,
    sqlite3.Error,
    subprocess.SubprocessError,
)


def enabled(db: sqlite3.Connection) -> bool:
    return db.execute("SELECT 1 FROM automatic").fetchone() is not None


def configure(active: bool) -> None:
    with storage() as db:
        if active:
            db.execute("INSERT OR IGNORE INTO automatic VALUES (1)")
        else:
            db.execute("DELETE FROM automatic")
            db.execute("UPDATE reviews SET status='cancelled' WHERE status='queued'")


def status() -> str:
    with storage() as db:
        counts = dict(db.execute("SELECT status,count(*) FROM reviews GROUP BY status"))
        chats = dict(db.execute("SELECT source,count(*) FROM chats GROUP BY source"))
        return json.dumps({"enabled": enabled(db), "chats": chats, "reviews": counts})


def submit(project: Path, source: str, session: str, rows: list[Row]) -> None:
    """A slow model must never hold the conversation or inherit its terminal."""
    with storage() as db:
        job = archive.append(db, str(project), source, session, rows)
    if job is None:
        return
    # Use the installed package or the bundled executable, never code in the chat's cwd.
    args = [sys.executable]
    if not getattr(sys, "frozen", False):
        args.extend(["-I", "-m", "tailor.cli"])
    subprocess.Popen(  # noqa: S603  # fixed interpreter, internal ID, no shell
        [*args, "process", job],
        cwd=Path.home(),
        start_new_session=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env={
            k: os.environ[k]
            for k in ("HOME", "PATH", "CODEX_HOME", "XDG_STATE_HOME")
            if k in os.environ
        },
    )


def store_mark(
    db: sqlite3.Connection,
    job: sqlite3.Row,
    mark: Occasion,
    prior: dict[int, sqlite3.Row],
    offset: int,
) -> None:
    record = mark.record - offset
    chat = job["chat"]
    digest = db.execute(
        "SELECT digest FROM records WHERE chat=? AND n=?", (chat, record)
    ).fetchone()[0]
    answer_chat, answer_n = None, None
    if mark.answer in prior:
        previous = prior[mark.answer]
        answer_chat, answer_n = previous["chat"], previous["n"]
    elif mark.answer:
        answer_chat, answer_n = chat, mark.answer - offset
    note = f"{mark.label or mark.kind} ({job['source']} {record}, {mark.start + 1}-{mark.end})"
    if answer_chat:
        note += f" Earlier answer at record {answer_n}" + (
            " in another chat." if answer_chat != chat else "."
        )
    identifier = uuid7().hex
    db.execute(
        """INSERT INTO bookmarks VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (
            identifier,
            job["created"],
            job["project"],
            job["source"],
            job["session"],
            mark.kind,
            note,
            "archive:" + chat,
            record,
            digest,
        ),
    )
    db.execute(
        "INSERT INTO anchors VALUES (?,?,?,?,?)",
        (identifier, mark.start, mark.end, answer_chat, answer_n),
    )


def run_review(identifier: str) -> None:
    with storage() as db:
        if not enabled(db):
            return
        claimed = db.execute(
            "UPDATE reviews SET status='running' WHERE id=? AND status='queued'", (identifier,)
        )
        if not claimed.rowcount:
            return
        job = db.execute(
            """SELECT reviews.*,chats.source,chats.session,chats.project,r.digest
              FROM reviews JOIN chats ON chats.id=reviews.chat
              JOIN records r ON r.chat=reviews.chat AND r.n=reviews.last WHERE reviews.id=?""",
            (identifier,),
        ).fetchone()
        rows = archive.read(db, job["chat"], job["last"], job["digest"])
        matches = archive.related(db, job, rows[job["first"] - 1 :])
    context: list[Row] = []
    prior: dict[int, sqlite3.Row] = {}
    for i, row in enumerate(matches):
        if row["prompt"]:
            context.append({"event": "assistant", "text": row["prompt"], "other_exchange": i})
        context.append({"event": "user", "text": row["text"], "other_exchange": i})
        prior[len(context)] = row
    marks = recognise(context + rows, len(context) + job["first"])
    with storage() as db:
        updated = db.execute(
            "UPDATE reviews SET status='done' WHERE id=? AND status='running'", (identifier,)
        )
        if updated.rowcount:
            for mark in marks:
                store_mark(db, job, mark, prior, len(context))


def process(identifier: str) -> None:
    try:
        run_review(identifier)
    except FAILURES:
        with storage() as db:
            db.execute(
                "UPDATE reviews SET status='failed' WHERE id=? AND status IN ('queued','running')",
                (identifier,),
            )


def forget(chat: str, *, apply: bool) -> str:
    with storage() as db:
        selected = db.execute("SELECT source,session FROM chats WHERE id=?", (chat,)).fetchone()
        if selected is None:
            message = "Unknown archived chat."
            raise ReviewError(message)
        if apply:
            db.execute("PRAGMA secure_delete=ON")
            db.execute(
                "DELETE FROM anchors WHERE id IN (SELECT id FROM bookmarks WHERE path=?)",
                ("archive:" + chat,),
            )
            db.execute(
                "DELETE FROM inspections WHERE id IN (SELECT id FROM bookmarks WHERE path=?)",
                ("archive:" + chat,),
            )
            db.execute("DELETE FROM bookmarks WHERE path=?", ("archive:" + chat,))
            db.execute("DELETE FROM records WHERE chat=?", (chat,))
            db.execute("DELETE FROM reviews WHERE chat=?", (chat,))
            db.execute("DELETE FROM chats WHERE id=?", (chat,))
        return json.dumps({"deleted": apply, **dict(selected)})


def chats() -> str:
    with storage() as db:
        return "".join(
            json.dumps(dict(row)) + "\n" for row in db.execute("SELECT * FROM chats ORDER BY id")
        )
