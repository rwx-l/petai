# Skills Tailor decisions

**What should the agent have done differently, why did it fail to do so,
and what is the smallest persistent change that prevents recurrence?**

Start with [0004 · Reconstruct the decision](0004-attribute-skill-behaviour.md)
and [0007 · Prevent recurrence](0007-prevent-recurrence.md). The outcome
of a review is an explanation and a justified remedy. A skill edit is
one possible remedy. When the cause is uncertain, say what evidence
would resolve it. When the requirement changed later, update the work
without inventing an earlier failure.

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

## Which features earn a place?

Use a capability when it changes the explanation, the choice of remedy
or the evidence that the remedy worked. The linked records describe
requirements, trade-offs and when to revisit each choice. “Now” means
useful during a manual review, regardless of implementation status.

| Question | Useful now | Worth adding when | Decision |
| --- | --- | --- | --- |
| What could the agent have known? | Original request, effective project instructions, ticket and ADR history, selected turns | A missing correction changes the conclusion. Read a structured export or page through older turns. | [0002 · History](0002-read-selected-history.md) |
| What evidence may we inspect? | Project and session selection, filtering and explicit scope | Sensitive material blocks review. Reproduce with synthetic inputs or inspect a permitted excerpt locally. | [0003 · Data use](0003-control-history-use.md) |
| Where did the behaviour diverge? | Actual skill revision, tool result, interruptions and context boundaries | Compaction, a retry or a permission denial could explain the difference. Capture the specific missing signal. | [0004 · Diagnosis](0004-attribute-skill-behaviour.md) |
| Which change would reach the failure? | Compare a local correction, project decision, installation, template, automated check and shared instruction | Multiple faults survive a single remedy. Justify each intervention separately. | [0007 · Prevention](0007-prevent-recurrence.md) |
| Does this recur independently? | Check shared history, contradictory examples and scope | Repeated manual reviews miss patterns. Consider a rebuildable index, extraction and consolidation with permission and quota controls. | [0005 · Recurrence](0005-review-before-consolidation.md) |
| Did a guidance change help? | Revisit the original case and one that should stay unchanged | A result depends on old context or a particular model. Compare isolated runs. | [0006 · Comparisons](0006-compare-skill-revisions.md) |
| Would automated wording changes help? | Keep SkillOpt optional. A better score cannot tell us why the original incident occurred. | Reusable wording is the demonstrated problem and enough independent cases exist to evaluate alternatives. | [0001 · Offline evaluation](0001-offline-skill-evaluation.md) |

## How the product comparison informs the decisions

- **Claude Code.** Project instructions and saved turns help reconstruct
  what the agent saw. Streaming, resume, branching, checkpoints and auto
  memory matter when they change what was visible or recoverable.
- **Codex.** Stored thread inspection, per-request events and independent
  memory controls help distinguish missing context from a missed step.
  Extraction and consolidation controls become useful at greater volume.
- **OpenCode.** Filtered exports and prompt hooks help minimise sensitive
  evidence. Compaction settings and model switching can explain different
  outcomes on apparently identical tasks.

The runtime owns recording, session management and execution. Tailor can
use evidence from those features without implementing a second runtime.
The [logging](https://github.com/rwx-l/petai/pull/20) and [project history](https://github.com/rwx-l/petai/pull/21)
proposals illustrate available signals and gaps. A review can also start
from a user correction and a repository diff alone.
