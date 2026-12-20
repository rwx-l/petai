"""Offline paired measurements, using separate disposable archives and fixed model output."""

import json
import os
import sqlite3
import statistics
import sys
import tempfile
from contextlib import ExitStack, nullcontext
from pathlib import Path
from time import perf_counter_ns
from unittest.mock import patch

from tailor import automatic, bookmarks, hosts, metrics, recognition, reconciliation, traces
from tailor.review import Row

N = 50


def discovery(instructions: str, properties: Row, evidence: Row) -> Row:
    return {
        "observations": [
            {
                "kind": "expectation",
                "subject": "Calendar timezone",
                "label": "Calendar timezone",
                "quote": "Use UTC.",
                "record": evidence["first_new"],
                "occurrence": 1,
            }
        ]
    }


def match(instructions: str, properties: Row, evidence: Row) -> Row:
    return {"decisions": [{"item": 1, "candidate": 1, "relation": "continuation"}]}


def ignore(*args: object, **kwargs: object) -> None:
    return


def baseline(db: sqlite3.Connection) -> sqlite3.Connection:
    return db


def trial(enabled: bool) -> Row:
    with tempfile.TemporaryDirectory() as temp, ExitStack() as stack:
        base = Path(temp)
        stack.enter_context(patch.dict(os.environ, {"HOME": temp, "XDG_STATE_HOME": temp}))
        stack.enter_context(patch.object(recognition, "ask", discovery))
        stack.enter_context(patch.object(reconciliation, "ask", match))
        queue: list[str] = []
        stack.enter_context(patch.object(automatic, "launch", queue.append))
        automatic.configure(True)
        with bookmarks.storage() as db:
            db.execute("INSERT INTO capture_checks VALUES(unixepoch(),'opencode',1)")
        if not enabled:
            for name in ("record", "defer", "note", "finish"):
                stack.enter_context(patch.object(metrics, name, ignore))
            stack.enter_context(patch.object(metrics, "transaction", baseline))
            stack.enter_context(patch.object(traces, "phase", nullcontext))
        path = base / "tailor/bookmarks.sqlite3"
        size = path.stat().st_size
        capture = []
        worker = []
        for n in range(N):
            event: Row = {
                "hook_event_name": "Stop",
                "session_id": f"ses_{n}",
                "cwd": str(Path.cwd()),
                "messages": [
                    {"type": "user", "text": "Use UTC."},
                    {"type": "assistant", "content": [{"type": "text", "text": "OK."}]},
                ],
            }
            start = perf_counter_ns()
            hosts.completed("opencode", event)
            queued = perf_counter_ns()
            automatic.process(queue.pop())
            stop = perf_counter_ns()
            capture.append((queued - start) / 1e6)
            worker.append((stop - queued) / 1e6)
        with bookmarks.storage() as db:
            assert db.execute("SELECT count(*) FROM gap_evidence").fetchone()[0] == N
            assert db.execute("SELECT count(*) FROM spans").fetchone()[0] == (
                4 * N if enabled else 0
            )
            pages = dict(db.execute("SELECT name,sum(pgsize) FROM dbstat GROUP BY name"))
        return {
            "enabled": enabled,
            "jobs": N,
            "growth": path.stat().st_size - size,
            "capture_ms": statistics.median(capture),
            "worker_ms": statistics.median(worker),
            "spans_bytes": pages["spans"],
            "metrics_bytes": pages["metric_points"],
        }


if __name__ == "__main__":
    start = perf_counter_ns()
    traces.tracer()
    sys.stdout.write(
        json.dumps({"sdk_initialization_ms": (perf_counter_ns() - start) / 1e6}) + "\n"
    )
    for mode in (False, True, True, False, False, True):
        sys.stdout.write(json.dumps(trial(mode)) + "\n")
