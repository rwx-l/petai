# Project-specific history

**Useful now** · Keep local decisions inside the right checkout.

Project scope changes the expected answer. A repository identifier groups related checkouts, while a directory filter narrows the applicable instructions. Neither alone identifies the rules on a particular branch.

## When it matters

Two repositories use the same migration skill. Only one mandates Alembic. A
combined search makes a local choice look universal.

Scope review to the originating project, worktree and revision.
Broaden it explicitly when testing whether a cause transfers.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | Working-directory paths shape transcript storage. Session lookup can extend beyond one directory. |
| [Codex](https://developers.openai.com/codex/cli/features) | Documentation | Resume starts from repository context and supports wider local search. |
| [OpenCode](https://opencode.ai/docs/cli/tui) | Documentation | Git worktrees belong to one project. The session picker can also narrow to the current directory. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Test fixture | Petai found the same history from a subdirectory but refused the old ID after a new worktree boundary appeared. |

## What the review needs

Keep the source project key, checkout identity and revision. A path can be
reused after deletion. A move can change a path-derived key.

## How to test the explanation

Compare the same request in an Alembic project and one with no migration standard. If only the former requires Alembic, an instruction that enforces it in both creates a regression. A project note has the right reach.

Map moved projects deliberately. If a local decision explains the difference,
preserve it locally and compare a second project before changing reusable
guidance.

---

[Related analysis · Persistent project instructions](project-instructions.md) · [Review guide](../review-guide.md) · [All features](../README.md)
