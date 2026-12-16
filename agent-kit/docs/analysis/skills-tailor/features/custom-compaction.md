# Custom summaries and compaction hooks

**Potential future use** · Preserve pending verification across long tasks.

A custom summary can preserve distinctions that repeatedly disappear. A host-wide override changes unrelated sessions too. A structured pending-work field is narrower when the failure concerns one status.

## When it matters

Several unrelated long runs lose the distinction between a planned check and
a completed one. The original instructions and initial responses were
correct.

First verify the common loss. Trial a focused summary in the host
if an ordinary work artifact cannot carry the distinction more reliably.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Documentation | A project can guide what survives through compact instructions. |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | A compaction prompt override changes the summariser's instructions. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | A plugin can modify summary inputs or provide a completed result and skip the model call. The plugin then owns the fidelity of that result. |
| [Anthropic field report](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Author report | Anthropic describes tuning for preservation of relevant facts before removing excess detail. Aggressive compression risks losing later-critical information. |
| [OpenCode user report #16512](https://github.com/anomalyco/opencode/issues/16512) | User report | One user reported repeated questions, forgotten constraints and lost debugging history after compaction. The proposed prompt change was a suggestion. This report does not establish its effectiveness or current behaviour. |

## What the review needs

A reviewer needs paired prefixes, exact pending and completed cases, coverage
of contradictions, cost and a fallback on failure. Check for facts the
summary invented as well as facts it dropped.

## How to test the explanation

Give the summariser three checks marked planned, denied and passed. Then add a correction withdrawing the pass. Compare ordinary and custom summaries with a task checklist. Reject any variant that invents completion or drops the correction.

If a single status field in the ticket solves the problem, prefer that
smaller change. A summariser rewrite affects unrelated tasks and requires
wider regression coverage.

---

[Related analysis · Manual compaction](manual-compaction.md) · [Review guide](../review-guide.md) · [All features](../README.md)
