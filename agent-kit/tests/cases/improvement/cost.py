"""Time database work separately from encoder startup on one repetitive log."""

import json
import sqlite3
import sys
from time import perf_counter

from tailor import archive, index, search, semantic
from tailor.review import Row


def measure(db: sqlite3.Connection, size: int) -> None:
    query = "deployment"
    vector, other = semantic.encode([query, "Verify before release"])
    for i in range(12):
        row: Row = {"event": "assistant", "text": query if i == 0 else "Verify before release"}
        archive.append(db, "p", "codex", str(i), [row] * (size if i == 0 else 1), history=True)
        db.commit()
        ids = [k for (k,) in db.execute("SELECT id FROM passages WHERE ready=0")]
        index.save(db, "p", ids, [vector if i == 0 else other] * len(ids))

    # Interleave the two paths. Exclude the first pair from the warm measurements.
    for trial in range(21):
        for limit in (0, 10):
            scope = search.Scope("p", chat_limit=limit)
            start = perf_counter()
            search.neighbors(db, scope, vector)
            middle = perf_counter()
            search.lexical(db, scope, query)
            end = perf_counter()
            if trial:
                result = {
                    "log": size,
                    "grouped": bool(limit),
                    "vector_ms": round((middle - start) * 1000, 3),
                    "words_ms": round((end - middle) * 1000, 3),
                }
                sys.stdout.write(json.dumps(result) + "\n")


if __name__ == "__main__":
    for length in (150, 10_000, 50_000):
        with sqlite3.connect(":memory:") as connection:
            connection.row_factory = sqlite3.Row
            archive.initialise_archive(connection)
            measure(connection, length)
