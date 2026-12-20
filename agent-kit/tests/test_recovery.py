"""Recover reviews in a private test database with a substitute reviewer and clock.

No live host, account or provider connection participates in these tests.
"""

import json
import subprocess
from pathlib import Path

import pytest
from conftest import SESSION

from tailor import archive, automatic, bookmarks, traces
from tailor.recognition import Occasion
from tailor.review import Row


@pytest.fixture
def job(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.setenv("PATH", "")
    automatic.configure(True)
    with bookmarks.storage() as db:
        result = archive.append(
            db, str(Path.cwd()), "codex", SESSION, [{"event": "assistant", "text": "Chose red."}]
        )
    assert result is not None
    return result


def expire(delay: int) -> None:
    with bookmarks.storage() as db:
        db.execute("UPDATE reviews SET due=0")


def test_recover(job: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """An expired worker loses its claim and a temporary outage heals automatically.

    Why: the host can exit between the claim and the provider response.
    How: expire a lease, simulate a timeout and replay both deliveries.
    Covers: exclusivity, backoff, eventual success and one durable gap.
    Not covered: whether a provider bills a lost response.
    """
    calls = []

    def review(rows: list[Row], first: int) -> list[Occasion]:
        calls.append(rows)
        if len(calls) == 1:
            raise subprocess.TimeoutExpired("codex", 180)
        return [Occasion("behaviour", 1, 0, 5, 0, "Picked a colour", "Colour choice")]

    monkeypatch.setattr(automatic, "recognise", review)
    monkeypatch.setattr(automatic.time, "sleep", expire)
    assert automatic.claim(job) == 1
    assert automatic.claim(job) is None
    expire(0)
    automatic.work("next")
    automatic.run_review(job, 1)
    automatic.work(job)
    assert len(calls) == 2
    with bookmarks.storage() as db:
        assert list(map(tuple, db.execute("SELECT kind FROM gap_evidence"))) == [("behaviour",)]
        events = traces.read(db)
        assert len({s["trace_id"] for s in events}) == 1
        reviews = [
            (s["attempt"], s["outcome"], s["error"]) for s in events if s["name"] == "tailor.review"
        ]
        assert reviews == [(3, "done", ""), (2, "retry", "timeout")]
    assert json.loads(automatic.status())["reviews"] == {"done": 1}


def test_budget(job: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """A persistent failure exhausts a fixed attempt budget without leaking input.

    Why: a retry loop could consume plan usage indefinitely.
    How: time out all attempts and exercise both forms of the retry command.
    Covers: finite retries, preview, explicit resubmission and redacted status.
    Not covered: real wait times or provider quotas.
    """
    delays = []

    def wait(seconds: int) -> None:
        delays.append(seconds)
        expire(seconds)

    def offline(rows: list[Row], first: int) -> list[Occasion]:
        cmd = "private details"
        raise subprocess.TimeoutExpired(cmd, 180)

    monkeypatch.setattr(automatic, "recognise", offline)
    monkeypatch.setattr(automatic.time, "sleep", wait)
    monkeypatch.setattr(automatic, "launch", automatic.work)
    automatic.work(job)
    assert delays == [15, 90]
    assert json.loads(automatic.status())["errors"] == {"timeout": 1}
    assert json.loads(automatic.retry(apply=False)) == {"eligible": 1, "submitted": False}
    assert "private details" not in automatic.status()
    monkeypatch.setattr(automatic, "recognise", lambda rows, first: [])
    assert json.loads(automatic.retry(apply=True))["submitted"]
    assert json.loads(automatic.status())["reviews"] == {"done": 1}


def test_disable(job: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Turning capture off during backoff permanently cancels the pending job.

    Why: a later opt-in grants no permission to reprocess cancelled work.
    How: disable and enable while waiting to retry.
    Covers: cancellation of a sleeping worker and a later recovery scan.
    Not covered: a request already sent.
    """

    def disable(seconds: int) -> None:
        automatic.configure(False)
        automatic.configure(True)
        expire(seconds)

    def offline(rows: list[Row], first: int) -> list[Occasion]:
        raise OSError

    monkeypatch.setattr(automatic, "recognise", offline)
    monkeypatch.setattr(automatic.time, "sleep", disable)
    automatic.work(job)
    assert json.loads(automatic.status())["reviews"] == {"cancelled": 1}
    assert json.loads(automatic.retry(apply=False))["eligible"] == 0


def test_upgrade(rollout: Path) -> None:
    """Older queues upgrade without silently rerunning completed work.

    Why: existing installations hold history and reviews.
    How: open a database with the original six columns and a completed review.
    Covers: schema upgrade, preservation of status and idempotent reopening.
    Not covered: process failure during SQLite commit.
    """
    with bookmarks.storage() as db:
        db.execute("DROP TABLE reviews")
        db.execute("CREATE TABLE reviews(id, chat, first, last, created, status)")
        db.execute("INSERT INTO reviews VALUES ('old','demo',1,2,'date','done')")
    for _ in range(2):
        with bookmarks.storage() as db:
            assert tuple(db.execute("SELECT id,status,attempts,due FROM reviews").fetchone()) == (
                "old",
                "done",
                0,
                0,
            )
