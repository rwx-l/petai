# ADR-0019: Preserve a blocked submission as a distinct outcome

Status: Proposed

## Context

A user submits realistic credentials to test filtering. The next assistant
answer omits the task entirely. Was the request refused by the model?

## Decision

**Leave with the host.** Record a rejection at submission when substitution
would change intent. Tailor needs the boundary and an allowed reason
category. The producer can ask for a synthetic replacement.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks) | UserPromptSubmit can block a prompt. Suppressing the original in the block message can still leave local traces. |
| [Codex](https://developers.openai.com/codex/hooks) | A submission hook can block or add context. Per-request diagnostic hooks cannot veto a request. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | An interrupted or failed preparation prevents inbox admission. Some synthetic and shell messages bypass the prompt hook. |

## Consequences

Distinguish attempted, admitted and dispatched inputs. A reliable control
needs known handling of hook failure, timeouts and bypass routes. Keep
rejected text out of review logs.

If an ordinary placeholder was wrongly rejected, test the filter on that
placeholder and a sensitive example. Changing agent instructions cannot
repair a pre-submission failure.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
