"""Search archived synthetic conversations without any host or model requests.

In-memory databases isolate projects. The separate benchmark exercises MiniLM at scale.
"""

import json
import os
import sqlite3
from pathlib import Path

import pytest

from tailor import archive, automatic, bookmarks, index, memory, search
from tailor.review import Row


def test_reference() -> None:
    """A small choice inside a long unmarked edit retains its location and context.

    Why: compaction and a later chat must not hide the original decision.
    How: ingest an edit twice and the same identifier in a different project.
    Covers: literal matching, record numbers, original text, offsets and project scope.
    Not covered: semantic ranking and dates.
    """
    edit = "+allow = False\n" * 300 + "+auth_timeout = 13\n" + "+pass\n" * 100
    rows: list[Row] = [
        {"event": "user", "text": "Require authentication."},
        {"event": "edit", "text": edit},
    ]
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        for project in ("here", "here", "away"):
            archive.append(db, project, "codex", "old", rows, history=True)
            db.commit()

        # The result is a citation into the retained record, even at a chunk boundary.
        (hit,) = search.find(db, "here", "auth_timeout", mode="exact")
        assert (hit["n"], hit["start"], hit["stop"]) == (2, 4501, 4513)
        assert hit["chat"] == db.execute("SELECT id FROM chats WHERE project='here'").fetchone()[0]


def test_withdrawal() -> None:
    """An answer is evidence, even when the next user message withdraws it.

    Why: a reviewer needs both statements before calling a question redundant.
    How: ask again after a terse cancellation with no shared vocabulary.
    Covers: the two messages reach automatic review within the same boundary.
    Not covered: whether the reviewer interprets the cancellation correctly.
    """
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        db.execute("INSERT INTO automatic VALUES(1)")
        db.commit()
        earlier: list[Row] = [
            {"event": "question", "text": "Publish the specification?"},
            {"event": "user", "text": "Yes."},
            {"event": "user", "text": "Forget my last answer."},
        ]
        archive.append(db, "here", "codex", "one", earlier, history=True)
        db.commit()
        query: list[Row] = [{"event": "question", "text": "Publish the specification?"}]
        archive.append(db, "here", "codex", "two", query)
        db.commit()
        job = db.execute(
            "SELECT reviews.*,project FROM reviews JOIN chats ON chats.id=chat"
        ).fetchone()
        assert [r["text"] for r in archive.related(db, job, query)] == [
            "Yes.",
            "Forget my last answer.",
        ]


def test_time_and_rebuild() -> None:
    """Time filters use source time even when imports arrive out of order.

    Why: a late import must not imply a recent change of mind.
    How: rebuild two dated preferences and an undated reply, then filter a UTC day.
    Covers: timezone normalization, inclusive start, exclusive end and unknown time.
    Not covered: choosing which preference applies.
    """
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        for i, at in enumerate(["2026-03-02T00:00:00Z", "2026-03-01T08:00:00+08:00", None]):
            archive.append(
                db,
                "demo",
                "codex",
                str(i),
                [{"event": "user", "text": f"Release {i}", "at": at}],
                history=True,
            )
            db.commit()
        index.build(db, "demo", rebuild=True)
        hits = search.find(
            db, "demo", "Release", mode="exact", since="2026-03-01", until="2026-03-02"
        )
        assert [h["text"] for h in hits] == ["Release 1"]


def test_context() -> None:
    """An indirect task result links to its constraints, alternatives and reversal.

    Why: a ticket may only be named once in the discussion.
    How: request context around the chosen implementation without any bookmark.
    Covers: evidence order and truthful uncertainty for missing dates.
    Not covered: deriving the scope of a preference from prose.
    """
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        rows: list[Row] = [
            {"event": "user", "text": "T008 needs offline operation."},
            {"event": "assistant", "text": "Use SQLite instead of a remote server."},
            {"event": "edit", "text": "+db = sqlite3.connect(path)"},
            {"event": "user", "text": "Drop the offline restriction."},
        ]
        archive.append(db, "demo", "claude", "only", rows, history=True)
        db.commit()
        (hit,) = search.find(db, "demo", "SQLite", mode="exact")
        context = search.context(db, "demo", hit)
        assert [item["text"] for item in context] == [r["text"] for r in rows]
        assert [item["at"] for item in context] == [None] * 4


