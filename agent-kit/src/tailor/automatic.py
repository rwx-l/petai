"""Queue one independent review per completed reply and retain its evidence."""

import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

from tailor import (
    ReviewError,
    archive,
    gaps,
    index,
    metrics,
    reconciliation,
    search,
    semantic,
    traces,
)
from tailor.bookmarks import storage
from tailor.capture import check_results
from tailor.recognition import DISCOVERY, Occasion, recognise
from tailor.review import Row
from tailor.windows import HISTORY, OVERHEAD, Window, windows
lazy from tailor import collector

FAILURES = (
    OSError,
    ValueError,
    TypeError,
    KeyError,
    RecursionError,
    ReviewError,
    sqlite3.Error,
    subprocess.SubprocessError,
)


def enabled(db: sqlite3.Connection) -> bool:
    return db.execute("SELECT 1 FROM automatic").fetchone() is not None


def configure(active: bool) -> None:
    with storage() as db:
        if active:
            db.execute("INSERT OR IGNORE INTO automatic VALUES (1)")
        else:
            db.execute("DELETE FROM automatic")
            db.execute("DELETE FROM checkpoints")
            db.execute(
                "UPDATE reviews SET status='cancelled' WHERE status IN ('queued','running','retry')"
            )


def status() -> str:
    with storage() as db:
        counts = dict(db.execute("SELECT status,count(*) FROM reviews GROUP BY status"))
        chats = dict(db.execute("SELECT source,count(*) FROM chats GROUP BY source"))
        capture: dict[str, dict[str, int]] = {}
        for source, outcome, total in db.execute("SELECT source,outcome,total FROM capture_counts"):
            capture.setdefault(source, {})[outcome] = total
        reasons = dict(
            db.execute(
                "SELECT reason,count(*) FROM reviews WHERE status IN ('retry','failed') GROUP BY reason"
            )
        )
        return json.dumps(
            {
                "enabled": enabled(db),
                "recognition": "gaps",
                "chats": chats,
                "capture": capture,
                "capture_checks": check_results(db),
                "history_gaps": db.execute("SELECT count(*) FROM gaps").fetchone()[0],
                "reviews": counts,
                "errors": reasons,
                "local_encoder": semantic.installed(),
            }
        )


def submit(
    project: Path, source: str, session: str, rows: list[Row], *, retried: bool = False
) -> None:
    """A slow model must never hold the conversation or inherit its terminal."""
    with storage() as db:
        job = archive.append(db, str(project), source, session, rows, retried=retried)
    if job is None:
        return
    launch(job)


def launch(job: str) -> None:
    # Use the installed package or the bundled executable, never code in the chat's cwd.
    args = [sys.executable]
    if not getattr(sys, "frozen", False):
        args.extend(["-I", "-m", "tailor.cli"])
    subprocess.Popen(  # noqa: S603  # fixed interpreter, internal ID, no shell
        [*args, "process", job],
        cwd=Path.home(),
        start_new_session=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env={
            k: os.environ[k]
            for k in ("HOME", "PATH", "CODEX_HOME", "XDG_STATE_HOME", "TAILOR_OTLP_ENDPOINT")
            if k in os.environ
        },
    )


# The lease exceeds the login, local search and reviewer timeouts. A later
# worker can recover a dead process, but only the current attempt may commit.
LEASE = 300
BACKOFF = (15, 90)


def claim(identifier: str) -> int | None:
    with storage() as db:
        db.execute(
            """UPDATE reviews SET status='failed',reason='worker-expired'
               WHERE id=? AND status='running' AND due<=unixepoch() AND attempts>=?""",
            (identifier, len(BACKOFF) + 1),
        )
        row = db.execute(
            """UPDATE reviews SET status='running', attempts=attempts+1,
                    due=unixepoch()+?, reason=NULL
               WHERE id=? AND status IN ('queued','retry','running') AND due<=unixepoch()
               AND EXISTS(SELECT 1 FROM automatic) RETURNING attempts""",
            (LEASE, identifier),
        ).fetchone()
        return int(row["attempts"]) if row else None


def review_part(job: sqlite3.Row, part: int, window: Window) -> list[Occasion] | None:
    """Reuse a successful part only on retry of this job with identical evidence."""
    rows = window.rows()
    digest = hashlib.sha256(
        json.dumps([DISCOVERY, window.first, rows], sort_keys=True).encode()
    ).hexdigest()
    key = (job["id"], job["attempts"])
    with storage() as db:
        lease = db.execute(
            """UPDATE reviews SET due=unixepoch()+?
               WHERE id=? AND status='running' AND attempts=?""",
            (LEASE, *key),
        )
        if not lease.rowcount:
            return None
        cached = db.execute(
            "SELECT marks FROM checkpoints WHERE job=? AND part=? AND digest=?",
            (job["id"], part, digest),
        ).fetchone()
    if cached:
        metrics.note("review.checkpoint", outcome="reused")
        marks = [Occasion(**m) for m in json.loads(cached["marks"])]
    else:
        with traces.phase("discovery"):
            marks = recognise(rows, window.first)
        with storage() as db:
            db.execute(
                """INSERT OR REPLACE INTO checkpoints
                   SELECT id,?,?,? FROM reviews WHERE id=? AND status='running' AND attempts=?""",
                (part, digest, json.dumps([asdict(m) for m in marks]), *key),
            )
    return [window.restore(m) for m in marks]


