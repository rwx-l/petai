# ADR-0005: Confirm shutdown of active desktop sessions

Status: Accepted

## Context

Closing the desktop window while agents are working could interrupt
work the operator intended to keep running. Leaving them running unseen
would also remove the operator's ability to intervene.

## Decision

When the operator closes the window with active runtimes, identify the
affected runtimes and ask whether to stop them and exit. Cancelling
keeps the window and sessions open. With no active runtimes, close
normally.

## Consequences

The desktop host waits for its runtimes to stop after confirmation.
A failure to stop a runtime must remain visible to the operator.
Keeping sessions alive after the window closes would require a way
to regain control of them.
