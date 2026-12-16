# Conversation forking

**Potential future use** · Test a different response without leaking the correction.

A fork preserves hard-to-recreate context but may inherit the solution, permissions and earlier mistakes. A fresh case costs more preparation and gives tighter control over what the agent knows.

## When it matters

Three branches repeat the same mistake from their shared parent. An
experimental branch made after the correction succeeds immediately.

Identify shared ancestry now. Use a host fork for experiments only
when earlier interaction is essential and a fresh isolated example cannot
reproduce it.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | A branch copies history. In-process branching can carry temporary permissions while a separate process requires reapproval. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | A fork can include history through a chosen last turn and may be ephemeral. Parent identity can be returned. |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | A fork can copy history before a specified message. Omitting that boundary copies the full history. |

## What the review needs

Require parent identity, exact inclusion boundary, equal workspace snapshots,
comparable permissions and isolated memory. Check inclusive versus exclusive
boundaries before comparing.

## How to test the explanation

Fork just before and just after the operator explains the correct answer. If only the later branch succeeds, it demonstrates responsiveness to feedback. It gives no evidence of independent prevention. Check the earlier branch against a fresh fixture.

Count the shared failure once. If success disappears before the correction,
the later fork had the answer. Verify the proposed remedy again from the
uncontaminated point.

---

[Related analysis · Fresh sessions and controlled replay](fresh-replay.md) · [Review guide](../review-guide.md) · [All features](../README.md)
