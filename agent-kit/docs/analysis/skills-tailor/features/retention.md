# Retention and deletion

**Useful now** · Keep expired material out of future findings.

Expiry limits what a reviewer may still use. A source pointer simplifies withdrawal, while copied excerpts and model-generated notes need their own tracking. A conclusion can survive when independent permitted evidence still supports it.

## When it matters

A case is deleted after an investigation. An index still retrieves the
excerpt and an unpublished recommendation depends on it.

Stop using withdrawn evidence, remove local derived copies and
flag affected conclusions for review. Leave deletion of the source to its
owner. Treat archival separately.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | Retention can age out transcripts. Project purge and removal of a background process have different effects. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Thread deletion covers active or archived threads and their spawned descendants. Unarchiving cannot restore a deleted thread. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | Session deletion also removes child sessions. |

## What the review needs

Require a link from each retained excerpt, index row and dependent finding
back to its source. Track scope changes and expiry without retaining the
withdrawn text itself. External copies may be irretrievable.

## How to test the explanation

Withdraw the only source supporting one finding and one of two independent sources supporting another. The first loses support. Reassess the second against its remaining evidence and remove any text derived solely from the withdrawn source.

Re-establish the case from independent permitted evidence or mark it
unsupported. A synthetic regression test can remain useful if it contains no
withdrawn material and has independent justification.

---

[Related analysis · Rebuildable history index](history-index.md) · [Review guide](../review-guide.md) · [All features](../README.md)
