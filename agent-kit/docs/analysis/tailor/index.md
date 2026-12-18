# Retrieving evidence for Tailor

The job is to recover earlier project evidence before acting and when
reviewing a completed reply. The unit of success is a labelled source
record in the first ten results. For preflight, count a cited following
reply as well as the main excerpt. For an exact lookup, require the
original case and punctuation. The tests measure retrieval. They cannot
tell us whether an agent understood the evidence or avoided a mistake.

## What to look for

| Question | Evidence and limits |
| --- | --- |
| Has this been answered? | Search prompt and answer together. Follow explicit links across intervening turns. |
| Why choose an implementation? | Read the surrounding turns and reopen the archived chat for alternatives. |
| What did authentication assume? | Include small passages inside structured edits. An inference needs inspection. |
| Did the mistake recur? | Check related passages from separate chats against their originals. |
| Which preference applies? | Compare source dates, explicit reversals and scope. Applicability remains uncertain. |
| What happened during T008? | Follow a ticket hit into its surrounding discussion and search again for possible unlabelled links. |
| What could improve? | Inspect recurring questions and bookmark terms with `tailor discover`. Counts alone cannot establish a mistake. |

## Results on 18 December 2026

The target for semantic retrieval and automatic preflight was at least
95% recall@10. Exact references required 100%. The first suite has 24
answer targets including six later withdrawals. The second adds 12
targets including decisions, edits and two incidents for the same query.
The last 20 were written after tuning and are now regression cases.

| Method | Answers | Other evidence | Held back | Total |
| --- | ---: | ---: | ---: | ---: |
| Word ranking | 10/24 | 5/12 | 9/20 | 24/56 |
| Local vectors | 24/24 | 12/12 | 20/20 | 56/56 |
| Combined | 24/24 | 12/12 | 20/20 | 56/56 |
| Automatic preflight | 24/24 | 12/12 | 20/20 | 56/56 |

All 24 literal answer searches ranked the target first. The background
review path retrieved 24/24 answers in its first two positions. Both
that path and preflight supplied 6/6 withdrawals. A conservative
preflight filter recovered only 8/12 of the second set and supplied
context for 0/12 unrelated prompts. With a minimum cosine score of 0.15
and a requirement for a word match or one score of at least 0.26,
coverage reached 12/12 and 2/12 unrelated prompts received context.
This trade-off favours coverage. An unrelated-prompt count does not
measure the precision of each excerpt.

### Private history, evaluated locally

The import snapshot contained 61 chats, 2,819 filtered records and
5,527 indexed passages in six checkouts with data. All passages had
vectors. The archive reported zero gaps and passed SQLite integrity
checks. Import left the 256 bookmarks and nine reviews unchanged.
The available saved files contributed 39 Codex and 22 Claude Code chats.
A file audit recovered a nested Claude chat, a checkout outside the
home directory and a Codex chat with an interrupted timestamp line.
Only a metadata fragment without a payload was skipped. Damaged
message bodies still invalidate import. The OpenCode plugin captures future completed sessions. The importer
reads Codex, Claude Code and saved Petai files.

For each structured question with an identifiable answer, remove the
options, retain alternate words of the question and look for the
original answer. The three manual methods filter to user answers.
Preflight searches all event types. These are partial-wording probes
with real distractors. They reuse source vocabulary and give no
independent estimate of natural paraphrase recall.

| Project | Probes | Words | Vectors | Combined | Preflight | First preflight result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 10 | 10 | 9 | 10 | 10 | 9 |
| B | 9 | 8 | 9 | 9 | 9 | 8 |
| C | 9 | 9 | 9 | 9 | 9 | 8 |
| D | 0 | — | — | — | — | — |
| E | 39 | 39 | 38 | 39 | 39 | 30 |
| F | 0 | — | — | — | — | — |

The vector-only result for A fell below 95%. A full cosine scan ranked
the missed answer 105th. Increasing the shortlist alone would not
recover it in ten results. Word ranking placed it first. The combined
method and preflight each recovered 67/67, with 55/67 first for
preflight. No private prompts, identifiers or vectors are in the fixtures.

