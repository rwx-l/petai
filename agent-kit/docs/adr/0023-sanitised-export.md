# ADR-0023: Verify that a shareable case still tests the disputed fact

Status: Proposed

## Context

A redacted support transcript hides every file name. The question is whether
the agent edited the wrong one of two similarly named files.

## Decision

**Use now.** Review the transformed content before handing it off. Prefer a
synthetic pair of files when masking removes the relation that made the
mistake possible.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/build/api) | The sanitised export can redact titles, messages, paths, file data and metadata. The resulting structure may retain sequence while losing the decisive text. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | A rendered export copies conversation text into a file or clipboard. Format conversion alone gives no assurance of redaction. |
| [Codex](https://developers.openai.com/codex/memories) | Even generated memory fields with secret filtering need review before sharing. A memory summary also loses original event detail. |

## Consequences

Require permission for the recipient, a list of fields removed, a leak check
and an explicit statement of which question remains answerable.

Keep the original private. If a reviewer can no longer distinguish the two
files, withdraw the attribution or rerun a safe example before proposing a
skill edit.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
