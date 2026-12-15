# ADR-0007: Subscription-backed agent integration

Status: Accepted for the initial integration (validation pending t008)

## Context

The operator wants to use existing monthly Claude subscriptions, with OpenCode and possibly ChatGPT/Codex support later. Petai is a human-directed local workbench for agent harnesses, not initially a replacement agent loop or an inference gateway.

## Decision

Use Anthropic's official Claude Agent SDK for Python (`claude-agent-sdk`) for the first real agent runtime. The SDK controls an unmodified Claude Code binary; Petai owns the runtime process, lifecycle and presentation, while Claude Code owns inference, its agent loop, sessions and native tools.

Use the locally installed Claude Code binary and its supported native sign-in flow for personal subscription use, subject to t008 verifying compatibility and authorization. Use the SDK's documented bidirectional client for conversational turns, streamed events, permission requests and interruption; do not invent a protocol around Claude Code or wrap its terminal UI.

The first integration should use the existing runtime contract from ADR-0006 without introducing a provider registry, generic harness abstraction or ACP implementation. Use conservative tool permissions; the operator must approve actions that require permission, or the runtime must deny them safely. Generalize only when a second real integration demonstrates the need.

## Requirements

- Use supported subscription-backed authentication for the actual local use case; metered API billing and subscription extra usage are not automatic fallbacks.
- Delegate sign-in, credential storage, token refresh and inference to Claude Code through documented flows. Do not collect, copy, proxy or exchange provider subscription tokens, bypass authentication restrictions, or share accounts.
- Keep each runtime independently owned and stoppable. Preserve structured streaming, session interaction, permission requests, cancellation and native harness features.
- Determine the active harness, selected model and billing/authentication mode where exposed. If subscription use without unapproved charges cannot be established, fail visibly instead of invoking metered inference.
- Confirm actual SDK/CLI versions, their compatibility with the project's Python baseline, documented authentication and applicable terms in t008 before implementing t009. If validation fails, return to the operator for a decision; do not silently switch to another integration or billing mechanism.

Anthropic's documentation on 2026-12-15 states that Agent SDK usage signed in with a Claude plan draws from the plan's limits. It separately restricts third-party products from handling Claude subscription tokens or offering Claude account login on their behalf. This decision concerns personal local use of the unmodified binary, not authorization to redistribute a subscription-backed service. Recheck conditions and account eligibility before live use or any broader distribution.

## Deferred alternatives

- `claude -p`: useful native print-mode alternative if the SDK proves unsuitable; not a parallel implementation.
- OpenCode: desired second harness. Revisit its documented native server/SDK and ACP interface after the Claude runtime is working; verify available subscription-backed providers and evaluate the common runtime contract against a second real harness before generalizing.
- Codex: possible later harness using its documented app-server, SDK, exec or ACP adapter with eligible native authentication.
- Direct ACP: defer building an ACP client or server until multiple harnesses justify the common protocol. An existing adapter may be preferable to writing one; evaluate feature parity, auth and negotiated capabilities at that point.
- ACP Bridge: defer an additional HTTP gateway unless a concrete remote-execution need arises.
- Direct model APIs: defer building a custom inference harness. Even billing credits tied to a subscription do not authorize metered fallback.

## References

- https://github.com/anthropics/claude-agent-sdk-python
- https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- https://code.claude.com/docs/en/legal-and-compliance
- https://opencode.ai/docs/providers
- https://opencode.ai/docs/cli/acp
- https://developers.openai.com/blog/codex-as-a-platform
- https://agentclientprotocol.com/
- https://github.com/agentclientprotocol/claude-agent-acp
- https://github.com/agentclientprotocol/codex-acp
- https://github.com/xiwan/acp-bridge
