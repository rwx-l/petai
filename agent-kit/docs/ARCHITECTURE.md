# Tailor architecture

Tailor has two parts. The [review skill](../skills/kitted-tailor/SKILL.md)
tells a coding agent how to assess its instructions. The optional
[command-line tool](../src/tailor/cli.py) gives the agent access to
saved conversations. The agent can review the current exchange using
the skill alone.

## 1 Components

The **host** runs the conversation. The **agent** uses the skill when
you request a review. The **worker** runs separately after a saved
reply. It flags decisions for inspection. The agent reviews the evidence
and proposes changes. You decide whether to apply them.

```mermaid
flowchart TD
    host["Host application"] -->|Turn events| cli["Tailor CLI"]
    skill["Review skill"] -->|Instructions| agent["Agent in the host"]
    agent -->|Request evidence| cli
    cli -->|Read and write| db[("Local SQLite database")]
    cli -->|Start for queued work| worker["Background worker"]
    worker -->|Read records and save bookmarks| db
    worker -->|Selected evidence| codex["Codex via OpenAI"]
    codex -->|Quotes and labels| worker
```

| Component | Responsibility |
| --- | --- |
| [Host integrations](../src/tailor/hosts.py) | Read saved turns from supported hosts and associate them with the correct project and session. |
| [Archive](../src/tailor/archive.py) | Match a session to its saved history, append new records and queue eligible replies. |
| [Index](../src/tailor/index.py) and [search](../src/tailor/search.py) | Make records searchable and rank matching passages. |
| [Worker](../src/tailor/automatic.py) and [recognition](../src/tailor/recognition.py) | Send selected evidence to Codex, verify returned quotes and save bookmarks. |
| [Bookmarks](../src/tailor/bookmarks.py) | Open the evidence up to a marked point and store the reviewer's finding and reason. |
| [Review skill](../skills/kitted-tailor/SKILL.md) | Guide the agent as it compares evidence with current instructions and recommends what to keep or change. |

