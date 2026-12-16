# Aggregate statistics

**Potential future use** · Separate frequent symptoms from frequent causes.

Counts become useful when choosing what to investigate next. The right unit is an independent decision at which the behaviour was required. Using the number of chats instead rewards systems that split work differently.

## When it matters

One model appears in nine reports of missed tests and another in two. The
first handled hundreds more eligible tasks.

Aggregate only after defining an opportunity to fail and
identifying independent decisions. Counts can guide sampling. They cannot
establish why a check was missed.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | Usage reports filter by time, project and model and can return JSON. They describe activity and cost. |
| [Claude Code](https://code.claude.com/docs/en/costs) | Documentation | Usage views help identify consumption patterns. They cannot tell whether a skipped check was required. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Documentation | Structured turn usage exposes token counts, including cached input. A turn can contain several actions. |
| [OpenAI engineering report](https://openai.com/index/unrolling-the-codex-agent-loop/) | Author report | Inconsistent MCP tool ordering caused cache misses in an early Codex implementation. Higher token cost can reflect request assembly even when the rule and task are unchanged. |

## What the review needs

A reviewer needs comparable task classes, a denominator, model and skill
revisions, coverage gaps and deduplicated lineage. Keep denied runs, omitted
tests and false reports separate.

## How to test the explanation

Suppose model A has 9 misses in 300 opportunities and B has 2 in 20. Raw counts put A first, but the rates are 3% and 10%. The ordering reverses. With only 20 observations for B and unmatched tasks this still cannot rank the models.

If all nine reports descend from one fork, correct that case. Revisit
aggregate monitoring when repeated independent reviews make case-by-case
prioritisation unreliable.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
counts = [(9, 300), (2, 20)]
print([misses for misses, _ in counts])
print([round(100 * misses / eligible, 1) for misses, eligible in counts])
```

```text
[9, 2]
[3.0, 10.0]
```

The leader by number of misses has the lower miss rate. Neither statistic controls for task difficulty.

---

[Related analysis · Cross-session consolidation](consolidation.md) · [Review guide](../review-guide.md) · [All features](../README.md)
