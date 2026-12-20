"""Synthetic Codex sessions in isolated project, history and state directories."""

import json
from pathlib import Path

import pytest

SESSION = "01a283b0-16ca-73b1-ba3f-0463e39a2106"


def event(kind: str, **fields: str) -> str:
    return json.dumps({"type": "event_msg", "payload": {"type": kind, **fields}}) + "\n"


@pytest.fixture
def rollout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    project = tmp_path / "project"
    (project / ".git").mkdir(parents=True)
    monkeypatch.chdir(project)
    home = tmp_path / "codex"
    monkeypatch.setenv("CODEX_HOME", str(home))
    monkeypatch.setenv("CODEX_THREAD_ID", SESSION)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    path = home / "sessions/2026/12/17" / f"rollout-2026-12-17T19-08-05-{SESSION}.jsonl"
    path.parent.mkdir(parents=True)
    meta = {"type": "session_meta", "payload": {"id": SESSION, "cwd": str(project)}}
    path.write_text(
        json.dumps(meta)
        + "\n"
        + event("task_started")
        + event("user_message", message="Keep names private.")
        + event("agent_message", message="A named draft.")
        + event("task_complete")
        + event("task_started")
        + event("user_message", message="Remove that name.")
    )
    return path
