# ADR-0041: Verify workspace restoration separately from chat restoration

Status: Proposed

## Context

A second attempt passes because the first already created the migration file.
Both chats appear to start from the same message.

## Decision

**Leave with the host.** Use snapshots as evidence of possible file changes.
For a comparison verify the actual starting files, local data and external
effects before accepting equal conditions.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/checkpointing) | Checkpoints cover tracked edits. A file modified solely through shell commands can fall outside coverage. Restore options separate code and dialogue. |
| [Codex](https://developers.openai.com/codex/app-server) | Thread revert leaves files in place. The client must handle workspace restoration independently. |
| [OpenCode](https://opencode.ai/docs/snapshots/) | OpenCode attempts snapshots around model steps and can stage conversation and file rollback together. |

## Consequences

A reviewer needs a base revision, uncommitted differences, snapshot coverage
and a plan for any database or remote state. A clean Git diff alone cannot
reset a service.

Prefer disposable copies for consequential tests. If the second run fails on
a clean fixture, withdraw the skill improvement claim and isolate state
between attempts.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
