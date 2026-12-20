"""Daily SQLite aggregates shared by Tailor hooks, workers and the local CLI."""

import json
import logging
import sqlite3
import time
from bisect import bisect_left
from collections.abc import Callable, Generator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from itertools import groupby
from operator import itemgetter

lazy from google.protobuf.json_format import MessageToJson
lazy from opentelemetry.proto.collector.metrics.v1.metrics_service_pb2 import (
    ExportMetricsServiceRequest,
)
lazy from opentelemetry.proto.metrics.v1.metrics_pb2 import AGGREGATION_TEMPORALITY_CUMULATIVE

from tailor import traces
from tailor.review import Row

UNITS = {
    "capture": "{notification}",
    "capture.attempt": "{attempt}",
    "capture.duration": "s",
    "capture.check": "{check}",
    "review.attempt": "{attempt}",
    "review.duration": "s",
    "review.checkpoint": "{section}",
    "reviewer.request.duration": "s",
    "reviewer.input": "By",
    "reviewer.tokens": "{token}",
    "reviewer.usage_missing": "{request}",
    "discovery.observation": "{observation}",
    "reconciliation.candidates": "{candidate}",
    "reconciliation.batch.size": "{observation}",
    "reconciliation.rescued": "{observation}",
    "reconciliation.keyword_coverage": "{observation}",
    "gap.change": "{change}",
    "gap.evidence": "{reference}",
}
DURATION = (0.01, 0.05, 0.1, 0.5, 1, 2, 5, 10, 30, 60, 120, 180, 300)
BOUNDS = {
    "capture.duration": (
        0.0001,
        0.001,
        0.005,
        0.01,
        0.025,
        0.05,
        0.1,
        0.15,
        0.2,
        0.3,
        0.5,
        1,
        2,
        5,
    ),
    "review.duration": DURATION,
    "reviewer.request.duration": DURATION,
    "reconciliation.candidates": (0, 1, 2, 5, 10, 20, 50, 100),
    "reconciliation.batch.size": (1, 2, 3, 4, 5, 6, 7, 8),
}


def initialise(db: sqlite3.Connection) -> None:
    db.execute("""CREATE TABLE IF NOT EXISTS metric_points(
        day TEXT, name TEXT, attributes TEXT, bucket INTEGER,
        start_ns INTEGER NOT NULL, samples INTEGER NOT NULL, total NUMERIC NOT NULL,
        PRIMARY KEY(day,name,attributes,bucket)
    ) WITHOUT ROWID""")


type Write = Callable[[], None]
_writes: ContextVar[list[Write] | None] = ContextVar("telemetry_writes", default=None)


@contextmanager
def transaction(db: sqlite3.Connection) -> Generator[None]:
    """Discard telemetry on business rollback. Run it only after a successful commit."""
    writes: list[Write] = []
    with _writes.set(writes), db:
        yield
    if writes:
        try:
            with _writes.set(writes), db:
                for write in writes:
                    write()
        except (
            sqlite3.Error,
            OverflowError,
            ValueError,
            ImportError,
            OSError,
            RuntimeError,
            TypeError,
        ):
            logging.getLogger(__name__).warning(
                "Tailor dropped a telemetry batch after committing the archive."
            )


def defer(write: Write) -> None:
    # Raw in-memory archive users have no commit boundary managed by Tailor.
    writes = _writes.get()
    if writes is not None:
        writes.append(write)


def record(db: sqlite3.Connection, name: str, value: float = 1, **attributes: str) -> None:
    enqueue(db, time.time_ns(), name, value, attributes)


def enqueue(
    db: sqlite3.Connection, now: int, name: str, value: float, attributes: dict[str, str]
) -> None:
    defer(lambda: write_point(db, now, name, value, attributes))


