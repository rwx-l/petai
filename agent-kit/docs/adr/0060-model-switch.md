# ADR-0060: Attach model changes to the affected decision

Status: Proposed

## Context

One model planned a migration. A second model wrote the report after a
switch. The report silently retained an invalid assumption.

## Decision

**Use now.** Locate who introduced the assumption and who had a reasonable
opportunity to correct it. Preserve inheritance across a switch. A shared
conversation cannot isolate relative model quality.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/settings) | Switching with the model command changes the prompt cache. The following request can reread earlier context. |
| [Codex](https://developers.openai.com/codex/app-server) | A rerouting notification identifies the turn, source model, destination and reason when the service reroutes a request. |
| [OpenCode](https://opencode.ai/docs/build/api) | Switching applies from the next model call. Earlier decisions remain in session history. |

## Consequences

Record the actual request sequence, model identity at each relevant action,
reason for switching and inherited state. If the change falls inside a turn
with only one final label, attribution remains uncertain.

Test an explicit handoff of unresolved assumptions before creating a
model-specific rule. Compare fresh runs for capability claims. A successful
rescue in a shared chat answers a different question.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
