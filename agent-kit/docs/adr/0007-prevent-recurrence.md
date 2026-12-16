# ADR-0007: Choose the smallest change that prevents recurrence

Status: Proposed

## Context

Skills Tailor should answer three questions about an agent's work.

1. What should the agent have done differently with the information and
   authority it had?
2. Why did it fail to do so?
3. What is the smallest persistent change that would prevent the same
   failure next time?

The first two questions require [a diagnosis](0004-attribute-skill-behaviour.md).
The third determines where, if anywhere, a change belongs. An optimiser
can compare wording against a score. It cannot establish that wording
caused the incident or that changing it is the cheapest effective fix.

## Decision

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

## Consequences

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
[controlled comparisons](0006-compare-skill-revisions.md) for behaviour.
Record whether this was a walkthrough, a reproduction or observed use
after deployment. Reopen the diagnosis if the failure recurs despite the
change. A passing comparison supports a remedy but does not prove the
original cause.
