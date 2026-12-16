# ADR-0020: Identify what was filtered before persistence

Status: Proposed

## Context

A transcript shows two identical account labels. The operator saw two
distinct values. Did the assistant confuse them or did the logger collapse
them?

## Decision

**Use now.** Use filtered evidence with a record of the affected fields and
stage. Treat redacted distinctions as unknown. Avoid keeping an unfiltered
shadow log for debugging.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Prompt edits become the saved user input before attachment and skill resolution. Shell and synthetic messages take other paths. |
| [Codex](https://developers.openai.com/codex/memories) | Generated memory fields receive secret filtering. That guarantee concerns the generated fields alone. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | A credential split across streamed pieces disappeared from the stored answer after assembly. The test also checked the saved user text. |

## Consequences

The producer needs coverage for replies, metadata, tools and partial endings
as well as prompts. Preserve equality with scoped placeholders only where
needed and permitted.

Reproduce the mix-up with two invented accounts. If only the log collapses
them, change the representation in that log. Review the agent's handling only
if the mix-up survives.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
