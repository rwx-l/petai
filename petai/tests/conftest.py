"""Use a fresh home and a substitute for the SDK's bundled executable.

The SDK itself is real. No network, account or Claude subscription is needed.
"""

import os
from pathlib import Path

import claude_agent_sdk
import pytest


@pytest.fixture
def isolated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for name in tuple(os.environ):
        if name.startswith(("ANTHROPIC_", "CLAUDE_")):
            monkeypatch.delenv(name)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_STATE_HOME", raising=False)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / ".claude"))
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def bundled(isolated: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(claude_agent_sdk, "__file__", str(isolated / "__init__.py"))
    cli = isolated / "_bundled" / "claude"
    cli.parent.mkdir()
    cli.write_text(
        "#!/usr/bin/env python3\n" + Path(__file__).with_name("claude_stub.py").read_text()
    )
    cli.chmod(0o700)
    return cli
