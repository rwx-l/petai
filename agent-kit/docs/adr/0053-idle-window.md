# ADR-0053: Wait for a stable stopping point before unattended analysis

Status: Proposed

## Context

A user corrects an agent at lunch. The agent finishes the check after lunch.
An immediate retrospective could misclassify a temporary gap as a final
omission.

## Decision

**Defer.** Use manually selected turn ranges now. Add an inactivity
requirement when automatic extraction begins processing unfinished
conversations. Idle time is a scheduling hint.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/memories) | Active and short-lived sessions can be skipped. Memory updates may arrive well after the chat appears to end. |
| [Codex](https://developers.openai.com/codex/config-reference) | A minimum idle period controls eligibility. A long pause can satisfy it even though the operator intends to return. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Selective notes written during work trade earlier availability for less visibility into future corrections. |

## Consequences

A reviewer needs last activity, active status, an observed end or review
boundary and a revision check on resumed work. Reopen a provisional finding
when new evidence appears.

A later correction can repair the work while leaving an earlier false report
worth examining. Preserve both events. Tune delays only after measuring
premature reviews and missed follow-ups.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
