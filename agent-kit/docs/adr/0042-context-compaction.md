# ADR-0042: Mark the transition from original turns to summary

Status: Proposed

## Context

The agent respects a no-deployment instruction for twenty turns and then
proposes deployment. The stored request still contains the prohibition.

## Decision

**Use now.** Identify the context in force at the decision. Compare the
original constraint, applied summary, retained messages and any reloaded
rules before concluding the wording was weak.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Automatic summaries make room for work but can lose detailed early instructions. |
| [Codex](https://developers.openai.com/codex/app-server) | A compaction request returns before completion. Turn and item events report progress. |
| [OpenCode](https://opencode.ai/docs/compaction/) | A summary sits alongside recent verbatim context. A preserved transcript can therefore differ from active input. |
| [Anthropic experiment](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | In a long-running coding experiment, compaction alone still allowed premature completion. Incremental tasks and durable progress artifacts helped carry state forward. |
| [OpenAI engineering report](https://openai.com/index/unrolling-the-codex-agent-loop/) | Early Codex compaction used a readable assistant summary. A later endpoint returned replacement items including opaque content. A reviewer may be unable to inspect exactly what survived. |

## Consequences

A reviewer needs the transition point, summary version, visible tail and
evidence that the new context was applied. If the replacement is opaque,
compare behaviour on matched runs and leave exact omissions unconfirmed.

If the constraint disappeared, recover it at handoff or keep an enduring
project rule where it reloads. If it survived, look elsewhere. Compare a
short and a compacted run before choosing.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
