# ADR-0064: Embed a runtime only for reproducible controlled trials

Status: Proposed

## Context

Reviewers manually replay the same case with slightly different tools
enabled. The result cannot be attributed to a single instruction change.

## Decision

**Defer.** Use existing host output until repeated setup errors justify
programmatic control. An embedded SDK is useful when it exposes the starting
state and outcome that the experiment needs.

### Implementations and results

| Evidence | Approach and outcome |
| --- | --- |
| [OpenCode](https://opencode.ai/docs/build/sdk/) | OpenCode hosts its router in memory with no HTTP listener between client and host. This removes a local network hop but shares the application process. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | The Claude Agent SDK offers programmatic message handling. The host still controls session behaviour. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Petai exercised the installed SDK with a substitute CLI. The tests establish event handling without validating live inference. |
| [Codex](https://developers.openai.com/codex/app-server) | A separate app server offers a process boundary at the cost of a protocol and lifecycle. |

## Consequences

Require isolated workspaces, explicit permissions, cancellation, versioned
event handling, deterministic fixtures and a permitted model route.
In-process hosting alone cannot isolate effects or make a model
deterministic.

Choose integration only if it removes a demonstrated confounder. If the
dispute concerns a deterministic report field, test the field directly
without running an agent.

[Feature index and evidence limits](README.md) · [Choosing a remedy](0007-prevent-recurrence.md)
