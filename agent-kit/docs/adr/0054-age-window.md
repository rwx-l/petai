# ADR-0054: Use age to prioritise review while checking applicability by revision

Status: Proposed

## Context

An old incident recommends a verbose workaround for a model that has since
changed. Yesterday's session still used an old installation.

## Decision

**Defer.** Use revision and capability evidence for manual reviews. Apply an
age window to unattended selection only when old material dominates review
and yields few actionable findings.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | Maximum rollout age limits candidate threads. Maximum unused days separately limits older memories entering consolidation. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Transcript retention can remove the underlying evidence entirely. Excluding an old case from a review pass is reversible while deletion may be permanent. |
| [Petai #19 proposal](https://github.com/rwx-l/petai/pull/19) | The ageing-instruction proposal raises a separate question about whether a reminder remains useful on current models. |

## Consequences

Require timestamps, effective skill and model versions, a way to include
older approved cases deliberately and reasons for exclusion. Age cannot
substitute for compatibility.

Recheck a rare serious regression even outside the window. If the workaround
is obsolete only on some installations, compare those conditions before
retiring it globally.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