def write_point(
    db: sqlite3.Connection, now: int, name: str, value: float, attributes: dict[str, str]
) -> None:
    day = datetime.fromtimestamp(now // 1_000_000_000, UTC).date().isoformat()
    labels = json.dumps(attributes, sort_keys=True)
    bucket = bisect_left(BOUNDS.get(name, ()), value)
    db.execute(
        """INSERT INTO metric_points VALUES(?,?,?,?,?,1,?)
           ON CONFLICT(day,name,attributes,bucket) DO UPDATE SET
             start_ns=min(start_ns, excluded.start_ns),samples=samples+1,total=total+excluded.total""",
        (day, name, labels, bucket, now, value),
    )


@dataclass
class Point:
    name: str
    attributes: dict[str, str]
    start: int
    total: float
    buckets: list[int] = field(default_factory=list)

    def summary(self) -> Row:
        result: Row = {
            "name": "tailor." + self.name,
            "unit": UNITS[self.name],
            "attributes": self.attributes,
            "sum": self.total,
        }
        if self.buckets:
            result.update(count=sum(self.buckets), bounds=BOUNDS[self.name], buckets=self.buckets)
        return result


def read(db: sqlite3.Connection, day: date | None = None) -> list[Point]:
    rows = db.execute(
        """SELECT name,attributes,bucket,min(start_ns),sum(samples),sum(total)
           FROM metric_points WHERE ? IS NULL OR day=?
           GROUP BY name,attributes,bucket ORDER BY name,attributes,bucket""",
        (day.isoformat() if day else None,) * 2,
    )
    points = []
    for (name, labels), group in groupby(rows, itemgetter(0, 1)):
        samples = list(group)
        point = Point(
            name, json.loads(labels), min(r[3] for r in samples), sum(r[5] for r in samples)
        )
        if name in BOUNDS:
            point.buckets = [0] * (len(BOUNDS[name]) + 1)
            for row in samples:
                point.buckets[row[2]] = row[4]
        points.append(point)
    return points


def request(points: list[Point]) -> ExportMetricsServiceRequest:
    """Serialize a cumulative ExportMetricsServiceRequest for OTLP/HTTP."""
    end = time.time_ns()
    message = ExportMetricsServiceRequest()
    resource = message.resource_metrics.add()
    resource.resource.attributes.add(key="service.name").value.string_value = "tailor"
    scope = resource.scope_metrics.add()
    scope.scope.name = "tailor"
    for name, group in groupby(points, lambda p: p.name):
        metric = scope.metrics.add(name="tailor." + name, unit=UNITS[name])
        for point in group:
            if point.buckets:
                metric.histogram.aggregation_temporality = AGGREGATION_TEMPORALITY_CUMULATIVE
                data = metric.histogram.data_points.add(
                    count=sum(point.buckets),
                    sum=point.total,
                    explicit_bounds=BOUNDS[name],
                    bucket_counts=point.buckets,
                )
            else:
                metric.sum.aggregation_temporality = AGGREGATION_TEMPORALITY_CUMULATIVE
                metric.sum.is_monotonic = True
                data = metric.sum.data_points.add(as_int=int(point.total))
            data.start_time_unix_nano = point.start
            data.time_unix_nano = end
            for key, value in point.attributes.items():
                data.attributes.add(key="tailor." + key).value.string_value = value
    return message


def otlp(points: list[Point]) -> str:
    return str(MessageToJson(request(points), use_integers_for_enums=True, indent=None))


# File reads and provider calls run outside write transactions. Save their
# measurements with the capture or review outcome, including retried failures.
type Sample = tuple[int, str, float, dict[str, str]]
pending: ContextVar[list[Sample] | None] = ContextVar("pending", default=None)


def note(name: str, value: float = 1, **labels: str) -> None:
    samples = pending.get()
    if samples is not None:
        samples.append((time.time_ns(), name, value, labels))


def flush(db: sqlite3.Connection, source: str) -> None:
    if _writes.get() is None and not db.in_transaction:
        with transaction(db):
            flush(db, source)
        return
    for now, name, value, attributes in pending.get() or ():
        enqueue(db, now, name, value, {"source": source, **attributes})


def finish(db: sqlite3.Connection, identifier: str, outcome: str, error: str = "") -> None:
    samples = pending.get()
    if samples is None:
        return
    when = time.time_ns()
    steps = traces.stages.get() or []
    start = next(
        (now - int(value * 1e9) for now, name, value, _ in samples if name == "review.duration"),
        when,
    )

    def publish() -> None:
        row = db.execute(
            "SELECT source,attempts FROM reviews r JOIN chats c ON c.id=r.chat WHERE r.id=?",
            (identifier,),
        ).fetchone()
        if row is None:
            return
        source, attempt = row
        traces.review(db, identifier, source, outcome, error, attempt, start, when, steps)
        labels = {"source": source, "outcome": outcome}
        if error:
            labels["failure"] = error
        enqueue(db, when, "review.attempt", 1, labels)
        flush(db, source)

    writes = _writes.get()
    if writes is not None:
        # Initialize the SDK before taking SQLite's write lock.
        writes.insert(0, publish)
