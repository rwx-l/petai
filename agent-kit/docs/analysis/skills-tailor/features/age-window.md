# History age limits

**Potential future use** · Keep retired workarounds from returning as new rules.

Age limits reduce irrelevant scans but are a weak proxy for applicability. An older incident may match the installed revision exactly. A recent one may concern a retired branch.

## When it matters

An old incident recommends a verbose workaround for a model that has since
changed. Yesterday's session still used an old installation.

Use revision and capability evidence for manual reviews. Apply an
age window to unattended selection only when old material dominates review
and yields few actionable findings.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | Maximum rollout age limits candidate threads. Maximum unused days separately limits older memories entering consolidation. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | Transcript retention can remove the underlying evidence entirely. Excluding an old case from a review pass is reversible while deletion may be permanent. |
| [Petai #19 proposal](https://github.com/rwx-l/petai/pull/19) | Proposal | The ageing-instruction proposal raises a separate question about whether a reminder remains useful on current models. |

The [Codex reference](https://developers.openai.com/codex/config-reference) lists separate 30-day defaults for `memories.max_rollout_age_days` and `memories.max_unused_days`. One filters source threads. The other affects memories eligible for consolidation.

## What the review needs

Require timestamps, effective skill and model versions, a way to include
older approved cases deliberately and reasons for exclusion. Age cannot
substitute for compatibility.

## How to test the explanation

Place an old still-supported failure and a recent obsolete workaround in the same queue. Compare date-only filtering with revision-aware selection. The useful method keeps the former accessible and avoids reviving the latter.

Recheck a rare serious regression even outside the window. If the workaround
is obsolete only on some installations, compare those conditions before
retiring it globally.

---

[Related analysis · Model-specific instructions and ageing rules](model-classes.md) · [Review guide](../review-guide.md) · [All features](../README.md)
