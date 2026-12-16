# Skills Tailor decisions

Skills Tailor helps Agent Kit maintainers decide whether a change to
reusable guidance would improve future work. **Start with one selected
correction and one contrasting case.** A reviewer should be able to
explain the recommendation, the evidence behind it and what would
change their mind without running an optimiser.

Check the status in each record. “Now” means useful for a manual review
today. It does not imply shipped functionality or approval to process
private conversations. “Later” names a reason to revisit the choice.
“Runtime” means the host owns the capability and Tailor may use its evidence.

## Choose the decision by the question

| Maintainer's question | Decision | Now | Later or elsewhere |
| --- | --- | --- | --- |
| Do installed skills need an optimiser? | [0001 · Offline evaluation](0001-offline-skill-evaluation.md) | Try the reported and contrasting cases. | Trial SkillOpt only when manual comparisons become a bottleneck. |
| How do I inspect yesterday's correction? | [0002 · History access](0002-read-selected-history.md) | Read a selected transcript or excerpt with its project and turn boundaries. | Add paginated readers or an index for recurring searches. |
| Can I use a saved client session? | [0003 · Consent and filtering](0003-control-history-use.md) | Establish permitted scope and destination. Prefer synthetic examples. | Consider revocable standing permission if selection becomes costly. |
| Was a skill responsible? | [0004 · Attribution](0004-attribute-skill-behaviour.md) | Check revisions, instructions, outcome and missing evidence. | Add telemetry only when it resolves a disputed cause. |
| Is this local knowledge or a reusable lesson? | [0005 · Consolidation](0005-review-before-consolidation.md) | Classify one case and compare independent evidence where available. | Automate selection and consolidation when the backlog warrants the cost. |
| Can we shorten or retire a rule? | [0006 · Controlled comparisons](0006-compare-skill-revisions.md) | Change one instruction and check both cases. | Repeat across models or long sessions when behaviour differs. |

## Find a capability from the product comparison

| Product example | Useful now | Later | Runtime responsibility |
| --- | --- | --- | --- |
| Claude Code | Project history, JSONL transcripts, project instructions, corrections and tool outcomes | Compare branches or checkpoints when an error depends on prior state | Automatic saving, streaming, resume and auto memory |
| Codex | Inspect turns without resuming. Separate memory use from contribution. Distinguish request attempts from outcomes. | Paginated reads, extraction and consolidation models, idle and quota controls, local models | Thread lifecycle, archive, revert and execution |
| OpenCode | Reviewed JSON exports, project scope and filtering at input and model boundaries | A rebuildable SQLite index in Tailor, provider comparisons, controlled compaction experiments | Database ownership, import into live sessions, provider switching, plugin and server hosting |

Product examples illustrate design choices. The individual records link
to upstream documentation. A capability can be useful to the operator
even when implementing it inside Tailor would yield no additional evidence.

## Worked example

An agent puts a simulator ahead of a usable integration. The operator
asks for real chat first. Inspect the original request and the correction.
If the requirement first appeared in the correction, record a decision
change. If it was already explicit, check the skill revision supplied at
the time. If a clear rule was ignored, investigate execution. If a careful
reader could still count simulation as a working integration, propose a
clarification and test the case where real access is unavailable.

The [verified CLI ticket](../../../tickets/closed/t001.md) supplies an
example of an observable outcome. The [logging](https://github.com/rwx-l/petai/pull/20)
and [project history](https://github.com/rwx-l/petai/pull/21) proposals
illustrate possible evidence sources. None is a prerequisite for reviewing
a user-supplied example.
