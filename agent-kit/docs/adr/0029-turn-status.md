# ADR-0029: Keep unfinished replies distinct from completed work

Status: Proposed

## Context

The final event shows a plan to test a change. No result follows. Did the
agent abandon verification or did the connection drop?

## Decision

**Use now.** Record completion, interruption, failure and unknown ending
separately. Check whether the agent had a chance to act before treating
silence as a missed step.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Interrupt and StopFailure events distinguish different ways a turn can end. |
| [Codex](https://developers.openai.com/codex/noninteractive) | The structured event stream includes completed and failed turns and errors. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Turn outcomes can feed attention handling. A notification by itself does not recover lost content. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Quota, billing change, disconnection and permission cases recorded failure. A failed turn could have an empty reply. The billing-change case sent no prompt. |

## Consequences

A reviewer needs the terminal event, last complete item, permitted failure
class and any independently observed effects. A torn log can lack even the
terminal event.

Correct the task status first. A crash may warrant a recovery change. A
completed answer with a false claim warrants a reporting investigation.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
