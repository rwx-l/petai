# One file per conversation

**Host responsibility** · Distinguish copies and revisions from new incidents.

A separate file makes it easy to hand over one case. A logical session can span several revisions, so relying on the file boundary makes both copies and rewrites look like independent work. Tailor can use a small manifest instead of prescribing a file layout.

## When it matters

Two files carry the same session ID, but one ends before a disputed
correction. Counting files would turn one event into two failures.

Accept a file as a convenient selection boundary.
Identify evidence by source, project, session, revision and turn. A file name
alone cannot identify the history the agent used.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | A session normally has its own transcript. Copies can make cross-project ID lookup ambiguous. |
| [Codex recorder](https://github.com/openai/codex/blob/main/codex-rs/rollout/src/recorder.rs) | Source code | Revert can create a new immutable rollout with a suffix while keeping the thread ID. |
| [OpenCode](https://opencode.ai/docs/cli/) | Documentation | A SQLite database can serve many conversations without a separate path for each. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Test fixture | Private per-ID files remained readable while open. A second writer was refused. |

## What the review needs

Record the reviewed extent or digest and any known parent. A resumed file can
grow. A digest change alone says nothing about which decisions changed.

## How to test the explanation

Give the reviewer a copy, a longer version and a divergent fork. A defensible count contains the shared choice once and any genuinely new choices after divergence. Two files with equal names in different projects should stay separate.

Compare the common prefix once. If revisions diverge and lineage is unknown,
withhold a recurrence count until the disputed turns can be matched.

---

[Related analysis · Conversation forking](fork.md) · [Review guide](../review-guide.md) · [All features](../README.md)
