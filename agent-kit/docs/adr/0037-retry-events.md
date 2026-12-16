# ADR-0037: Separate transport attempts from agent decisions

Status: Proposed

## Context

One correction appears to have cost six model calls. The reviewer suspects
the agent repeatedly ignored a tool failure.

## Decision

**Defer.** Use turn-level evidence first. Request per-attempt diagnostics
when a retry, fallback or repeated action would lead to different remedies.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/hooks) | PreModelRequest and PostModelRequest observe each attempt, including retries within a turn. They cannot change the request. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | A retry hook can change a provider retry decision or delay after classification. It does not expose every internal execution step. |
| [Claude Code](https://code.claude.com/docs/en/model-config) | Fallback chains can move work to another model. A model change warrants checking the reason. |

## Consequences

Require a turn key, ordered attempts, request outcome, model and any distinct
tool calls. Avoid retaining full requests or credentials.

Six transport attempts followed by one decision count once. Repeated
completed actions after a clear failure warrant examining the stopping rule.
Check retry handling only if the transport caused the repetition.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
