# ADR-0022: Choose the smallest export that preserves the dispute

Status: Proposed

## Context

A contributor can supply a transcript but cannot provide access to the
originating machine. The disputed claim concerns a passing test.

## Decision

**Use now.** Accept a rendered excerpt for wording or timing if speaker and
order survive. Request structured events only if the missing detail changes
the finding.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | A plain-text export is convenient for a reader. Script interfaces expose structured messages and events. |
| [Codex](https://developers.openai.com/codex/app-server) | Read-only history calls can produce selected turn items without starting another inference. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | JSON export creates a portable session document. Sanitisation is a separate option. |

## Consequences

Keep origin, session revision, selected range, format, omissions and
permission to inspect. Record whether the export includes failed attempts and
result status.

A text claim proves what was said. Seek a matching test record before
concluding the test ran. Add an adapter when the same export repeatedly needs
manual reconstruction.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
