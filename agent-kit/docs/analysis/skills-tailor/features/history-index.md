# Rebuildable history index

**Potential future use** · Speed repeated comparisons without preserving revoked text.

A secondary catalogue accelerates repeated joins by revision or model. It adds a second place where outdated facts can survive. An index of pointers reduces exposure, at the cost of reading the source again for a verdict.

## When it matters

A reviewer repeatedly scans a large history to find the last use of a retired
skill digest. An older scan still lists a deleted chat.

Build a local metadata index only once repeat scans are costly.
Keep references to authorised evidence and make the index replaceable from
that evidence.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex state code](https://github.com/openai/codex/blob/main/codex-rs/state/src/lib.rs) | Source code | Rollout metadata is mirrored into SQLite with backfill support, allowing lookup separately from reading the raw rollout. |
| [OpenCode](https://opencode.ai/docs/cli/) | Documentation | A source-owned database already supplies a query surface. Mirroring all its contents would duplicate data. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Test fixture | Direct local listing and per-ID reads work for a small collection without a catalogue. |

## What the review needs

Require source ID, revision, skill digest, model when known, event offsets,
invalidation and deletion handling. Resolve permission again on access. Avoid
indexing full message bodies by default.

## How to test the explanation

Append one turn, replace the final turn and withdraw a different chat. Compare each indexed query with a fresh scan after each operation. A faster query that returns withdrawn evidence is unusable.

Compare indexed results against a direct scan after an append, revert and
withdrawal. Drop stale entries before using counts to justify a shared
correction.

---

[Related analysis · Retention and deletion](retention.md) · [Review guide](../review-guide.md) · [All features](../README.md)