def test_preflight(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A host receives only earlier evidence from its own enabled project.

    Why: text inserted before the host runs may reach its model provider.
    How: use two checkouts and exercise opt-out, deletion and disabled states.
    Covers: bounded host input, project isolation, removal and no new review.
    Not covered: the host's trust dialog and provider behaviour.
    """
    monkeypatch.setenv("HOME", str(rollout.parent))
    project = str(Path.cwd())
    automatic.configure(True)
    payload: Row = {
        "cwd": project,
        "hook_event_name": "UserPromptSubmit",
        "prompt": "Which compression?",
    }
    for root, answer in ((project, "compression gzip"), ("other", "compression foreign")):
        with bookmarks.storage() as db:
            archive.append(
                db, root, "claude", "thread", [{"event": "user", "text": answer}], history=True
            )
    delivered = memory.hook("codex", payload)
    assert "compression gzip" in delivered
    assert "foreign" not in delivered
    assert json.loads(automatic.status())["reviews"] == {}

    # Disabling capture and the host history switch both suppress preflight.
    automatic.configure(False)
    assert memory.hook("claude", payload) == "{}"
    automatic.configure(True)
    config = Path(os.environ["CODEX_HOME"]) / "config.toml"
    config.write_text('[history]\npersistence="none"')
    assert memory.hook("codex", payload) == "{}"

    with bookmarks.storage() as db:
        chat = db.execute("SELECT id FROM chats WHERE project=?", (project,)).fetchone()[0]
    automatic.forget(chat, apply=True)
    assert memory.hook("claude", payload) == "{}"
    with bookmarks.storage() as db:
        assert search.find(db, project, "compression", mode="exact") == []


def test_discover(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Recurring unbookmarked questions are inspection leads with their original IDs.

    Why: an unknown habit cannot be found by searching for a known bookmark label.
    How: repeat the same question across chats and include a similar foreign project.
    Covers: grouping without a query, counts, evidence and scope.
    Not covered: whether the repeated question was justified.
    """
    monkeypatch.setenv("HOME", str(rollout.parent))
    with bookmarks.storage() as db:
        for project, session in (("p", "a"), ("p", "b"), ("other", "c")):
            archive.append(
                db,
                project,
                "codex",
                session,
                [{"event": "question", "text": "What retention period?"}],
                history=True,
            )
            db.commit()
        (lead,) = memory.discover(db, "p", 10)
        assert (lead["chats"], lead["count"]) == (2, 2)
        assert {r["chat"] for r in objlist(lead["support"])} == {
            k for (k,) in db.execute("SELECT id FROM chats WHERE project='p'")
        }


def objlist(value: object) -> list[Row]:
    assert isinstance(value, list)
    return list[Row](value)


def test_future_and_relink(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A late answer link can correct the prompt but a future reply stays out.

    Why: delayed worker retries should never cite the answer to a later question.
    How: correct an adjacent prompt on redelivery and add another answer after queueing.
    Covers: stale lexical terms, corrected pairing, review boundary and following context.
    Not covered: time skew between different host machines.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        db.execute("INSERT INTO automatic VALUES(1)")
        db.commit()
        rows: list[Row] = [
            {"event": "question", "text": "Publish?"},
            {"event": "question", "text": "Delete?"},
            {"event": "user", "text": "Yes"},
        ]
        archive.append(db, "p", "codex", "old", rows, history=True)
        db.commit()
        query: list[Row] = [{"event": "question", "text": "Publish?"}]
        archive.append(db, "p", "codex", "new", query)
        db.commit()
        rows[2]["in_reply_to"] = 1
        archive.append(
            db,
            "p",
            "codex",
            "old",
            [*rows, {"event": "user", "text": "Publish later."}],
            history=True,
        )
        db.commit()
        job = db.execute(
            "SELECT reviews.*,project FROM reviews JOIN chats ON chats.id=chat"
        ).fetchone()
        assert [(r["prompt"], r["text"]) for r in archive.related(db, job, query)] == [
            ("Publish?", "Yes")
        ]
        assert search.find(db, "p", "Delete", mode="lexical", event="user") == []


def test_rebuild_during_inference(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An obsolete encoder result cannot overwrite a rebuilt or deleted record.

    Why: inference releases the write lock while an operator may purge history.
    How: rebuild between selecting an encoder batch and saving its vectors.
    Covers: stale IDs, preserved lexical data and clean vector deletion.
    Not covered: a worker crash inside a filesystem commit.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        archive.append(
            db, "here", "codex", "one", [{"event": "edit", "text": "unique_name"}], history=True
        )
        db.commit()
        (old,) = index.pending(db, "here")
        index.build(db, "here", rebuild=True)
        (new,) = index.pending(db, "here")
        index.save(db, "here", [old["id"]], [bytes(1536)])
        assert db.execute("SELECT count(*) FROM signs").fetchone()[0] == 0
        index.save(db, "here", [new["id"]], [bytes(1536)])
        assert db.execute("SELECT count(*) FROM signs").fetchone()[0] == 1
        assert len(search.find(db, "here", "unique_name", mode="exact")) == 1
        db.execute("DELETE FROM records")
        for statement in (
            "SELECT count(*) FROM signs",
            "SELECT count(*) FROM minilm",
            "SELECT count(*) FROM words",
        ):
            assert db.execute(statement).fetchone()[0] == 0


def test_recall_ticket(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ticket lookup offers possible links even when a second chat omits the ID.

    Why: the implementation discussion can continue in another session.
    How: give two chats a shared technical topic and only one a ticket number.
    Covers: related evidence, project scope and verified reopening of original records.
    Not covered: confirming that an inferred connection belongs to the ticket.
    """
    monkeypatch.setenv("HOME", str(rollout.parent))
    with bookmarks.storage() as db:
        for project, session, text in (
            ("p", "one", "T008 preserve authentication cookies"),
            ("p", "two", "Rotate authentication cookies"),
            ("other", "third", "Remove authentication cookies"),
        ):
            archive.append(
                db, project, "codex", session, [{"event": "user", "text": text}], history=True
            )
            db.commit()
        output = memory.recall(db, "p", "T008", "hybrid", 10)
        (inferred,) = objlist(output["possible_connections"])
        assert inferred["session"] == "two"
        chat = str(inferred["chat"])
        evidence = memory.evidence(db, "p", chat, 1)
        assert objlist(evidence["records"])[0]["text"] == "Rotate authentication cookies"


def test_delayed_context(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Preflight pairs a question with its linked answer over an unrelated update.

    Why: an intervening user turn could reverse the apparent meaning.
    How: insert an asynchronous reply three records later and search for its question.
    Covers: citation and answer selection in the actual preflight excerpts.
    Not covered: a missing host link and a reply outside the permitted history.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    rows: list[Row] = [
        {"event": "question", "text": "Publish the handbook?"},
        {"event": "user", "text": "I am still considering it."},
        {"event": "assistant", "text": "Waiting."},
        {"event": "user", "text": "No.", "in_reply_to": 1},
    ]
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        archive.append(db, "p", "codex", "first", rows, history=True)
        db.commit()
        notes = memory.suggestions(db, "p", "Publish handbook?")
        question = next(note for note in notes if note["record"] == 1)
        assert question["following"] == {"record": 4, "at": None, "text": "No."}


def test_late_identifier(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Preflight shows the matching code and its original offset.

    Why: a citation to the beginning of a long passage can hide a small edit.
    How: put the only occurrence of a symbol past the excerpt limit.
    Covers: the visible value and the reported position in the archived text.
    Not covered: paraphrases without a shared identifier.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    text = "+pass\n" * 80 + "+auth_timeout = 13\n" + "+pass\n" * 40
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        archive.append(db, "p", "codex", "old", [{"event": "edit", "text": text}], history=True)
        db.commit()
        (note,) = memory.suggestions(db, "p", "What is auth_timeout?")
        assert "+auth_timeout = 13" in str(note["text"])
        start = note["start"]
        assert isinstance(start, int)
        assert text[start:].startswith(str(note["text"]).strip("…"))


def test_labelled_answers() -> None:
    """Keep labelled answer coverage in the regular offline test suite.

    Why: changes to ranking and excerpt selection can silently reduce recall.
    How: search all labelled exchanges in one archive with competing answers.
    Covers: literal lookup everywhere and preflight with an installed MiniLM helper.
    Not covered: million-record latency, the reviewer or private conversations.
    """
    folder = Path(__file__).parent / "cases"
    cases = json.loads((folder / "retrieval.json").read_text())
    cases.extend(json.loads((folder / "index/scopes.json").read_text()))
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        for i, (question, answer, _, *later) in enumerate(cases):
            rows: list[Row] = [
                {"event": "question", "text": question},
                {"event": "user", "text": answer},
            ]
            rows.extend({"event": "user", "text": text} for text in later)
            archive.append(db, "demo", "claude", str(i), rows, history=True)
            db.commit()
        indexed = index.build(db, "demo")
        recovered = 0
        for i, (_, answer, query, *later) in enumerate(cases):
            (hit,) = search.find(db, "demo", answer, mode="exact")
            assert (hit["session"], hit["n"]) == (str(i), 2)
            if indexed["encoder"]:
                citations = set()
                for note in memory.suggestions(db, "demo", query):
                    if note["chat"] == hit["chat"]:
                        citations.add(note["record"])
                        following = note.get("following")
                        if isinstance(following, dict):
                            citations.add(following["record"])
                recovered += 2 in citations
                if later:
                    assert {2, 3} <= citations
        if indexed["encoder"]:
            assert recovered >= 0.95 * len(cases)
