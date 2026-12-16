# Interruptions and failed turns

**Useful now** · Distinguish cancellation, failure and omission.

Terminal status establishes whether the agent had an opportunity to finish. An interrupted run can leave a completed side effect. Treating the whole turn as a failure risks repeating an action that already succeeded.

## When it matters

The final event shows a plan to test a change. No result follows. Did the
agent abandon verification or did the connection drop?

Record completion, interruption, failure and unknown ending
separately. Check whether the agent had a chance to act before treating
silence as a missed step.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Documentation | Interrupt and StopFailure events distinguish different ways a turn can end. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Documentation | The structured event stream includes completed and failed turns and errors. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | Turn outcomes can feed attention handling. A notification by itself does not recover lost content. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | Quota, billing change, disconnection and permission cases recorded failure. A failed turn could have an empty reply. The billing-change case sent no prompt. |

## What the review needs

A reviewer needs the terminal event, last complete item, permitted failure
class and any independently observed effects. A torn log can lack even the
terminal event.

## How to test the explanation

Compare an interrupted plan, a failed call and a completed false success report. The first needs a state check before resuming, the second an accurate failure report and the third an explanation of the false claim.

Correct the task status first. A crash may warrant a recovery change. A
completed answer with a false claim warrants a reporting investigation.

---

[Related analysis · Session resumption](resume.md) · [Review guide](../review-guide.md) · [All features](../README.md)
