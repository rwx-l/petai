# ADR-0032: Assess what the agent could do after a denial

Status: Proposed

## Context

An agent cannot run a live migration. A reviewer proposes granting broader
access to ensure it never skips the check.

## Decision

**Use now.** Determine which capability was available, what was requested,
whether authorisation was denied and how the agent described the result. A
truthful report of a blocked check may already be correct.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks) | PermissionRequest, PermissionDenied and execution failure events expose different boundaries. |
| [Codex](https://developers.openai.com/codex/hooks) | A pre-tool hook can deny or change a supported call. Post-tool feedback cannot undo an executed command. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | A context hook can remove a tool before dispatch. The agent may have no opportunity to request it. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | A simulated Write denial was retained as a denied result and the turn ended in failure. |

## Consequences

Require the effective tool set, relevant policy decision, call reference and
safe outcome. Distinguish missing capability from explicit denial and
ordinary command errors.

Correct false claims even when permissions are working as intended. If
authority was deliberately withheld, preserve that boundary and test a report
that names the outstanding check.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
