"""Synthetic local sessions and the existing Claude subprocess double."""

import json
import sys
from pathlib import Path

import pytest
from skills_tailor.review import REQUEST

from petai.cli import main
from petai.history import directory, new_transcript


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
