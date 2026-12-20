"""Project gaps reference archived evidence and retain operator decisions."""

import sqlite3
from datetime import UTC, datetime
from uuid import uuid7

from tailor import ReviewError, metrics
from tailor.review import Row

STATES = ("open", "resolved", "superseded")
OUTCOMES = ("keep", "modify", "split", "create", "project-specific")


def migrate(db: sqlite3.Connection) -> None:
    # The existing gaps table tracks missing transcript history.
    legacy = "SELECT 1 FROM sqlite_schema WHERE type='table' AND name='concerns'"
    if not db.execute(legacy).fetchone():
        return
    if not db.in_transaction:
        db.execute("BEGIN IMMEDIATE")
    if not db.execute(legacy).fetchone():
        return
    db.execute("ALTER TABLE concerns RENAME TO skill_gaps")
    db.execute("ALTER TABLE concern_evidence RENAME TO gap_evidence")
    db.execute("ALTER TABLE gap_evidence RENAME COLUMN concern TO gap")
    db.execute("ALTER TABLE concern_resolutions RENAME TO gap_resolutions")
    db.execute("ALTER TABLE gap_resolutions RENAME COLUMN concern TO gap")
    db.execute("DROP INDEX IF EXISTS concern_project")
    db.execute("DROP INDEX IF EXISTS by_concern")


def initialise(db: sqlite3.Connection) -> None:
    migrate(db)
    db.execute("""CREATE TABLE IF NOT EXISTS skill_gaps (
        id TEXT PRIMARY KEY, project TEXT NOT NULL, subject TEXT NOT NULL,
        status TEXT NOT NULL, successor TEXT, revision INTEGER DEFAULT 0
    )""")
    db.execute("CREATE INDEX IF NOT EXISTS gap_project ON skill_gaps(project,status)")
    db.execute("""CREATE TABLE IF NOT EXISTS gap_evidence (
        id TEXT PRIMARY KEY, gap TEXT NOT NULL, chat TEXT NOT NULL, n INTEGER NOT NULL,
        start INTEGER, stop INTEGER, kind TEXT, label TEXT, relation TEXT, answer_chat TEXT, answer_n INTEGER,
        UNIQUE(gap,chat,n,start,stop,kind)
    )""")
    db.execute("CREATE INDEX IF NOT EXISTS by_source_record ON gap_evidence(chat,n)")
    db.execute("""CREATE TABLE IF NOT EXISTS gap_resolutions (
        gap TEXT, action TEXT, reason TEXT, at TEXT NOT NULL
    )""")
    db.execute("CREATE INDEX IF NOT EXISTS by_gap ON gap_resolutions(gap)")


def inventory(db: sqlite3.Connection, project: str, status: str | None = None) -> list[Row]:
    return [
        dict(row)
        for row in db.execute(
            """SELECT c.id,c.subject,c.status,c.successor,count(e.id) AS evidence_count,
                      count(DISTINCT e.chat) AS chats
               FROM skill_gaps c LEFT JOIN gap_evidence e ON c.id=e.gap
               WHERE c.project=? AND (? IS NULL OR c.status=?) GROUP BY c.id ORDER BY c.id""",
            (project, status, status),
        )
    ]


def get(db: sqlite3.Connection, project: str, identifier: str) -> sqlite3.Row:
    row = db.execute(
        "SELECT id,subject,status,successor FROM skill_gaps WHERE project=? AND id=?",
        (project, identifier),
    ).fetchone()
    if not isinstance(row, sqlite3.Row):
        message = "Unknown gap in this project."
        raise ReviewError(message)
    return row


def detail(db: sqlite3.Connection, project: str, identifier: str) -> Row:
    item = get(db, project, identifier)
    evidence = db.execute(
        """SELECT e.id,e.kind,e.label,e.relation,e.chat,e.n AS record,e.start,e.stop,t.at,
                  r.event,e.answer_chat,e.answer_n,substr(r.text,e.start+1,e.stop-e.start) AS quote
           FROM gap_evidence e JOIN chats c ON c.id=e.chat
           JOIN records r ON r.chat=e.chat AND r.n=e.n
           LEFT JOIN times t ON t.chat=e.chat AND t.n=e.n
           WHERE e.gap=? AND c.project=? ORDER BY e.id""",
        (identifier, project),
    )
    history = db.execute(
        "SELECT action,reason,at FROM gap_resolutions WHERE gap=? ORDER BY rowid",
        (identifier,),
    )
    return {
        **dict(item),
        "evidence": [dict(r) for r in evidence],
        "history": [dict(r) for r in history],
    }