def earlier_exchanges(matches: list[sqlite3.Row]) -> tuple[list[Row], dict[int, sqlite3.Row]]:
    # Relevance order can reverse an instruction and its subsequent withdrawal.
    # Give each chat a temporary number without exposing its identity.
    context: list[Row] = []
    prior: dict[int, sqlite3.Row] = {}
    threads: dict[str, int] = {}
    for row in matches:
        threads.setdefault(row["chat"], len(threads))
    ordered = sorted(matches, key=lambda r: (threads[r["chat"]], r["n"]))
    for i, row in enumerate(ordered):
        origin = {
            "other_exchange": i,
            "other_chat": threads[row["chat"]],
        }
        if row["prompt"]:
            context.append({"event": "assistant", "text": row["prompt"], **origin})
        context.append({"event": "user", "text": row["text"], **origin})
        prior[len(context)] = row
    return context, prior


def historical_work(db: sqlite3.Connection, job: sqlite3.Row, new: list[Row]) -> list[Row]:
    """Offer earlier project edits and decisions without making them answer citations."""
    query = " ".join(str(row["text"]) for row in new if row["event"] != "user")[:1024]
    if not query.strip():
        return []
    boundary = db.execute(
        "SELECT rowid FROM records WHERE chat=? AND n=?", (job["chat"], job["first"])
    ).fetchone()[0]
    scope = search.Scope(job["project"], chat=job["chat"], before=boundary)
    context: list[Row] = []
    for row in search.candidates(db, scope, [query]):
        if row["event"] not in ("assistant", "edit"):
            continue
        context.append(
            {
                "event": row["event"],
                "text": row["text"][row["start"] : row["stop"]],
                "other_exchange": -len(context) - 1,
            }
        )
        if len(context) == 4:
            break
    return context


def run_review(identifier: str, attempt: int) -> None:
    started = time.monotonic()
    with storage() as db:
        job = db.execute(
            """SELECT reviews.*,chats.source,chats.session,chats.project,r.digest
              FROM reviews JOIN chats ON chats.id=reviews.chat
              JOIN records r ON r.chat=reviews.chat AND r.n=reviews.last
              WHERE reviews.id=? AND reviews.status='running' AND attempts=?""",
            (identifier, attempt),
        ).fetchone()
        if job is None:
            return
        rows = archive.read(db, job["chat"], job["last"], job["digest"])
        new = rows[job["first"] - 1 :]
        context, prior = earlier_exchanges(archive.related(db, job, new))
        context.extend(historical_work(db, job, new))
        relevant = ()
        if sum(len(str(r["text"])) + OVERHEAD for r in rows) > HISTORY and semantic.questions(new):
            local = archive.related(db, job, new, same_chat=True)
            relevant = tuple(r["n"] + len(context) for r in local)
    for row in rows:
        if isinstance(n := row.get("in_reply_to"), int):
            row["in_reply_to"] = n + len(context)
    marks = []
    first = job["first"]
    for part, window in enumerate(windows(context + rows, len(context) + first, relevant)):
        result = review_part(job, part, window)
        if result is None:
            return
        marks.extend(result)
    findings = [replace(m, record=m.record - len(context)) for m in marks if m.subject]
    plan = None
    if findings:
        with traces.phase("reconciliation"):
            plan = reconciliation.plan(job, findings, rows, LEASE)
    with storage() as db:
        updated = db.execute(
            "UPDATE reviews SET status='done' WHERE id=? AND status='running' AND attempts=?",
            (identifier, attempt),
        )
        if updated.rowcount:
            if plan is not None:
                reconciliation.publish(db, job, *plan, prior, len(context))
            db.execute("DELETE FROM checkpoints WHERE job=?", (identifier,))
            metrics.note("review.duration", time.monotonic() - started, outcome="done")
            metrics.finish(db, identifier, "done")


def failure(exc: Exception) -> tuple[str, bool]:
    if isinstance(exc, PermissionError):
        return "chatgpt-login-required", False
    if isinstance(exc, FileNotFoundError):
        return "missing-executable", False
    if isinstance(exc, subprocess.TimeoutExpired):
        return "timeout", True
    if isinstance(exc, subprocess.CalledProcessError):
        return "reviewer-exit", True
    if isinstance(exc, (sqlite3.OperationalError, OSError)):
        return "storage-or-process", True
    return "invalid-evidence-or-result", False


