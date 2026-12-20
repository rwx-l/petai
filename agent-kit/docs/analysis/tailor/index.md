# Tailor's evidence index and the alternatives we tested

**The installed index meets the 95% preflight target on the original
tests and misses it when several conversations differ mainly in scope.**
It found 67/67 historical answers using partial wording, yet only 14/24
when the component was named one turn before a repeated question. The
strongest research lead is to index a linked exchange with relevant
earlier user context while retaining separate citations for every role.

Tailor uses SQLite FTS5, local MiniLM embeddings, a binary vector scan,
float reranking and explicit conversation links. The archive owns the
evidence. The index can be rebuilt from it. Generating the index costs
no provider calls. Sending retrieved context to an active host or
running a separate review can consume provider usage.

| To understand | Start here |
| --- | --- |
| Which choices fit the original job | [Baseline, historical evaluation and latency](#results-on-18-december-2026) |
| What broke under competition and how alternatives performed | [Controlled experiments](#when-similar-answers-compete) and [per-query results](scope-results.jsonl) |
| How commands, host events and database triggers interact | [Executable and index lifecycle](triggers.md) |
| How bookmarks and indexed evidence affect skill reviews | [Review trials and repetitive search results](improvement/README.md) |
| Which methods have only published evidence and what to test next | [Research appendix](retrieval-research.md) |
| How to reproduce the experiments | [Commands and scoring](#repeat-the-checks) |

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
| What could improve? | Inspect gaps, recurring questions and historical bookmark terms with `tailor discover`. Counts alone cannot establish a mistake. |

## Results on 18 December 2026

The target for semantic retrieval and automatic preflight was at least
95% recall@10. Exact references required 100%. In the original evaluation the first suite has 24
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
message bodies still invalidate import. The OpenCode plugin captures
future completed sessions. The importer reads Codex, Claude Code and saved Petai files.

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

## Why the installed index uses these methods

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
  overlap. The archive retains complete records separately.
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

### Which measurements informed the implementation?

The original answer scan and the size and threshold experiments
preceded the implementation. The head-to-head comparison below was
run **after** the hybrid implementation was installed, against the
runtime at `11f6c71`. It challenges the decision. It would be misleading
to claim the later experiments selected the shipped design.

| Constraint | Choice and evidence | What remains open |
| --- | --- | --- |
| Offline, incremental and erasable history | Keep evidence and derived rows in one SQLite database. Rebuild and stale-write tests cover deletion during inference. | Overlapping worker load, backups and forensic erasure |
| Recover small implementation details | Index overlapping passages for each supported edit. A regression test verifies that a late identifier and its value appear in the excerpt. | Implicit assumptions in long edits, shell-only actions and changes outside host history |
| Local semantic search on a CPU | Keep binary screening and float reranking. The isolated binary scan had lower measured latency than int8. | The random-vector timing experiment measured no relevance. It cannot establish that int8 was less accurate. |
| Find paraphrases and retain exact references | Use vectors for similarity and retain a lexical route. Include adjacent and explicitly linked answers. | Synonyms outside the English encoder's coverage and misapplied scope |
| Preserve corrections | Keep record order and return a possible next user turn. The original six withdrawal cases all passed. | Neither source time nor adjacency resolves every conflict |
| Limit interruptions | Fall back to words on common encoder failures and bound preflight work. | No live study of operator interruptions or behaviour change |

The isolated binary versus int8 probe used 384 dimensions, a single
project partition, 4,096-row chunks and independent random byte strings
for the indexed vectors and queries. These one-off timings and the
earlier threshold trial are historical measurements. The checked-in
comparison below reruns ranking and context selection. It does not
recreate those historical timing probes.

## When similar answers compete

**Finding the right words and finding the right conversation are different tests.**
Suppose 17 components each have a chat about backup retention. Every
chat gives the same answer. One chat later withdraws the rule. A quote
from a different component could sound correct while giving the agent
no authority to act. We therefore require a match to the labelled chat
and record even if someone else used exactly the same words.

### How to read the experiment

We reused the [12 original paraphrases](../../../tests/cases/retrieval.json)
and [12 additional exchanges](../../../tests/cases/index/scopes.json).
Six have an immediate user withdrawal. Every condition gets a fresh
in-memory database. The control has 24 exchanges. Each harder condition
has 408 chats in **one project**, one per topic and component. For each
topic we query one predetermined component using the paraphrase, rotating
its position among the 17 names. The name is in the query in every
scoped condition. Only evidence placement varies until the last condition.

| Condition | Records | Where the component is visible |
| --- | ---: | --- |
| Plain | 54 | No component and no competing copies |
| Explicit | 918 | In the question itself |
| Earlier | 1,326 | Only in the user message immediately before the question |
| Changed | 1,326 | The user mentions a different component, then the question explicitly names the target |
| Delayed | 1,734 | As in Earlier, with an intervening assistant build update |
| Varied | 1,734 | As in Delayed, with a different review interval added to each competing answer |

For example, the first scoped probe asks “Elm How long do we retain
inactive users?” In Earlier, “Work on Elm.” precedes “When should stale
accounts be removed?” and “After ninety days.” In Delayed, “The build
finished.” separates the scope from the question. The method gets ten
slots. Scoring the right words alone would accept every copy.

The [comparison program](../../../tests/cases/index/compare.py) uses
one real local query embedding per probe for all methods. It substitutes
that vector at the encoder boundary to eliminate repeated inference.
This isolates retrieval quality. It bypasses host deadlines and startup.
Each cell counts successes out of **24**. The 95% target requires at
least **23** per column. These are controlled variations of the same
questions. Pooling them as 144 independent samples would overstate the
evidence.

### Which search found the answer record?

The first seven methods must return the answer itself among the top ten.
They search across all roles. The last three rows measure delivery of
the answer in a preflight note, including its attached reply.

| Method | Plain | Explicit | Earlier | Changed | Delayed | Varied |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FTS5 word ranking | 10 | 10 | 1 | 10 | 1 | 0 |
| Binary Hamming only | 24 | 24 | 6 | 22 | 6 | 2 |
| Exhaustive float cosine | 24 | 24 | 5 | 22 | 5 | 2 |
| Screen 96 then cosine | 24 | 24 | 5 | 22 | 5 | 2 |
| Reciprocal rank fusion | 24 | 18 | 4 | 12 | 4 | 1 |
| Maximal marginal relevance | 23 | 22 | 3 | 21 | 3 | 1 |
| Installed hybrid ranking | 24 | 24 | 2 | 21 | 2 | 2 |
| **Installed preflight** | **24** | **24** | **14** | **22** | **14** | **16** |
| Group with preceding turn | 24 | 24 | 24 | 24 | 9 | 10 |
| Group with preceding user turn | 24 | 24 | 24 | 24 | 24 | 24 |

The first two conditions reproduce the positive result from the simpler
answer test. **Installed automatic preflight falls below 95% on four of
the six conditions.** The full cosine scan also fails when scope lives
outside the passage. A faster nearest-neighbour index cannot recover
a distinction missing from the indexed input.

### Did the agent also receive the withdrawal?

| Method | Plain | Explicit | Earlier | Changed | Delayed | Varied |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Installed preflight | 6/6 | 6/6 | 1/6 | 6/6 | 1/6 | 0/6 |
| Group with preceding turn | 6/6 | 6/6 | 6/6 | 6/6 | 3/6 | 2/6 |
| Group with preceding user turn | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |

A preflight hit on a question can bring its answer as the single
following excerpt. It has no second following slot to carry the
withdrawal. An answer hit can bring the next correction. Which record
wins therefore matters even when both paths count as answer recall.
In Earlier, 204 of 240 main excerpt slots repeated text already shown
for that query. This counts repeated strings, ignoring attached replies
and IDs. Identical text from two incidents can still be useful evidence.

### What each method contributed

1. **Word matching and literal search.** The original T008 path scanned
   earlier user answers and prompts in Python. It rewarded rare shared
   terms and later added cosine similarity. This helped with answers
   but left assumptions inside edits unsearchable. The current
   [FTS5 index](https://sqlite.org/fts5.html#the_bm25_function) supports
   identifiers and an encoder-free path. BM25 has little to work with
   when “inactive users” replaces “stale accounts”. Searching for
   exact evidence takes a separate path. It requires a whole indexed
   token and verifies the literal in the full record. A case-sensitive
   reference search is useful once the agent knows the symbol.
2. **Binary only, exhaustive cosine and two-stage vector search.**
   Hamming distance counts sign differences and discards magnitude.
   We ranked by those differences alone, then separately ranked every
   original float vector by cosine. In the installed semantic route,
   only 96 binary candidates receive cosine scores. The two cosine
   methods had identical top-ten counts on these small cases. They
   can still disagree on individual results. Identical prompt-answer
   inputs across 17 chats produce ties. The resulting hits depend on
   ordering and tie breaking. A one-hit binary advantage in Earlier
   provides no evidence that sign bits understand scope better.
3. **[Reciprocal rank fusion](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf).**
   We added `1 / (60 + rank)` for each list containing the passage,
   using one-based positions from the lexical and screened semantic
   lists. Missing items contribute zero. The method needs no common
   scale for BM25 and cosine. A strong paraphrase present in just one
   list can lose to a weak candidate present in both. It found 12/24
   in Changed against 21/24 for hybrid. The private comparison below
   shows a case where fusion did better. Other weights remain open.
4. **[Maximal marginal relevance](https://www.cs.cmu.edu/afs/cs/Web/People/jgc/publication/MMR_DiversityBased_Reranking_SIGIR_1998.pdf).**
   Start with the top 96 exhaustive cosine candidates. At each step
   maximise `0.7 × query similarity − 0.3 × largest similarity to a
   selected passage`, flooring the second term at zero. This rewards
   variety. Near-identical questions and answers can compete for
   the same slot. Here we need the answer and potentially a very
   similar reversal. This setting lost a plain answer and recovered
   only 3/24 in Earlier. We did not tune λ or measure human preference
   for diverse results.
5. **Installed hybrid.** Keep the semantic score and add
   `0.12 / (1 + i / 10)` for zero-based lexical position `i`.
   A lexical-only hit starts at zero. Reserve a top-three position
   for the strongest word hit if necessary. The result preserves
   a path to identifiers without exact semantic agreement. It can
   also promote an irrelevant match. In Explicit, exhaustive cosine
   ranked nine answers first and hybrid ranked six first. The
   [preflight step](triggers.md#before-the-host-replies) raised this
   to 22 through attached replies. A deployment decision should
   evaluate what reaches the host.
6. **Two experimental ways to group evidence.** We formed one temporary
   retrieval record per question and answer, adding either the preceding
   turn or the nearest preceding user turn. A withdrawal remains a
   separate following record. Each variant uses the installed preflight
   ranker on its own database. Grouping gives the model the missing
   component and reduces competition between the question and answer.
   An intervening build update defeats the first variant. The second
   skips it. Both put the old and new component into one passage in
   Changed. Only 6/24 correct exchanges came first there, compared
   with **19/24 for installed preflight**. Top-ten success hides this
   risk of applying an obsolete scope.

**Why keep the existing implementation for now?** Its lexical fallback,
project filtering, exact citations, incremental lifecycle and retrieval
of unpaired edits are already exercised. The prototypes use short,
well-formed exchanges with known question boundaries. They combine
roles into a synthetic record and score the corresponding session.
They have no production mapping back to separate spans, no test for
unrelated prior user turns in long conversations and no million-record
cost measurement. The last-user variant was designed after observing
a failure. Its result motivates a new trial on unseen histories. It
does not establish production readiness. Neither prototype changes
the installed executable.

### Do the same rankings help on real projects?

We also ran the rankers independently on each local project using the
[partial-wording probes](#private-history-evaluated-locally). Here all
roles compete, including the original question. A hit must identify
the correct chat and record. Only the last column credits an attached
reply. The experimental grouping assumes one exchange per synthetic
chat, so it was excluded from this comparison.

| Project | Probes | Words | Binary | Full cosine | Screened | Fusion | MMR | Hybrid | Direct preflight | With reply |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 10 | 10 | 9 | 9 | 9 | 9 | 7 | 9 | 10 | 10 |
| B | 9 | 8 | 8 | 9 | 9 | 9 | 6 | 9 | 9 | 9 |
| C | 9 | 9 | 8 | 7 | 7 | 8 | 5 | 8 | 8 | 9 |
| D | 0 | — | — | — | — | — | — | — | — | — |
| E | 39 | 39 | 27 | 29 | 30 | 37 | 20 | 36 | 36 | 39 |
| F | 0 | — | — | — | — | — | — | — | — | — |
| **Total** | **67** | **66** | **52** | **54** | **55** | **63** | **38** | **62** | **63** | **67** |

The queries reuse words from source prompts, favouring lexical methods.
The earlier 67/67 hybrid result filtered to user records before ranking.
With all roles competing, hybrid retrieves 62/67 directly. Fusion wins
one additional answer overall. Preflight uses its own score floor and
recovers four more through following replies. MMR selects ten passages
before collapsing multiple passages of the same record, so it can
return fewer distinct records. The full scan is an experimental
reference for vector ordering. Its exactness says nothing about the
correctness of the encoder's judgement.

## Research priorities

1. **Keep source links while changing the retrieval unit.** Build an
   additional search view over the prior user turn, question and linked
   answer. Store the IDs and offsets of each input separately. Expand
   the answer to include any withdrawal. Compare against the current
   independent edit and message paths. Test a stale previous topic,
   two simultaneous prompts, long code blocks, abrupt topic changes
   and user interruptions. Measure scope errors at rank one in addition
   to the 95% top-ten target. Never present a composite as one user's
   verbatim statement.
2. **Test corrections beyond adjacency.** Include contradictory
   instructions across resumed chats, unknown dates and late imports.
   Score both citations, whether the superseded instruction was used
   and whether the agent abstained when scope was unresolved. A
   [temporal graph](retrieval-research.md#recover-changes-and-causes)
   is worth testing against explicit reply links first.
3. **Measure project isolation and the value of context.** Isolate
   lexical statistics by checkout and repeat the [ranking interference
   test](retrieval-research.md#words-identifiers-and-partial-references).
   Distinguish repeated strings from repeated incidents before
   suppressing duplicates. Test whether removing redundant text changes
   recognition of repeated mistakes.
4. **Test end-to-end usefulness on held-out work.** Compare a host with
   no context, current preflight and a candidate method on the same
   tasks. Count unnecessary questions, unsupported assumptions, stale
   preferences applied, correct decisions and useful discoveries that
   lack explicit query terms. Include unknown answers. Require
   evidence for each judgement. Current trials measure retrieval only.
5. **Profile before adding infrastructure.** Separate encoder startup,
   inference, SQL and vector scan costs on varied million-record data
   and concurrent writes. Measure host delay and queue age. Try
   [HNSW](retrieval-research.md#graph-search-for-latency) if scanning
   dominates. Test a local long-context encoder or token reranker if
   exact cosine misses the underlying meaning. Compare disk use,
   rebuild time, deletion and offline operation alongside recall.

## Repeat the checks

From Agent Kit, install the [local encoder](../../../integrations/encoder/README.md)
and allow about 3 GiB of temporary space for the large run.

```sh
uv run pytest
uv run python tests/cases/index/cli.py --compare
uv run python tests/cases/index/cli.py --chats 10000
```

The two comparison modes report all results, including failures. They
do not exit early when a method misses the target. The synthetic
comparison writes one JSON line per condition. Compare it with the
[recorded run](scope-results.jsonl). Two runs produced identical output.
Ranks are one-based in fixture order, with zero for a miss in ten.
`mrr10` averages reciprocal ranks, counting misses as zero. The two
grouped variants are experiments in disposable databases. Neither is
a configuration option on the installed tool.

The regular test suite checks the 24 literal answer targets. When the
encoder is installed it also checks automatic recall and withdrawals
for those cases. For a smaller benchmark omit `--chats 10000`. Run the
following from each project separately, with `KIT` set to the absolute
Agent Kit directory. The local comparison reads that checkout's
structured prompts and runs a full vector scan per probe. On a large
archive this can be slow. It prints aggregate counts only.

```sh
tailor index
"$KIT/.venv/bin/python" "$KIT/tests/cases/index/cli.py" --compare-local
"$KIT/.venv/bin/python" "$KIT/tests/cases/index/cli.py" --local
```

The scale benchmark exits unsuccessfully for missed exact targets, missing
labelled withdrawals or semantic, combined or preflight recall below
95%. The `--local` check also reports vector-only failures such as project
A. Zero probes provide no coverage. Repeat after changing the index,
encoder or ranking. Preserve new failures as synthetic regression
cases and reserve fresh examples for future evaluations. The checks
do not schedule a service or call a provider.
