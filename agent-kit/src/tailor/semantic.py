"""Optional project-local sentence similarity for prior answer retrieval."""

import json
import math
import os
import re
import sqlite3
import struct
import subprocess
from pathlib import Path

from tailor.review import Row

VECTOR = struct.Struct("<384f")
ROOT = ".local/share/tailor/encoder"


def installed() -> bool:
    directory = Path.home() / ROOT
    return (directory / "encode.py").is_file() and (directory / "bin/python").is_file()


def encode(texts: list[str]) -> list[bytes]:
    directory = Path.home() / ROOT
    completed = subprocess.run(  # noqa: S603  # fixed local interpreter and script, input on stdin
        [directory / "bin/python", "-I", directory / "encode.py"],
        input=json.dumps(texts).encode(),
        env={"HOME": os.fspath(Path.home()), "HF_HUB_OFFLINE": "1", "RAYON_NUM_THREADS": "2"},
        cwd=directory,
        timeout=45,
        capture_output=True,
        check=True,
    )
    if len(completed.stdout) != len(texts) * VECTOR.size:
        message = "Unexpected encoder output size."
        raise ValueError(message)
    return [
        completed.stdout[i : i + VECTOR.size] for i in range(0, len(completed.stdout), VECTOR.size)
    ]


def questions(rows: list[Row]) -> list[str]:
    queries = []
    for row in rows:
        if row["event"] not in ("question", "assistant"):
            continue
        for sentence in re.split(r"(?<=[.!?。\uff1f])\s+|\n", str(row["text"])):
            if sentence.strip() and (
                row["event"] == "question" or any(c in sentence for c in "?\uff1f")
            ):
                queries.append(sentence[-1024:])
    return list(dict.fromkeys(queries))


def scores(db: sqlite3.Connection, rows: list[Row], candidates: list[sqlite3.Row]) -> list[float]:
    queries = questions(rows)
    empty = [0.0] * len(candidates)
    if not candidates or not queries or not installed():
        return empty
    missing = [c for c in candidates if c["vector"] is None]
    texts = [(c["prompt"] or "")[-600:] + " " + c["text"][:600] for c in missing]
    try:
        vectors = encode(queries + texts)
    except OSError, ValueError, subprocess.SubprocessError:
        # The optional helper can be removed independently. Lexical recall still works.
        return empty
    if missing:
        # Do not reinsert vectors for a chat deleted while the encoder ran.
        db.executemany(
            """INSERT OR IGNORE INTO minilm(chat,n,vector)
               SELECT chat,n,? FROM records WHERE chat=? AND n=?""",
            ((v, c["chat"], c["n"]) for v, c in zip(vectors[len(queries) :], missing, strict=True)),
        )
        db.commit()
    search = [VECTOR.unpack(v) for v in vectors[: len(queries)]]
    pending = iter(vectors[len(queries) :])
    results = []
    for candidate in candidates:
        blob = candidate["vector"]
        vector = VECTOR.unpack(next(pending) if blob is None else blob)
        results.append(max(math.sumprod(q, vector) for q in search))
    return results
