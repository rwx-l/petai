# ADR-0021: Check what crossed each model boundary

Status: Proposed

## Context

A model omitted a host-specific step. The user supplied the hostname, but an
upstream filter may have removed the entire line.

## Decision

**Use now.** Compare the allowed form of the submitted request with the
effective input at the relevant dispatch. Filter any new Tailor review
request separately. A clean transcript cannot establish what left the
machine.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Admission edits affect saved input. Separate context hooks can change the assembled request including tool continuations. Summaries and titles have distinct hooks. |
| [Codex](https://developers.openai.com/codex/hooks) | Request hooks observe attempts. Their output cannot rewrite context or stop transmission. |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Submission hooks can reject or supplement a prompt. That is insufficient evidence of whole-request filtering. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | A private span and token were replaced in the prompt seen by a CLI double. This checks the SDK boundary only. |

## Consequences

Require a permitted destination, input categories, transformation policy and
coverage of attachments, tools, retries and auxiliary calls. Unknown coverage
rules out assurances about the complete request.

If the filter discarded the routing distinction, preserve an approved alias
or request a synthetic case. Verify the distinction at dispatch before
strengthening the skill.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
