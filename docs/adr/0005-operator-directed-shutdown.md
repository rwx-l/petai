# ADR-0005: Operator-directed shutdown

Status: Accepted

## Context

Closing the UI should not unexpectedly terminate active agent work.

## Decision

When the operator requests to close Petai while managed runtimes remain active, show a confirmation identifying affected runtimes. Cancelling leaves the workbench and runtimes running. Confirming stops the managed runtimes and exits after successful cleanup; shutdown errors must be visible. With no active runtimes, close normally.

## Consequences

Detached runtimes, persistent background daemons and recovery from an uncatchable host crash are not part of the initial milestone.
