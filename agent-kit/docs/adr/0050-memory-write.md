# ADR-0050: Authorise future learning independently of recall

Status: Proposed

## Context

An operator wants the agent to follow familiar conventions during a
confidential task. They do not want the task to inform later work.

## Decision

**Use now.** Separate the right to consult existing notes, contribute a new
finding and publish a reusable change. Exclude evaluation answers from future
learning where the runtime permits it.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/memories) | Per-chat controls distinguish using local memories from supplying material for later generation. |
| [Codex](https://developers.openai.com/codex/config-reference) | Disabling generation excludes newly created threads as inputs. This is a prospective control and gives no evidence of retroactive deletion. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Claude can selectively record feedback while working. A memory toggle and transcript persistence govern different material. |

## Consequences

Require explicit purpose, effective write settings and a record of which
derived material may persist. If controls are coupled, use isolation or
qualify the evaluation.

Use read-only familiarity on sensitive work where supported. For a clean test
disable both directions. If an answer entered later memory, repeat the
comparison in a clean environment.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
