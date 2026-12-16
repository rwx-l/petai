# Local model execution

**Potential future use** · Review sensitive material where remote processing is unsuitable.

A local model can help locate relevant turns when approved material must stay on site. A deterministic search is cheaper for known identifiers. Local inference is more promising for paraphrases and indirect references.

## When it matters

A long incident cannot leave the workstation. Manual review is possible but
slow. Can a local model locate the decisive turn reliably?

Try local inference only after confirming acceptable data handling
and repeated need. Start with manual review. Limit the model to proposing
evidence for a reviewer to confirm.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/cli/reference) | Documentation | Local provider selection supports Ollama and LM Studio in open-model mode. |
| [OpenCode](https://opencode.ai/docs/providers/) | Documentation | OpenCode can discover Ollama locally or point to another server. A provider name cannot establish where data went. |
| [Claude Code](https://code.claude.com/docs/en/llm-gateway) | Documentation | A gateway changes routing and does not establish support for arbitrary local models. |

## What the review needs

Require suitable hardware, adequate context, validated endpoints, permitted
inputs, controlled tools and a labelled set of omissions, denials and changed
decisions. Compare missed evidence, false attributions, latency and manual
effort.

## How to test the explanation

Compare literal search, local retrieval and a human reference on invented corrections, including paraphrases. Count decisive turns missed and reviewer minutes saved. Stop at retrieval if diagnosis introduces unsupported causes.

If the model reliably finds turns but invents causes, retain only retrieval
assistance. A local run can still write logs or invoke external tools. Verify
those paths before using private cases.

---

[Related analysis · Cross-session search](session-search.md) · [Review guide](../review-guide.md) · [All features](../README.md)
