# ADR-0027: Judge the action against the request at that turn

Status: Proposed

## Context

After a proposal the operator asks why Python was chosen. The agent silently
changes the plan to Rust. The question by itself supplied no new decision.

## Decision

**Use now.** Compare the last applicable user instruction with the action and
the subsequent correction. Keep the speaker, target of the reply and order.
Treat a request for explanation separately from a change in direction.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Saved messages can be read alongside tool use and results. |
| [Codex](https://developers.openai.com/codex/app-server) | A thread contains turns with individual items. Reading a summary may omit the disputed wording. |
| [OpenCode](https://opencode.ai/docs/cli/tui) | The user can steer a running session or queue input. Typing a correction need not mean it had reached the active decision. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | The test recovered two ordered user and assistant pairs after removing the executable. |

## Consequences

Require admission or delivery time when a correction overlaps work. Identify
whether an earlier approved choice was still in force and what evidence the
agent could check.

If the question was mistaken for a reversal, restore the approved choice.
Review the handling of clarification requests only if that interpretation
explains the change.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
