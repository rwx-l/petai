"""Exercise the real SDK against the temporary Claude Code double.

Setup: the double exchanges SDK control and message frames over pipes.
Not tested here: terminal signals, real inference or account entitlements.
"""

import asyncio
import json
import os
from pathlib import Path

import pytest

from petai.session import chat
from petai.subscription import ChatError


async def conversation(*prompts: str) -> list[str]:
    output: list[str] = []
    async with chat() as session:
        for prompt in prompts:
            await session.reply(prompt, output.append, asyncio.Event())
    return output


def test_conversation(bundled: Path) -> None:
    """Two prompts share a process and stream each text fragment once.

    Why: restarting or printing the final result again breaks conversation.
    How: the subprocess emits two fragments and the same complete text per turn.
    Covers: ordered fragments, literal prompts, one child and cleanup.
    Not covered: whether a live model remembers a random word.
    """
    assert asyncio.run(conversation("one", "@/two")) == ["hel", "lo", "hel", "lo"]
    assert Path("prompts").read_text() == "one\n@/two\n"
    # Unpacking requires exactly one SDK session, already reaped on exit.
    (pid,) = Path("children").read_text().splitlines()
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid), 0)


@pytest.mark.parametrize(
    "scenario", ["helper", "token", "gateway", "paid", "unknown", "changed", "mcp", "mode"]
)
def test_no_prompt(scenario: str, bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An unsafe session never receives even the first prompt.

    Why: a check at startup alone misses usage credits enabled at the prompt.
    How: attempt a turn with a conflicting account, billing change or MCP server.
    Covers: failure before the subprocess sees user input, including after startup.
    Not covered: a service changing its policy during inference.
    """
    monkeypatch.setenv("SCENARIO", scenario)
    with pytest.raises(ChatError):
        asyncio.run(conversation("do not send"))
    assert Path("prompts").exists() is False


def test_interruption(bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Interrupting a partial response preserves the next turn.

    Why: treating the interrupt acknowledgement as a result can mix replies.
    How: interrupt on the first fragment, then receive late text and a terminal result.
    Covers: the SDK control request, draining and successful follow-up.
    Not covered: the physical Ctrl+C key.
    """
    monkeypatch.setenv("SCENARIO", "interrupt")

    async def run() -> list[str]:
        async with asyncio.timeout(5), chat() as session:
            stop = asyncio.Event()
            chunks: list[str] = []

            def cancel(text: str) -> None:
                chunks.append(text)
                stop.set()

            await session.reply("first", cancel, stop)
            await session.reply("second", chunks.append, asyncio.Event())
            return chunks

    assert asyncio.run(run()) == ["pending", "hel", "lo"]


def test_text_only(bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A permission request is denied even when the CLI ignores its empty tool list.

    Why: tool availability and permission decisions are separate controls.
    How: request Write through the SDK and inspect the response on the child side.
    Covers: tool isolation, permission response and visible denial.
    Not covered: enforcement by a modified Claude Code executable.
    """
    monkeypatch.setenv("SCENARIO", "permission")
    with pytest.raises(ChatError, match="Tool request denied"):
        asyncio.run(conversation("write"))
    # Verify what the real SDK transmitted to its child.
    flags = json.loads(Path("arguments").read_text())
    assert {
        "--tools=",
        "--permission-mode=dontAsk",
        "--setting-sources=",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--disable-slash-commands",
        "--include-partial-messages",
    } <= set(flags)
    assert json.loads(Path("decision").read_text()) == {
        "behavior": "deny",
        "message": "Tool request denied. This session is text only.",
        "interrupt": True,
    }


@pytest.mark.parametrize("scenario", ["quota", "rejected"])
def test_quota(scenario: str, bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A quota failure stops the session with no fallback.

    Why: another query might bill the operator.
    How: send an HTTP 429 result or rejected rate-limit event.
    Covers: a clear failure and exactly one original prompt.
    Not covered: service-side retries inside Claude Code.
    """
    monkeypatch.setenv("SCENARIO", scenario)
    with pytest.raises(ChatError, match="usage limit reached"):
        asyncio.run(conversation("one", "two"))
    assert Path("prompts").read_text() == "one\n"
