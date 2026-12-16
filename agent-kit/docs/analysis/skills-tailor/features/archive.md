# Archive and unarchive

**Host responsibility** · Account for sessions hidden from ordinary lists.

An archive changes discoverability. An active-only query can make a problem look solved as soon as scripted work moves out of view. A stable comparison needs the same population on both dates.

## When it matters

A project appears to have stopped producing bad reports. The team recently
moved scripted runs out of its inbox.

Record archive state and the scope of the query.
Only inspect explicitly permitted archived material. Restoring visibility is
unnecessary for a retrospective.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Archiving moves a rollout and attempts to include descendants. Unarchiving restores a rollout to active storage. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | A run can start archived yet remain available by ID and through CLI listing. |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | Filtering by archive state changes which sessions enter a comparison. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | Removing a background session can leave its transcript resumable. This is a different lifecycle operation with a similar visibility trap. |

## What the review needs

Require archive filters, source IDs and any known descendant coverage.
Missing children limit the comparison. Do not silently unarchive a user's
sessions.

## How to test the explanation

Suppose 2 of 10 runs fail and both are archived. The active view now shows 0 of 8, while the original cohort still has 2 of 10. Reconcile the population before crediting a skill update.

Repeat the count over an equivalent permitted population. If the apparent
improvement disappears, correct the report and leave the instructions alone.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
runs = ["fail"] * 2 + ["pass"] * 8
active = runs[2:]
print([(r.count("fail"), len(r)) for r in (runs, active)])
```

```text
[(2, 10), (0, 8)]
```

The apparent improvement comes entirely from changing membership.

---

[Related analysis · Aggregate statistics](usage-stats.md) · [Review guide](../review-guide.md) · [All features](../README.md)
