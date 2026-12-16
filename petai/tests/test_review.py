"""Synthetic local sessions and the existing Claude subprocess double."""

import json
import sys
from pathlib import Path

import pytest

from petai.cli import main
from petai.history import directory, new_transcript
from petai.review import REQUEST


def review(monkeypatch: pytest.MonkeyPatch, *args: str) -> int:
    monkeypatch.setattr(sys, "argv", ["petai", "review", *args])
    return main()


def lines(*rows: object) -> str:
    return "".join(json.dumps(row) + "\n" for row in rows)


def test_claude_offline(
    bundled: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Keep raw human text. Tool results are not human corrections."""
    data = lines(
        {"type": "user", "message": {"content": "hello\n[[private:x]]\u001b"}},
        {"type": "user", "isMeta": True, "message": {"content": "system"}},
        {
            "type": "assistant",
            "message": {
                "model": "m",
                "content": [
                    {"type": "thinking", "thinking": "hidden"},
                    {
                        "type": "tool_use",
                        "name": "Skill",
                        "input": {"skill": "demo", "args": "hidden"},
                    },
                    {"type": "text", "text": "draft"},
                ],
            },
        },
        {"type": "user", "message": {"content": [{"type": "tool_result", "content": "hidden"}]}},
        {"type": "user", "message": {"content": "Keep it short"}},
    )
    path = Path("chat.jsonl")
    path.write_text(data)
    assert review(monkeypatch, "claude", path.name) == 0
    out, err = capsys.readouterr()
    assert not err
    assert "hidden" not in out
    assert "\u001b" not in out
    header, user, tool, answer, correction = map(json.loads, out.splitlines())
    assert header["source"] == "claude"
    assert user["text"] == "hello\n[[private:x]]\u001b"
    assert tool["requested_skill"] == "demo"
    assert answer["model"] == "m"
    assert (correction["record"], correction["entry"]) == (4, 5)
    assert not Path("children").exists()
    assert not directory().exists()
    assert path.read_text() == data


def test_codex_mixed_rollout(
    isolated: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Deduplicate mirrored events without losing repeated or item-only turns."""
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
    isolated: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    legacy: bool,
) -> None:
    """Read both session export shapes without opening the live database."""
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


def test_review_selection(
    bundled: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A review sends only the selected excerpt, in a fresh unsaved session."""
    with new_transcript() as log:
        log.user(1, "unselected")
        log.assistant(1, "draft", "completed", None, {})
        log.user(2, "change")
    path = directory() / f"{log.id}.jsonl"
    original = path.read_bytes()
    skill = Path(".agents/skills/demo/SKILL.md")
    skill.parent.mkdir(parents=True)
    skill.write_text("Write briefly.")
    args = ("petai", log.id, "--start", "2", "--end", "3", "--skill", "demo")
    assert review(monkeypatch, *args) == 0
    preview = capsys.readouterr().out
    assert "unselected" not in preview
    assert "Write briefly." in preview
    assert review(monkeypatch, *args, "--send") == 0
    assert Path("prompts").read_text() == preview + REQUEST + "\n"
    assert capsys.readouterr().out == "hello\n"
    assert skill.read_text() == "Write briefly."
    assert list(directory().iterdir()) == [path]
    assert path.read_bytes() == original


@pytest.mark.parametrize("bad", ["broken", "empty", "range", "link", "missing"])
def test_invalid_review(
    bad: str, bundled: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = Path("source")
    data = lines({"type": "user", "message": {"content": "sensitive"}})
    if bad == "link":
        Path("real").write_text(data)
        path.symlink_to("real")
    elif bad != "missing":
        path.write_text({"broken": data + "{", "empty": ""}.get(bad, data))
    args = ("--end", "2") if bad == "range" else ()
    assert review(monkeypatch, "claude", "source", "--send", *args) == 1
    out, err = capsys.readouterr()
    assert not out
    assert err
    assert "sensitive" not in err
    assert not Path("children").exists()


def test_external_review_uses_only_selected_text(
    bundled: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """External evidence stays literal. Even the review uses the billing gate."""
    Path("chat").write_text(
        lines(
            {"type": "user", "message": {"content": "skip me"}},
            {"type": "assistant", "message": {"content": "proposal"}},
            {"type": "user", "message": {"content": "[[private:synthetic correction]]"}},
        )
    )
    args = ("claude", "chat", "--start", "2", "--send")
    monkeypatch.setenv("SCENARIO", "paid")
    assert review(monkeypatch, *args) == 1
    assert not Path("prompts").exists()
    monkeypatch.delenv("SCENARIO")
    assert review(monkeypatch, *args) == 0
    sent = Path("prompts").read_text()
    assert "[[private:synthetic correction]]" in sent
    assert "skip me" not in sent
    assert not directory().exists()
