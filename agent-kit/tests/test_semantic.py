"""Test project and deletion boundaries for optional local semantic search.

Uses fixed vectors in an isolated archive. The independent benchmark runs the real encoder.
"""

import json
import struct
from pathlib import Path

import pytest

from tailor import archive, automatic, bookmarks, semantic
from tailor.recognition import Occasion
from tailor.review import Row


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


def test_long_chat_paraphrase(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Recall an old answer even when newer messages fill the entire review budget.

    Why: a paraphrase with no shared words can fall outside the recent history.
    How: give a question and an old answer the same vector among many distractions.
    Covers: semantic selection, stable numbering and updates in another chat in order.
    Not covered: actual embedding quality.
    """

    def encode(texts: list[str]) -> list[bytes]:
        return [
            struct.pack("<384f", *[1.0 if "bike" in t or "bicycle" in t else 0.0, *([0.0] * 383)])
            for t in texts
        ]

    monkeypatch.setattr(semantic, "encode", encode)
    monkeypatch.setattr(semantic, "installed", lambda: True)
    automatic.configure(True)
    history: list[dict[str, object]] = [
        {"event": "user", "text": "First request."},
        {"event": "assistant", "text": "Preferred transport?"},
        {"event": "user", "text": "Ride a bike."},
    ]
    history.extend({"event": "user", "text": "More material. " * 100} for _ in range(55))
    with bookmarks.storage() as db:
        archive.append(
            db,
            "demo",
            "claude",
            "older",
            [
                {"event": "user", "text": "Bicycle trips require a map."},
                {"event": "user", "text": "Bicycle trips no longer require a map."},
            ],
            history=True,
        )
        db.commit()
        archive.append(db, "demo", "codex", "active", history, history=True)
        db.commit()
        job = archive.append(
            db,
            "demo",
            "codex",
            "active",
            [*history, {"event": "assistant", "text": "Take a bicycle?"}],
        )
    assert job is not None
    requests = []

    def review(rows: list[Row], first: int) -> list[Occasion]:
        requests.append(rows)
        assert rows[0]["text"] == "Bicycle trips require a map."
        assert rows[1]["text"] == "Bicycle trips no longer require a map."
        assert rows[0]["other_chat"] == rows[1]["other_chat"]
        assert len(rows) < len(history)
        answer = next(n for n, r in enumerate(rows, 1) if r["text"] == "Ride a bike.")
        return [Occasion("behaviour", first, 0, 15, answer, "Transport", "Travel")]

    monkeypatch.setattr(automatic, "recognise", review)
    automatic.process(job)
    assert len(requests) == 1
    with bookmarks.storage() as db:
        result = db.execute("SELECT chat,answer_chat,answer_n FROM gap_evidence").fetchone()
        assert result["chat"] == result["answer_chat"]
        assert result["answer_n"] == 3
