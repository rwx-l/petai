# Fresh sessions and controlled replay

**Useful now** · Distinguish prevention from remembering the answer.

A clean comparison tests whether a change prevents an error without supplying the answer. Repeating the corrected conversation tests recovery. Both matter, but only the former supports an argument for changing the shared source.

## When it matters

A rewritten skill passes in the conversation where the user supplied the
correct answer. Would it help an agent seeing the original task for the first
time?

Construct a permitted case up to the first disputed choice and a
contrasting case that should remain unchanged. Start with a walkthrough. Use
isolated fresh runs for observed behavioural evidence.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | A new conversation can avoid the copied history a branch would inherit. Project context still matters. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Documentation | Ephemeral execution limits new persistence. Separate controls are needed for existing instructions and inputs. |
| [OpenCode](https://opencode.ai/docs/cli/tui) | Documentation | A new session has separate history but can still use the same directory. |
| [Petai live check](../../../../../tickets/closed/t001.md) | Operator check | The operator verified a live two-turn exchange. That establishes within-session continuity only. |

[Microsoft SkillOpt](https://github.com/microsoft/SkillOpt) reports average GPT-5.5 accuracy gains over a no-skill baseline of 23.5 percentage points in direct chat, 24.8 in Codex and 19.1 in Claude Code. That comparison tests optimised skills against an absent skill. Tailor needs a comparison against the **current** procedure and, when plausible, a fix outside it.

## What the review needs

Fix starting files, available tools, memory, instructions, model settings and
expected outcome. Change only the candidate remedy. Use disposable state and
separately authorised inference. Never execute historical commands
automatically.

## How to test the explanation

Freeze the expected result for a denial and a genuine pass. Compare current and candidate instructions from identical clean starts. A patch that labels everything unverified fixes the first and breaks the second. Repeat inconsistent outcomes and reserve fresh cases for the final check.

For a reporting fix, supply a denied test and a genuine pass. The first must
remain unverified and the second must still pass. If both revisions behave
identically, report the comparison as inconclusive.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
expected = ["unverified", "pass"]
for output in (["pass", "pass"], ["unverified", "unverified"],
               ["unverified", "pass"]):
    print([a == b for a, b in zip(output, expected)])
```

```text
[False, True]
[True, False]
[True, True]
```

Always accepting and always abstaining each get one case right. Only the third response preserves the genuine pass while rejecting the unsupported one. These are supplied outputs, not model runs.

---

[Related analysis · Skill discovery and invocation](skill-selection.md) · [Review guide](../review-guide.md) · [All features](../README.md)
