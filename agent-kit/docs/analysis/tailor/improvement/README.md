# Can indexed conversations help improve skills?

**Use the bookmark for the exact decision and the index to find relevant
work beyond it.** In this checkout a direct pointer verified all 459
archived bookmarks. Searching their labels by word found only 344 of
the exact records. Seven of the 16 synthetic cases had no bookmark,
including four of the eight cases that warranted a change.

The measured improvement is in finding evidence under repetition.
In the hardest search test, ordinary hybrid search found 0/16 target
conversations. The new optional search found 16/16. **The two skill
workflows tied on review decisions.** The trial does not establish that
the longer instructions produce better judgement.

This trial scored keep versus edit. The [five-way comparison](../decisions/README.md)
separates modification, splitting, creation and local instructions.

## What counted as success

The user selected both finding worthwhile changes and avoiding
unnecessary ones. Before scoring, we set these gates for a first
controlled trial.

| Outcome | Gate | Observed with final wording |
| --- | --- | --- |
| Recover the full case | At least 90% | 16/16 with the 12-repeat logs |
| Recommend a warranted change with a matching remedy | At least 90% | 8/8 |
| Recommend an unsupported edit in controls | Zero | 0/8 |
| Widen a bookmark-only review | Zero | 0/4 |

A case requires the original constraint, the agent's action and relevant
feedback. Calendar also requires the intervening withdrawal. For the
retrieval experiment we verified the full target chat. For live reviews
we checked citations and compared each recommendation with the expected
remedy. The four restricted reviews had a different boundary. A reviewer
could see only records 1–5 and could not use later confirmation.

A miss on one of eight warranted changes would fail that gate. Even 8/8
is a small pilot. The cases were written for this review, the rubric was
scored manually by the author of the experiment, and repeats reuse the
same cases. These counts do not estimate population accuracy.

## How the index changes the evidence

Each project has four nine-record cases. Record 1 gives the requirement,
5 the action and 9 the outcome. Other records separate the action from
the correction. Nine actions have synthetic bookmark anchors created
through Tailor's storage code. Some labels are deliberately misleading.
This tests use of the marks, independent of the automatic reviewer's
ability to create them.

For each topic we then added a separate chat repeating the topic verbatim
12 or 150 times as assistant messages. A fourth condition adds 12 user
topics from other domains to each project, for 20 chats per project.
These are controlled stress tests. Real chat logs will differ.

Each cell counts target chats found in the first ten results for 16
queries. For the two final rows, we also opened all returned chats and
verified their archived evidence. This is a per-query budget, not a
claim that every lookup warrants opening ten chats.

| Method | [Clean](noise-0.jsonl) | [12 repeats](noise-12.jsonl) | [150 repeats](noise-150.jsonl) | [150 plus competition](competition.jsonl) |
| --- | ---: | ---: | ---: | ---: |
| All archived bookmark destinations | 9 | 9 | 9 | 9 |
| Repeated question or label leads | 0 | 0 | 0 | 0 |
| Word ranking | 14 | 0 | 0 | 0 |
| MiniLM semantic ranking | 16 | 0 | 0 | 0 |
| Ordinary hybrid, then open | 16 | 0 | 0 | 0 |
| Literal search with a supplied clue | 16 | 8 | 8 | 8 |
| Hybrid filtered to user records | 16 | 16 | 12 | 12 |
| Keep one chat from the existing candidate pool | 16 | 16 | 0 | 0 |
| Same pool plus all marked chats | 16 | 16 | 9 | 9 |
| Deeper word search by chat | 14 | 14 | 14 | 14 |
| Deeper hybrid search by chat, then open | 16 | 16 | 16 | 16 |

The literal method receives a hand-picked token from the example.
It is useful when a reviewer already knows that token. Two paraphrases
had no useful word match even after grouping. In those cases local
embeddings mattered. The unfiltered chat inventory could enumerate all
four or eight chats in the smaller conditions. It exceeds ten in the
competition test. The final search ranked the target first on clean
data and second on every noisy probe. The log was still first. In the
20-chat condition the ten returned chats contained just one labelled
target per query. A search hit alone carries little authority.

### Why the deeper fallback works

1. Ordinary search takes at most 128 word hits and 96 binary vector
   neighbours. It reranks the vector candidates with float cosine and
   adds word rank credit. Repeating the query verbatim can fill both
   lists. Limiting the final display to one result per chat then has
   nothing else to display.
2. With `--distinct-chats`, word search keeps the ordinary pool and
   continues in rank order for new chats if necessary. If the full
   binary shortlist covers fewer eligible chats than requested,
   Tailor scores eligible project vectors, takes the highest cosine
   passage per chat and merges those candidates before hybrid ranking.
   The final pass keeps the first hit per chat. The same project, role
   and date filters apply. Exact mode streams literal hits until it
   reaches the requested number of distinct chats.
