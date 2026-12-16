# Conversation revert

**Host responsibility** · Explain why a correction refers to a missing answer.

A rollback changes which claims the current transcript can establish. An earlier approved snapshot may explain a correction. Regenerating the old answer would introduce fresh model behaviour and cannot reconstruct it.

## When it matters

A correction quotes a statement absent from today's transcript. The user may
have rolled back an earlier turn.

Keep the reviewed revision and revert point
explicit. Compare permitted prior exports only when necessary. Never perform
a rewind to discover what used to be there.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/checkpointing) | Documentation | Rewind can restore just the conversation or also restore tracked code. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Reverting a paginated thread removes the specified turn and following turns from its history without changing local files. |
| [Codex recorder](https://github.com/openai/codex/blob/main/codex-rs/rollout/src/recorder.rs) | Source code | A new immutable rollout can keep the same thread ID. |
| [OpenCode](https://opencode.ai/docs/snapshots/) | Documentation | Undo stages a rollback. Redo cancels it before submission, while submitting the edited prompt commits it. |

## What the review needs

A reviewer needs source revision, affected range, staged or committed state
and any independent workspace changes. A later transcript might legitimately
omit a previous answer.

## How to test the explanation

Compare a saved revision containing a disputed answer with its reverted successor. If the old answer is missing only from the latter, retain the old revision as the source for that claim. Check files separately before treating the task as reset.

If no prior evidence remains, leave the original claim unresolved. If files
persisted after history changed, repair the comparison setup before
diagnosing an inconsistent agent.

---

[Related analysis · File checkpoints and rewind](checkpoints.md) · [Review guide](../review-guide.md) · [All features](../README.md)
