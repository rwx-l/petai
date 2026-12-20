"""OTLP delivery to a temporary loopback receiver. No remote account or TLS endpoint."""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

import pytest
from opentelemetry.proto.collector.metrics.v1.metrics_service_pb2 import ExportMetricsServiceRequest
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import (
    ExportTraceServiceRequest,
    ExportTraceServiceResponse,
)

from tailor import automatic, cli, hosts


def test_export(
    rollout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Preview is local and acknowledged spans are sent once.

    Why: the collector must not be on the critical path of capture or review.
    How: count real binary uploads with a local server and simulate partial acceptance.
    Covers: explicit opt-in, metrics and trace decoding, retry and partial-success handling.
    Not covered: external collector configuration and TLS.
    """
    received: list[tuple[str, bytes]] = []
    reply = ExportTraceServiceResponse()

    class Receiver(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            received.append((self.path, self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(200)
            self.send_header("Content-Type", "application/x-protobuf")
            self.end_headers()
            if self.path == "/v1/traces":
                self.wfile.write(reply.SerializeToString())

    automatic.configure(True)
    hosts.missed("opencode", "incomplete")
    with HTTPServer(("127.0.0.1", 0), Receiver) as server:
        endpoint = f"http://127.0.0.1:{server.server_port}"
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def export(*args: str) -> dict[str, object]:
            monkeypatch.setattr(sys, "argv", ["tailor", "export", "--endpoint", endpoint, *args])
            assert cli.main() == 0
            return dict(json.loads(capsys.readouterr().out))

        try:
            assert export()["spans"] == 1
            assert received == []
            assert export("--apply")["spans"] == 1
            assert [p for p, _ in received] == ["/v1/metrics", "/v1/traces"]
            metrics = ExportMetricsServiceRequest.FromString(received[0][1])
            assert metrics.resource_metrics[0].scope_metrics[0].metrics
            spans = ExportTraceServiceRequest.FromString(received[1][1])
            assert spans.resource_spans[0].scope_spans[0].spans[0].name == "tailor.capture"
            assert export("--apply")["spans"] == 0
            hosts.missed("petai", "incomplete")
            reply.partial_success.rejected_spans = 1
            assert export("--apply")["rejected_spans"] == 1
            assert export()["spans"] == 0
            reply.Clear()
            hosts.missed("opencode", "incomplete")
            monkeypatch.setenv("TAILOR_OTLP_ENDPOINT", endpoint)
            automatic.work("missing-job")
            assert [p for p, _ in received[-2:]] == ["/v1/metrics", "/v1/traces"]
            assert export()["spans"] == 0
        finally:
            server.shutdown()
            thread.join(timeout=2)
    hosts.missed("petai", "incomplete")
    monkeypatch.setenv("TAILOR_OTLP_ENDPOINT", endpoint)
    automatic.work("missing-job")
    assert export()["spans"] == 1
