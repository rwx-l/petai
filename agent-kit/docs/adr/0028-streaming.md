# ADR-0028: Reconstruct one reply from streaming events

Status: Proposed

## Context

The user saw “All checks passed” before stopping a reply. The final stored
text may include a qualification that was never displayed.

## Decision

**Leave with the host.** Use one assembled answer for ordinary review.
Request ordered display events only when the disputed behaviour depends on
what appeared before cancellation. Tailor needs no renderer.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Print mode can include partial events in a structured stream. A final result may also contain the text. |
| [Codex](https://developers.openai.com/codex/app-server) | Message deltas arrive alongside item lifecycle notifications. |
| [OpenCode](https://opencode.ai/docs/build/client/) | Live-only subscriptions lose events during disconnection. Absence from a late stream is weak evidence. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Both split deltas plus a final result and a final-only response yielded one filtered answer per turn. |

## Consequences

A reviewer needs an item key, event order, final status and a rule for
reconciling overlapping output. Model emission and terminal display can occur
at different times.

If duplication exists only in the transcript, fix assembly. If an unsafe
claim appeared first in the actual display, test leading with the
qualification.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
