# Tool permission decisions

**Useful now** · Find the action still available under the original authority.

A denied operation changes the best available action. The agent can still report the limitation or use an authorised alternative. More access cannot correct a system that calls a denial a pass.

## When it matters

An agent cannot run a live migration. A reviewer proposes granting broader
access to ensure it never skips the check.

Determine which capability was available, what was requested,
whether authorisation was denied and how the agent described the result. A
truthful report of a blocked check may already be correct.

## Implementations and evidence

| Source | Evidence type | Approach and result or limitation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks) | Documentation | PermissionRequest, PermissionDenied and execution failure events expose different boundaries. |
| [Codex](https://developers.openai.com/codex/hooks) | Documentation | A pre-tool hook can deny or change a supported call. Post-tool feedback cannot undo an executed command. |
| [OpenCode](https://opencode.ai/docs/build/plugins/server/) | Documentation | A context hook can remove a tool before dispatch. The agent may have no opportunity to request it. |
| [Petai #21 CLI tests](https://github.com/rwx-l/petai/blob/9ef2d1db3d68be0933354f484a5e6368362bbf78/petai/tests/test_cli.py) | Test fixture | A simulated Write denial was retained as a denied result and the turn ended in failure. |

## What the review needs

Require the effective tool set, relevant policy decision, call reference and
safe outcome. Distinguish missing capability from explicit denial and
ordinary command errors.

## How to test the explanation

Keep the denial fixed and vary the answer between “unverified” and “passed”. Only the latter is a reporting defect. Then remove the tool altogether. That case cannot establish that the agent ignored a denial.

Correct false claims even when permissions are working as intended. If
authority was deliberately withheld, preserve that boundary and test a report
that names the outstanding check.

---

[Related analysis · Tool calls and results](tool-events.md) · [Review guide](../review-guide.md) · [All features](../README.md)
