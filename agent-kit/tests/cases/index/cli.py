"""Measure Tailor retrieval. Only --local and --compare-local read the current project's private archive."""

import argparse
import json
import math
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from compare import compare, compare_local
from scale import build, targets

from tailor import archive, bookmarks, index, memory, search, semantic
from tailor.project import project_root
from tailor.review import Row, obj


def p95(times: list[float]) -> float:
    return round(sorted(times)[math.ceil(0.95 * len(times)) - 1] * 1000, 2)


def check(mode: str, ranks: list[int], paired: int | None = None) -> None:
    if mode == "lexical":
        return
    threshold = 1.0 if mode == "exact" else 0.95
    if sum(0 < rank <= 10 for rank in ranks) < threshold * len(ranks):
        message = f"{mode} recall@10 below {threshold:.0%}"
        raise SystemExit(message)
    if paired is not None and paired != sum(len(row) > 3 for row in targets()):
        message = f"{mode} missed a withdrawal"
        raise SystemExit(message)


def measure(db: sqlite3.Connection, mode: str) -> None:
    times = []
    ranks = []
    withdrawals = 0
    for i, (_, answer, query, *revision) in enumerate(targets()):
        start = perf_counter()
        hits = search.find(db, "bench", answer if mode == "exact" else query, mode=mode)
        if mode == "hybrid":
            json.dumps([memory.describe(db, "bench", hit) for hit in hits])
        times.append(perf_counter() - start)
        position = next(
            (
                j
                for j, r in enumerate(hits, 1)
                if r["session"] == str(i) and r["source"] == "claude" and r["n"] == 2
            ),
            0,
        )
        ranks.append(position)
        if position and revision:
            rows = search.context(db, "bench", hits[position - 1])
            withdrawals += any(r["text"] == revision[0] for r in rows)
    print(
        mode,
        "p95_ms",
        p95(times),
        "ranks (0=miss)",
        ranks,
        "found",
        sum(bool(r) for r in ranks),
        "paired",
        withdrawals,
        flush=True,
    )

    check(mode, ranks, withdrawals)


def cited(notes: list[Row], chat: str, n: int) -> int:
    for rank, note in enumerate(notes, 1):
        if note["chat"] == chat and (
            note["record"] == n or obj(note.get("following", {})).get("record") == n
        ):
            return rank
    return 0


def automatic(db: sqlite3.Connection) -> None:
    ranks = []
    withdrawals = 0
    chars = []
    times = []
    for i, (_, _, query, *revision) in enumerate(targets()):
        chat = db.execute(
            "SELECT id FROM chats WHERE source='claude' AND session=?", (str(i),)
        ).fetchone()[0]
        start = perf_counter()
        notes = memory.suggestions(db, "bench", query)
        chars.append(len(json.dumps(notes, ensure_ascii=False)))
        times.append(perf_counter() - start)
        ranks.append(cited(notes, chat, 2))
        if revision and ranks[-1] and cited(notes, chat, 3):
            withdrawals += 1
    print(
        "preflight",
        ranks,
        "paired",
        withdrawals,
        "max chars",
        max(chars),
        "p95_ms",
        p95(times),
        flush=True,
    )

    check("preflight", ranks, withdrawals)


def review(db: sqlite3.Connection) -> None:
    # Create a review boundary after all the historical evidence. No reviewer is run.
    archive.append(
        db, "bench", "petai", "review", [{"event": "question", "text": "?"}], history=True
    )
    db.commit()
    job = db.execute(
        "SELECT id AS chat, project, 1 AS last FROM chats WHERE session='review'"
    ).fetchone()
    ranks = []
    paired = 0
    for i, (_, _, query, *revision) in enumerate(targets()):
        hits = archive.related(db, job, [{"event": "question", "text": query}])
        records = {
            r["n"]: j
            for j, r in enumerate(hits, 1)
            if r["source"] == "claude" and r["session"] == str(i)
        }
        ranks.append(records.get(2, 0))
        if revision and 2 in records and 3 in records:
            paired += 1
    print("review", ranks, "paired", paired, flush=True)
    check("review", ranks, paired)


