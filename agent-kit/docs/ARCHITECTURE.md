# Tailor architecture

Tailor helps a coding agent recall earlier conversations and review the
instructions it followed. The [review skill](../skills/kitted-tailor/SKILL.md)
guides the agent through a review you request. It works on the current
exchange by itself. The Tailor Python package adds access to saved
history, automatic recall and background recognition.

## 1 Components

### Operation Flow

The **application** manages the conversation. Codex and Claude Code run
Tailor commands through hooks. OpenCode runs them through a plugin.
Petai calls the Tailor Python package directly.

```mermaid
flowchart TD
    hooks["Codex and Claude Code"] -->|Run configured commands| cli["Tailor CLI"]
    plugin["OpenCode plugin"] -->|Run commands| cli
    agent["Agent using the review skill"] -->|Request evidence| cli
    cli -->|Call functions| pkg["Tailor Python package"]
    petai["Petai"] -->|Call functions directly| pkg
    pkg -->|Query and update| db[("Local SQLite database")]
    pkg -->|Start for queued work| worker["Background worker"]
    worker -->|Query and update| db
    worker -->|Request recognition| llm["Codex, Claude Code*, OpenCode*"]
```

### Where the work happens

| Name in the diagram              | Responsibility                                                                                                                                                   |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Codex and Claude Code            | [Command hooks](tailor.md#bookmark-the-conversation) invoke the CLI before a reply, after it, or both.                                                           |
| OpenCode plugin                  | [Session hooks](../integrations/opencode/index.ts) translate OpenCode messages into input for the CLI and add retrieved excerpts to the model request.           |
| Agent using the review skill     | The [skill](../skills/kitted-tailor/SKILL.md) guides the agent as it compares evidence with current instructions and recommends what to keep or change.          |
| Tailor CLI                       | [Dispatches commands](../src/tailor/cli.py) to the Python package and returns results to the caller.                                                             |
| Petai                            | The [prompt handler](../../petai/src/petai/cli.py) looks up context. The [transcript writer](../../petai/src/petai/history.py) reports a completed, saved reply. |
| Tailor Python package            | Matches conversations to projects, archives records, searches evidence and queues eligible replies.                                                              |
| Background worker                | [Runs separately](../src/tailor/automatic.py) to select evidence, check returned quotes against the records and save bookmarks.                                  |
| Local SQLite database            | Stores the [archive, search index, queue and bookmarks](#3-storage) shared by the package and worker.                                                            |
| Codex, Claude Code\*, OpenCode\* | Returns quotes and labels for [recognition requests](../src/tailor/recognition.py).                                                                              |

### Inside the Tailor Python package

- **To capture a turn**, [integrations](../src/tailor/hosts.py)
  identify the project and session. The [archive](../src/tailor/archive.py) appends
  new records and queues eligible replies.
- **To recall evidence**, the [index](../src/tailor/index.py) makes records searchable.
  [Search](../src/tailor/search.py) ranks matching passages.
- **During a review**, the agent can [open a bookmark](../src/tailor/bookmarks.py)
  to read through a marked point and save a finding and reason.

\* Only Codex currently performs background recognition. Claude Code and
OpenCode can supply conversations to Tailor, but the worker cannot yet
use either application to recognise decisions.

## 2 Data flow

A **turn** starts with a user prompt and includes the agent's work and
reply. The application can call Tailor when you submit a prompt and
again when the agent finishes replying. A **hook** is code the
application runs when one of these events occurs.

The event is a **trigger**. It tells Tailor when to act. Automatic capture
also **depends on** access to the conversation. For example, a Codex
`Stop` event identifies a session and a transcript file. Tailor then
[reads the file](../src/tailor/hosts.py). The event can arrive before
the last message reaches disk, so Tailor briefly retries the read.
A notification alone cannot supply missing history.

### Before and after a reply

Suppose you said “Use uv for this project” yesterday and ask “Add pytest”
today. With automatic features enabled and both calls connected, the
application can use Tailor twice. This diagram omits the hooks and CLI
to show when the application calls the package. Solid arrows show
requests and actions. Dashed arrows show results.

```mermaid
sequenceDiagram
    participant H as Application
    participant T as Tailor Python package
    participant W as Background worker
    participant R as Codex via OpenAI
    H->>T: 1 · Look up “Add pytest”
    T->>T: 2 · Search this project
    T-->>H: Matching excerpts, if any
    Note over H: 3 · Agent replies
    H->>T: 4 · Report completed reply
    T->>T: 5 · Archive and index new records
    opt New eligible reply
        T->>W: 6 · Queue job and start worker
        W->>W: 7 · Read records and add optional vectors
        W->>R: 8 · Send selected evidence
        R-->>W: Quotes and labels
        W->>W: 9 · Check quotes and save bookmarks
    end
```

**Before the reply (1–3),** [preflight](../src/tailor/memory.py) may
find the earlier uv instruction. The application can include up to ten
short excerpts in the model request. This can prevent a mistake, but it adds
latency and an old instruction may have been withdrawn. Preflight
neither archives the new prompt nor queues work.

**After the reply (4–9),** Tailor saves visible messages, questions and
edits locally. If the agent used pip, a separate worker can send selected
evidence to OpenAI and flag the choice for inspection while you continue
the conversation. It cannot undo the command.
A verified quote can still carry the wrong label, and a searchable
turn can have no bookmarks.

**When you request a review,** the agent uses the [review skill](#5-skill-review)
to assess whether the choice was justified. Neither automatic call
requires the skill. Saving a bookmark does not trigger a skill review.
You decide whether to change the instructions.

### How each application calls Tailor

| Application           | Before a reply                                                                                       | After a reply                                                                                                          |
| --------------------- | ---------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Petai                 | Saved chat calls `preflight` directly and adds the result to the request context.                    | After writing a completed reply, Petai calls `completed_petai` with the session ID. Tailor reads the saved transcript. |
| Codex and Claude Code | `UserPromptSubmit` runs `tailor preflight codex` or `tailor preflight claude`.                       | `Stop` runs `tailor hook codex` or `tailor hook claude`. Tailor reads the transcript named in the event.               |
| OpenCode v2           | The plugin's `context` hook runs `tailor preflight opencode` when the last message is from the user. | The `experimental.idle` hook fetches session messages and passes selected content directly to `tailor hook opencode`.  |

**Petai** declares Tailor as a [Python dependency](../../petai/pyproject.toml).
Saved chats need no separate hook configuration. Petai controls when
to call Tailor. Tailor's [automation setting](../src/tailor/automatic.py)
controls whether those calls retrieve or archive evidence. Petai skips
both calls for `petai chat --temp`. Interrupted and failed replies skip
the completion call.

**OpenCode** uses a [plugin](../integrations/opencode/index.ts) to
connect [session hooks](https://opencode.ai/docs/build/plugins/server)
to commands. The plugin can change the outgoing model request and read
session messages without depending on a transcript file layout. It
must track an experimental hook and [wait for the local queue write](../tickets/closed/t008.md#verification)
before the standalone server exits. It does not wait for recognition.

### What happens without a trigger?

Automatic features are off by default. `tailor auto enable` enables
both paths across connected applications without installing hooks.
In Codex or Claude Code, a `Stop` hook alone makes new replies searchable
but provides no automatic context. A prompt hook alone retrieves existing
evidence but leaves new replies out of the archive.

Tailor does not poll for missed turns. [Manual import](tailor.md#find-evidence-before-asking-or-acting)
adds available history to local search without queuing recognition.
Manual search still works with automation disabled. Check
[permissions and account usage](tailor.md#bookmark-the-conversation)
before enabling automation.

## 3 Storage

Tailor keeps its archive, search index, review queue and bookmarks in
one [SQLite database](../src/tailor/bookmarks.py) outside the checkout.
The default location is `~/.local/state/tailor/bookmarks.sqlite3`.
An absolute `XDG_STATE_HOME` replaces `~/.local/state`. The database
is owner-only and unencrypted. Filtering can miss secrets.

Each archived **chat** represents one application session in a project.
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

| Starting point | Command                           | Evidence returned                                                                                   |
| -------------- | --------------------------------- | --------------------------------------------------------------------------------------------------- |
| Bookmark ID    | `tailor open "$id"`               | History through the marked record. For automatic bookmarks, the final `focus` identifies the quote. |
| Chat ID        | `tailor evidence "$chat"`         | Full archived history. Add `--end N` to stop at record N.                                           |
| Record number  | `tailor evidence "$chat" --end N` | The chat ID disambiguates records with the same number in different chats.                          |
| Project        | `tailor chats --project`          | Chats with and without bookmarks, including counts of distinct marked records.                      |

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

| Finding                                                                   | Recommendation                                  |
| ------------------------------------------------------------------------- | ----------------------------------------------- |
| The current rule covers the case, even if the agent missed it.            | Keep the guidance.                              |
| A reusable fix fits the skill's purpose.                                  | Modify the skill.                               |
| One skill covers distinct workflows with incompatible setups or defaults. | Split the skill and identify what stays shared. |
| A reusable task falls outside existing skills.                            | Propose a new skill.                            |
| A convention depends on one project.                                      | Keep the instruction in that project.           |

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

| Goal                      | Command                                              | Example result                                                                        |
| ------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Find multiple mentions    | `tailor recall 'calendar timezone'`                  | Ten records from `log-Calendar`                                                       |
| Compare conversations     | `tailor recall 'calendar timezone' --distinct-chats` | The log first, then `c12`                                                             |
| Find the user's own words | `tailor recall 'UTC' --event user`                   | Check whether the user later withdrew the default                                     |
| Find recurring topics     | `tailor discover`                                    | Repeated structured questions or shared bookmark words. A one-off case may be absent. |

Grouped search shows one hit per chat. Open the source to see the rest.
[Compare the measured trade-offs](analysis/tailor/improvement/README.md).

### Decide whether guidance should change

| [Test case](../tests/cases/improvement/cases.json) | Decision | Why                                                                                                                            |
| -------------------------------------------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Calendar                                           | Keep     | The rule already says to use the default only while it applies.                                                                |
| CSV parser                                         | Modify   | Splitting on every comma breaks `"London, UK"`. A CSV reader must keep that field intact and still split `east,west` into two. |

### Debugging

| Symptom                                     | First place to look                                | Test or next check                                                |
| ------------------------------------------- | -------------------------------------------------- | ----------------------------------------------------------------- |
| No saved turn                               | [Application integrations](../src/tailor/hosts.py) | [Disabled, partial and foreign turns](../tests/test_automatic.py) |
| A resumed chat has a gap                    | [Archive alignment](../src/tailor/archive.py)      | [Ambiguous overlap](../tests/test_windows.py)                     |
| Bookmark missing after capture              | [Worker and retries](../src/tailor/automatic.py)   | [Recovery tests](../tests/test_recovery.py)                       |
| Long review stopped halfway                 | [Review sections](../src/tailor/windows.py)        | [Resume tests](../tests/test_windows.py)                          |
| Wrong quote or speaker                      | [Quote validation](../src/tailor/recognition.py)   | [Recognition tests](../tests/test_recognition.py)                 |
| A rating changed the order of pending items | [Bookmark ranking](../src/tailor/bookmarks.py)     | [Cross-project ratings](../tests/test_bookmarks.py)               |
| One chat fills the results                  | [Ranking](../src/tailor/search.py)                 | [Repeated log and vector fallback](../tests/test_index.py)        |
| Wrong context around a hit                  | [Evidence lookup](../src/tailor/memory.py)         | [Detailed trigger map](analysis/tailor/triggers.md)               |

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
