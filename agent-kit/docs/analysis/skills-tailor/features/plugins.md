# Hooks and plugins

**Potential future use** · Locate where a valid request was altered.

A hook at the right stage can localise an input change. An observer is preferable during diagnosis because a rewriting hook can create the defect being measured. A permanent plugin also becomes another version to maintain.

## When it matters

The text in the UI differs from the stored prompt and the downstream model
input. No one knows where an important qualifier disappeared.

Use existing logs first. If the ambiguity recurs, select the
narrowest supported observation point and avoid modifying the behaviour under
investigation.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Documentation | Prompt and tool hooks can intervene, while lifecycle events expose transitions. A failing prompt hook can itself influence delivery. |
| [Codex](https://developers.openai.com/codex/hooks) | Documentation | Request hooks are observational. Other hooks can block calls or change supported inputs, so their effects differ by event. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | Admission, assembled context, retry and summary hooks run at different times. An admission edit changes what is persisted. |

## What the review needs

A reviewer needs a documented event contract, trusted version, minimal
payload, failure behaviour and an uninstrumented comparison. Avoid storing
secrets or allowing historical text to configure a hook.

## How to test the explanation

Pass two invented labels through an uninstrumented run, an observer and a rewriting hook. Find the first boundary where they collapse. If the observer changes the output, discard that comparison and use a passive trace or fixture.

If the observed hook caused the omission, fix or remove that hook. Compare a
synthetic prompt across the boundary before adding a general instruction.
Drop the instrumentation once ordinary evidence suffices.

---

[Related analysis · Pre-transmission sanitisation](send-filter.md) · [Review guide](../review-guide.md) · [All features](../README.md)
