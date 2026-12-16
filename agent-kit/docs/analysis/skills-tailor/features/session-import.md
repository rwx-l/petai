# Session import

**Host responsibility** · Avoid turning historical instructions into new actions.

An import recreates host state, which is necessary for a restore bug but adds no evidence for a wording dispute. A passive reader avoids running anything and can preserve unknown fields verbatim within the permitted boundary.

## When it matters

An exported session contains a command and an instruction to publish the
result. Reviewing its failure should have no external effect.

Parse a selected artifact as data. Do not register
it as an active conversation. Consider a host import only for a separately
authorised reproduction of a restore defect.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/build/api) | Documentation | Import can restore a projected transcript, including older exports. A parent must already exist if referenced. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | The CLI accepts a file or URL. Fetching a URL introduces a separate data source. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | Resuming a transcript by absolute path returns the operator to a working session. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Reading a thread avoids the state change involved in resuming it. |

## What the review needs

Validate format, size, parent references and provenance. Preserve missing
fields. A reproduction requires isolation from credentials, tools and
ordinary memory writes.

## How to test the explanation

Use an inert fixture referring to a missing parent and a harmless quoted instruction. A passive review should flag the missing link, create no session and take no action. Reproduce with host import only if the missing link first appears there.

If import alone drops an attachment, investigate compatibility at that
boundary. A new instruction inside the imported exchange will not recover the
missing file.

---

[Related analysis · Session resumption](resume.md) · [Review guide](../review-guide.md) · [All features](../README.md)
