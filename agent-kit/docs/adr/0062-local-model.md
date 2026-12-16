# ADR-0062: Validate local review on known incidents before relying on it

Status: Proposed

## Context

A long incident cannot leave the workstation. Manual review is possible but
slow. Can a local model locate the decisive turn reliably?

## Decision

**Defer.** Try local inference only after confirming acceptable data handling
and repeated need. Start with manual review. Limit the model to proposing
evidence for a reviewer to confirm.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [Codex](https://developers.openai.com/codex/cli/reference) | Local provider selection supports Ollama and LM Studio in open-model mode. |
| [OpenCode](https://opencode.ai/docs/providers/) | OpenCode can discover Ollama locally or point to another server. A provider name cannot establish where data went. |
| [Claude Code](https://code.claude.com/docs/en/llm-gateway) | A gateway changes routing and does not establish support for arbitrary local models. |

## Consequences

Require suitable hardware, adequate context, validated endpoints, permitted
inputs, controlled tools and a labelled set of omissions, denials and changed
decisions. Compare missed evidence, false attributions, latency and manual
effort.

If the model reliably finds turns but invents causes, retain only retrieval
assistance. A local run can still write logs or invoke external tools. Verify
those paths before using private cases.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
