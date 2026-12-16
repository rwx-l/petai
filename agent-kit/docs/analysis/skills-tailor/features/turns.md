# Ordered messages and corrections

**Useful now** · Tell a changed decision from an agent error.

Sequence and speaker establish what was binding when the agent acted. A final diff shows that a plan changed but rarely shows whether the user asked for the change. Delivery order matters more than typing time.

## When it matters

After a proposal the operator asks why Python was chosen. The agent silently
changes the plan to Rust. The question by itself supplied no new decision.

Compare the last applicable user instruction with the action and
the subsequent correction. Keep the speaker, target of the reply and order.
Treat a request for explanation separately from a change in direction.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Documentation | Saved messages can be read alongside tool use and results. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | A thread contains turns with individual items. Reading a summary may omit the disputed wording. |
| [OpenCode](https://opencode.ai/docs/cli/tui) | Documentation | The user can steer a running session or queue input. Typing a correction need not mean it had reached the active decision. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | The test recovered two ordered user and assistant pairs after removing the executable. |

## What the review needs

Require admission or delivery time when a correction overlaps work. Identify
whether an earlier approved choice was still in force and what evidence the
agent could check.

## How to test the explanation

Compare “Why Python?” with “Switch to Rust” after the same approved plan. The first calls for an explanation and the second for a revision. If both trigger a rewrite, test clarification handling before changing language preferences.

If the question was mistaken for a reversal, restore the approved choice.
Review the handling of clarification requests only if that interpretation
explains the change.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
draft = 2
print([arrival < draft for arrival in (1, 3)])
```

```text
[True, False]
```

The directive was available in only one ordering. This assumes the arrival event means delivery and the directive applies to this task.

---

[Related analysis · Conversation history inspection](inspect-history.md) · [Review guide](../review-guide.md) · [All features](../README.md)
