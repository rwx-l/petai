# ADR-0005: Review individual findings before combining them across sessions

Status: Proposed

## Context

A single correction can reveal a missing rule. Several similar corrections
can also come from one conversation copied into multiple forks. An
automatic memory system that immediately rewrites instructions would
amplify both. The maintainer needs to tell the difference and keep
ordinary development usable on a limited subscription.

[Claude Code auto memory](https://code.claude.com/docs/en/memory) carries
project knowledge forward. [Codex configuration](https://developers.openai.com/codex/config-reference)
exposes separate controls for extracting findings, consolidating them
and preserving quota. These are useful design options for Skills Tailor.
Neither product's defaults establish the right thresholds for Agent Kit.

## Decision

Use two reasoning steps. A maintainer can perform both during one review.
Separate model calls, a scheduler and a permanent memory store are optional.

1. **Extract from one case.** Identify the expected and actual actions,
   evidence for the cause, unresolved alternatives and a possible remedy.
   Keep the [diagnosis](0004-attribute-skill-behaviour.md)
   separate from evidence that a proposed remedy works.
2. **Consolidate when warranted.** Compare independent cases. Collapse
   shared fork history, retries and repeated exports. Keep conflicting
   examples visible. Ask what conditions explain the difference before
   generalising. Group by the cause and the point where a change could
   prevent recurrence. Ten missing tests could include nine permission
   denials and one missing instruction. A decisive counterexample can
   stand on its own.

| Example | Destination | Reason |
| --- | --- | --- |
| The team chooses Alembic | Project guidance or a project ADR if warranted | A different project may use another migration tool. |
| The reusable procedure treats a fresh install as proof of upgrade safety | Candidate skill edit and a contrasting case | The same reasoning error can affect several migration tools. |
| An obsolete skill copy explains the failure | Installation or discovery fix | Editing the current source cannot refresh another checkout. |
| Every ticket needs a unique ID | Deterministic check in work tooling | An exact invariant need not depend on model recall. |
| An agent finds a faster reliable verification method | Reviewed example or proposed skill change | Preserve the conditions and repeat the check before recommending it. |

Use the [smallest effective remedy](0007-prevent-recurrence.md) for each
cause. If independent projects need different fixes, retain that distinction.
Keep automatic memory writes and automatic publication out of Tailor.
A project note may help one team. Shared changes still require source
review under [Agent Kit guidance](../../AGENTS.md).

### Which sessions should influence future reviews?

| Read existing memory | Contribute new findings | Example |
| --- | --- | --- |
| Yes | Yes | Routine development within an approved project scope. |
| Yes | No | Use familiar conventions on a sensitive task excluded from learning. |
| No | Yes | Collect an independent attempt without exposing previous corrections. |
| No | No | Evaluate a candidate without leaking answers into this or future runs. |

These combinations apply where a runtime supports them. A client may
expose only a single switch. Record which controls were effective.
If the state is unknown, qualify any comparison. Reading memory in
the original task does not authorise Tailor to copy its contents.

### When automation would earn its cost

| Feature | Scenario and benefit | What it requires |
| --- | --- | --- |
| Idle time, age and batch limits | A backlog of eligible chats makes manual selection expensive. Skip active sessions and avoid repeatedly processing stale revisions. | Explicit scope under [ADR-0003](0003-control-history-use.md), stable IDs, a review cursor and a way to revisit skipped cases. |
| Exclude external context | A web page or external tool supplies misleading instructions that could later be mistaken for the user's preference. | Record the origin of evidence. When user statements cannot be separated from external text, exclude the case from unattended learning and offer manual review. |
| Quota-aware background work | Retrospectives compete with the operator's next coding session. | Reliable remaining allowance, a configurable reserve and cancellation. Postpone unattended calls when quota or billing is unknown. Never switch to paid usage. |
| Separate extraction and consolidation models | Reading many long sessions dominates cost but resolving conflicting examples needs stronger judgement. | Compare missed findings, false positives and consumption on the same reviewed sample before splitting models. |

## Consequences

Reviewers can distinguish a strong single example from frequency and can
defer a weak finding without losing its source. Manual review can miss
patterns. Revisit automation when the missed cases or review time can be
demonstrated. A schedule by itself offers no quality guarantee.
