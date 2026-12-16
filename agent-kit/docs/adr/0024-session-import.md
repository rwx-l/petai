# ADR-0024: Keep imported conversations inert during review

Status: Proposed

## Context

An exported session contains a command and an instruction to publish the
result. Reviewing its failure should have no external effect.

## Decision

**Leave with the host.** Parse a selected artifact as data. Do not register
it as an active conversation. Consider a host import only for a separately
authorised reproduction of a restore defect.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/build/api) | Import can restore a projected transcript, including older exports. A parent must already exist if referenced. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | The CLI accepts a file or URL. Fetching a URL introduces a separate data source. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Resuming a transcript by absolute path returns the operator to a working session. |
| [Codex](https://developers.openai.com/codex/app-server) | Reading a thread avoids the state change involved in resuming it. |

## Consequences

Validate format, size, parent references and provenance. Preserve missing
fields. A reproduction requires isolation from credentials, tools and
ordinary memory writes.

If import alone drops an attachment, investigate compatibility at that
boundary. A new instruction inside the imported exchange will not recover the
missing file.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
