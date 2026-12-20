"""Score synthetic Tailor cases. Only --live invokes the ChatGPT reviewer."""

import argparse
import json
import sqlite3
from collections import Counter
from pathlib import Path

from legacy_recognition import recognise

from tailor import archive
from tailor.recognition import Occasion
from tailor.review import Row

HERE = Path(__file__).parent


def score(
    text: str, targets: dict[str, list[str]], marks: list[Occasion]
) -> tuple[Counter[str], list[str]]:
    """Assign at most one required detail to each bookmark, including repeated text."""
    matched: Counter[str] = Counter()
    missing = []
    used = set()
    for kind, phrases in targets.items():
        starts: dict[str, int] = {}
        for phrase in phrases:
            start = text.index(phrase, starts.get(phrase, 0))
            stop = start + len(phrase)
            starts[phrase] = stop
            options = []
            for i, m in enumerate(marks):
                if i in used or m.kind != kind:
                    continue
                overlap = min(stop, m.end) - max(start, m.start)
                if overlap * 2 >= len(phrase):
                    options.append((overlap / (m.end - m.start + len(phrase)), i))
            if options:
                used.add(max(options)[1])
                matched[kind] += 1
            else:
                missing.append(phrase)
    return matched, missing


type Anchor = tuple[str, str, int, int, int]


def recognition(filename: str) -> Counter[Anchor]:
    spans: Counter[Anchor] = Counter()
    hits: Counter[str] = Counter()
    total: Counter[str] = Counter()
    for case in json.loads((HERE / filename).read_text()):
        rows: list[Row] = [{"event": e, "text": t} for e, t in case["records"]]
        marks = recognise(rows, len(rows))
        text = str(rows[-1]["text"])
        targets = case["targets"]
        counts, missing = score(text, targets, marks)
        spans.update((case["name"], m.kind, m.start, m.end, m.answer) for m in marks)
        observed = [(m.kind, text[m.start : m.end], m.label) for m in marks]
        excluded = [
            label
            for label in case.get("exclude", [])
            if any(label in quote for _, quote, _ in observed)
        ]
        if not targets and marks:
            excluded.append("expected no bookmarks")
        hits.update(counts)
        total.update({k: len(v) for k, v in targets.items()})
        print(
            case["name"],
            "missing",
            missing,
            "unexpected",
            excluded,
            "observed",
            observed,
            flush=True,
        )
    print("matched", dict(hits), "of", dict(total), "bookmarks", spans.total())
    return spans


def retrieval() -> None:
    cases = json.loads((HERE / "retrieval.json").read_text())
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        archive.initialise_archive(db)
        db.execute("INSERT INTO automatic VALUES (1)")
        db.commit()
        for i, (q, a, _) in enumerate(cases):
            archive.append(
                db,
                "test",
                "claude",
                str(i),
                [{"event": "question", "text": q}, {"event": "user", "text": a}],
                history=True,
            )
            db.commit()
        top = found = 0
        for i, (_, answer, question) in enumerate(cases):
            rows: list[Row] = [{"event": "question", "text": question}]
            job = archive.append(db, "test", "codex", str(i), rows)
            db.commit()
            review = db.execute(
                "SELECT reviews.*,chats.project FROM reviews JOIN chats ON chat=chats.id WHERE reviews.id=?",
                (job,),
            ).fetchone()
            results = archive.related(db, review, rows)
            answers = [r["text"] for r in results]
            found += answer in answers
            top += answers[:1] == [answer]
        print("ranked first", top, "retrieved", found, "of", len(cases))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Use ChatGPT account usage on synthetic cases."
    )
    suites = parser.add_mutually_exclusive_group()
    suites.add_argument(
        "--holdout",
        action="store_const",
        dest="filename",
        const="holdout.json",
        help="Score the second set of examples.",
    )
    suites.add_argument(
        "--narrative",
        action="store_const",
        dest="filename",
        const="narrative.json",
        help="Score recaps, status reports and changed choices.",
    )
    parser.set_defaults(filename="recognition.json")
    parser.add_argument(
        "--repeat",
        action="store_true",
        help="Run the selected live cases twice and compare exact locations.",
    )
    args = parser.parse_args()
    retrieval()
    if args.live:
        original = recognition(args.filename)
        if args.repeat:
            second = recognition(args.filename)
            print(
                "exact locations in both",
                (original & second).total(),
                "of",
                (original | second).total(),
                "combined",
            )
