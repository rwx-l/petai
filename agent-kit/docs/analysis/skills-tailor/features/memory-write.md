# Memory contribution control

**Useful now** · Keep private work and evaluation answers out of future runs.

Contribution controls protect future work and keep evaluation answers out of later trials. Excluding a session from memory generation can preserve normal reading, but an independent log may still retain it.

## When it matters

An operator wants the agent to follow familiar conventions during a
confidential task. They do not want the task to inform later work.

Separate the right to consult existing notes, contribute a new
finding and publish a reusable change. Exclude evaluation answers from future
learning where the runtime permits it.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/memories) | Documentation | Per-chat controls distinguish using local memories from supplying material for later generation. |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | Disabling generation excludes newly created threads as inputs. This is a prospective control and gives no evidence of retroactive deletion. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Documentation | Claude can selectively record feedback while working. A memory toggle and transcript persistence govern different material. |

In Codex `memories.generate_memories` concerns new chats. A comparison that begins after the original chat started cannot assume this setting retroactively excludes it.

## What the review needs

Require explicit purpose, effective write settings and a record of which
derived material may persist. If controls are coupled, use isolation or
qualify the evaluation.

## How to test the explanation

Use a harmless unique marker in an isolated trial with contribution disabled. Inspect eligible inputs and generated notes after the normal processing window. A later recall is evidence of leakage somewhere. An absent recall alone cannot prove exclusion.

Use read-only familiarity on sensitive work where supported. For a clean test
disable both directions. If an answer entered later memory, repeat the
comparison in a clean environment.

---

[Related analysis · Memory read control](memory-read.md) · [Review guide](../review-guide.md) · [All features](../README.md)
