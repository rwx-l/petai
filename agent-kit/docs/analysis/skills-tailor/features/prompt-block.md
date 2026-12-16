# Prompt rejection

**Host responsibility** · Avoid blaming an agent for a prompt it never received.

Blocking preserves the choice to rephrase when masking would make a task meaningless. Rewriting is less disruptive for interchangeable identifiers. Both precede model reasoning, so a mistaken rejection belongs to the producer.

## When it matters

A user submits realistic credentials to test filtering. The next assistant
answer omits the task entirely. Was the request refused by the model?

Record a rejection at submission when substitution
would change intent. Tailor needs the boundary and an allowed reason
category. The producer can ask for a synthetic replacement.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Documentation | UserPromptSubmit can block a prompt. Suppressing the original in the block message can still leave local traces. |
| [Codex](https://developers.openai.com/codex/hooks) | Documentation | A submission hook can block or add context. Per-request diagnostic hooks cannot veto a request. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | An interrupted or failed preparation prevents inbox admission. Some synthetic and shell messages bypass the prompt hook. |

## What the review needs

Distinguish attempted, admitted and dispatched inputs. A reliable control
needs known handling of hook failure, timeouts and bypass routes. Keep
rejected text out of review logs.

## How to test the explanation

Use an invented blocked marker and a harmless lookalike. Check the admitted-event record and the downstream test double. The first should produce no call and the second one call. A missing reply alone cannot distinguish a rejection from a disconnect.

If an ordinary placeholder was wrongly rejected, test the filter on that
placeholder and a sensitive example. Changing agent instructions cannot
repair a pre-submission failure.

---

[Related analysis · Pre-transmission sanitisation](send-filter.md) · [Review guide](../review-guide.md) · [All features](../README.md)
