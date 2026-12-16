# Memory read control

**Useful now** · Detect an answer leaked from a previous correction.

Recall controls isolate what the current agent can draw on. A fresh conversation can still inherit the expected answer from earlier work. A separate profile provides stronger isolation when effective reads are unclear.

## When it matters

A new skill passes only on the maintainer's machine. That account previously
discussed the exact expected answer.

Record effective recall separately from permission to
contribute. Prefer an isolated run without recall when testing whether the
skill itself carries the requirement.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/memories) | Documentation | Chat-level controls can exclude existing memories while leaving contribution a separate choice. |
| [Codex](https://developers.openai.com/codex/config-reference) | Documentation | The use_memories setting governs injection. Store selection can differ between fresh and existing installations. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Documentation | Local auto memory has a toggle. Required project instructions can still be loaded. One switch cannot be assumed to isolate every context source. |

In Codex the relevant control is `memories.use_memories`. Record the effective profile and the chat override. Turning off contributions alone can still leave previous answers available.

## What the review needs

Identify the client and scope, startup state, relevant note provenance where
permitted, and the remaining project instructions. Keep those instructions
equal across both trials.

## How to test the explanation

Compare the original and edited skill with recall off and on. If both versions succeed only with recall on, the experiment supports the usefulness of memory. It provides no evidence that the edit carries the missing rule.

If only the remembered version passes, check whether the requirement needs
project documentation or a skill clarification. Do not infer that every
installer received the fix.

---

[Related analysis · Memory contribution control](memory-write.md) · [Review guide](../review-guide.md) · [All features](../README.md)
