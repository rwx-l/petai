# ADR-0033: Resolve which local rules applied at the decision

Status: Proposed

## Context

The agent selected a project-specific test command in a monorepo. A reviewer
reading only the root instructions considers it wrong.

## Decision

**Use now.** Establish which guidance applied at the working path and time.
Compare that text with the goal and accepted project decisions before editing
shared instructions.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/memory) | CLAUDE.md can load at startup or when a nested directory is accessed. AGENTS.md handling depends on configuration and environment. |
| [Codex](https://developers.openai.com/codex/guides/agents-md) | Global guidance and a root-to-working-directory chain can include override files. Launch location changes the chain. |
| [OpenCode](https://opencode.ai/docs/instructions/) | Global and workspace AGENTS.md files supply conventions. The documented search boundary depends on the workspace location. |
| [OpenAI engineering report](https://openai.com/index/harness-engineering/) | A single expanding AGENTS.md crowded out relevant context and grew stale. The team switched to a short guide pointing into maintained documentation. |

## Consequences

Require working directory, file revisions, applicable scopes, precedence and
any evidence of actual loading or truncation. Today's tree alone cannot
establish the prior prompt.

If a rule sits in the wrong subtree, change its scope locally. Verify both
the affected path and a sibling where the rule should remain absent.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
