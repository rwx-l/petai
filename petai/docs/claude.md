# Claude setup for Petai

[Back to Petai](../README.md) · [Billing decision](adr/0007-agent-integration.md)

Petai uses the Claude Agent SDK for live chat and `review --send`.
It accepts a personal Pro, Max or Ultra subscription and stops if it
cannot confirm that paid extra usage is off. The setting affects the
whole Claude account, including other Claude Code sessions.

Run the commands from `petai/` after [installation](../README.md#install-petai).

## Sign in for live use

1. Open [Settings → Usage](https://claude.ai/settings/usage) for the
   account you use with Claude Code. Check that **Usage credits** is off.
   If it is already off, leave it there. Auto-reload controls purchases.
   Claude can still spend an existing balance when only auto-reload is off.
   Keep the same account and setting throughout the session.
2. Use Claude Code's native sign-in outside Petai. If necessary, run the
   following in the same shell, choosing your Claude subscription.

   ```sh
   .venv/lib/python3.15/site-packages/claude_agent_sdk/_bundled/claude auth login
   ```

3. Return to [chat](../README.md#start-a-session) or
   [send a review](../README.md#review-a-correction-from-another-agent).

Petai does not offer login, handle subscription tokens or switch to API
billing. Use a personal, unmanaged machine. Remove `ANTHROPIC_*` and
`CLAUDE_CODE_*` environment overrides before launch. These can select a
different credential, provider or endpoint. Keep credentials and raw
account output on the signed-in machine.

## What Petai checks

Petai checks native sign-in on the exact bundled executable it passes to
the SDK. It verifies the initialized process's provider and plan and asks
that process for usage limits at startup and before each message.
Only an explicit disabled extra-usage flag passes. A failed check ends the
session before the next prompt is sent. A quota failure ends the session
without retrying on a different payment source.

The pinned SDK 0.2.194 lacks a public usage-credits method. The billing
check uses Claude Code 2.1.347's experimental `get_usage` control request
through a private SDK method. Recheck the response shape and the live
workflow before upgrading either. The service can cache usage data, so
the account setting remains essential. If the result is missing or
ambiguous, check native sign-in and Usage settings and retry later.

Tools, native skills, slash commands, user and project settings, MCP servers and
native Claude session persistence are disabled. Petai sends text
literally, including `@path`. Claude Code runs under your OS account.
Machine-wide managed policies can still apply.

See Anthropic's [plan usage](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan),
[usage credits](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans)
and [credential precedence](https://code.claude.com/docs/en/authentication#authentication-precedence).

## Verify without credentials

Run from `petai/`.

```sh
uv run ruff format --check .
uv run ruff check .
uv run ty check
uv run pytest
```

To exercise the terminal and storage workflow, run
`uv run pytest -q tests/test_cli.py tests/test_history.py tests/test_literal_text.py`.
Tests use the installed SDK with a temporary Claude Code double. A
separate check runs the bundled binary’s auth status command with an
empty home. No test sends a live model prompt.

## Authorised live check

Only run this check with the operator's explicit permission on their
signed-in machine. Verify the account and disabled credits above. Record
the SDK and bundled CLI versions locally.

```sh
uv run python -c 'import claude_agent_sdk as sdk; print(sdk.__version__)'
.venv/lib/python3.15/site-packages/claude_agent_sdk/_bundled/claude --version
uv run petai chat
```

Choose a fresh random word and ask Claude to remember it. In the same
session ask “What word did I ask you to remember?” Check that the reply
streams and recalls the word. Exit and verify the plan's usage and that
credits remain off. Report versions, the billing check and the outcome
separately from offline results. Omit account identifiers and credentials.
