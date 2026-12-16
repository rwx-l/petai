# Quota-aware background work

**Potential future use** · Prevent retrospective work from consuming the next coding session.

A reserve protects the next interactive session. Token totals describe past work and cannot price every subscription window. A local manual review avoids the problem while the workload is occasional.

## When it matters

An overnight review starts shortly before the user needs their remaining
subscription allowance for coding.

Keep local inspection independent of inference. Add budget-aware
scheduling only when the operator has authorised unattended model use and the
host exposes a trustworthy remaining allowance.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/memories) | Documentation | Codex can skip background generation below a configured remaining percentage. |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | The documented reserve applies to rate-limit windows. Its default is a product choice, with no measured fit for this workload. |
| [Claude Code](https://code.claude.com/docs/en/costs) | Documentation | Claude's usage view can inform a manual decision. A human-readable view alone does not provide reliable admission control. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | Historical cost statistics measure earlier consumption. They cannot guarantee remaining subscription capacity. |

For comparison, [Codex](https://developers.openai.com/codex/config-reference) lists a 25% default for `memories.min_rate_limit_remaining_percent`. A product default does not predict how much capacity the operator will need for the next task.

## What the review needs

Require allowance scope, freshness, a user-selected reserve, bounded work,
cancellation and a known billing route. Defer unattended calls when the
information is unavailable. Never assume permission for metered fallback.

## How to test the explanation

Use a simulated allowance just below the chosen reserve, one with stale data and one sufficient for a bounded review. Only the last should start unattended inference. If a manual review is equally effective, keep the scheduler out of scope.

Measure interrupted foreground work and useful findings per unit of
allowance. Keep selection manual if automatic review consumes quota without
improving coverage.

---

[Related analysis · Separate extraction and consolidation models](stage-models.md) · [Review guide](../review-guide.md) · [All features](../README.md)
