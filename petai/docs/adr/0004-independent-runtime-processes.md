# ADR-0004: Run each agent in a separate process

Status: Accepted

## Context

The operator wants to run several agents at once and retain control of
the others if one fails or needs to stop.

## Decision

Give each managed runtime its own operating-system process, separate from
the host and the other runtimes. The host tracks the identity and lifetime
of each process it starts. An agent's own process can provide this boundary.

## Consequences

The host can stop one runtime independently and report an unexpected
exit. It must associate output and errors with the correct session and
clean up the processes it owns. Process separation alone does not
restrict a runtime's access to the operator's files or credentials.
