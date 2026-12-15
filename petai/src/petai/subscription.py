"""Require a personal plan on the same Claude Code process that will answer."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import claude_agent_sdk
from claude_agent_sdk import ClaudeSDKClient


class ChatError(Exception):
    """A safe explanation for the operator, without provider output."""


def subscription() -> tuple[str, str]:
    if any(key.startswith(("ANTHROPIC_", "CLAUDE_CODE_")) for key in os.environ):
        message = (
            "Remove Anthropic and Claude Code environment overrides (keys, tokens or gateways)."
        )
        raise ChatError(message)

    # The SDK prefers its bundled binary to PATH. Never check one and run the other.
    cli = shutil.which(Path(claude_agent_sdk.__file__).parent / "_bundled" / "claude")
    if cli is None:
        message = "Bundled Claude Code unavailable. Run uv sync --locked on a supported platform."
        raise ChatError(message)

    try:
        result = subprocess.run(  # noqa: S603  # fixed arguments to the bundled binary, no shell
            [cli, "--setting-sources=", "auth", "status", "--json"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=10,
            check=False,
        )
        status: object = json.loads(result.stdout)
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        message = "Could not verify Claude Code sign-in."
        raise ChatError(message) from exc

    match status:
        case {"loggedIn": False}:
            message = "Sign in with Claude Code using claude auth login before starting Petai."
        case {
            "loggedIn": True,
            "authMethod": "claude.ai",
            "apiProvider": "firstParty",
            "subscriptionType": str() as plan,
        } if (
            result.returncode == 0
            and plan in ("pro", "max", "ultra")
            and status.get("apiKeySource") in (None, "none")
        ):
            return cli, plan
        case _:
            message = "Expected a personal Claude subscription without an API key or gateway."
    raise ChatError(message)


async def check_billing(client: ClaudeSDKClient, plan: str) -> None:
    info = await client.get_server_info()
    match info:
        case {
            "claude_code_version": "2.1.347",
            "account": {"apiProvider": "firstParty", "subscriptionType": tier} as account,
        } if (
            tier in (plan, f"Claude {plan.title()}")
            and account.get("apiKeySource") in (None, "none")
            and account.get("tokenSource") in (None, "claude.ai")
        ):
            pass
        case _:
            message = "Claude Code could not confirm the expected subscription in this session."
            raise ChatError(message)

    # SDK 0.2.194 has no public method for the CLI's read-only get_usage request.
    # Keep this version-dependent call isolated. Never infer billing from token cost.
    if client._query is None:
        message = "Claude Code disconnected before billing could be verified."
        raise ChatError(message)
    try:
        usage: object = await client._query._send_control_request(
            {"subtype": "get_usage"}, timeout=10
        )
    except Exception as exc:
        message = "Could not check Claude usage credits. Check your connection and sign-in."
        raise ChatError(message) from exc

    match usage:
        case {
            "subscription_type": active,
            "rate_limits_available": True,
            "rate_limits": {"extra_usage": {"is_enabled": False}},
        } if active == plan:
            return
        case {"rate_limits": {"extra_usage": {"is_enabled": True}}}:
            message = "Turn off usage credits in Claude Settings > Usage before chatting."
        case _:
            message = "Cannot confirm the subscription and disabled usage credits. No prompt sent."
    raise ChatError(message)
