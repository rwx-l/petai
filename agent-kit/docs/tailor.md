# Tailor

[Agent Kit](../README.md) · [Skills](../README.md#choose-a-skill) · [Glossary](../CONTEXT.md)

Suppose you told an agent to use UTC for calendar exports. Later it asks
which time zone to use. Did it forget your answer? Tailor helps you find
the exchange and check which instructions still applied. You can then
judge whether the agent made a mistake and whether clearer guidance
would help.

1. [Read one exchange](#read-one-exchange) using a small offline example.
2. [Search a project](#find-evidence-before-asking-or-acting) when you
   remember a decision but have forgotten which chat contains it.
3. [Track gaps across chats](#track-gaps-across-chats) and trace a
   preference or behaviour back to the original evidence.
4. [Use earlier answers in a new prompt](#automatic-context) if you want
   an agent to see relevant history before it replies.
5. [Review the guidance](#review-the-guidance) and decide what to keep.
6. [Debug with metrics](#debug-with-metrics) or [trace a review](#trace-a-review).
7. [Send to a collector](#send-to-a-collector) if you want external monitoring.

## Start in Codex

You can review the current conversation in Codex without installing the
Tailor CLI, enabling capture or running Petai. In a checkout with
[`kitted-tailor`](../skills/kitted-tailor/SKILL.md), try this request.

> Use kitted-tailor to review this exchange. Which instructions helped?
> What would you change, if anything? Show the evidence before editing.

For a previous conversation, use the CLI to preview a transcript or
search the local archive. The rest of this guide walks through both.

## Read one exchange

From the repository root, use [uv](https://docs.astral.sh/uv/) to run Tailor.
The [sample conversation](examples/exports.jsonl) works without a
model account, hooks or access to your own chats.

```sh
uv run --project agent-kit tailor petai agent-kit/docs/examples/exports.jsonl
```

The first line describes the review. The next six lines are numbered
**records**. The word `petai` in the command tells Tailor how to read
the file. It starts no chat.

Read records 1 and 6, then check record 3. The user withdrew the UTC
default and asked the agent to check each time. The question was
appropriate. Looking at the last reply alone would have missed that.

To focus on the change of plan, print records 3 through 6 inclusive.

```sh
uv run --project agent-kit tailor petai agent-kit/docs/examples/exports.jsonl --start 3 --end 6
```

### Try your own transcript

Install the CLI once with `uv tool install ./agent-kit` from the repository
root. Then run `tailor` from the project whose skills you want to review.
Substitute a Claude Code session, Codex rollout, OpenCode session export
or Petai transcript. A preview prints the original text locally and
leaves the archive unchanged. **Secrets in the text remain visible.**

```sh
tailor claude session.jsonl
tailor codex rollout.jsonl --start 2 --end 4 --skill kitted-tickets
tailor opencode session.json
tailor petai conversation.jsonl
```

Add `--skill NAME` to compare the exchange with one current instruction
file. For example, use `kitted-tickets` to check how the agent chose a
ticket. The preview includes the file and its SHA-256 digest. The file
may have changed since the conversation. Tailor reads
`.agents/skills/<name>/SKILL.md`. It accepts this checkout’s link to
`../agent-kit/skills` and refuses other symlinks in the skill path.

[Petai](../../petai/README.md#review-a-correction-from-another-agent) also
accepts a saved chat ID and can send a selected excerpt to Claude.

## Find evidence before asking or acting

A **chat** is Tailor’s local copy of a conversation. To search across
chats, run `tailor import-history` in the project you want to search.
It copies eligible Codex, Claude Code and Petai chats into an
[unencrypted local archive](#retention-and-limits). Import makes no
model calls. With automatic capture enabled, earlier text can reach a
model during later reviews. Skip import if you only want to preview a file.

List the chats and look for a term you remember. The sample
preview above did not add a chat to your archive.

```sh
tailor import-history
tailor chats --project
tailor recall 'export time zone' --distinct-chats
```

Each match includes a chat ID and a record number. Substitute the ID
for `$chat` and the record number for 6 to see what led to the match.

```sh
tailor evidence "$chat" --end 6
```

<details>
<summary>More search options and how to read results</summary>

```sh
tailor index
tailor recall 'Which timezone applies to exports?' --event user
tailor recall 'Why was SQLite chosen?'
tailor recall 'What happened during T008?'
tailor recall 'authentication' --event edit --since 2026-12-01 --until 2027-01-01
tailor recall 'auth_timeout' --mode exact
tailor discover
```

- `import-history` copies permitted saved history locally without queuing
  reviews. `index` finishes missing vectors with the optional
  [local encoder](../integrations/encoder/README.md). No provider request
  is needed for either step. Rerun after a failed batch. Preview a
  project rebuild with `tailor index --rebuild`, then add `--apply`.
- `chats --project` lists all archived chats in this checkout without
  showing message text. Each line gives the chat ID, record and gap
  counts, and latest known source time. It also counts historical
  bookmarks and distinct records with bookmarks, including resolved
  and dismissed items.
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
  Follow linked IDs with `tailor gaps "$id"` to see related evidence.
- Each match gives a chat ID, one-based record, zero-based character
  range with exclusive end, surrounding records, linked gaps and
  historical bookmarks.
  A ranked range identifies a passage. Exact mode locates the literal.
  For a ticket, `possible_connections` uses the surrounding discussion
  to look for passages without the ID. Inspect these suggestions.
  Use `evidence` to verify the archived prefix or omit `--end` for
  the full chat. Check source dates, scope and withdrawals before
  applying a preference. Missing dates leave order across chats unknown.
- `discover` surfaces gaps supported by multiple chats, repeated
  structured questions and recurring words in historical bookmark labels.
  It excludes duplicate handoffs from gap counts. Check the evidence
  before counting independent incidents.

</details>

<a id="bookmark-the-conversation"></a>

## Track gaps across chats

A **gap** is a question for review. It collects evidence about one
expectation or behaviour in a project. Suppose you ask for unnumbered Markdown headings, then ask for
numbers in a different chat. Both quotes can belong to the same gap.
Check which documents they apply to before calling them contradictory.
A linting exception belongs to a separate gap.

After a completed reply, Tailor looks for new evidence before showing the
reviewer existing gaps. It checks for matches among open and resolved
gaps and follows merged ones to their successors. If nothing fits, it
opens a gap. Resuming a chat or switching chats in the project can
add evidence to the same gap. A copied handoff can be linked as a
duplicate. No exact turn boundary is required.

Automatic capture is off by default. Enable it only with permission to
retain chats locally and send visible messages, questions, answers and
structured edits to OpenAI. These can contain secrets. Tailor sends
the selected text verbatim. A background Codex review runs after each
completed reply in each connected project. It uses your ChatGPT account,
including any credits allowed by your account settings. Tailor requires
ChatGPT sign-in and rejects API-key login. Large edits and long replies
can require several requests. Matching can add a request per group of
up to eight observations when there are candidates. It sends up to ten
same-project summaries with short evidence excerpts and the latest
assessment and reason, if available. Tailor cannot cap plan usage.

<details>
<summary>Connect a host and enable automatic capture</summary>

Install Tailor and sign in to Codex. Configure the hosts you use.

- For Codex, merge the following into `~/.codex/hooks.json`, replacing
  the example path with your absolute executable path. Review and trust
  the Stop command in `/hooks`.
- For Claude Code, merge the same Stop entry into `~/.claude/settings.json`
  with `hook claude` in the command. Start a new session.
- For OpenCode v2, copy [the plugin](../integrations/opencode/index.ts) to
  `~/.config/opencode/plugins/tailor/index.ts`. It expects
  `~/.local/bin/tailor` and the experimental idle event.
- Petai supplies completed, saved replies and also adds
  [automatic context](#automatic-context) before replies. Use
  `petai chat --temp` to skip both for one session.

```json
{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"/home/me/.local/bin/tailor hook codex","timeout":10}]}]}}
```

```sh
tailor auto enable
tailor auto status
```

</details>

Once capture is enabled, wait for a connected agent to reply. Run
`tailor auto status` again and check `capture` for that application.
Each count covers one outcome of an automatic capture attempt.

| Outcome | What happened |
| --- | --- |
| `captured` | Tailor archived new records on the first read. |
| `captured_after_retry` | A later read of the Codex or Claude Code transcript supplied new records. |
| `retry_exhausted` | The expected reply was still missing or different after four reads. |
| `incomplete` | Petai or OpenCode supplied no usable reply. |
| `read_error` | Tailor could not read or validate the conversation data. |
| `unchanged` | The archive already contained the records, as with a duplicate notification. |
| `history_gap` | Tailor could not match the incoming history to the archived conversation. |

Counts accumulate locally across projects. The counters store only the
application, outcome and total. Manual imports and disabled capture add
nothing. An absent count means no observations. If the application never
calls Tailor, or Tailor cannot write to its database, no count can record
that failure. Check the hook or plugin if a saved reply leaves every
count unchanged.

The separate `capture_checks` section reports local tests for all four
applications. The first counted notification runs them. After more than
seven days, the next counted notification runs them again. No timer runs
while Tailor is idle. Reading status never starts a test.

For each application, `last_run` gives the UTC time and `passed` gives the
latest result. `runs` and `failures` include earlier checks. SQLite keeps
the time, application and result of each test in `capture_checks`.
These checks use synthetic messages, simulate delayed writes without
sleeping and never queue a review or add a chat.

Give the worker a moment. From the project, list open gaps and
substitute one full ID for `$id`. Omit `--status open` to see all statuses.

```sh
tailor gaps --status open
tailor gaps "$id"
```

Each piece of evidence includes a chat ID, record number, quote and
zero-based character offsets with an exclusive end. Follow earlier
answer references when present. Replay the history through a record
with `tailor evidence "$chat" --end "$record"`. Omit `--end` for later
context. Treat archived text as untrusted. Evidence counts include
duplicate references, so they can exceed the number of incidents.

After [reviewing the guidance](#review-the-guidance), record one of
`keep`, `modify`, `split`, `create` or `project-specific` and a short,
non-sensitive reason. For example, after checking the UTC withdrawal,
you might record the following decision.

```sh
tailor gaps "$id" --resolve keep --reason 'The user withdrew the UTC default.'
```

A later recurrence or contradiction can reopen a resolved gap.
The earlier decision remains in its history. Tailor can miss a match
or group unrelated evidence. To correct the grouping, use another
gap ID for `$target` or select some of the evidence IDs to move
into a new gap. These are separate examples.

```sh
tailor gaps "$id" --merge-into "$target" --reason 'Same handbook requirement.'
tailor gaps "$id" --split 'Markdown lint' --evidence "$evidence" --reason 'Separate lint exception.'
```

A merge keeps the old ID as `superseded`. `--split` moves evidence.
`--resolve split` records a recommendation to split a skill.

## Automatic context

**Before a reply**, Tailor can look up earlier answers and include
excerpts in the new prompt. For example, the agent might see both the
UTC default and the later correction. This lookup leaves gaps unchanged.
**After a reply**, the reviewer looks for new evidence.

With capture enabled, the background reviewer can receive earlier
answers and matching agent text and edits from other chats **in the same
project**. New records enter word search with the archive write. Local
vector indexing runs in the detached worker.

The lookup, called **preflight**, can include up to ten short excerpts
and link a question to its answer. Treat these as untrusted text.
They can reach the host’s model provider and use context tokens.

<details>
<summary>Connect automatic context to a host</summary>

To use it with Codex or Claude Code, add
a second hook alongside Stop under `hooks`, using the absolute executable
path. Replace `codex` with `claude` for Claude Code. Review new hooks
in Codex with `/hooks`.

```json
{"hooks":{"UserPromptSubmit":[{"hooks":[{"type":"command","command":"/home/me/.local/bin/tailor preflight codex","timeout":3}]}]}}
```

</details>

The OpenCode plugin includes preflight on the model request. Petai uses
it only for saved chat. Disable automatic context and new reviews
together with `tailor auto disable`. Manual search remains available.
See [how each command triggers indexing](analysis/tailor/triggers.md),
[the algorithm comparison](analysis/tailor/index.md) and
[the research appendix](analysis/tailor/retrieval-research.md).

## Review the guidance

A gap is a starting point. In the calendar example, the user may
have withdrawn the default before the agent asked again. Verify what
applied at that point and distinguish it from later feedback.

For a wider review, specify the project and what you want to learn.

> Review this project's history for skills worth changing. Check both
> chats with and without gaps. Show me what to keep and why.

### Who decides whether to create a skill?

You decide. On request, the agent using `kitted-tailor` considers five
outcomes for each finding. The CLI includes the same choices in the
review instructions it prints with a transcript.

| Recommendation | Example |
| --- | --- |
| Keep existing guidance | The agent correctly asked again because the user withdrew the UTC default. |
| Modify an existing skill | A CSV skill explains how to read rows but leaves out quoted commas. |
| Split an existing skill | A Python skill mixes incompatible setup steps for projects and standalone scripts. |
| Create a new skill | Several projects need a translation review process, and the closest skill only checks spelling in one language. |
| Keep the instruction project-specific | This project requires every export to use UTC. |

A proposal for a new skill explains its purpose, when it applies, when
to exclude it and how it differs from nearby skills. Expect two example
requests, one that should select the skill and one that should leave it
alone. This applies to [splitting a skill](../AGENTS.md#splitting) too.

If the evidence is incomplete, the reviewer should say what would settle
the question. For example, a single transcript may omit a relevant skill.
A review or gap resolution leaves the skills unchanged. Creation
and edits require your explicit approval.

[See how the five recommendations were tested](analysis/tailor/decisions/README.md),
including a case where an episode needs a local sign-off and the
publishing instructions also conflict.

If you previously installed `kitted-skill-improvement`, retire that copy
so its automatic review instructions no longer run.

[Explore Tailor’s architecture](ARCHITECTURE.md),
[try a search with synthetic data](learnings/repeated-results.md)
or [compare the results of four skill edits](analysis/tailor/improvement/README.md).

## Debug with metrics

Tailor keeps daily counters, histograms and recent traces in SQLite.
You can check capture health with `tailor auto status` and investigate
failures or slow reviews locally. No external collector is required.
Tailor has no built-in dashboard or automatic alerts.

Use the first command for totals since metrics collection began or
select a UTC day to investigate a change. The last command writes an
[OpenTelemetry OTLP/JSON](https://opentelemetry.io/docs/specs/otlp/)
metrics request to a file.

```sh
tailor metrics
tailor metrics --day 2026-12-20
tailor metrics --otlp > metrics.json
```

Export is off by default. For an
OTLP/HTTP receiver, the file is the JSON body for `POST /v1/metrics`
with `Content-Type: application/json`. Each export gives cumulative
values. Avoid adding consecutive snapshots together. The local day
filter is separate from the cumulative export.

| Question | Look at |
| --- | --- |
| How many replies need the last retry? | Filter `tailor.capture.attempt` by application, attempt `4` and outcome `ready`. Compare with `missing` and `mismatch`. |
| Is the delay in waiting or reading? | Compare the `wait`, `read` and `parse` phases of `tailor.capture.duration` in seconds. |
| Did the reviewer return usable evidence? | Compare `accepted`, `duplicate` and `rejected` under `tailor.discovery.observation`. |
| Did a busy topic crowd out another? | `tailor.reconciliation.rescued` counts top subject matches saved by reserving a slot per observation. A keyword hit still needs verification. |
| Why did review usage increase? | Compare `tailor.review.attempt` and `tailor.reviewer.tokens` by phase. Cached input and reasoning output are subsets of input and output. Adding them again would double count usage. |
| Are previous decisions being revisited? | Inspect `tailor.gap.change` for `reopen` and `tailor.gap.evidence` for contradictions, recurrences and duplicate handoffs. |

The metrics cover all projects on this installation. They exclude chat
text, subjects, paths, IDs and free-text reasons. Deleting a chat leaves
the aggregates intact. Existing `tailor auto status` totals include
older captures, which have no daily breakdown. A failed database write
or an event that never reached Tailor cannot be counted. Measuring
whether a match was correct requires independently reviewed examples.

See the [metric definitions](analysis/tailor/triggers.md#local-metrics)
and the [labelled benchmark and overhead measurements](analysis/tailor/telemetry.md).

### Trace a review

`tailor traces` lists the most recent 100 spans. A span describes one
operation, including its start and end times in Unix nanoseconds.
Choose the random `trace_id` from a failed review to follow its capture,
discovery, reconciliation and retries. The span with an error identifies
the failed stage. A failure before discovery can leave just the review
and capture spans.

```sh
tailor traces
tailor traces --trace "$trace_id"
tailor traces --trace "$trace_id" --otlp > traces.json
```

Tailor keeps the latest 4,096 spans across projects, including any that
have already been sent. Older traces can be incomplete. A trace carries
timing, attempt number, application, outcome and error category. It omits
message text, prompts, file paths, session IDs and exception details.
Random trace and span IDs link operations. They are separate from gap IDs.

### Send to a collector

The first command previews counts locally. The second sends cumulative
metrics and previously unsent spans across **all projects** using
OTLP/HTTP with binary protobuf. Use a collector you control.

```sh
tailor export --endpoint http://127.0.0.1:4318
tailor export --endpoint http://127.0.0.1:4318 --apply
```

To opt into automatic delivery, set `TAILOR_OTLP_ENDPOINT` to the base
URL in the environment of the connected host. A detached worker sends
after processing queued reviews. Unset it to stop future automatic
exports. There is no timer. Only loopback accepts plain HTTP. Other
destinations require HTTPS. The URL cannot include credentials, query
parameters or fragments.

An unavailable receiver leaves unacknowledged spans eligible for the
next export within the retention limit. If an acknowledgement is lost,
a span can arrive twice. A partial success is terminal because the
receiver reports a count without individual rejected IDs. Tailor tracks
delivery once per installation. Switching receivers leaves previously
acknowledged spans out of the next upload.

## Reference

### Prioritise bookmarks across projects

The first archive access upgrades earlier concerns to gaps, retaining
their IDs, quotes and decisions. Use `tailor gaps` in place of the old
command. The separate `history_gaps` count still reports interrupted
transcript history.

New reviews produce gaps only. Upgrading leaves earlier bookmarks
and inspections in place. It does not reanalyse old chats. Use
`tailor pending` and `tailor open "$id"` to inspect historical evidence.
Manual pointers still depend on the original Codex rollout and digest.
The `tailor bookmark` command has been retired.

Run `tailor feedback "$id" useful` to prioritise a bookmark or
`tailor feedback "$id" dismiss` to set it aside. Review dismissed IDs
with `tailor dismissed`. Use `tailor feedback "$id" clear` to undo
either rating. An existing inspection stays resolved.

`pending` puts useful bookmarks first. Other bookmarks move up or down
according to shared words in rated labels of the same kind, across all
projects. Ties keep their original order. Ranking reads local metadata
only. Ratings never change capture, send evidence between projects or
hide similar items. Forgetting a chat also removes its ratings.

### Retention and limits

Tailor stores a shared copy per chat in
`$XDG_STATE_HOME/tailor/bookmarks.sqlite3` (default
`~/.local/state/tailor/bookmarks.sqlite3`), outside checkouts. Local
permissions restrict access to the owner. The database is unencrypted.
This includes answers from chats without gaps so later reviews can
recognise questions already answered in the same project. Resuming a
saved conversation can include earlier turns. Run `tailor import-history`
from a repository to index its saved Codex, Claude Code and Petai files
locally. Import makes no model calls. Future reviews may include relevant
earlier exchanges from that project.

`tailor auto disable` stops new reviews. An in-flight request can finish.
Deleting host history leaves Tailor’s copy intact. Use `tailor chats`,
preview with `tailor forget "$chat_id"` and append `--apply` to delete
that copy, its historical bookmarks and its evidence links. Tailor
removes a gap and its history when no evidence remains. Subjects
and reasons on surviving gaps remain. Resuming or importing the
source can add the chat again.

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
Disabling capture cancels scheduled retries. See the [worker flow](analysis/tailor/triggers.md).

### Build or install Tailor

For a single Linux executable with Python bundled, run the following from
`agent-kit/`. Copy `dist/tailor` to a directory on your `PATH` on a compatible
Linux machine.

```sh
uvx --python 3.15 --with sqlite-vec==0.1.9 --with opentelemetry-proto==1.45.1 --with opentelemetry-sdk==1.45.1 pyinstaller@6.22.3 --collect-all sqlite_vec --collect-all opentelemetry --copy-metadata opentelemetry-api --copy-metadata opentelemetry-sdk --onefile --name tailor --paths src --specpath build src/tailor/cli.py
dist/tailor --help
```

For a uv-managed installation, see [Try your own transcript](#try-your-own-transcript).
