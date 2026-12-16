# ADR-0059: Test a remedy at the decision it should change

Status: Proposed

## Context

A rewritten skill passes in the conversation where the user supplied the
correct answer. Would it help an agent seeing the original task for the first
time?

## Decision

**Use now.** Construct a permitted case up to the first disputed choice and a
contrasting case that should remain unchanged. Start with a walkthrough. Use
isolated fresh runs for observed behavioural evidence.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | A new conversation can avoid the copied history a branch would inherit. Project context still matters. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Ephemeral execution limits new persistence. Separate controls are needed for existing instructions and inputs. |
| [OpenCode](https://opencode.ai/docs/cli/tui) | A new session has separate history but can still use the same directory. |
| [Petai live check](../../../tickets/closed/t001.md) | The operator verified a live two-turn exchange. That establishes within-session continuity only. |

## Consequences

Fix starting files, available tools, memory, instructions, model settings and
expected outcome. Change only the candidate remedy. Use disposable state and
separately authorised inference. Never execute historical commands
automatically.

For a reporting fix, supply a denied test and a genuine pass. The first must
remain unverified and the second must still pass. If both revisions behave
identically, report the comparison as inconclusive.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
