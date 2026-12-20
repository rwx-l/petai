"""Immutable conversation records shared by all bookmarks in one saved chat."""

import hashlib
import json
import logging
import re
import sqlite3
import time
from collections.abc import Iterator
from datetime import UTC, datetime
from uuid import uuid7

from tailor import ReviewError, capture, gaps, index, metrics, search, semantic, traces
from tailor.review import Row, prepare


def initialise_archive(db: sqlite3.Connection) -> None:
    db.execute("""CREATE TABLE IF NOT EXISTS chats (
        id TEXT PRIMARY KEY, project TEXT, source TEXT, session TEXT,
        UNIQUE(project, source, session)
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS records (
        chat TEXT, n INTEGER, event TEXT, text TEXT, digest TEXT,
        PRIMARY KEY(chat,n)
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS replies (
        chat TEXT,n INTEGER,prompt INTEGER,PRIMARY KEY(chat,n)
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS reviews (
        id TEXT PRIMARY KEY, chat TEXT, first INTEGER, last INTEGER, created TEXT,
        status TEXT, attempts INTEGER DEFAULT 0, due INTEGER DEFAULT 0, reason TEXT,
        UNIQUE(chat,last)
    )""")
    if not db.execute("SELECT 1 FROM pragma_table_info('reviews') WHERE name='due'").fetchone():
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM pragma_table_info('reviews') WHERE name='due'").fetchone():
            db.execute("ALTER TABLE reviews ADD COLUMN attempts INTEGER DEFAULT 0")
            db.execute("ALTER TABLE reviews ADD COLUMN due INTEGER DEFAULT 0")
            db.execute("ALTER TABLE reviews ADD COLUMN reason TEXT")
            db.execute("UPDATE reviews SET due=unixepoch()+300 WHERE status='running'")
    db.execute("""CREATE TABLE IF NOT EXISTS anchors (
        id TEXT PRIMARY KEY, start INTEGER, stop INTEGER, answer_chat TEXT, answer_n INTEGER
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS checkpoints (
        job TEXT, part INTEGER, digest TEXT, marks TEXT, PRIMARY KEY(job,part)
    )""")
    db.execute("CREATE TABLE IF NOT EXISTS gaps (chat TEXT PRIMARY KEY)")
    db.execute("CREATE TABLE IF NOT EXISTS automatic (enabled INTEGER PRIMARY KEY)")
    # ALTER TABLE validates existing search triggers, which need vec0 loaded.
    index.initialise(db)
    gaps.initialise(db)
    try:
        initialise_telemetry(db)
    except sqlite3.Error:
        logging.getLogger(__name__).warning("Telemetry storage unavailable.")


def initialise_telemetry(db: sqlite3.Connection) -> None:
    db.execute("""CREATE TABLE IF NOT EXISTS capture_counts (
        source TEXT, outcome TEXT, total INTEGER, PRIMARY KEY(source, outcome)
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS capture_checks (
        checked_at INTEGER, source TEXT, passed INTEGER, PRIMARY KEY(checked_at, source)
    )""")
    metrics.initialise(db)
    traces.initialise(db)


def count_capture(
    db: sqlite3.Connection, source: str, outcome: str, job: str | None = None
) -> None:
    when = time.time_ns()
    metrics.defer(lambda: save_capture(db, source, outcome, when, job))


def save_capture(
    db: sqlite3.Connection, source: str, outcome: str, when: int, job: str | None
) -> None:
    counted = db.execute(
        """INSERT INTO capture_counts SELECT ?,?,1 FROM automatic WHERE enabled=1
           ON CONFLICT(source,outcome) DO UPDATE SET total=total+1""",
        (source, outcome),
    )
    if counted.rowcount:
        metrics.enqueue(db, when, "capture", 1, {"source": source, "outcome": outcome})
        metrics.flush(db, source)
        traces.capture(db, job, source, outcome, when)
        with metrics.pending.set(None):
            capture.check_due(db)


def digests(rows: list[Row]) -> Iterator[str]:
    digest = hashlib.sha256()
    for row in rows:
        digest.update(json.dumps([row["event"], row["text"]]).encode())
        yield digest.hexdigest()


