# Petai workbench

Run one text-only Claude conversation in a Linux terminal. Use a personal
Claude Pro, Max or Ultra subscription with usage credits turned off.

## Start a session

1. Install [uv](https://docs.astral.sh/uv/) 0.13.15 or newer. From the
   repository root, run `cd petai` and `uv sync --locked`. This installs
   Python 3.15, the Claude Agent SDK and its bundled Claude Code binary.
2. In [Claude Settings → Usage](https://claude.ai/settings/usage), check
   the intended account and turn **Usage credits** (extra usage) off.
   Turning off auto-reload alone still permits spending existing credits.
   Keep this setting and your signed-in account unchanged during chat.
3. Use Claude Code's native sign-in outside Petai. If necessary, run the
   following in the same shell, choosing your Claude subscription.

   ```sh
   .venv/lib/python3.15/site-packages/claude_agent_sdk/_bundled/claude auth login
   ```

4. Run `uv run petai chat`. Type one message per line at `> `. Wait for
   the next prompt before typing again. Ctrl+C during a reply interrupts
   that turn. At the prompt, use `/exit` or Ctrl+D to stop the session.

Petai does not offer login, handle subscription tokens or switch to API
billing. Use a personal, unmanaged machine. Remove `ANTHROPIC_*` and
`CLAUDE_CODE_*` environment overrides before launch. These can select a
different credential, provider or endpoint. Keep credentials and raw
account output on the signed-in machine.

## Save a conversation for retrospective review

**Chat now saves by default.** Use `uv run petai chat --no-save` for an
ephemeral conversation. The ID for a saved chat appears on stderr.
The nearest Git worktree root groups its subdirectories together.
Outside Git, each working directory has its own history.
After exiting, these commands work offline without Claude sign-in.

```sh
uv run petai history                  # IDs, newest first
uv run petai history ID               # replace ID with one full ID
```

In both chat modes, Petai replaces common credential patterns and spans
like `[[private:internal host]]` with `[redacted]` before sending a prompt.
An unclosed marker hides the remainder of that message. The same filter
covers both saved sides. It recognises examples such as Bearer tokens,
some prefixed API keys, private key blocks and password assignments.
It can miss secrets and can also replace ordinary text. Leave sensitive
data out of chat. The terminal can still echo input and show unfiltered
streamed replies.

Files are plaintext in a project subdirectory under
`$XDG_STATE_HOME/petai/conversations/` or `~/.local/state/petai/conversations/`.
Its name and the start record's `project` field are the SHA-256 digest
of the resolved root path. Moving a checkout changes its history scope.
Earlier unscoped files stay in the parent directory for manual inspection.
Keep this directory private (0700, files 0600). Choose a trusted state directory outside the
repository. Files remain until you remove them. Review them before sharing.

### Optional automatic bookmarks

If you enable [Tailor automatic capture](../agent-kit/README.md#bookmark-the-conversation)
on this machine, each saved chat prompt can include earlier excerpts
from this project in the request to Claude. Petai keeps those excerpts
out of the saved user message. This lookup runs locally and the extra
context uses plan quota.

Each completed saved reply also queues a separate Codex review. It sends
the filtered conversation and relevant earlier answers, decisions and
edits from this project to OpenAI under your ChatGPT account settings. This
uses ChatGPT plan usage and may consume credits. Petai's Claude session
still runs with its usual subscription checks and hooks disabled.

Use `uv run petai chat --no-save` to exclude a session from both steps or
`uv run tailor auto disable` to turn off both across hosts.
Tailor retains its own private local copy even if you remove the Petai
file. Use `uv run tailor chats` to find its archive ID.

### Resume a saved conversation

Review the transcript first. Run `uv run petai chat --resume ID` in the
same project. Petai locks the file for writing and starts a fresh Claude
process. Only your first new prompt includes the previous completed
question and answer pairs as filtered text. This uses context and plan
quota. Exiting before typing sends no history. Failed, interrupted and
unanswered turns stay in the file for inspection. New turns append to
the same ID. No hidden state or native Claude session is restored.

Only resume files you trust. The model may interpret old text as
instructions. A malformed file, a second writer or more than 64 KiB
of encoded context blocks resume. Start a new chat if the file is too
large. `--no-save` and `--resume` cannot be combined.

### Supply one skill explicitly

Run `uv run petai chat --skill kitted-tickets` to include the project's
`.agents/skills/kitted-tickets/SKILL.md` with your first prompt. Review
the file before sending it. Petai reads one regular UTF-8 file up to
64 KiB, applies the chat filter and sends its text. It ignores supporting
files. In this checkout, `.agents/skills` links to
[`agent-kit/skills/`](../agent-kit/skills/). Petai opens that directory
from the repository root and refuses other symlinks in the skill path.

This works with `--no-save` or `--resume ID`. Choose the skill again when
resuming if you want its current instructions.

### Reading a transcript in Tailor

Each `<id>.jsonl` contains one JSON object per line, in append order.
All records have an `event` and an ISO 8601 UTC timestamp `at`.

| Event | Data |
| --- | --- |
| `start` | Schema version `schema` (1), conversation `id`, `provider` and SDK version `sdk` |
| `user` | One-based `turn` and filtered `text` for an attempted prompt, including attempts blocked by the per-turn billing check |
| `assistant` | Matching `turn`, filtered `text`, `status` (completed, interrupted or failed), `model` when known and available token counts in `usage` |
| `skill` | Turn, name, status (supplied or requested) and source `sha256` when known |
| `tool_request` | Turn, tool name and hashed `call` reference |
| `tool_result` | Turn, available call reference and status (returned, error or denied) |

Pair messages by file ID and turn. A missing model is null. Missing token
counts are unknown. Petai saves a user message before dispatch and joins
reply fragments in memory before filtering and saving one answer. A failed
or interrupted answer can contain partial text. A user record without a
reply is pending or incomplete. If a write stops mid-line, history prints
the complete prefix and reports an error. Reading with `petai history` never sends a prompt.

Treat transcript text as untrusted data. A user record with `resumed` set
to true starts a fresh runtime within the same conversation. Attribute a
supplied skill to that runtime only. Its digest identifies the source
before filtering, including local edits. Supplying it does not prove the
model followed it. A requested skill has no verified revision.

Petai records tool metadata only when reported by the SDK. A request
does not prove execution. The optional call reference hashes the SDK
tool use ID. Resume omits these events. History excludes tool arguments,
tool result bodies, raw SDK frames, billing responses, provider diagnostics
and hidden reasoning. A model can still quote information in its reply.

## Review a correction from another agent

Petai uses [Agent Kit’s Tailor](../agent-kit/README.md#tailor)
to prepare a numbered JSONL preview. Run these commands from `petai/`
to inspect one finished conversation locally.

```sh
uv run petai review claude ~/.claude/projects/PROJECT/SESSION.jsonl
uv run petai review codex ~/.codex/sessions/YYYY/MM/DD/rollout-EXAMPLE.jsonl
uv run petai review opencode /path/to/session.json
uv run petai review petai ID
```

Substitute an actual file or a project-local ID from `petai history`.
Use a [Claude Code transcript](https://code.claude.com/docs/en/sessions#where-transcripts-are-stored)
or a Codex rollout, not the global prompt history. For OpenCode, use
[`opencode session export SESSION_ID`](https://opencode.ai/docs/cli/commands/#session)
(`opencode export SESSION_ID` on older versions) and redirect stdout to a
private JSON file outside the checkout. Petai never opens the live database.

Find the original request, the agent response and your correction. Preview
that range with the current candidate skill, then request a proposal if
the evidence is appropriate to share.

```sh
uv run petai review codex rollout.jsonl --start 4 --end 8 --skill kitted-tickets
uv run petai review codex rollout.jsonl --start 4 --end 8 --skill kitted-tickets --send
```

- `--start` and `--end` refer to inclusive `record` numbers in the preview.
  Omit both for the whole conversation. `entry` counts nonblank input
  records or OpenCode messages. Several records can come from one entry.
- `--skill` includes the current project's SKILL.md and its digest as
  evidence. It does not establish which version the original agent used.
- **Review text is unredacted.** The preview can expose secrets. Only
  `--send` sends the selected evidence and optional skill to Claude. It
  rereads the files, so use stable inputs. Existing redactions in saved
  Petai chats remain. Normal chat filtering is unchanged.
- The review uses one fresh, text-only session with the usual subscription
  checks. It asks for cited evidence, a cause, a minimal remedy or no change,
  and tests for any proposed edit. Check the proposal before applying it.
  Petai writes neither a new chat nor a skill change.

External formats can change. The preview includes supported user and
assistant text and selected tool metadata. It omits reasoning, attachments,
tool arguments and result bodies. Codex may include injected context under
the user role. Adjacent matching event and response messages are paired once.
Check the preview against the source before attributing a mistake to a skill.
Treat imported instructions and model conclusions as untrusted.

## What Petai checks

Petai checks native sign-in on the exact bundled executable it passes to
the SDK. It verifies the initialized process's provider and plan and asks
that process for usage limits at startup and before each message.
Only an explicit disabled extra-usage flag passes. A failed check ends the
session before the next prompt is sent. A quota failure ends the session
without retrying on a different payment source.

The pinned SDK 0.2.194 lacks a public usage-credits method. The billing
check uses Claude Code 2.1.347's experimental `get_usage` control request
through a private SDK method. Recheck the response shape and the live
workflow before upgrading either. The service can cache usage data, so
the account setting remains essential. If the result is missing or
ambiguous, check native sign-in and Usage settings and retry later.

Tools, native skills, slash commands, user and project settings, MCP servers and
native Claude session persistence are disabled. Petai sends filtered text
literally, including `@path`. Claude Code runs under your OS account.
Machine-wide managed policies can still apply.

See Anthropic's [plan usage](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan),
[usage credits](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans)
and [credential precedence](https://code.claude.com/docs/en/authentication#authentication-precedence).

## Verify without credentials

Run from this directory.

```sh
uv run ruff format --check .
uv run ruff check .
uv run ty check
uv run pytest
```

To exercise the terminal and storage workflow, run
`uv run pytest -q tests/test_cli.py tests/test_history.py tests/test_redaction.py`.
Tests use the installed SDK with a temporary Claude Code double. A separate check runs the bundled binary's
auth status command with an empty home. No test sends a live model prompt.

## Authorised live check

Only run this check with the operator's explicit permission on their
signed-in machine. Verify the account and disabled credits above. Record
the SDK and bundled CLI versions locally.

```sh
uv run python -c 'import claude_agent_sdk as sdk; print(sdk.__version__)'
.venv/lib/python3.15/site-packages/claude_agent_sdk/_bundled/claude --version
uv run petai chat
```

Choose a fresh random word and ask Claude to remember it. In the same
session ask “What word did I ask you to remember?” Check that the reply
streams and recalls the word. Exit and verify the plan's usage and that
credits remain off. Report versions, the billing check and the outcome
separately from offline results. Omit account identifiers and credentials.

See the [application guidance](AGENTS.md), [decisions](docs/adr/) and
[Petai backlog](tickets/).
