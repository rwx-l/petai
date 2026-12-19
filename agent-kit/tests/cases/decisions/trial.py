"""Render blind synthetic decision batches locally. Never contacts a provider."""

import argparse
import json
import sys
from pathlib import Path

from cli import LABELS, Case, examples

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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    directory = parser.parse_args().directory
    directory.mkdir(exist_ok=True)
    (directory / "schema.json").write_text(json.dumps(SCHEMA))
    for i, batch in enumerate(batches()):
        for method in METHODS:
            (directory / f"{method}-{i}.txt").write_text(prompt(method, batch))
    sys.stdout.write("Prepared 30 prompts and one response schema. No model calls.\n")


if __name__ == "__main__":
    main()
