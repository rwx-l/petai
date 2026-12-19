# How Tailor finds evidence for a skill review

**The user already gave a time zone. Why did the agent ask again?**
Follow one synthetic conversation from capture to a skill review.
Use the [glossary](../CONTEXT.md) to look up unfamiliar terms.

## Contents

| Section | Start here if you want to know… |
| --- | --- |
| [1 · The example](#1-the-example) | Why could a repeated question be correct? |
| [2 · One turn](#2-one-turn) | What runs before and after the agent replies? |
| [3 · Storage](#3-storage) | Which ID do I need? What survives a rebuild? |
| [4 · Search](#4-search) | Why can ten matches miss the right chat? |
| [5 · Review](#5-review) | When should a skill change? |
| [6 · Debugging](#6-debugging) | Which file and test should I open first? |
| [7 · Practice](#7-practice) | Can I try this without using anyone's history? |

**What changed?** [Bookmarks](../tickets/closed/t008.md) preserve a
decision in context. The index finds related conversations, including
ones nobody bookmarked. The [skill](../skills/kitted-tailor/SKILL.md)
guides the agent reviewing the evidence.

## 1 The example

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

## 2 One turn

The **host** is the app you talk to. A **hook** runs code when the host
reports an event. With both hooks configured and automatic capture enabled,
read this diagram from top to bottom.

```mermaid
sequenceDiagram
    participant H as Host
    participant T as Tailor
    participant W as Local worker
    participant R as Codex reviewer
    H->>T: 1 · Prompt
    T->>T: 2 · Search project
    T-->>H: Excerpts, if any
    Note over H: 3 · Agent replies
    H->>T: 4 · Saved turn
    T->>T: 5 · Archive and queue
    T->>W: 6 · Start worker
    W->>W: 7 · Index and read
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
| Petai | [Saved reply](../../petai/src/petai/cli.py) calls `preflight` | [Transcript writer](../../petai/src/petai/history.py) calls `completed_petai` after saving a completed response |

Petai's `--no-save` skips both paths. [Manual import](../README.md#find-evidence-before-asking-or-acting)
archives earlier chats locally without queuing reviews.
Check [permissions and account usage](../README.md#bookmark-the-conversation)
before enabling hooks.

## 3 Storage

A **record** is a numbered message, question or edit in the archive.
A **passage** is a slice of that record used for search.

```mermaid
flowchart TD
    chat["Chat c12"] --> records["Archive · numbered records"]
    records --> mark["Bookmark bc12<br/>Quote in record 5"]
    records --> parts["Search index · passages"]
    parts --> words["Words<br/>Available on save"]
    parts --> vectors["Vectors<br/>Optional local encoder"]
    mark --> open["open bc12<br/>Check records 1–5"]
    words --> recall["recall<br/>Return ranked matches"]
    vectors --> recall
    style records fill:#d8f3e6,stroke:#227252,color:#123c2e
    style mark fill:#fff2cb,stroke:#987021,color:#47310b
```

| If you have… | Use… | What to check |
| --- | --- | --- |
| A bookmark ID | `tailor open "$id"` | Saved history up to the marked record. The final `focus` identifies the quote. |
| A chat ID | `tailor evidence "$chat"` | Full archived history. Add `--end 5` to stop after record 5. |
| A record number | Its chat ID too | Different chats can each have a record 5. |
| A project | `tailor chats --project` | Count unmarked chats and compare bookmark counts with distinct marked records. |

Opening a bookmark checks its saved **digest**, a fingerprint of the
history through that record. If the check fails, leave the bookmark
pending. Rebuilding the index can recreate
search data only from records still in the archive.

**Privacy.** The [local SQLite database](../src/tailor/bookmarks.py) is
owner-only and unencrypted. Filtering can miss secrets. Search uses the
nearest Git root or, outside Git, the current directory. Plain
`tailor chats` and `tailor pending` can list other projects.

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

## 5 Review

When asked to review a **skill** (reusable instructions), compare the
evidence with today's wording. The earlier agent may have seen a different version.

```mermaid
flowchart TD
    known("1 · Is the requirement clear?") -->|No| missing["Identify missing evidence"]
    known -->|Yes| rule("2 · Could today's rule<br/>allow the mistake?")
    rule -->|No| keep["Keep the rule<br/>Check how it was used"]
    rule -->|Yes| shared("3 · Would a fix help<br/>another project?")
    shared -->|No| local["Keep it local"]
    shared -->|Yes| propose["4 · Propose wording<br/>Test both cases"]
    style keep fill:#d8f3e6,stroke:#227252,color:#123c2e
```

| [Test case](../tests/cases/improvement/cases.json) | Decision | Why |
| --- | --- | --- |
| Calendar | Keep | The rule already says to use the default only while it applies. |
| CSV parser | Revise | Splitting on every comma breaks `"London, UK"`. A CSV reader must keep that field intact and still split `east,west` into two. |

Resolving a bookmark records a finding and reason. Editing a skill needs
separate approval.

## 6 Debugging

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
