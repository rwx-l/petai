"""Project-scoped retrieval with citations to the original records."""

import json
import re
import sqlite3
import subprocess
from collections.abc import Iterable
from dataclasses import dataclass

from tailor import ReviewError, index, semantic


@dataclass(frozen=True)
class Scope:
    project: str
    since: str | None = None
    until: str | None = None
    chat: str | None = None
    same: bool = False
    before: int | None = None
    event: str | None = None
    minimum: float = 0.32

    def parameters(self) -> dict[str, object]:
        return dict[str, object](vars(self))


# Apply the same boundaries to every route, including neighbouring records.
SELECT = """
    SELECT p.id,p.chat,p.n,p.start,p.stop,p.at,r.text,r.event,r.digest,r.rowid AS seq,
           q.text AS prompt,q.n AS question,c.source,c.session
    FROM passages p JOIN chats c ON c.id=p.chat JOIN records r USING(chat,n)
    LEFT JOIN replies a USING(chat,n)
    LEFT JOIN records q ON q.chat=p.chat AND q.n=coalesce(a.prompt,p.n-1)
      AND r.event='user' AND q.event IN ('question','assistant')
"""
WHERE = """
    WHERE c.project=:project AND (:since IS NULL OR p.at>=:since)
      AND (:until IS NULL OR p.at<:until) AND (:before IS NULL OR r.rowid<:before)
      AND (:chat IS NULL OR (p.chat=:chat)=:same)
      AND (:event IS NULL OR r.event=:event)
"""


def exact(db: sqlite3.Connection, scope: Scope, query: str, limit: int) -> list[sqlite3.Row]:
    terms = re.findall(r"\w+", query)
    if not terms:
        message = "An exact reference needs a word or identifier."
        raise ReviewError(message)
    # Match a whole token in the index, then check case and punctuation against the record.
    outer = """SELECT chat,n,instr(text,:query)-1 AS start,instr(text,:query)-1+length(:query) AS stop,
           at,event,text,digest,source,session,question,prompt,seq,id FROM ("""
    cursor = db.execute(
        outer
        + SELECT
        + " JOIN words ON words.rowid=p.id "
        + WHERE
        + """ AND words MATCH :match AND instr(r.text,:query)>0 ORDER BY words.rowid DESC)""",
        {
            **scope.parameters(),
            "query": query,
            "match": 'body:"' + max(terms, key=len) + '"',
        },
    )
    # Stop the posting scan as soon as the requested number of distinct records is known.
    return distinct(cursor, limit)


def lexical(db: sqlite3.Connection, scope: Scope, query: str) -> list[int]:
    terms = list(dict.fromkeys(re.findall(r"\w+", query.casefold())))
    terms = [
        w
        for w in terms
        if len(w) > 2
        and w
        not in {
            "for",
            "the",
            "and",
            "that",
            "with",
            "are",
            "has",
            "this",
            "was",
            "when",
            "did",
            "does",
            "where",
            "why",
            "who",
            "which",
            "what",
            "you",
            "should",
            "how",
            "can",
            "would",
            "from",
        }
    ][:32]
    if "timezone" in terms:
        terms.append("time zone")
    if not terms:
        return []
    match = " OR ".join(f'"{term}"' for term in terms)
    hits = db.execute(
        SELECT
        + " JOIN words ON words.rowid=p.id "
        + WHERE
        + " AND words MATCH :match ORDER BY rank LIMIT 128",
        {**scope.parameters(), "match": match},
    )
    return [r["id"] for r in hits]


def neighbors(db: sqlite3.Connection, scope: Scope, vector: bytes) -> dict[int, float | None]:
    # Binary screening is approximate. Rerank the shortlist with unquantized MiniLM scores.
    return dict(
        db.execute(
            """
        SELECT m.id,1-vec_distance_cosine(m.vector,:vector) FROM signs s
        JOIN minilm m ON m.id=s.rowid
        WHERE s.project=:project AND s.embedding MATCH vec_quantize_binary(:vector)
        AND k=96 ORDER BY distance""",
            {"vector": vector, "project": scope.project},
        )
    )


def similarity(
    db: sqlite3.Connection, scope: Scope, queries: list[str], *, mode: str
) -> dict[int, float]:
    scores: dict[int, float] = {}
    if mode != "lexical" and queries and semantic.installed():
        try:
            batch = (
                index.pending(db, scope.project, scope.before) if scope.before is not None else []
            )
            vectors = (
                semantic.encode(queries, timeout=1.25)
                if mode == "preflight"
                else index.embed(db, scope.project, batch, queries)
            )
            for vector in vectors:
                for key, score in neighbors(db, scope, vector).items():
                    if score is not None and score >= scope.minimum:
                        scores[key] = max(scores.get(key, 0), score)
        except OSError, ValueError, subprocess.SubprocessError:
            if mode == "semantic":
                message = "Local encoder failed."
                raise ReviewError(message) from None
    elif mode == "semantic":
        message = "Semantic search requires the local encoder."
        raise ReviewError(message)
    return scores


