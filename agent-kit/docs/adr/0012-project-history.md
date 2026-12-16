# ADR-0012: Resolve the project and worktree before comparing incidents

Status: Proposed

## Context

Two repositories use the same migration skill. Only one mandates Alembic. A
combined search makes a local choice look universal.

## Decision

**Use now.** Scope review to the originating project, worktree and revision.
Broaden it explicitly when testing whether a cause transfers.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Working-directory paths shape transcript storage. Session lookup can extend beyond one directory. |
| [Codex](https://developers.openai.com/codex/cli/features) | Resume starts from repository context and supports wider local search. |
| [OpenCode](https://opencode.ai/docs/cli/tui) | Git worktrees belong to one project. The session picker can also narrow to the current directory. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Petai found the same history from a subdirectory but refused the old ID after a new worktree boundary appeared. |

## Consequences

Keep the source project key, checkout identity and revision. A path can be
reused after deletion. A move can change a path-derived key.

Map moved projects deliberately. If a local decision explains the difference,
preserve it locally and compare a second project before changing reusable
guidance.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
