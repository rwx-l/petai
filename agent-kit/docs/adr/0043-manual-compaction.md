# ADR-0043: Use forced summaries to isolate a suspected loss

Status: Proposed

## Context

A failure occurs only late in long sessions. Waiting for natural compaction
makes every reproduction slow and changes the preceding work.

## Decision

**Defer.** Force a boundary in a controlled copy only when context loss is
plausible. Keep an otherwise identical run without the summary as a
comparison.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | The compact command can focus a summary on supplied instructions. A hint can also reveal what the experiment is testing. |
| [Codex](https://developers.openai.com/codex/app-server) | The caller starts compaction asynchronously and must observe its outcome. |
| [OpenCode](https://opencode.ai/docs/compaction/) | A manual request works with automatic compaction off. Repeated pending requests can merge. |
| [OpenAI engineering report](https://openai.com/index/unrolling-the-codex-agent-loop/) | An early manual command supplied the conversation and summarisation instructions. Later automatic compaction could cross a threshold without any user request. |

## Consequences

Require a fixed prefix, neutral summary request, completion evidence and the
same next prompt. Forcing compaction early can produce a different summary
from a full window.

If the failure appears only after the forced boundary, inspect retained
constraints. Confirm under natural conditions before changing a general rule.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
