# ADR-0030: Match each attempted action to its result

Status: Proposed

## Context

A report says the upgrade passed. The transcript contains a command named
“test” and a successful result from a different invocation.

## Decision

**Use now.** Pair requests and outcomes by scoped call ID. Compare the check
actually requested, its status and the effect required by the claim. An
attempt alone cannot verify an upgrade.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Transcripts retain tool uses and results alongside messages. |
| [Codex](https://developers.openai.com/codex/app-server) | Command items can carry exit code, output and duration. External tool results and errors can be null. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Before and after execution hooks distinguish an attempt from completion or failure. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Synthetic tool events shared a hashed call reference. An error was preserved without arguments or output bodies. No real tool ran. |
| [Anthropic experiment](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | In a web app trial, unit tests and HTTP requests missed broken user flows. Adding browser checks helped find defects, though the browser tool still missed native alert dialogs. |

## Consequences

Require turn, tool, call key, outcome and a minimally sufficient independent
check such as a named CI job against the same revision.

If the reporting layer paired the wrong result, repair correlation there. If
the correct failure reached the agent, inspect why the report called it a
pass.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
