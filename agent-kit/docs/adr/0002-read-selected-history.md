# ADR-0002: Inspect selected history without starting a session

Status: Proposed

## Context

A maintainer wants to see why an agent revised a ticket three times.
First compare the request, ticket revisions and review comments. If they
show that a dependency changed between drafts, the revisions may be
justified. Read the conversation when the timing or reason is still unclear.
Reopening the conversation with a model can spend quota and
introduce new answers. It cannot recover missing historical evidence.

[Claude Code sessions](https://code.claude.com/docs/en/sessions) expose
local JSONL transcripts. A rendered export can omit structured details.
[Codex App Server](https://developers.openai.com/codex/app-server) can
page through stored turns without resuming a thread. [OpenCode](https://opencode.ai/docs/cli/)
uses SQLite and exposes [JSON session export and import](https://opencode.ai/docs/cli/commands).
Assuming every conversation is one file would tie Skills Tailor to one
storage layout.

## Decision

Read a selected project and conversation as a bounded sequence of events.
Keep the source authoritative. For Petai, read the [proposed JSONL format](https://github.com/rwx-l/petai/pull/20)
from a private local file when available. For a manual review, a selected
excerpt and the corresponding change can suffice. Record gaps explicitly.

| Capability | Use and requirements | When the choice changes |
| --- | --- | --- |
| Project history and automatic saving | Use the source project key, session ID and turn range now. A saved correction survives exit. Apply [eligibility rules](0003-control-history-use.md) before access. | When a checkout moves, require an explicit mapping before joining its old and new histories. Matching project names alone can mix unrelated work. |
| One file per conversation | Useful for local inspection, copying a permitted example and reading complete lines after a crash. Record the source revision or digest and the last complete record reviewed. | A fork, revert or resumed session can share earlier turns. Keep lineage and a stable source ID so that separate files do not inflate the number of failures. |
| Structured export and import | Prefer a reviewed export when a failure occurs outside Petai. Preserve source identity, event order and a list of omitted fields. | Add a format reader when examples recur. Importing a session into a live agent adds execution and compatibility risks with no benefit for inspection. |
| Paginated history API | Defer. It avoids large copies and can expose tool events missing from exports. It needs scoped access, stable cursors and a way to detect changes across pages. | Use it when a relevant conversation is too large to export or the exported record omits evidence. Never advance a cursor past unread events. |
| SQLite search and statistics | Defer a second store. A file scan is easy to inspect. A database adds migrations, stale results and deletion obligations. | When repeated searches by project, model and skill revision dominate review time, index those fields and source offsets. Rebuild from permitted sources, invalidate changed rows and remove deleted ones. |

## Consequences

A reviewer can investigate one incident without a running agent, credentials
or an always-on server. A truncated final line leaves the complete prefix
usable, with the tail marked incomplete. A missing turn, unknown event or
unsupported schema limits what the reviewer can conclude.

Keep resume, fork, archive, unarchive, revert, delete and file restoration
with the source application. They change the operator's working state.
Tailor needs to observe those boundaries when reconstructing an incident.
For example, a reverted answer in an older export may explain a correction
even when the active thread omits it. A missing branch stays unknown.
[Controlled experiments](0006-compare-skill-revisions.md) have a different
reason to create a fresh branch.
