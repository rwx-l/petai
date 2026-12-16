# Context compaction

**Useful now** · Identify a constraint lost during a long conversation.

The full transcript records what happened. The active context determines which information could influence the next action. An accessible summary permits direct inspection while an opaque replacement limits conclusions to behavioural differences.

## When it matters

The agent respects a no-deployment instruction for twenty turns and then
proposes deployment. The stored request still contains the prohibition.

Identify the context in force at the decision. Compare the
original constraint, applied summary, retained messages and any reloaded
rules before concluding the wording was weak.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Documentation | Automatic summaries make room for work but can lose detailed early instructions. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | A compaction request returns before completion. Turn and item events report progress. |
| [OpenCode](https://opencode.ai/docs/compaction/) | Documentation | A summary sits alongside recent verbatim context. A preserved transcript can therefore differ from active input. |
| [Anthropic experiment](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Author report | In a long-running coding experiment, compaction alone still allowed premature completion. Incremental tasks and durable progress artifacts helped carry state forward. |
| [OpenAI engineering report](https://openai.com/index/unrolling-the-codex-agent-loop/) | Author report | Early Codex compaction used a readable assistant summary. A later endpoint returned replacement items including opaque content. A reviewer may be unable to inspect exactly what survived. |

## What the review needs

A reviewer needs the transition point, summary version, visible tail and
evidence that the new context was applied. If the replacement is opaque,
compare behaviour on matched runs and leave exact omissions unconfirmed.

## How to test the explanation

Use a fixed task with an early prohibition and an unrelated late request. Compare the next decision with and without summarisation. If the prohibition remains visible in both, its disappearance cannot explain the failure. Check for competing instructions.

If the constraint disappeared, recover it at handoff or keep an enduring
project rule where it reloads. If it survived, look elsewhere. Compare a
short and a compacted run before choosing.

---

[Related analysis · Verbatim context retention](recent-context.md) · [Review guide](../review-guide.md) · [All features](../README.md)
