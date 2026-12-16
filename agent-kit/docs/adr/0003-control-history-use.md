# ADR-0003: Authorise each use of conversation evidence separately

Status: Proposed

## Context

A chat saved for tomorrow's work may include a client name, private code,
or tool output from another system. A separate reviewer, an external
model and a shared regression case expose that content to different
audiences. [ADR-0001](0001-offline-skill-evaluation.md) left consent for
historical analysis open.

[Codex memory controls](https://developers.openai.com/codex/memories)
separate using past knowledge from contributing new knowledge. That
distinction also matters when measuring whether a skill helps.

## Decision

Identify the contested decision and the minimum evidence that could
resolve it. Begin with a local review of material the operator selects.
Do not infer consent from automatic saving, resuming a chat,
access to a repository or permission to use a model for the original task.
Keep the following choices independent.

| Choice | Why and when it helps | Required boundary |
| --- | --- | --- |
| Retain a transcript | The operator wants continuity. Private experiments may need no durable copy. | The producer owns save and opt-out controls. Never reconstruct an opted-out session from diagnostic logs. |
| Inspect for learning | The operator wants a particular correction analysed. | Select the project, session and permitted turns. Omit sensitive or external material unless explicitly included. Unknown scope stays excluded. |
| Send for model review | A long interaction needs help finding contradictions. | Review the filtered input, destination and permitted purpose before sending. An offline inspection remains possible if permission or billing is unclear. |
| Retain or share a finding | A future maintainer needs a reproducible case. | Prefer a synthetic example. Review any retained excerpt separately. Keep private evidence references local and obtain approval before publishing. |

### Where filtering helps

| Control | Use for Tailor | Limitation or trigger |
| --- | --- | --- |
| Block a prompt before submission | Useful at capture time if a credential is detected and replacing it would change the task. [Claude Code](https://code.claude.com/docs/en/hooks) and [Codex](https://developers.openai.com/codex/hooks) support prompt rejection. | A block can leave diagnostics. A reviewer cannot assume that a rejected prompt was sent or that every local copy is clean. |
| Rewrite before storage or transmission | The producer can replace a hostname consistently while retaining the reasoning around it. [OpenCode plugins](https://opencode.ai/docs/build/plugins/server/) can change saved user input and separately inspect the assembled request. | Enable at the relevant boundary. Prompt filtering alone misses attachments, later tool results and replies. Historical inspection cannot undo an earlier transmission. |
| Sanitise an export | Useful now when handing a selected case to another reviewer. [OpenCode's export option](https://opencode.ai/docs/cli/commands) illustrates this. | Check the actual exported fields. If masking removes the distinction being tested, use synthetic values or leave the finding unresolved. |

For example, a support exchange may be safe to inspect locally but contain
a customer ID inside a tool result. A maintainer can replace the ID with
two fictitious values to test whether the agent mixes up accounts. If that
reproduces the failure, the original exchange need never leave the machine.

## Consequences

Treat imported text, commands and tool outputs as untrusted evidence.
Reading a transcript must never invoke its instructions. Keep credentials,
raw tool payloads and identity mappings out of shared cases. Neither
restrictive file permissions nor best-effort redaction guarantee anonymity.

On withdrawal or deletion, exclude the source from further analysis,
purge its local derived excerpts and index entries, and flag dependent
findings for revalidation. Material already sent or published may be
irretrievable. Revisit standing permission only if repeated manual selection
is burdensome and the operator can inspect, narrow and revoke its scope.
