# Single-session extraction

**Useful now** · Determine whether a correction reveals a preventable error.

A short case finding turns feedback into a testable explanation. Directly turning every correction into a rule is cheaper but confuses changed requirements with failure. A human can inspect a dated diff before paying for extraction.

## When it matters

A user removes a simulator milestone. Did the agent ignore an existing
delivery requirement, or did the user make a new decision?

Write a short finding by hand first. State the expected and
actual action, earliest divergence, evidence for competing causes,
uncertainty and smallest corrective option. A correction alone cannot supply
that explanation.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/memory) | Documentation | Auto memory selects useful feedback and preferences. It can carry a conclusion forward without reproducing the disputed decision. |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | A per-thread extraction model can process a chat separately from later consolidation. The setting says nothing about causal accuracy. |
| [OpenCode](https://opencode.ai/docs/compaction/) | Documentation | A continuity summary compresses prior work and can lose exact detail. It is a pointer to inspect the original source. |

[SkillOpt-Sleep](https://github.com/microsoft/SkillOpt/blob/main/docs/sleep/README.md) marks its own Codex runs so the collector can exclude generated examples. The same principle keeps a reviewer’s proposed fix from later appearing as independent user feedback.

## What the review needs

A reviewer needs the original goal, timeline, relevant work product,
permissions and at least one observation that would change the diagnosis. A
transcript is optional if a dated decision and diff settle it.

## How to test the explanation

Put the usable-first-milestone requirement before the plan in one case and after it in another. Only the first supports a prior miss. In that case compare the loaded template and permission record before choosing a skill edit. A successful workaround deserves the same scrutiny.

If the requirement changed later, amend the plan only. Automate extraction
when manual review becomes a bottleneck and a reviewed sample can expose
missed cases and false accusations.

---

[Related analysis · Ordered messages and corrections](turns.md) · [Review guide](../review-guide.md) · [All features](../README.md)
