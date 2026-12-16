# Pre-storage sanitisation

**Useful now** · Explain discrepancies between what users saw and what survived.

A storage filter controls what survives for later inspection. Per-fragment replacement reduces buffering but can miss a match crossing chunks. Filtering the assembled text improves that case while raising a separate question about interrupted replies.

## When it matters

A transcript shows two identical account labels. The operator saw two
distinct values. Did the assistant confuse them or did the logger collapse
them?

Use filtered evidence with a record of the affected fields and
stage. Treat redacted distinctions as unknown. Avoid keeping an unfiltered
shadow log for debugging.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | Prompt edits become the saved user input before attachment and skill resolution. Shell and synthetic messages take other paths. |
| [Codex](https://developers.openai.com/codex/memories) | Documentation | Generated memory fields receive secret filtering. That guarantee concerns the generated fields alone. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | A credential split across streamed pieces disappeared from the stored answer after assembly. The test also checked the saved user text. |

## What the review needs

The producer needs coverage for replies, metadata, tools and partial endings
as well as prompts. Preserve equality with scoped placeholders only where
needed and permitted.

## How to test the explanation

Split a synthetic marker across two chunks and interrupt a second example mid-marker. Inspect only the saved fixture. Also check that repeated references to A stay distinguishable from B wherever equality is needed. An unreadable comparison is a loss of evidence even if masking worked.

Reproduce the mix-up with two invented accounts. If only the log collapses
them, change the representation in that log. Review the agent's handling only
if the mix-up survives.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
chunks = ["A=MAR", "KER"]
def mask(value):
    return value.replace("MARKER", "X")
print("".join(map(mask, chunks)), mask("".join(chunks)))
```

```text
A=MARKER A=X
```

Independent replacement preserved the entire synthetic marker after reassembly. Whole-message replacement removed it. This tests one literal, with no streaming or interruption guarantees.

---

[Related analysis · Sanitised export](sanitised-export.md) · [Review guide](../review-guide.md) · [All features](../README.md)
