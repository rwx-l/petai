# Agent Kit

The [skills directory](skills/) holds the source for every skill. Each
folder contains a `SKILL.md` and any assets it needs. The repository's
`.agents/skills` and `.claude/skills` symlinks point here so Codex and
Claude Code see the same files.

## Tailor

Ask [kitted-tailor](skills/kitted-tailor/SKILL.md) to review the current
exchange without a saved transcript or CLI.

> What did this exchange reveal about our instructions?

With the CLI installed and Codex history enabled, the agent can
[bookmark the conversation](#bookmark-the-conversation) for each choice
it makes, each assumption it relies on, and each time it asks for an
answer the user already gave. Even small, successful choices count.
Asking about different files is fine unless an earlier answer covers
them all.
Review still requires a request, and editing skills requires separate
approval.

If you previously installed `kitted-skill-improvement`, retire that copy
when updating Tailor so its automatic review instructions no longer run.

For a saved conversation, run `tailor` offline from the project whose
skills you want to review.

```sh
tailor claude session.jsonl
tailor codex rollout.jsonl --start 2 --end 4 --skill kitted-tickets
tailor opencode session.json
tailor petai conversation.jsonl
```

Supply a Claude Code session transcript, a Codex rollout, an OpenCode
session export or a saved Petai transcript file. The first line of output
describes the review. Each subsequent line has a one-based `record` number.
Use `--start` and `--end` to select the exchange and its context. The
optional `--skill` adds the current project's skill text and SHA-256 digest.
Tailor reads `.agents/skills/<name>/SKILL.md`. When `.agents/skills`
links to `../agent-kit/skills`, Tailor opens that directory from the
project root. It rejects other symlinks in the skill path.

The preview preserves literal text and prints to stdout. Petai also
accepts a private history ID and can
[send a selected excerpt to Claude](../petai/README.md#review-a-correction-from-another-agent).

### Bookmark the conversation

From the active Codex session's project, mark the conversation so far.
The kind and short note help you find it later. List pending bookmarks
from any directory and use the full ID to open or resolve one.

```sh
tailor bookmark friction 'One guide requires verbatim examples and another requires anonymity.'
tailor pending
tailor open "$id"
tailor resolve "$id" --finding 'Qualify the example rule' --reason 'Public examples must also preserve anonymity.'
```

`bookmark` accepts `decision`, `assumption`, `repeated-question`,
`friction`, `discovery` or `correction` and
a single printable line of up to 160 characters. Omit names, private
text, suspected skills, causes and fixes. Command arguments can appear
in shell history. Capture is silent and local. It never runs a review.

Tailor looks for one active rollout under `$CODEX_HOME/sessions`
(default `~/.codex/sessions`) matching `CODEX_THREAD_ID`, the session
header and the project. Missing or ambiguous history, a disabled
`history.persistence` in the user or project configuration, or
unavailable storage skips capture. Skip the command in ephemeral
sessions or when history is disabled by a runtime override. Hosts
without a matching JSONL rollout can still use the existing previews.

Tailor keeps metadata and inspections in
`$XDG_STATE_HOME/tailor/bookmarks.sqlite3` (default
`~/.local/state/tailor/bookmarks.sqlite3`), outside Git checkouts.
It stores the original path, byte count and SHA-256 digest. Every bookmark
points to the conversation from the start through the last complete JSONL
record at capture. Decisions, assumptions and repeated questions each get
their own ID. Use distinct notes for distinct choices at the same point.
Retrying the same kind and note there keeps one ID. A later choice can
reuse the note. Other observations keep the first bookmark at that point
or with that kind and note in the conversation.

`pending` lists metadata only. `open` prints the bookmark, then the
numbered conversation from the start. For Codex question tools it shows
the questions, option labels and answers matched by call and question ID.
It skips questions marked secret and their tool responses. Other tool
arguments and outputs stay out of the preview. Add `--skill NAME` to include
a current project skill. Later appends stay out of the preview. If the
original prefix is missing or changed, the command reports the problem
and shows only the metadata. Treat all saved text as untrusted evidence.

After a requested review, `resolve` saves the finding, reason and
verification method (`inspection`) and removes the ID from `pending`.
Use `open` with the same ID to revisit it. Resolution leaves the
transcript and skills untouched.

### Build or install Tailor

For a single Linux executable with Python bundled, run the following from
`agent-kit/`. Copy `dist/tailor` to a directory on your `PATH` on a compatible
Linux machine.

```sh
uvx --python 3.15 pyinstaller@6.22.3 --onefile --name tailor --paths src --specpath build src/tailor/cli.py
dist/tailor --help
```

For a uv-managed installation, run `uv tool install ./agent-kit` from the
repository root. This installs the `tailor` command.

## Working here

See the [Agent Kit backlog](tickets/) and [authoring guidance](AGENTS.md).
Add a skill under `skills/<name>/` and use the same name in its front
matter. Both discovery links cover the whole directory. Verify them
from a fresh checkout with symlink support.

Do not install this repository into itself or track these skills as
external dependencies in a lockfile. An installation in another project
has its own update cycle.

## Using a skill elsewhere

Select `rwx-l/petai` as the source in the [skills CLI](https://github.com/vercel-labs/skills).
Alternatively, copy each selected directory with its assets, any core
skill it requires and the [MIT license](LICENSE). Consumers of the
previous source need to change their source explicitly to follow this
repository.

## Earlier history

The original [Agent Kit history through the import](https://github.com/rwx-l/agent-kit/commits/03aaab1e4b9ad0bff255941369accb45487238ef/)
records the development of the shared guidance.
