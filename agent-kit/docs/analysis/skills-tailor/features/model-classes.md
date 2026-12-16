# Model-specific instructions and ageing rules

**Potential future use** · Retire an obsolete reminder without weakening another model.

A capability-specific variant can spare stronger models an obsolete reminder, but multiplies the versions that maintainers must test. A shorter common rule avoids that cost when behaviour is equivalent.

## When it matters

A new generation appears to infer the need for a live check. Removing the
reminder saves context but could erase a distinction an older model still
needs.

Try a shared shorter instruction first. Introduce a variant only
if repeated comparable tasks show the same specific failure within a
recognisable group and a shared alternative causes material harm.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Petai #19 proposal](https://github.com/rwx-l/petai/pull/19) | Proposal | The project proposal asks how to detect ageing rules. It provides a reason to investigate, without a measured outcome. |
| [Claude Code](https://code.claude.com/docs/en/model-config) | Documentation | A configured model can change through fallback, undermining a static name-based assignment. |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | The effective model can change inside an existing session. |
| [Anthropic evaluation report](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) | Author report | Anthropic describes adding narrow evaluations and later testing more complex behaviours such as over-engineering. Individual outcomes expose regressions a general ranking can miss. |

[SkillOpt-Sleep](https://github.com/microsoft/SkillOpt/blob/main/docs/sleep/README.md) can remove one accepted edit at a time and replay the remaining document. A single replay after selecting a high-scoring candidate is vulnerable to selection bias and noise. It can nominate a deletion for further testing.

## What the review needs

Compare the original, a shorter version and removal on the incident and
unseen contrasts, repeated within each model. Record runtime, capability,
context, switch history, class membership rule and retest trigger.

## How to test the explanation

Compare full, shortened and absent wording on a live-capable case and a blocked case for each supported model. If the short version protects both outcomes everywhere, it dominates a split. Retest any split after provider changes.

If the difference follows permissions or context, fix that cause. Prefer the
shared version when evidence is weak. Preserve explicit project requirements
regardless of model performance. Revisit variants at model changes.

---

[Related analysis · Fresh sessions and controlled replay](fresh-replay.md) · [Review guide](../review-guide.md) · [All features](../README.md)
