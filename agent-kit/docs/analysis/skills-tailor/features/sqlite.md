# SQLite session storage

**Host responsibility** · Avoid mistaking an index for a complete transcript.

Transactions can keep related records consistent during writes. A database reader buys precise queries at the cost of following the producer’s schema. An export avoids that dependency when it preserves the evidence in dispute.

## When it matters

A session appears in a database query but no command output appears alongside
it. Was the command never run?

Use a supported read or export boundary. Let the
producer choose transactional storage or append-only files. A table may hold
only a projection of the conversation.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/cli/) | Documentation | The CLI exposes a SQLite database for inspection. Selecting only the relevant session reduces disclosure. |
| [Codex state code](https://github.com/openai/codex/blob/main/codex-rs/state/src/lib.rs) | Source code | Codex mirrors rollout metadata from JSONL into SQLite and supports backfill. Metadata alone cannot supply the original exchange. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | The documented local transcript is a per-session file with mixed event types. |
| [OpenCode v1.2.0 release](https://github.com/anomalyco/opencode/releases/tag/v1.2.0) | Release note | OpenCode moved flat files into one SQLite database on first run. Migration time depended on data size and machine speed. Retaining the old data left a downgrade path. |

## What the review needs

Establish which source supplies events, the schema it exposes, its project
scope and a consistent point in time. Copying a live store creates migration
and consistency obligations.

## How to test the explanation

Take one session with a known tool failure. Compare its metadata row, exported events and supported detailed read at the same revision. If only the detailed read contains the failure, request that view before investing in SQL access.

Ask for the relevant result if the export omits it. Consider a read-only
database adapter only for recurring gaps with a supported schema and snapshot
boundary.

---

[Related analysis · Rebuildable history index](history-index.md) · [Review guide](../review-guide.md) · [All features](../README.md)
