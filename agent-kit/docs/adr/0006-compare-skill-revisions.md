# ADR-0006: Compare skill revisions from the same starting conditions

Status: Proposed

## Context

An agent now produces a usable first milestone without being reminded.
Can we remove the reminder? The model may have improved, remembered
a previous correction, or seen the expected answer in a resumed chat.
The [proposal to review ageing instructions](https://github.com/rwx-l/petai/pull/19)
raises this question across models.

[ADR-0001](0001-offline-skill-evaluation.md) addresses whether to adopt an
optimiser. This record addresses which comparisons can support an edit,
with or without one.

## Decision

Use this comparison when the [proposed remedy](0007-prevent-recurrence.md)
changes guidance. A reproducible code defect is better checked by a
test of that defect. A project decision needs confirmation of scope.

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

## Consequences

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
  environments. This proposal leaves [Petai's subscription decision](../../../petai/docs/adr/0007-agent-integration.md)
  unchanged.
