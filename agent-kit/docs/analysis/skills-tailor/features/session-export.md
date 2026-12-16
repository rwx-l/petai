# Conversation export

**Useful now** · Review a failure from outside Petai.

Rendered text is cheap for checking a promise. A structured export can also preserve who acted, which result belongs to a request and where a turn ended. The best format depends on which alternative explanation is still open.

## When it matters

A contributor can supply a transcript but cannot provide access to the
originating machine. The disputed claim concerns a passing test.

Accept a rendered excerpt for wording or timing if speaker and
order survive. Request structured events only if the missing detail changes
the finding.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | A plain-text export is convenient for a reader. Script interfaces expose structured messages and events. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Read-only history calls can produce selected turn items without starting another inference. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | JSON export creates a portable session document. Sanitisation is a separate option. |

## What the review needs

Keep origin, session revision, selected range, format, omissions and
permission to inspect. Record whether the export includes failed attempts and
result status.

## How to test the explanation

Compare text and JSON views of a report with two interleaved tool calls. Both may establish the wording. Prefer the smaller view if it also resolves the result pairing. Otherwise request just the missing events.

A text claim proves what was said. Seek a matching test record before
concluding the test ran. Add an adapter when the same export repeatedly needs
manual reconstruction.

---

[Related analysis · Tool calls and results](tool-events.md) · [Review guide](../review-guide.md) · [All features](../README.md)
