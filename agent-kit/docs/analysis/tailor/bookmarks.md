# Choosing what to bookmark

The unit of review is one occasion in a conversation. An edit can
contain twelve independent choices. Conversely, three requests for
different filenames may contain no repeated question. An instruction
that names every file by a common rule changes that result.

## Why a separate reviewer

A correction arrives too late to locate many choices. Counting similar
sentences confuses different questions with a single unanswered need.
Self-report depends on the working agent seeing the rule and noticing
its own assumptions. Even [Codex skill discovery](https://developers.openai.com/codex/skills/#skill-descriptions-in-codex-cli)
can omit descriptions from the initial list. A second reader can examine
successful work and code as well as mistakes. The tradeoff is one or more
provider requests per reply, with account usage and privacy implications.

[Codex Stop](https://developers.openai.com/codex/hooks/#stop),
[Claude Code Stop](https://code.claude.com/docs/en/hooks#stop),
[OpenCode server plugins](https://opencode.ai/docs/build/plugins/server/)
and Petai's saved reply give the collector a conversation identity and
an opportunity to record progress. The collector filters records before
storage. It validates the stored prefix and queues a review once per new
boundary. A detached [Codex execution](https://developers.openai.com/codex/noninteractive/)
uses schema-constrained output with shell, hooks, plugins and search
disabled. It receives the conversation as data. It cannot edit guidance.

## Recognition and verification

1. Keep the visible prefix for review, including exact user answers.
   Reuse stored records for every bookmark. Source expiry leaves them
   available. For a shortened history, require the same project, host
   and session and a unique exact overlap with the archived suffix
   containing both sides of an exchange. Refuse unverified joins.
2. Search earlier user messages and their preceding questions in the same
   project. Use the original question when responses to multiple
   prompts arrive together or late. Combine rare word matches with
   cosine similarity from [local MiniLM](../../../integrations/encoder/README.md).
   The first search computes missing vectors for this project. The
   model reads up to 256 tokens, with up to 600 characters each from
   the end of the prompt and start of the answer. A score of 0.32
   admits a candidate even without shared words. This is a retrieval
   heuristic. The English model and limits can miss relevant answers.
   Return up to 20 exchanges within 16,000 characters. Ties favour
   recent arrivals. Restore the selected exchanges to their original
   order within each chat so an earlier answer can be superseded.
   Import order need not reflect conversation dates.
3. Ask the model to compare meaning, scope and superseding instructions.
   Favour recall for small choices. Require a distinct literal quote in a
   new record and an earlier user answer for a repeated question.
   Distinguish occurrences of identical text. Two choices may use
   the same evidence when their labels differ. Reject invented quotes,
   ordinary questions mislabelled as decisions and wrong speakers. A
   valid quote proves where to look. The reviewer can still misread it.
4. Opening an ID verifies its prefix digest and points to the span in the
   complete containing record. Resolution records a human-directed
   inspection. It never turns a model prediction into a skill edit.

### Long conversations and retries

Split new text at lines or spaces when possible. Each request budgets
12,000 characters for new material, counting 80 per record and weighting
edits four times as heavily as prose. Keep up to 32,000 characters of
earlier chat, prioritising the first request, recent messages and earlier
answers found by the same project search within this chat. Include
linked questions with answers and use shared words for further context.
Earlier exchanges from other chats have their own budget. The reviewer
can miss a dependency across a split or a change in omitted context.

Map positions back to the original record before saving. A retry reuses a
section only for the same job, section number and digest of instructions,
review boundary and visible input. Renew the lease before each section.
Publish all marks together and discard checkpoints on success, disable
or deletion. A crash before checkpointing can still repeat a request.

## Evidence

Run the [paired cases](../../../tests/tailor-review.md#when-to-bookmark)
with synthetic transcripts. Check host delivery separately from model
judgement. Measure missed choices against individually labelled spans
and count spurious repeats separately. Check that replay creates no
extra calls, earlier IDs exclude follow-ups and unrelated projects
contribute no answers. A small smoke test cannot estimate recall in
everyday work.

## Synthetic measurements for T008

From `agent-kit/`, run `uv run python tests/cases/cli.py` for offline
retrieval. The [input pairs](../../../tests/cases/retrieval.json) each
compete against the other eleven exchanges. Use a clean home without
the optional encoder to measure lexical retrieval alone.

With account authorisation, append `--live` to score the first ten
[recognition cases](../../../tests/cases/recognition.json) or
`--live --holdout` for the second ten [examples](../../../tests/cases/holdout.json).
Use `--live --narrative` for [reports, recaps and mixed replies](../../../tests/cases/narrative.json).
Each command makes ten ChatGPT review requests. Append `--repeat` for a
second run and exact location comparison. No project history is
read. Review unexpected matches manually. A target requires the right
category and a quote overlapping at least half its labelled span.
Each bookmark can satisfy one target. The labels cover specific details,
so this measures coverage of those details. It cannot estimate the
precision of all emitted bookmarks.

| Reviewer | First set | Second set |
| --- | ---: | ---: |
| Before changes | 41/44 | — |
| Separate occurrence and implementation detail checks | 44/44 | 31/32 |
| Repeat run | 43/44 | 31/32 |
| With clarification guard | 44/44 | 32/32 |

The second set was written after the first prompt revision. Two runs
found separate choices for the OS and image version within
`ubuntu-latest`. Neither quote covered half the combined label. Another
run selected `get` within `row.get`. The clarification guard run produced 146 marks
for 76 required spans, including other small choices and inferred
assumptions. All nine required repeated questions were found. Two
earlier runs had classified ordinary questions as decisions. The
clarification guard rejects those cases. Selection can vary between
runs even with a fixed prompt.

### Additional bookmarks and consistency

An initial blinded assessment of the 70 additional marks flagged
three uncertain assumptions and one unsupported decision. The reviewer
now separates commitments from summaries and checks assumptions for
necessary dependencies. A location check found a command anchored in
a longer configuration key. Asking for disambiguating punctuation
located the command correctly in five further trials.

Two fresh runs of all 30 examples included 84 required spans and nine
cases expected to stay empty. Both kept those nine cases empty and
avoided all explicitly excluded phrases.

| Run | Required spans | Marks | Supported | Uncertain | Unsupported |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 84/84 | 143 | 140 | 1 | 2 |
| Second | 84/84 | 138 | 138 | 0 | 0 |

Separate Codex sessions received shuffled marks and the synthetic records
without target labels. They rated each mark against its evidence. The
two unsupported decisions inferred testing choices from one reported
finding. The uncertain mark was an explicit assumption whose effect on
implementation was unclear. This measures agreement with another pass
by the same provider. It cannot establish human usefulness or production
precision.

Of 165 combined locations, 116 appeared in both runs. This comparison
counts matching case, category, start, end and earlier answer, retaining
multiplicity. Different quote lengths can reduce agreement even when
both quotes identify the same choice. Replaying a completed host turn
does not rerun recognition.

A separate synthetic test resumed a shortened conversation with over
130,000 characters of retained history, a withdrawn default and a
6,881-character edit. Four requests covered the reply. All three values
were bookmarked at their original offsets. Only the question with the
still-applicable answer received a repeat bookmark.

### Finding an answer and recognising a repeat

Lexical search found 1 of 12 intended answers. The optional encoder
ranked all 12 first. A separate end-to-end test used the same questions
with a fresh local database, synthetic earlier Claude exchanges and new
OpenCode questions. It included an unrelated project and three controls
about a different chapter, deployment environment or module. Ten
questions linked to the intended answer and no control was flagged.

The reviewer saw the relevant candidates for both misses. A rule for
naming branches might not apply to every Git ref. Reporting crashes
and routing error alerts may have different destinations. Keep these
cases in the results. Treating every related subject as a repeat would
also capture legitimate questions. Neither these examples nor a high
span score guarantee coverage of other domains, languages or implicit
choices.
