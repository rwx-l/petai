# ADR-0051: Extract a supported finding before suggesting edits

Status: Proposed

## Context

A user removes a simulator milestone. Did the agent ignore an existing
delivery requirement, or did the user make a new decision?

## Decision

**Use now.** Write a short finding by hand first. State the expected and
actual action, earliest divergence, evidence for competing causes,
uncertainty and smallest corrective option. A correction alone cannot supply
that explanation.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/memory) | Auto memory selects useful feedback and preferences. It can carry a conclusion forward without reproducing the disputed decision. |
| [Codex](https://developers.openai.com/codex/config-reference) | A per-thread extraction model can process a chat separately from later consolidation. The setting says nothing about causal accuracy. |
| [OpenCode](https://opencode.ai/docs/compaction/) | A continuity summary compresses prior work and can lose exact detail. It is a pointer to inspect the original source. |

## Consequences

A reviewer needs the original goal, timeline, relevant work product,
permissions and at least one observation that would change the diagnosis. A
transcript is optional if a dated decision and diff settle it.

If the requirement changed later, amend the plan only. Automate extraction
when manual review becomes a bottleneck and a reviewed sample can expose
missed cases and false accusations.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
