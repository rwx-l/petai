# Automatic conversation saving

**Host responsibility** · Recover an unanticipated correction without enrolling every chat.

Saving by default captures surprises that an opt-in log misses. It also changes the population a reviewer sees, because people may opt out specifically on harder or more sensitive tasks. Tailor has no need to change that preference.

## When it matters

A maintainer notices a misleading completion claim the day after closing the
terminal. Opt-in logging would have required predicting the incident.

Use retained sessions when selected for review.
Automatic saving helps retrospective recall but increases the amount of
sensitive material retained. Preserve an effective opt-out.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Documentation | Normal persistence supports resume. Print mode can disable it, losing that ability. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Documentation | Ephemeral execution skips rollout files. Other state such as project trust can persist. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | A scripted run can be archived and still be opened by ID. Hiding a run leaves it saved. |
| [Petai #20 proposal](https://github.com/rwx-l/petai/pull/20) | Proposal | The earlier proposal required explicit saving. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | The later tests read a default-saved chat and found no history directory for an opted-out chat. |

## What the review needs

A reviewer needs capture mode, time range and explicit review scope. Missing
history can reflect an opt-out, retention or a crash.

## How to test the explanation

Consider the same incorrect report with saving on and off. The report itself can be corrected in both. Only the saved case may establish which instruction was supplied. Track the second cause as unknown rather than excluding the failure from the count.

Use ticket revisions and the operator's account for an unsaved case. Never
rebuild an excluded conversation from side logs. Revisit capture defaults
with the host if sensitive sessions become routine.

---

[Related analysis · Retention and deletion](retention.md) · [Review guide](../review-guide.md) · [All features](../README.md)
