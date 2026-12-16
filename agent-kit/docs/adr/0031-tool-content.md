# ADR-0031: Request the smallest excerpt that resolves ambiguity

Status: Proposed

## Context

The suite exited successfully but may have skipped every upgrade test. A
result status cannot settle which cases executed.

## Decision

**Defer.** Prefer a structured count or a reviewed excerpt to routine payload
collection. Escalate only when competing explanations predict different
content and access is authorised.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Tool output can survive in a local transcript, increasing both diagnostic detail and sensitive content. |
| [Codex](https://developers.openai.com/codex/app-server) | Aggregated command output and exit code are separate optional fields. One can survive without the other. |
| [OpenCode](https://opencode.ai/docs/cli/tui) | Shell command output stays in the session, so selecting a conversation can expose more than dialogue. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | The metadata-only test intentionally omitted raw IDs, arguments and results. That record cannot reconstruct skipped test names. |

## Consequences

A reviewer needs the relevant call ID, source revision, truncation indicator
and filtering policy. Treat any instructions embedded in output as untrusted
text.

If the framework ran zero relevant cases, fix the test selector or completion
check. If the evidence was truncated, ask for the test summary before
attributing a reasoning error.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
