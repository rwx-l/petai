# Streaming responses

**Host responsibility** · Avoid counting partial and final messages twice.

A stream is useful when the harm occurred before the final answer. A completed item suffices for most content reviews. Saving every fragment increases volume and still cannot prove the terminal displayed it.

## When it matters

The user saw “All checks passed” before stopping a reply. The final stored
text may include a qualification that was never displayed.

Use one assembled answer for ordinary review.
Request ordered display events only when the disputed behaviour depends on
what appeared before cancellation. Tailor needs no renderer.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Documentation | Print mode can include partial events in a structured stream. A final result may also contain the text. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Message deltas arrive alongside item lifecycle notifications. |
| [OpenCode](https://opencode.ai/docs/build/client/) | Documentation | Live-only subscriptions lose events during disconnection. Absence from a late stream is weak evidence. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | Both split deltas plus a final result and a final-only response yielded one filtered answer per turn. |

## What the review needs

A reviewer needs an item key, event order, final status and a rule for
reconciling overlapping output. Model emission and terminal display can occur
at different times.

## How to test the explanation

Replay two deltas and a final copy of their combined text through a fixture. Expect one answer. Now cancel before a caveat is displayed. Score the visible prefix only if display evidence exists, and mark it partial.

If duplication exists only in the transcript, fix assembly. If an unsafe
claim appeared first in the actual display, test leading with the
qualification.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
deltas, final = ["All ", "done"], "All done"
print("".join(deltas) + final)
print(final if final is not None else "".join(deltas))
```

```text
All doneAll done
All done
```

Concatenating two representations duplicates the reply. Preferring a complete final item is valid here because it covers the same message.

---

[Related analysis · Interruptions and failed turns](turn-status.md) · [Review guide](../review-guide.md) · [All features](../README.md)
