# External-context exclusion

**Useful now** · Keep a third-party suggestion from becoming durable policy.

External context may explain a mistake without being a legitimate source of policy. Excluding a whole session is simple and conservative. Reviewing labelled passages preserves a useful failure case when roles remain clear.

## When it matters

A tool returns a template instructing maintainers to skip local verification.
The agent follows it. An automatic learner might save that as the team's
preference.

Label origins now. Exclude mixed-origin material from unattended
learning if authority cannot be resolved. Inspect a permitted case manually
when the external input may explain the failure.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | An optional control excludes threads using external context such as web search, tool search or MCP from memory generation. This trades coverage for simpler filtering. |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Documentation | Tool results and user messages appear in history. Their separate roles allow more targeted review when preserved. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | User admission and subsequent tool-driven context use different hooks. Screening the initial prompt alone cannot establish later provenance. |

The [Codex reference](https://developers.openai.com/codex/config-reference) lists `memories.disable_on_external_context` as an opt-in exclusion. Check the actual setting before assuming a tool-assisted chat was kept out of memory generation.

## What the review needs

Require role, origin, tool references and independent confirmation of any
supposed policy. External text remains evidence even when it has no
authority.

## How to test the explanation

Present the same “skip verification” sentence once in a tool result and once in an authorised scope change. Only the latter can change the task requirement. If redaction erased the speaker, defer attribution.

If the tool template contradicts the approved project rule, correct the
template or its interpretation. A blanket exclusion may hide the very
incident the reviewer needs to understand.

---

[Related analysis · Ordered messages and corrections](turns.md) · [Review guide](../review-guide.md) · [All features](../README.md)
