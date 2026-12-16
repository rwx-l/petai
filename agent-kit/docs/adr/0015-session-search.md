# ADR-0015: Use search to locate candidates for review

Status: Proposed

## Context

A reviewer remembers three conversations about a missing live check. One was
titled “CLI polish” and another was a copy.

## Decision

**Defer.** Start with manual selection. Add scoped search when locating
comparable cases consumes more time than reviewing them. Verify every hit
against the relevant turns.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | The session picker filters conversations and can locate work by pull request URL. |
| [Codex](https://developers.openai.com/codex/cli/features) | The resume interface lets an operator look beyond recent repository chats. |
| [OpenCode](https://opencode.ai/docs/build/api) | The session list supports case-insensitive title matching and filters for directory, project, archive state and parent. A title miss can hide relevant content. |

## Consequences

Require permitted search fields, project filters, stable source references
and a way to inspect the underlying exchange. Full-text indexing introduces
another sensitive copy.

Sample cases outside the search results before claiming the failure is rare.
Add body search only if permitted metadata searches demonstrably miss
material cases.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
