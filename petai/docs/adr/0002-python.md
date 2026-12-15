# ADR-0002: Python implementation

Status: Accepted

## Context

Petai is a desktop-first workbench, not restricted to a terminal UI. The user has chosen Python over Rust as the primary implementation language.

## Decision

Use Python for the host and runtime implementation. Follow the installed kitted-python and kitted-python-project skills for the project layout, Python version, dependency management and quality checks.

## Consequences

A web-based frontend is compatible with this choice. The Python project skill currently specifies Python 3.15; provider and UI compatibility must be verified rather than silently changing the baseline. Native components or additional languages require a concrete reason and review.
