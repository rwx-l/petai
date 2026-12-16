# Skill discovery and invocation

**Useful now** · Find out why a relevant skill failed to load.

Discovery determines whether any edit inside the skill can help. Forcing selection isolates execution but bypasses the behaviour a normal user depends on. A broader description can also steal requests from neighbouring skills.

## When it matters

Explicitly selecting the ticket skill produces a valid ticket. A natural
request to plan follow-up work never invokes it.

Inspect the advertised descriptions, available alternatives and
invocation path. Compare a natural request with an explicit selection using
the same starting task.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | Documentation | Users can invoke a skill directly. Descriptions also guide automatic discovery and can be shortened under context pressure. |
| [Codex](https://developers.openai.com/codex/skills) | Documentation | The model sees a list before it reads the full selected instructions. |
| [OpenCode](https://opencode.ai/docs/skills/) | Documentation | Advertised skills are loaded through a tool on demand. Visibility and loading are distinct steps. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | A synthetic skill request produced an error and an unknown revision. Explicit selection supplied content through a different path. |

[Anthropic’s skill creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) treats description tuning as a separate exercise with both trigger and non-trigger queries. That split is particularly useful here because forcing the skill bypasses the very failure a maintainer may be investigating.

## What the review needs

A reviewer needs the candidate list as presented, trigger text, selection
mode, invocation result and competing descriptions. A list of installed
directories is insufficient.

## How to test the explanation

Try a natural trigger, explicit invocation and a similar request belonging to a sibling. Success only when forced points toward discovery **if** both paths deliver identical content and permissions. If the skill was never advertised, repair installation or visibility first.

If a description excludes a valid request, narrow the edit to the
description. Verify selection on the missed task and non-selection on a
neighbouring task. If both runs fail after loading, inspect the procedure.

---

[Related analysis · Skill version and assets](skill-revision.md) · [Review guide](../review-guide.md) · [All features](../README.md)
