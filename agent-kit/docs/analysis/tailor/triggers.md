# How Tailor builds and uses the index

A **chat** is a conversation in Tailor's private archive. A
**record** is one visible message, question or structured edit. A
**passage** is an overlapping slice of a record used for search. A
**gap** groups verified evidence about an expectation or behaviour.
Records remain searchable even when they support no gap.

The [algorithm comparison](index.md) explains the choices and reports
the misses. [Installation](../../tailor.md#track-gaps-across-chats)
covers host settings. This guide traces the installed implementation
from [CLI dispatch](../../../src/tailor/cli.py) through the database.
The grouping experiments in the comparison only run in the benchmark.

## Trace one conversation

Imagine a saved exchange in a checkout. The assistant asks which time
zone to use for Orion exports. The user replies “UTC across Orion.”
Later they write “I withdraw that default. Ask each time.”

1. A completed-turn hook or explicit import supplies the history.
   The archive assigns a chat ID and record numbers. Word search can
   find the records as soon as the write commits.
2. A worker or `tailor index` computes missing local embeddings. The
   first answer passage includes its question in the search input.
   The archive keeps all three original texts separate.
3. A new prompt asks about the next export. Preflight can quote the
   question with its answer, or the answer with the withdrawal. It
   may miss the third record if it retrieves only the question.
4. A manual lookup gives more surrounding evidence. Inspect all
   three records before treating UTC as an applicable preference.
   The [competition tests](index.md#did-the-agent-also-receive-the-withdrawal)
   show why this check matters.
5. If the agent asks again, a separate post-reply review can see the
   earlier exchange. It should treat the withdrawal as a reason the
   new question may be justified. The worker can link all three observations to
   one gap. A person can then assess the guidance.

```mermaid
flowchart TD
    P[Prompt submitted] --> F[Preflight lookup]
    F -->|Excerpts if enabled| H[Host model request]
    H --> S[Completed saved reply]
    S --> A[Validate and append visible records]
    I[import-history] --> A
    A --> W[Commit records, links, passages and FTS5]
    W -->|New reviewable turn only| Q[Queue and launch worker]
    Q --> V[Fill pending project vectors locally]
    B[index or applied rebuild] --> V
    V -->|Worker path only| R[Retrieve earlier evidence and review]
    R --> C[Verify quotes and find project gaps]
    C -->|Compare candidates when present| M[Save gaps and evidence]
    W --> L[Local lookup]
    V --> L
    M --> L
    L --> C[recall, evidence and discover]
```

The worker queue row is written in the same transaction as the new
records. The detached process starts after commit. The diagram shows
logical dependencies. A manual import alone never launches this worker.
The [search comparison](index.md#when-similar-answers-compete)
measures retrieval separately from review.

## Trigger map

Run project commands inside the intended checkout. Tailor uses the
[nearest resolved Git root](../../../src/tailor/project.py) or the
current directory if it finds none. A nested repository, worktree or
moved checkout can have a different scope. The archive lives outside
the checkout in `$XDG_STATE_HOME/tailor/bookmarks.sqlite3`, defaulting
to `~/.local/state/tailor/bookmarks.sqlite3`. It is plaintext with
owner-only local permissions.

| Trigger | Scope and effect | Can it involve a provider? |
| --- | --- | --- |
| `tailor auto enable` | Machine-wide switch for configured integrations. No backfill or hook installation. | Subsequent host events can |
| `tailor traces` | Inspect recent trace spans. Use `--trace ID` to follow one capture and its reviews. `--otlp` writes OTLP JSON. | No |
| `tailor export --endpoint URL` | Preview local counts. Add `--apply` to send to the selected OTLP/HTTP collector. | Collector only, with `--apply` |
| `tailor metrics` | Cumulative local metrics, optionally filtered to one UTC day with `--day YYYY-MM-DD`. Use `--otlp` alone for a cumulative OTLP/JSON request on stdout. | No |
| `tailor auto status` | Reports global enablement, capture counts, local test results, chat counts by host, history gaps, review states, errors and helper presence | No |
| `tailor auto disable` | Suppresses new preflight and automatic capture. Cancels queued, retry and running job states and clears checkpoints. Keeps evidence. | An already sent request may finish |
| `tailor import-history` | Reads permitted saved files for this project. Adds missing archive records, links and word postings. Returns counts by host. | No |
| `tailor index` | Encodes pending passages for this project if the helper exists. Reports `passages`, `encoded` and `encoder`. | No |
| `tailor index --rebuild` | Previews the project. Add `--apply` to recreate passages, word postings and available vectors from archived records. | No |
| `tailor preflight codex`, `claude` or `opencode` | Reads a prompt event on stdin. Returns a host context envelope or no context. No prompt saved or review queued. | The host may forward the excerpts |
| `tailor hook codex`, `claude` or `opencode` | Receives a completed turn on stdin. If eligible, appends records and requests a worker. | A review can follow |
| `tailor process JOB` | Internal worker entry point. Fills local vectors, claims review work and checks other due jobs. | Yes, for eligible reviews |
| `tailor retry` | Previews failed and due work across projects while enabled. Add `--apply` to resubmit. | Only on application |
| `tailor recall QUERY` | Searches this project and returns contextual matches and any suggested ticket connections. Optional `--distinct-chats` can search beyond the usual shortlist | No |
| `tailor evidence CHAT` | Verifies and returns the archived conversation in this project. Optional `--end N` selects an inclusive prefix. | No |
| `tailor discover` | Groups recurring gaps, structured questions and historical bookmark terms within the project. Default ten leads. | No |
| `tailor chats` | Lists archive IDs, project paths, sources and session IDs across projects. `--project` restricts output to local chat IDs, counts and latest known times | No |
| `tailor forget CHAT` | Looks up a global archive ID. Add `--apply` to remove its archive copy and dependent data. | No |
| `tailor gaps`, `tailor gaps ID` | List project gaps or read evidence and decisions. | No |
| `tailor gaps ID` with `--resolve`, `--merge-into` or `--split` | Record an assessment or regroup evidence. Each change requires a reason. | No |
| `tailor pending`, `tailor dismissed` | Global local bookmark lists. Ratings affect priority and visibility. | No |
| `tailor feedback ID useful`, `dismiss` or `clear` | Updates a rating. No embedding update or new review. | No |
| `tailor open ID`, `tailor resolve ID --finding … --reason …` | Open evidence or store a completed inspection by bookmark ID. Opening accepts `--skill NAME`. | No |
| `tailor codex FILE`, `claude FILE`, `opencode FILE`, `petai FILE` | Prepare an offline preview directly from a supplied file. No archive import. | No |

First access to storage can initialise tables or migrate a legacy
archive even from an otherwise read-only command. Use the ID from `tailor gaps`
to inspect or resolve a gap. Each piece of evidence has its own ID,
which you can use to split a gap. Use the chat ID
from `recall` or `chats` for evidence and deletion. Use the bookmark
ID from `pending` or `dismissed` for inspection and ratings.

## Before the host replies

| Host | Before generation | After a reply |
| --- | --- | --- |
| Codex | `UserPromptSubmit` runs `tailor preflight codex` after hook trust. Checks home and applicable project history settings. | `Stop` runs `tailor hook codex` against the saved rollout |
| Claude Code | `UserPromptSubmit` runs `tailor preflight claude` | `Stop` runs `tailor hook claude` against the saved session |
| OpenCode | The [plugin](../../../integrations/opencode/index.ts) reads text from the last user message on the context hook and adds returned text to the model request | Experimental idle hook passes visible turns, supported questions and completed edits to `tailor hook opencode` |
| Petai | [Saved chat](../../../../petai/src/petai/cli.py) calls the Python preflight function on a thread and prepends its result to request context | [Completed saved replies](../../../../petai/src/petai/history.py) call `completed_petai` directly. Interrupted or failed replies do not trigger it. |

Petai's `--temp` bypasses both integrations. A saved user message
contains the operator's input, without the retrieved excerpts. The
separate resume feature can also supply prior completed turns.
The preflight trigger is a prompt or host request. There is no hook
before every individual reasoning step, tool call or internal decision.

The CLI expects a JSON object with `hook_event_name` equal to
`UserPromptSubmit`, the actual `cwd` and a text `prompt`. It rejects
mismatched working directories and events carrying an agent ID.
[Preflight](../../../src/tailor/memory.py) trims the query,
uses up to 1,024 characters and checks automatic enablement. It reads
existing evidence only. It never waits for the vector backlog to drain.

- A lexical match or one cosine score of at least 0.26 admits the
  query. Individual semantic candidates need at least 0.15. Word hits
  can still enter separately. The 1.25-second encoder timeout permits
  fallback to words. A SQLite progress handler checks a 1.6-second
  deadline. The host invocation can take longer. The OpenCode plugin
  gives the preflight child two seconds. The documented Codex and Claude
  hook examples use three seconds.
- Return at most ten distinct chat-record pairs. Show up to 240
  characters per main excerpt, with omission markers where needed.
  For a long passage, start up to 80 characters before the longest
  matching query term. If no word overlaps, use the passage start.
- A question, assistant message or user message can attach up to
  140 characters from one later user record. Prefer an explicit
  reply to this record, otherwise use an eligible unlinked turn.
  A following user turn can cover a different topic.
- Output includes a caution, chat and record IDs, source time when
  known, event type and main excerpt offset. The host reads
  `hookSpecificOutput.additionalContext`. A disabled, invalid or
  failed lookup can produce `{}` or empty output. Background CLI
  paths deliberately swallow expected failures. Exit zero alone
  cannot establish delivery.

Use this local diagnostic from the project to inspect the returned
envelope. It prints private history if a match exists. It sends no
request to a host model.

```sh
python3 -c 'import json, os; print(json.dumps(dict(hook_event_name="UserPromptSubmit", cwd=os.getcwd(), prompt="Which timezone applies to exports?")))' | tailor preflight codex
```

## After the host replies

[Host intake](../../../src/tailor/hosts.py) checks enablement, event
kind, session identity and working directory. Codex and Claude Code
must supply an absolute transcript path under the expected history
directory. Tailor retries a missing final message briefly to allow
the host to finish writing. OpenCode supplies messages directly.
Its historical session exports can be previewed. The bulk importer
does not scan OpenCode's database.

After the archive commits, a separate transaction updates `capture_counts`. This
transaction [checks whether local tests are due](../../../src/tailor/capture.py),
so concurrent deliveries share one run. The first notification and the
first one more than seven days after the last run each produce four
`capture_checks` rows. Each row holds a UTC Unix timestamp, application
and pass or fail result. A failure in one reader leaves the others testable.

[Local metrics](#local-metrics) separate real attempts from synthetic
checks. Detecting missing notifications requires an independent count
of completed replies from the application.

[Extraction](../../../src/tailor/conversations.py) keeps visible user
and assistant messages, supported structured questions and edits.
It preserves their text, including any credentials. A structured edit
can describe a proposed change. Check the host record before claiming
that the edit succeeded. Raw shell output, hidden reasoning, unsupported
tool formats and content removed before capture can be absent.

[Archive append](../../../src/tailor/archive.py) serialises writers with
`BEGIN IMMEDIATE`. A chat is identified by project, host and session.
It checks a running SHA-256 digest of each prefix's event types and
texts. Redelivery can add missing source times or answer links
without creating another review. Source timestamps and answer links
are separate metadata outside that digest.

If a resumed transcript has a different prefix, the archive accepts
an older unchanged prefix or reconnects a unique unchanged suffix that
contains both a user and an assistant or question record. Ambiguous
overlap records a history gap and prevents the merge. A later aligned delivery
can clear the history gap. Zero history gaps cannot prove every host file was readable.

### Which database triggers run?

The [index module](../../../src/tailor/index.py) contains the schema.
Normal indexing runs in Python during append and worker processing.
The SQL triggers handle cleanup.

| Event | What changes |
| --- | --- |
| First migration | Replace the old answer-only vector cache. Build passages and FTS5 entries from all archived chats. New vectors remain pending. |
| New records | Add one-based records, known UTC times and reply links. Insert 640-character passages at 560-character strides. Index the body and, on a first answer passage, its eligible prompt. |
| Late explicit reply link | Delete that answer's old passages and recreate them with the linked question. New IDs invalidate stale encoder results. |
| Worker or manual index | Encode at most 128 pending passages per batch. Prefix a first answer passage with up to the final 320 characters of the prompt. Store a 384-float vector and a project-partitioned 384-bit sign vector. |
| `remove_record` after deleting a record | Delete its passages, cascading through `remove_passage` |
| `remove_passage` after deleting a passage | Delete the matching FTS5 posting, binary vector and float vector |
| `remove_time` after deleting a record | Delete that record's source timestamp |

The local [encoder](../../../integrations/encoder/encode.py) truncates
at 256 tokens. The stored passage can contain details beyond the model
input. A rebuild replaces the derived passages for one project, commits
the lexical index, then fills missing vectors. A failed batch can be
resumed with `tailor index`. A worker saves only still-pending passage
IDs belonging to the selected project. This protects a concurrent
forget or rebuild from a stale encoder response.

### What reaches the separate reviewer?

[Automatic processing](../../../src/tailor/automatic.py) adds a job
only for new reviewable content when enabled. A first delivery can
archive earlier turns while reviewing only the newly completed reply.
The detached worker first tries to fill the project's vector backlog,
then claims a job. A missing helper leaves word search available.

1. Load and verify the current archive through the job's last record.
   Look for earlier user exchanges in other chats in this project.
   The cutoff uses archive insertion order before the job's last
   record. Same-chat recovery for long histories stops before the
   first new record. These cutoffs are independent of host timestamps.
2. Use the new structured questions and assistant questions as search
   inputs. Without a question, use assistant keywords for answer lookup.
   The reviewer path has a 0.32 semantic floor and can also use word
   matches. It keeps up to 20 user exchanges within 16,000 characters
   including their prompts. It tries to include a following user turn
   and restores record order within each chat.
3. Search other chats for assistant work and edits using up to 1,024
   characters of new non-user text. Keep up to four passages before
   the first new record. These support interpretation. They cannot
   serve as the cited earlier **user answer** to a repeat.
4. [Windowing](../../../src/tailor/windows.py) limits new material
   to a 12,000-unit budget with edits weighted fourfold. It selects
   up to 32,000 units of same-chat history with per-piece overhead.
   Other-chat material is added separately. These budgets count characters
   with overhead. Actual provider token counts vary.
5. [Recognition](../../../src/tailor/recognition.py) checks for ChatGPT
   sign-in and launches an ephemeral, read-only Codex review. It
   disables nested hooks and tools. This step can consume account
   usage even though indexing itself is offline. Discovery sees new
   records and earlier context before seeing any candidate gaps.
   Tailor verifies the quote, occurrence, speaker and any earlier answer
   against the supplied records and restores the original offsets.
6. [Reconciliation](../../../src/tailor/reconciliation.py) ranks open,
   resolved and merged subjects in the same project. It uses word overlap
   and archive search, including vectors when available. Rare subject
   words carry more weight. Each observation reserves its strongest
   keyword match, if one exists, before the shared ranking fills unused
   slots. A repeated candidate occupies one slot. Merged subjects
   identify their successors. With candidates, an additional Codex request
   compares up to eight observations with up to ten summaries. Each can
   include three former subjects, two examples of up to 200 characters
   each and up to 240 characters of the latest assessment reason.
   No candidates means no comparison request.
7. Tailor checks the returned numbers and relationships, then commits
   evidence, gaps and job completion together. A stale candidate
   list triggers a retry. A duplicate handoff adds a reference. A
   recurrence or contradiction can reopen a resolved gap if its
   record is newer than the assessment. For undated evidence Tailor uses
   the time the job was queued. Check the original chronology manually
   when the source date is missing.

A worker can process other due jobs after its own. It renews a
five-minute lease and reuses completed sections on retry only when
the review input digest still matches. Eligible transient failures
have delays of 15 and 90 seconds. A later event can wake stalled
work. There is no permanent watcher of history directories.

## Local metrics

[Metrics](../../../src/tailor/metrics.py) use daily SQLite aggregates.
Each `metric_points` row records the UTC day, metric, fixed attributes,
bucket, first timestamp, sample count and sum. A worker buffers measurements
during model calls. Each sample carries the UTC time when it was
observed, including when persisted after midnight. The earliest timestamp
wins even if a slower worker finishes last. The archive and queue commit
first. A second transaction saves telemetry. Telemetry failure can lose
a batch of measurements while preserving reviewed evidence and avoiding
a second provider request. A cancelled or crashed worker can lose its
buffer. No historical measurements are inferred.

All names below start with `tailor.`. OTLP attributes use the same prefix.
The [cumulative streams](https://opentelemetry.io/docs/specs/otel/metrics/data-model/)
use monotonic sums and explicit histograms. A histogram has an upper
inclusive bound per bucket plus a final overflow bucket. Local summaries
show each bucket's count separately. Duration units are seconds.

| Metric | Measurement |
| --- | --- |
| `capture` | Notifications by source and final outcome. One per counted event. |
| `capture.attempt` | Each read by source, attempt number, availability of a final reply for comparison and outcome. OpenCode and Petai have one attempt. |
| `capture.duration` | Time waiting for each retry, reading a file or parsing complete JSON lines. File sizes are grouped below 64 KiB, below 1 MiB and larger. OpenCode parsing uses in-memory messages. |
| `capture.check` | Synthetic checks by application and pass or fail. They do not increment real attempt counts. |
| `review.attempt` and `review.duration` | Count and elapsed time by application and outcome. Retry and failure counts include the error category. Backoff and queue time are excluded. |
| `review.checkpoint` | Completed discovery sections reused during a retry. |
| `reviewer.request.duration` | Time and count of Codex CLI review invocations by phase and outcome. A returned JSON object can still fail evidence validation. Login checks are excluded. |
| `reviewer.input` | Bytes supplied to review invocations on stdin. Excludes model output and any additional provider context. |
| `reviewer.tokens` | Tokens reported by Codex at turn completion. Input includes cached input. Output includes reasoning output. Keep each subset separate. These counts do not establish a billable amount. |
| `reviewer.usage_missing` | Responses without reported token counts. No estimate is substituted. |
| `discovery.observation` | Accepted, duplicate or rejected observations in discovery responses. |
| `reconciliation.batch.size` and `reconciliation.candidates` | Histograms of observations per comparison batch and distinct candidates before the ten-item limit. Zero candidates skips a model call. |
| `reconciliation.keyword_coverage` | Under `policy=best_subject`, `retained` means the highest-scoring subject reached the shortlist. `none` means there was no keyword match. Older samples without a policy counted any overlap. Neither measures correctness. |
| `reconciliation.rescued` | Top subject matches that would fall outside the ten slots under the shared ranking. |
| `gap.evidence` | Newly linked evidence by application, kind and relation. Duplicate handoffs are separate from independent observations. |
| `gap.change` | Openings, decisions, reopenings, merges and splits. A split opens a new gap and records `split-off` on the original. |

The [trace implementation](../../../src/tailor/traces.py) records a
lightweight capture span. A local job key connects it to the detached
worker. Only random trace and span IDs leave the archive. The worker
uses an isolated OpenTelemetry SDK provider to create timed review and
stage spans. [Collector delivery](../../../src/tailor/collector.py) runs
outside archive write transactions. See [the configuration and retention
limits](../../tailor.md#send-to-a-collector).

## Inspect and maintain the archive

```sh
tailor auto status
tailor import-history
tailor index
tailor recall 'Which time zone applies to exports?' --event user
tailor recall 'auth_timeout' --mode exact --event edit
tailor recall 'authentication' --mode hybrid --since 2026-12-01 --until 2027-01-01
tailor recall 'What happened during T008?' --limit 5
tailor discover --limit 5
```

Import counts represent chats read, including unchanged chats. Import
can run with automatic capture disabled. It can skip files with broken
messages, invalid ownership, mismatched scope or unsupported formats.
A successful index report can still show fewer encoded passages when
the optional helper is absent.

[Search](../../../src/tailor/search.py) defaults to ten records.
`--mode exact` selects the longest query token in the body index and
checks the literal against the full record. It returns the first
occurrence per record in descending passage ID order. `--mode lexical`
uses FTS5 ranking. `--mode semantic` requires the helper. `hybrid`
combines the lists and can fall back to words. The semantic shortlist
is selected within a project before applying date and role filters.
A selective filter can therefore miss a relevant result. An installed
encoder does not guarantee every passage has a vector.

UTC dates are inclusive at the start and exclusive at the end. Unknown
dates do not satisfy a date bound. Filters constrain the hit, while
surrounding evidence can extend beyond them. For a hit, read the
zero-based character range with exclusive end and the one-based record.
Context includes up to two neighbouring records on either side, the
prompt, explicit replies and the next user turn when present. It also
includes linked gaps and historical bookmark metadata. A hybrid ticket query can run a
second search using the first ticket hit's surrounding text. Treat
`possible_connections` as leads. They have no verified ticket edge.

Use `tailor evidence "$chat" --end 12` for a verified prefix or
omit `--end` for the whole chat. Use `tailor open "$id"` for a
bookmark's evidence and focus. The latter may refer to a legacy
pointer that still depends on the original host rollout.

### What learns from a rating?

[Bookmark ranking](../../../src/tailor/bookmarks.py) compares words in
same-kind labels with explicit useful and dismiss votes across projects.
The signed similarity changes pending order and the order of supporting
marks in discovery. Discovery groups repeated normalised structured
questions, gaps and historical bookmark terms across chats. It does not
establish causality, retrain MiniLM or change preflight scoring.
Dismissed bookmarks remain recoverable. Resolving an inspection and
rating a bookmark are separate operations.

### Recovery and deletion

- **Missing new history.** Check `tailor auto status`, the host's
  installed hooks and history settings. For saved files run
  `tailor import-history` and `tailor index`. A rebuild alone never
  rereads host files.
- **Stale derived data.** Preview with `tailor index --rebuild`.
  Apply with `tailor index --rebuild --apply`. Archive IDs and
  record numbers remain the evidence references.
- **Failed review.** Inspect the failure counts and run `tailor retry`
  to preview. Use `tailor retry --apply` only when another provider
  request is intended. Indexing can succeed while review fails.
- **Remove a chat.** Inspect `tailor chats`, verify the project and ID,
  then preview with `tailor forget "$chat"`. Adding `--apply` removes
  that archive copy, index rows, reviews, evidence links and historical
  bookmarks, anchors, ratings and inspections. Gaps with no remaining
  evidence are removed along with their decisions. A linked mark in another
  chat may then show its earlier answer as unavailable. The host source
  remains and can be imported again. Deleting the host source alone
  also leaves the archive intact.

### Verification boundary

A disposable home with one synthetic Codex transcript and no encoder
produced three passages, zero vectors and two exact hits for
`auth_timeout`. A disabled preflight returned `{}`. Enabling it
returned the earlier answer without queuing a review. After a rebuild
and applied forget the same lookup returned no hits. The tests for
[host capture](../../../tests/test_automatic.py),
[index behaviour](../../../tests/test_index.py) and
[Petai saved sessions](../../../../petai/tests/test_cli.py) cover
the other paths with isolated state and doubles. These checks do not
measure whether a live model used the right evidence.
