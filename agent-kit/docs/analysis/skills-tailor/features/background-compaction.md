# Background compaction

**Host responsibility** · Avoid attributing a mistake to a summary still in progress.

Preparing a summary early reduces waiting. It also creates a period when the conversation and snapshot diverge. Looking only at completion time can wrongly blame a summary the model never received.

## When it matters

A correction arrived while a summary was being prepared. The next answer
ignores it. A start timestamp alone cannot show which context was used.

Inspect the order of snapshot, completion, adoption
and prompt delivery when available. Leave scheduling with the runtime. An
offline reviewer gains little from preparing summaries speculatively.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/compaction/) | Documentation | The host can prepare a summary while work continues. It holds that summary until the threshold, so the two events can be far apart. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Compaction starts asynchronously. An immediate success response acknowledges the request. It does not establish adoption on the next turn. |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Documentation | PreCompact and PostCompact provide lifecycle observations. They alone cannot prove the contents of a later request. |

## What the review needs

A reviewer needs an event clock or ordered sequence, summary identity,
covered range and first consuming request. Extra timing collection is useful
only when the suspected cause depends on ordering.

## How to test the explanation

Order the events as snapshot, correction, answer and adoption. The new summary cannot explain that answer. Move adoption before the answer and inspect whether the correction survived in the remaining messages.

If newer input vanished between snapshot and adoption, verify the handoff
merges pending corrections. A summary that became active later cannot explain
an earlier answer.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
answer = 3
print([adoption < answer for adoption in (4, 2)])
```

```text
[False, True]
```

Only the second ordering permits the new summary to explain the answer. Proving that it actually did still requires the effective input.

---

[Related analysis · Context compaction](context-compaction.md) · [Review guide](../review-guide.md) · [All features](../README.md)
