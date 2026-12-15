# ADR-0007: Use the Claude Agent SDK with the operator's subscription

Status: Accepted

## Context

The operator wants to use their existing monthly Claude subscription
for personal, local conversations. Petai needs follow-up turns, streamed
replies and interruption. The operator chose the official Python SDK
over building an Agent Client Protocol (ACP) integration.

## Decision

Use the [Claude Agent SDK for Python](https://github.com/anthropics/claude-agent-sdk-python)
to control an unmodified Claude Code process. Claude Code owns its
agent loop, native sign-in and credentials. Petai manages the session
and presents its output. The operator signs in directly with Claude Code.
Petai never collects, stores or forwards subscription tokens.

Only send prompts when the effective configuration uses the operator's
plan and excludes additional charges. If that cannot be established,
stop and explain the uncertainty. API keys, paid extra usage and
alternate providers are outside this decision.

## Consequences

The SDK provides conversation and interruption directly. Using a
separate ACP client or bridge would add another interface to maintain.
Native print mode remains an alternative if the SDK proves unsuitable.
Support for OpenCode or Codex could justify revisiting a common interface.

The choice of SDK does not establish account eligibility. Anthropic
distinguishes [plan usage from API credits](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan).
The [authentication order](https://code.claude.com/docs/en/authentication#authentication-precedence)
can affect which account pays. Revisit the integration if subscription-only
use cannot be verified or if the [terms for local sign-in](https://code.claude.com/docs/en/legal-and-compliance)
change. Petai does not offer Claude account login or route requests
on behalf of other people.