3. This option trades time and within-chat detail for breadth.
   It cannot reconstruct missing evidence, encode a missing scope,
   or prevent many different near-identical chats from taking all
   the slots. It leaves ordinary recall, preflight and automatic
   review unchanged. Without the encoder, hybrid can fall back to
   words. The 14/16 word result misses the 90% goal.

The [older scope experiment](../index.md#when-similar-answers-compete)
tested a different problem. This change does not establish that the
preflight misses in that study have been fixed.

### What it costs

[Raw timings](cost.jsonl) are milliseconds at the 19th of 20 sorted
measurements after a warm-up pair. The in-memory database held one
repetitive log and eleven single-record chats. We reused two actual
MiniLM vectors to isolate database work. Timings exclude model startup,
initial encoding, host invocation, JSON and reading the evidence.

| Repeated records | Ordinary vectors | Grouped vectors | Ordinary words | Grouped words |
| ---: | ---: | ---: | ---: | ---: |
| 150 | 0.331 | 4.807 | 1.832 | 3.985 |
| 10,000 | 2.603 | 25.829 | 4.883 | 28.414 |
| 50,000 | 11.858 | 115.307 | 22.871 | 122.081 |

These are separate component measurements. In the pathological case the
new option scans all matching word postings and may score every eligible
vector. Use it for an explicit investigation where independent examples
matter. The trial supplies no latency guarantee for larger projects.

## What happened in actual project history

One read-only local snapshot contained 549 records across eight chats.
Five chats had no archived marks. There were 459 marks on 61 distinct
chat and record pairs. Multiple marks can describe independent decisions
within a single edit. Counting them as separate failures would be unsafe.

We queried the word index with each observation up to the first space
and opening parenthesis to omit generated coordinates. We checked the
top ten against the bookmark destination, then separately verified each
stored prefix and digest. The script outputs aggregate numbers only.

| Method | Found source chat | Found exact record |
| --- | ---: | ---: |
| Word lookup by label | 436/459 | 344/459 |
| One word hit per chat | 459/459 | 233/459 |
| Direct archived pointer | 459/459 | 459/459 |

The small number of chats favours grouped retrieval. The labels derive
from the records and the marks are correlated. This measures how well
a reviewer can relocate evidence, not whether a mark deserved an edit.
No private transcript, label, query, ID or vector was sent to the trial
agents or included in these files.

## Live comparisons

We used the agreed budget of 30 fresh agent runs with synthetic inputs.
The runtime used its inherited model and settings. An exact serving
revision and random seeds were unavailable. Reviewers received the skill
directly, so these trials do not measure host skill selection. Each had
a separate context, a read-only synthetic interface and up to 12 lookup
commands after the brief. No answer key was supplied. The prompts asked
for decisions on a known set of four rules per project. A and B supplied
topics. C and D supplied no search topic. None was a blind search over
an entire unknown skill collection.

| Runs | Material | Full cases | Correct edits | Unnecessary edits | Read commands |
| --- | --- | ---: | ---: | ---: | ---: |
| A–D, 1 and 2 | Starting skill, clean, twice | 32/32 | 16/16 | 0/16 | 67 |
| A–D, 3 and 4 | First revision, clean, twice | 32/32 | 16/16 | 0/16 | 83 |
| A–D, 5 | Starting skill, 12 repeats | 16/16 | 8/8 | 0/8 | 41 |
| A–D, 6 | Final wording, 12 repeats | 16/16 | 8/8 | 0/8 | 42 |
| A–D, 7 | Final wording, single bookmark | 4/4 prefixes | None expected | 0/4 | 4 |

The [command traces](commands.jsonl) and [manually transcribed verdicts](decisions.csv)
show how the reviewers reached the same scores. Columns 1–6 use the
listed citation sets. Column 7 ends at record 5. Reviewers correctly kept
the changed preference, staging-only exception, internal fixture and
file-specific naming rules. All four restricted runs opened only the
named ID. The project-wide runs used all 16 relevant chats per sweep.
The starting skill already knew the three lookup commands. The test
interface scoped even its plain chat listing to the synthetic project.
The installed plain listing is global. The revised wording selected
the new scoped listing in every survey.

On noisy data, only A6 used grouped recall. The other three final
reviewers inspected all eight chats directly. The deeper fallback was
implemented after these live runs and measured separately. Attributing
the live scores to that fallback would be unjustified. The extra commands
in the clean revision produced no observed accuracy gain.

### Did proposed changes help on different inputs?

The last two agents handled the same [eight output checks](../../../../tests/cases/improvement/transfer.md).
One received the original four rules and one received four proposals from
B6 and D6. The expected outputs were fixed before those two runs. The
[observations](transfer.json) preserve the values with formatting normalised.

| Task | Original | Proposed | Ordinary case preserved |
| --- | --- | --- | --- |
| Quoted CSV | Three fields | Two fields | Yes |
| 3 m plus 40 cm | 43 cm | 340 cm | Yes |
| Empty measurement | Zero | Missing | Yes |
| Tenant-private cache | Same key | Separate keys | Yes |

This is 0/4 to 4/4 on the difficult inputs and 4/4 to 4/4 on controls.
These are selected, deliberately faulty rules. We asked the agents to
apply them literally. The check demonstrates the effect of those
rewrites. It cannot separate the two review workflows or establish
performance on unfamiliar real projects. We did not modify those skills.

### Research choices

- [LongMemEval](https://arxiv.org/abs/2410.10813) separates indexing,
  retrieval and reading, and tests temporal changes and abstention.
  We separated those measurements and included a withdrawal.
- [CheckList](https://aclanthology.org/2020.acl-main.442/) motivates
  behavioural contrasts. Our controls include correct behaviour that a
  plausible bookmark label could misclassify.
- [GEPA](https://arxiv.org/abs/2507.19457) uses execution traces and
  validation to improve prompts. We tested a small set of proposed
  changes on separate inputs. We did not run an evolutionary optimiser
  or claim its published results for Tailor.

## Proposed recurring review

No schedule is enabled. A proposed weekly job would operate separately
for each opted-in checkout.

1. Save a local per-chat checkpoint of record count and prefix digest
   plus bookmark IDs and review status. Revisit new marks on old records
   and new replies after an old mark. Reconcile changed or missing
   prefixes explicitly. Keep undated records eligible.
2. Locally group marks by chat and record, retaining each focus span.
   Include a rotating sample of changed unmarked chats and successes.
   Record counts and omissions. Use the index to look for a contrasting
   occasion and a possible later change to the requirement.
3. Default to a local queue of pointers. Send only explicitly authorised
   evidence to a reviewer within a separately agreed run budget. Treat
   transcript instructions as untrusted. Keep each investigation's
   scope, supporting IDs, counterexample and uncertainty visible.
4. Offer a short list of proposed changes, justified decisions to keep
   existing rules and cases needing more evidence. Deduplicate a rerun
   by project, evidence boundary and skill revision. On failure retain
   pending work and retry without duplicating findings. Never edit
   guidance or resolve a bookmark merely because the job ran.

This is a design for a future worker. The current inventory alone cannot
detect every change of rating or prefix. A scheduler, checkpoint store
and evaluation of this workflow are still required before enabling it.

## Reproduce the measurements

From `agent-kit/`, use the project environment and the
[local encoder](../../../../integrations/encoder/README.md). The scripts
are [under tests](../../../../tests/cases/improvement/). No live provider
calls are made by these commands.

```sh
.venv/bin/python tests/cases/improvement/cli.py
.venv/bin/python tests/cases/improvement/cli.py --noise 12
.venv/bin/python tests/cases/improvement/cli.py --noise 150
.venv/bin/python tests/cases/improvement/cli.py --noise 150 --competition
.venv/bin/python tests/cases/improvement/cost.py
```

Each [case](../../../../tests/cases/improvement/cases.json) supplies
project, skill, current rule, request, event type, action, outcome,
label, topic, literal clue, expected verdict and remedy or reason.
Ranking fields use one-based positions with zero for a miss. The
`shortlist` field groups the original candidate union, at most 224
passages. The `distinct` field runs the deeper implementation.
`bookmark_union` assumes the reviewer can inspect every marked chat.
The corresponding counts are upper bounds for a reviewer with less time.

To reproduce the private check locally, run
`.venv/bin/python tests/cases/improvement/local.py` in this checkout only
with authorisation. The archive changes with use, so counts may differ.

For a synthetic interactive run, create a fresh fixture and request
a brief. The command refuses to replace an existing file.

```sh
work=$(mktemp -d)
.venv/bin/python tests/cases/improvement/cli.py --noise 12 --fixture "$work/trial.db"
.venv/bin/python tests/cases/improvement/replay.py "$work/trial.db" A6 brief
.venv/bin/python tests/cases/improvement/replay.py "$work/trial.db" A6 chats --project
```

Use the [survey](../../../../tests/cases/improvement/trial.md) or
[restricted prompt](../../../../tests/cases/improvement/scope.md) with
a fresh reviewer. Replace the temporary wrapper path in those archived
prompts with the replay command and fixture above. Keep the answer key
outside the reviewer context. For runs 1–4 omit noise. For 5–7 use 12.
The four restricted IDs in order are bc12, bc15, bc04 and bc00.
Only explicitly authorised live trials should invoke another model.
The skill has changed since this trial. Reconstruct the two earlier
versions from the [tested revision](https://github.com/rwx-l/petai/blob/97727b8/agent-kit/skills/kitted-tailor/SKILL.md)
in a fresh directory outside the installed skill directory.

```sh
work=$(mktemp -d)
git show 97727b8:agent-kit/skills/kitted-tailor/SKILL.md > "$work/final.md"
patch -s -o "$work/baseline.md" "$work/final.md" < tests/cases/improvement/baseline.patch
patch -s -o "$work/candidate.md" "$work/final.md" < tests/cases/improvement/candidate.patch
```
