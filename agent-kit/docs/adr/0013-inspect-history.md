# ADR-0013: Inspect selected turns without resuming the agent

Status: Proposed

## Context

A user changes the requested storage format after seeing a draft. The final
diff makes the first answer look wrong.

## Decision

**Use now.** Read the original request, contested response and correction in
order. Start with the work item and diff when they establish the same
sequence. Opening a new inference cannot recover a missing historical turn.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | A rendered transcript supports reading the conversation. Structured interfaces preserve more distinctions for software. |
| [Codex](https://developers.openai.com/codex/app-server) | Thread metadata and stored turns can be read without resuming the thread. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Export yields a JSON document for offline examination. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | After removing the executable, the CLI test still listed the session and printed the stored records exactly. |

## Consequences

Require permission, speaker, event order, turn range and completion state.
Imported text is evidence and carries no authority to run instructions.

If the requirement first appeared after the answer, update the work. If the
earlier context is missing, ask for that specific excerpt before blaming the
procedure.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
