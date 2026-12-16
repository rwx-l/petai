# Pre-transmission sanitisation

**Useful now** · Determine whether a required fact survived filtering.

A prompt filter acts early enough to change what the agent can know. Filtering the assembled request also covers material added later if the hook actually runs on that path. Neither a saved transcript nor a hook name proves dispatch coverage.

## When it matters

A model omitted a host-specific step. The user supplied the hostname, but an
upstream filter may have removed the entire line.

Compare the allowed form of the submitted request with the
effective input at the relevant dispatch. Filter any new Tailor review
request separately. A clean transcript cannot establish what left the
machine.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | Admission edits affect saved input. Separate context hooks can change the assembled request including tool continuations. Summaries and titles have distinct hooks. |
| [Codex](https://developers.openai.com/codex/hooks) | Documentation | Request hooks observe attempts. Their output cannot rewrite context or stop transmission. |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Documentation | Submission hooks can reject or supplement a prompt. That is insufficient evidence of whole-request filtering. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | A private span and token were replaced in the prompt seen by a CLI double. This checks the SDK boundary only. |

## What the review needs

Require a permitted destination, input categories, transformation policy and
coverage of attachments, tools, retries and auxiliary calls. Unknown coverage
rules out assurances about the complete request.

## How to test the explanation

Send distinct synthetic markers through user text, an attachment and a tool continuation into a local test double. Check each path again on retry. If only the first marker is absent, limit the coverage claim to user text and correct the uncovered path.

If the filter discarded the routing distinction, preserve an approved alias
or request a synthetic case. Verify the distinction at dispatch before
strengthening the skill.

---

[Related analysis · Pre-storage sanitisation](storage-filter.md) · [Review guide](../review-guide.md) · [All features](../README.md)
