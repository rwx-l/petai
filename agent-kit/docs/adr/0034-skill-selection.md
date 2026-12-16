# ADR-0034: Test discovery independently of execution

Status: Proposed

## Context

Explicitly selecting the ticket skill produces a valid ticket. A natural
request to plan follow-up work never invokes it.

## Decision

**Use now.** Inspect the advertised descriptions, available alternatives and
invocation path. Compare a natural request with an explicit selection using
the same starting task.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | Users can invoke a skill directly. Descriptions also guide automatic discovery and can be shortened under context pressure. |
| [Codex](https://developers.openai.com/codex/skills) | The model sees a list before it reads the full selected instructions. |
| [OpenCode](https://opencode.ai/docs/skills/) | Advertised skills are loaded through a tool on demand. Visibility and loading are distinct steps. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | A synthetic skill request produced an error and an unknown revision. Explicit selection supplied content through a different path. |

## Consequences

A reviewer needs the candidate list as presented, trigger text, selection
mode, invocation result and competing descriptions. A list of installed
directories is insufficient.

If a description excludes a valid request, narrow the edit to the
description. Verify selection on the missed task and non-selection on a
neighbouring task. If both runs fail after loading, inspect the procedure.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
