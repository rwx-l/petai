# Agent Kit

The [skills directory](skills/) holds the source for every skill. Each
folder contains a `SKILL.md` and any assets it needs. The repository's
`.agents/skills` and `.claude/skills` symlinks point here so Codex and
Claude Code see the same files.

## Tailor

**New to Tailor?** [Follow a conversation through the code](docs/ARCHITECTURE.md)
or [try a search with synthetic data](docs/learnings/repeated-results.md).

Ask [kitted-tailor](skills/kitted-tailor/SKILL.md) to review the current
exchange without a saved transcript or CLI.

> What did this exchange reveal about our instructions?

For a wider review, specify the project and what you want to learn.

> Review this project's history for skills worth changing. Check both
> bookmarked and unmarked work. Show me what to keep and why.

The [evaluation](docs/analysis/tailor/improvement/README.md) compares
retrieval methods, agent decisions and the effects of four proposed edits.

With automatic capture enabled, a separate Codex reviewer can
[bookmark the conversation](#bookmark-the-conversation) for each choice
it makes, each assumption it relies on, and each time it asks for an
answer the user already gave. Even small, successful choices count.
Asking about different files is fine unless an earlier answer covers
them all.
Assessing guidance still requires a request. Editing skills requires
separate approval.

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

Automatic capture is off by default. Enable it only with permission to
retain chats locally and send visible messages, questions, answers and
structured edits to OpenAI. These can contain secrets. Tailor sends
the selected text verbatim. A background Codex review runs after each
completed reply in each connected project. It uses your ChatGPT account,
including any credits allowed by your account settings. Tailor requires
ChatGPT sign-in and rejects API-key login. Large edits and long replies
can require several requests. Tailor cannot cap plan usage.

Install Tailor and sign in to Codex. Configure the hosts you use.

- For Codex, merge the following into `~/.codex/hooks.json`, replacing
  the example path with your absolute executable path. Review and trust
  the Stop command in `/hooks`.
- For Claude Code, merge the same Stop entry into `~/.claude/settings.json`
  with `hook claude` in the command. Start a new session.
- For OpenCode v2, copy [the plugin](integrations/opencode/index.ts) to
  `~/.config/opencode/plugins/tailor/index.ts`. It expects
  `~/.local/bin/tailor` and the experimental idle event.
- Petai supplies completed, saved replies. Unsaved sessions stay out.

```json
{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"/home/me/.local/bin/tailor hook codex","timeout":10}]}]}}
```

```sh
tailor auto enable
tailor auto status
tailor pending
tailor open "$id"
tailor resolve "$id" --finding 'Qualify the example rule' --reason 'Public examples must also preserve anonymity.'
```

Use the full ID from `pending`. Opening an automatic bookmark shows the
whole saved conversation through the record containing the choice. The
last record’s `focus` marks the exact quote with zero-based character
offsets and an exclusive end. A repeated question also cites the earlier
answer. Each choice gets its own ID even in the same edit. Later records
stay out. Add `--skill NAME` for a current project skill. Treat saved text
as untrusted. After inspection, `resolve` stores the finding, reason and
verification method and removes the ID from pending work. Reopen it to
see the inspection history.

### Prioritise bookmarks across projects

Run `tailor feedback "$id" useful` to prioritise a bookmark or
`tailor feedback "$id" dismiss` to set it aside. Review dismissed IDs
with `tailor dismissed`. Use `tailor feedback "$id" clear` to undo
either rating. An existing inspection stays resolved.

`pending` puts useful bookmarks first. Other bookmarks move up or down
according to shared words in rated labels of the same kind, across all
projects. Ties keep their original order. Ranking reads local metadata
only. Ratings never change capture, send evidence between projects or
hide similar items. Forgetting a chat also removes its ratings.

### Find evidence before asking or acting

Run these from the project being reviewed. Commands emit JSON. The
index covers visible messages, questions and edits, including chats
without bookmarks. The archive keeps the original text.

```sh
tailor import-history
tailor index
tailor chats --project
tailor recall 'export timezone' --distinct-chats
tailor recall 'Which timezone applies to exports?' --event user
tailor recall 'Why was SQLite chosen?'
tailor recall 'What happened during T008?'
tailor recall 'authentication' --event edit --since 2026-12-01 --until 2027-01-01
tailor recall 'auth_timeout' --mode exact
tailor discover
tailor evidence "$chat" --end 12
```

- `import-history` copies permitted saved history locally without queuing
  reviews. `index` finishes missing vectors with the optional
  [local encoder](integrations/encoder/README.md). No provider request
  is needed for either step. Rerun after a failed batch. Preview a
  project rebuild with `tailor index --rebuild`, then add `--apply`.
- `chats --project` lists archived chats in this checkout, including
  unmarked chats, without message text. Each line gives the chat ID,
  number of records, archived bookmark count, number of records with
  bookmarks and latest known source time. Counts include resolved and
  dismissed bookmarks. Several choices may share one record.
  Plain `chats` lists paths and session IDs across projects.
- `recall` defaults to ten ranked candidates. Set `--limit` to change
  that. Use `--mode lexical` for word matches, `--mode semantic` for
  MiniLM or `--mode exact` for a case-sensitive literal containing a
  whole word or identifier. Exact results use descending index ID,
  which can differ from event time. Hybrid combines words and vectors and
  can fall back to words. Use UTC dates, inclusive start and exclusive
  end. Undated records cannot match a date bound. Bounds filter the
  hit. Surrounding evidence can fall outside them.
- Use `--distinct-chats` to keep one match per chat in each result list.
  When repeated passages fill the shortlist, this option can scan more
  word matches and all eligible project vectors. It can take longer.
  Use ordinary recall to find several relevant records within a chat.
  Follow known bookmark IDs with `open` to verify their original boundaries.
- Each match gives a chat ID, one-based record, zero-based character
  range with exclusive end, surrounding records and linked bookmarks.
  A ranked range identifies a passage. Exact mode locates the literal.
  For a ticket, `possible_connections` uses the surrounding discussion
  to look for passages without the ID. Inspect these suggestions.
  Use `evidence` to verify the archived prefix or omit `--end` for
  the full chat. Check source dates, scope and withdrawals before
  applying a preference. Missing dates leave order across chats unknown.
- `discover` surfaces repeated structured questions and recurring words
  in same-kind bookmark labels across chats. Ratings influence the
  order of the supporting marks. Check the evidence behind each ID.
  Similar wording alone cannot establish a repeated mistake.

### Automatic context

With capture enabled, the background reviewer can receive earlier
answers and matching agent text and edits from other chats **in the same
project**. New records enter word search with the archive write. Local
vector indexing runs in the detached worker.

Preflight is an additional integration. It gives the active host model
up to ten short, untrusted excerpts from this project before it replies.
A matching question may include a linked reply. This
can send earlier history to that host's provider and use context tokens.
Install only with approval. To use it with Codex or Claude Code, add
a second hook alongside Stop under `hooks`, using the absolute executable
path. Replace `codex` with `claude` for Claude Code. Review new hooks
in Codex with `/hooks`.

```json
{"hooks":{"UserPromptSubmit":[{"hooks":[{"type":"command","command":"/home/me/.local/bin/tailor preflight codex","timeout":3}]}]}}
```

The OpenCode plugin includes preflight on the model request. Petai uses
it only for saved chat. Disable automatic context and new reviews
together with `tailor auto disable`. Manual search remains available.
See [how each command triggers indexing](docs/analysis/tailor/triggers.md),
[the algorithm comparison](docs/analysis/tailor/index.md) and
[the research appendix](docs/analysis/tailor/retrieval-research.md).

### Retention and limits

Tailor stores a shared copy per chat in
`$XDG_STATE_HOME/tailor/bookmarks.sqlite3` (default
`~/.local/state/tailor/bookmarks.sqlite3`), outside checkouts. Local
permissions restrict access to the owner. The database is unencrypted.
This includes answers from chats without bookmarks so later reviews can
recognise questions already answered in the same project. Resuming a
saved conversation can include earlier turns. Run `tailor import-history`
from a repository to index its saved Codex, Claude Code and Petai files
locally. Import makes no model calls. Future reviews may include relevant
earlier exchanges from that project.

`tailor auto disable` stops new reviews. An in-flight request can finish.
Deleting host history leaves Tailor’s copy intact. Use `tailor chats`,
preview with `tailor forget "$chat_id"` and append `--apply` to delete
that copy and its bookmarks. Resuming or importing the source can add
it again.

Tailor excludes raw terminal output and reasoning records. It preserves
visible text verbatim, including credentials and `[[private:...]]` spans.
Existing archives stay as written. If an older copy masked part of a
message, the original transcript may no longer match it on import.
The reviewer can miss implicit choices, edits made through the shell,
or answers with little shared vocabulary. Unsupported formats, missing
history or a rewritten prefix can prevent capture. Tailor can reconnect
a shortened chat when it starts with a unique, unchanged final exchange
from the archive. Check `tailor auto status` for `history_gaps`, the
number of chats it could not reconnect, along with review counts and
failure categories. A timeout or failed process can
trigger two more attempts after 15 and 90 seconds. Each attempt can
consume account usage. When retrying a long reply, Tailor reuses
completed sections if their reviewer input is unchanged. A later reply recovers queued work or a worker
that stalled for five minutes. Sign-in failures stop immediately.
After fixing the cause, preview failed and stalled work with
`tailor retry` and run `tailor retry --apply` to resubmit it.
Disabling capture cancels scheduled retries. See the [design and tests](docs/analysis/tailor/bookmarks.md).

The older `tailor bookmark` command still creates local Codex pointers
for compatibility. Those depend on the original rollout and digest.
Automatic capture needs no command in the conversation.

### Build or install Tailor

For a single Linux executable with Python bundled, run the following from
`agent-kit/`. Copy `dist/tailor` to a directory on your `PATH` on a compatible
Linux machine.

```sh
uvx --python 3.15 --with sqlite-vec==0.1.9 pyinstaller@6.22.3 --collect-all sqlite_vec --onefile --name tailor --paths src --specpath build src/tailor/cli.py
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
