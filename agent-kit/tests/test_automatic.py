"""Automatic capture with real host files and a substitute Codex executable.

All data lives in a temporary home. No network, credentials or real model is involved.
"""

import json
import re
import time
from pathlib import Path
from uuid import uuid4

import pytest
from conftest import SESSION, event

from tailor import ReviewError, archive, automatic, bookmarks, hosts
from tailor.conversations import file_chat, opencode_messages, visible
from tailor.project import project_root


@pytest.fixture
def reviewer(rollout: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Only the substitute can be resolved by the reviewer or its worker."""
    cli = tmp_path / "codex-bin"
    cli.mkdir()
    executable = cli / "codex"
    executable.write_text("""#!/usr/bin/python3
import json,os,sys,pathlib
if sys.argv[1]=='login':
    print('Logged in using ChatGPT')
    sys.exit(0)
assert '--ephemeral' in sys.argv and 'read-only' in sys.argv
assert not os.getenv('OPENAI_API_KEY') and 'forced_login_method="chatgpt"' in sys.argv
text=sys.stdin.read()
with (pathlib.Path.home()/'calls').open('a') as f:
    print(json.dumps(text),file=f)
rows=json.loads(text[text.index('{"first_new"'):])['records']
marks=[]
for row in rows:
    for kind,word in [('assumption','Assumed'),('decision','Chose'),('repeated-question','Which timezone?')]:
        if word in row['text']:
            q=kind=='repeated-question'
            marks.append(dict(kind=kind,record=row['record'],quote=word,answer=2 if q else 0,
                              answer_quote='UTC' if q else ''))
print(json.dumps({'occasions':marks}))
""")
    executable.chmod(0o700)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PATH", str(cli))
    automatic.configure(True)
    return tmp_path / "calls"


def wait_for_review() -> None:
    for _ in range(150):
        counts = json.loads(automatic.status())["reviews"]
        if counts.get("done") == 1:
            return
        time.sleep(0.02)
    pytest.fail(automatic.status())


@pytest.mark.parametrize("source", ["codex", "claude", "opencode", "petai"])
def test_automatic_capture(source: str, reviewer: Path, rollout: Path) -> None:
    """Every host keeps the initial request and both choices after history expires.

    Why: silent hooks can appear to succeed while losing a turn.
    How: deliver a synthetic turn twice and inspect the worker's input and stored evidence.
    Covers: isolated recognition, verbatim prompts, idempotence, durable context and deletion.
    Not covered: installation or live host dispatch.
    """
    reply = "Assumed sorted input. Chose a single pass."
    prompt = "Use UTC. [[private:literal]]"
    data = [
        {"event": "user", "text": prompt},
        {"event": "assistant", "text": reply, "status": "completed"},
    ]
    hook: dict[str, object] = {
        "hook_event_name": "Stop",
        "session_id": SESSION,
        "cwd": str(Path.cwd()),
        "last_assistant_message": reply,
    }
    if source == "codex":
        with rollout.open("a") as stream:
            stream.write(event("user_message", message=prompt))
            stream.write(
                json.dumps(
                    {
                        "type": "response_item",
                        "payload": {"type": "function_call_output", "output": "Hidden"},
                    }
                )
                + "\n"
            )
            stream.write(event("agent_message", message=reply))
        hook["transcript_path"] = str(rollout)
    elif source == "claude":
        path = Path.home() / ".claude/projects/demo" / f"{SESSION}.jsonl"
        path.parent.mkdir(parents=True)
        path.write_text(
            "".join(
                json.dumps(
                    {
                        "sessionId": SESSION,
                        "cwd": str(Path.cwd()),
                        "type": r["event"],
                        "message": {"content": r["text"]},
                    }
                )
                + "\n"
                for r in data
            )
        )
        hook["transcript_path"] = str(path)
    elif source == "opencode":
        hook.update(
            session_id="ses_demo",
            messages=[
                {"type": "user", "text": prompt},
                {
                    "type": "assistant",
                    "content": [
                        {"type": "reasoning", "text": "Hidden"},
                        {"type": "text", "text": reply},
                    ],
                },
            ],
        )
    else:
        path = Path("saved.jsonl")
        path.write_text(
            "".join(json.dumps(r) + "\n" for r in [{"event": "start", "id": SESSION}, *data])
        )

    for _ in range(2):
        if source == "petai":
            automatic.submit(
                Path.cwd(),
                source,
                SESSION,
                file_chat(source, Path("saved.jsonl"), SESSION, Path.cwd()),
            )
        else:
            hosts.completed(source, hook)
    wait_for_review()
    rollout.unlink()
    assert len(reviewer.read_text().splitlines()) == 1
    assert prompt in reviewer.read_text()
    assert "Hidden" not in reviewer.read_text()
    first, second = map(json.loads, bookmarks.pending().splitlines())
    assert (first["kind"], second["kind"]) == ("assumption", "decision")
    assert first["source"] == source
    preview = "".join(bookmarks.open_bookmark(first["id"], None))
    assert prompt in preview
    assert "Hidden" not in preview
    assert json.loads(preview.splitlines()[-1])["focus"] == [0, 7]

    chat = json.loads(automatic.chats())["id"]
    assert json.loads(automatic.forget(chat, apply=False))["deleted"] is False
    assert bookmarks.pending()
    automatic.forget(chat, apply=True)
    assert (automatic.chats(), bookmarks.pending()) == ("", "")


def test_project_context(reviewer: Path) -> None:
    """An answer from a saved chat in this project can support a repeat.

    Why: a similarly worded chat in a different project must stay private.
    How: import two chats locally and queue the same question from a third.
    Covers: project isolation, no model call for import and an earlier answer on open.
    Not covered: semantic selection by the live model.
    """
    for project, text in [(Path.cwd(), "UTC"), (Path.cwd().parent, "Other project")]:
        with bookmarks.storage() as db:
            archive.append(
                db,
                str(project),
                "claude",
                str(uuid4()),
                [
                    {"event": "assistant", "text": "What time zone for exports?"},
                    {"event": "user", "text": text},
                ],
                history=True,
            )
    assert not reviewer.exists()
    rows: list[dict[str, object]] = [
        {"event": "user", "text": "Export again."},
        {"event": "assistant", "text": "Which timezone?"},
    ]
    automatic.submit(Path.cwd(), "codex", SESSION, rows)
    wait_for_review()
    assert "Other project" not in reviewer.read_text()
    mark = json.loads(bookmarks.pending())
    preview = "".join(bookmarks.open_bookmark(mark["id"], None))
    assert json.loads(preview.splitlines()[-1])["earlier_answer"]["text"] == "UTC"


def test_disabled(reviewer: Path) -> None:
    """Disabled review neither saves nor sends new data.

    Why: the operator may turn off automatic capture at any time.
    How: disable and offer a new transcript.
    Covers: no review, no archive and no invocation.
    Not covered: in-flight processes.
    """
    automatic.configure(False)
    automatic.submit(
        Path.cwd(), "petai", SESSION, [{"event": "assistant", "text": "Chose a file."}]
    )
    assert automatic.chats() == ""
    assert not reviewer.exists()


def test_no_api_fallback(reviewer: Path) -> None:
    """An API-authenticated client cannot trigger a review.

    Why: a different credential could charge the wrong account.
    How: switch the substitute login status and run a queued review synchronously.
    Covers: failure remains visible and no transcript reaches the executable.
    Not covered: account changes while a provider request is in flight.
    """
    cli = reviewer.parent / "codex-bin/codex"
    cli.write_text(cli.read_text().replace("using ChatGPT", "using an API key"))
    with bookmarks.storage() as db:
        job = archive.append(
            db, str(Path.cwd()), "codex", SESSION, [{"event": "assistant", "text": "Chose"}]
        )
    assert job is not None
    automatic.process(job)
    assert not reviewer.exists()
    assert json.loads(automatic.status())["reviews"] == {"failed": 1}


def test_partial_and_foreign_turns(reviewer: Path, rollout: Path) -> None:
    """Opt-outs and contradictory session information stop ingestion.

    Why: an agent may have multiple sessions in one checkout.
    How: mismatch the ID and then disable history before delivery.
    Covers: both attempts leave the private archive empty.
    Not covered: changed files after capture.
    """
    hook: dict[str, object] = {
        "hook_event_name": "Stop",
        "cwd": str(Path.cwd()),
        "transcript_path": str(rollout),
        "session_id": str(uuid4()),
    }
    hosts.completed("codex", hook)
    hook["session_id"] = SESSION
    (rollout.parents[4] / "config.toml").write_text('history.persistence="none"')
    with pytest.raises(ValueError, match=r"^$"):
        hosts.completed("codex", hook)
    assert automatic.chats() == ""
    assert not reviewer.exists()


def test_visible_edits(rollout: Path) -> None:
    """Visible edits retain their text alongside the answers to public questions.

    Why: tool results, internal reasoning and configuration files may include secrets.
    How: append synthetic Codex changes and unrelated records to a real file.
    Covers: literal edit text, excluded records and asynchronous answers.
    Not covered: edits made through the shell.
    """
    changes = {"src/lib.py": {"unified_diff": "+password=example"}, ".env": {"content": "Hidden"}}
    call = {
        "type": "function_call",
        "name": "request_user_input_async",
        "call_id": "ask",
        "arguments": json.dumps(
            {"questions": [{"title": "Timezone?"}, {"title": "Hidden", "isSecret": True}]}
        ),
    }
    answers = [
        {"questionItemId": json.dumps(["request_user_input_async", "ask", i]), "answer": text}
        for i, text in enumerate(["UTC", "Hidden", "Hidden"])
    ]
    reply = (
        "<send_user_message_question_reply>"
        + json.dumps(answers)
        + "</send_user_message_question_reply>"
    )
    with rollout.open("a") as stream:
        stream.write(json.dumps({"type": "response_item", "payload": call}) + "\n")
        stream.write(
            json.dumps(
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "item_completed",
                        "item": {"type": "FileChange", "status": "completed", "changes": changes},
                    },
                }
            )
            + "\n"
        )
        stream.write(
            json.dumps(
                {"type": "response_item", "payload": {"type": "reasoning", "text": "Hidden"}}
            )
            + "\n"
        )
        stream.write(event("user_message", message=reply))
    rows = file_chat("codex", rollout, SESSION, Path.cwd())
    assert rows[-1].pop("in_reply_to") == 4
    assert rows[-2:] == [
        {"event": "edit", "text": "+password=example"},
        {"event": "user", "text": "UTC"},
    ]
    assert "Hidden" not in json.dumps(rows)


def test_home_placeholder(rollout: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """An empty home placeholder is distinct from a checkout containing private state.

    Why: a false project root would share answers across unrelated working directories.
    How: populate an initially empty home marker and repeat the storage check.
    Covers: state isolation, project identity and refusal inside a home repository.
    Not covered: alternate worktrees.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    marker = tmp_path / ".git"
    marker.mkdir()
    assert project_root(tmp_path / "loose") == tmp_path / "loose"
    assert json.loads(automatic.status())["enabled"] is False
    (marker / "HEAD").touch()
    with pytest.raises(ReviewError, match="outside the checkout"):
        automatic.status()


def test_first_turn_question(reviewer: Path, rollout: Path) -> None:
    """Keep choices before an answer within the first observed Codex turn.

    Why: the user can answer a question while a reply is in progress.
    How: deliver the turn once after a choice, answer and final message.
    Covers: the initial boundary and distinct choices on either side of the answer.
    Not covered: hosts without explicit turn markers.
    """
    with rollout.open("a") as stream:
        stream.write(event("agent_message", message="Assumed sorted input. Continue?"))
        stream.write(event("user_message", message="Yes"))
        stream.write(event("agent_message", message="Chose one pass."))
    rows = file_chat("codex", rollout, SESSION, Path.cwd())
    automatic.submit(Path.cwd(), "codex", SESSION, rows)
    wait_for_review()
    marks = [json.loads(line) for line in bookmarks.pending().splitlines()]
    assert [m["kind"] for m in marks] == ["assumption", "decision"]
    assert "Chose one pass" not in "".join(bookmarks.open_bookmark(marks[0]["id"], None))


def test_question_answers() -> None:
    """Only public question answers can contribute to a later repeat.

    Why: generic tool output might expose terminal contents or secret answers.
    How: include both public and secret questions in one OpenCode tool call.
    Covers: answer pairing, exclusion of private fields and raw results.
    Not covered: SDK versions without structured answers.
    """
    block = {
        "type": "tool",
        "name": "question",
        "output": "private result",
        "input": {"questions": [{"question": "Timezone?"}, {"question": "Key?", "isSecret": True}]},
        "answers": [["UTC"], ["private answer"]],
    }
    rows = visible(opencode_messages([{"type": "assistant", "content": [block]}]))
    assert rows == [{"event": "question", "text": "Timezone?"}, {"event": "user", "text": "UTC"}]


def test_mid_reply_answer() -> None:
    """A new hook sees choices on both sides of a question tool's answer.

    Why: only considering the last user record would drop the first choice.
    How: pass old history, a new request, a choice, a question, an answer and a choice.
    Covers: the first review boundary for hosts without explicit turn markers.
    Not covered: abandoned questions.
    """
    events = ["user", "assistant", "user", "edit", "question", "user", "assistant"]
    assert archive.reply_start([{"event": event} for event in events]) == 4


def test_interleaved_answers(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A delayed answer keeps the right prompt even when adjacency is misleading.

    Why: a bare yes or no in another chat needs the actual question for scope.
    How: interleave two questions and intermediate work before the answers.
    Covers: asynchronous ID lookup, record links, ingestion and keyword retrieval.
    Not covered: client versions that omit prompt identity.
    """
    monkeypatch.setenv("HOME", rollout.parents[4].as_posix())
    questions = [{"title": "Allow publication?"}, {"title": "Archive drafts?"}]
    call = {
        "type": "function_call",
        "name": "request_user_input_async",
        "call_id": "batch",
        "arguments": json.dumps({"questions": questions}),
    }
    answers = [
        {"questionItemId": json.dumps(["request_user_input_async", "batch", i]), "answer": v}
        for i, v in enumerate(["Yes", "No"])
    ]
    with rollout.open("a") as stream:
        stream.write(json.dumps({"type": "response_item", "payload": call}) + "\n")
        stream.write(event("agent_message", message="I am reading the manual."))
        stream.write(
            event(
                "user_message",
                message="<send_user_message_question_reply>"
                + json.dumps(answers)
                + "</send_user_message_question_reply>",
            )
        )
    original = file_chat("codex", rollout, SESSION, Path.cwd())
    assert original[-2]["in_reply_to"] == len(original) - 4
    assert original[-1]["in_reply_to"] == len(original) - 3
    automatic.configure(True)
    with bookmarks.storage() as db:
        archive.append(db, "demo", "codex", SESSION, original, history=True)
        db.commit()
        rows: list[dict[str, object]] = [{"event": "question", "text": "Publication?"}]
        job = archive.append(db, "demo", "claude", "new", rows)
        db.commit()
        review = db.execute(
            "SELECT reviews.*,chats.project FROM reviews JOIN chats ON chat=chats.id WHERE reviews.id=?",
            (job,),
        ).fetchone()
        matches = archive.related(db, review, rows)
        assert [(r["prompt"], r["text"]) for r in matches] == [("Allow publication?", "Yes")]


def test_saved_subdirectory(rollout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Starting in a subdirectory must preserve project scope during import.

    Why: Claude names the session folder after its initial directory.
    How: save a nested session alongside a chat from an independent checkout.
    Covers: discovery, validation of actual roots and nested Codex history opt-outs.
    Not covered: host directory overrides.
    """
    monkeypatch.setenv("HOME", str(rollout.parent))
    nested = Path.cwd() / "client"
    nested.mkdir()
    other = nested / "vendor"
    (other / ".git").mkdir(parents=True)
    for cwd in [nested, other]:
        folder = Path.home() / ".claude/projects" / re.sub(r"[^a-zA-Z0-9]", "-", str(cwd))
        folder.mkdir(parents=True)
        row = {
            "sessionId": SESSION,
            "cwd": str(cwd),
            "type": "user",
            "message": {"content": cwd.name},
        }
        (folder / f"{SESSION}.jsonl").write_text(json.dumps(row) + "\n")
    assert list(hosts.saved(Path.cwd(), "claude")) == [
        (SESSION, [{"event": "user", "text": "client"}])
    ]
    rollout.write_text(rollout.read_text().replace(str(Path.cwd()), str(nested)))
    (nested / ".codex").mkdir()
    (nested / ".codex/config.toml").write_text('[history]\npersistence="none"')
    assert list(hosts.saved(Path.cwd(), "codex")) == []


def test_interrupted_metadata(rollout: Path) -> None:
    """Recover a Codex session containing an interrupted metadata prefix.

    Why: a torn timestamp before the next full record can hide the whole chat.
    How: append a header fragment, a valid message and then a damaged payload.
    Covers: recovery when no payload began and rejection of broken messages.
    Not covered: repairing lost source text.
    """
    with rollout.open("a") as stream:
        stream.write('{"timestamp":"2026-12-18T08:00:00.123Z","ordinal"\n')
        stream.write(event("agent_message", message="Recovered"))
    assert file_chat("codex", rollout, SESSION, Path.cwd())[-1]["text"] == "Recovered"
    with rollout.open("a") as stream:
        stream.write('{"type":"event_msg","payload":\n')
    with pytest.raises(json.JSONDecodeError):
        file_chat("codex", rollout, SESSION, Path.cwd())
