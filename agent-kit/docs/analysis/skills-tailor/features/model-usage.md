# Model identity and token usage

**Useful now** · Separate changed conditions from changed guidance.

Usage explains cost and can expose a changed execution path. Total tokens confound cache state, output length and repeated attempts. Comparing equivalent successful decisions gives a more useful cost measure.

## When it matters

A shorter skill appears cheaper. The second run used cached input and a
different model for its final answer.

Record the actual model and runtime for the disputed decision
where available. Keep usage broken down by source and unit. Compare cost only
after establishing equivalent outcomes.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/costs) | Documentation | Usage reporting helps locate consumption. Long conversations can repeatedly include earlier context. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Documentation | Turn completion can include input, cached input and output counts. These measure different work. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | Statistics group activity by project and model. A project total cannot identify the author of one action. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | Tests recovered model and token fields when supplied and preserved missing usage as an empty mapping. |

## What the review needs

Require model identifier, relevant settings, task boundary, provider
accounting semantics and cache visibility. A configured alias can resolve
differently over time. Unknown consumption stays unknown.

## How to test the explanation

Pair runs by task and actual model. Keep a cold pair and a warmed pair. If savings appear only in the warmed pair, report a caching observation. If either shorter run loses a required check, the saving does not justify adoption.

If the apparent saving disappears with equivalent cache and model conditions,
withdraw the efficiency claim. Retain a shorter rule only if its behaviour
also holds up.

---

[Related analysis · Per-request retry diagnostics](retry-events.md) · [Review guide](../review-guide.md) · [All features](../README.md)
