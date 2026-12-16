# ADR-0057: Separate user intent from retrieved instructions

Status: Proposed

## Context

A tool returns a template instructing maintainers to skip local verification.
The agent follows it. An automatic learner might save that as the team's
preference.

## Decision

**Use now.** Label origins now. Exclude mixed-origin material from unattended
learning if authority cannot be resolved. Inspect a permitted case manually
when the external input may explain the failure.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | An optional control excludes threads using external context such as web search, tool search or MCP from memory generation. This trades coverage for simpler filtering. |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Tool results and user messages appear in history. Their separate roles allow more targeted review when preserved. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | User admission and subsequent tool-driven context use different hooks. Screening the initial prompt alone cannot establish later provenance. |

## Consequences

Require role, origin, tool references and independent confirmation of any
supposed policy. External text remains evidence even when it has no
authority.

If the tool template contradicts the approved project rule, correct the
template or its interpretation. A blanket exclusion may hide the very
incident the reviewer needs to understand.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
