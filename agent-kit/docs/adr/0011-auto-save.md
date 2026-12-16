# ADR-0011: Keep capture independent of review permission

Status: Proposed

## Context

A maintainer notices a misleading completion claim the day after closing the
terminal. Opt-in logging would have required predicting the incident.

## Decision

**Leave with the host.** Use retained sessions when selected for review.
Automatic saving helps retrospective recall but increases the amount of
sensitive material retained. Preserve an effective opt-out.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Normal persistence supports resume. Print mode can disable it, losing that ability. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Ephemeral execution skips rollout files. Other state such as project trust can persist. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | A scripted run can be archived and still be opened by ID. Hiding a run leaves it saved. |
| [Petai #20 proposal](https://github.com/rwx-l/petai/pull/20) | The earlier proposal required explicit saving. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | The later tests read a default-saved chat and found no history directory for an opted-out chat. |

## Consequences

A reviewer needs capture mode, time range and explicit review scope. Missing
history can reflect an opt-out, retention or a crash.

Use ticket revisions and the operator's account for an unsaved case. Never
rebuild an excluded conversation from side logs. Revisit capture defaults
with the host if sensitive sessions become routine.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
