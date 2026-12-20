"""Keep skill gaps separate from gaps in transcript history."""

import sqlite3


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
