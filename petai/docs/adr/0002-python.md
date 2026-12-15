# ADR-0002: Use Python for the Petai host

Status: Accepted

## Context

The project considered Python and Rust for the local host. The operator
chose Python and wants the option of a graphical interface.

## Decision

Use Python for the host and the code that manages agent runtimes. Keep
the choice of presentation technology independent of the host language.

## Consequences

The host can call Python libraries directly. Its supported platforms
depend on the availability of compatible Python packages and any native
components they require. A desktop frontend can use a different language.
