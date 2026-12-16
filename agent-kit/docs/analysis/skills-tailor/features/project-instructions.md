# Persistent project instructions

**Useful now** · Prevent local policy from leaking into a shared skill.

Scoped guidance supplies the local definition of a correct action. A short project map makes details discoverable, while loading every rule can bury the relevant one. The distinction matters when one checkout behaves differently from another.

## When it matters

The agent selected a project-specific test command in a monorepo. A reviewer
reading only the root instructions considers it wrong.

Establish which guidance applied at the working path and time.
Compare that text with the goal and accepted project decisions before editing
shared instructions.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/memory) | Documentation | CLAUDE.md can load at startup or when a nested directory is accessed. AGENTS.md handling depends on configuration and environment. |
| [Codex](https://developers.openai.com/codex/guides/agents-md) | Documentation | Global guidance and a root-to-working-directory chain can include override files. Launch location changes the chain. |
| [OpenCode](https://opencode.ai/docs/instructions/) | Documentation | Global and workspace AGENTS.md files supply conventions. The documented search boundary depends on the workspace location. |
| [OpenAI engineering report](https://openai.com/index/harness-engineering/) | Author report | A single expanding AGENTS.md crowded out relevant context and grew stale. The team switched to a short guide pointing into maintained documentation. |

## What the review needs

Require working directory, file revisions, applicable scopes, precedence and
any evidence of actual loading or truncation. Today's tree alone cannot
establish the prior prompt.

## How to test the explanation

Run the same planning example in a subtree with a local migration convention and in a sibling without it. Check which rules actually load. If both receive the local rule, repair scope before revising the shared procedure.

If a rule sits in the wrong subtree, change its scope locally. Verify both
the affected path and a sibling where the rule should remain absent.

---

[Related analysis · Project-specific history](project-history.md) · [Review guide](../review-guide.md) · [All features](../README.md)
