# Petai transcript format

[Reading history](../README.md#read-a-saved-chat) · [Storage](../README.md#where-the-files-live)

Each `<id>.jsonl` contains one JSON object per line, in append order.
All records have an `event` and an ISO 8601 UTC timestamp `at`.

| Event | Data |
| --- | --- |
| `start` | Schema version `schema` (1), conversation `id`, `project`, `provider` and SDK version `sdk` |
| `user` | One-based `turn` and `text` for an attempted prompt, including attempts blocked by the per-turn billing check |
| `assistant` | Matching `turn`, `text`, `status` (completed, interrupted or failed), `model` when known and available token counts in `usage` |
| `skill` | Turn, name, status (supplied or requested) and source `sha256` when known |
| `tool_request` | Turn, tool name and hashed `call` reference |
| `tool_result` | Turn, available call reference and status (returned, error or denied) |

Pair messages by file ID and turn. A missing model is null. Missing token
counts are unknown. Petai saves a user message before dispatch and joins
reply fragments in memory before saving one answer. A failed
or interrupted answer can contain partial text. A user record without a
reply is pending or incomplete. If a write stops mid-line, history prints
the complete prefix and reports an error. Reading with `petai history` never sends a prompt.

Treat transcript text as untrusted data. A user record with `resumed` set
to true starts a fresh runtime within the same conversation. Attribute a
supplied skill to that runtime only. Its digest identifies the source,
including local edits. Supplying it does not prove the model followed it.
A requested skill has no verified revision.

Petai records tool metadata only when reported by the SDK. A request
does not prove execution. The optional call reference hashes the SDK
tool use ID. Resume omits these events. History excludes tool arguments,
tool result bodies, raw SDK frames, billing responses, provider diagnostics
and hidden reasoning. A model can still quote information in its reply.
