# ADR-0052: Combine findings by cause and scope

Status: Proposed

## Context

Several reports lack upgrade evidence. One runner dropped a result, another
operator denied access and a branch inherited its parent’s statement.

## Decision

**Use now.** Compare reviewed findings manually when the scope of a proposed
fix is uncertain. Collapse shared history and retries. Preserve contradictory
cases and attach the evidence that distinguishes each cause.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/config-reference) | Codex separates per-thread extraction from global consolidation and bounds the recent inputs. This permits a second pass over candidates. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Project memory can retain a useful local preference directly. A remembered preference cannot establish cross-project applicability. |
| [OpenCode](https://opencode.ai/docs/build/api) | Forks can contain the full parent history. Matching text across those copies may reflect a single original decision. |

## Consequences

A reviewer needs branch ancestry, decision IDs, relevant instruction
revisions, project boundaries and counterexamples. A conclusive single case
can justify a narrow fix. Repetition alone cannot justify broadening it.

In the [worked example](README.md#counting-independent-failures), six
apparent misses reduce to two distinct false claims with different remedies.
Split them. Automate grouping only if reviewers routinely miss relationships.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
