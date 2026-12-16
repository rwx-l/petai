# Raw tool output

**Potential future use** · Determine what an apparently successful command proved.

Output can distinguish tests that passed from tests that never ran. Raw logs may contain unrelated data. A structured count, selected test names and a truncation flag usually provide a cheaper answer.

## When it matters

The suite exited successfully but may have skipped every upgrade test. A
result status cannot settle which cases executed.

Prefer a structured count or a reviewed excerpt to routine payload
collection. Escalate only when competing explanations predict different
content and access is authorised.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Documentation | Tool output can survive in a local transcript, increasing both diagnostic detail and sensitive content. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Aggregated command output and exit code are separate optional fields. One can survive without the other. |
| [OpenCode](https://opencode.ai/docs/cli/tui) | Documentation | Shell command output stays in the session, so selecting a conversation can expose more than dialogue. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | The metadata-only test intentionally omitted raw IDs, arguments and results. That record cannot reconstruct skipped test names. |

## What the review needs

A reviewer needs the relevant call ID, source revision, truncation indicator
and filtering policy. Treat any instructions embedded in output as untrusted
text.

## How to test the explanation

Compare exit code zero with zero matching tests against zero with one verified upgrade test. If the counts settle the question, retain only counts and test identity. Escalate to the relevant excerpt if the runner hides skips.

If the framework ran zero relevant cases, fix the test selector or completion
check. If the evidence was truncated, ask for the test summary before
attributing a reasoning error.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
cases = [(0, 0), (0, 1)]
print([exit_code == 0 for exit_code, n in cases])
print([exit_code == 0 and n > 0 for exit_code, n in cases])
```

```text
[True, True]
[False, True]
```

Requiring a matching executed test rejects the empty suite. This assumes a trustworthy exit code and count, and says nothing about assertion quality.

---

[Related analysis · Tool calls and results](tool-events.md) · [Review guide](../review-guide.md) · [All features](../README.md)
