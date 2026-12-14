# ADR-0001: Human-directed workbench

Status: Accepted

## Context

Petai v1 began as an autonomous security assessment orchestration engine. Petai v2 starts from a clean slate. The operator needs to interact with and observe multiple independent agent runtimes.

## Decision

Build the human-directed workbench first. Demonstrate a complete operator workflow with deterministic test runtimes before adding real agent integrations. Reuse lessons from v1 where justified by actual v2 requirements, not its components by default.

## Consequences

Scheduling, task graphs, model routing, governors, persistence, artifact and knowledge systems are deferred until their requirements are demonstrated. The workbench is not an autonomous scheduler with a cosmetic UI.
