# ADR-0007: Subscription-backed agent integration

Status: Proposed (preferred candidate: ACP; selection pending t008)

## Context

The operator requires local use of existing monthly Claude subscriptions and OpenCode, with possible future use of ChatGPT/Codex subscriptions. Petai is a human-directed workbench for existing agent harnesses, not initially a replacement agent loop or an inference gateway.

## Requirements

- Use supported subscription-backed authentication for the actual local use case; metered API billing is opt-in, not an automatic fallback.
- Support native Claude Code and OpenCode as distinct harnesses. Evaluate Codex as a possible additional harness.
- Delegate sign-in, credential storage, token refresh and inference to the underlying harness through documented flows. Do not collect, copy, proxy or exchange provider subscription tokens, bypass authentication restrictions, or share accounts.
- Keep each runtime independently owned and stoppable. Preserve structured streaming, session interaction, permission requests, cancellation and native harness features.
- Determine the active harness, selected model and billing/authentication mode where the harness exposes them. If subscription use cannot be verified or a paid fallback would be required, fail visibly rather than silently invoking metered inference.

## Candidates

1. Direct ACP client over local stdio: Claude Agent ACP, OpenCode's native `opencode acp`, and the Codex ACP adapter. Leading candidate because it provides a shared interaction protocol across separate harnesses. Validate protocol versions and negotiated capabilities; do not assume feature parity.
2. Native harness interfaces: Claude Agent SDK and `claude -p`; OpenCode's native server/API; Codex app-server, SDK or exec. Compare native feature fidelity, authentication, lifecycle control and maintenance cost.
3. ACP Bridge (assumed to mean xiwan/acp-bridge): additional HTTP gateway and orchestration layer. Defer unless a demonstrated remote execution requirement justifies it.
4. Direct model APIs: generally require separate API billing and a custom harness. OpenAI's supported Sign in with ChatGPT flow can enable eligible open-source apps to use eligible plan-backed Responses API requests, but is not needed for the initial native harness integration.

## Decision to make

t008 ranks the candidates and selects the first Claude runtime integration and the path to OpenCode support. Test whether one ACP client can serve both without sacrificing required features. Use Codex to assess extensibility; adding it is optional until requested. Prefer the smallest viable protocol surface, not a speculative abstraction. If a candidate cannot use the operator's subscription through supported means, it does not qualify as the default.

As of 2026-12-15, Anthropic documents personal subscription use of the Agent SDK and print mode. Its product and authentication terms distinguish using an unmodified natively authenticated Claude Code binary from third-party applications handling subscription tokens. OpenCode documents a native Claude Agent integration and ChatGPT sign-in for eligible plans; its ACP server uses existing provider credentials. Codex ACP documents ChatGPT login. These are documentation findings, not live tests or a blanket authorization for redistribution. Recheck actual adapter versions, supported authentication, account eligibility and applicable terms before implementation. Do not override adapter restrictions.

## References

- https://code.claude.com/docs/en/legal-and-compliance
- https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- https://github.com/agentclientprotocol/claude-agent-acp
- https://opencode.ai/docs/providers
- https://opencode.ai/docs/cli/acp
- https://github.com/agentclientprotocol/codex-acp
- https://developers.openai.com/blog/codex-as-a-platform
- https://developers.openai.com/siwc/token-sharing-open-source
- https://agentclientprotocol.com/
- https://github.com/xiwan/acp-bridge
