"""Rebuildable projections of the filtered archive. Only records own the evidence."""

import sqlite3
from datetime import UTC, datetime

import sqlite_vec

from tailor import semantic
from tailor.review import Row


def initialise(db: sqlite3.Connection) -> None:
    db.execute("CREATE INDEX IF NOT EXISTS by_prompt ON replies(chat,prompt)")
    db.enable_load_extension(True)
    try:
        sqlite_vec.load(db)
    finally:
        db.enable_load_extension(False)
    if db.execute("SELECT 1 FROM sqlite_schema WHERE name='passages'").fetchone():
        return
    standalone = not db.in_transaction
    if standalone:
        db.execute("BEGIN IMMEDIATE")
    if db.execute("SELECT 1 FROM sqlite_schema WHERE name='passages'").fetchone():
        return

    # Old answer-only vectors used a different input. Never combine the two spaces.
    db.execute("DROP TABLE IF EXISTS minilm")
    db.execute("""CREATE TABLE passages (
        id INTEGER PRIMARY KEY AUTOINCREMENT, chat TEXT, n INTEGER, start INTEGER, stop INTEGER,
        at TEXT, ready INTEGER DEFAULT 0, UNIQUE(chat,n,start))""")
    db.execute("CREATE INDEX awaiting ON passages(chat,n) WHERE ready=0")
    db.execute("CREATE INDEX chronology ON passages(at)")
    db.execute("CREATE INDEX IF NOT EXISTS project_chats ON chats(project,id)")
    db.execute("""CREATE VIRTUAL TABLE words USING fts5(
        body, prompt, content='', contentless_delete=1, tokenize="unicode61 tokenchars '_'")""")
    db.execute("""CREATE TABLE minilm (
        id INTEGER PRIMARY KEY, chat TEXT, n INTEGER, vector BLOB CHECK(length(vector)=1536))""")
    db.execute("""CREATE VIRTUAL TABLE signs USING vec0(
        project TEXT PARTITION KEY, embedding bit[384])""")
    db.execute("""CREATE TRIGGER remove_passage AFTER DELETE ON passages BEGIN
        DELETE FROM words WHERE rowid=old.id;
        DELETE FROM signs WHERE rowid=old.id;
        DELETE FROM minilm WHERE id=old.id;
    END""")
    db.execute("""CREATE TRIGGER remove_record AFTER DELETE ON records BEGIN
        DELETE FROM passages WHERE chat=old.chat AND n=old.n;
    END""")
    db.execute("CREATE TABLE times(chat TEXT,n INTEGER,at TEXT,PRIMARY KEY(chat,n))")
    db.execute("""CREATE TRIGGER remove_time AFTER DELETE ON records BEGIN
        DELETE FROM times WHERE chat=old.chat AND n=old.n;
    END""")
    for (chat,) in db.execute("SELECT id FROM chats"):
        add(db, chat, 1)
    if standalone:
        db.commit()


def timestamp(value: object) -> str | None:
    if isinstance(value, str):
        try:
            moment = datetime.fromisoformat(value)
            if moment.tzinfo:
                return moment.astimezone(UTC).isoformat()
        except ValueError, OverflowError:
            return None
    return None


def dates(db: sqlite3.Connection, chat: str, rows: list[Row]) -> None:
    for n, row in enumerate(rows, 1):
        if (at := timestamp(row.get("at"))) is not None:
            new = db.execute("INSERT OR IGNORE INTO times VALUES (?,?,?)", (chat, n, at))
            if new.rowcount:
                db.execute("UPDATE passages SET at=? WHERE chat=? AND n=?", (at, chat, n))


def add(db: sqlite3.Connection, chat: str, first: int, last: int | None = None) -> None:
    records = db.execute(
        """
        SELECT r.n,r.text,t.at,p.text FROM records r LEFT JOIN times t USING(chat,n)
        LEFT JOIN replies a USING(chat,n)
        LEFT JOIN records p ON p.chat=r.chat AND p.n=coalesce(a.prompt,r.n-1)
          AND r.event='user' AND p.event IN ('assistant','question')
        WHERE r.chat=? AND r.n>=? AND (? IS NULL OR r.n<=?)""",
        (chat, first, last, last),
    )
    for n, text, at, prompt in records:
        # Overlap so short identifiers and decisions survive a split.
        for start in range(0, len(text), 560):
            stop = min(start + 640, len(text))
            doc = db.execute(
                "INSERT INTO passages(chat,n,start,stop,at) VALUES(?,?,?,?,?)",
                (chat, n, start, stop, at),
            ).lastrowid
            db.execute(
                "INSERT INTO words(rowid,body,prompt) VALUES(?,?,?)",
                (doc, text[start:stop], prompt if not start else None),
            )
            if stop == len(text):
                break


def save(db: sqlite3.Connection, project: str, keys: list[int], vectors: list[bytes]) -> None:
    # A forget, a newly linked reply or a rebuild can invalidate IDs during inference.
    for key, vector in zip(keys, vectors, strict=True):
        changed = db.execute(
            """UPDATE passages SET ready=1 WHERE id=? AND ready=0
               AND EXISTS (SELECT 1 FROM chats WHERE id=passages.chat AND project=?) RETURNING chat,n""",
            (key, project),
        ).fetchone()
        if changed:
            db.execute("INSERT INTO minilm VALUES(?,?,?,?)", (key, *changed, vector))
            db.execute(
                "INSERT INTO signs(rowid,project,embedding) VALUES(?,?,vec_quantize_binary(?))",
                (key, project, vector),
            )
    db.commit()


def pending(db: sqlite3.Connection, project: str, before: int | None = None) -> list[sqlite3.Row]:
    rows = db.execute(
        """
        SELECT p.id, substr(r.text,p.start+1,p.stop-p.start) AS body,
               CASE WHEN p.start=0 THEN substr(q.text,-320) END AS prompt
        FROM passages p INDEXED BY awaiting JOIN chats c ON c.id=p.chat
        JOIN records r USING(chat,n) LEFT JOIN replies a USING(chat,n)
        LEFT JOIN records q ON q.chat=p.chat AND q.n=coalesce(a.prompt,p.n-1)
           AND r.event='user' AND q.event IN ('assistant','question')
        WHERE c.project=? AND p.ready=0 AND (? IS NULL OR r.rowid<?)
        LIMIT 128""",
        (project, before, before),
    ).fetchall()
    return list[sqlite3.Row](rows)


def embed(
    db: sqlite3.Connection, project: str, batch: list[sqlite3.Row], queries: list[str]
) -> list[bytes]:
    texts = [((row["prompt"] + " ") if row["prompt"] else "") + row["body"] for row in batch]
    vectors = semantic.encode(queries + texts)
    if batch:
        save(db, project, [row["id"] for row in batch], vectors[len(queries) :])
    return vectors[: len(queries)]


def build(db: sqlite3.Connection, project: str, *, rebuild: bool = False) -> dict[str, object]:
    if rebuild:
        db.execute("BEGIN IMMEDIATE")
        for (chat,) in db.execute("SELECT id FROM chats WHERE project=?", (project,)).fetchall():
            db.execute("DELETE FROM passages WHERE chat=?", (chat,))
            add(db, chat, 1)
        db.commit()
    if semantic.installed():
        while batch := pending(db, project):
            embed(db, project, batch, [])
    count, ready = db.execute(
        """SELECT count(*),total(ready) FROM passages p
        JOIN chats c ON c.id=p.chat WHERE c.project=?""",
        (project,),
    ).fetchone()
    return {"passages": count, "encoded": int(ready), "encoder": semantic.installed()}
