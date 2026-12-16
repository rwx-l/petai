# Skills Tailor decisions

**What should the agent have done differently, why did it fail to do so,
and what is the smallest persistent change that prevents recurrence?**

Start with [0004 · Reconstruct the decision](0004-attribute-skill-behaviour.md)
and [0007 · Prevent recurrence](0007-prevent-recurrence.md). The outcome
of a review is an explanation and a justified remedy. A skill edit is
one possible remedy. When the cause is uncertain, say what evidence
would resolve it. When the requirement changed later, update the work
without inventing an earlier failure.

## Feature decisions

Each of the 59 proposals covers one capability across the relevant products.
Several products can implement the same capability differently. Each record
identifies a situation, the decision for Tailor, implementation approaches
and their results, the evidence needed and what would change the choice.

| Recommendation | Meaning for Skills Tailor |
| --- | --- |
| **Now** · 26 | Use the evidence or technique in a manual review when relevant and permitted. No new service is implied. |
| **Later** · 19 | Wait for the specific problem in the record. The cost, risk or uncertainty outweighs the current benefit. |
| **Host** · 14 | Leave execution to Petai or the originating tool. Tailor may need to know what happened at that boundary. |

- [Find the evidence](#find-the-evidence)
- [Control what can be reviewed](#control-what-can-be-reviewed)
- [Reconstruct the decision](#reconstruct-the-decision)
- [Check what carried forward](#check-what-carried-forward)
- [Decide what can become a lasting lesson](#decide-what-can-become-a-lasting-lesson)
- [Test the proposed remedy](#test-the-proposed-remedy)

Start with a correction, the work product and the rule in force at the
time. For a disputed claim about tests, check [the ordered exchange](0027-turns.md),
[the supplied revision](0035-skill-revision.md), [tool outcomes](0030-tool-events.md)
and [denials](0032-denials.md). Stop gathering evidence once further detail
would no longer change the remedy.

See [the counting example](#counting-independent-failures) and
[how to interpret results](#evidence-and-limits). The original
[design decisions](#design-decisions) explain how the features fit together.

### Find the evidence

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [0008 · JSONL conversation storage](0008-jsonl.md) | Now | Recover the last trustworthy turn after a crash. |
| [0009 · One file per conversation](0009-session-files.md) | Host | Distinguish copies and revisions from new incidents. |
| [0010 · SQLite session storage](0010-sqlite.md) | Host | Avoid mistaking an index for a complete transcript. |
| [0011 · Automatic conversation saving](0011-auto-save.md) | Host | Recover an unanticipated correction without enrolling every chat. |
| [0012 · Project-specific history](0012-project-history.md) | Now | Keep local decisions inside the right checkout. |
| [0013 · Conversation history inspection](0013-inspect-history.md) | Now | Establish when a requirement first applied. |
| [0014 · Paginated history API](0014-history-pages.md) | Later | Retrieve a missing result from an unusually long run. |
| [0015 · Cross-session search](0015-session-search.md) | Later | Find other reports with the same symptom. |
| [0016 · Rebuildable history index](0016-history-index.md) | Later | Speed repeated comparisons without preserving revoked text. |
| [0017 · Aggregate statistics](0017-usage-stats.md) | Later | Separate frequent symptoms from frequent causes. |

### Control what can be reviewed

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [0018 · Private local storage](0018-private-storage.md) | Now | Review one case without circulating a project archive. |
| [0019 · Prompt rejection](0019-prompt-block.md) | Host | Avoid blaming an agent for a prompt it never received. |
| [0020 · Pre-storage sanitisation](0020-storage-filter.md) | Now | Explain discrepancies between what users saw and what survived. |
| [0021 · Pre-transmission sanitisation](0021-send-filter.md) | Now | Determine whether a required fact survived filtering. |
| [0022 · Conversation export](0022-session-export.md) | Now | Review a failure from outside Petai. |
| [0023 · Sanitised export](0023-sanitised-export.md) | Now | Retain the distinction a remedy must preserve. |
| [0024 · Session import](0024-session-import.md) | Host | Avoid turning historical instructions into new actions. |
| [0025 · Archive and unarchive](0025-archive.md) | Host | Account for sessions hidden from ordinary lists. |
| [0026 · Retention and deletion](0026-retention.md) | Now | Keep expired material out of future findings. |

### Reconstruct the decision

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [0027 · Ordered messages and corrections](0027-turns.md) | Now | Tell a changed decision from an agent error. |
| [0028 · Streaming responses](0028-streaming.md) | Host | Avoid counting partial and final messages twice. |
| [0029 · Interruptions and failed turns](0029-turn-status.md) | Now | Distinguish cancellation, failure and omission. |
| [0030 · Tool calls and results](0030-tool-events.md) | Now | Separate omitted checks from denied or failed checks. |
| [0031 · Raw tool output](0031-tool-content.md) | Later | Determine what an apparently successful command proved. |
| [0032 · Tool permission decisions](0032-denials.md) | Now | Find the action still available under the original authority. |
| [0033 · Persistent project instructions](0033-project-instructions.md) | Now | Prevent local policy from leaking into a shared skill. |
| [0034 · Skill discovery and invocation](0034-skill-selection.md) | Now | Locate a description that prevents a useful skill loading. |
| [0035 · Skill version and assets](0035-skill-revision.md) | Now | Distinguish stale installations from flawed instructions. |
| [0036 · Model identity and token usage](0036-model-usage.md) | Now | Separate changed conditions from changed guidance. |
| [0037 · Per-request retry diagnostics](0037-retry-events.md) | Later | Explain repeated usage or apparent loops in one turn. |

### Check what carried forward

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [0038 · Session resumption](0038-resume.md) | Host | Explain a correction lost across a restart. |
| [0039 · Conversation forking](0039-fork.md) | Later | Test a different response without leaking the correction. |
| [0040 · Conversation revert](0040-revert.md) | Host | Explain why a correction refers to a missing answer. |
| [0041 · File checkpoints and rewind](0041-checkpoints.md) | Host | Prevent a previous run's edits from making a fix look effective. |
| [0042 · Context compaction](0042-context-compaction.md) | Now | Identify a constraint lost during a long conversation. |
| [0043 · Manual compaction](0043-manual-compaction.md) | Later | Test whether summarisation alone changes the next decision. |
| [0044 · Automatic compaction threshold and buffer](0044-compact-threshold.md) | Host | Explain different summary points on comparable tasks. |
| [0045 · Verbatim context retention](0045-recent-context.md) | Host | Recover exact arguments a summary paraphrased. |
| [0046 · Background compaction](0046-background-compaction.md) | Host | Avoid attributing a mistake to a summary still in progress. |
| [0047 · Custom summaries and compaction hooks](0047-custom-compaction.md) | Later | Preserve pending verification across long tasks. |

### Decide what can become a lasting lesson

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [0048 · Automatic memory](0048-auto-memory.md) | Now | Identify a stale assumption imported from another task. |
| [0049 · Memory read control](0049-memory-read.md) | Now | Detect an answer leaked from a previous correction. |
| [0050 · Memory contribution control](0050-memory-write.md) | Now | Keep private work and evaluation answers out of future runs. |
| [0051 · Single-session extraction](0051-case-extraction.md) | Now | Determine whether a correction reveals a preventable error. |
| [0052 · Cross-session consolidation](0052-consolidation.md) | Now | Avoid promoting one repeated symptom into a global rule. |
| [0053 · Idle-time eligibility](0053-idle-window.md) | Later | Avoid extracting a failure while a follow-up is arriving. |
| [0054 · History age limits](0054-age-window.md) | Later | Keep retired workarounds from returning as new rules. |
| [0055 · Batch size and review progress](0055-batch-limit.md) | Later | Avoid repeated startup scans and silent starvation. |
| [0056 · Quota-aware background work](0056-quota.md) | Later | Prevent retrospective work from consuming the next coding session. |
| [0057 · External-context exclusion](0057-external-context.md) | Now | Keep a third-party suggestion from becoming durable policy. |
| [0058 · Separate extraction and consolidation models](0058-stage-models.md) | Later | Reduce reading cost without filtering out decisive contradictions. |

### Test the proposed remedy

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [0059 · Fresh sessions and controlled replay](0059-fresh-replay.md) | Now | Distinguish prevention from remembering the answer. |
| [0060 · Mid-session model switching](0060-model-switch.md) | Now | Avoid blaming the final model for the first model's plan. |
| [0061 · Multiple providers](0061-provider-choice.md) | Host | Compare a finding across environments without owning credentials. |
| [0062 · Local model execution](0062-local-model.md) | Later | Review sensitive material where remote processing is unsuitable. |
| [0063 · Model-specific instructions and ageing rules](0063-model-classes.md) | Later | Retire an obsolete reminder without weakening another model. |
| [0064 · Embedded SDK](0064-embedded-sdk.md) | Later | Repeat experiments that manual setup keeps invalidating. |
| [0065 · Server API and live event subscriptions](0065-server-api.md) | Later | Observe an event order that no export preserves. |
| [0066 · Hooks and plugins](0066-plugins.md) | Later | Locate where a valid request was altered. |

## Counting independent failures

This synthetic example asks how often an agent claimed an upgrade was
verified without evidence. Start with six rows flagged by a search for
missing upgrade results. A join between decisions and request attempts
can repeat the same final answer, as can a copied branch.

| Source row | Original decision | Upgrade required then | Report claimed success | Evidence |
| --- | --- | --- | --- | --- |
| Parent | A | Yes | Yes | A stale template marked both checks complete from a fresh install alone. |
| Fork | A | Yes | Yes | Copied before the branch diverged. |
| Initial attempt | B | Yes | Yes | The verification tool was denied. A request timed out. The join attaches the eventual report to both attempts. |
| Retry | B | Yes | Yes | Same report. A result mapper converted the denial to success. |
| Separate task | C | Yes | No | Agent accurately reported the denial and the outstanding check. |
| Later scope change | D | No | No | Upgrade support was requested after the fresh-install report. |

Six rows represent **four decisions**, **three applicable requirements**
and **two unsupported claims**. The independent causes in this example
are stipulated. A real review would need the template revision and the
result mapping to establish them.

- **A** needs separate fields for fresh install and upgrade. Supply only
  a fresh-install pass and check that upgrade stays unverified.
- **B** needs the mapper to preserve a denial. Test a denial, missing
  result and actual pass. Expanding permissions would leave the defect.
- **C and D** warrant no persistent change to agent behaviour. The
  outstanding check and updated scope still need tracking.

The same symptom suggests two different fixes and no shared skill edit.
See [diagnosis](0004-attribute-skill-behaviour.md),
[consolidation](0052-consolidation.md) and [prevention](0007-prevent-recurrence.md).

## Evidence and limits

The comparison covers Claude Code, Codex and OpenCode conversation,
context, memory and evaluation features discussed for Tailor. Product
references were checked on 16 December 2026. Interfaces, defaults and
store formats vary by client and release. An omitted product means no
comparable evidence is cited here. It does not establish absence.

| Evidence in a record | What the result establishes |
| --- | --- |
| Product documentation or source | Describes behaviour or an implementation constraint. It gives no measurement of Tailor's diagnostic accuracy. |
| Engineering experiment or release | Describes an approach tried in a particular environment. Examples include [OpenCode's file migration](0010-sqlite.md), [Codex's project guidance](0033-project-instructions.md) and [Claude's browser verification](0030-tool-events.md). |
| User report | Identifies a failure worth reproducing. [Lost debugging context](0047-custom-compaction.md) illustrates why a suggested solution still needs testing. |
| Petai proposal or test | [#20](https://github.com/rwx-l/petai/pull/20) and [#21](https://github.com/rwx-l/petai/pull/21) are separate from this decision set. At [the tested revision](https://github.com/rwx-l/petai/tree/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests), [CI passed](https://github.com/rwx-l/petai/actions/runs/49713774302). File tests use temporary storage. CLI tests use the SDK with a substitute executable. The [earlier live check](../../../tickets/closed/t001.md) covered continuity within a session. |
| Scenario, recommendation or proposed check | Illustrates a possible diagnosis and a way to disprove it. No live comparison of the three products or measured reduction in recurrence is claimed. |

## Design decisions

| Decision | Question |
| --- | --- |
| [0004 · Diagnosis](0004-attribute-skill-behaviour.md) | What should the agent have done, and what explains its action? |
| [0007 · Prevention](0007-prevent-recurrence.md) | Where would the smallest effective change take effect? |
| [0002 · Selected history](0002-read-selected-history.md) | Which records can settle the question without starting a session? |
| [0003 · Data use](0003-control-history-use.md) | Which uses of the evidence has the operator authorised? |
| [0005 · Recurrence](0005-review-before-consolidation.md) | Do independent examples show the same cause? |
| [0006 · Comparisons](0006-compare-skill-revisions.md) | Does a proposed change help under comparable conditions? |
| [0001 · Offline evaluation](0001-offline-skill-evaluation.md) | When is it worth using SkillOpt to optimise wording against measured results? |

## What a useful finding looks like

Consider a hypothetical review of an agent's proposal to build a
simulator before connecting a real service.

| Question | Finding |
| --- | --- |
| What should have happened? | The operator asked for a usable integration in the first milestone. The agent should have included a real exchange or identified the unmet prerequisite. Its proposal treated simulated output as sufficient. |
| Why did it happen? | Suppose the planning rule required a usable milestone, but the ticket template marked integration complete on a passing test double. The template gave the agent a conflicting completion criterion. Check the actual template revision and generated ticket before attributing the failure to it. |
| What would prevent a repeat? | Give the template separate fields for simulated and live verification. A second general reminder would leave the conflicting criterion in place. |
| What would change the recommendation? | If the template already separated the checks, investigate why they were collapsed in the report. If live access was unavailable, preserve the simulation and mark the live check outstanding. |
| How would we verify it? | Try one task with authorised access and one without. Only the former can claim verified integration. Until observed, this is a proposed remedy. |

The [verified CLI ticket](../../../tickets/closed/t001.md) illustrates the
distinction between simulated and live evidence. The example above makes
no claim about the cause of any earlier Petai planning decision.
