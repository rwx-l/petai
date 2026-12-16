# File checkpoints and rewind

**Host responsibility** · Prevent a previous run's edits from making a fix look effective.

Restored files can remove an accidental advantage in a second run. Checkpoint coverage is often narrower than all task effects. A disposable fixture is more work but gives a known starting database as well as known files.

## When it matters

A second attempt passes because the first already created the migration file.
Both chats appear to start from the same message.

Use snapshots as evidence of possible file changes.
For a comparison verify the actual starting files, local data and external
effects before accepting equal conditions.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/checkpointing) | Documentation | Checkpoints cover tracked edits. A file modified solely through shell commands can fall outside coverage. Restore options separate code and dialogue. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Thread revert leaves files in place. The client must handle workspace restoration independently. |
| [OpenCode](https://opencode.ai/docs/snapshots/) | Documentation | OpenCode attempts snapshots around model steps and can stage conversation and file rollback together. |

## What the review needs

A reviewer needs a base revision, uncommitted differences, snapshot coverage
and a plan for any database or remote state. A clean Git diff alone cannot
reset a service.

## How to test the explanation

Create one file change and one independent fixture change. Restore only the files. If the second attempt can observe the earlier fixture change, discard that comparison and recreate both states before replay.

Prefer disposable copies for consequential tests. If the second run fails on
a clean fixture, withdraw the skill improvement claim and isolate state
between attempts.

---

[Related analysis · Fresh sessions and controlled replay](fresh-replay.md) · [Review guide](../review-guide.md) · [All features](../README.md)
