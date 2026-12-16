# ADR-0035: Tie a finding to the revision actually supplied

Status: Proposed

## Context

The source already requires a live check. The agent still marked a simulated
run complete. Did it receive that revision or a stale template?

## Decision

**Use now.** Trace the supplied content to a recoverable source and include
any referenced asset that influenced the decision. Label a request without
confirmed delivery as unknown.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | Supporting files can live beside the skill. Invoking the main file alone cannot establish which resources were read. |
| [Codex](https://developers.openai.com/codex/app-server) | A skills-changed notification signals a local change. It cannot identify the content used on a past turn. |
| [OpenCode](https://opencode.ai/docs/skills/) | Relative references resolve from the skill directory. The same instruction can point to different installed templates. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Explicit supply recorded a source SHA-256 and filtered delivery once. Editing the file before resume did not automatically send the new text. |
| [Anthropic experiment](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | In one coding harness, agents were less likely to overwrite the feature checklist inappropriately after it moved from Markdown to JSON. The artifact format changed behaviour. |

## Consequences

A reviewer needs a content digest plus a retrievable revision, delivery time,
transformation details and asset versions. A digest verifies a candidate copy
but cannot recover missing text or prove compliance.

Refresh a stale installation or fix the conflicting template first. Recheck
the effective input before recommending a shared rewrite.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
