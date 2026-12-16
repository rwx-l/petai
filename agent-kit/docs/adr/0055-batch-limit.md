# ADR-0055: Bound unattended work without losing skipped cases

Status: Proposed

## Context

A backlog contains many nearly identical recent conversations. Processing the
newest few on each launch never reaches a rare older correction.

## Decision

**Defer.** Keep manual selection while volume is low. Bound automatic work
only when a backlog competes with interactive use. Separate enumeration,
completed reviews and skipped items.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | The startup candidate limit bounds one pass. The maximum number of raw memories for consolidation separately limits later input. Neither guarantees representative coverage. |
| [OpenCode](https://opencode.ai/docs/build/api) | Ordered cursors retain session filters across pages. A retrieved page is a list of candidates, not proof of completed review. |

## Consequences

Require stable IDs and revisions, an eligibility check, durable progress,
deduplication and a retry path. Record skipped counts and reasons without
retaining excluded content.

Check that a restart after partial processing reaches older eligible cases
without duplicating findings. If the queue still grows, narrow scope before
paying for additional analysis.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
