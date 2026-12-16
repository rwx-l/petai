# Skill version and assets

**Useful now** · Distinguish stale installations from flawed instructions.

The effective input can differ from both the repository and the installed copy. A digest is cheap to compare. A recoverable revision plus the referenced template can identify the conflicting instruction. Reading a file still does not establish compliance.

## When it matters

The source already requires a live check. The agent still marked a simulated
run complete. Did it receive that revision or a stale template?

Trace the supplied content to a recoverable source and include
any referenced asset that influenced the decision. Label a request without
confirmed delivery as unknown.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | Documentation | Supporting files can live beside the skill. Invoking the main file alone cannot establish which resources were read. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | A skills-changed notification signals a local change. It cannot identify the content used on a past turn. |
| [OpenCode](https://opencode.ai/docs/skills/) | Documentation | Relative references resolve from the skill directory. The same instruction can point to different installed templates. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | Explicit supply recorded a source SHA-256 and filtered delivery once. Editing the file before resume did not automatically send the new text. |
| [Anthropic experiment](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Author report | In one coding harness, agents were less likely to overwrite the feature checklist inappropriately after it moved from Markdown to JSON. The artifact format changed behaviour. |

## What the review needs

A reviewer needs a content digest plus a retrievable revision, delivery time,
transformation details and asset versions. A digest verifies a candidate copy
but cannot recover missing text or prove compliance.

## How to test the explanation

Hold the skill text fixed and swap only the installed report template between one combined status and two explicit statuses. If only the old template permits a false pass, refresh that asset and verify a fresh installation.

Refresh a stale installation or fix the conflicting template first. Recheck
the effective input before recommending a shared rewrite.

---

[Related analysis · Skill discovery and invocation](skill-selection.md) · [Review guide](../review-guide.md) · [All features](../README.md)
