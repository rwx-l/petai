# ADR-0006: Runtime communication mechanism

Status: Proposed (undecided)

## Context

The desktop host needs to issue lifecycle and interaction requests, receive asynchronous runtime messages and events, and associate them with the correct runtime. Each runtime lives in a separate process.

## Decision to make

Evaluate the smallest suitable IPC mechanism against the first actual runtime workflow in t003. Consider pipes or stdio, local sockets, and other mechanisms only where needed. Record the chosen mechanism, message framing, ownership, error handling and reasons before dependent tickets build on it.

## Consequences

Do not choose HTTP, WebSockets, a message broker or a generic RPC framework by default. Keep the frontend-host interface separate from the host-runtime interface. Verify message attribution, orderly cancellation and failure handling.
