# ADR-0063: Require recurring behavioural evidence for a model class

Status: Proposed

## Context

A new generation appears to infer the need for a live check. Removing the
reminder saves context but could erase a distinction an older model still
needs.

## Decision

**Defer.** Try a shared shorter instruction first. Introduce a variant only
if repeated comparable tasks show the same specific failure within a
recognisable group and a shared alternative causes material harm.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Petai #19 proposal](https://github.com/rwx-l/petai/pull/19) | The project proposal asks how to detect ageing rules. It provides a reason to investigate, without a measured outcome. |
| [Claude Code](https://code.claude.com/docs/en/model-config) | A configured model can change through fallback, undermining a static name-based assignment. |
| [OpenCode](https://opencode.ai/docs/build/api) | The effective model can change inside an existing session. |
| [Anthropic evaluation report](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) | Anthropic describes adding narrow evaluations and later testing more complex behaviours such as over-engineering. Individual outcomes expose regressions a general ranking can miss. |

## Consequences

Compare the original, a shorter version and removal on the incident and
unseen contrasts, repeated within each model. Record runtime, capability,
context, switch history, class membership rule and retest trigger.

If the difference follows permissions or context, fix that cause. Prefer the
shared version when evidence is weak. Preserve explicit project requirements
regardless of model performance. Revisit variants at model changes.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
