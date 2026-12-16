# Separate extraction and consolidation models

**Potential future use** · Reduce reading cost without filtering out decisive contradictions.

A cheaper first pass can reduce reading costs but also hide decisive evidence from a more capable second pass. A single reviewer preserves access to the whole case. The trade-off depends on which errors survive extraction.

## When it matters

A low-cost reviewer skips uncommon denials. A stronger model sees only the
extracted findings and concludes that instructions are weak.

Start with a single reviewer who can inspect the original
evidence. Split the stages only when reading volume is expensive and reviewed
examples can expose losses between them.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | Independent extraction and consolidation model overrides allow different models at the two stages. Configurability supplies no comparative accuracy result. |
| [OpenCode](https://opencode.ai/docs/compaction/) | Documentation | A different model can summarise a session. If it cannot be resolved the session model is used. A requested split may differ from the observed one. |

[Codex](https://developers.openai.com/codex/config-reference) exposes `memories.extract_model` and `memories.consolidation_model` independently. That makes a two-model comparison feasible. Neither setting measures what information is lost between stages.

## What the review needs

Require an authorised route for each model, actual model IDs, a labelled
sample with rare cases and contradictions, and access to permitted supporting
evidence. Compare missed causes, invented findings, scope errors and
consumption.

## How to test the explanation

Seed a labelled set with rare denials, late decisions and one decisive counterexample. Compare one reviewer, a split pair and a split pair with source access. Measure missed causes and false generalisations alongside cost per supported finding.

If the first stage drops the denial, a stronger second stage cannot retrieve
it from an incomplete finding alone. Escalate uncertain cases with evidence
or retain one reviewer.

---

[Related analysis · Cross-session consolidation](consolidation.md) · [Review guide](../review-guide.md) · [All features](../README.md)
