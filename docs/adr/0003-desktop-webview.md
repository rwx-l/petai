# ADR-0003: Desktop WebView

Status: Proposed (preferred candidate: pywebview)

## Context

The operator prefers a native desktop workbench and leans toward pywebview. A separate browser UI and a TUI-only constraint are not required.

## Decision to validate

Use pywebview as the first candidate for a desktop shell. Validate local assets, bidirectional Python/frontend communication, responsiveness and compatibility with the supported Python environment in t002. Record the outcome and revise the decision if the candidate fails.

## Consequences

Do not select a frontend framework, local HTTP server or cross-platform packaging strategy before a requirement justifies it. Keep remotely supplied content untrusted and separate from privileged host operations.
