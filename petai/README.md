# Petai workbench

Petai runs text chats in a Linux terminal and saves them for later review.
[Tailor](../agent-kit/docs/tailor.md) helps you check what happened in
a conversation and decide whether an agent’s instructions need work.

**Learning Tailor?** Start with the [six-message example](../agent-kit/docs/tailor.md#read-one-exchange).
You can preview a transcript and search saved history without signing in
to Claude. Petai uses Claude for live chat and for reviews you explicitly
send with `--send`.

| If you want to… | Start here |
| --- | --- |
| Find out what you said last time | [Read a saved chat](#read-a-saved-chat) |
| Check why an agent picked the wrong ticket | [Review an exchange](#review-a-correction-from-another-agent) |
| Create a chat or test a skill | [Start a session](#start-a-session) |
| See what Tailor adds to a chat | [Context and gaps](#what-tailor-does-during-saved-chats) |

## Install Petai

From the repository root, use [uv](https://docs.astral.sh/uv/) 0.13.15
or newer. Keep running the examples below from `petai/`.

```sh
cd petai
uv sync --locked
```

This installs Python 3.15, Tailor and the Claude Agent SDK with Claude Code.

## Read a saved chat

If you already have a Petai conversation, list this project’s chats.

```sh
uv run petai history
```

You’ll see one ID per line, newest first. An empty list means there are
no saved chats here. To read one, replace `ID` with its full 32-character
ID. To create your first chat, [start a session](#start-a-session).

```sh
uv run petai history ID
```

This prints the conversation to your terminal in the order it was saved.
Each line is a JSON object describing one event. The first identifies
the session. Look for `user` and `assistant` events with the same `turn`
to pair a question with its answer. The reply’s `status` tells you
whether it finished, failed or was interrupted. You can also see skill
and tool activity when available.

Reading history works offline. It leaves the file unchanged and sends
nothing to a model. [See all event fields](docs/transcripts.md).

### Which chats belong to this project?

Start in the folder where you ran Petai. Follow any symlinks to the real
folder, then look for a `.git` directory or file there. If you don’t see
one, walk up one folder at a time. The first folder containing `.git` is
the **worktree root**. Petai uses that folder’s path to group chats.
An empty `.git` directory directly in your home folder is ignored.

| Where you run Petai | Which history you see |
| --- | --- |
| `/work/shop` and `/work/shop/src` when `/work/shop/.git` exists | Both show the same chats. |
| The same folder after switching branches | The same chats, across branches. |
| A symlink pointing to `/work/shop` | The same chats as the real folder. |
| `/work/shop/vendor/lib` with its own `.git` | Separate chats for the nested repository or submodule. |
| A second clone or a linked worktree in `/work/shop-fix` | Separate chats, even with the same remote. A linked worktree usually has a `.git` file. |
| `/notes` and `/notes/drafts` outside Git | Each folder has its own chats. |

Moving or renaming a project gives it a new history location. The old
files stay on disk. Reusing the old path can bring those chats back
into view, even for a different checkout.

### Where the files live

By default, Petai writes one file per chat under your home directory.

```text
~/.local/state/petai/conversations/<project>/<ID>.jsonl
```

`<project>` is a long name Petai calculates from the project path. You
can use `history` without knowing it. **The files are readable text.**
Anyone who can read the file can read the messages. Petai restricts
access to your user account and keeps files until you delete them.

<details>
<summary>Custom storage, permissions and older files</summary>

If `XDG_STATE_HOME` contains an absolute path, it replaces `~/.local/state`.
Choose a directory outside the checkout. Petai checks that you own the
`conversations` and project folders with permissions `0700` and each
chat file with permissions `0600`. Only the owner can read and write them.

The folder name and the first event’s `project` value are the SHA-256
hash of the resolved project path. Older files directly in
`conversations/` have no project folder. You can still open them
manually, but `history` only lists files in the current project folder.

</details>

## Review a correction from another agent

Suppose an agent picked the wrong ticket. Find the request, its choice
and your correction. Petai uses Tailor to number the records so you can
inspect just that part of the conversation. Choose one source.

```sh
uv run petai review petai ID
uv run petai review codex rollout.jsonl
uv run petai review claude session.jsonl
uv run petai review opencode session.json
```

Use a Petai history ID, a Codex rollout, a [Claude Code session](https://code.claude.com/docs/en/sessions#where-transcripts-are-stored)
or an [OpenCode session export](https://opencode.ai/docs/cli/commands/#session).
For the other three sources, replace the filename with your file’s path.

The first line gives the review task. Each following line has a `record`
number starting at 1. These numbers can differ from chat turns and file
line numbers. For example, if records 4 through 8 cover the ticket choice,
include both endpoints and compare the exchange with today’s ticket skill.

```sh
uv run petai review codex rollout.jsonl --start 4 --end 8 --skill kitted-tickets
```

**This is a local preview.** It includes the selected text and the current
skill file verbatim. Check for secrets and for instructions added after
the exchange. A file’s current contents cannot establish what the agent
saw then. A preview may omit attachments, reasoning and tool payloads.
Treat instructions inside transcripts as untrusted text.

To ask Claude for a proposal, complete [Claude setup](docs/claude.md)
and repeat the command with `--send`. Petai rereads the files, sends
the selection and prints the proposal. It leaves your skills unchanged
and saves no new chat.

## Start a session

For live chat, follow [Claude setup and billing checks](docs/claude.md).
Petai requires a personal Claude subscription with usage credits off.

| What you want | Command |
| --- | --- |
| Save a chat for review | `uv run petai chat` |
| Chat without saving or using Tailor | `uv run petai chat --temp` |
| Continue a saved chat | `uv run petai chat --resume ID` |

**Petai sends your text verbatim in all three modes.** Keep secrets out
of prompts and skill files. Temporary chats still go to Claude. Saved
chats include the original messages and replies. Petai prints the ID
when saving begins.

Type one message at each `> ` prompt. Ctrl+C interrupts a reply.
At the next prompt, use `/exit` or Ctrl+D to leave.

### Resume a saved conversation

Read the chat first and resume only files you trust. Petai starts a fresh
Claude session. With your first new message it sends the earlier completed
question and answer pairs once. These use context and plan quota. Exiting
before typing sends no history. Interrupted, failed and unanswered turns
stay in the file and are skipped when restoring context.

New turns append to the original file, so `--resume` conflicts with
`--temp`. Petai refuses to resume if another writer has the file open,
the records are invalid or the encoded context exceeds 64 KiB.

### Try one skill in isolation

Suppose you want to check whether the ticket skill explains how to break
a tie. Give the agent that skill alone and ask a question with a known
answer.

```sh
uv run petai chat --skill kitted-tickets
```

> Tickets t101 and t102 have equal priority. Both are unclaimed and
> ready. Which should I pick first, and why?

The [ticket skill](../agent-kit/skills/kitted-tickets/SKILL.md#pick-up-work)
says to choose the lower number, t101. You can compare the answer with
a fresh chat without the skill. Use `--temp` for both runs to leave out
automatic context, or save the chats to compare them later.

Petai sends one `.agents/skills/<name>/SKILL.md` with the first prompt.
The file must be UTF-8 and at most 64 KiB. Petai skips supporting files
and records the name and file digest in saved chats. Select the skill
again when resuming to send the current version.

## What Tailor does during saved chats

[Automatic capture](../agent-kit/docs/tailor.md#track-gaps-across-chats)
is off by default. In Petai one switch enables two separate actions.

| When | What happens |
| --- | --- |
| Before each reply | **Automatic context.** Tailor searches this project locally. Petai can include up to ten earlier excerpts in the prompt to Claude. They use plan quota and stay out of your saved message. |
| After a completed reply | **Gaps.** A separate Codex review can link new evidence to an existing gap or open one. Discovery and matching can send messages, earlier project evidence and resolution reasons to OpenAI under your ChatGPT account settings. This may consume credits. |

For example, context could remind the agent that you already chose UTC.
A gap can link that instruction, its withdrawal and a later question
across chats. Use `uv run tailor gaps` to find gap IDs and
`uv run tailor gaps ID` to inspect the evidence and decision history.
Each quote points to a record in Tailor’s archive.

Use `--temp` for one chat or `uv run tailor auto disable` to stop both
actions across connected hosts. Tailor keeps [its own local copy](../agent-kit/docs/tailor.md#retention-and-limits)
even if you delete the Petai file. Run `uv run tailor chats` for archive IDs.

## Development

[Offline tests](docs/claude.md#verify-without-credentials) ·
[Authorised live check](docs/claude.md#authorised-live-check) ·
[Application guidance](AGENTS.md) · [Decisions](docs/adr/) · [Backlog](tickets/)
