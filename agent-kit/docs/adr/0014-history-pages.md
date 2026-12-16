# ADR-0014: Page through stored events only when excerpts fall short

Status: Proposed

## Context

A long session export omits a result just before a correction. Subscribing to
future events cannot recover it.

## Decision

**Defer.** Use selected files first. Add a read-only client when hosts
repeatedly expose necessary details only through stored history endpoints or
exports are impractically large.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/app-server) | Thread reads return metadata. Turn pages can omit, summarise or include items. Item paging depends on the active store. |
| [OpenCode](https://opencode.ai/docs/build/api) | Session-list cursors retain filters and order. A page of matching sessions does not supply all their turns. |
| [OpenCode](https://opencode.ai/docs/build/client/) | Event subscriptions have no replay or automatic reconnection. A late subscriber misses earlier events. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Local structured transcripts avoid network pagination but expose a changing internal schema. |

## Consequences

A client needs scoped credentials, source revision, stable IDs, cursor
direction and gap detection. Save progress only after a page is accounted
for. Recheck the boundary after a revert.

If a page disappears, mark the outcome unknown. A narrower verified excerpt
may cost less than maintaining an adapter for a rare event.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
