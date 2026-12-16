# ADR-0049: Check what prior knowledge entered each run

Status: Proposed

## Context

A new skill passes only on the maintainer's machine. That account previously
discussed the exact expected answer.

## Decision

**Use now.** Record effective recall separately from permission to
contribute. Prefer an isolated run without recall when testing whether the
skill itself carries the requirement.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/memories) | Chat-level controls can exclude existing memories while leaving contribution a separate choice. |
| [Codex](https://developers.openai.com/codex/config-reference) | The use_memories setting governs injection. Store selection can differ between fresh and existing installations. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Local auto memory has a toggle. Required project instructions can still be loaded. One switch cannot be assumed to isolate every context source. |

## Consequences

Identify the client and scope, startup state, relevant note provenance where
permitted, and the remaining project instructions. Keep those instructions
equal across both trials.

If only the remembered version passes, check whether the requirement needs
project documentation or a skill clarification. Do not infer that every
installer received the fix.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
