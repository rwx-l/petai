"""Bound reviewer inputs without changing the archived record or its offsets."""

from collections.abc import Iterator
from dataclasses import dataclass, replace
from functools import cached_property

from tailor.archive import keywords
from tailor.recognition import Occasion
from tailor.review import Row

# Code can yield many more distinct choices per character than prose.
NEW = 12000
HISTORY = 32000
OVERHEAD = 80


@dataclass(frozen=True)
class Piece:
    number: int
    offset: int
    row: Row

    @cached_property
    def terms(self) -> set[str]:
        return keywords(str(self.row["text"]))

    @property
    def cost(self) -> int:
        return OVERHEAD + len(str(self.row["text"]))


@dataclass(frozen=True)
class Window:
    pieces: list[Piece]
    first: int

    def rows(self) -> list[Row]:
        positions = {p.number: n for n, p in enumerate(self.pieces, 1)}
        rows = []
        for piece in self.pieces:
            row = piece.row.copy()
            prompt = row.pop("in_reply_to", None)
            if isinstance(prompt, int) and prompt in positions:
                row["in_reply_to"] = positions[prompt]
            rows.append(row)
        return rows

    def restore(self, mark: Occasion) -> Occasion:
        part = self.pieces[mark.record - 1]
        return replace(
            mark,
            record=part.number,
            start=mark.start + part.offset,
            end=mark.end + part.offset,
            answer=self.pieces[mark.answer - 1].number if mark.answer else 0,
        )


def pieces(number: int, row: Row, limit: int) -> Iterator[Piece]:
    text = str(row["text"])
    start = 0
    while start < len(text):
        stop = min(start + limit, len(text))
        if stop < len(text):
            middle = start + limit // 2
            boundary = text.rfind("\n", middle, stop)
            if boundary < 0:
                boundary = text.rfind(" ", middle, stop)
            if boundary >= 0:
                stop = boundary + 1
        yield Piece(number, start, {**row, "text": text[start:stop]})
        start = stop


def context(history: list[Piece], batch: list[Piece], relevant: tuple[int, ...]) -> list[Piece]:
    """Keep recent turns, relevant earlier exchanges and the initial request in order."""
    if sum(p.cost for p in history) <= HISTORY:
        return history.copy()
    terms = set().union(*(p.terms for p in batch))
    last = {p.number: i for i, p in enumerate(history)}
    latest_request = max((i for i, p in enumerate(history) if p.row["event"] == "user"), default=-1)
    priority = {number: len(relevant) - i for i, number in enumerate(relevant)}
    scores = []
    for i, piece in enumerate(history):
        row = piece.row
        shared = len(terms & piece.terms)
        # Keep the question with a short answer even for delayed responses.
        prompt = row.get("in_reply_to", piece.number - 1)
        before = last.get(prompt, -1) if isinstance(prompt, int) else -1
        if (
            row["event"] == "user"
            and before >= 0
            and history[before].row["event"] in ("question", "assistant")
        ):
            shared += len(terms & history[before].terms)
        else:
            before = -1
        scores.append(
            (
                i in (0, latest_request) or i >= len(history) - 3,
                priority.get(piece.number, 0),
                shared,
                row["event"] == "user",
                i,
                before,
            )
        )
    selected: set[int] = set()
    remaining = HISTORY
    for *_, index, prompt_index in sorted(scores, reverse=True):
        group = {index, prompt_index} - {-1} - selected
        cost = sum(history[i].cost for i in group)
        if cost <= remaining:
            selected.update(group)
            remaining -= cost
    return [history[i] for i in sorted(selected)]


def windows(rows: list[Row], first: int, relevant: tuple[int, ...] = ()) -> Iterator[Window]:
    other = []
    history = []
    for n, row in enumerate(rows[: first - 1], 1):
        if "other_exchange" in row:
            other.append(Piece(n, 0, row))
        else:
            history.extend(pieces(n, row, 4000))

    batch: list[Piece] = []
    size = 0
    for n, row in enumerate(rows[first - 1 :], first):
        weight = 4 if row["event"] == "edit" else 1
        for part in pieces(n, row, NEW // weight - OVERHEAD):
            if batch and size + weight * part.cost > NEW:
                prior = other + context(history, batch, relevant)
                yield Window(prior + batch, len(prior) + 1)
                history.extend(batch)
                batch = []
                size = 0
            batch.append(part)
            size += weight * part.cost
    if batch:
        prior = other + context(history, batch, relevant)
        yield Window(prior + batch, len(prior) + 1)
