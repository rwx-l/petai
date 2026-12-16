# ADR-0009: Identify the conversation independently of its file

Status: Proposed

## Context

Two files carry the same session ID, but one ends before a disputed
correction. Counting files would turn one event into two failures.

## Decision

**Leave with the host.** Accept a file as a convenient selection boundary.
Identify evidence by source, project, session, revision and turn. A file name
alone cannot identify the history the agent used.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | A session normally has its own transcript. Copies can make cross-project ID lookup ambiguous. |
| [Codex recorder](https://github.com/openai/codex/blob/main/codex-rs/rollout/src/recorder.rs) | Revert can create a new immutable rollout with a suffix while keeping the thread ID. |
| [OpenCode](https://opencode.ai/docs/cli/) | A SQLite database can serve many conversations without a separate path for each. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Private per-ID files remained readable while open. A second writer was refused. |

## Consequences

Record the reviewed extent or digest and any known parent. A resumed file can
grow. A digest change alone says nothing about which decisions changed.

Compare the common prefix once. If revisions diverge and lineage is unknown,
withhold a recurrence count until the disputed turns can be matched.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
