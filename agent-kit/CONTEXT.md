# Tailor glossary

[Developer guide](docs/ARCHITECTURE.md) · [Practice lab](docs/learnings/repeated-results.md) · [Command reference](docs/tailor.md)

## Conversations and evidence

| Term | What it means in Tailor |
| --- | --- |
| Project | The nearest Git checkout, or the working directory if there is no checkout. Each worktree has its own history. |
| Session | The host application's conversation. The host assigns its own session ID. |
| Chat | Tailor's archived copy of a session. Use its chat ID to look up evidence. |
| Record | One visible message, structured question or edit. Numbering starts at 1 in each chat. |
| Prefix | Everything from record 1 through a specified record, inclusive. |
| History gap | Tailor could not reliably match a resumed conversation to its archived prefix. |
| Gap | A project question about one expectation or behaviour. Its evidence can span multiple chats and its history retains earlier decisions. |
| Gap evidence | A verified quote linked to a chat and record. A copied handoff can point back to the same incident. |
| Bookmark | A historical pointer to one moment in a conversation. Existing pointers remain readable. |
| Anchor and focus | The saved quote location and the range shown when you open it. A focus of `[0, 4]` selects the first four characters. |

## Search

| Term | What it means in Tailor |
| --- | --- |
| Index | Search data that Tailor can recreate from archived records. |
| Passage | A slice of a record. Long records have overlapping slices so a phrase near a cut can still match. |
| Lexical search | SQLite's full-text search (FTS5) ranks passages by matching words. |
| Semantic search | A local encoder converts text to numbers. Tailor uses compact binary vectors to find candidates, then compares the more precise vectors. |
| Hybrid search | Combines word and vector matches. Can fall back to words when the encoder is unavailable. |
| Preflight | A lookup before a host reply. The host can include short, potentially relevant excerpts in the model request. |

## Background work and human review

| Term | What it means in Tailor |
| --- | --- |
| Review job | A queued request to find observations in a completed reply. It can create gaps or add evidence to earlier ones. Some replies add nothing. |
| Worker | A separate process that handles indexing and review jobs. |
| Lease | A time-limited claim on a job. It lets another worker recover work after a crash. |
| Checkpoint | A completed section of a long review. A retry can reuse it when the job and reviewer input match. |
| Rating | Local feedback that changes bookmark priority or visibility. Similar labels can affect ordering across projects. |
| Inspection | A finding and reason saved after someone reviews a bookmark. Resolving it removes it from the pending list. |
| Skill | Instructions an agent can follow. Today's skill text alone cannot show which version an earlier agent received. |
