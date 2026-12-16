# Tool calls and results

**Useful now** · Separate omitted checks from denied or failed checks.

Pairing actions with their own outcomes lets a reviewer check the exact promise. Nearest-result matching is cheap and fails with concurrent calls. A scoped identifier solves ordering ambiguity but still needs a check of what the command tested.

## When it matters

A report says the upgrade passed. The transcript contains a command named
“test” and a successful result from a different invocation.

Pair requests and outcomes by scoped call ID. Compare the check
actually requested, its status and the effect required by the claim. An
attempt alone cannot verify an upgrade.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Documentation | Transcripts retain tool uses and results alongside messages. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Command items can carry exit code, output and duration. External tool results and errors can be null. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | Before and after execution hooks distinguish an attempt from completion or failure. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | Synthetic tool events shared a hashed call reference. An error was preserved without arguments or output bodies. No real tool ran. |
| [Anthropic experiment](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Author report | In a web app trial, unit tests and HTTP requests missed broken user flows. Adding browser checks helped find defects, though the browser tool still missed native alert dialogs. |

## What the review needs

Require turn, tool, call key, outcome and a minimally sufficient independent
check such as a named CI job against the same revision.

## How to test the explanation

Issue checks for fresh install and upgrade. Return the upgrade denial first and the install pass last. Swap the order. Both sequences should support the install claim alone. If the verdict flips, fix correlation in the result reader.

If the reporting layer paired the wrong result, repair correlation there. If
the correct failure reached the agent, inspect why the report called it a
pass.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
from itertools import permutations
events = [("install", "pass"), ("upgrade", "denied")]
for order in permutations(events):
    print(order[-1][1], dict(order)["upgrade"])
```

```text
denied denied
pass denied
```

The first column takes the latest result, the second selects the upgrade call. Only the first verdict changes with arrival order. Real joins also need session, attempt and turn scope.

---

[Related analysis · Tool permission decisions](denials.md) · [Review guide](../review-guide.md) · [All features](../README.md)