def transfer(db: sqlite3.Connection, suite: str) -> None:
    folder = Path(__file__).parent
    cases = json.loads((folder / f"{suite}.json").read_text())
    for i, (role, body, _) in enumerate(cases):
        archive.append(
            db, "bench", "opencode", f"{suite}{i}", [{"event": role, "text": body}], history=True
        )
        db.commit()
    index.build(db, "bench")
    for mode in ("lexical", "semantic", "hybrid", "preflight"):
        ranks = []
        for i, (_, _, query) in enumerate(cases):
            if mode == "preflight":
                chat = db.execute(
                    "SELECT id FROM chats WHERE session=?", (f"{suite}{i}",)
                ).fetchone()[0]
                ranks.append(cited(memory.suggestions(db, "bench", query), chat, 1))
                continue
            hits = search.find(db, "bench", query, mode=mode)
            ranks.append(
                next((j for j, r in enumerate(hits, 1) if r["session"] == f"{suite}{i}"), 0)
            )
        print(suite, mode, ranks, flush=True)
        check(mode, ranks)
    unrelated = json.loads((folder / "unrelated.json").read_text())
    print(
        "unrelated preflight hits",
        sum(bool(memory.suggestions(db, "bench", q)) for q in unrelated),
    )


def benchmark(db: sqlite3.Connection) -> None:
    print(index.build(db, "bench"), flush=True)
    times = []
    for _ in range(24):
        start = perf_counter()
        hits = search.find(db, "bench", "gallery", mode="exact")
        assert len(hits) == 10
        times.append(perf_counter() - start)
    print("common literal p95_ms", p95(times))
    for mode in ("exact", "semantic", "lexical", "hybrid"):
        measure(db, mode)
    times = []
    for i in range(20):
        start = perf_counter()
        archive.append(
            db,
            "bench",
            "petai",
            str(i),
            [{"event": "edit", "text": f"+locale_code = {i}"}],
            history=True,
        )
        db.commit()
        index.embed(db, "bench", index.pending(db, "bench"), [])
        times.append(perf_counter() - start)
    print("single edit index p95_ms", p95(times), "max_ms", max(times) * 1000)
    transfer(db, "transfer")
    automatic(db)
    transfer(db, "unseen")
    review(db)


def local(*, comparison: bool = False) -> None:
    # Query every structured answer using alternate words from its question, without options.
    project = str(project_root())
    with bookmarks.storage() as db:
        probes = db.execute(
            """SELECT r.chat,r.n,q.text FROM records r JOIN chats c ON c.id=r.chat
          LEFT JOIN replies a USING(chat,n) JOIN records q ON q.chat=r.chat
          AND q.n=coalesce(a.prompt,r.n-1) AND q.event='question'
          WHERE r.event='user' AND c.project=? ORDER BY r.rowid""",
            (project,),
        ).fetchall()
        if comparison:
            print(json.dumps(compare_local(db, project, probes)))
            return
        results = {}
        for mode in ("preflight", "lexical", "semantic", "hybrid"):
            ranks = []
            for chat, n, text in probes:
                query = " ".join(text.split("\n- ")[0].split()[::2]) + "?"
                if mode == "preflight":
                    ranks.append(cited(memory.suggestions(db, project, query), chat, n))
                    continue
                hits = search.find(db, project, query, mode=mode, event="user")
                ranks.append(
                    next((j for j, r in enumerate(hits, 1) if (r["chat"], r["n"]) == (chat, n)), 0)
                )
            print(
                mode,
                len(probes),
                "first",
                ranks.count(1),
                "top10",
                sum(bool(r) for r in ranks),
                flush=True,
            )

            results[mode] = ranks
        for mode, ranks in results.items():
            check(mode, ranks)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--local", action="store_true")
    mode.add_argument(
        "--compare-local",
        action="store_true",
        help="Compare all-role ranking in this checkout only.",
    )
    mode.add_argument(
        "--compare", action="store_true", help="Compare rankers on synthetic scope changes."
    )
    parser.add_argument("--chats", type=int, default=100)
    args = parser.parse_args()
    if args.chats < 1:
        parser.error("--chats must be positive.")
    if not semantic.installed():
        parser.error("Install the local MiniLM helper before benchmarking.")
    if args.compare:
        for condition in ("plain", "explicit", "earlier", "changed", "delayed", "varied"):
            print(json.dumps(compare(condition)), flush=True)
        return
    if args.local or args.compare_local:
        local(comparison=args.compare_local)
        return
    with TemporaryDirectory() as folder, sqlite3.connect(Path(folder) / "bench.db") as db:
        db.row_factory = sqlite3.Row
        print("synthetic build seconds", build(db, args.chats), flush=True)
        benchmark(db)


if __name__ == "__main__":
    main()
