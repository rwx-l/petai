# Batch size and review progress

**Potential future use** · Avoid repeated startup scans and silent starvation.

A cap protects interactive work. Without a durable cursor, always choosing the newest items can starve older ones. Saving a cursor without tracking completion can lose a case after a crash.

## When it matters

A backlog contains many nearly identical recent conversations. Processing the
newest few on each launch never reaches a rare older correction.

Keep manual selection while volume is low. Bound automatic work
only when a backlog competes with interactive use. Separate enumeration,
completed reviews and skipped items.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | The startup candidate limit bounds one pass. The maximum number of raw memories for consolidation separately limits later input. Neither guarantees representative coverage. |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | Ordered cursors retain session filters across pages. A retrieved page is a list of candidates, not proof of completed review. |

The [Codex reference](https://developers.openai.com/codex/config-reference) lists 16 candidate rollouts per startup and 256 recent raw memories for consolidation by default. These controls limit work at different points. Neither specifies how to revisit a missed case.

## What the review needs

Require stable IDs and revisions, an eligibility check, durable progress,
deduplication and a retry path. Record skipped counts and reasons without
retaining excluded content.

## How to test the explanation

With five eligible items and a batch of two, stop midway through the second batch and insert a newer item. On restart all five original items should eventually receive one finding each. A retried read should never create a second finding.

Check that a restart after partial processing reaches older eligible cases
without duplicating findings. If the queue still grows, narrow scope before
paying for additional analysis.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
queue = list("abcde")
newest, cursor = [], []
for offset in (0, 2, 4):
    newest.extend(queue[:2])
    cursor.extend(queue[offset:offset + 2])
print(len(set(newest)), len(set(cursor)))
```

```text
2 5
```

On a fixed queue, three passes with a cap of two reach two items by restarting and five by continuing. A numeric offset is unsafe when insertion or deletion can reorder the queue.

---

[Related analysis · Paginated history API](history-pages.md) · [Review guide](../review-guide.md) · [All features](../README.md)
