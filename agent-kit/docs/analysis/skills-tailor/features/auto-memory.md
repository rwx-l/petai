# Automatic memory

**Useful now** · Identify a stale assumption imported from another task.

Memory offers a competing explanation for a confident but outdated answer. A recalled preference can improve continuity in the same project and mislead a new one. A reviewed project instruction is easier to audit for a durable requirement.

## When it matters

The agent keeps proposing a simulator first. Last month's prototype required
one, but the current goal is a usable live integration.

Check for prior memory when it could explain the choice. Keep
automatic write-back outside Tailor. Decide whether a remembered preference
still applies before considering a reusable change.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/memory) | Documentation | Local auto memory can save feedback, project notes and preferences selectively. Only a bounded portion of its main index loads at startup. |
| [Codex](https://developers.openai.com/codex/memories) | Documentation | Eligible chats can generate local memory later in the background. Local memories are off by default and project rules have separate guidance. |
| [OpenCode](https://opencode.ai/docs/instructions/) | Documentation | Persistent project instructions supply a documented alternative. This source does not establish equivalent automatic learning in OpenCode. |

The [Codex memory reference](https://developers.openai.com/codex/memories) describes different stores for existing and fresh profiles. A clean checkout with the same home directory can still inherit prior work.

## What the review needs

A reviewer needs the relevant local note or permitted description, validity
period, scope and evidence it was available then. A note discovered today may
postdate the incident.

## How to test the explanation

Compare identical starting tasks with a dated prototype note present and absent. If the mistake follows the note, revise its scope or validity. If the note was first written after the answer, exclude it as a cause.

Correct a stale project memory at its source. If no evidence shows that it
influenced the decision, keep it as a hypothesis. Compare a fresh run without
recall if warranted.

---

[Related analysis · Memory read control](memory-read.md) · [Review guide](../review-guide.md) · [All features](../README.md)
