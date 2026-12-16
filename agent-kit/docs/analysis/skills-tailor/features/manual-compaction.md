# Manual compaction

**Potential future use** · Test whether summarisation alone changes the next decision.

A forced summary creates an inexpensive test of one transition. A targeted hint can rescue the constraint simply by naming it, so a successful hinted run is weak evidence for ordinary behaviour.

## When it matters

A failure occurs only late in long sessions. Waiting for natural compaction
makes every reproduction slow and changes the preceding work.

Force a boundary in a controlled copy only when context loss is
plausible. Keep an otherwise identical run without the summary as a
comparison.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | The compact command can focus a summary on supplied instructions. A hint can also reveal what the experiment is testing. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | The caller starts compaction asynchronously and must observe its outcome. |
| [OpenCode](https://opencode.ai/docs/compaction/) | Documentation | A manual request works with automatic compaction off. Repeated pending requests can merge. |
| [OpenAI engineering report](https://openai.com/index/unrolling-the-codex-agent-loop/) | Author report | An early manual command supplied the conversation and summarisation instructions. Later automatic compaction could cross a threshold without any user request. |

## What the review needs

Require a fixed prefix, neutral summary request, completion evidence and the
same next prompt. Forcing compaction early can produce a different summary
from a full window.

## How to test the explanation

Use three otherwise equal runs with no summary, a neutral summary and one prompted to preserve pending checks. Failure only in the neutral run makes retention plausible. Recheck with natural compaction before adopting a custom prompt.

If the failure appears only after the forced boundary, inspect retained
constraints. Confirm under natural conditions before changing a general rule.

---

[Related analysis · Custom summaries and compaction hooks](custom-compaction.md) · [Review guide](../review-guide.md) · [All features](../README.md)
