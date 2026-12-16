# ADR-0047: Test a focused summary only after demonstrating repeated loss

Status: Proposed

## Context

Several unrelated long runs lose the distinction between a planned check and
a completed one. The original instructions and initial responses were
correct.

## Decision

**Defer.** First verify the common loss. Trial a focused summary in the host
if an ordinary work artifact cannot carry the distinction more reliably.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | A project can guide what survives through compact instructions. |
| [Codex](https://developers.openai.com/codex/config-reference) | A compaction prompt override changes the summariser's instructions. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | A plugin can modify summary inputs or provide a completed result and skip the model call. The plugin then owns the fidelity of that result. |
| [Anthropic field report](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Anthropic describes tuning for preservation of relevant facts before removing excess detail. Aggressive compression risks losing later-critical information. |
| [OpenCode user report #16512](https://github.com/anomalyco/opencode/issues/16512) | One user reported repeated questions, forgotten constraints and lost debugging history after compaction. The proposed prompt change was a suggestion. This report does not establish its effectiveness or current behaviour. |

## Consequences

A reviewer needs paired prefixes, exact pending and completed cases, coverage
of contradictions, cost and a fallback on failure. Check for facts the
summary invented as well as facts it dropped.

If a single status field in the ticket solves the problem, prefer that
smaller change. A summariser rewrite affects unrelated tasks and requires
wider regression coverage.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