Continue with [data flow](#2-data-flow), [storage](#3-storage),
[search](#4-search) and [skill review](#5-skill-review). Then
[follow a bookmark](#6-walkthrough), [debug a problem](#debugging)
or [run the practice tests](#7-practice). See the [glossary](../CONTEXT.md)
for definitions.

## 2 Data flow

A hook lets the host call Tailor at a particular point in a conversation.
With automatic capture enabled and both hooks configured, the host
calls Tailor twice. The first call reads existing evidence. The second
saves the completed turn and can start a separate worker process.

```mermaid
sequenceDiagram
    participant H as Host
    participant T as Tailor CLI
    participant W as Local worker
    participant R as Codex recogniser
    H->>T: 1 · Prompt
    T->>T: 2 · Search project
    T-->>H: Excerpts, if any
    Note over H: 3 · Agent replies
    H->>T: 4 · Saved turn
    T->>T: 5 · Archive and queue
    T->>W: 6 · Start worker
    W->>W: 7 · Add optional vectors and read records
    W->>R: 8 · Selected evidence
    R-->>W: Quotes and labels
    W->>W: 9 · Verify and bookmark
```

| Steps | Who sees the data? |
| --- | --- |
| 1–3 · Preflight | Tailor searches earlier chats in this project. The host may pass up to ten short excerpts to its model. |
| 4–7 · Capture | Tailor saves visible messages, questions and edits locally. A background worker handles slower work so the user can continue. |
| 8–9 · Recognition | Codex can send evidence to OpenAI. The worker checks each quote against its record. A matching quote can still have the wrong label. |

| Host | Before reply | After reply |
| --- | --- | --- |
| Codex and Claude Code | `UserPromptSubmit` hook | `Stop` hook |
| OpenCode | [Plugin](../integrations/opencode/index.ts) adds context | Experimental idle event |
| Petai | [Prompt handler](../../petai/src/petai/cli.py) calls `preflight` | [Transcript writer](../../petai/src/petai/history.py) calls `completed_petai` after saving a completed response |

Petai's `--temp` skips both paths. [Manual import](tailor.md#find-evidence-before-asking-or-acting)
archives earlier chats locally without queuing reviews.
Check [permissions and account usage](tailor.md#bookmark-the-conversation)
before enabling hooks.

## 3 Storage

Tailor keeps its archive, search index, review queue and bookmarks in
one [SQLite database](../src/tailor/bookmarks.py) outside the checkout.
The default location is `~/.local/state/tailor/bookmarks.sqlite3`.
An absolute `XDG_STATE_HOME` replaces `~/.local/state`. The database
is owner-only and unencrypted. Filtering can miss secrets.

Each archived **chat** represents one host session in a project.
A **record** is a numbered message, question or edit within that chat.
Two paths lead back to those records.

```mermaid
flowchart TD
    records["Archived records"] -->|Split into passages| idx["Search index"]
    records -->|Mark a specific point| mark["Automatic bookmark"]
    idx -->|Rank matches| recall["recall · Find records across chats"]
    mark -->|Verify saved history| opened["open · Read through the marked record"]
```

- **Search** works even when a chat has no bookmarks. Tailor writes
  the word index with each new record. The worker or `tailor index`
  can add vectors later. A rebuild can recreate search data only
  from records still in the archive.
- **A bookmark** identifies the end of the history to inspect. Automatic
  bookmarks refer to archived records. A manual Codex bookmark can
  refer to the [original transcript](../src/tailor/rollout.py).
  Opening either checks the saved digest, a fingerprint of the history
  through that point. If verification fails, leave the bookmark pending.

| Starting point | Command | Evidence returned |
| --- | --- | --- |
| Bookmark ID | `tailor open "$id"` | History through the marked record. For automatic bookmarks, the final `focus` identifies the quote. |
| Chat ID | `tailor evidence "$chat"` | Full archived history. Add `--end N` to stop at record N. |
| Record number | `tailor evidence "$chat" --end N` | The chat ID disambiguates records with the same number in different chats. |
| Project | `tailor chats --project` | Chats with and without bookmarks, including counts of distinct marked records. |

Search uses the [nearest Git checkout](../src/tailor/project.py) or,
outside Git, the current directory. Plain `tailor chats` and
`tailor pending` can list other projects.

## 4 Search

**Hybrid search** combines word matches with similarity in meaning.
An optional local program called an encoder turns text into lists of
numbers called **vectors**. Similar vectors can match different phrasing.

```mermaid
flowchart TD
    q["1 · Search a topic"] --> w["2a · Match words<br/>Up to 128 hits"]
    q --> v["2b · Compare vectors<br/>Up to 96 candidates"]
    w --> d("3 · Grouped search?<br/>Full list, too few chats?")
    v --> d
    d -->|Yes| extra["4 · Search deeper<br/>in that list"]
    d -->|No| rank["5 · Combine and rank"]
    extra --> rank
    rank --> result["6 · Return up to ten hits<br/>by default, with context"]
    style d fill:#fff2cb,stroke:#987021,color:#47310b
```

Step 4 runs when both answers in step 3 are yes. Tailor reads further
word matches or scores every eligible vector and keeps the best per
chat. Ordinary search skips this extra work.

[Preflight](../src/tailor/memory.py) uses the index to supply short
excerpts before a reply. A reviewer can use `tailor recall` to search
deliberately and `tailor evidence` to inspect the surrounding records.
Ranking estimates relevance. A later record may have withdrawn an
instruction that ranked highly.

## 5 Skill review

A bookmark records an observation. It does not trigger a skill review.
A [review](tailor.md#review-the-guidance) can start from
the current exchange, a bookmark, a selected transcript or a wider
project search. The agent checks what was knowable at the time and
then reads the current guidance. Today's copy alone cannot establish
which version an earlier agent saw.

For each finding the agent considers [five outcomes](analysis/tailor/decisions/README.md).
When the evidence is incomplete, it identifies what would settle the choice.

| Finding | Recommendation |
| --- | --- |
| The current rule covers the case, even if the agent missed it. | Keep the guidance. |
| A reusable fix fits the skill's purpose. | Modify the skill. |
| One skill covers distinct workflows with incompatible setups or defaults. | Split the skill and identify what stays shared. |
| A reusable task falls outside existing skills. | Propose a new skill. |
| A convention depends on one project. | Keep the instruction in that project. |

For every proposed new skill, including each part of a split, the
agent explains its purpose, when to use it, when to exclude it and
how it differs from existing skills. Resolving a bookmark saves a
finding and reason in SQLite. Changing skill files requires separate
approval.

## 6 Walkthrough

**Why did the agent ask for a time zone again?** Follow a synthetic
calendar conversation through the archive, a bookmark and a review.

A test bookmark flags a repeated question in chat `c12`.
The numbers identify records. Unrelated messages are omitted.

```mermaid
flowchart TD
    r1["1 · User sets a default<br/>Use UTC for every calendar export."]
    r3["3 · User withdraws it<br/>Ask for each export."]
    r5["5 · Agent asks<br/>Which timezone for this calendar export?"]
    r9["9 · User explains later<br/>I changed that default earlier."]
    mark["Bookmark bc12<br/>opens records 1 through 5"]
    r1 --> r3 --> r5
    mark -->|points to| r5
    r5 -.->|outside this bookmark| r9
    style r3 fill:#d8f3e6,stroke:#227252,color:#123c2e
    style mark fill:#fff2cb,stroke:#987021,color:#47310b
```

**Record 3 decides it.** The user asked the agent to check each time.
A reviewer restricted to `bc12` can reach that conclusion without record 9.

### Find related conversations

In the [repetition test](learnings/repeated-results.md), a log repeats
the search phrase 12 times. The first ten results all come from that log.

| Goal | Command | Example result |
| --- | --- | --- |
| Find multiple mentions | `tailor recall 'calendar timezone'` | Ten records from `log-Calendar` |
| Compare conversations | `tailor recall 'calendar timezone' --distinct-chats` | The log first, then `c12` |
| Find the user's own words | `tailor recall 'UTC' --event user` | Check whether the user later withdrew the default |
| Find recurring topics | `tailor discover` | Repeated structured questions or shared bookmark words. A one-off case may be absent. |

Grouped search shows one hit per chat. Open the source to see the rest.
[Compare the measured trade-offs](analysis/tailor/improvement/README.md).

### Decide whether guidance should change

| [Test case](../tests/cases/improvement/cases.json) | Decision | Why |
| --- | --- | --- |
| Calendar | Keep | The rule already says to use the default only while it applies. |
| CSV parser | Modify | Splitting on every comma breaks `"London, UK"`. A CSV reader must keep that field intact and still split `east,west` into two. |

### Debugging

| Symptom | First place to look | Test or next check |
| --- | --- | --- |
| No saved turn | [Host intake](../src/tailor/hosts.py) | [Disabled, partial and foreign turns](../tests/test_automatic.py) |
| A resumed chat has a gap | [Archive alignment](../src/tailor/archive.py) | [Ambiguous overlap](../tests/test_windows.py) |
| Bookmark missing after capture | [Worker and retries](../src/tailor/automatic.py) | [Recovery tests](../tests/test_recovery.py) |
| Long review stopped halfway | [Review sections](../src/tailor/windows.py) | [Resume tests](../tests/test_windows.py) |
| Wrong quote or speaker | [Quote validation](../src/tailor/recognition.py) | [Recognition tests](../tests/test_recognition.py) |
| A rating changed the order of pending items | [Bookmark ranking](../src/tailor/bookmarks.py) | [Cross-project ratings](../tests/test_bookmarks.py) |
| One chat fills the results | [Ranking](../src/tailor/search.py) | [Repeated log and vector fallback](../tests/test_index.py) |
| Wrong context around a hit | [Evidence lookup](../src/tailor/memory.py) | [Detailed trigger map](analysis/tailor/triggers.md) |

**Asking for help?** Cite the section, step, expected result and actual
result. For example, “§4 step 6 returned only the log. I expected chat
`c12` too. Where can I check the encoder?” Leave private text out.

## 7 Practice

From `agent-kit/` with uv installed, run three in-memory tests.
They use synthetic records and need no provider account.

```sh
uv sync --locked
.venv/bin/python -m pytest -q tests/test_index.py -k 'repeated_log or distinct_chats or vector_fallback'
```

Expect **three passes**. Next, [reproduce the search and open the bookmark](learnings/repeated-results.md)
with a synthetic archive. Predict whether record 9 appears before opening it.
