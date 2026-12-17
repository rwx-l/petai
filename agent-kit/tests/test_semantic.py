"""Test project and deletion boundaries for optional local semantic search.

Uses fixed vectors in an isolated archive. The independent benchmark runs the real encoder.
"""

import json
import struct
from pathlib import Path

import pytest

from tailor import archive, automatic, bookmarks, semantic


def test_local_search(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Retrieve a paraphrased answer without sending foreign chats to the encoder.

    Why: a new question can have no words in common with the older exchange.
    How: supply two matching vectors and a much older lexical distraction.
    Covers: candidate ranking, local cache reuse, project isolation and erasure.
    Not covered: model accuracy on unseen pairs.
    """
    batches = []

    def encode(texts: list[str]) -> list[bytes]:
        batches.append(texts)
        return [
            struct.pack("<384f", *[1.0 if "bike" in t or "bicycle" in t else 0.0, *([0.0] * 383)])
            for t in texts
        ]

    monkeypatch.setattr(semantic, "encode", encode)
    monkeypatch.setattr(semantic, "installed", lambda: True)
    automatic.configure(True)
    with bookmarks.storage() as db:
        for i, (project, answer) in enumerate(
            [("foreign", "Hidden"), ("here", "Ride a bike."), ("here", "Wear a helmet.")]
        ):
            archive.append(
                db, project, "claude", str(i), [{"event": "user", "text": answer}], history=True
            )
            db.commit()
        rows: list[dict[str, object]] = [{"event": "question", "text": "Take a bicycle?"}]
        job = archive.append(db, "here", "codex", "new", rows)
        db.commit()
        review = db.execute(
            "SELECT reviews.*,chats.project FROM reviews JOIN chats ON chat=chats.id WHERE reviews.id=?",
            (job,),
        ).fetchone()
        for _ in range(2):
            matches = archive.related(db, review, rows)
            assert [r["text"] for r in matches] == ["Ride a bike."]
        assert db.execute("SELECT count(*) FROM minilm").fetchone()[0] == 2
        chat = matches[0]["chat"]
    assert "Hidden" not in json.dumps(batches)
    assert batches[1] == ["Take a bicycle?"]
    automatic.forget(chat, apply=True)
    with bookmarks.storage() as db:
        assert db.execute("SELECT count(*) FROM minilm WHERE chat=?", (chat,)).fetchone()[0] == 0
