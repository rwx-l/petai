# ADR-0045: Check which recent messages survived summarisation

Status: Proposed

## Context

The agent changed a version number that appeared in a recent correction. The
summary paraphrased it as “current release”.

## Decision

**Leave with the host.** Compare the retained verbatim range to the summary.
An exact correction in the active tail makes summary loss alone an incomplete
explanation.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/compaction/) | The documented default retains roughly 15,000 recent tokens alongside the summary. A larger tail leaves less space for new work. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Resume after compaction includes unsummarised messages and material that followed the summary. |
| [Anthropic field report](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Anthropic described preserving recently accessed files with compressed history and warned that aggressive compression loses detail. |

## Consequences

Require message boundaries, effective tail settings where available, any
reloaded files and an exact comparison of the disputed value.

Prefer a durable version pin when the value must remain exact. Consider a
larger retained range only if recent details repeatedly fall just outside it
and extra context cost is acceptable.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
