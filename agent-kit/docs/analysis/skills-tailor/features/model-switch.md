# Mid-session model switching

**Useful now** · Avoid blaming the final model for the first model's plan.

Switching can rescue an active task without showing which model would perform better independently. A per-call timeline separates the origin of an assumption from a later opportunity to challenge it.

## When it matters

One model planned a migration. A second model wrote the report after a
switch. The report silently retained an invalid assumption.

Locate who introduced the assumption and who had a reasonable
opportunity to correct it. Preserve inheritance across a switch. A shared
conversation cannot isolate relative model quality.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/settings) | Documentation | Switching with the model command changes the prompt cache. The following request can reread earlier context. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | A rerouting notification identifies the turn, source model, destination and reason when the service reroutes a request. |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | Switching applies from the next model call. Earlier decisions remain in session history. |

## What the review needs

Record the actual request sequence, model identity at each relevant action,
reason for switching and inherited state. If the change falls inside a turn
with only one final label, attribution remains uncertain.

## How to test the explanation

Give model B a plan from A with a hidden unresolved assumption, then label that assumption explicitly in a second handoff. If only the latter succeeds, test the handoff format. Compare A and B from clean starts before drawing capability conclusions.

Test an explicit handoff of unresolved assumptions before creating a
model-specific rule. Compare fresh runs for capability claims. A successful
rescue in a shared chat answers a different question.

---

[Related analysis · Model identity and token usage](model-usage.md) · [Review guide](../review-guide.md) · [All features](../README.md)
