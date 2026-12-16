# Multiple providers

**Host responsibility** · Compare a finding across environments without owning credentials.

Provider choice widens the range of conditions in which a shared fix can be assessed. A common interface hides differences in tool availability and prompts. Routing, billing and authentication add little to diagnosis itself.

## When it matters

An apparent model-specific failure occurs only through one host. That host
exposes different tools and shorter summaries.

Accept observations from multiple providers while
leaving model access, billing and routing to the chosen host. Compare the
same intervention within each environment before comparing across them.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/llm-gateway) | Documentation | Claude Code supports gateways for supported formats. Anthropic does not support routing it to non-Claude models through a gateway. |
| [Codex](https://developers.openai.com/codex/cli/reference) | Documentation | Codex can select a local open-model provider for a run. |
| [OpenCode](https://opencode.ai/docs/providers/) | Documentation | OpenCode configures multiple providers and endpoints, exposing a broad choice of trial environments. |

## What the review needs

Require known model identity, host, available tools, context limits,
effective prompts and authorised billing. A common endpoint shape does not
ensure equal agent behaviour.

## How to test the explanation

Run the same current-versus-candidate comparison within each authorised environment. If only one improves, match its tool set and context before claiming a model effect. If those cannot be matched, report the result for that environment alone.

If the miss follows a missing tool, address that integration. Revisit a
shared runner only if repeated authorised comparisons are blocked by setup
effort. [Petai's subscription
decision](../../../../../petai/docs/adr/0007-agent-integration.md) stays in force.

---

[Related analysis · Mid-session model switching](model-switch.md) · [Review guide](../review-guide.md) · [All features](../README.md)