def reply_start(rows: list[Row]) -> int:
    """A question tool's answer can arrive before the agent finishes its reply."""
    pending = 0
    start = 1
    for i, row in enumerate(rows, 1):
        if row.get("turn_start"):
            return i
        if row["event"] == "question":
            pending += 1
        elif row["event"] == "user":
            if pending:
                pending -= 1
            else:
                start = i + 1
    return start


def first_discovery_record(rows: list[Row]) -> int:
    # The first prompt can itself establish an expectation.
    first = reply_start(rows)
    if first > 1 and rows[first - 2]["event"] == "user":
        return first - 1
    return first


def link_answers(db: sqlite3.Connection, chat: str, rows: list[Row]) -> None:
    for n, row in enumerate(rows, 1):
        question = row.get("in_reply_to")
        if (
            isinstance(question, int)
            and 0 < question < n
            and rows[question - 1]["event"] == "question"
        ):
            new = db.execute("INSERT OR IGNORE INTO replies VALUES (?,?,?)", (chat, n, question))
            if new.rowcount:
                db.execute("DELETE FROM passages WHERE chat=? AND n=?", (chat, n))
                index.add(db, chat, n, n)


def reconnect(previous: list[Row], rows: list[Row]) -> list[Row] | None:
    """Require a unique, unchanged suffix containing a user and an agent record."""
    old = [(r["event"], r["text"]) for r in previous]
    new = [(r["event"], r["text"]) for r in rows]
    # A delayed delivery of an older prefix adds no evidence.
    if old[: len(new)] == new:
        return previous
    starts = [i for i, pair in enumerate(old) if pair == new[0] and i > 0]
    for start in starts:
        overlap = old[start:]
        if new[: len(overlap)] != overlap:
            continue
        roles = {event for event, _ in overlap}
        if "user" not in roles or not roles.intersection({"assistant", "question"}):
            return None
        if old[0 : len(overlap)] == overlap or any(
            old[i : i + len(overlap)] == overlap for i in starts if i < start
        ):
            return None
        tail = [row.copy() for row in rows[len(overlap) :]]
        for row in tail:
            if isinstance(n := row.get("in_reply_to"), int):
                row["in_reply_to"] = n + start
        return previous + tail
    return None


def align(
    db: sqlite3.Connection, chat: str, rows: list[Row]
) -> tuple[int, list[Row], list[str]] | None:
    last = db.execute(
        "SELECT n,digest FROM records WHERE chat=? ORDER BY n DESC LIMIT 1", (chat,)
    ).fetchone()
    hashes = list(digests(rows))
    if last is None:
        return 0, rows, hashes
    count = int(last["n"])
    if count > len(rows) or hashes[count - 1] != last["digest"]:
        previous = read(db, chat, count, last["digest"])
        merged = reconnect(previous, rows)
        if merged is None:
            db.execute("INSERT OR IGNORE INTO gaps VALUES (?)", (chat,))
            return None
        rows = merged
        hashes = list(digests(rows))
    db.execute("DELETE FROM gaps WHERE chat=?", (chat,))
    return count, rows, hashes


def append(
    db: sqlite3.Connection,
    project: str,
    source: str,
    session: str,
    rows: list[Row],
    *,
    history: bool = False,
    retried: bool = False,
) -> str | None:
    """Serialise duplicate hook deliveries before queueing any billable work."""
    if not rows:
        return None
    db.execute("BEGIN IMMEDIATE")
    if not history and db.execute("SELECT 1 FROM automatic").fetchone() is None:
        return None
    db.execute(
        "INSERT OR IGNORE INTO chats VALUES (?,?,?,?)", (uuid7().hex, project, source, session)
    )
    chat = db.execute(
        "SELECT id FROM chats WHERE project=? AND source=? AND session=?",
        (project, source, session),
    ).fetchone()[0]
    aligned = align(db, chat, rows)
    if aligned is None:
        if not history:
            count_capture(db, source, "history_gap")
        return None
    count, rows, hashes = aligned
    link_answers(db, chat, rows)
    index.dates(db, chat, rows)
    if count == len(rows):
        if not history:
            count_capture(db, source, "unchanged")
        return None
    db.executemany(
        "INSERT INTO records VALUES (?,?,?,?,?)",
        (
            (chat, i + 1, rows[i]["event"], rows[i]["text"], hashes[i])
            for i in range(count, len(rows))
        ),
    )
    index.add(db, chat, count + 1)
    if history:
        return None
    job = uuid7().hex
    count_capture(db, source, "captured_after_retry" if retried else "captured", job)
    # A newly enabled hook can see earlier turns. Only classify the completed reply.
    first = count + 1
    if count == 0:
        first = first_discovery_record(rows)
    if first > len(rows):
        return None
    db.execute(
        """INSERT INTO reviews(id,chat,first,last,created,status) VALUES (?,?,?,?,?, 'queued')""",
        (job, chat, first, len(rows), datetime.now(UTC).isoformat()),
    )
    return job


