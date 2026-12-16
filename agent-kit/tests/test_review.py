"""Synthetic exports exercise the offline CLI in a temporary project. No model is involved."""

import hashlib
import json
import sys
from pathlib import Path

import pytest

from skills_tailor.cli import main


def review(monkeypatch: pytest.MonkeyPatch, *args: str) -> int:
    monkeypatch.setattr(sys, "argv", ["tailor", *args])
    return main()


def lines(*rows: object) -> str:
    return "".join(json.dumps(row) + "\n" for row in rows)


def test_codex_mixed_rollout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Deduplicate mirrored events without losing repeated or item-only turns."""
    monkeypatch.chdir(tmp_path)
    event = {"type": "event_msg", "payload": {"type": "user_message", "message": "again"}}
    item = {
        "type": "response_item",
        "payload": {
            "type": "message",
            "role": "user",
            "content": [{"type": "input_text", "text": "again"}],
        },
    }
    Path("rollout").write_text(
        lines(
            {"type": "session_meta", "payload": {"instructions": "hidden"}},
            {"type": "turn_context", "payload": {"model": "gpt-test"}},
            item,
            event,
            event,
            item,
            {
                "type": "response_item",
                "payload": {"type": "function_call", "name": "read", "arguments": "hidden"},
            },
            {"type": "event_msg", "payload": {"type": "agent_message", "message": "draft"}},
            {
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": "draft"}],
                },
            },
            {
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "shorter"}],
                },
            },
        )
    )
    assert review(monkeypatch, "codex", "rollout") == 0
    out = capsys.readouterr().out
    assert "hidden" not in out
    header, first, second, tool, reply, correction = map(json.loads, out.splitlines())
    assert header["total_records"] == 5
    assert first["text"] == second["text"] == "again"
    assert tool["name"] == "read"
    assert (reply["model"], reply["text"], correction["text"]) == ("gpt-test", "draft", "shorter")


@pytest.mark.parametrize("legacy", [True, False])
def test_opencode(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    legacy: bool,
) -> None:
    """Read both session export shapes without opening the live database."""
    monkeypatch.chdir(tmp_path)
    text = {"type": "text", "text": "reply"}
    if legacy:
        messages = [
            {"info": {"role": "user"}, "parts": [{"type": "text", "text": "ask"}]},
            {"info": {"role": "assistant", "modelID": "m"}, "parts": [text]},
        ]
    else:
        messages = [
            {"type": "user", "text": "ask"},
            {"type": "synthetic", "text": "hidden"},
            {
                "type": "assistant",
                "model": {"id": "m"},
                "content": [{"type": "reasoning", "text": "hidden"}, text],
            },
        ]
    Path("export").write_text(json.dumps({"info": {}, "messages": messages}))
    assert review(monkeypatch, "opencode", "export") == 0
    _, user, reply = map(json.loads, capsys.readouterr().out.splitlines())
    assert (user["text"], reply["text"], reply["model"]) == ("ask", "reply", "m")


def test_petai_export_and_candidate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """An exported Petai conversation can be reviewed outside Petai.

    Why: the reviewer may only have a transcript and a project checkout.
    How: select one record from a subdirectory of a synthetic worktree.
    Covers: file input, inclusive range, original record count and candidate revision.
    Not covered: opening Petai's private history by ID, which Petai handles.
    """
    (tmp_path / ".git").mkdir()
    candidate = tmp_path / ".agents/skills/brief/SKILL.md"
    candidate.parent.mkdir(parents=True)
    content = b"Write briefly.\n"
    candidate.write_bytes(content)
    subdir = tmp_path / "src"
    subdir.mkdir()
    monkeypatch.chdir(subdir)
    Path("session.jsonl").write_text(
        lines(
            {"event": "start", "schema": 1},
            {"event": "user", "turn": 1, "text": "unselected"},
            {"event": "assistant", "turn": 1, "text": "draft"},
        )
    )

    assert (
        review(
            monkeypatch, "petai", "session.jsonl", "--start", "2", "--end", "2", "--skill", "brief"
        )
        == 0
    )
    out, err = capsys.readouterr()
    header, selected = map(json.loads, out.splitlines())
    assert not err
    assert "unselected" not in out
    assert header["total_records"] == 2
    assert header["candidate"] == {
        "name": "brief",
        "text": content.decode(),
        "sha256": hashlib.sha256(content).hexdigest(),
    }
    assert selected == {"record": 2, "event": "assistant", "turn": 1, "text": "draft"}


def test_malformed_suffix_withholds_preview(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Even an early excerpt requires a readable transcript.

    Why: a partial preview of a broken source could be mistaken for complete evidence.
    How: request the first message in a Claude transcript with a malformed second entry.
    Covers: failure status, empty stdout and a diagnostic free of conversation text.
    Not covered: unsupported record ranges, covered by Petai's compatibility tests.
    """
    path = tmp_path / "claude.jsonl"
    path.write_text(lines({"type": "user", "message": {"content": "private example"}}) + "{")
    assert review(monkeypatch, "claude", str(path), "--end", "1") == 1
    out, err = capsys.readouterr()
    assert not out
    assert err.startswith("tailor: Cannot read this history")
    assert "private example" not in err
