# Per-request retry diagnostics

**Potential future use** · Explain repeated usage or apparent loops in one turn.

Request telemetry distinguishes repeated transport work from repeated choices. A turn total is cheaper and sufficient when neither the retry count nor fallback could change the remedy.

## When it matters

One correction appears to have cost six model calls. The reviewer suspects
the agent repeatedly ignored a tool failure.

Use turn-level evidence first. Request per-attempt diagnostics
when a retry, fallback or repeated action would lead to different remedies.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/hooks) | Documentation | PreModelRequest and PostModelRequest observe each attempt, including retries within a turn. They cannot change the request. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | A retry hook can change a provider retry decision or delay after classification. It does not expose every internal execution step. |
| [Claude Code](https://code.claude.com/docs/en/model-config) | Documentation | Fallback chains can move work to another model. A model change warrants checking the reason. |

## What the review needs

Require a turn key, ordered attempts, request outcome, model and any distinct
tool calls. Avoid retaining full requests or credentials.

## How to test the explanation

Compare six failed connection attempts followed by one completed call with six separately requested calls after six returned failures. Only the second supports investigating why the agent kept acting. Count distinct tool effects separately in both.

Six transport attempts followed by one decision count once. Repeated
completed actions after a clear failure warrant examining the stopping rule.
Check retry handling only if the transport caused the repetition.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
transport = ["choice-a"] * 6
repeated = list("abcdef")
print([(len(seq), len(set(seq))) for seq in (transport, repeated)])
```

```text
[(6, 1), (6, 6)]
```

Each trace has six attempts. Authoritative decision identities distinguish one decision from six. Request IDs alone cannot supply those identities.

---

[Related analysis · Mid-session model switching](model-switch.md) · [Review guide](../review-guide.md) · [All features](../README.md)