def paired(db: sqlite3.Connection, scores: dict[int, float]) -> None:
    """A short or off-topic answer can dilute its prompt's vector. Follow the link."""
    if not scores:
        return
    pairs = db.execute(
        """
        SELECT p.id,b.id FROM passages p JOIN records q USING(chat,n)
        LEFT JOIN replies a ON a.chat=p.chat AND a.prompt=p.n
        JOIN records r ON r.chat=p.chat AND r.n=coalesce(a.n,p.n+1) AND r.event='user'
        LEFT JOIN replies link ON link.chat=r.chat AND link.n=r.n
        JOIN passages b ON b.chat=r.chat AND b.n=r.n AND b.start=0
        WHERE p.id IN (SELECT value FROM json_each(?)) AND q.event='question'
          AND (link.prompt IS NULL OR link.prompt=p.n)""",
        (json.dumps(list(scores)),),
    )
    for prompt, answer in pairs:
        scores[answer] = max(scores.get(answer, 0), scores[prompt])


def candidates(
    db: sqlite3.Connection, scope: Scope, queries: list[str], *, mode: str = "hybrid"
) -> list[sqlite3.Row]:
    scores = similarity(db, scope, queries, mode=mode)
    if scope.event == "user":
        paired(db, scores)
    terms = lexical(db, scope, " ".join(queries)) if mode != "semantic" else []
    # A strong match can lead to less similar evidence, including corrections.
    # Test the query once before assembling its context.
    if mode == "preflight" and not terms and max(scores.values(), default=0.0) < 0.26:
        return []
    if terms:
        for rank, key in enumerate(terms):
            scores[key] = scores.get(key, 0) + 0.12 / (1 + rank / 10)
    if not scores:
        return []
    ordered = sorted(scores, key=scores.__getitem__, reverse=True)
    restrict = " AND p.id IN (SELECT value FROM json_each(:ids))"
    rows = db.execute(SELECT + WHERE + restrict, {**scope.parameters(), "ids": json.dumps(ordered)})
    ranked = sorted(rows, key=lambda r: (scores[r["id"]], r["seq"]), reverse=True)
    # Reserve a slot for the strongest lexical match, even if it has no similar vector.
    if terms:
        best = next((i for i, r in enumerate(ranked) if r["id"] == terms[0]), 0)
        if best > 2:
            ranked.insert(2, ranked.pop(best))
    return list[sqlite3.Row](ranked)


def find(
    db: sqlite3.Connection,
    project: str,
    query: str,
    *,
    mode: str = "hybrid",
    since: str | None = None,
    until: str | None = None,
    event: str | None = None,
    limit: int = 10,
) -> list[sqlite3.Row]:
    scope = Scope(project, since, until, event=event, minimum=0.15 if mode == "preflight" else 0.0)
    if mode == "exact":
        return exact(db, scope, query, limit)
    return distinct(candidates(db, scope, [query], mode=mode), limit)


def distinct(rows: Iterable[sqlite3.Row], limit: int) -> list[sqlite3.Row]:
    results = {}
    for row in rows:
        results.setdefault((row["chat"], row["n"]), row)
        if len(results) == limit:
            break
    return list(results.values())


def answers(
    db: sqlite3.Connection, scope: Scope, queries: list[str], *, mode: str
) -> list[sqlite3.Row]:
    selected: dict[tuple[str, int], sqlite3.Row] = {}
    size = 0
    for row in candidates(db, scope, queries, mode=mode):
        # Keep the next user turn, including a terse withdrawal with no matching terms.
        following = db.execute(
            SELECT
            + WHERE
            + """
            AND p.chat=:origin AND p.n>:n AND p.start=0 ORDER BY p.n LIMIT 1""",
            {**scope.parameters(), "origin": row["chat"], "n": row["n"]},
        ).fetchone()
        if (
            following
            and following["question"] is not None
            and following["question"] != following["n"] - 1
        ):
            following = None
        for item in (row, following):
            if item is None or (item["chat"], item["n"]) in selected:
                continue
            length = len(item["text"]) + len(item["prompt"] or "")
            if size + length <= 16000:
                selected[item["chat"], item["n"]] = item
                size += length
            if len(selected) == 20:
                return list(selected.values())
    return list(selected.values())


def context(db: sqlite3.Connection, project: str, hit: sqlite3.Row) -> list[sqlite3.Row]:
    """Follow explicit answer links even outside the local conversation window."""
    results = db.execute(
        """
        SELECT r.n,r.event,r.text,t.at,r.digest,a.prompt AS in_reply_to
        FROM records r JOIN chats c ON c.id=r.chat LEFT JOIN times t USING(chat,n)
        LEFT JOIN replies a USING(chat,n)
        WHERE c.project=? AND r.chat=? AND (
            r.n BETWEEN ? AND ? OR r.n=? OR a.prompt=? OR r.n=(
                SELECT min(n) FROM records WHERE chat=r.chat AND event='user' AND n>?))
        ORDER BY r.n""",
        (project, hit["chat"], hit["n"] - 2, hit["n"] + 2, hit["question"], hit["n"], hit["n"]),
    ).fetchall()
    return list[sqlite3.Row](results)
