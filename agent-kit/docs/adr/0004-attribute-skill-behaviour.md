# ADR-0004: Require evidence before attributing an outcome to a skill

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

For each finding, separate **observed facts**, **possible explanations**
and **missing evidence**. Link the finding to the permitted source and turn,
the behaviour expected at that time, the observed outcome and a way to
challenge the explanation. Use a smaller claim when evidence is missing.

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

Use the smallest remedy the evidence supports. Refresh a stale copy, fix
discovery, correct an execution error, or keep a decision with its project.
Propose a shared change when an agent could reasonably follow the available
guidance and still fail, or when a verified technique transfers. Otherwise
state what observation would resolve the uncertainty.

Consider a user who interrupts a plan for nine tickets. A reviewer could
report that the agent proposed scheduling before a usable chat and that
the user then requested chat first. If the skill revision is unknown,
look up the guidance in effect at the time. More transcripts with the
same missing field cannot establish which revision failed.

[Claude project instructions](https://code.claude.com/docs/en/memory),
[Codex instruction discovery](https://developers.openai.com/codex/guides/agents-md)
and [OpenCode instructions](https://opencode.ai/docs/instructions/) illustrate
why file precedence matters. [Codex tool events](https://developers.openai.com/codex/app-server)
illustrate the difference between request, output and exit status.
