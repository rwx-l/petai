"""Render blind synthetic decision batches locally. Never contacts a provider."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from cli import LABELS, Case, examples, metrics

from tailor.review import REQUEST

METHODS = ("skill", "preview", "structured")
SKILL = Path(__file__).resolve().parents[4] / ".agents/skills/kitted-tailor/SKILL.md"
CHECK = """
Check the boundaries of the current inventory before choosing.
What was requested, and what still applies after feedback? Separate a lasting
site constraint from a one-off request. Set site values aside. Would literal
compliance with today's instructions still leave a reusable gap? A correct
result can mask a faulty rule. If a shared issue and a local value coexist,
address the shared issue first and preserve the exception locally.
Compare responsibilities. For work already in scope, distinguish competing
setups from a missing step. For uncovered work, check for a reusable task
before adding a skill. Test your choice against its closest alternative.
"""
FORMAT = """
Review five independent synthetic projects. Each line is a separate project.
Its entire skill inventory is record 4. Do not use tools or cross projects.
1=request, 2=agent action, 3=later user feedback, 4=current guidance.
Return one primary recommendation per id. Use keep, modify, split, create,
local (project-specific), or defer (insufficient evidence). Give a concise
finding with record references and the proposal details required by your
instructions. Aim for at most 140 words per project. No changes are authorised.
"""
SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["reviews"],
    "properties": {
        "reviews": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["id", "choice", "finding"],
                "properties": {
                    "id": {"type": "string"},
                    "choice": {"type": "string", "enum": [*LABELS, "defer"]},
                    "finding": {"type": "string"},
                },
            },
        }
    },
}


def batches() -> list[list[Case]]:
    cases = examples()
    groups = []
    for half in (cases[:25], cases[25:]):
        ordered = sorted(half, key=Case.identifier)
        groups.extend(ordered[i : i + 5] for i in range(0, 25, 5))
    return groups


def prompt(method: str, batch: list[Case]) -> str:
    instructions = {
        "skill": SKILL.read_text(),
        "preview": REQUEST,
        "structured": REQUEST + "\n" + CHECK,
    }
    records = [json.dumps({"id": c.identifier(), **c.evidence()}) for c in batch]
    return instructions[method] + "\n" + FORMAT + "\n".join(records) + "\n"


def score(directory: Path) -> None:
    """Verify the prompts and score each arm against every case, including missing ones."""
    groups = batches()
    rows = [json.loads(line) for line in (directory / "reviews.jsonl").read_text().splitlines()]
    runs = {row["batch"]: row for row in rows}
    assert len(rows) == len(runs)
    for line in (directory / "rejected.jsonl").read_text().splitlines():
        attempt = json.loads(line)
        assert attempt["returncode"] != 0
        assert not attempt["reviews"]
        assert attempt["sha256"] == runs[attempt["batch"]]["sha256"]
    audit = json.loads((directory / "scope.json").read_text())
    for method in METHODS:
        predictions: dict[str, str] = {}
        unavailable = []
        proposals = set()
        for i, batch in enumerate(groups):
            run = runs.pop(f"{method}-{i}", None)
            if run is None:
                unavailable.append(i)
                continue
            digest = hashlib.sha256(prompt(method, batch).encode()).hexdigest()
            assert run["sha256"] == digest, "Reproduce with the tested instructions"
            if run["returncode"] or not run["reviews"]:
                unavailable.append(i)
                continue
            remaining = {c.identifier() for c in batch}
            for review in run["reviews"]:
                key = review["id"]
                remaining.remove(key)
                choice = review["choice"]
                assert choice in (*LABELS, "defer")
                assert review["finding"].strip()
                predictions[key] = choice
                if choice in ("split", "create"):
                    proposals.add(key)
        # Scope is judged from the actual text, independently of label accuracy.
        decisions = audit[method]
        assert decisions.keys() == proposals
        assert all(isinstance(value, str) and value.strip() for value in decisions.values())
        incomplete = {k: v for k, v in decisions.items() if v != "pass"}
        totals = metrics(examples(), predictions)
        result = {
            "method": method,
            **totals,
            "passed": (
                totals["correct"] >= 45
                and min(totals["recall_counts"].values()) >= 8
                and totals["unwarranted_shared"] == 0
                and not incomplete
            ),
            "unavailable_batches": unavailable,
            "proposals": len(proposals),
            "incomplete": incomplete,
        }
        sys.stdout.write(json.dumps(result) + "\n")
    assert not runs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--score", action="store_true", help="Check saved results and manual audit")
    args = parser.parse_args()
    directory = args.directory
    if args.score:
        score(directory)
        return
    directory.mkdir(exist_ok=True)
    (directory / "schema.json").write_text(json.dumps(SCHEMA))
    for i, batch in enumerate(batches()):
        for method in METHODS:
            (directory / f"{method}-{i}.txt").write_text(prompt(method, batch))
    sys.stdout.write("Prepared 30 prompts and one response schema. No model calls.\n")


if __name__ == "__main__":
    main()
