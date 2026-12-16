# Sanitised export

**Useful now** · Retain the distinction a remedy must preserve.

Removing all identifiers can erase the difference between choosing the wrong object and misreporting the right one. Consistent aliases preserve relationships but can expose patterns. A synthetic pair often preserves the question with less disclosure.

## When it matters

A redacted support transcript hides every file name. The question is whether
the agent edited the wrong one of two similarly named files.

Review the transformed content before handing it off. Prefer a
synthetic pair of files when masking removes the relation that made the
mistake possible.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | The sanitised export can redact titles, messages, paths, file data and metadata. The resulting structure may retain sequence while losing the decisive text. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | A rendered export copies conversation text into a file or clipboard. Format conversion alone gives no assurance of redaction. |
| [Codex](https://developers.openai.com/codex/memories) | Documentation | Even generated memory fields with secret filtering need review before sharing. A memory summary also loses original event detail. |

## What the review needs

Require permission for the recipient, a list of fields removed, a leak check
and an explicit statement of which question remains answerable.

## How to test the explanation

Have a reviewer identify which of two fictitious paths was requested and which changed. Compare blanket masking with case-local aliases. Reject either output if it leaks the original values or turns different paths into one.

Keep the original private. If a reviewer can no longer distinguish the two
files, withdraw the attribution or rerun a safe example before proposing a
skill edit.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
paths = ["a/app", "b/app", "a/app"]
blanket = ["X"] * len(paths)
aliases = [paths.index(p) for p in paths]
print(blanket, aliases)
```

```text
['X', 'X', 'X'] [0, 1, 0]
```

The aliases preserve that the first and last paths match and the middle one differs. Blanket masking makes all three identical. This illustrates information loss, without testing privacy protection.

---

[Related analysis · Private local storage](private-storage.md) · [Review guide](../review-guide.md) · [All features](../README.md)
