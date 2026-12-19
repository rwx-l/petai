"""Offline ranking comparisons for synthetic cases and optional project-local probes."""

import json
import math
import sqlite3
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Literal
from unittest.mock import patch

from scale import targets

from tailor import archive, index, memory, search, semantic
from tailor.review import Row, obj

NAMES = (
    "Birch",
    "Cedar",
    "Delta",
    "Elm",
    "Flint",
    "Grove",
    "Hazel",
    "Iris",
    "Jade",
    "Lime",
    "Maple",
    "Oak",
    "Pine",
    "Quartz",
    "Reed",
    "Spruce",
    "Willow",
)


@dataclass(frozen=True)
class Trial:
    session: str
    query: str
    rows: list[Row]
    labelled: bool
    revised: bool


def trials(condition: str) -> Iterator[Trial]:
    for i, (question, answer, query, *later) in enumerate(targets()):
        names = ("",) if condition == "plain" else NAMES
        for j, name in enumerate(names):
            rows: list[Row] = []
            if condition in ("earlier", "delayed", "varied"):
                rows.append({"event": "user", "text": f"Work on {name}."})
            if condition in ("delayed", "varied"):
                rows.append({"event": "assistant", "text": "The build finished."})
            elif condition == "changed":
                previous = names[(j + 1) % len(names)]
                rows.append({"event": "user", "text": f"Work on {previous}."})
            prefix = f"{name}: " if condition in ("explicit", "changed") else ""
            rows.append({"event": "question", "text": prefix + question})
            suffix = f" Review in {1 + (j * 5 + i) % 17} days." if condition == "varied" else ""
            rows.append({"event": "user", "text": answer + suffix})
            rows.extend({"event": "user", "text": text} for text in later)
            # Cycle through positions so the answer is neither always oldest nor newest.
            yield Trial(
                f"{i}-{j}",
                f"{name} {query}".strip(),
                rows,
                j == (7 * i + 3) % len(names),
                bool(later),
            )


def fuse(*lists: list[int]) -> list[int]:
    scores: defaultdict[int, float] = defaultdict(float)
    for ranking in lists:
        for rank, key in enumerate(ranking, 1):
            scores[key] += 1 / (60 + rank)
    return sorted(scores, key=scores.__getitem__, reverse=True)


def diversify(db: sqlite3.Connection, dense: dict[int, float]) -> list[int]:
    """Maximal marginal relevance over at most 96 top cosine hits."""
    pool = list(dense)[:96]
    result = []
    redundancy = dict.fromkeys(pool, 0.0)
    while pool and len(result) < 10:
        best = max(pool, key=lambda k: 0.7 * dense[k] - 0.3 * redundancy[k])
        result.append(best)
        pool.remove(best)
        for key, score in db.execute(
            """SELECT id,1-vec_distance_cosine(vector,(SELECT vector FROM minilm WHERE id=?))
               FROM minilm WHERE id IN (SELECT value FROM json_each(?))""",
            (best, json.dumps(pool)),
        ):
            redundancy[key] = max(redundancy[key], score)
    return result


def rankers(
    db: sqlite3.Connection, project: str, query: str, vector: bytes
) -> dict[str, list[int]]:
    dense = dict[int, float](
        db.execute(
            """SELECT m.id,1-vec_distance_cosine(m.vector,?) AS score
        FROM minilm m JOIN chats c ON c.id=m.chat WHERE c.project=? ORDER BY score DESC,m.id DESC""",
            (vector, project),
        )
    )
    binary = [
        key
        for (key,) in db.execute(
            """SELECT rowid FROM signs WHERE project=?
        AND embedding MATCH vec_quantize_binary(?) AND k=96 ORDER BY distance""",
            (project, vector),
        )
    ]
    ranks: dict[str, list[int]] = {
        mode: [r["id"] for r in search.find(db, project, query, mode=mode, limit=128)]
        for mode in ("lexical", "semantic", "hybrid")
    }
    ranks["binary"] = binary
    ranks["cosine"] = list(dense)
    ranks["rrf"] = fuse(ranks["semantic"], ranks["lexical"])
    ranks["mmr"] = diversify(db, dense)
    return ranks


def dataset(
    cases: list[Trial], grouping: Literal["raw", "grouped", "prior_user"]
) -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    archive.initialise_archive(db)
    for case in cases:
        rows: list[Row] = case.rows
        if grouping != "raw":
            # Experimental retrieval unit. Keep the scores traceable to the answer
            # by session, without concatenating any later correction into its input.
            question = next(i for i, row in enumerate(rows) if row["event"] == "question")
            context = rows[:question]
            if grouping == "prior_user":
                context = [row for row in context if row["event"] == "user"]
            text = " ".join(str(r["text"]) for r in context[-1:] + rows[question : question + 2])
            rows = [{"event": "user", "text": text}, *rows[question + 2 :]]
        archive.append(db, "bench", "codex", case.session, rows, history=True)
        db.commit()
    index.build(db, "bench")
    return db


