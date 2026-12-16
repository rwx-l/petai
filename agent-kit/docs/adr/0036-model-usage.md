# ADR-0036: Attribute each observation to the execution that produced it

Status: Proposed

## Context

A shorter skill appears cheaper. The second run used cached input and a
different model for its final answer.

## Decision

**Use now.** Record the actual model and runtime for the disputed decision
where available. Keep usage broken down by source and unit. Compare cost only
after establishing equivalent outcomes.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/costs) | Usage reporting helps locate consumption. Long conversations can repeatedly include earlier context. |
| [Codex](https://developers.openai.com/codex/noninteractive) | Turn completion can include input, cached input and output counts. These measure different work. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Statistics group activity by project and model. A project total cannot identify the author of one action. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Tests recovered model and token fields when supplied and preserved missing usage as an empty mapping. |

## Consequences

Require model identifier, relevant settings, task boundary, provider
accounting semantics and cache visibility. A configured alias can resolve
differently over time. Unknown consumption stays unknown.

If the apparent saving disappears with equivalent cache and model conditions,
withdraw the efficiency claim. Retain a shorter rule only if its behaviour
also holds up.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
