# Cross-session search

**Potential future use** · Find other reports with the same symptom.

Search trades recall against the amount of private text exposed. A title index is cheap but misses a live-check dispute labelled “CLI polish”. Content search adds recall and also retrieves quotations, copied forks and unrelated uses of the same words.

## When it matters

A reviewer remembers three conversations about a missing live check. One was
titled “CLI polish” and another was a copy.

Start with manual selection. Add scoped search when locating
comparable cases consumes more time than reviewing them. Verify every hit
against the relevant turns.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | The session picker filters conversations and can locate work by pull request URL. |
| [Codex](https://developers.openai.com/codex/cli/features) | Documentation | The resume interface lets an operator look beyond recent repository chats. |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | The session list supports case-insensitive title matching and filters for directory, project, archive state and parent. A title miss can hide relevant content. |

## What the review needs

Require permitted search fields, project filters, stable source references
and a way to inspect the underlying exchange. Full-text indexing introduces
another sensitive copy.

## How to test the explanation

Hand-label a small set before trying the queries. Compare distinct relevant decisions found, irrelevant hits reviewed and time spent. If manual selection already finds the same decisions faster, keep it.

Sample cases outside the search results before claiming the failure is rare.
Add body search only if permitted metadata searches demonstrably miss
material cases.

---

[Related analysis · Cross-session consolidation](consolidation.md) · [Review guide](../review-guide.md) · [All features](../README.md)
