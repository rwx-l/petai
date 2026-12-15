# ADR-0003: Use a WebView for the desktop window

Status: Proposed

## Context

The operator prefers a desktop window with a web interface. Opening a
separate browser is an alternative. The host runs in Python.

## Decision

Consider pywebview for a native window that displays local assets and
lets the interface call the Python host. The operator prefers this
option, but platform compatibility and responsiveness remain unverified.

## Consequences

An embedded WebView would give Petai control over the window's lifetime
and would depend on the platform's web engine. The bridge would expose
privileged host operations to the page. Only trusted local code should
have that access. Agent output is untrusted data.
