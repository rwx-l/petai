# ADR-0038: Inspect the context that actually returned on resume

Status: Proposed

## Context

A user corrected a migration plan immediately before cancelling. The resumed
agent repeats the original plan even though the correction is on disk.

## Decision

**Leave with the host.** Treat a restart as a boundary. Use the restored
range and effective settings when available. Do not resume a live
conversation merely to inspect it.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | A compacted conversation can resume with its summary, retained messages and subsequent turns. Some settings depend on how it was reopened. |
| [Codex](https://developers.openai.com/codex/app-server) | Resume continues an existing thread. Reading its stored turns is a separate operation. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | The CLI can continue the last or a selected session. The selector alone says little about restored context. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Petai's test reopened without sending. On the next prompt it sent just the completed filtered pair once, excluding interrupted, failed and pending turns. |

## Consequences

Require the last saved event, restored inputs, skipped turns and effective
model, instructions and permissions. A common session ID cannot prove
continuity.

If a requirement belonged to an omitted turn, consider confirming constraints
at restart. Test that the correction survives without repeating a previous
action. Leave the skill unchanged if delivery explains the miss.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
