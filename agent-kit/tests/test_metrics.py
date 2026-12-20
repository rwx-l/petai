"""Exercise local metrics on synthetic input without an external collector."""

import json
import sys
import time
from datetime import date
from pathlib import Path

import pytest
from conftest import SESSION, event
from google.protobuf.json_format import Parse
from opentelemetry.proto.collector.metrics.v1.metrics_service_pb2 import ExportMetricsServiceRequest

from tailor import automatic, bookmarks, cli, hosts, metrics, recognition


def test_capture_metrics(
    rollout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """OTLP cumulative counters survive multiple CLI calls and omit conversation data.

    Why: a repeated export must preserve the start time and avoid leaking host metadata.
    How: count missing replies across connections and inspect the CLI wire format.
    Covers: disabled capture, synthetic checks, user privacy, sum temporality and units.
    Not covered: transport to a running collector.
    """

    def export() -> dict[str, object]:
        monkeypatch.setattr(sys, "argv", ["tailor", "metrics", "--otlp"])
        assert cli.main() == 0
        raw = capsys.readouterr().out
        assert str(rollout.parent) not in raw
        assert "private" not in raw
        (resource,) = json.loads(raw)["resourceMetrics"]
        assert {"key": "service.name", "value": {"stringValue": "tailor"}} in resource["resource"][
            "attributes"
        ]
        (scope,) = resource["scopeMetrics"]
        return {metric["name"]: metric for metric in scope.get("metrics", [])}

    automatic.configure(True)
    hosts.missed("opencode", "incomplete")
    first = export()
    assert "tailor.capture.check" in first
    capture = first["tailor.capture"]
    assert isinstance(capture, dict)
    assert capture["unit"] == "{notification}"
    stream = capture["sum"]
    assert stream["aggregationTemporality"] == 2
    assert stream["isMonotonic"] is True
    (point,) = stream["dataPoints"]
    assert point["asInt"] == "1"
    assert {a["key"]: a["value"]["stringValue"] for a in point["attributes"]} == {
        "tailor.source": "opencode",
        "tailor.outcome": "incomplete",
    }
    hosts.missed("opencode", "incomplete")
    automatic.configure(False)
    hosts.missed("opencode", "incomplete")
    second = export()["tailor.capture"]
    assert isinstance(second, dict)
    (later,) = second["sum"]["dataPoints"]
    assert later["asInt"] == "2"
    assert later["startTimeUnixNano"] == point["startTimeUnixNano"]
    assert (
        int(later["timeUnixNano"]) >= int(point["timeUnixNano"]) > int(point["startTimeUnixNano"])
    )


def test_retry_metrics(
    rollout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The final mismatch is distinct from an unsaved reply.

    Why: totals alone cannot show the cost or value of each retry.
    How: start with a prompt and append a stale reply during the first wait.
    Covers: measured reads, parsing, waits, comparison and synthetic test exclusion.
    Not covered: elapsed time accuracy with an unmodified clock.
    """

    def append_once(delay: float) -> None:
        if delay == 0.05:
            with rollout.open("a") as stream:
                stream.write(event("agent_message", message="stale"))

    automatic.configure(True)
    monkeypatch.setattr(time, "sleep", append_once)
    hosts.completed(
        "codex",
        {
            "hook_event_name": "Stop",
            "session_id": SESSION,
            "cwd": str(Path.cwd()),
            "transcript_path": str(rollout),
            "last_assistant_message": "expected",
        },
    )
    monkeypatch.setattr(sys, "argv", ["tailor", "metrics"])
    assert cli.main() == 0
    data = json.loads(capsys.readouterr().out)
    attempts = [p["attributes"] for p in data if p["name"] == "tailor.capture.attempt"]
    assert attempts == [
        {
            "source": "codex",
            "attempt": str(n),
            "comparison": "provided",
            "outcome": "missing" if n == 1 else "mismatch",
        }
        for n in range(1, 5)
    ]
    duration = {
        p["attributes"]["phase"]: p["count"] for p in data if p["name"] == "tailor.capture.duration"
    }
    assert duration == {"read": 4, "parse": 4, "wait": 3}


def test_day_boundary(
    rollout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A UTC date query selects that day's counts while OTLP stays cumulative.

    Why: debugging one day should leave monitoring streams intact.
    How: count notifications on either side of midnight and parse the wire request.
    Covers: UTC boundaries, empty days and decoding using the official OTLP schema.
    Not covered: a collector backend or long-term retention.
    """

    def read(*args: str) -> str:
        monkeypatch.setattr(sys, "argv", ["tailor", "metrics", *args])
        assert cli.main() == 0
        return capsys.readouterr().out

    automatic.configure(True)
    clock = 1_735_689_600_000_000_000 - 1
    monkeypatch.setattr(time, "time_ns", lambda: clock)
    hosts.missed("petai", "incomplete")
    clock += 1
    hosts.missed("petai", "incomplete")
    hosts.missed("petai", "incomplete")
    clock += 1
    for day, count in (("2024-12-31", 1), ("2025-01-01", 2)):
        points = json.loads(read("--day", day))
        (point,) = [p for p in points if p["name"] == "tailor.capture"]
        assert point["sum"] == count
    assert json.loads(read("--day", "2025-01-02")) == []
    request = ExportMetricsServiceRequest()
    Parse(read("--otlp"), request)
    scope = request.resource_metrics[0].scope_metrics[0]
    (capture,) = [m for m in scope.metrics if m.name == "tailor.capture"]
    assert capture.sum.data_points[0].as_int == 3
    assert capture.sum.data_points[0].start_time_unix_nano == clock - 2


def test_late_flush(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Buffered samples retain event time even when an earlier writer finishes last.

    Why: a comparison spanning midnight must not move usage to the next day.
    How: flush in reverse order after midnight, then read daily and cumulative points.
    Covers: UTC bucketing and the earliest cumulative start time.
    Not covered: system clock corrections.
    """
    midnight = 1735689600000000000
    clock = midnight - 2
    monkeypatch.setattr(time, "time_ns", lambda: clock)
    with metrics.pending.set([]):
        metrics.note("reviewer.input", 3, phase="discovery")
        clock += 1
        with bookmarks.storage() as db:
            metrics.record(db, "reviewer.input", 2, phase="discovery", source="codex")
        clock += 2
        with bookmarks.storage() as db:
            metrics.flush(db, "codex")
    with bookmarks.storage() as db:
        (point,) = metrics.read(db, date(2024, 12, 31))
        assert (point.start, point.total) == (midnight - 2, 5)
        assert metrics.read(db, date(2025, 1, 1)) == []


def test_json_usage() -> None:
    """Provider counters are read without saving JSONL message bodies.

    Why: bytes and token usage are different measurements.
    How: supply a Codex JSONL stream with cached input and a structured reply.
    Covers: counted usage and a response with no usage details.
    Not covered: account billing.
    """
    result = {"observations": []}
    data = [
        {"type": "item.completed", "item": {"type": "agent_message", "text": json.dumps(result)}},
        {
            "type": "turn.completed",
            "usage": {
                "input_tokens": 140,
                "output_tokens": 16,
                "cached_input_tokens": 90,
                "reasoning_output_tokens": 5,
            },
        },
    ]
    with metrics.pending.set([]):
        assert (
            recognition.response(b"\n".join(json.dumps(row).encode() for row in data), "discovery")
            == result
        )
        assert recognition.response(json.dumps(result).encode(), "discovery") == result
        usage = {
            a["kind"]: v
            for _, name, v, a in metrics.pending.get() or ()
            if name == "reviewer.tokens"
        }
        assert usage == {"input": 140, "output": 16, "cached_input": 90, "reasoning_output": 5}
