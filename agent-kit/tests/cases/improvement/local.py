"""Count bookmark destinations recovered from labels, without emitting private material."""

import json
import os
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from tailor import archive, memory, search
from tailor.project import project_root


def audit(db: sqlite3.Connection, project: str) -> Counter[str]:
    totals: Counter[str] = Counter()
    for item in memory.inventory(db, project):
        totals["chats"] += 1
        totals["unmarked"] += int(item["bookmarks"] == 0)
        totals["positions"] += item["marked_records"]
        totals["records"] += item["records"]
    marks = db.execute(
        """SELECT b.path,b.end,b.observation,b.sha256 FROM bookmarks b
        JOIN chats c ON b.path='archive:'||c.id AND c.project=b.project
        WHERE b.project=?""",
        (project,),
    )
    for path, end, observation, digest in marks:
        target = path.removeprefix("archive:")
        query = observation.partition(" (")[0]
        totals["labels"] += 1
        archive.read(db, target, end, digest)
        totals["verified"] += 1
        for distinct in (False, True):
            hits = search.find(db, project, query, mode="lexical", distinct_chats=distinct)
            records = {h["n"] for h in hits if h["chat"] == target}
            mode = "grouped" if distinct else "default"
            totals[mode + "_chat"] += int(bool(records))
            totals[mode + "_record"] += int(end in records)
    return totals


if __name__ == "__main__":
    base = Path(os.getenv("XDG_STATE_HOME", ""))
    if not base.is_absolute():
        base = Path.home() / ".local/state"
    path = base / "tailor/bookmarks.sqlite3"
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as connection:
        connection.row_factory = sqlite3.Row
        connection.execute("BEGIN")
        sys.stdout.write(json.dumps(audit(connection, str(project_root()))) + "\n")
