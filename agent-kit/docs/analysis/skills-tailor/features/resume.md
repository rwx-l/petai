# Session resumption

**Host responsibility** · Explain a correction lost across a restart.

Restoration determines the evidence available to the next action. Reusing the session identifier is convenient for continuity, while reconstructing a selected prefix makes omissions visible. A reviewer needs that difference only at a restart.

## When it matters

A user corrected a migration plan immediately before cancelling. The resumed
agent repeats the original plan even though the correction is on disk.

Treat a restart as a boundary. Use the restored
range and effective settings when available. Do not resume a live
conversation merely to inspect it.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | A compacted conversation can resume with its summary, retained messages and subsequent turns. Some settings depend on how it was reopened. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Resume continues an existing thread. Reading its stored turns is a separate operation. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | The CLI can continue the last or a selected session. The selector alone says little about restored context. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | Petai's test reopened without sending. On the next prompt it sent just the completed filtered pair once, excluding interrupted, failed and pending turns. |

## What the review needs

Require the last saved event, restored inputs, skipped turns and effective
model, instructions and permissions. A common session ID cannot prove
continuity.

## How to test the explanation

Put the same correction in a completed turn and an interrupted turn in separate fixtures. Inspect the next effective input. If the latter is absent, test a restart confirmation for unresolved constraints before adding a global reminder.

If a requirement belonged to an omitted turn, consider confirming constraints
at restart. Test that the correction survives without repeating a previous
action. Leave the skill unchanged if delivery explains the miss.

---

[Related analysis · Context compaction](context-compaction.md) · [Review guide](../review-guide.md) · [All features](../README.md)
