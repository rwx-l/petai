# ADR-0040: Distinguish visible history from an earlier revision

Status: Proposed

## Context

A correction quotes a statement absent from today's transcript. The user may
have rolled back an earlier turn.

## Decision

**Leave with the host.** Keep the reviewed revision and revert point
explicit. Compare permitted prior exports only when necessary. Never perform
a rewind to discover what used to be there.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/checkpointing) | Rewind can restore just the conversation or also restore tracked code. |
| [Codex](https://developers.openai.com/codex/app-server) | Reverting a paginated thread removes the specified turn and following turns from its history without changing local files. |
| [Codex recorder](https://github.com/openai/codex/blob/main/codex-rs/rollout/src/recorder.rs) | A new immutable rollout can keep the same thread ID. |
| [OpenCode](https://opencode.ai/docs/snapshots/) | Undo stages a rollback. Redo cancels it before submission, while submitting the edited prompt commits it. |

## Consequences

A reviewer needs source revision, affected range, staged or committed state
and any independent workspace changes. A later transcript might legitimately
omit a previous answer.

If no prior evidence remains, leave the original claim unresolved. If files
persisted after history changed, repair the comparison setup before
diagnosing an inconsistent agent.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