def process(identifier: str) -> None:
    while (attempt := claim(identifier)) is not None:
        with metrics.pending.set([]), traces.stages.set([]):
            started = time.monotonic()
            try:
                run_review(identifier, attempt)
            except FAILURES as exc:
                reason, transient = failure(exc)
                delay = BACKOFF[attempt - 1] if transient and attempt <= len(BACKOFF) else 0
                status = "retry" if delay else "failed"
                with storage() as db:
                    changed = db.execute(
                        """UPDATE reviews SET status=?,reason=?,due=unixepoch()+?
                           WHERE id=? AND status='running' AND attempts=?""",
                        (status, reason, delay, identifier, attempt),
                    )
                    if not changed.rowcount:
                        return
                    metrics.note("review.duration", time.monotonic() - started, outcome=status)
                    metrics.finish(db, identifier, status, reason)
                if not delay:
                    return
                time.sleep(delay)
            else:
                return


def work(identifier: str) -> None:
    # Index independently of reviewer login and provider availability.
    with storage() as db:
        project = db.execute(
            "SELECT project FROM reviews JOIN chats ON chat=chats.id WHERE reviews.id=?",
            (identifier,),
        ).fetchone()
        if project and enabled(db) and semantic.installed():
            try:
                while enabled(db) and (batch := index.pending(db, project[0])):
                    index.embed(db, project[0], batch, [])
            except OSError, ValueError, subprocess.SubprocessError:
                # Keep the missing vectors pending. Lexical review can still proceed.
                db.rollback()
    process(identifier)
    # A crashed worker cannot schedule its own replacement. Subsequent host
    # events provide a wake-up even after a restart or failed launch.
    with storage() as db:
        pending = db.execute(
            """SELECT id FROM reviews WHERE status IN ('queued','retry','running')
               AND due<=unixepoch() ORDER BY created"""
        ).fetchall()
    for row in pending:
        process(row["id"])
    if endpoint := os.environ.get("TAILOR_OTLP_ENDPOINT", ""):
        collector.automatic(endpoint)


def retry(*, apply: bool) -> str:
    with storage() as db:
        db.execute("BEGIN IMMEDIATE")
        if not enabled(db):
            message = "Enable automatic review before retrying."
            raise ReviewError(message)
        jobs = db.execute(
            """SELECT id FROM reviews WHERE status='failed' OR
               (status IN ('queued','running','retry') AND due<=unixepoch()) ORDER BY created"""
        ).fetchall()
        if apply and jobs:
            db.execute("UPDATE reviews SET status='queued',attempts=0,due=0 WHERE status='failed'")
    if apply and jobs:
        launch(jobs[0]["id"])
    return json.dumps({"eligible": len(jobs), "submitted": apply and bool(jobs)})


def forget(chat: str, *, apply: bool) -> str:
    with storage() as db:
        selected = db.execute("SELECT source,session FROM chats WHERE id=?", (chat,)).fetchone()
        if selected is None:
            message = "Unknown archived chat."
            raise ReviewError(message)
        if apply:
            db.execute("PRAGMA secure_delete=ON")
            db.execute(
                "DELETE FROM anchors WHERE id IN (SELECT id FROM bookmarks WHERE path=?)",
                ("archive:" + chat,),
            )
            db.execute(
                "DELETE FROM inspections WHERE id IN (SELECT id FROM bookmarks WHERE path=?)",
                ("archive:" + chat,),
            )
            db.execute(
                "DELETE FROM feedback WHERE id IN (SELECT id FROM bookmarks WHERE path=?)",
                ("archive:" + chat,),
            )
            db.execute("DELETE FROM bookmarks WHERE path=?", ("archive:" + chat,))
            db.execute("DELETE FROM replies WHERE chat=?", (chat,))
            gaps.forget(db, chat)
            db.execute("DELETE FROM records WHERE chat=?", (chat,))
            db.execute(
                "DELETE FROM checkpoints WHERE job IN (SELECT id FROM reviews WHERE chat=?)",
                (chat,),
            )
            db.execute("DELETE FROM reviews WHERE chat=?", (chat,))
            db.execute("DELETE FROM gaps WHERE chat=?", (chat,))
            db.execute("DELETE FROM chats WHERE id=?", (chat,))
        return json.dumps({"deleted": apply, **dict(selected)})


def chats() -> str:
    with storage() as db:
        return "".join(
            json.dumps(dict(row)) + "\n" for row in db.execute("SELECT * FROM chats ORDER BY id")
        )
