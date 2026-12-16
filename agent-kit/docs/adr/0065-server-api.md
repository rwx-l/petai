# ADR-0065: Connect to a running host only for missing evidence

Status: Proposed

## Context

An agent changed model during a tool retry. The saved session shows only the
final response and model. A future reproduction needs the sequence of events.

## Decision

**Defer.** Prefer stored history. Add a bounded live observer only when a
missing transition changes the diagnosis and cannot be recovered after the
run.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/app-server) | App Server supports stored reads and live item notifications. Connecting a client need not start a new turn. |
| [OpenCode](https://opencode.ai/docs/build/client/) | A client can filter live events but receives no historical replay or automatic reconnection. Disconnection creates a gap. |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Streamed print output offers a process-scoped alternative when only one run matters. |
| [OpenCode v1.2.0 release](https://github.com/anomalyco/opencode/releases/tag/v1.2.0) | The desktop client changed to asynchronous prompt submission to address timeouts over tunnels. A client timeout alone cannot establish whether the host acted. |

## Consequences

A live client needs scoped authentication, event correlation, explicit read
boundaries, gap handling and reconciliation against stored state. A running
service adds lifecycle and exposure costs.

If a missed event cannot be recovered, mark the interval unknown. Do not
infer that a tool never ran. Prefer a short-lived observer over a permanent
service for an isolated incident.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
