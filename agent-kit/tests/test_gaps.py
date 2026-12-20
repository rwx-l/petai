"""Project gaps in disposable archives with an offline Codex substitute.

The executable supplies fixed model answers. Live interpretation and host delivery are excluded.
"""

import base64
import json
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from google.protobuf.json_format import Parse
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest

from tailor import archive, automatic, bookmarks, cli, gaps, memory, recognition, reconciliation
from tailor.review import Row


@pytest.fixture
def project(rollout: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.setenv("HOME", str(tmp_path))
    binary = tmp_path / "bin"
    binary.mkdir()
    monkeypatch.setenv("PATH", str(binary))
    executable = binary / "codex"
    executable.write_text("""#!/usr/bin/python3
import json,sys,pathlib
if sys.argv[1]=='login':
    print('Logged in using ChatGPT')
    sys.exit(0)
home=pathlib.Path.home()
text=sys.stdin.read()
with (home/'requests').open('a') as stream:
    print(json.dumps(text),file=stream)
if '{"first_new"' in text:
    data=json.loads((home/'discovery').read_text())
    for row in data["observations"]:
        row["record"] += json.loads(text[text.index('{"first_new"'):])["first_new"]-1
    print(json.dumps(data))
else:
    print((home/'decisions').read_text())
""")
    executable.chmod(0o700)
    automatic.configure(True)
    return str(Path.cwd())


def observe(
    project: str, text: str, subject: str, *, kind: str = "expectation", at: str | None = None
) -> str:
    event = "user" if kind == "expectation" else "assistant"
    rows: list[Row] = [{"event": event, "text": text}]
    if at is not None:
        rows[0]["at"] = at
    if event == "user":
        rows.append({"event": "assistant", "text": "Understood."})
    finding = {
        "subject": subject,
        "kind": kind,
        "record": 1,
        "quote": text,
        "occurrence": 1,
        "label": "Applies to the handbook",
    }
    (Path.home() / "discovery").write_text(json.dumps({"observations": [finding]}))
    with bookmarks.storage() as db:
        job = archive.append(db, project, "codex", uuid4().hex, rows)
    assert job is not None
    automatic.process(job)
    return job


def test_first_gap(project: str) -> None:
    """A preference alone can open a gap without a bookmark or skill diagnosis.

    Why: initial requests can state a rule even when the agent followed it.
    How: run a queued job on a user prompt followed by an acknowledgement.
    Covers: exact evidence, reopening storage and isolation of the project inventory.
    Not covered: reuse across conversations.
    """
    observe(project, "Number the handbook headings.", "Handbook heading numbers")
    with bookmarks.storage() as db:
        (item,) = gaps.inventory(db, project)
        assert item["status"] == "open"
        assert item["subject"] == "Handbook heading numbers"
        assert gaps.inventory(db, "elsewhere") == []
        detail = gaps.detail(db, project, str(item["id"]))
        assert isinstance(detail["evidence"], list)
        (evidence,) = detail["evidence"]
        assert evidence["quote"] == "Number the handbook headings."
        assert evidence["kind"] == "expectation"
        assert evidence["record"] == 1
    assert bookmarks.pending() == ""


def decide(relation: str, candidate: int = 1) -> None:
    selected = {"item": 1, "candidate": candidate, "relation": relation}
    (Path.home() / "decisions").write_text(json.dumps({"decisions": [selected]}))


def test_reconcile(project: str) -> None:
    """An independent discovery can reopen the same resolved gap in another chat.

    Why: a correction in a restored session may challenge an earlier assessment.
    How: resolve a preference, add a handoff, then observe another failure.
    Covers: scoped shortlist, no discovery bias, retained decisions and recurrence.
    Not covered: model judgement of similarity.
    """
    observe(project, "Number the handbook headings.", "Handbook heading numbers")
    with bookmarks.storage() as db:
        (item,) = gaps.inventory(db, project)
        identifier = str(item["id"])
        gaps.resolve(db, project, identifier, "modify", "Added the numbering rule")
    decide("duplicate")
    observe(project, "Handoff: number headings.", "Numbering the handbook")
    with bookmarks.storage() as db:
        assert gaps.get(db, project, identifier)["status"] == "resolved"
    decide("recurrence")
    observe(project, "I omitted numbering again.", "Handbook numbers", kind="behaviour")
    with bookmarks.storage() as db:
        (item,) = gaps.inventory(db, project)
        assert (item["id"], item["status"], item["chats"]) == (identifier, "open", 3)
        view = gaps.detail(db, project, identifier)
        assert isinstance(view["history"], list)
        assert [r["action"] for r in view["history"]] == ["modify", "reopen"]
        assert isinstance(view["evidence"], list)
        assert [r["relation"] for r in view["evidence"]] == ["new", "duplicate", "recurrence"]
    requests = [json.loads(line) for line in (Path.home() / "requests").read_text().splitlines()]
    assert len(requests) == 5
    assert "Added the numbering rule" not in requests[-2]
    assert "Added the numbering rule" in requests[-1]


def test_merge_and_split(project: str) -> None:
    """Superseded subjects direct new references to the surviving gap.

    Why: the operator can find a duplicate after a handoff or separate a narrower issue.
    How: merge two independent findings, resume the old topic and split one piece out.
    Covers: evidence retention, redirection, explicit split and foreign project isolation.
    Not covered: live matching.
    """
    observe(project, "Require a TOC.", "Navigation")
    decide("new", 0)
    observe(project, "Add a heading list.", "Document headings")
    with bookmarks.storage() as db:
        first, second = gaps.inventory(db, project)
        old, target = str(first["id"]), str(second["id"])
        gaps.merge(db, project, old, target, "Same requirement")
    decide("continuation")
    observe(project, "Check the navigation.", "Navigation")
    with bookmarks.storage() as db:
        assert gaps.get(db, project, old)["status"] == "superseded"
        evidence = gaps.detail(db, project, target)["evidence"]
        assert isinstance(evidence, list)
        assert len(evidence) == 3
        child = gaps.split(
            db, project, target, "Heading checks", [evidence[-1]["id"]], "Separate scope"
        )
    with bookmarks.storage() as db:
        assert len(gaps.inventory(db, project, "open")) == 2
        assert gaps.get(db, project, child)["subject"] == "Heading checks"
        assert gaps.inventory(db, "elsewhere") == []


def test_cli_lifecycle(
    project: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Project search and the gap commands agree on the evidence.

    Why: operators need to check the original records before recording an assessment.
    How: inspect two connected chats, resolve the gap, then forget each chat.
    Covers: CLI filters, cross-chat links, report history, cleanup and removal of the old writer.
    Not covered: modifying skill files.
    """

    def command(*args: str) -> Row:
        monkeypatch.setattr(sys, "argv", ["tailor", *args])
        assert cli.main() == 0
        return dict(json.loads(capsys.readouterr().out))

    observe(project, "Require a contents list.", "Contents")
    decide("support")
    observe(project, "Added the contents list.", "Contents", kind="behaviour")
    item = command("gaps", "--status", "open")
    identifier = str(item["id"])
    assert item["chats"] == 2
    detail = command("gaps", identifier)
    evidence = detail["evidence"]
    assert isinstance(evidence, list)
    chat = evidence[0]["chat"]
    links = command("evidence", chat)["gaps"]
    assert isinstance(links, list)
    assert links[0]["id"] == identifier
    leads = command("discover")["leads"]
    assert isinstance(leads, list)
    assert leads[0]["id"] == identifier
    result = command("gaps", identifier, "--resolve", "keep", "--reason", "Existing rule worked")
    assert result["status"] == "resolved"
    assert command("gaps", "--status", "resolved")["id"] == identifier

    automatic.forget(chat, apply=True)
    assert command("gaps")["evidence_count"] == 1
    automatic.forget(evidence[1]["chat"], apply=True)
    with bookmarks.storage() as db:
        assert gaps.inventory(db, project) == []
        assert db.execute("SELECT count(*) FROM gap_resolutions").fetchone()[0] == 0
    monkeypatch.setattr(sys, "argv", ["tailor", "bookmark", "decision", "example"])
    with pytest.raises(SystemExit) as error:
        cli.main()
    assert error.value.code == 2


def test_invalid_target(project: str) -> None:
    """A reviewer cannot attach evidence to an unseen or foreign gap.

    Why: invalid reconciliation must not silently create duplicate gaps.
    How: offer a hidden project match and a fabricated candidate number.
    Covers: project filtering, failed job and atomic preservation of the prior state.
    Not covered: choosing the wrong valid match.
    """
    observe("foreign", "Private foreign text", "Headings")
    observe(project, "Number headings", "Headings")
    decide("continuation", 2)
    observe(project, "Keep headings numbered", "Headings")
    assert "Private foreign text" not in (Path.home() / "requests").read_text().splitlines()[-1]
    assert json.loads(automatic.status())["reviews"] == {"done": 2, "failed": 1}
    with bookmarks.storage() as db:
        (item,) = gaps.inventory(db, project)
        assert item["evidence_count"] == 1


def test_bounded_candidates(project: str) -> None:
    """A large project sends only the most relevant candidate summaries.

    Why: retelling complete histories would make reconciliation needlessly expensive.
    How: seed similar subjects, then tell the reviewer the new topic is distinct.
    Covers: bounded candidate numbers, permission to create a distinct gap and scope.
    Not covered: semantic ranking accuracy with a real encoder.
    """
    with bookmarks.storage() as db:
        for i in range(30):
            gaps.create(db, project, f"Handbook section {i}")
    decide("new", 0)
    observe(project, "Number headings", "Handbook sections")
    request = json.loads((Path.home() / "requests").read_text().splitlines()[-1])
    payload = json.loads(request[request.index('{"observations"') :])
    assert [c["candidate"] for c in payload["candidates"]] == list(range(1, 11))
    with bookmarks.storage() as db:
        assert len(gaps.inventory(db, project)) == 31


def test_delayed_evidence(project: str) -> None:
    """Late evidence from before the assessment preserves the current outcome.

    Why: a resumed conversation may surface an older contradiction.
    How: queue older evidence after resolution and then a newer contradiction.
    Covers: source time precedence, preserved history and a genuine reopening.
    Not covered: determining the original chronology of undated records.
    """
    observe(project, "Use numbers.", "Headings")
    with bookmarks.storage() as db:
        (item,) = gaps.inventory(db, project)
        identifier = str(item["id"])
        gaps.resolve(db, project, identifier, "keep", "Number all headings")
    decide("contradiction")
    observe(project, "No numbers.", "Headings", at="2001-01-01T00:00:00Z")
    with bookmarks.storage() as db:
        (resolved,) = gaps.inventory(db, project, "resolved")
        assert resolved["evidence_count"] == 2
    observe(project, "Stop numbering.", "Headings", at="2090-01-01T00:00:00Z")
    with bookmarks.storage() as db:
        (reopened,) = gaps.inventory(db, project, "open")
        assert (reopened["id"], reopened["evidence_count"]) == (identifier, 3)


def test_concurrent_decision(project: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """A concurrent resolution invalidates the comparison without losing discovery.

    Why: a slow model must not overwrite a decision made while it was running.
    How: resolve during comparison and skip the real retry delay.
    Covers: transaction rollback, fresh summaries and discovery checkpoint reuse.
    Not covered: filesystem locking errors.
    """
    observe(project, "Use numbers.", "Headings")
    decide("continuation")
    requests = []

    def compare(instructions: str, properties: Row, evidence: Row) -> Row:
        requests.append(evidence)
        if len(requests) == 1:
            with bookmarks.storage() as db:
                (item,) = gaps.inventory(db, project)
                gaps.resolve(db, project, str(item["id"]), "keep", "Current guidance covers this")
        return recognition.ask(instructions, properties, evidence)

    def wake(delay: int) -> None:
        assert delay == 15
        with bookmarks.storage() as db:
            db.execute("UPDATE reviews SET due=0 WHERE status='retry'")

    monkeypatch.setattr(reconciliation, "ask", compare)
    monkeypatch.setattr(automatic.time, "sleep", wake)
    observe(project, "Include numbers in headings.", "Headings")
    assert len(requests) == 2
    assert "Current guidance covers this" in json.dumps(requests[-1])
    assert len((Path.home() / "requests").read_text().splitlines()) == 4
    with bookmarks.storage() as db:
        (result,) = gaps.inventory(db, project)
        assert (result["status"], result["evidence_count"]) == ("resolved", 2)
    assert json.loads(automatic.status())["reviews"] == {"done": 2}


def test_discovery_anchors() -> None:
    """A streamed clarification can be cited independently of its surrounding work.

    Why: a model can quote the wrong speaker, a previous chat or text it invented.
    How: validate a second occurrence and variations against a short record list.
    Covers: exact offsets, earliest eligible record, role checks and prior answers.
    Not covered: whether the agent should have asked for clarification.
    """
    rows: list[Row] = [
        {"event": "user", "text": "No italics", "other_exchange": 1},
        {"event": "question", "text": "Number headings?"},
        {"event": "user", "text": "Yes, yes, yes."},
        {"event": "assistant", "text": "Italics?"},
    ]
    item: Row = {
        "record": 3,
        "kind": "expectation",
        "subject": "Headings",
        "label": "Numbering",
        "quote": "yes",
        "occurrence": 2,
    }
    anchor = recognition.observation(rows, 2, item)
    assert anchor is not None
    assert (anchor.start, anchor.end) == (10, 13)
    assert recognition.observation(rows, 4, item) is None
    assert recognition.observation(rows, 2, {**item, "kind": "behaviour"}) is None
    assert recognition.observation(rows, 2, {**item, "quote": "never"}) is None
    assert (
        recognition.observation(rows, 1, {**item, "record": 1, "quote": "No", "occurrence": 1})
        is None
    )
    question: Row = {
        **item,
        "kind": "behaviour",
        "record": 4,
        "quote": "Italics?",
        "occurrence": 1,
        "answer": 1,
        "answer_quote": "No italics",
    }
    repeated = recognition.observation(rows, 2, question)
    assert repeated is not None
    assert repeated.answer == 1
    assert recognition.observation(rows, 2, {**question, "answer_quote": "Yes"}) is None


def test_resumed_handoff(project: str) -> None:
    """A resumed source conversation can continue work after two intervening chats.

    Why: a handoff can repeat old instructions without representing a new incident.
    How: simulate A, a copy in B, a clarification in C and a correction back in A.
    Covers: stable gap ID, source offsets, deduplicated delivery and discovery counts.
    Not covered: automatic identification of copied wording by a live reviewer.
    """
    chats: dict[str, list[Row]] = {}
    for session, text, relation in (
        ("A", "Number headings.", "new"),
        ("B", "Handoff from A. Number headings.", "duplicate"),
        ("C", "Number handbook headings only.", "refinement"),
        ("A", "Withdraw the numbering rule.", "contradiction"),
    ):
        rows = chats.setdefault(session, [])
        rows.extend([{"event": "user", "text": text}, {"event": "assistant", "text": "OK."}])
        observation = {
            "subject": "Heading numbers",
            "kind": "expectation",
            "record": 1,
            "quote": text,
            "occurrence": 1,
            "label": "Handbook numbering",
        }
        (Path.home() / "discovery").write_text(json.dumps({"observations": [observation]}))
        if relation != "new":
            decide(relation)
        with bookmarks.storage() as db:
            job = archive.append(db, project, "opencode", session, rows)
        assert job is not None
        automatic.process(job)
    with bookmarks.storage() as db:
        assert archive.append(db, project, "opencode", "A", chats["A"]) is None
        (item,) = gaps.inventory(db, project)
        assert (item["chats"], item["evidence_count"]) == (3, 4)
        evidence = gaps.detail(db, project, str(item["id"]))["evidence"]
        assert isinstance(evidence, list)
        assert [e["relation"] for e in evidence] == [
            "new",
            "duplicate",
            "refinement",
            "contradiction",
        ]
        assert evidence[0]["chat"] == evidence[-1]["chat"]
        assert [e["record"] for e in evidence] == [1, 1, 1, 3]
        (lead,) = memory.discover(db, project, 10)
        assert (lead["id"], lead["chats"], lead["evidence_count"]) == (item["id"], 2, 3)
    assert json.loads(automatic.status())["reviews"] == {"done": 4}


def test_review_metrics(
    project: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Measure discovery, matching and failures independently of persisted evidence.

    Why: a failed match can cost a provider call without adding a second incident.
    How: submit two discoveries, a handoff and a deliberately invalid candidate.
    Covers: OTLP histograms, duplicate attribution, atomic decisions and privacy.
    Not covered: model judgement, token billing and transport to a collector.
    """
    observe(project, "Use private-value in the handbook.", "Secret topic")
    decide("duplicate")
    observe(project, "Handoff of private-value.", "Secret topic")
    decide("continuation", 99)
    observe(project, "Repeat private-value.", "Secret topic")
    with bookmarks.storage() as db:
        (item,) = gaps.inventory(db, project)
        gaps.resolve(db, project, str(item["id"]), "keep", "private-reason")
    monkeypatch.setattr(sys, "argv", ["tailor", "metrics", "--otlp"])
    assert cli.main() == 0
    raw = capsys.readouterr().out
    for private in (project, "Secret topic", "private-value", "private-reason", str(item["id"])):
        assert private not in raw
    (scope,) = json.loads(raw)["resourceMetrics"][0]["scopeMetrics"]
    series = {s["name"]: s for s in scope["metrics"]}
    requests = series["tailor.reviewer.request.duration"]
    assert requests["unit"] == "s"
    assert requests["histogram"]["aggregationTemporality"] == 2
    calls = {}
    for point in requests["histogram"]["dataPoints"]:
        labels = {a["key"]: a["value"]["stringValue"] for a in point["attributes"]}
        calls[labels["tailor.phase"]] = int(point["count"])
        assert len(point["bucketCounts"]) == len(point["explicitBounds"]) + 1
        assert sum(map(int, point["bucketCounts"])) == int(point["count"])
        assert point["sum"] > 0
    assert calls == {"discovery": 3, "reconciliation": 2}
    monkeypatch.setattr(sys, "argv", ["tailor", "metrics"])
    assert cli.main() == 0
    stats = json.loads(capsys.readouterr().out)

    def by(name: str, label: str) -> dict[str, int]:
        return {p["attributes"][label]: p["sum"] for p in stats if p["name"] == "tailor." + name}

    assert by("review.attempt", "outcome") == {"done": 2, "failed": 1}
    assert by("gap.evidence", "relation") == {"new": 1, "duplicate": 1}
    assert by("gap.change", "action") == {"opened": 1, "keep": 1}
    assert by("discovery.observation", "outcome") == {"accepted": 3}
    assert by("reviewer.input", "phase")["discovery"] > 0
    assert by("reconciliation.candidates", "source") == {"codex": 2}


def test_keyword_coverage(
    project: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Give the strongest match for each topic a place in the mixed shortlist.

    Why: a full ten-candidate comparison can leave a less common topic unrepresented.
    How: compare a common heading request with an isolated lint exception.
    Covers: pre-limit candidate counts and per-observation keyword coverage.
    Not covered: deciding whether a retained candidate is semantically appropriate.
    """
    rows: list[Row] = [
        {"event": "user", "text": "Number headings. Ignore MD004."},
        {"event": "assistant", "text": "OK."},
    ]
    with bookmarks.storage() as db:
        for i in range(10):
            gaps.create(db, project, f"Markdown heading numbering in document {i}")
        gaps.create(db, project, "Disable lint rule MD004 for generated reference pages")
    with bookmarks.storage() as db:
        job = archive.append(db, project, "codex", "mixed", rows)
    assert job is not None
    observations = [
        {
            "record": 1,
            "kind": "expectation",
            "occurrence": 1,
            "subject": subject,
            "label": quote,
            "quote": quote,
        }
        for subject, quote in [
            ("Markdown heading numbering", "Number headings"),
            ("Markdown lint exception", "Ignore MD004"),
        ]
    ]
    (Path.home() / "discovery").write_text(json.dumps({"observations": observations}))
    (Path.home() / "decisions").write_text(
        json.dumps(
            {
                "decisions": [
                    {"item": 1, "candidate": 1, "relation": "continuation"},
                    {"item": 2, "candidate": 0, "relation": "new"},
                ]
            }
        )
    )
    automatic.process(job)
    monkeypatch.setattr(sys, "argv", ["tailor", "metrics"])
    assert cli.main() == 0
    points = json.loads(capsys.readouterr().out)
    coverage = {
        p["attributes"]["outcome"]: p["sum"]
        for p in points
        if p["name"] == "tailor.reconciliation.keyword_coverage"
    }
    assert coverage == {"retained": 2}
    raw = json.loads((Path.home() / "requests").read_text().splitlines()[-1])
    payload = json.loads(raw[raw.index('{"observations"') :])
    assert any("MD004" in c["subject"] for c in payload["candidates"])
    assert len(payload["candidates"]) == 10
    (candidates,) = [p for p in points if p["name"] == "tailor.reconciliation.candidates"]
    assert (candidates["count"], candidates["sum"]) == (1, 11)


@pytest.mark.parametrize("table", ["metric_points", "capture_counts", "capture_checks", "spans"])
def test_broken_telemetry(project: str, table: str) -> None:
    """A telemetry-only rollback must never undo the archive or consume another attempt.

    Why: metric writes used to share a transaction with the user's work.
    How: force even a transaction-wide rollback during capture and publication.
    Covers: durable records, one review, one decision and no duplicate reviewer call.
    Not covered: an unavailable primary database.
    """
    with bookmarks.storage() as db:
        db.execute(f"""CREATE TRIGGER reject_write BEFORE INSERT ON {table}
            BEGIN SELECT RAISE(ROLLBACK, 'unavailable'); END""")
    observe(project, "Use UTC.", "Calendar")
    with bookmarks.storage() as db:
        (item,) = gaps.inventory(db, project)
        assert item["evidence_count"] == 1
        assert tuple(db.execute("SELECT status,attempts FROM reviews").fetchone()) == ("done", 1)
        gaps.resolve(db, project, str(item["id"]), "keep", "Correct default")
    with bookmarks.storage() as db:
        assert len(gaps.inventory(db, project, "resolved")) == 1
    assert len((Path.home() / "requests").read_text().splitlines()) == 1


def test_private_traces(
    project: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A failed match identifies its stage across the capture and worker boundary.

    Why: aggregate errors cannot explain an individual review.
    How: inject an invalid candidate, then inspect and decode the persisted spans.
    Covers: trace correlation, failure categories, OTLP IDs and private fields.
    Not covered: delivery to a remote collector.
    """
    observe(project, "private-prompt", "private-topic")
    decide("continuation", 45)
    job = observe(project, "private-second", "private-topic")
    monkeypatch.setattr(sys, "argv", ["tailor", "traces"])
    assert cli.main() == 0
    raw = capsys.readouterr().out
    for sensitive in (job, project, "private-"):
        assert sensitive not in raw
    spans = json.loads(raw)
    (failed,) = [s for s in spans if s["name"] == "tailor.review" and s["error"]]
    assert failed["error"] == "invalid-evidence-or-result"
    group = {s["name"]: s for s in spans if s["trace_id"] == failed["trace_id"]}
    assert failed["parent"] == group["tailor.capture"]["span_id"]
    assert group["tailor.discovery"]["parent"] == failed["span_id"]
    assert group["tailor.reconciliation"]["error"] == failed["error"]
    monkeypatch.setattr(sys, "argv", ["tailor", "traces", "--otlp", "--trace", failed["trace_id"]])
    assert cli.main() == 0
    request = ExportTraceServiceRequest()
    wire = json.loads(capsys.readouterr().out)
    for span in wire["resourceSpans"][0]["scopeSpans"][0]["spans"]:
        # OTLP uses hex IDs where generic protobuf JSON requires base64.
        for key in ("traceId", "spanId", "parentSpanId"):
            if key in span:
                span[key] = base64.urlsafe_b64encode(bytes.fromhex(span[key])).decode()
    Parse(json.dumps(wire), request)
    exported = request.resource_spans[0].scope_spans[0].spans
    assert {s.trace_id.hex() for s in exported} == {failed["trace_id"]}
    assert {s.name for s in exported} == set(group)
