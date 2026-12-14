# ADR-0007: Claude agent integration

Status: Proposed (undecided)

## Context

Petai needs to run a real Claude agent while retaining human visibility, cancellation and permission control. The operator has historically preferred using an existing Claude subscription rather than metered API usage. This is a preference, not permission to bypass provider terms or billing.

## Candidates

- Anthropic Claude Agent SDK for Python (formerly Claude Code SDK): official agent loop and typed integration.
- Installed, unmodified Claude Code CLI in programmatic/print mode (`claude -p`): machine-readable streams and native process ownership.
- ACP (Agent Client Protocol) using a Claude adapter, such as agentclientprotocol/claude-agent-acp: standardized agent/client interaction.
- ACP Bridge (assumed to mean xiwan/acp-bridge): additional HTTP gateway and orchestration layer.
- Direct Anthropic Messages API: lower-level model interface requiring Petai to implement agent-loop and tool/session behavior.

## Decision to make

t008 compares these options and records an evidence-based selection for the first local runtime. No candidate is selected yet. Prefer direct, supported authentication and the smallest integration that meets the requirements; evaluate portability separately from Claude-specific feature fidelity.

Confirm current Anthropic terms and billing for the actual use case. Personal use of a natively authenticated Claude Code binary and distributing a third-party application have different constraints. Petai must not collect or proxy subscription tokens, implement a substitute login flow, or silently fall back to paid API usage. A successful test does not establish permission for distribution.

## References

- https://code.claude.com/docs/en/legal-and-compliance
- https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- https://code.claude.com/docs/en/headless
- https://code.claude.com/docs/en/agent-sdk/python
- https://agentclientprotocol.com/protocol/v1/overview
- https://github.com/agentclientprotocol/claude-agent-acp
- https://github.com/xiwan/acp-bridge
