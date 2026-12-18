# Retrieval research for Tailor

One source record can answer “What was the timeout?” A useful answer to
“Why did we change it?” might need a failed attempt, a constraint, a patch
and a later correction from another conversation. Optimising the rank of
one passage can leave that second question unanswered.

This appendix explains the published methods and proposes ways to test
them on Tailor. The [controlled comparison](index.md#when-similar-answers-compete)
tested BM25, sign vectors, full and screened cosine, rank fusion, MMR
and two extractive groupings. HNSW, trigrams, generative contextual
retrieval, late chunking, ColBERT, MUVERA and temporal graphs remain
research candidates. We did not run the external benchmark suites.
A paper's benchmark score cannot establish that its method meets
Tailor's targets. The examples below are illustrative.

## Find the right candidates

### Words, identifiers and partial references

[SQLite FTS5](https://sqlite.org/fts5.html#the_bm25_function) maps tokens
to rows. Its default BM25 ranking rewards matches on terms that occur in
fewer rows, with diminishing returns for repeated terms and an adjustment
for row length. This gives an unusual symbol a chance to beat a long
discussion full of common words. It offers little help when “snapshot
location” shares no words with “Where are backups stored?”

[Tailor's word index](../../../src/tailor/index.py) keeps underscores
inside tokens. Searching for `timeout` alone can miss `auth_timeout`.
A [trigram index](https://sqlite.org/fts5.html#the_trigram_tokenizer)
indexes overlapping groups of three characters. It could recover the
fragment at the cost of more postings. Full-text trigram queries shorter
than three characters still need a fallback. Test a second index on
edits only, verify literals against the archive, and measure extra disk
usage, append latency and collisions such as `auth` in `author`.

There is a separate isolation question. [Search](../../../src/tailor/search.py)
filters returned rows by project. BM25 uses table-wide statistics in the
shared FTS table. Adding unrelated history can therefore change the
relative order of two eligible rows. We verified this with two synthetic
projects in one in-memory database. In project A insert ten edits
in order, one `amber`, two `cobalt`, then seven `neutral`. Lexical
search for `amber cobalt` returned records **1, 2, 3**. Insert 100
`amber` edits in B and repeat the same query in A. It returned
**2, 3, 1**. All IDs still belonged to A. This demonstrates a ranking
dependency across projects. The test found no foreign content in the
results. A per-project index would isolate statistics
as well as content, with extra migration and maintenance work.

### Exact vector search and binary screening

[MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
maps a passage to 384 numbers. An exhaustive search computes cosine
similarity for every eligible passage. It answers a diagnostic question.
How highly does the encoder itself rank the labelled record? Even an
exact nearest neighbour can be about the wrong environment or version.

[Binary quantisation](https://alexgarcia.xyz/sqlite-vec/guides/binary-quant.html)
keeps a sign bit per dimension. [Hamming distance](https://alexgarcia.xyz/sqlite-vec/api-reference.html)
counts differing bits. For this model, the raw binary vector takes 48
bytes, compared with 1,536 for float32. Tailor stores **both** to
rescore the shortlist, so the smaller scan comes with extra storage.
Two vectors with identical signs but different magnitudes tie during
screening. Rescoring can only separate candidates that survived.

Compare the exhaustive and screened lists on the same query vector.
Record the labelled item's rank before and after screening and again
after applying date, event and review boundaries. If recent assistant
messages occupy all 96 slots while looking for an older user answer,
try filtering earlier or widening the shortlist adaptively. If the
exhaustive rank is poor too, investigate the input text and encoder.

### Graph search for latency

[HNSW](https://arxiv.org/abs/1603.09320) connects nearby vectors on
multiple layers. Search uses sparse upper layers to reach a promising
region and explores nearby points more closely on lower layers.
Consider this if profiling shows vector lookup dominates the time budget.
It cannot reduce the time to start the encoder or tokenise a prompt.

Compare one graph per checkout against the exact vector results. Vary
[graph connectivity and search breadth](https://github.com/nmslib/hnswlib/blob/master/ALGO_PARAMS.md)
and measure recall, p95, resident memory and rebuild time. Include a
crash between updating SQLite and saving a graph. In
[hnswlib](https://github.com/nmslib/hnswlib#api-description),
`mark_deleted` is reversible. Verify deletion from persistent state and
recovery after restart before relying on a separate graph.

## Spend ten results well

### Reciprocal rank fusion

[Cormack, Clarke and Büttcher](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf)
combine ranked lists by adding `1 / (k + rank)` for each list containing
an item, with ranks starting at one. They fixed `k = 60` after a pilot.
The scale of each retrieval score drops out. So does the difference
between a narrow win and an overwhelming one.

For two truncated lists, an item at rank 20 in both gets `2 / 80`,
beating an item ranked first in just one at `1 / 61`. This can demote
the only literal occurrence of a ticket or the only semantic match to a
paraphrase. Compare equal-weight fusion with Tailor's lexical boost
and reserved lexical place on identical candidate lists. Score
identifier-only and paraphrase-only hits separately.

### Maximal marginal relevance

[Carbonell and Goldstein](https://www.cs.cmu.edu/afs/cs/Web/People/jgc/publication/MMR_DiversityBased_Reranking_SIGIR_1998.pdf)
select one result at a time. Each step rewards relevance to the query
and penalises similarity to the most similar already selected result.
The weight λ controls this trade-off. At λ = 1 the penalty disappears.

This could reduce repeated snippets from one exchange. It might also
discard “Do **not** publish” after selecting “Do publish”, or hide
the second independent occurrence of a repeated mistake. Compare
plain reranking with grouping linked answers and withdrawals before
diversifying. Measure duplicated characters, distinct supported incidents
and complete correction pairs at the same excerpt budget.

## Give small passages enough meaning

- [Contextual retrieval](https://www.anthropic.com/research/contextual-retrieval)
  generates a short explanation per chunk and prepends it before both
  word indexing and embedding. A remote generator conflicts with offline,
  zero-API-cost indexing. First try an extractive prefix containing a
  verified prior question or enclosing symbol. Compare it with Tailor's
  existing prompt prefix on terse replies and isolated edits. Keep the
  prefix separate from quoted evidence and check what falls beyond
  [the encoder's 256-token limit](../../../integrations/encoder/encode.py).
- [Late chunking](https://arxiv.org/abs/2409.04701) runs a long-context
  encoder over the surrounding text, then pools token representations
  separately for each passage. This could connect an isolated line to
  its function. Re-encoding on append may be expensive. A later reply
  can also influence an earlier vector. Benchmark bounded windows ending
  at the historical cutoff and replay them after appending a correction.
- [ColBERT](https://arxiv.org/abs/2004.12832) keeps multiple contextual
  token vectors. Each query token contributes its strongest passage-token
  match to a sum. Test reranking long edits containing nearly identical
  checks for different roles. Measure whether better symbol discrimination
  justifies token storage and CPU time. If candidate generation itself
  misses the edit, [MUVERA](https://arxiv.org/abs/2405.19504) approximates
  this many-vector comparison with a single inner product between
  differently constructed query and passage vectors. Measure shortlist
  losses against full token matching before adopting the approximation.

## Recover changes and causes

[Zep's temporal graph](https://arxiv.org/pdf/2501.13956#page=3)
distinguishes when a fact applies from when the system learned or
invalidated it. This matters when an old conversation arrives after a
new instruction. The paper uses model judgements to resolve conflicts.
A narrower local experiment could link explicit corrections to their
targets and store scope, source dates and evidence IDs. Test delayed
imports, missing dates, exceptions and revoked permissions. A later
staging exception must leave the production rule intact. Ambiguous
conflicts should expose both citations and uncertainty.

[AMA-Bench](https://arxiv.org/abs/2602.22769) studies agents through
sequences of actions and observations. Its authors also propose following
causal links. For Tailor, try linking a constraint, a rejected alternative
and an edit across chats. Score whether a reviewer can reconstruct the
reason. A shared symbol or nearby timestamp is only a lead. Tailor
[excludes raw terminal output](../../../README.md#retention-and-limits),
so some causes will lack admissible evidence.

## Decide what to try next

1. **Measure independent cases first.** Borrow update, abstention and
   multi-session tasks from [LongMemEval](https://arxiv.org/abs/2410.10813)
   and operation-level traces from [MemOps](https://arxiv.org/abs/2607.12893).
   Have one person write queries from the task description without seeing
   source wording, and another label acceptable evidence sets. Hold out
   whole conversations and later time periods. Mark genuinely unknown
   answers. Keep private evaluation local to each checkout.
2. **Identify where a miss starts.** Log aggregate counts for archive
   coverage, candidate inclusion, rank, visible quoted span and final
   decision. A citation can be right while the excerpt hides the value.
   Compare current preflight, no preflight and a hand-selected evidence
   set on the same tasks to separate retrieval quality from agent use.
3. **Spend complexity where it helps.** Try grouping and fusion for
   redundant context, richer representations for low exhaustive ranks,
   and graph acceleration for measured scan costs. Require at least 95%
   recall@10 for semantic retrieval and automatic preflight, all labelled
   exact references, and no out-of-project or future evidence. Report
   irrelevant context and stale decisions separately. Keep the original
   labelled cases for regression tests after tuning.
