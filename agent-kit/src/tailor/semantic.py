"""Optional project-local sentence similarity for prior answer retrieval."""

import json
import os
import re
import struct
import subprocess
from pathlib import Path

from tailor.review import Row

VECTOR = struct.Struct("<384f")
ROOT = ".local/share/tailor/encoder"


def installed() -> bool:
    directory = Path.home() / ROOT
    return (directory / "encode.py").is_file() and (directory / "bin/python").is_file()


def encode(texts: list[str], *, timeout: float = 45) -> list[bytes]:
    directory = Path.home() / ROOT
    completed = subprocess.run(  # noqa: S603  # fixed local interpreter and script, input on stdin
        [directory / "bin/python", "-I", directory / "encode.py"],
        input=json.dumps(texts).encode(),
        env={
            "HOME": os.fspath(Path.home()),
            "HF_HUB_OFFLINE": "1",
            "RAYON_NUM_THREADS": "2",
            "OPENBLAS_NUM_THREADS": "1",
        },
        cwd=directory,
        timeout=timeout,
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
