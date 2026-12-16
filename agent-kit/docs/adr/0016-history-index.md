# ADR-0016: Keep derived search data disposable

Status: Proposed

## Context

A reviewer repeatedly scans a large history to find the last use of a retired
skill digest. An older scan still lists a deleted chat.

## Decision

**Defer.** Build a local metadata index only once repeat scans are costly.
Keep references to authorised evidence and make the index replaceable from
that evidence.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex state code](https://github.com/openai/codex/blob/main/codex-rs/state/src/lib.rs) | Rollout metadata is mirrored into SQLite with backfill support, allowing lookup separately from reading the raw rollout. |
| [OpenCode](https://opencode.ai/docs/cli/) | A source-owned database already supplies a query surface. Mirroring all its contents would duplicate data. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Direct local listing and per-ID reads work for a small collection without a catalogue. |

## Consequences

Require source ID, revision, skill digest, model when known, event offsets,
invalidation and deletion handling. Resolve permission again on access. Avoid
indexing full message bodies by default.

Compare indexed results against a direct scan after an append, revert and
withdrawal. Drop stale entries before using counts to justify a shared
correction.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
