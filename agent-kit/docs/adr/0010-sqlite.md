# ADR-0010: Read through the source that owns session state

Status: Proposed

## Context

A session appears in a database query but no command output appears alongside
it. Was the command never run?

## Decision

**Leave with the host.** Use a supported read or export boundary. Let the
producer choose transactional storage or append-only files. A table may hold
only a projection of the conversation.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/cli/) | The CLI exposes a SQLite database for inspection. Selecting only the relevant session reduces disclosure. |
| [Codex state code](https://github.com/openai/codex/blob/main/codex-rs/state/src/lib.rs) | Codex mirrors rollout metadata from JSONL into SQLite and supports backfill. Metadata alone cannot supply the original exchange. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | The documented local transcript is a per-session file with mixed event types. |
| [OpenCode v1.2.0 release](https://github.com/anomalyco/opencode/releases/tag/v1.2.0) | OpenCode moved flat files into one SQLite database on first run. Migration time depended on data size and machine speed. Retaining the old data left a downgrade path. |

## Consequences

Establish which source supplies events, the schema it exposes, its project
scope and a consistent point in time. Copying a live store creates migration
and consistency obligations.

Ask for the relevant result if the export omits it. Consider a read-only
database adapter only for recurring gaps with a supported schema and snapshot
boundary.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
