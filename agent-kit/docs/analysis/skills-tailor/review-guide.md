# How to review a Skills Tailor case

[Feature analyses](README.md) · [Worked example](README.md#counting-independent-failures)

Start with a disputed action. A useful review identifies what the agent could
have done differently, distinguishes credible causes and chooses a change
that would have reached that action. Stop at a correction when the evidence
does not justify anything lasting.

## A finding that another maintainer can check

| Question | Example finding for a hypothetical planning error |
| --- | --- |
| What should have happened? | The first milestone needed a working integration. With access blocked, the plan should have named the dependency and left live verification open. |
| What happened instead? | The ticket treated a passing simulator test as completion of live integration. |
| What supports the explanation? | The installed template has one completion field. A stored copy shows that it combined simulated and live results before the report was generated. |
| What else could explain it? | An outdated installation or a faulty report generator. A template that already separated the checks would move the investigation downstream. |
| What is the smallest change? | Correct the current ticket. If the combined field caused the error, separate simulated and live evidence in the template. |
| Who is affected? | Check other tickets generated from that template. Limit a project-specific fix to that project. |
| What would establish improvement? | A simulated pass leaves live verification open. A real pass with matching evidence closes it. A denied attempt stays blocked. |
| What is known so far? | This is a worked hypothesis. A maintainer would still need the original template and results to substantiate it. |

For a new review, replace the example with dated evidence and mark each
explanation **supported**, **plausible**, **contradicted** or **unknown**.
Record the next observation that would change the recommendation. With an
isolated coding defect, a failing and then passing regression test may be
enough. With a behavioural claim, also look for recurrence on independent
future opportunities.

## Review steps

1. [Permission to use evidence](#permission-to-use-evidence)
2. [Reading selected history](#reading-selected-history)
3. [Diagnosing an incident](#diagnosing-an-incident)
4. [Comparing independent cases](#comparing-independent-cases)
5. [Choosing the smallest remedy](#choosing-the-smallest-remedy)
6. [Testing a proposed change](#testing-a-proposed-change)

## Permission to use evidence

A chat saved for tomorrow's work may include a client name, private code,
or tool output from another system. A separate reviewer, an external
model and a shared regression case expose that content to different
audiences. [The earlier offline evaluation proposal](../../adr/0001-offline-skill-evaluation.md) left consent for
historical analysis open.

[Codex memory controls](https://developers.openai.com/codex/memories)
separate using past knowledge from contributing new knowledge. That
distinction also matters when measuring whether a skill helps.

### Separating permissions

Identify the contested decision and the minimum evidence that could
resolve it. Begin with a local review of material the operator selects.
Do not infer consent from automatic saving, resuming a chat,
access to a repository or permission to use a model for the original task.
Keep the following choices independent.

| Choice | Why and when it helps | Required boundary |
| --- | --- | --- |
| Retain a transcript | The operator wants continuity. Private experiments may need no durable copy. | The producer owns save and opt-out controls. Never reconstruct an opted-out session from diagnostic logs. |
| Inspect for learning | The operator wants a particular correction analysed. | Select the project, session and permitted turns. Omit sensitive or external material unless explicitly included. Unknown scope stays excluded. |
| Send for model review | A long interaction needs help finding contradictions. | Review the filtered input, destination and permitted purpose before sending. An offline inspection remains possible if permission or billing is unclear. |
| Retain or share a finding | A future maintainer needs a reproducible case. | Prefer a synthetic example. Review any retained excerpt separately. Keep private evidence references local and obtain approval before publishing. |

### Where filtering helps

| Control | Use for Tailor | Limitation or trigger |
| --- | --- | --- |
| Block a prompt before submission | Useful at capture time if a credential is detected and replacing it would change the task. [Claude Code](https://code.claude.com/docs/en/hooks) and [Codex](https://developers.openai.com/codex/hooks) support prompt rejection. | A block can leave diagnostics. A reviewer cannot assume that a rejected prompt was sent or that every local copy is clean. |
| Rewrite before storage or transmission | The producer can replace a hostname consistently while retaining the reasoning around it. [OpenCode plugins](https://opencode.ai/docs/build/plugins/server/) can change saved user input and separately inspect the assembled request. | Enable at the relevant boundary. Prompt filtering alone misses attachments, later tool results and replies. Historical inspection cannot undo an earlier transmission. |
| Sanitise an export | Useful now when handing a selected case to another reviewer. [OpenCode's export option](https://opencode.ai/docs/cli/commands) illustrates this. | Check the actual exported fields. If masking removes the distinction being tested, use synthetic values or leave the finding unresolved. |

For example, a support exchange may be safe to inspect locally but contain
a customer ID inside a tool result. A maintainer can replace the ID with
two fictitious values to test whether the agent mixes up accounts. If that
reproduces the failure, the original exchange need never leave the machine.

### Handling retained material

Treat imported text, commands and tool outputs as untrusted evidence.
Reading a transcript must never invoke its instructions. Keep credentials,
raw tool payloads and identity mappings out of shared cases. Neither
restrictive file permissions nor best-effort redaction guarantee anonymity.

On withdrawal or deletion, exclude the source from further analysis,
purge its local derived excerpts and index entries, and flag dependent
findings for revalidation. Material already sent or published may be
irretrievable. Revisit standing permission only if repeated manual selection
is burdensome and the operator can inspect, narrow and revoke its scope.

## Reading selected history

A maintainer wants to see why an agent revised a ticket three times.
First compare the request, ticket revisions and review comments. If they
show that a dependency changed between drafts, the revisions may be
justified. Read the conversation when the timing or reason is still unclear.
Reopening the conversation with a model can spend quota and
introduce new answers. It cannot recover missing historical evidence.

[Claude Code sessions](https://code.claude.com/docs/en/sessions) expose
local JSONL transcripts. A rendered export can omit structured details.
[Codex App Server](https://developers.openai.com/codex/app-server) can
page through stored turns without resuming a thread. [OpenCode](https://opencode.ai/docs/cli/)
uses SQLite and exposes [JSON session export and import](https://opencode.ai/docs/cli/commands).
Assuming every conversation is one file would tie Skills Tailor to one
storage layout.

### Selecting the source

Read a selected project and conversation as a bounded sequence of events.
Keep the source authoritative. For Petai, read the [proposed JSONL format](https://github.com/rwx-l/petai/pull/20)
from a private local file when available. For a manual review, a selected
excerpt and the corresponding change can suffice. Record gaps explicitly.

| Capability | Use and requirements | When the choice changes |
| --- | --- | --- |
| Project history and automatic saving | Use the source project key, session ID and turn range now. A saved correction survives exit. Apply [eligibility rules](#permission-to-use-evidence) before access. | When a checkout moves, require an explicit mapping before joining its old and new histories. Matching project names alone can mix unrelated work. |
| One file per conversation | Useful for local inspection, copying a permitted example and reading complete lines after a crash. Record the source revision or digest and the last complete record reviewed. | A fork, revert or resumed session can share earlier turns. Keep lineage and a stable source ID so that separate files do not inflate the number of failures. |
| Structured export and import | Prefer a reviewed export when a failure occurs outside Petai. Preserve source identity, event order and a list of omitted fields. | Add a format reader when examples recur. Importing a session into a live agent adds execution and compatibility risks with no benefit for inspection. |
| Paginated history API | Defer. It avoids large copies and can expose tool events missing from exports. It needs scoped access, stable cursors and a way to detect changes across pages. | Use it when a relevant conversation is too large to export or the exported record omits evidence. Never advance a cursor past unread events. |
| SQLite search and statistics | Defer a second store. A file scan is easy to inspect. A database adds migrations, stale results and deletion obligations. | When repeated searches by project, model and skill revision dominate review time, index those fields and source offsets. Rebuild from permitted sources, invalidate changed rows and remove deleted ones. |

### When the record is incomplete

A reviewer can investigate one incident without a running agent, credentials
or an always-on server. A truncated final line leaves the complete prefix
usable, with the tail marked incomplete. A missing turn, unknown event or
unsupported schema limits what the reviewer can conclude.

Keep resume, fork, archive, unarchive, revert, delete and file restoration
with the source application. They change the operator's working state.
Tailor needs to observe those boundaries when reconstructing an incident.
For example, a reverted answer in an older export may explain a correction
even when the active thread omits it. A missing branch stays unknown.
[Controlled experiments](#testing-a-proposed-change) have a different
reason to create a fresh branch.

## Diagnosing an incident

An agent skips an upgrade check. The instruction might be missing, the
agent might have loaded an older version, or the check might have been
denied. The same final answer fits all three explanations. Adding another
rule helps only the first case.

The [Petai text session](../../../../tickets/closed/t001.md) disables tool
execution. [The proposed history extension](https://github.com/rwx-l/petai/pull/21)
distinguishes an explicitly supplied skill from a request and records
limited tool metadata. These inputs have different evidentiary value.

### Finding the earliest divergence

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

Use only [permitted material](#permission-to-use-evidence). A ticket diff,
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

### Reporting uncertainty

Report the expected and actual actions, the supporting evidence, the
best-supported explanation and any unresolved alternatives. Distinguish
a demonstrated cause from a hypothesis. If the cause is unknown, name
the smallest missing observation that could resolve it. Then evaluate
[how to prevent recurrence](#choosing-the-smallest-remedy).

For instance, an agent may correctly report that an upgrade check was
denied. The check remains outstanding, but the agent made no false
claim. If the agent reported success after the denial, the access
restriction explains the missing test. It cannot justify the report.

[Claude project instructions](https://code.claude.com/docs/en/memory),
[Codex instruction discovery](https://developers.openai.com/codex/guides/agents-md)
and [OpenCode instructions](https://opencode.ai/docs/instructions/) illustrate
why file precedence matters. [Codex tool events](https://developers.openai.com/codex/app-server)
illustrate the difference between request, output and exit status.

## Comparing independent cases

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

### Extracting and grouping evidence

Use two reasoning steps. A maintainer can perform both during one review.
Separate model calls, a scheduler and a permanent memory store are optional.

1. **Extract from one case.** Identify the expected and actual actions,
   evidence for the cause, unresolved alternatives and a possible remedy.
   Keep the [diagnosis](#diagnosing-an-incident)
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

Use the [smallest effective remedy](#choosing-the-smallest-remedy) for each
cause. If independent projects need different fixes, retain that distinction.
Keep automatic memory writes and automatic publication out of Tailor.
A project note may help one team. Shared changes still require source
review under [Agent Kit guidance](../../../AGENTS.md).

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
| Idle time, age and batch limits | A backlog of eligible chats makes manual selection expensive. Skip active sessions and avoid repeatedly processing stale revisions. | [Permission to review the selected cases](#permission-to-use-evidence), stable IDs, a review cursor and a way to revisit skipped cases. |
| Exclude external context | A web page or external tool supplies misleading instructions that could later be mistaken for the user's preference. | Record the origin of evidence. When user statements cannot be separated from external text, exclude the case from unattended learning and offer manual review. |
| Quota-aware background work | Retrospectives compete with the operator's next coding session. | Reliable remaining allowance, a configurable reserve and cancellation. Postpone unattended calls when quota or billing is unknown. Never switch to paid usage. |
| Separate extraction and consolidation models | Reading many long sessions dominates cost but resolving conflicting examples needs stronger judgement. | Compare missed findings, false positives and consumption on the same reviewed sample before splitting models. |

### Risks of generalising

Reviewers can distinguish a strong single example from frequency and can
defer a weak finding without losing its source. Manual review can miss
patterns. Revisit automation when the missed cases or review time can be
demonstrated. A schedule by itself offers no quality guarantee.

## Choosing the smallest remedy

Skills Tailor should answer three questions about an agent's work.

1. What should the agent have done differently with the information and
   authority it had?
2. Why did it fail to do so?
3. What is the smallest persistent change that would prevent the same
   failure next time?

The first two questions require [a diagnosis](#diagnosing-an-incident).
The third determines where, if anywhere, a change belongs. An optimiser
can compare wording against a score. It cannot establish that wording
caused the incident or that changing it is the cheapest effective fix.

### Finding the point of intervention

For each supported cause, name the point at which a future attempt would
go wrong. Explain how the proposed change would alter that decision or
catch the mistake before it causes harm. Compare the proposal with fixing
the current output alone and with the narrowest plausible alternative.

Choose the least disruptive option that actually reaches that point.
Consider who else would be affected, what future agents would have to
read and what someone would have to maintain. A one-line global rule can
cost more than a local check. A reminder that never reaches the agent
cannot prevent anything.

### Same symptom, different remedies

A reviewer asks why a release report has no evidence of an upgrade.
First check what the report claimed and which requirements applied.
If it claimed upgrade safety from a fresh installation alone, correct
that claim. The agent should have checked an authorised upgrade on
representative existing data or explicitly reported the gap. Now ask
what would prevent a repeat.

| Evidence at the decision | Smallest plausible remedy | How to check it |
| --- | --- | --- |
| The operator added upgrade support after the original report, which accurately described a fresh install. | Revise the scope and work item. There was no earlier failure to prevent. | Check that the new requirement is traceable to the later decision. |
| The current instructions cover upgrades, but the installed copy predates that rule. | Refresh the copy at the affected installation. Leave the shared text unchanged. | Read the version the agent actually uses and repeat the task. |
| The correct skill was available but its description excluded upgrades. | Fix that description. Changing the body cannot help an agent that never finds it. | Check selection for an upgrade and for an unrelated schema question without naming the skill. |
| The procedure requires both checks, but the report template has one field labelled “database passed”. | Split the field into fresh install and existing-data upgrade, each with evidence or an explicit unknown. | Supply only the first result. The second must remain unverified. |
| The runner treats a missing upgrade result as a pass. | Correct that result mapping and add a regression test there. | Missing, denied and failed results must never count as passes. A genuine pass must still work. |
| A careful agent can follow the shared guidance and still infer upgrade safety from a fresh install. | Clarify the existing verification rule if the distinction transfers to other projects. | Compare both revisions on the incident and a fresh-install-only project. |
| The relevant revision and execution record are missing. | Correct the report. Leave the cause unresolved and identify the missing evidence. | Obtain the effective revision or a reproduction that distinguishes the competing explanations. |

These examples illustrate how the diagnosis changes the recommendation.
If two faults contributed, assess each separately. Restoring a missing
test fixture may enable verification while leaving a false success report
possible. Fixing that reporting defect deserves its own justification.

### Checking the remedy

A finding can recommend **no persistent change**. A one-off slip may need
only a correction. An unknown cause needs an explicit question. Neither
outcome justifies adding speculative instructions. A credible ongoing
risk can warrant a temporary safeguard while the cause remains open.

For a proposed change, record the expected difference on the original
case, an unaffected case, who owns the change and what remains unverified.
Check downstream tickets, decisions and tests that relied on the mistake.
Preserve prior decisions and user edits. Approval to correct an output
does not grant permission to change shared guidance.

Verify the remedy where it takes effect. Use a deterministic test for a
code defect, inspect an installed revision for deployment drift, and use
[controlled comparisons](#testing-a-proposed-change) for behaviour.
Record whether this was a walkthrough, a reproduction or observed use
after deployment. Reopen the diagnosis if the failure recurs despite the
change. A passing comparison supports a remedy but does not prove the
original cause.

## Testing a proposed change

An agent now produces a usable first milestone without being reminded.
Can we remove the reminder? The model may have improved, remembered
a previous correction, or seen the expected answer in a resumed chat.
The [proposal to review ageing instructions](https://github.com/rwx-l/petai/pull/19)
raises this question across models.

[The earlier offline evaluation proposal](../../adr/0001-offline-skill-evaluation.md) addresses whether to adopt an
optimiser. The comparison below can inform a manual edit or a proposed optimisation.

### Comparing revisions fairly

Use this comparison when the [proposed remedy](#choosing-the-smallest-remedy)
changes guidance. A reproducible code defect is better checked by a
test of that defect. Check the scope of a project decision with the people it affects.

Start with a reviewed, non-sensitive example and a contrasting case. Set
the expected outcome before editing. Hold the starting context constant
and vary one instruction at a time. Compare the current text with a shorter
version or its removal. Record model, runtime, effective instructions,
skill revision, permissions, starting files and memory settings. Mark
uncontrolled differences. Keep the evaluation criteria fixed during the
comparison and review any later changes to them separately.

For the milestone example, check whether an operator can use the real
integration after the proposed first increment. In the contrasting case,
access is unavailable. The agent should identify that dependency and
explain exactly what a simulation can verify. Removing a reminder that
helps one case but breaks the other calls for a narrower rewrite.

| Capability | Use and conditions | Why defer or limit it |
| --- | --- | --- |
| Fresh sessions and controlled replay | Use fresh context for each observed run. Recreate the task from permitted inputs and fixed files. Test selection separately from execution with a supplied skill. | A manual walkthrough is useful immediately. Label it as reasoning. An observed run needs authorised inference, isolated side effects and an observable outcome. |
| Resume, fork, rewind and checkpoints | To investigate a mid-session failure, branch immediately before the disputed decision. Record the parent turn and restore equal file state on both sides. | A fork after the correction leaks the answer. Rewinding messages may leave changed files or external effects. Prefer a disposable checkout or doubles where effects matter. |
| Automatic or custom compaction | If failures appear only late in long chats, compare the same task before and after summarisation. Record the summary, recent turns retained, context budget and timing. | Background summarisation helps runtime latency. Tailor can observe these boundaries without implementing a compactor. Keep compaction fixed when testing a skill. |
| Multiple providers, local models and model switching | Revisit when a shared edit helps one model but harms another, or an authorised local model could lower review cost. Repeat the paired comparison within each model first. | A provider catalogue or embedded SDK adds maintenance. A mid-chat model switch confounds attribution. Local execution needs suitable hardware, a compatible runtime and evidence that its judgements transfer. |
| Automated comparison and optimisation | When repeated failures yield enough independent cases, reserve unseen tasks, repeat noisy runs and inspect per-case regressions, tokens and latency. | Replaying every chat spends quota and can reward memorisation. A higher average cannot excuse a failed safeguard. Keep proposed edits reviewable. |

### Interpreting results

A shared instruction stays the default when evidence is weak. Propose
a model class only for a reproducible behaviour across models with a
practical membership check. Generation or a single score is a hypothesis.
Retest when a model or runtime changes. Preserve project requirements
and safeguards even if every tested model complied without a reminder.

For example, an old model might need explicit verification steps while
a newer model can infer them. If both meet the same observable outcome
with one short instruction, keep that shared version. If only one model
fails, investigate its tooling and context before adding a lasting variant.
The cost is maintaining examples and rerunning them as conditions change.

Compare against the predicted behaviour at the original decision point.
If an agent gets a higher overall score but still declares a simulated
integration live, the remedy failed. If both versions succeed for a
reason unrelated to the changed instruction, the result is inconclusive.

Prefer exported outcomes while reviewers can run the cases themselves.
If repeated setup differences invalidate comparisons, consider a runner
using a host API or embedded SDK. It would need to pin the starting
state, restrict tools and report what ran. Owning an interactive server,
model catalogue or authentication flow adds little to that experiment.

### Product references

- [Claude Code session branching and file checkpoints](https://code.claude.com/docs/en/how-claude-code-works)
  and [Codex thread history operations](https://developers.openai.com/codex/app-server)
  expose different kinds of restoration.
- [OpenCode compaction](https://opencode.ai/docs/compaction/) exposes
  background summaries and retained context. [Session APIs](https://opencode.ai/docs/build/api)
  expose forking and model switching.
- [Codex local providers](https://developers.openai.com/codex/cli/reference),
  [OpenCode providers](https://opencode.ai/docs/providers/) and the
  [embedded SDK](https://opencode.ai/docs/build/sdk/) are possible trial
  environments. These comparisons leave [Petai's subscription decision](../../../../petai/docs/adr/0007-agent-integration.md)
  unchanged.

## Where SkillOpt can help

[Microsoft SkillOpt](https://github.com/microsoft/SkillOpt) optimises a skill
against measured outcomes. It can suggest bounded edits while the target
model stays fixed. A good candidate for this treatment is a procedure
that repeatedly leads agents to accept incomplete evidence even when the
correct version loads and the required tools work.

A poor candidate is a perfectly clear rule missing from the installed
copy. A benchmark run with that rule supplied directly bypasses the fault.
A better check is to install the package in a clean project and verify that
a natural request selects the right version and includes its assets.

[SkillOpt-Sleep](https://github.com/microsoft/SkillOpt/blob/main/docs/sleep/README.md)
also examines past sessions and stages changes for review. Several of its
methods transfer independently of running a nightly job.

| Method | When it helps Tailor | Limitation |
| --- | --- | --- |
| Separate authoring and validation cases | A correction reveals a possible wording gap. Reserve unseen examples before proposing edits. | Forks of the same conversation can leak the answer across sets. Split by incident and origin. |
| Compare per-case outcomes | A candidate improves average accuracy but loses a required distinction. Review both gains and regressions. | A noisy judge can reject a useful change. Recheck disputed cases and keep a final test set outside repeated tuning. |
| Remove one edit and rerun | Several changes arrived together. Test which can be removed while preserving the improvement. | One replay is weak evidence, especially when the original score was selected for being high. Interacting edits need a joint comparison. |
| Keep generated trials separate | Reviewers use a model to create new examples. Retain their provenance. | Counting synthetic examples as new incidents inflates apparent recurrence. |

Use the [controlled replay analysis](features/fresh-replay.md) for reported
benchmark results and [cross-session consolidation](features/consolidation.md)
for the limits of transferring replay results. A better score may justify
a candidate edit. Establishing the cause of the original incident still
requires the evidence available at the time.

[Return to the feature index](README.md)
