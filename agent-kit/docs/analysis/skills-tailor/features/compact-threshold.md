# Automatic compaction threshold and buffer

**Host responsibility** · Explain different summary points on comparable tasks.

Reserve settings trade room for the next answer against earlier exposure to summarisation. The setting is useful as a diagnostic variable. Building another threshold controller would change the system being studied.

## When it matters

The same task fails earlier on a small-window model. A reviewer proposes a
special instruction for less capable models.

Check the effective window and trigger before
inferring a capability difference. Thresholds govern when evidence can
disappear. They do not evaluate skill quality.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Documentation | A session can override the automatic compaction window. |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | A token threshold can measure total context or growth after a carried prefix. Equal visible chat length need not trigger at the same point. |
| [OpenCode](https://opencode.ai/docs/compaction/) | Documentation | A percentage or token buffer reserves room for work. A 20% reserve on a 128k window triggers near 102k, while a 1M window reaches 800k. |

## What the review needs

A reviewer needs effective input limits, reserved space, accounted tokens and
the actual transition event. A configured limit may differ from provider
limits.

## How to test the explanation

Hold the model fixed and vary only the reserve. If the failure moves with the observed compaction event, investigate lost state. If it occurs before either event, the reserve does not explain it.

If the effect follows the threshold across models, test the context policy
first. Earlier compaction preserves headroom but exposes the run to
summarisation sooner.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
windows = [128000, 1000000]
print([w - max(16000, w // 5) for w in windows])
```

```text
[102400, 800000]
```

A 20% reserve gives different absolute thresholds. The calculation illustrates the documented example and excludes any additional provider-specific limits.

---

[Related analysis · Background compaction](background-compaction.md) · [Review guide](../review-guide.md) · [All features](../README.md)
