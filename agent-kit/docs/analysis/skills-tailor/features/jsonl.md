# JSONL conversation storage

**Useful now** · Recover the last trustworthy turn after a crash.

A sequence of independent records lets a reviewer recover the last complete action without loading an entire chat. A parser can recover more than a text viewer after a crash, but it can also create false certainty by skipping a malformed event.

## When it matters

A chat ends with a request to verify an upgrade. The last line is half an
answer. Did the agent claim success?

Read a permitted JSONL source incrementally. A complete event is
the smallest readable unit. A complete turn also needs an outcome. Retain the
distinction when a process dies mid-write.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | Each line may represent a message, tool event, request or metadata. Internal formats can change between releases. |
| [Codex recorder](https://github.com/openai/codex/blob/main/codex-rs/rollout/src/recorder.rs) | Source code | The recorder persists rollouts in JSONL. A rollout is richer than a list of typed prompts. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | JSON session export offers a different interchange format. Line parsing is unnecessary for this source. |
| [Petai #21 file tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_history.py) | Test fixture | The torn-line test recovered the header and request, reported the incomplete tail and left the source untouched. |

## What the review needs

A reader needs the source format, version, order, event type and a boundary
for the last valid record. Flag unrecognised events and gaps. Never silently
stitch across corruption.

## How to test the explanation

Compare a stream ending halfway through a reply with one containing the same complete reply followed by a terminal event. Only the latter supports a claim about the final answer. Corruption in the middle breaks continuity even if the last line parses.

Leave the outcome open if the reply is missing. Prefer a supported export if
a host's private schema keeps changing.

### Worked example with synthetic data

This Python 3 example was run in isolation. It tests the reasoning in this example only.

```python
import json
lines = ['{"turn":1,"type":"request"}', '{"turn":1,"type":"ans']
events = []
for line in lines:
    try:
        events.append(json.loads(line))
    except json.JSONDecodeError:
        break
print(len(events), [e["type"] for e in events])
```

```text
1 ['request']
```

The readable prefix contains a request only. A line count of two would overstate the evidence.

---

[Related analysis · Interruptions and failed turns](turn-status.md) · [Review guide](../review-guide.md) · [All features](../README.md)
