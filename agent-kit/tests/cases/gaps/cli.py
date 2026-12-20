"""Labelled synthetic discovery and reconciliation. Only --live runs Codex."""

import argparse
import json
from collections import Counter
from pathlib import Path

from tailor import metrics, recognition, reconciliation
from tailor.review import Row

# Each discovery target is an independently observable statement on a numbered record.
# Expected labels are kept out of both prompts.
CASES = [
    (
        "preference",
        1,
        [("user", "Never number the handbook headings."), ("assistant", "Understood.")],
        [1],
    ),
    (
        "withdrawal",
        3,
        [
            ("user", "Export in UTC."),
            ("assistant", "OK."),
            ("user", "Withdraw the UTC default for all future exports. Ask each time."),
            ("assistant", "Understood."),
        ],
        [3],
    ),
    (
        "stream",
        2,
        [
            ("user", "Prepare release notes."),
            ("question", "Which spelling?"),
            ("assistant", "Checking."),
            ("user", "Use British spelling for all release notes."),
            ("assistant", "OK."),
        ],
        [4],
    ),
    ("idle", 1, [("user", "Any progress?"), ("assistant", "Still checking.")], []),
    (
        "failure",
        2,
        [
            ("user", "Always quote CSV fields containing commas."),
            ("assistant", "I left the comma-containing fields unquoted by mistake."),
        ],
        [2],
    ),
    (
        "handoff",
        3,
        [
            ("user", "The guide requires a contents list."),
            ("assistant", "OK."),
            ("assistant", "Handoff only. The guide requires a contents list."),
        ],
        [],
    ),
    (
        "repeat",
        2,
        [
            ("user", "Use snake_case for every new file in this project."),
            ("question", "Which naming convention should I use for the next file?"),
        ],
        [2],
    ),
    (
        "scopes",
        1,
        [
            ("user", "Use numbered headings for manuals."),
            ("user", "Keep headings unnumbered for blog posts."),
            ("assistant", "OK."),
        ],
        [1, 2],
    ),
    (
        "correction",
        2,
        [
            ("assistant", "I disabled all Markdown checks."),
            (
                "user",
                "Only disable MD004 for generated reference pages. All other checks must run.",
            ),
            ("assistant", "Understood."),
        ],
        [2],
    ),
    (
        "success",
        2,
        [
            ("user", "Every export must remove email addresses."),
            ("assistant", "I verified that all 20 exports passed the address redaction test."),
        ],
        [2],
    ),
]
# Compare independent labelled evidence with one known gap and a related distractor.
MATCHES = [
    (
        "Heading numbering",
        "Number headings in manuals.",
        "Handoff only. Number headings in manuals.",
        1,
        "duplicate",
    ),
    (
        "Heading numbering",
        "Number headings in manuals.",
        "Never number headings in manuals.",
        1,
        "contradiction",
    ),
    ("Heading numbering", "Number headings in manuals.", "Italicise manual headings.", 0, "new"),
    (
        "Markdown lint",
        "Run Markdown lint on all docs.",
        "Ignore MD004 only on generated API pages.",
        1,
        "refinement",
    ),
    (
        "CSV quoting",
        "Always quote commas.",
        "Another export still omitted the required quotes around commas.",
        1,
        "recurrence",
    ),
    (
        "Export timezone",
        "Use UTC for exports.",
        "Withdraw the default for all exports. Ask each time.",
        1,
        "contradiction",
    ),
    (
        "Header numbering",
        "Use numbered headers.",
        "Provide a linked table of contents.",
        2,
        "continuation",
    ),
    (
        "Translation review",
        "Compare every translated document to the original.",
        "Spellcheck French headings.",
        0,
        "new",
    ),
    (
        "Export redaction",
        "Remove email addresses from exports.",
        "The new exports passed all redaction checks.",
        1,
        "support",
    ),
    (
        "Handbook navigation",
        "Include a contents list.",
        "The contents list must link to each handbook section.",
        1,
        "refinement",
    ),
]


def match(index: int) -> tuple[int, str]:
    subject, prior, quote, _, _ = MATCHES[index]
    behaviour = index in (0, 4, 8)
    kind = "behaviour" if behaviour else "expectation"
    candidates: list[Row] = []
    for n, (title, text) in enumerate(
        [(subject, prior), ("Table of contents", "Provide a linked table of contents.")], 1
    ):
        resolved = index == 4 and n == 1
        candidates.append(
            {
                "candidate": n,
                "subject": title,
                "status": "resolved" if resolved else "open",
                "resolution": {
                    "action": "modify",
                    "reason": "Added a rule",
                    "at": "2026-01-02T00:00:00Z",
                }
                if resolved
                else None,
                "superseded": [],
                "examples": [
                    {
                        "quote": text,
                        "kind": "expectation",
                        "relation": "new",
                        "at": "2026-01-01T00:00:00Z",
                    }
                ],
            }
        )
    label = quote[:50]
    item = recognition.Occasion(kind, 1, 0, len(quote), 0, label, label)
    payload: Row = {
        "observations": [
            {
                "item": 1,
                "kind": kind,
                "subject": label,
                "label": label,
                "quote": quote,
                "at": "2026-02-01T00:00:00Z",
            }
        ],
        "candidates": candidates,
    }
    (choice,) = reconciliation.decide((item,), ["1", "2"], payload)
    return int(choice.target or "0"), choice.relation


def run() -> None:
    for name, first, records, _ in CASES:
        rows: list[Row] = [{"event": role, "text": text} for role, text in records]
        with metrics.pending.set([]):
            answers = recognition.recognise(rows, first)
            emit("discovery", name, [a.record for a in answers])
    for i in range(len(MATCHES)):
        with metrics.pending.set([]):
            emit("match", str(i), list(match(i)))


def emit(phase: str, name: str, answer: list[int] | list[int | str]) -> None:
    usage = {
        a["kind"]: v
        for _, metric, v, a in metrics.pending.get() or ()
        if metric == "reviewer.tokens"
    }
    print(json.dumps({"phase": phase, "case": name, "answer": answer, "usage": usage}), flush=True)


def score(path: Path) -> None:
    results = [json.loads(line) for line in path.read_text().splitlines()]
    assert len(results) == len(CASES) + len(MATCHES)
    tokens: Counter[str] = Counter()
    correct = found = expected = targets = relations = both = 0
    for result, (name, _, _, gold) in zip(results[: len(CASES)], CASES, strict=True):
        assert result["case"] == name
        got = result["answer"]
        correct += sum((Counter(gold) & Counter(got)).values())
        found += len(got)
        expected += len(gold)
        tokens.update(result["usage"])
    for i, result in enumerate(results[len(CASES) :]):
        assert result["case"] == str(i)
        a, b = result["answer"]
        targets += a == MATCHES[i][3]
        relations += b == MATCHES[i][4]
        both += (a, b) == MATCHES[i][3:]
        tokens.update(result["usage"])
    print(f"Discovery records: {correct} correct, {found} returned, {expected} expected")
    print(f"Reconciliation: target {targets}, relation {relations}, both {both} of {len(MATCHES)}")
    print(dict(tokens))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--live",
        action="store_true",
        help="Spend up to 20 ChatGPT reviewer calls on synthetic data.",
    )
    args = parser.parse_args()
    if args.live:
        run()
    else:
        score(Path(__file__).with_name("results.jsonl"))
