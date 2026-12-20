"""Explicit OTLP/HTTP protobuf delivery, always outside the archive write lock."""

import logging
import sqlite3
from http.client import HTTPConnection, HTTPException, HTTPSConnection
from urllib.parse import SplitResult, urlsplit
from uuid import uuid7

from google.protobuf.message import DecodeError
from opentelemetry.proto.collector.metrics.v1.metrics_service_pb2 import (
    ExportMetricsServiceResponse,
)
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceResponse

from tailor import ReviewError, metrics, traces
from tailor.bookmarks import storage
from tailor.review import Row

LIMIT = 4 * 1024 * 1024


def destination(endpoint: str) -> SplitResult:
    url = urlsplit(endpoint)
    local = url.scheme == "http" and url.hostname in ("localhost", "127.0.0.1", "::1")
    if (
        (url.scheme != "https" and not local)
        or url.hostname is None
        or url.username is not None
        or url.query
        or url.fragment
    ):
        message = "Use an HTTPS collector base URL or HTTP on loopback, without credentials or query parameters."
        raise ReviewError(message)
    return url


def post(url: SplitResult, signal: str, data: bytes) -> bytes:
    client = HTTPSConnection if url.scheme == "https" else HTTPConnection
    connection = client(str(url.hostname), url.port, timeout=4)
    try:
        path = url.path.rstrip("/") + "/v1/" + signal
        connection.request("POST", path, data, {"Content-Type": "application/x-protobuf"})
        response = connection.getresponse()
        body = response.read(LIMIT + 1)
        if (
            response.status != 200
            or len(body) > LIMIT
            or response.headers.get_content_type() != "application/x-protobuf"
        ):
            message = f"Invalid OTLP {signal} response (HTTP {response.status})."
            raise ReviewError(message)
        return body
    finally:
        connection.close()


def deliver(url: SplitResult, points: list[metrics.Point], spans: list[Row]) -> Row:
    result: Row = {"metrics": len(points), "spans": len(spans)}
    if points:
        raw = post(url, "metrics", metrics.request(points).SerializeToString())
        reply = ExportMetricsServiceResponse.FromString(raw)
        result["rejected_points"] = reply.partial_success.rejected_data_points
    if spans:
        response = post(url, "traces", traces.request(spans).SerializeToString())
        accepted = ExportTraceServiceResponse.FromString(response)
        result["rejected_spans"] = accepted.partial_success.rejected_spans
        # OTLP partial success is terminal. The receiver cannot identify rejected IDs.
        with storage() as db:
            db.executemany("UPDATE spans SET sent=1 WHERE seq=?", [(s["seq"],) for s in spans])
    return result


def export(endpoint: str, *, apply: bool) -> Row:
    """Serialize exporters without holding the SQLite write lock during network I/O."""
    token = uuid7().hex
    try:
        url = destination(endpoint)
        with storage() as db:
            if apply:
                db.execute(
                    "CREATE TABLE IF NOT EXISTS export_lease(slot INTEGER PRIMARY KEY,token TEXT,expires INTEGER)"
                )
                claimed = db.execute(
                    """INSERT INTO export_lease VALUES(1,?,unixepoch()+60)
                    ON CONFLICT(slot) DO UPDATE SET token=excluded.token,expires=excluded.expires
                    WHERE expires<=unixepoch()""",
                    (token,),
                )
                if not claimed.rowcount:
                    message = "Another collector export is running."
                    raise ReviewError(message)
            points = metrics.read(db)
            spans = traces.read(db, limit=traces.LIMIT, unsent=True)
        if not apply:
            return {"metrics": len(points), "spans": len(spans), "applied": False}
        try:
            return {"applied": True, **deliver(url, points, spans)}
        finally:
            with storage() as db:
                db.execute("DELETE FROM export_lease WHERE token=?", (token,))
    except OSError, HTTPException, DecodeError, ValueError, OverflowError:
        message = "Collector delivery failed. Unacknowledged spans remain local."
        raise ReviewError(message) from None


def automatic(endpoint: str) -> None:
    try:
        result = export(endpoint, apply=True)
    except ReviewError, sqlite3.Error:
        logging.getLogger(__name__).warning("Tailor could not export telemetry.")
    else:
        if result.get("rejected_points") or result.get("rejected_spans"):
            logging.getLogger(__name__).warning("Collector rejected part of the Tailor export.")
