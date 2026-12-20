"""Compare the former pooled subject scores with per-observation reservations offline."""

import json
import sqlite3
import sys
from contextlib import closing

from tailor import archive, gaps, reconciliation
from tailor.recognition import Occasion


def pooled(subjects: dict[str, str], batch: tuple[Occasion, ...]) -> list[str]:
    scores: dict[str, float] = {}
    for observation in batch:
        terms = archive.keywords(observation.subject + " " + observation.label)
        for key, subject in subjects.items():
            words = archive.keywords(subject)
            score = len(terms & words) / max(1, len(words))
            if observation.subject.casefold() == subject.casefold():
                score = 3
            if score:
                scores[key] = max(scores.get(key, 0), score)
    return sorted(scores, key=scores.__getitem__, reverse=True)[:10]


def compare(noise: int, shared: bool) -> dict[str, int | bool]:
    prefix = "Markdown " if shared else ""
    topics = [
        ("Markdown heading numbering", "Handbook heading numbers", "Markdown heading numbering"),
        (
            "Markdown lint exceptions",
            "Ignore MD004",
            "Disable lint rule MD004 for generated reference pages",
        ),
        ("Manual navigation", "Contents list", "Provide a linked contents list for each manual"),
        (
            "Reader accessibility",
            "Colour contrast",
            "Check colour contrast for accessibility in illustrations",
        ),
    ]
    batch = tuple(
        Occasion("expectation", 1, 0, 1, 0, label, subject) for subject, label, _ in topics
    )
    with closing(sqlite3.connect(":memory:")) as db:
        archive.initialise_archive(db)
        titles = [f"{prefix}Heading numbering in document {i}" for i in range(noise)]
        titles.extend(t[2] for t in topics)
        subjects = {gaps.create(db, "demo", s): s for s in titles}
        gold = set(list(subjects)[-len(topics) :])
        old = pooled(subjects, batch)
        new = reconciliation.shortlist(db, "demo", batch)
    return {
        "distractors": noise,
        "shared": shared,
        "expected": len(gold),
        "pooled": len(gold.intersection(old)),
        "reserved": len(gold.intersection(new)),
    }


if __name__ == "__main__":
    for count in (0, 5, 10, 30, 100):
        for overlap in (True, False):
            sys.stdout.write(json.dumps(compare(count, overlap)) + "\n")
