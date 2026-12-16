# Idle-time eligibility

**Potential future use** · Avoid extracting a failure while a follow-up is arriving.

Inactivity reduces premature extraction when a background job cannot tell whether the task is done. Explicit completion is a stronger signal when reliable. A clock alone delays short finished tasks and still admits long pauses.

## When it matters

A user corrects an agent at lunch. The agent finishes the check after lunch.
An immediate retrospective could misclassify a temporary gap as a final
omission.

Use manually selected turn ranges now. Add an inactivity
requirement when automatic extraction begins processing unfinished
conversations. Idle time is a scheduling hint.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/memories) | Documentation | Active and short-lived sessions can be skipped. Memory updates may arrive well after the chat appears to end. |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | A minimum idle period controls eligibility. A long pause can satisfy it even though the operator intends to return. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Documentation | Selective notes written during work trade earlier availability for less visibility into future corrections. |

For comparison, the [Codex configuration reference](https://developers.openai.com/codex/config-reference) lists a six-hour default for `memories.min_rollout_idle_hours`. A team that frequently returns the next morning could still misclassify those chats.

## What the review needs

A reviewer needs last activity, active status, an observed end or review
boundary and a revision check on resumed work. Reopen a provisional finding
when new evidence appears.

## How to test the explanation

Compare a completed short chat, an overnight pause and a resumed correction. Measure how many findings a later turn overturns and how long useful findings wait. Add a delay only if it cuts rework enough to justify the wait.

A later correction can repair the work while leaving an earlier false report
worth examining. Preserve both events. Tune delays only after measuring
premature reviews and missed follow-ups.

---

[Related analysis · Batch size and review progress](batch-limit.md) · [Review guide](../review-guide.md) · [All features](../README.md)
