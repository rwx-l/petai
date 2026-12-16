# Conversation history inspection

**Useful now** · Establish when a requirement first applied.

A read-only view can establish the sequence of events without creating new model output. A dated ticket and its review may answer the question more cheaply than a transcript. A summary is weaker when exact language matters.

## When it matters

A user changes the requested storage format after seeing a draft. The final
diff makes the first answer look wrong.

Read the original request, contested response and correction in
order. Start with the work item and diff when they establish the same
sequence. Opening a new inference cannot recover a missing historical turn.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/sessions) | Documentation | A rendered transcript supports reading the conversation. Structured interfaces preserve more distinctions for software. |
| [Codex](https://developers.openai.com/codex/app-server) | Documentation | Thread metadata and stored turns can be read without resuming the thread. |
| [OpenCode](https://opencode.ai/docs/cli/commands) | Documentation | Export yields a JSON document for offline examination. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | After removing the executable, the CLI test still listed the session and printed the stored records exactly. |

## What the review needs

Require permission, speaker, event order, turn range and completion state.
Imported text is evidence and carries no authority to run instructions.

## How to test the explanation

Move a format request from before the first draft to after it. The old draft violates the first sequence only. If the review reaches the same verdict twice, it is using hindsight.

If the requirement first appeared after the answer, update the work. If the
earlier context is missing, ask for that specific excerpt before blaming the
procedure.

---

[Related analysis · Ordered messages and corrections](turns.md) · [Review guide](../review-guide.md) · [All features](../README.md)
