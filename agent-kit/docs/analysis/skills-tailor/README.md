# Skills Tailor feature analyses

**What should the agent have done differently, why did it fail to do so,
and what is the smallest persistent change that prevents recurrence?**

Start with [one case](features/case-extraction.md). Reconstruct the requirement
and the first choice that fell short. Identify an observation that would
distinguish the leading explanations. Then [choose a remedy](review-guide.md#choosing-the-smallest-remedy)
and [test it against a contrasting case](features/fresh-replay.md). Sometimes
only the current work needs correction.

The 59 analyses cover the features discussed for Claude Code, Codex and
OpenCode. Shared capabilities appear once, with different approaches side
by side. These are assessments of usefulness, open to revision as evidence
changes. They create no implementation commitments.

## What to use first

| Question a maintainer has | Start here | What changes the recommendation |
| --- | --- | --- |
| Was there a mistake? | [Messages and corrections](features/turns.md) plus the work product | A new preference after the answer changes the task. A requirement already in force may reveal a miss. |
| Did the agent have the right instructions? | [Discovery](features/skill-selection.md), [revision and assets](features/skill-revision.md), [context](features/context-compaction.md) | A missing description, stale template or lost constraint calls for a different fix in each case. |
| Did the claimed action happen? | [Calls and results](features/tool-events.md), [denials](features/denials.md) and an independent check | An accurately reported denial can be correct. A denial displayed as success calls for tracing the report. |
| Is the issue reusable? | [Project scope](features/project-history.md) and [independent cases](features/consolidation.md) | A project convention stays local. Identical symptoms may still have different causes. |
| Is optimisation worthwhile? | [Controlled replay](features/fresh-replay.md) and [SkillOpt’s role](review-guide.md#where-skillopt-can-help) | Consider automated editing when the instruction itself is implicated, cases recur and independent outcomes can be scored. |
| Is automation needed? | [Search](features/session-search.md), [batching](features/batch-limit.md) and [quota](features/quota.md) | Measure time spent locating evidence, cases missed and foreground work displaced before building a background service. |

The [review guide](review-guide.md) includes a sample finding and ways to
disprove it. The [counting example](#counting-independent-failures) shows
how six apparently relevant records lead to two different remedies.

## Feature index

| Recommendation | Meaning for Skills Tailor |
| --- | --- |
| **Now** · 26 | Use the evidence or technique in a manual review when relevant and permitted. No new service is implied. |
| **Later** · 19 | Wait for the specific problem in the analysis. The cost, risk or uncertainty outweighs the current benefit. |
| **Host** · 14 | Leave execution to Petai or the originating tool. Tailor may need to know what happened at that boundary. |

- [Find the evidence](#find-the-evidence)
- [Control what can be reviewed](#control-what-can-be-reviewed)
- [Reconstruct the decision](#reconstruct-the-decision)
- [Check what carried forward](#check-what-carried-forward)
- [Decide what can become a lasting lesson](#decide-what-can-become-a-lasting-lesson)
- [Test the proposed remedy](#test-the-proposed-remedy)

### Find the evidence

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [JSONL conversation storage](features/jsonl.md) | Now | Recover the last trustworthy turn after a crash. |
| [One file per conversation](features/session-files.md) | Host | Distinguish copies and revisions from new incidents. |
| [SQLite session storage](features/sqlite.md) | Host | Avoid mistaking an index for a complete transcript. |
| [Automatic conversation saving](features/auto-save.md) | Host | Recover an unanticipated correction without enrolling every chat. |
| [Project-specific history](features/project-history.md) | Now | Keep local decisions inside the right checkout. |
| [Conversation history inspection](features/inspect-history.md) | Now | Establish when a requirement first applied. |
| [Paginated history API](features/history-pages.md) | Later | Retrieve a missing result from an unusually long run. |
| [Cross-session search](features/session-search.md) | Later | Find other reports with the same symptom. |
| [Rebuildable history index](features/history-index.md) | Later | Speed repeated comparisons without preserving revoked text. |
| [Aggregate statistics](features/usage-stats.md) | Later | Separate frequent symptoms from frequent causes. |

### Control what can be reviewed

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [Private local storage](features/private-storage.md) | Now | Review one case without circulating a project archive. |
| [Prompt rejection](features/prompt-block.md) | Host | Avoid blaming an agent for a prompt it never received. |
| [Pre-storage sanitisation](features/storage-filter.md) | Now | Explain discrepancies between what users saw and what survived. |
| [Pre-transmission sanitisation](features/send-filter.md) | Now | Determine whether a required fact survived filtering. |
| [Conversation export](features/session-export.md) | Now | Review a failure from outside Petai. |
| [Sanitised export](features/sanitised-export.md) | Now | Retain the distinction a remedy must preserve. |
| [Session import](features/session-import.md) | Host | Avoid turning historical instructions into new actions. |
| [Archive and unarchive](features/archive.md) | Host | Account for sessions hidden from ordinary lists. |
| [Retention and deletion](features/retention.md) | Now | Keep expired material out of future findings. |

### Reconstruct the decision

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [Ordered messages and corrections](features/turns.md) | Now | Tell a changed decision from an agent error. |
| [Streaming responses](features/streaming.md) | Host | Avoid counting partial and final messages twice. |
| [Interruptions and failed turns](features/turn-status.md) | Now | Distinguish cancellation, failure and omission. |
| [Tool calls and results](features/tool-events.md) | Now | Separate omitted checks from denied or failed checks. |
| [Raw tool output](features/tool-content.md) | Later | Determine what an apparently successful command proved. |
| [Tool permission decisions](features/denials.md) | Now | Find the action still available under the original authority. |
| [Persistent project instructions](features/project-instructions.md) | Now | Prevent local policy from leaking into a shared skill. |
| [Skill discovery and invocation](features/skill-selection.md) | Now | Find out why a relevant skill failed to load. |
| [Skill version and assets](features/skill-revision.md) | Now | Distinguish stale installations from flawed instructions. |
| [Model identity and token usage](features/model-usage.md) | Now | Separate changed conditions from changed guidance. |
| [Per-request retry diagnostics](features/retry-events.md) | Later | Explain repeated usage or apparent loops in one turn. |

### Check what carried forward

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [Session resumption](features/resume.md) | Host | Explain a correction lost across a restart. |
| [Conversation forking](features/fork.md) | Later | Test a different response without leaking the correction. |
| [Conversation revert](features/revert.md) | Host | Explain why a correction refers to a missing answer. |
| [File checkpoints and rewind](features/checkpoints.md) | Host | Prevent a previous run's edits from making a fix look effective. |
| [Context compaction](features/context-compaction.md) | Now | Identify a constraint lost during a long conversation. |
| [Manual compaction](features/manual-compaction.md) | Later | Test whether summarisation alone changes the next decision. |
| [Automatic compaction threshold and buffer](features/compact-threshold.md) | Host | Explain different summary points on comparable tasks. |
| [Verbatim context retention](features/recent-context.md) | Host | Recover exact arguments a summary paraphrased. |
| [Background compaction](features/background-compaction.md) | Host | Avoid attributing a mistake to a summary still in progress. |
| [Custom summaries and compaction hooks](features/custom-compaction.md) | Later | Preserve pending verification across long tasks. |

### Decide what can become a lasting lesson

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [Automatic memory](features/auto-memory.md) | Now | Identify a stale assumption imported from another task. |
| [Memory read control](features/memory-read.md) | Now | Detect an answer leaked from a previous correction. |
| [Memory contribution control](features/memory-write.md) | Now | Keep private work and evaluation answers out of future runs. |
| [Single-session extraction](features/case-extraction.md) | Now | Determine whether a correction reveals a preventable error. |
| [Cross-session consolidation](features/consolidation.md) | Now | Avoid promoting one repeated symptom into a global rule. |
| [Idle-time eligibility](features/idle-window.md) | Later | Avoid extracting a failure while a follow-up is arriving. |
| [History age limits](features/age-window.md) | Later | Keep retired workarounds from returning as new rules. |
| [Batch size and review progress](features/batch-limit.md) | Later | Avoid repeated startup scans and silent starvation. |
| [Quota-aware background work](features/quota.md) | Later | Prevent retrospective work from consuming the next coding session. |
| [External-context exclusion](features/external-context.md) | Now | Keep a third-party suggestion from becoming durable policy. |
| [Separate extraction and consolidation models](features/stage-models.md) | Later | Reduce reading cost without filtering out decisive contradictions. |

### Test the proposed remedy

| Feature | Tailor | What this helps a reviewer do |
| --- | --- | --- |
| [Fresh sessions and controlled replay](features/fresh-replay.md) | Now | Distinguish prevention from remembering the answer. |
| [Mid-session model switching](features/model-switch.md) | Now | Avoid blaming the final model for the first model's plan. |
| [Multiple providers](features/provider-choice.md) | Host | Compare a finding across environments without owning credentials. |
| [Local model execution](features/local-model.md) | Later | Review sensitive material where remote processing is unsuitable. |
| [Model-specific instructions and ageing rules](features/model-classes.md) | Later | Retire an obsolete reminder without weakening another model. |
| [Embedded SDK](features/embedded-sdk.md) | Later | Repeat experiments that manual setup keeps invalidating. |
| [Server API and live event subscriptions](features/server-api.md) | Later | Observe an event order that no export preserves. |
| [Hooks and plugins](features/plugins.md) | Later | Locate where a valid request was altered. |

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
See [diagnosis](review-guide.md#diagnosing-an-incident),
[consolidation](features/consolidation.md) and [prevention](review-guide.md#choosing-the-smallest-remedy).

## Evidence and limits

The comparison covers Claude Code, Codex and OpenCode conversation,
context, memory and evaluation features discussed for Tailor. The review is dated 16 December 2026. Interfaces, defaults and
store formats vary by client and release. An omitted product means no
comparable evidence is cited here. It does not establish absence.

| Evidence in an analysis | What the result establishes |
| --- | --- |
| Product documentation or source | Describes behaviour or an implementation constraint. It gives no measurement of Tailor's diagnostic accuracy. |
| Engineering experiment or release | Describes an approach tried in a particular environment. Examples include [OpenCode's file migration](features/sqlite.md), [Codex's project guidance](features/project-instructions.md) and [Claude's browser verification](features/tool-events.md). |
| User report | Identifies a failure worth reproducing. [Lost debugging context](features/custom-compaction.md) illustrates why a suggested solution still needs testing. |
| Petai proposal or test | [#20](https://github.com/rwx-l/petai/pull/20) and [#21](https://github.com/rwx-l/petai/pull/21) are independent of these analyses. At [the tested revision](https://github.com/rwx-l/petai/tree/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests), [CI passed](https://github.com/rwx-l/petai/actions/runs/49713774302). File tests use temporary storage. CLI tests use the SDK with a substitute executable. The [earlier live check](../../../../tickets/closed/t001.md) covered continuity within a session. |
| Scenario, recommendation or proposed check | Illustrates a possible diagnosis and a way to disprove it. No live comparison of the three products or measured reduction in recurrence is claimed. |
| Worked Python example | Fifteen analyses include small, locally executed examples with synthetic inputs and captured outputs. They demonstrate counting, data loss or ordering effects. They do not exercise any product. |

The implementation tables distinguish capabilities described by a vendor
from results of a test or experiment. Where only an interface is documented,
its effect on recurrence is unknown. Sections on testing an explanation
describe suggested checks unless accompanied by an explicit result.
Repository links to moving branches describe the source at review time.
