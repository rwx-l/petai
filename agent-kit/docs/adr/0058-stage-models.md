# ADR-0058: Split review models only after measuring missed evidence

Status: Proposed

## Context

A low-cost reviewer skips uncommon denials. A stronger model sees only the
extracted findings and concludes that instructions are weak.

## Decision

**Defer.** Start with a single reviewer who can inspect the original
evidence. Split the stages only when reading volume is expensive and reviewed
examples can expose losses between them.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | Independent extraction and consolidation model overrides allow different models at the two stages. Configurability supplies no comparative accuracy result. |
| [OpenCode](https://opencode.ai/docs/compaction/) | A different model can summarise a session. If it cannot be resolved the session model is used. A requested split may differ from the observed one. |

## Consequences

Require an authorised route for each model, actual model IDs, a labelled
sample with rare cases and contradictions, and access to permitted supporting
evidence. Compare missed causes, invented findings, scope errors and
consumption.

If the first stage drops the denial, a stronger second stage cannot retrieve
it from an incomplete finding alone. Escalate uncertain cases with evidence
or retain one reviewer.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
