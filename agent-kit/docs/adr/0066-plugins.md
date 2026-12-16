# ADR-0066: Instrument only the boundary that can resolve the cause

Status: Proposed

## Context

The text in the UI differs from the stored prompt and the downstream model
input. No one knows where an important qualifier disappeared.

## Decision

**Defer.** Use existing logs first. If the ambiguity recurs, select the
narrowest supported observation point and avoid modifying the behaviour under
investigation.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Prompt and tool hooks can intervene, while lifecycle events expose transitions. A failing prompt hook can itself influence delivery. |
| [Codex](https://developers.openai.com/codex/hooks) | Request hooks are observational. Other hooks can block calls or change supported inputs, so their effects differ by event. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Admission, assembled context, retry and summary hooks run at different times. An admission edit changes what is persisted. |

## Consequences

A reviewer needs a documented event contract, trusted version, minimal
payload, failure behaviour and an uninstrumented comparison. Avoid storing
secrets or allowing historical text to configure a hook.

If the observed hook caused the omission, fix or remove that hook. Compare a
synthetic prompt across the boundary before adding a general instruction.
Drop the instrumentation once ordinary evidence suffices.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
