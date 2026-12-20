"""Upgrade a synthetic archive without reading user files or calling a provider."""

import sqlite3
from pathlib import Path

from tailor import archive


def test_upgrade(tmp_path: Path) -> None:
    """A saved assessment and a broken transcript can coexist after renaming concerns.

    Why: previous archives already use the name gaps for disconnected histories.
    How: open the old schema twice and follow the old IDs through the new tables.
    Covers: stable evidence, resolution, revision, project and history gap.
    Not covered: simultaneous processes refreshing an installed binary.
    """
    path = tmp_path / "upgrade.sqlite3"
    # A previous installation has vector-backed triggers. A fresh connection
    # must load their SQLite extension before renaming any table.
    with sqlite3.connect(path) as db:
        archive.initialise_archive(db)
        db.executescript("""
            DROP TABLE skill_gaps;
            DROP TABLE gap_evidence;
            DROP TABLE gap_resolutions;
        """)
    with sqlite3.connect(path) as db:
        db.executescript("""
            INSERT INTO gaps VALUES ('missing');
            CREATE TABLE concerns(id TEXT PRIMARY KEY,project TEXT,subject TEXT,status TEXT,
                successor TEXT,revision INTEGER);
            CREATE TABLE concern_evidence(id TEXT PRIMARY KEY,concern TEXT,chat TEXT,n INTEGER,
                start INTEGER,stop INTEGER,kind TEXT,label TEXT,relation TEXT,answer_chat TEXT,
                answer_n INTEGER, UNIQUE(concern,chat,n,start,stop,kind));
            CREATE TABLE concern_resolutions(concern TEXT,action TEXT,reason TEXT,at TEXT);
            INSERT INTO concerns VALUES ('g','demo','UTC','resolved',NULL,2);
            INSERT INTO concern_evidence VALUES ('e','g','chat',1,0,3,'expectation',
                'UTC','new',NULL,NULL);
            INSERT INTO concern_resolutions VALUES ('g','keep','Withdrawn','2026-01-01T00:00:00Z');
        """)
        archive.initialise_archive(db)
        db.commit()
        archive.initialise_archive(db)
        assert db.execute("SELECT chat FROM gaps").fetchall() == [("missing",)]
        assert db.execute("""SELECT g.id,g.project,g.subject,g.status,g.revision,e.id,r.reason
            FROM skill_gaps g JOIN gap_evidence e ON g.id=e.gap
            JOIN gap_resolutions r ON g.id=r.gap""").fetchall() == [
            ("g", "demo", "UTC", "resolved", 2, "e", "Withdrawn")
        ]
