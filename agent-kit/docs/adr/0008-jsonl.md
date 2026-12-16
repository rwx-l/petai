# ADR-0008: Read complete events from versioned transcripts

Status: Proposed

## Context

A chat ends with a request to verify an upgrade. The last line is half an
answer. Did the agent claim success?

## Decision

**Use now.** Read a permitted JSONL source incrementally. A complete event is
the smallest readable unit. A complete turn also needs an outcome. Retain the
distinction when a process dies mid-write.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Each line may represent a message, tool event, request or metadata. Internal formats can change between releases. |
| [Codex recorder](https://github.com/openai/codex/blob/main/codex-rs/rollout/src/recorder.rs) | The recorder persists rollouts in JSONL. A rollout is richer than a list of typed prompts. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | JSON session export offers a different interchange format. Line parsing is unnecessary for this source. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | The torn-line test recovered the header and request, reported the incomplete tail and left the source untouched. |

## Consequences

A reader needs the source format, version, order, event type and a boundary
for the last valid record. Flag unrecognised events and gaps. Never silently
stitch across corruption.

Leave the outcome open if the reply is missing. Prefer a supported export if
a host's private schema keeps changing.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
