"""Validate recognition against synthetic messages and model replies, without a provider."""

from collections.abc import Sequence

import pytest

from tailor.recognition import validate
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