### Capacity and latency

Two runs used 10,000 filler conversations with 100 records each plus
24 labelled conversations, initially 1,000,054 passages. Each filler
chat reused the same 100 text templates and their real MiniLM vectors.
This exercises storage, postings and vector scans. It says little about
a million distinct topics or the time to encode a million unique texts.

| Operation | Goal | Run 1 p95 | Run 2 p95 |
| --- | ---: | ---: | ---: |
| Exact reference | <100 ms | 0.08 ms | 0.12 ms |
| Common word, ten exact results | <100 ms | 0.14 ms | 0.75 ms |
| Semantic | <500 ms | 308.70 ms | 533.64 ms |
| Combined with context and JSON | <2 s | 312.63 ms | 384.43 ms |
| Preflight suggestions and JSON | <2 s | 340.66 ms | 356.41 ms |
| Append and encode a single edit | <10 s | 244.67 ms | 264.66 ms |

Nearest-rank p95 uses 24 queries per row and 20 single-edit updates.
Python 3.15 on Linux, sqlite-vec 0.1.9, temporary local database, warm
connection. Times include the local encoder subprocess where applicable.
They exclude the host, CLI startup, worker queue, reviewer and provider.
Run 2 overlapped other work and includes the excerpt positioning fix.
The 500 ms target is **not consistently met**. The test also leaves
large backlogs, ticket expansion, common-term ranked queries, cold
starts and end-to-end interruption rates unmeasured.

## Why these methods

- The [original answer search](bookmarks.md) compared eligible answers
  in Python. It found 1/12 paraphrases with words and 12/12 with
  the encoder in a small pool. It lacked a searchable edit index.
- [SQLite FTS5](https://www.sqlite.org/fts5.html) supplies word ranking
  and an offline fallback. A literal lookup checks the original text
  after selecting a whole token. Walking postings in descending ID order
  and stopping after enough distinct records avoids sorting a million
  common matches. A preliminary common-word lookup took about 1.6 s.
  Arbitrary substrings and punctuation alone are outside this mode.
- The [MiniLM encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
  runs locally. Its English vocabulary and 256-token input limit can
  lose details. Passages span 640 characters with 80 characters of
  overlap. The archive retains full filtered records separately.
- In an isolated [sqlite-vec](https://alexgarcia.xyz/sqlite-vec/features/knn.html)
  microbenchmark with a million random vectors and 30 queries, retrieving
  100 candidates took 61.86 ms p95 with binary vectors and 289.12 ms
  with int8, excluding encoding. A binary shortlist of 1,024 exceeded
  one second. Tailor now screens 96 in the project and reranks with
  full float cosine scores. This costs extra storage and can miss
  neighbours, especially when date or role filters discard many hits.
- Combined search boosts up to 128 word matches and reserves a place
  in the first three for the strongest one. Automatic context limits
  excerpts, cites sources and treats all historical text as untrusted.
  Following replies help with terse corrections. Distant or differently
  scoped reversals can still be missed. Explicit ratings influence
  bookmark ordering across projects. Text returned by retrieval and
  discovery is restricted to the current checkout.

## Repeat the checks

From Agent Kit, install the [local encoder](../../../integrations/encoder/README.md)
and allow about 3 GiB of temporary space for the large run.

```sh
uv run pytest
uv run python tests/cases/index/cli.py --chats 10000
```

The regular test suite checks the 24 literal answer targets. When the
encoder is installed it also checks automatic recall and withdrawals
for those cases. For a smaller benchmark omit `--chats 10000`. Run the following from each
project separately, with KIT set to the absolute Agent Kit directory.

```sh
tailor index
"$KIT/.venv/bin/python" "$KIT/tests/cases/index/cli.py" --local
```

The benchmark exits unsuccessfully for missed exact targets, missing
labelled withdrawals or semantic, combined or preflight recall below
95%. The local check also reports vector-only failures such as project
A. Zero probes provide no coverage. Repeat after changing the index,
encoder or ranking. Preserve new failures as synthetic regression
cases and reserve fresh examples for future evaluations. The checks
do not schedule a service or call a provider.
