# ADR-0001: Put the operator in control of the workbench

Status: Accepted

## Context

The v1 prototype organised work around automated assessments. The operator
wants to converse directly with agents, see what each is doing and decide
when to intervene. A useful session can start with a single message.

## Decision

Build Petai as a local, human-directed workbench. The operator chooses
which runtime to address and can observe, interrupt or stop its work.

## Consequences

An operator can use a session without defining tasks or a schedule.
This leaves coordination between sessions to the operator. The
[v1 prototype](https://github.com/rwx-l/petai/tree/v1-prototype) remains
a reference for problems that recur in the workbench.
