"""Check the native login and SDK billing guard.

Setup: a temporary home and synthetic Claude Code responses, except for the
missing-login check which runs the actual packaged binary on Linux.
Not tested here: live subscription eligibility, inference and terminal interaction.
"""

import asyncio
import json
from pathlib import Path

import pytest
from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient

from petai.subscription import ChatError, check_billing, subscription


def test_signed_out(isolated: Path) -> None:
    """A clean installation requires native sign-in.

    Why: an unsigned session must never send a prompt.
    How: run the wheel's auth command in an empty home.
    Covers: the native nonzero exit and actionable error.
    Not covered: a real signed-in account.
    """
    with pytest.raises(ChatError, match="claude auth login"):
        subscription()


@pytest.mark.parametrize(
    "name",
    [
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_BASE_URL",
        "ANTHROPIC_AUTH_TOKEN",
        "CLAUDE_CODE_OAUTH_TOKEN",
        "CLAUDE_CODE_USE_BEDROCK",
        "ANTHROPIC_PROFILE",
    ],
)
def test_override(name: str, bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Provider overrides block a valid login.

    Why: these can take precedence in print mode.
    How: set one override alongside a valid subscription.
    Covers: rejection without echoing the value.
    Not covered: settings injected into a running process.
    """
    monkeypatch.setenv(name, "private-value")
    with pytest.raises(ChatError, match="environment overrides") as error:
        subscription()
    assert "private-value" not in str(error.value)


@pytest.mark.parametrize(
    "status",
    [
        {"authMethod": "api_key"},
        {"apiKeySource": "apiKeyHelper"},
        {"apiProvider": "bedrock"},
        {"subscriptionType": None},
        {"loggedIn": 1},
    ],
)
def test_invalid_status(
    status: dict[str, object], bundled: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only an unambiguous personal login passes.

    Why: a subscription label alone does not establish who pays.
    How: change one native login field and keep the rest valid.
    Covers: bad identity, provider and key source without account disclosure.
    Not covered: the SDK's independent account check.
    """
    monkeypatch.setenv("STATUS", json.dumps(status))
    with pytest.raises(ChatError, match="personal Claude subscription") as error:
        subscription()
    assert "private@example.invalid" not in str(error.value)


async def check_session() -> None:
    cli, plan = subscription()
    async with ClaudeSDKClient(options=ClaudeAgentOptions(cli_path=cli)) as client:
        await check_billing(client, plan)


@pytest.mark.parametrize(
    "scenario",
    [
        "helper",
        "token",
        "gateway",
        "other-plan",
        "unknown",
        "ambiguous",
        "paid",
    ],
)
def test_blocked_session(scenario: str, bundled: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The initialized process must also establish subscription-only usage.

    Why: the process could use a different payment source or paid overage.
    How: keep auth status valid and vary the SDK account and usage frames.
    Covers: rejection of overrides, mismatch, missing evidence and paid credits.
    Not covered: changes after the first check.
    """
    monkeypatch.setenv("SCENARIO", scenario)
    with pytest.raises(ChatError, match=r"subscription|usage credits"):
        asyncio.run(check_session())


def test_plan_confirmed(bundled: Path) -> None:
    """Matching login, account and explicit disabled credits allow the session.

    Why: blocking every session would also pass all negative tests.
    How: run both checks on the bundled double with no PATH install required.
    Covers: selected executable, plan and successful usage round trip.
    Not covered: authenticated billing data on an operator's machine.
    """
    assert subscription() == (str(bundled), "max")
    asyncio.run(check_session())
