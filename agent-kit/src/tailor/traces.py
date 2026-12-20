"""Bounded local trace history. Capture never loads the SDK on the host path."""

import json
import secrets
import sqlite3
import time
from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from functools import cache

lazy from google.protobuf.json_format import MessageToDict
lazy from opentelemetry import trace
lazy from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest
lazy from opentelemetry.sdk.resources import Resource
lazy from opentelemetry.sdk.trace import TracerProvider
lazy from opentelemetry.sdk.trace.sampling import ALWAYS_ON

from tailor.review import Row

LIMIT = 4096
capture_start: ContextVar[int] = ContextVar("capture_start", default=0)


@dataclass(frozen=True)
class Stage:
    name: str
    start: int
    end: int
    failed: bool


stages: ContextVar[list[Stage] | None] = ContextVar("stages", default=None)


@contextmanager
def phase(name: str) -> Generator[None]:
    start = time.time_ns()
    failed = True
    try:
        yield
        failed = False
    finally:
        active = stages.get()
        if active is not None:
            active.append(Stage(name, start, time.time_ns(), failed))


def initialise(db: sqlite3.Connection) -> None:
    db.execute("""CREATE TABLE IF NOT EXISTS spans(
        seq INTEGER PRIMARY KEY AUTOINCREMENT, job TEXT, trace_id TEXT, span_id TEXT,
        parent TEXT, name TEXT, start_ns INTEGER, end_ns INTEGER, source TEXT,
        outcome TEXT, error TEXT, attempt INTEGER, sent INTEGER DEFAULT 0)""")
    db.execute("CREATE INDEX IF NOT EXISTS trace_parent ON spans(job) WHERE job IS NOT NULL")
    db.execute("CREATE INDEX IF NOT EXISTS by_trace ON spans(trace_id)")


def save(
    db: sqlite3.Connection,
    job: str | None,
    trace_id: str,
    span_id: str,
    parent: str,
    stage: Stage,
    source: str,
    outcome: str,
    error: str,
    attempt: int,
) -> None:
    db.execute(
        """INSERT INTO spans(job,trace_id,span_id,parent,name,start_ns,end_ns,
        source,outcome,error,attempt) VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (
            job,
            trace_id,
            span_id,
            parent,
            "tailor." + stage.name,
            stage.start,
            stage.end,
            source,
            outcome,
            error,
            attempt,
        ),
    )
    db.execute("DELETE FROM spans WHERE seq <= (SELECT max(seq) FROM spans)-?", (LIMIT,))


def capture(db: sqlite3.Connection, job: str | None, source: str, outcome: str, end: int) -> None:
    error = (
        outcome if outcome in ("read_error", "incomplete", "retry_exhausted", "history_gap") else ""
    )
    stage = Stage("capture", capture_start.get() or end, end, bool(error))
    save(db, job, secrets.token_hex(16), secrets.token_hex(8), "", stage, source, outcome, error, 0)


@cache
def tracer() -> trace.Tracer:
    # Keep the host's global provider, resource detectors and exporters untouched.
    provider = TracerProvider(
        resource=Resource({"service.name": "tailor"}), sampler=ALWAYS_ON, shutdown_on_exit=False
    )
    return provider.get_tracer("tailor")


def review(
    db: sqlite3.Connection,
    job: str,
    source: str,
    outcome: str,
    error: str,
    attempt: int,
    started: int,
    ended: int,
    steps: list[Stage],
) -> None:
    """Materialize measured intervals after the worker has committed its result."""
    sdk = tracer()
    row = db.execute("SELECT trace_id,span_id FROM spans WHERE job=?", (job,)).fetchone()
    parent = trace.INVALID_SPAN
    if row:
        ctx = trace.SpanContext(int(row[0], 16), int(row[1], 16), True, trace.TraceFlags(1))
        parent = trace.NonRecordingSpan(ctx)
    root = Stage("review", started, ended, bool(error))
    for stage in [root, *steps]:
        status = outcome if stage is root else "failed" if stage.failed else "done"
        reason = error if stage.failed else ""
        span = sdk.start_span(
            "tailor." + stage.name,
            context=trace.set_span_in_context(parent),
            start_time=stage.start,
            attributes={
                "tailor.source": source,
                "tailor.outcome": status,
                "tailor.attempt": attempt,
            },
        )
        if reason:
            span.set_status(trace.StatusCode.ERROR, reason)
        span.end(end_time=stage.end)
        state = span.get_span_context()
        link = parent.get_span_context()
        save(
            db,
            None,
            f"{state.trace_id:032x}",
            f"{state.span_id:016x}",
            f"{link.span_id:016x}" if link.is_valid else "",
            stage,
            source,
            status,
            reason,
            attempt,
        )
        if stage is root:
            parent = span


def read(
    db: sqlite3.Connection, identifier: str | None = None, limit: int = 100, *, unsent: bool = False
) -> list[Row]:
    return [
        dict(r)
        for r in db.execute(
            """SELECT seq,trace_id,span_id,parent,name,start_ns,end_ns,
        source,outcome,error,attempt FROM spans
        WHERE (? IS NULL OR trace_id=?) AND (NOT ? OR sent=0) ORDER BY seq DESC LIMIT ?""",
            (identifier, identifier, unsent, limit),
        )
    ]


def request(rows: list[Row]) -> ExportTraceServiceRequest:
    message = ExportTraceServiceRequest()
    resource = message.resource_spans.add()
    resource.resource.attributes.add(key="service.name").value.string_value = "tailor"
    scope = resource.scope_spans.add()
    scope.scope.name = "tailor"
    for row in rows:
        span = scope.spans.add(
            name=str(row["name"]),
            kind=1,
            trace_id=bytes.fromhex(str(row["trace_id"])),
            span_id=bytes.fromhex(str(row["span_id"])),
            parent_span_id=bytes.fromhex(str(row["parent"])),
            start_time_unix_nano=int(str(row["start_ns"])),
            end_time_unix_nano=int(str(row["end_ns"])),
            flags=1,
        )
        for key in ("source", "outcome"):
            span.attributes.add(key="tailor." + key).value.string_value = str(row[key])
        if row["attempt"]:
            span.attributes.add(key="tailor.attempt").value.int_value = int(str(row["attempt"]))
        if row["error"]:
            span.status.code = 2
            span.status.message = str(row["error"])
            span.attributes.add(key="error.type").value.string_value = str(row["error"])
    return message


def otlp(rows: list[Row]) -> str:
    # OTLP/JSON overrides the protobuf base64 encoding for trace and span IDs.
    data = MessageToDict(request(rows), use_integers_for_enums=True)
    spans = data["resourceSpans"][0]["scopeSpans"][0].get("spans", [])
    for row, span in zip(rows, spans, strict=True):
        span["traceId"] = row["trace_id"]
        span["spanId"] = row["span_id"]
        if row["parent"]:
            span["parentSpanId"] = row["parent"]
    return json.dumps(data)
