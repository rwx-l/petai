# ADR-0048: Treat remembered preferences as possible influences

Status: Proposed

## Context

The agent keeps proposing a simulator first. Last month's prototype required
one, but the current goal is a usable live integration.

## Decision

**Use now.** Check for prior memory when it could explain the choice. Keep
automatic write-back outside Tailor. Decide whether a remembered preference
still applies before considering a reusable change.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/memory) | Local auto memory can save feedback, project notes and preferences selectively. Only a bounded portion of its main index loads at startup. |
| [Codex](https://developers.openai.com/codex/memories) | Eligible chats can generate local memory later in the background. Local memories are off by default and project rules have separate guidance. |
| [OpenCode](https://opencode.ai/docs/instructions/) | Persistent project instructions supply a documented alternative. This source does not establish equivalent automatic learning in OpenCode. |

## Consequences

A reviewer needs the relevant local note or permitted description, validity
period, scope and evidence it was available then. A note discovered today may
postdate the incident.

Correct a stale project memory at its source. If no evidence shows that it
influenced the decision, keep it as a hypothesis. Compare a fresh run without
recall if warranted.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
