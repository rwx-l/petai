# Embedded SDK

**Potential future use** · Repeat experiments that manual setup keeps invalidating.

An SDK offers repeatable setup and direct event access. A recorded fixture is cheaper for an ordinary parsing defect. For a genuine model comparison an SDK can standardise conditions while still leaving inference variable.

## When it matters

Reviewers manually replay the same case with slightly different tools
enabled. The result cannot be attributed to a single instruction change.

Use existing host output until repeated setup errors justify
programmatic control. An embedded SDK is useful when it exposes the starting
state and outcome that the experiment needs.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/build/sdk/) | Documentation | OpenCode hosts its router in memory with no HTTP listener between client and host. This removes a local network hop but shares the application process. |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | The Claude Agent SDK offers programmatic message handling. The host still controls session behaviour. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | Petai exercised the installed SDK with a substitute CLI. The tests establish event handling without validating live inference. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | A separate app server offers a process boundary at the cost of a protocol and lifecycle. |

## What the review needs

Require isolated workspaces, explicit permissions, cancellation, versioned
event handling, deterministic fixtures and a permitted model route.
In-process hosting alone cannot isolate effects or make a model
deterministic.

## How to test the explanation

Run a fixture with fixed permissions twice, then cancel one attempt mid-turn. Compare the effective settings and final state with a manual run. If a CLI fixture already exposes every relevant difference, embedding adds maintenance without improving the verdict.

Choose integration only if it removes a demonstrated confounder. If the
dispute concerns a deterministic report field, test the field directly
without running an agent.

---

[Related analysis · Server API and live event subscriptions](server-api.md) · [Review guide](../review-guide.md) · [All features](../README.md)
