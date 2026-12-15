# ADR-0004: Independent runtime processes

Status: Accepted

## Context

The operator wants multiple independent runtime processes, with visibility and control over each.

## Decision

Each managed runtime executes in a separate operating-system process from the UI host and other runtimes. The host tracks identity and lifecycle and owns the processes it starts. A runtime failure must not crash other runtimes or the UI.

## Consequences

Process separation is a lifecycle and fault-isolation boundary, not a security sandbox. Runtime communication and process-tree shutdown behavior must be tested. Avoid introducing a scheduler, daemon or distributed execution system until needed.
