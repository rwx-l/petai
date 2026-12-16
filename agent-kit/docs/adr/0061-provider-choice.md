# ADR-0061: Keep diagnosis independent of provider routing

Status: Proposed

## Context

An apparent model-specific failure occurs only through one host. That host
exposes different tools and shorter summaries.

## Decision

**Leave with the host.** Accept observations from multiple providers while
leaving model access, billing and routing to the chosen host. Compare the
same intervention within each environment before comparing across them.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/llm-gateway) | Claude Code supports gateways for supported formats. Anthropic does not support routing it to non-Claude models through a gateway. |
| [Codex](https://developers.openai.com/codex/cli/reference) | Codex can select a local open-model provider for a run. |
| [OpenCode](https://opencode.ai/docs/providers/) | OpenCode configures multiple providers and endpoints, exposing a broad choice of trial environments. |

## Consequences

Require known model identity, host, available tools, context limits,
effective prompts and authorised billing. A common endpoint shape does not
ensure equal agent behaviour.

If the miss follows a missing tool, address that integration. Revisit a
shared runner only if repeated authorised comparisons are blocked by setup
effort. [Petai's subscription
decision](../../../petai/docs/adr/0007-agent-integration.md) stays in force.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
