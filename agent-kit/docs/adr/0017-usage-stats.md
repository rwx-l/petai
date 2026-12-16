# ADR-0017: Use counts to prioritise investigations

Status: Proposed

## Context

One model appears in nine reports of missed tests and another in two. The
first handled hundreds more eligible tasks.

## Decision

**Defer.** Aggregate only after defining an opportunity to fail and
identifying independent decisions. Counts can guide sampling. They cannot
establish why a check was missed.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Usage reports filter by time, project and model and can return JSON. They describe activity and cost. |
| [Claude Code](https://code.claude.com/docs/en/costs) | Usage views help identify consumption patterns. They cannot tell whether a skipped check was required. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Structured turn usage exposes token counts, including cached input. A turn can contain several actions. |
| [OpenAI engineering report](https://openai.com/index/unrolling-the-codex-agent-loop/) | Inconsistent MCP tool ordering caused cache misses in an early Codex implementation. Higher token cost can reflect request assembly even when the rule and task are unchanged. |

## Consequences

A reviewer needs comparable task classes, a denominator, model and skill
revisions, coverage gaps and deduplicated lineage. Keep denied runs, omitted
tests and false reports separate.

If all nine reports descend from one fork, correct that case. Revisit
aggregate monitoring when repeated independent reviews make case-by-case
prioritisation unreliable.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
