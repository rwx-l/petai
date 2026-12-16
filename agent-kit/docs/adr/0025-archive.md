# ADR-0025: Keep visibility separate from eligibility

Status: Proposed

## Context

A project appears to have stopped producing bad reports. The team recently
moved scripted runs out of its inbox.

## Decision

**Leave with the host.** Record archive state and the scope of the query.
Only inspect explicitly permitted archived material. Restoring visibility is
unnecessary for a retrospective.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/app-server) | Archiving moves a rollout and attempts to include descendants. Unarchiving restores a rollout to active storage. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | A run can start archived yet remain available by ID and through CLI listing. |
| [OpenCode](https://opencode.ai/docs/build/api) | Filtering by archive state changes which sessions enter a comparison. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Removing a background session can leave its transcript resumable. This is a different lifecycle operation with a similar visibility trap. |

## Consequences

Require archive filters, source IDs and any known descendant coverage.
Missing children limit the comparison. Do not silently unarchive a user's
sessions.

Repeat the count over an equivalent permitted population. If the apparent
improvement disappears, correct the report and leave the instructions alone.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
