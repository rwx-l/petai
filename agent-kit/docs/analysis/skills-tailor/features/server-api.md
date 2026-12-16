# Server API and live event subscriptions

**Potential future use** · Observe an event order that no export preserves.

A live observer can recover the order of transient actions that a final export omits. A stored query can recover earlier events that a late subscriber missed. Combining the two is worthwhile only when timing changes the conclusion.

## When it matters

An agent changed model during a tool retry. The saved session shows only the
final response and model. A future reproduction needs the sequence of events.

Prefer stored history. Add a bounded live observer only when a
missing transition changes the diagnosis and cannot be recovered after the
run.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | App Server supports stored reads and live item notifications. Connecting a client need not start a new turn. |
| [OpenCode](https://opencode.ai/docs/build/client/) | Documentation | A client can filter live events but receives no historical replay or automatic reconnection. Disconnection creates a gap. |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Documentation | Streamed print output offers a process-scoped alternative when only one run matters. |
| [OpenCode v1.2.0 release](https://github.com/anomalyco/opencode/releases/tag/v1.2.0) | Release note | The desktop client changed to asynchronous prompt submission to address timeouts over tunnels. A client timeout alone cannot establish whether the host acted. |

## What the review needs

A live client needs scoped authentication, event correlation, explicit read
boundaries, gap handling and reconciliation against stored state. A running
service adds lifecycle and exposure costs.

## How to test the explanation

Disconnect between a retry and a model switch. Reconcile by stable event IDs against the stored history. Preserve any unrecoverable gap explicitly. If the stored view already resolves the sequence, drop the observer.

If a missed event cannot be recovered, mark the interval unknown. Do not
infer that a tool never ran. Prefer a short-lived observer over a permanent
service for an isolated incident.

---

[Related analysis · Per-request retry diagnostics](retry-events.md) · [Review guide](../review-guide.md) · [All features](../README.md)
