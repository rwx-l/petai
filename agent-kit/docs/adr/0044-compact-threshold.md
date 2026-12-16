# ADR-0044: Record the effective window when timing matters

Status: Proposed

## Context

The same task fails earlier on a small-window model. A reviewer proposes a
special instruction for less capable models.

## Decision

**Leave with the host.** Check the effective window and trigger before
inferring a capability difference. Thresholds govern when evidence can
disappear. They do not evaluate skill quality.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | A session can override the automatic compaction window. |
| [Codex](https://developers.openai.com/codex/config-reference) | A token threshold can measure total context or growth after a carried prefix. Equal visible chat length need not trigger at the same point. |
| [OpenCode](https://opencode.ai/docs/compaction/) | A percentage or token buffer reserves room for work. A 20% reserve on a 128k window triggers near 102k, while a 1M window reaches 800k. |

## Consequences

A reviewer needs effective input limits, reserved space, accounted tokens and
the actual transition event. A configured limit may differ from provider
limits.

If the effect follows the threshold across models, test the context policy
first. Earlier compaction preserves headroom but exposes the run to
summarisation sooner.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
