"""Build a disposable million-record stress test. No private text or reviewer calls."""

import json
import sqlite3
from pathlib import Path
from time import perf_counter

from tailor import archive, bookmarks, index, semantic
from tailor.review import Row

HERE = Path(__file__).parent


def targets() -> list[list[str]]:
    base = json.loads((HERE.parent / "retrieval.json").read_text())
    cases = base + json.loads((HERE / "scopes.json").read_text())
    return list[list[str]](cases)


def build(db: sqlite3.Connection, chats: int) -> float:
    bookmarks.initialise(db)
    archive.initialise_archive(db)
    db.commit()
    for i, (prompt, answer, _, *revision) in enumerate(targets()):
        rows: list[Row] = [{"event": "question", "text": prompt}, {"event": "user", "text": answer}]
        rows.extend({"event": "user", "text": text} for text in revision)
        archive.append(db, "bench", "claude", str(i), rows, history=True)
        db.commit()
    # Save inference time by reusing the same 100 genuine vectors in every filler chat.
    rows = [
        {
            "event": ("user", "assistant", "edit")[i % 3],
            "text": f"Set thumbnail width to {i + 100} pixels for the gallery.",
        }
        for i in range(100)
    ]
    vectors = semantic.encode([str(row["text"]) for row in rows])
    start = perf_counter()
    for i in range(chats):
        archive.append(db, "bench", "codex", str(i), rows, history=True)
        ids = [n for (n,) in db.execute("SELECT id FROM passages ORDER BY id DESC LIMIT 100")]
        index.save(db, "bench", ids[::-1], vectors)
    return perf_counter() - start
