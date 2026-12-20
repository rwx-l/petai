"""Offline checks for the decision study. No model or archived chats required."""

import json

from cli import examples, metrics
from trial import METHODS, batches, prompt


def test_review_inputs() -> None:
    """Protect each evaluation from its answer and the other variant.

    Why: the two variants need different decisions given nearly identical evidence.
    How: inspect the records rendered for each method and compare with the fixtures.
    Covers: case coverage, disjoint pairs, matched batches and hidden answer fields.
    Not covered: model responses or generalisation to other projects.
    """
    groups = batches()
    assert len(groups) == 10
    assert sorted(c.identifier() for g in groups for c in g) == sorted(
        c.identifier() for c in examples()
    )
    for group in groups:
        assert len({c.pair for c in group}) == 5
        for method in METHODS:
            text = prompt(method, group)
            records = [json.loads(line) for line in text.splitlines() if line.startswith('{"id"')]
            assert records == [
                {
                    "id": case.identifier(),
                    "request": case.request,
                    "action": case.action,
                    "feedback": case.feedback,
                    "rule": case.rule,
                }
                for case in group
            ]
            assert all(c.reason not in text for c in group)


def test_pair_scoring() -> None:
    """Missing evidence and shared changes on controls affect different measures.

    Why: averaging over only successful calls can hide missing decisions.
    How: withhold one decision and propose a shared change on its local partner.
    Covers: fixed denominator, both-correct pairs and unnecessary interventions.
    Not covered: human judgement of a proposed skill's boundaries.
    """
    cases = examples()
    choices = {c.identifier(): c.label for c in cases}
    control = next(c for c in cases if c.label == "local")
    partner = next(c for c in cases if c.pair == control.pair and c != control)
    choices.pop(partner.identifier())
    choices[control.identifier()] = "create"
    result = metrics(cases, choices)
    assert result["correct"] == 48
    assert result["pairs"] == 24
    assert result["unwarranted_shared"] == 1
