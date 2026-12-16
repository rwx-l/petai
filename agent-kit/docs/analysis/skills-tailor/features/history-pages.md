# Paginated history API

**Potential future use** · Retrieve a missing result from an unusually long run.

Paging lets a reviewer select a narrow interval from a very long run. Session pages locate cases, whereas item pages recover the details of a case. Building both clients earns its cost only if exports repeatedly hide decisive items.

## When it matters

A long session export omits a result just before a correction. Subscribing to
future events cannot recover it.

Use selected files first. Add a read-only client when hosts
repeatedly expose necessary details only through stored history endpoints or
exports are impractically large.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Thread reads return metadata. Turn pages can omit, summarise or include items. Item paging depends on the active store. |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | Session-list cursors retain filters and order. A page of matching sessions does not supply all their turns. |
| [OpenCode](https://opencode.ai/docs/build/client/) | Documentation | Event subscriptions have no replay or automatic reconnection. A late subscriber misses earlier events. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | Local structured transcripts avoid network pagination but expose a changing internal schema. |

## What the review needs

A client needs scoped credentials, source revision, stable IDs, cursor
direction and gap detection. Save progress only after a page is accounted
for. Recheck the boundary after a revert.

## How to test the explanation

Place a request on the last row of page one and its denial on the first row of page two. Retry page two, then repeat with a changed source revision. Expect one denial in the stable read and a request to refresh in the changed read.

If a page disappears, mark the outcome unknown. A narrower verified excerpt
may cost less than maintaining an adapter for a rare event.

---

[Related analysis · Tool calls and results](tool-events.md) · [Review guide](../review-guide.md) · [All features](../README.md)
