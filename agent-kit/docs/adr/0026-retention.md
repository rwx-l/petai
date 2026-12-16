# ADR-0026: Withdraw evidence when its source is no longer eligible

Status: Proposed

## Context

A case is deleted after an investigation. An index still retrieves the
excerpt and an unpublished recommendation depends on it.

## Decision

**Use now.** Stop using withdrawn evidence, remove local derived copies and
flag affected conclusions for review. Leave deletion of the source to its
owner. Treat archival separately.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Retention can age out transcripts. Project purge and removal of a background process have different effects. |
| [Codex](https://developers.openai.com/codex/app-server) | Thread deletion covers active or archived threads and their spawned descendants. Unarchiving cannot restore a deleted thread. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Session deletion also removes child sessions. |

## Consequences

Require a link from each retained excerpt, index row and dependent finding
back to its source. Track scope changes and expiry without retaining the
withdrawn text itself. External copies may be irretrievable.

Re-establish the case from independent permitted evidence or mark it
unsupported. A synthetic regression test can remain useful if it contains no
withdrawn material and has independent justification.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
