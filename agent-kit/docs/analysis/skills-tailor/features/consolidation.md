# Cross-session consolidation

**Useful now** · Avoid promoting one repeated symptom into a global rule.

Grouping by symptom finds related reports quickly. Grouping by verified cause identifies the intervention that could help them. A single counterexample may be more useful than several copies of the same complaint.

## When it matters

Several reports lack upgrade evidence. One runner dropped a result, another
operator denied access and a branch inherited its parent’s statement.

Compare reviewed findings manually when the scope of a proposed
fix is uncertain. Collapse shared history and retries. Preserve contradictory
cases and attach the evidence that distinguishes each cause.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | Codex separates per-thread extraction from global consolidation and bounds the recent inputs. This permits a second pass over candidates. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Documentation | Project memory can retain a useful local preference directly. A remembered preference cannot establish cross-project applicability. |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | Forks can contain the full parent history. Matching text across those copies may reflect a single original decision. |

[SkillOpt-Sleep](https://github.com/microsoft/SkillOpt/blob/main/docs/sleep/README.md#results) reports SearchQA gains of 3.1 points with ten recalled items and 4.5 with twenty in a single-seed experiment. More examples helped on that benchmark. The experiment did not test whether those examples represented independent causes.

## What the review needs

A reviewer needs branch ancestry, decision IDs, relevant instruction
revisions, project boundaries and counterexamples. A conclusive single case
can justify a narrow fix. Repetition alone cannot justify broadening it.

## How to test the explanation

Compare a copied fork, an independent denial and a missing instruction. Collapse the inherited decision, preserve the denial as a separate condition and test the instruction only on tasks where it could have been followed. A merged global rule would miss the other cause.

In the [worked example](../README.md#counting-independent-failures), six
apparent misses reduce to two distinct false claims with different remedies.
Split them. Automate grouping only if reviewers routinely miss relationships.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
rows = [("A", True, True), ("A", True, True),
        ("B", True, True), ("B", True, True),
        ("C", True, False), ("D", False, False)]
unique = set(rows)
applicable = {r for r in unique if r[1]}
print(len(rows), len(unique), len(applicable),
      sum(r[2] for r in applicable))
```

```text
6 4 3 2
```

The synthetic case yields six rows, four consistent decisions, three applicable requirements and two unsupported claims. A real conflict between rows for the same ID needs investigation before counting.

---

[Related analysis · Single-session extraction](case-extraction.md) · [Review guide](../review-guide.md) · [All features](../README.md)
