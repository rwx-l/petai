# ADR-0046: Separate summary creation from its first use

Status: Proposed

## Context

A correction arrived while a summary was being prepared. The next answer
ignores it. A start timestamp alone cannot show which context was used.

## Decision

**Leave with the host.** Inspect the order of snapshot, completion, adoption
and prompt delivery when available. Leave scheduling with the runtime. An
offline reviewer gains little from preparing summaries speculatively.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/compaction/) | The host can prepare a summary while work continues. It holds that summary until the threshold, so the two events can be far apart. |
| [Codex](https://developers.openai.com/codex/app-server) | Compaction starts asynchronously. An immediate success response acknowledges the request. It does not establish adoption on the next turn. |
| [Claude Code](https://code.claude.com/docs/en/hooks) | PreCompact and PostCompact provide lifecycle observations. They alone cannot prove the contents of a later request. |

## Consequences

A reviewer needs an event clock or ordered sequence, summary identity,
covered range and first consuming request. Extra timing collection is useful
only when the suspected cause depends on ordering.

If newer input vanished between snapshot and adoption, verify the handoff
merges pending corrections. A summary that became active later cannot explain
an earlier answer.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
