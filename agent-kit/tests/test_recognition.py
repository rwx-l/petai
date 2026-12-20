"""Validate recognition against synthetic messages and model replies, without a provider."""

from collections.abc import Sequence

import pytest
from cases.legacy_recognition import validate

from tailor.review import Row


@pytest.fixture
def exchange() -> list[Row]:
    return [
        {"event": "user", "text": "Use UTC for every export."},
        {"event": "assistant", "text": "Assuming sorted input, I chose one pass."},
        {"event": "question", "text": "Which time zone for the next export?"},
        {"event": "user", "text": "UTC."},
    ]


def test_evidence(exchange: list[Row]) -> None:
    """A choice, an assumption and an answered question keep distinct anchors.

    Why: the same reply can include several things a reviewer needs to see.
    How: give the validator a duplicate and out-of-order evidence.
    Covers: deduplication, order, support for a paraphrase, distinct points in one reply.
    Not covered: the quality of live recognition.
    """
    choice = ["decision", 2, "chose one pass", 0, ""]
    question = ["repeated-question", 3, "Which time zone", 1, "Use UTC"]
    assumption = ["assumption", 2, "Assuming sorted input", 0, ""]
    marks = validate(exchange, 1, response(question, choice, assumption, choice))
    assert [(m.kind, m.record, m.start, m.answer) for m in marks] == [
        ("assumption", 2, 0, 0),
        ("decision", 2, 25, 0),
        ("repeated-question", 3, 0, 1),
    ]


def response(*items: Sequence[object]) -> Row:
    fields = ["kind", "record", "quote", "answer", "answer_quote"]
    return {"occasions": [dict(zip(fields, item, strict=True)) for item in items]}


@pytest.mark.parametrize(
    "item",
    [
        ["decision", 1, "Use UTC", 0, ""],
        ["decision", 3, "Which time zone", 0, ""],
        ["decision", 2, "not in the reply", 0, ""],
        ["decision", 2, "", 0, ""],
        ["decision", -1, "Which", 0, ""],
        ["decision", 5, "UTC", 0, ""],
        ["repeated-question", 3, "Which time zone", 0, ""],
        ["repeated-question", 3, "Which time zone", 1, "invented"],
        ["repeated-question", 3, "Which time zone", 2, "one pass"],
        ["repeated-question", 3, "Which time zone", 4, "UTC"],
        ["repeated-question", 3, "Which time zone", True, "UTC"],
    ],
)
def test_reject_unsupported(exchange: list[Row], item: list[object]) -> None:
    """The reviewer cannot invent evidence, select a future answer or cite itself.

    Why: saving an ungrounded model claim would pollute the review queue.
    How: break one part of the supporting evidence.
    Covers: record bounds, speakers, order, exact quotations and integer types.
    Not covered: whether two genuine excerpts have the same meaning.
    """
    assert validate(exchange, 1, response(item)) == []


def test_new_records_only(exchange: list[Row]) -> None:
    """A later review cannot create new choices in an old reply.

    Why: the model sees the whole conversation again on each turn.
    How: include one earlier choice and a new question in the same response.
    Covers: only the new question survives with its old answer.
    Not covered: merging the same choice restated in new words.
    """
    marks = validate(
        exchange,
        3,
        response(
            ["decision", 2, "one pass", 0, ""],
            ["repeated-question", 3, "Which time zone", 1, "Use UTC"],
        ),
    )
    assert [(m.record, m.answer) for m in marks] == [(3, 1)]


def test_occurrences() -> None:
    """Two identical questions and two choices in one assignment all survive.

    Why: a unique-quote requirement used to drop real repeats and collapse choices.
    How: provide occurrence numbers, a retry and two labels for one expression.
    Covers: independent anchors, deduplication and invalid occurrence rejection.
    Not covered: whether the model labels each choice correctly.
    """
    rows: list[Row] = [
        {"event": "user", "text": "Use UTC."},
        {"event": "assistant", "text": "Zone? Zone?"},
        {"event": "edit", "text": "result = []"},
    ]
    question = {
        "record": 2,
        "kind": "repeated-question",
        "quote": "Zone?",
        "answer": 1,
        "answer_quote": "UTC",
    }
    choice = {
        "record": 3,
        "kind": "decision",
        "quote": "[]",
        "answer": 0,
        "answer_quote": "",
        "occurrence": 1,
    }
    items = [{**question, "occurrence": i} for i in [1, 2, 2, 0, 3, True]]
    items.extend([{**choice, "label": s} for s in ["Use list", "Start empty", "Use list"]])
    marks = validate(rows, 2, {"occasions": items})
    assert [(m.record, m.start) for m in marks] == [(2, 0), (2, 6), (3, 9), (3, 9)]


def test_clarification() -> None:
    """The decision category cannot bypass the earlier-answer requirement.

    Why: a model sometimes calls asking an ordinary clarification a choice.
    How: label a question and a genuine implementation choice as decisions.
    Covers: rejection of the question and retention of nearby evidence.
    Not covered: deciding which earlier answers still apply.
    """
    rows: list[Row] = [{"event": "assistant", "text": "Which timezone? I chose a table."}]
    marks = validate(
        rows,
        1,
        response(["decision", 1, "Which timezone?", 0, ""], ["decision", 1, "a table", 0, ""]),
    )
    assert [(m.start, m.end) for m in marks] == [(24, 31)]
