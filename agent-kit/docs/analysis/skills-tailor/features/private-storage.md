# Private local storage

**Useful now** · Review one case without circulating a project archive.

Local inspection can keep identifiers out of a shared patch. A private copy is convenient for annotation but creates another retention obligation. Reading in place and writing a synthetic case is often sufficient.

## When it matters

An agent pasted a private path into its answer. Putting the transcript beside
a proposed skill patch would distribute the path to every contributor.

Use the source in place under the operator's account. Keep
references private and publish only an approved minimal example. A local file
still needs access controls.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Documentation | Claude records messages and tool activity as plaintext. A directory outside the repository can still hold sensitive content. |
| [Codex](https://developers.openai.com/codex/memories) | Documentation | Generated memories are local files and can contain information worth reviewing before sharing a home directory. |
| [OpenCode](https://opencode.ai/docs/cli/) | Documentation | The CLI can open its database. Copying it can expose sessions beyond the selected case. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Test fixture | Tests checked owner-only directories and files and rejected symlinks, traversal and relaxed permissions. |

## What the review needs

Require a trusted source location, restricted read access and a separate
decision about retention of derived notes. File modes cannot protect against
another process with the same identity.

## How to test the explanation

Replace the disputed paths with two fictitious paths that still share the same basename. If the ambiguity remains, publish only the approved example. If it disappears, keep the diagnosis local and qualify any shared conclusion.

If the path itself matters, substitute two synthetic paths with the same
relationship. If that changes the behaviour, limit review to the authorised
environment.

---

[Related analysis · Sanitised export](sanitised-export.md) · [Review guide](../review-guide.md) · [All features](../README.md)
