"""Exercise a shortened host history and a long reply with isolated local storage.

A substitute reviewer and clock keep these tests offline and deterministic.
"""

import json
from pathlib import Path

import pytest

from tailor import archive, automatic, bookmarks
from tailor.recognition import Occasion
from tailor.review import Row
from tailor.windows import HISTORY, NEW, windows


def submit(rows: list[Row], *, history: bool = False) -> str | None:
    with bookmarks.storage() as db:
        return archive.append(db, "demo", "claude", "thread", rows, history=history)


def test_reconnect(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A shortened chat can continue from a unique, verified exchange.

    Why: the original context must survive host compaction, including delayed answers.
    How: offer a rewritten prefix, an incomplete overlap, a valid suffix and a retry.
    Covers: safe refusal, cumulative gap counts, recovery, linked prompts and no replay.
    Not covered: a host replacing all history with a summary.
    """
    monkeypatch.setenv("HOME", str(rollout.parent))
    automatic.configure(True)
    before: list[Row] = [
        {"event": "user", "text": "Initial request."},
        {"event": "assistant", "text": "Started."},
        {"event": "user", "text": "Export it."},
        {"event": "question", "text": "Compress?"},
        {"event": "assistant", "text": "Preparing."},
    ]
    tail: list[Row] = [
        {"event": "user", "text": "Yes", "in_reply_to": 2},
        {"event": "assistant", "text": "Chose gzip."},
    ]
    submit(before, history=True)
    assert json.loads(automatic.status())["capture"] == {}
    assert submit([{"event": "user", "text": "Changed."}, *before[1:], *tail]) is None
    assert submit(before[-1:] + tail) is None
    assert json.loads(automatic.status())["history_gaps"] == 1
    compact = before[2:] + tail
    job = submit(compact)
    assert job is not None
    assert submit(compact) is None
    assert submit(before) is None
    assert json.loads(automatic.status())["history_gaps"] == 0
    assert json.loads(automatic.status())["capture"] == {
        "claude": {"captured": 1, "history_gap": 2, "unchanged": 2}
    }
    with bookmarks.storage() as db:
        row = db.execute("SELECT * FROM reviews").fetchone()
        assert (row["first"], row["last"]) == (6, 7)
        assert archive.read(db, row["chat"], 5, list(archive.digests(before))[-1]) == before

    def review(rows: list[Row], first: int) -> list[Occasion]:
        assert first == 6
        assert rows[5]["in_reply_to"] == 4
        return [Occasion("behaviour", 7, 6, 10, 0, "Choose compression", "Compression")]

    monkeypatch.setattr(automatic, "recognise", review)
    automatic.process(job)
    with bookmarks.storage() as db:
        evidence = db.execute("SELECT chat,n FROM gap_evidence").fetchone()
        assert (evidence["chat"], evidence["n"]) == (row["chat"], 7)
        preview = json.dumps(
            archive.read(db, row["chat"], 7, list(archive.digests(before + tail))[-1])
        )
        assert "Initial request" in preview
        assert "Changed." not in preview
    automatic.forget(row["chat"], apply=True)
    with bookmarks.storage() as db:
        assert not db.execute("SELECT * FROM gap_evidence").fetchall()
        assert not db.execute("SELECT * FROM feedback").fetchall()


def test_ambiguous() -> None:
    """Common exchanges alone cannot identify a cut point.

    Why: matching the wrong turn would misstate evidence.
    How: repeat a short exchange twice before the new reply.
    Covers: rejecting ambiguous suffixes and one-sided matches.
    Not covered: unrelated hosts reusing the same ID.
    """
    pair: list[Row] = [
        {"event": "user", "text": "Continue"},
        {"event": "assistant", "text": "Done"},
    ]
    follow: list[Row] = [{"event": "assistant", "text": "Next"}]
    assert archive.reconnect(pair * 2, pair + follow) is None
    assert archive.reconnect(pair, pair[-1:] + follow) is None


def test_long_context() -> None:
    """An earlier answer and its replacement stay visible across a long gap.

    Why: stale answers can falsely make a clarification look redundant.
    How: separate an asynchronous exchange and an override with long progress reports.
    Covers: context budget, prompt renumbering, answer restoration and complete new text.
    Not covered: the model's judgement of the user's intent.
    """
    filler: Row = {"event": "assistant", "text": "Progress. " * 6000}
    prior: list[Row] = [
        {"event": "user", "text": "Original request."},
        filler,
        {"event": "question", "text": "Archive every export?"},
        {"event": "assistant", "text": "Checking."},
        {"event": "user", "text": "Yes", "in_reply_to": 3},
        filler,
        {"event": "user", "text": "Withdraw the archive default."},
        filler,
    ]
    question = "Archive this export?"
    (batch,) = windows([*prior, {"event": "assistant", "text": question}], len(prior) + 1)
    rows = batch.rows()
    assert sum(p.cost for p in batch.pieces) <= HISTORY + NEW
    assert rows[-1]["text"] == question
    assert any("Withdraw" in str(r["text"]) for r in rows)
    answer = next(n for n, r in enumerate(rows, 1) if r["text"] == "Yes")
    prompt = rows[answer - 1]["in_reply_to"]
    assert isinstance(prompt, int)
    assert rows[prompt - 1] == prior[2]
    mark = batch.restore(Occasion("repeated-question", batch.first, 0, 7, answer, "Archive"))
    assert (mark.record, mark.answer) == (9, 5)


def test_resume_parts(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Replaying after a timeout only sends the unfinished parts.

    Why: repeating successful calls spends plan usage and can change the result.
    How: split a Unicode edit and fail on the second request before recovering.
    Covers: exact offsets, retry reuse, complete coverage, atomic publication and cleanup.
    Not covered: losing a response before its local checkpoint.
    """
    automatic.configure(True)
    body = "+π = 1\n" * 1160
    job = submit([{"event": "edit", "text": body}])
    assert job is not None
    calls = []
    done = []

    def review(rows: list[Row], first: int) -> list[Occasion]:
        calls.append(first)
        if len(calls) == 2:
            raise OSError
        done.append(str(rows[first - 1]["text"]))
        return [Occasion("behaviour", first, 1, 2, 0, "Name variable", "Naming")]

    def resume(seconds: int) -> None:
        assert bookmarks.pending() == ""
        with bookmarks.storage() as db:
            db.execute("UPDATE reviews SET due=0")

    monkeypatch.setattr(automatic, "recognise", review)
    monkeypatch.setattr(automatic.time, "sleep", resume)
    automatic.process(job)
    assert calls == [1, 2, 2, 3]
    assert "".join(done) == body
    with bookmarks.storage() as db:
        results = db.execute("""SELECT e.start,e.stop,r.text FROM gap_evidence e
                               JOIN records r USING(chat,n) ORDER BY e.start""").fetchall()
        assert len(results) == len(done)
        for part, result in enumerate(results):
            start = sum(map(len, done[:part])) + 1
            assert (result["start"], result["stop"]) == (start, start + 1)
            assert result["text"] == body
        assert not db.execute("SELECT * FROM checkpoints").fetchall()
        assert db.execute("SELECT count(*) FROM skill_gaps").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM bookmarks").fetchone()[0] == 0


def test_stop_mid_review(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Disabling review stops the next request and discards unfinished work.

    Why: one authorisation controls all sections of a large reply.
    How: disable during a second request and then re-enable.
    Covers: lease cancellation, checkpoint cleanup and no partial publication.
    Not covered: cancellation at the provider.
    """
    automatic.configure(True)
    job = submit([{"event": "edit", "text": "a" * 12000}])
    assert job is not None
    calls = []

    def review(rows: list[Row], first: int) -> list[Occasion]:
        calls.append(first)
        if len(calls) == 2:
            automatic.configure(False)
            automatic.configure(True)
        return [Occasion("behaviour", first, 0, 1, 0, "Choose value", "Defaults")]

    monkeypatch.setattr(automatic, "recognise", review)
    automatic.process(job)
    assert len(calls) == 2
    assert bookmarks.pending() == ""
    with bookmarks.storage() as db:
        assert not db.execute("SELECT * FROM checkpoints").fetchall()
        assert not db.execute("SELECT * FROM skill_gaps").fetchall()
        assert db.execute("SELECT status FROM reviews").fetchone()[0] == "cancelled"