def read(db: sqlite3.Connection, chat: str, end: int, digest: str) -> list[Row]:
    rows: list[Row] = [
        dict(r)
        for r in db.execute(
            "SELECT event,text FROM records WHERE chat=? AND n<=? ORDER BY n", (chat, end)
        )
    ]
    if not rows or len(rows) != end or list(digests(rows))[-1] != digest:
        message = "Archived conversation is missing or changed."
        raise ReviewError(message)
    for answer, prompt in db.execute(
        "SELECT n,prompt FROM replies WHERE chat=? AND n<=?", (chat, end)
    ):
        rows[answer - 1]["in_reply_to"] = prompt
    return rows


def archived_preview(db: sqlite3.Connection, mark: sqlite3.Row, skill: str | None) -> str:
    chat = mark["path"].removeprefix("archive:")
    rows = read(db, chat, mark["end"], mark["sha256"])
    anchor = db.execute("SELECT * FROM anchors WHERE id=?", (mark["id"],)).fetchone()
    if anchor is None:
        message = "Missing bookmark location."
        raise ReviewError(message)
    final = rows[-1]
    final["focus"] = [anchor["start"], anchor["stop"]]
    if anchor["answer_chat"] == chat:
        final["earlier_answer"] = anchor["answer_n"]
    elif anchor["answer_chat"]:
        other = db.execute(
            """SELECT source,session,r.n,r.text,p.text AS prompt FROM records r
            JOIN chats ON r.chat=chats.id LEFT JOIN replies a ON a.chat=r.chat AND a.n=r.n
            LEFT JOIN records p ON p.chat=r.chat AND p.n=coalesce(a.prompt,r.n-1)
                AND p.event IN ('assistant','question')
            WHERE r.chat=? AND r.n=? AND r.event='user' AND project=?""",
            (anchor["answer_chat"], anchor["answer_n"], mark["project"]),
        ).fetchone()
        final["earlier_answer"] = dict(other) if other is not None else "unavailable"
    return prepare(mark["source"], rows, 1, None, skill)


def keywords(text: str) -> set[str]:
    words = re.findall(r"\w{3,}", text.casefold().replace("time zone", "timezone"))
    return {w.removesuffix("s") if len(w) > 4 else w for w in words} - {
        "the",
        "and",
        "for",
        "which",
        "what",
        "how",
        "that",
        "please",
        "would",
        "could",
        "should",
        "you",
        "are",
        "this",
        "use",
        "want",
        "can",
        "your",
        "with",
        "from",
        "have",
    }


def related(
    db: sqlite3.Connection, job: sqlite3.Row, rows: list[Row], *, same_chat: bool = False
) -> list[sqlite3.Row]:
    cutoff = db.execute(
        "SELECT rowid FROM records WHERE chat=? AND n=?",
        (job["chat"], job["first"] if same_chat else job["last"]),
    ).fetchone()[0]
    scope = search.Scope(
        job["project"], chat=job["chat"], same=same_chat, before=cutoff, event="user"
    )
    if questions := semantic.questions(rows):
        return search.answers(db, scope, questions, mode="hybrid")
    words = keywords(" ".join(str(r["text"]) for r in rows if r["event"] == "assistant"))
    return search.answers(db, scope, sorted(words), mode="lexical")