def position(keys: list[int], target: int) -> int:
    return keys.index(target) + 1 if target in keys[:10] else 0


def citations(notes: list[Row], chat: str) -> dict[int, int]:
    cited: dict[int, int] = {}
    for j, note in enumerate(notes, 1):
        if note["chat"] == chat:
            for n in (note["record"], obj(note.get("following", {})).get("record")):
                if isinstance(n, int):
                    cited.setdefault(n, j)
    return cited


def compare(condition: str) -> dict[str, object]:
    cases = list(trials(condition))
    labelled = [c for c in cases if c.labelled]
    vectors = semantic.encode([c.query for c in labelled])
    db = dataset(cases, "raw")
    grouped = dataset(cases, "grouped")
    previous = dataset(cases, "prior_user")
    ranks: defaultdict[str, list[int]] = defaultdict(list)
    paired = 0
    pairs: defaultdict[str, int] = defaultdict(int)
    repeated = 0
    slots = 0
    for case, vector in zip(labelled, vectors, strict=True):
        n = len(case.rows) - int(case.revised)
        chat, target = db.execute(
            "SELECT chat,p.id FROM passages p JOIN chats c ON p.chat=c.id WHERE session=? AND n=?",
            (case.session, n),
        ).fetchone()
        # Share the very same real query vector. No timed claims from these runs.
        with patch.object(semantic, "encode", return_value=[vector]):
            for name, keys in rankers(db, "bench", case.query, vector).items():
                ranks[name].append(position(keys, target))
            for name, store in (("grouped", grouped), ("prior_user", previous)):
                combined = memory.suggestions(store, "bench", case.query)
                grouped_chat = store.execute(
                    "SELECT id FROM chats WHERE session=?", (case.session,)
                ).fetchone()[0]
                group_hits = citations(combined, grouped_chat)
                ranks[name].append(group_hits.get(1, 0))
                pairs[name] += int(case.revised and 1 in group_hits and 2 in group_hits)
            notes = memory.suggestions(db, "bench", case.query)
        slots += len(notes)
        repeated += len(notes) - len({note["text"] for note in notes})
        direct = {note["record"]: j for j, note in enumerate(notes, 1) if note["chat"] == chat}
        ranks["preflight_direct"].append(direct.get(n, 0))
        cited = citations(notes, chat)
        ranks["preflight"].append(cited.get(n, 0))
        paired += int(case.revised and n in cited and n + 1 in cited)
    records = db.execute("SELECT count(*) FROM records").fetchone()[0]
    db.close()
    grouped.close()
    previous.close()
    return {
        "condition": condition,
        "records": records,
        "chats": len(cases),
        "queries": len(labelled),
        "preflight_paired": paired,
        "grouped_paired": pairs["grouped"],
        "prior_user_paired": pairs["prior_user"],
        "slots": slots,
        "repeated_text_slots": repeated,
        "results": {
            name: {
                "first": r.count(1),
                "top5": sum(0 < x <= 5 for x in r),
                "top10": sum(bool(x) for x in r),
                "mrr10": round(math.fsum(1 / x for x in r if x) / len(r), 4),
                "ranks": r,
            }
            for name, r in ranks.items()
        },
    }


def compare_local(
    db: sqlite3.Connection, project: str, probes: list[sqlite3.Row]
) -> dict[str, object]:
    """Search every role. Only return aggregate hit counts for this checkout."""
    if not probes:
        return {"queries": 0}
    sources = {
        key: (chat, n)
        for key, chat, n in db.execute(
            """SELECT p.id,p.chat,p.n FROM passages p JOIN chats c ON c.id=p.chat
           WHERE c.project=?""",
            (project,),
        )
    }
    queries = [" ".join(text.split("\n- ")[0].split()[::2]) + "?" for _, _, text in probes]
    counts: defaultdict[str, int] = defaultdict(int)
    for (chat, n, _), query, vector in zip(probes, queries, semantic.encode(queries), strict=True):
        with patch.object(semantic, "encode", return_value=[vector]):
            for name, keys in rankers(db, project, query, vector).items():
                hits = list(dict.fromkeys(sources[key] for key in keys))
                counts[name] += int((chat, n) in hits[:10])
            notes = memory.suggestions(db, project, query)
        counts["preflight_direct"] += int(
            any(r["chat"] == chat and r["record"] == n for r in notes)
        )
        counts["preflight"] += int(n in citations(notes, chat))
    return {"queries": len(probes), "top10": dict(counts)}
