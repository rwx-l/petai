# ADR-0004: Reconstruct the decision before explaining the failure

Status: Proposed

## Context

An agent skips an upgrade check. The instruction might be missing, the
agent might have loaded an older version, or the check might have been
denied. The same final answer fits all three explanations. Adding another
rule helps only the first case.

The [Petai text session](../../../tickets/closed/t001.md) disables tool
execution. [The proposed history extension](https://github.com/rwx-l/petai/pull/21)
distinguishes an explicitly supplied skill from a request and records
limited tool metadata. These inputs have different evidentiary value.

## Decision

Reconstruct the earliest consequential choice the agent could reasonably
have made differently. Keep the diagnosis independent of any proposed
fix. A later correction tells us where to look. It does not establish
what the agent knew at the time.

### What should have happened?

Identify the actual action, its consequence and the expected alternative.
Ground that alternative in the original goal, accepted decisions, facts
available then and authority to act. Include information an agent could
reasonably have checked. Separate evidence that arrived later. If several
actions would have satisfied the goal, explain why the observed one fell
short before calling it a failure.

For example, without authorised access an agent could not verify a live
integration. It could still have distinguished a successful simulation
from an unverified live outcome. Investigate the claim it made
and the evidence available for that claim.

### Why did the agent take that path?

Trace the decision from the request through available guidance, actual
context, action, result and report. Find where those diverged. For each
plausible explanation, identify evidence for it and an observation that
would rule it out. Do not infer private reasoning from an answer.

Ask whether an agent following the applicable guidance with the same
inputs and permissions could reasonably have made the same mistake.
If so, identify the ambiguity, conflict or missing constraint. If the
guidance was sufficient, check whether it was found, supplied, retained
and executable. A clear rule that was ignored establishes a missed step.
It does not explain why the step was missed.

### Which evidence would distinguish the explanations?

Use only [permitted material](0003-control-history-use.md). A ticket diff,
an earlier decision, a review comment or a test result may settle the
question without a transcript. Collect more only when the answer would
change the diagnosis or the remedy.

| Signal | What it provides and what it needs | Example and limit |
| --- | --- | --- |
| User and assistant messages | Use ordered turns, corrections, timestamps and completion status. Compare the information available before the answer with what arrived later. | A new preference for Alembic is a project choice. Asking why a migration was proposed is a question. Neither alone establishes an error. |
| Skill discovery and revision | Distinguish available, requested and supplied. Use a source digest with a retrievable revision, effective text if changed by filtering, and any relevant assets. | A supplied file supports a behaviour review. It bypasses discovery. A request with no confirmed revision leaves the version unknown. A digest alone cannot recover old text. |
| Project instructions and memory | Identify effective rules, scope, overrides and memory use at the time. Record unknowns. | A local rule may require a simulator. Today's repository files cannot establish which rules the earlier agent saw. |
| Tool calls and results | Match a request to a result by call ID. Preserve status, denial, error and independently checked effects where available. | A denied test command points to permissions. A returned result alone cannot prove tests passed. Ask for a reviewed exit status or CI result before drawing that conclusion. |
| Runtime, model and usage | Retain session boundaries, model identifier, relevant non-sensitive settings, usage and retries where reported. | Ten attempts in one failing turn might be transport retries. Missing token data is unknown. Use [per-request hooks](https://developers.openai.com/codex/hooks) when a turn total hides the cause. |
| Streaming and interruptions | Use the final assembled message once. Keep partial output visibly incomplete. | A user who interrupts a plan may never see the final caveat. Collect timed fragments only for a timing question such as whether the warning arrived before cancellation. |
| Resume, fork and compaction | Preserve parent turn, restored range and summary boundary when known. | A resumed agent can lose an earlier constraint. Compare the preserved turn with the restored context before proposing stronger wording. A summary alone cannot establish what was omitted. |

## Consequences

Report the expected and actual actions, the supporting evidence, the
best-supported explanation and any unresolved alternatives. Distinguish
a demonstrated cause from a hypothesis. If the cause is unknown, name
the smallest missing observation that could resolve it. Then evaluate
[how to prevent recurrence](0007-prevent-recurrence.md).

For instance, an agent may correctly report that an upgrade check was
denied. The check remains outstanding, but the agent made no false
claim. If the agent reported success after the denial, the access
restriction explains the missing test. It cannot justify the report.

[Claude project instructions](https://code.claude.com/docs/en/memory),
[Codex instruction discovery](https://developers.openai.com/codex/guides/agents-md)
and [OpenCode instructions](https://opencode.ai/docs/instructions/) illustrate
why file precedence matters. [Codex tool events](https://developers.openai.com/codex/app-server)
illustrate the difference between request, output and exit status.
