# Verbatim context retention

**Host responsibility** · Recover exact arguments a summary paraphrased.

An exact recent window protects strings such as versions and file names. A larger window costs context on every long task. A single durable version field may protect the same fact more reliably.

## When it matters

The agent changed a version number that appeared in a recent correction. The
summary paraphrased it as “current release”.

Compare the retained verbatim range to the summary.
An exact correction in the active tail makes summary loss alone an incomplete
explanation.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/compaction/) | Documentation | The documented default retains roughly 15,000 recent tokens alongside the summary. A larger tail leaves less space for new work. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | Resume after compaction includes unsummarised messages and material that followed the summary. |
| [Anthropic field report](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Author report | Anthropic described preserving recently accessed files with compressed history and warned that aggressive compression loses detail. |

## What the review needs

Require message boundaries, effective tail settings where available, any
reloaded files and an exact comparison of the disputed value.

## How to test the explanation

Move an exact version pin to either side of the retained boundary while keeping the summary generic. If failure follows the boundary, test storing the pin in the task artifact before paying for a larger window.

Prefer a durable version pin when the value must remain exact. Consider a
larger retained range only if recent details repeatedly fall just outside it
and extra context cost is acceptable.

---

[Related analysis · Context compaction](context-compaction.md) · [Review guide](../review-guide.md) · [All features](../README.md)
