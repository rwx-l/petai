# ADR-0018: Keep sensitive case material local and restricted

Status: Proposed

## Context

An agent pasted a private path into its answer. Putting the transcript beside
a proposed skill patch would distribute the path to every contributor.

## Decision

**Use now.** Use the source in place under the operator's account. Keep
references private and publish only an approved minimal example. A local file
still needs access controls.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Claude records messages and tool activity as plaintext. A directory outside the repository can still hold sensitive content. |
| [Codex](https://developers.openai.com/codex/memories) | Generated memories are local files and can contain information worth reviewing before sharing a home directory. |
| [OpenCode](https://opencode.ai/docs/cli/) | The CLI can open its database. Copying it can expose sessions beyond the selected case. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Tests checked owner-only directories and files and rejected symlinks, traversal and relaxed permissions. |

## Consequences

Require a trusted source location, restricted read access and a separate
decision about retention of derived notes. File modes cannot protect against
another process with the same identity.

If the path itself matters, substitute two synthetic paths with the same
relationship. If that changes the behaviour, limit review to the authorised
environment.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
