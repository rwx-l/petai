# ADR-0056: Protect interactive use before scheduling model reviews

Status: Proposed

## Context

An overnight review starts shortly before the user needs their remaining
subscription allowance for coding.

## Decision

**Defer.** Keep local inspection independent of inference. Add budget-aware
scheduling only when the operator has authorised unattended model use and the
host exposes a trustworthy remaining allowance.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/memories) | Codex can skip background generation below a configured remaining percentage. |
| [Codex](https://developers.openai.com/codex/config-reference) | The documented reserve applies to rate-limit windows. Its default is a product choice, with no measured fit for this workload. |
| [Claude Code](https://code.claude.com/docs/en/costs) | Claude's usage view can inform a manual decision. A human-readable view alone does not provide reliable admission control. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Historical cost statistics measure earlier consumption. They cannot guarantee remaining subscription capacity. |

## Consequences

Require allowance scope, freshness, a user-selected reserve, bounded work,
cancellation and a known billing route. Defer unattended calls when the
information is unavailable. Never assume permission for metered fallback.

Measure interrupted foreground work and useful findings per unit of
allowance. Keep selection manual if automatic review consumes quota without
improving coverage.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