def create(db: sqlite3.Connection, project: str, subject: str) -> str:
    identifier = uuid7().hex
    db.execute(
        "INSERT INTO skill_gaps(id,project,subject,status) VALUES (?,?,?,'open')",
        (identifier, project, subject),
    )
    metrics.record(db, "gap.change", action="opened")
    return identifier


def transition(
    db: sqlite3.Connection,
    identifier: str,
    status: str,
    action: str,
    reason: str,
    successor: str | None = None,
) -> None:
    if not reason.strip():
        message = "Provide a reason for the change."
        raise ReviewError(message)
    db.execute(
        "UPDATE skill_gaps SET status=?,successor=?,revision=revision+1 WHERE id=?",
        (status, successor, identifier),
    )
    db.execute(
        "INSERT INTO gap_resolutions(gap,action,reason,at) VALUES (?,?,?,?)",
        (identifier, action, reason, datetime.now(UTC).isoformat()),
    )
    if action not in ("merged-from", "split-from"):
        metrics.record(db, "gap.change", action=action)


def resolve(
    db: sqlite3.Connection, project: str, identifier: str, outcome: str, reason: str
) -> None:
    db.execute("BEGIN IMMEDIATE")
    if outcome not in OUTCOMES or get(db, project, identifier)["status"] != "open":
        message = "Only an open gap can receive an assessment."
        raise ReviewError(message)
    transition(db, identifier, "resolved", outcome, reason)


def forget(db: sqlite3.Connection, chat: str) -> None:
    db.execute(
        "UPDATE gap_evidence SET answer_chat=NULL,answer_n=NULL WHERE answer_chat=?", (chat,)
    )
    affected = list(db.execute("SELECT DISTINCT gap FROM gap_evidence WHERE chat=?", (chat,)))
    db.execute("DELETE FROM gap_evidence WHERE chat=?", (chat,))
    for (identifier,) in affected:
        if db.execute("SELECT 1 FROM gap_evidence WHERE gap=?", (identifier,)).fetchone():
            db.execute("UPDATE skill_gaps SET revision=revision+1 WHERE id=?", (identifier,))
        else:
            db.execute("DELETE FROM gap_resolutions WHERE gap=?", (identifier,))
            db.execute("DELETE FROM skill_gaps WHERE id=?", (identifier,))
            db.execute(
                """UPDATE skill_gaps SET successor=NULL,status='open',revision=revision+1
                          WHERE successor=?""",
                (identifier,),
            )


def merge(db: sqlite3.Connection, project: str, identifier: str, target: str, reason: str) -> None:
    db.execute("BEGIN IMMEDIATE")
    source = get(db, project, identifier)
    destination = get(db, project, target)
    if identifier == target or "superseded" in (source["status"], destination["status"]):
        message = "Select two different gaps that have not been superseded."
        raise ReviewError(message)
    # Keep the original evidence and decisions readable under their old ID.
    db.execute(
        """INSERT OR IGNORE INTO gap_evidence
        SELECT lower(hex(randomblob(16))),?,chat,n,start,stop,kind,label,relation,answer_chat,answer_n
        FROM gap_evidence WHERE gap=?""",
        (target, identifier),
    )
    db.execute(
        "UPDATE skill_gaps SET successor=?,revision=revision+1 WHERE successor=?",
        (target, identifier),
    )
    transition(db, identifier, "superseded", "merged-into", reason, target)
    transition(db, target, destination["status"], "merged-from", f"{identifier} {reason}")


def split(
    db: sqlite3.Connection,
    project: str,
    identifier: str,
    subject: str,
    evidence: list[str],
    reason: str,
) -> str:
    db.execute("BEGIN IMMEDIATE")
    source = get(db, project, identifier)
    if source["status"] == "superseded" or not subject.strip() or len(subject) > 100:
        message = "Choose a current gap and a subject of 1 to 100 characters."
        raise ReviewError(message)
    known = {r[0] for r in db.execute("SELECT id FROM gap_evidence WHERE gap=?", (identifier,))}
    if not evidence or not set(evidence) < known:
        message = "Select some, but not all, evidence IDs from this gap."
        raise ReviewError(message)
    child = create(db, project, subject.strip())
    db.executemany("UPDATE gap_evidence SET gap=? WHERE id=?", [(child, i) for i in evidence])
    transition(db, identifier, source["status"], "split-off", f"{child} {reason}")
    transition(db, child, "open", "split-from", f"{identifier} {reason}")
    return child
