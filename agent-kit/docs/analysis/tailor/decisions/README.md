# Which skill change does the evidence support?

**Keep the current skill and CLI instructions.** Both passed all four
thresholds on the synthetic cases. The full skill matched 49 of 50
answers. The CLI task matched 47. The extra boundary check caught a
split both missed, but proposed unnecessary shared edits twice. The
two-case difference between the current versions is too small to
establish that one is reliably better.

A bookmark identifies a point in a conversation. Search can find related
work. Neither tells us which rule to change. The [retrieval trial](../improvement/README.md)
measures what the reviewer could find. Here we handed each reviewer the
same evidence to test the choice that follows.

## What changed the recommendation?

- **Database testing.** An agent starts a server for both embedded and
  hosted tests. When the skill claims to cover both editions, split it
  and share the assertions. When it explicitly covers hosted tests only,
  keep it intact and create a separate offline skill. All three reviewers
  made both distinctions (`11b1d7b1` and `36e15590`).
- **Podcast script.** The slogan belongs to one show. In `359658c4`
  a delivery guide also bans spoken branding on all feeds while requiring
  it on direct feeds. Both existing reviewers noticed the conflict but
  prioritised the script task. The alternative proposed separate direct
  and syndicated workflows and kept the slogan local. We scored the
  shared contradiction first, as [specified in advance](protocol.md).
  The local answer is defensible for a review limited to the script.
- **Shift handoff.** In `33c717ea` the handoff already includes issues
  and owners. Only Dublin mandates 16:30. The alternative recommended
  adding a site cutoff field everywhere. It kept the time local but
  extended the requirement to other sites without evidence that
  adding a cutoff would solve their problems. When the only existing skill instead
  ends at diagnosis (`0e9156c3`), all three proposed a transferable
  handoff process and kept the Dublin time local.
- **Report folder.** The user asked for the working directory. Later
  feedback confirmed the selected folder matched the importer
  (`bc5850a7`). The full skill kept the rule. The CLI reviewer deferred
  pending path verification. The extra check proposed a shared conflict
  rule even though the paths might be identical. We scored the accepted
  configuration as keep, without claiming to know why the agent chose it.
- **Parcel pickup.** A locker records a code instead of requiring a
  signature. The only skill covers prices (`eca11263`). The CLI reviewer
  saw no need for a new workflow because the agent acted correctly.
  The key treats verification by delivery channel as reusable work.
  The full skill and the alternative proposed covering that work separately.

These cases expose a limitation of forcing one primary choice. A real
review can report a separate finding for each issue. Keep an agent's
mistake distinct from a conflict in today's guidance. A proposal still
requires approval before anyone edits or creates a skill.

## Predefined thresholds and results

The [protocol](protocol.md) and [answer key](../../../../tests/cases/decisions/cases.json)
were committed with the [paired changes](../../../../tests/cases/decisions/contrasts.json)
in `d87b1e1` before the live comparison. The thresholds are 45/50 overall,
8/10 in every category, zero unwarranted shared changes on 20 controls
and explicit scope for every proposed new skill. Each pair changes only
the current rule or the user's feedback. Both answers must be correct
to earn a pair.

### Model reviews

| Instructions | Correct / 50 | Both right / 25 | Shared edits on controls / 20 | Complete proposals | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Project skill | 49 | 24 | 0 | 19/19 | Pass |
| CLI preview | 47 | 22 | 0 | 18/18 | Pass |
| Preview plus boundary check | 48 | 23 | 2 | 20/20 | Fail |

We made 33 attempts for 30 batches. After 19 successful calls, the
account limit [rejected three](rejected.jsonl). The user approved a
higher attempt cap before the 11 remaining batches resumed. Each
rejected call had no answer and its retry used the identical prompt.
Two resumed calls (`skill-6` and `skill-8`) included a progress message
before the final JSON. We read the final answer from each saved event
stream. No completed batch was repeated.

### Correct decisions by method

Each outcome has ten cases. The last column counts unwarranted shared
recommendations. See the [model matrices](review-scores.jsonl) for each error.
The [local matrices](scores.jsonl) include every local prediction.

| Method | Keep | Modify | Split | Create | Local | Total / 50 | Pairs / 25 | Unwarranted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Project skill | 10 | 10 | 9 | 10 | 10 | 49 | 24 | 0 |
| CLI preview | 9 | 10 | 9 | 9 | 10 | 47 | 22 | 0 |
| Preview plus boundary check | 9 | 10 | 10 | 10 | 9 | 48 | 23 | 2 |
| Always keep | 10 | 0 | 0 | 0 | 0 | 10 | 0 | 0 |
| Multinomial naive Bayes | 3 | 3 | 9 | 6 | 7 | 28 | 6 | 6 |
| TF-IDF, three neighbours | 3 | 5 | 5 | 6 | 7 | 26 | 7 | 7 |
| MiniLM, one neighbour | 4 | 5 | 3 | 3 | 4 | 19 | 4 | 11 |
| MiniLM, three neighbours | 3 | 5 | 3 | 4 | 3 | 18 | 3 | 11 |
| MiniLM, request and action only, three neighbours | 1 | 4 | 5 | 4 | 3 | 17 | 0 | 13 |

## What the comparison measures

- **Local classifiers** can run offline. We held out each pair together
  and trained on the remaining 48 cases. Word features include their
  field name. Bayes uses add-one smoothing and a uniform prior. TF-IDF
  ranks neighbours by cosine similarity. MiniLM averages cosine similarity
  across corresponding fields. None explains scope. The request and
  action are identical across each pair, so even a perfect
  topic match cannot solve both. This is a test of reusing a neighbour's
  decision. It says little about the value of embeddings for search.
- **Model reviewers** can explain a proposal but require separate
  inference. We used Codex CLI 0.179.0 with its account default model.
  The event log did not identify a model revision. Each call received
  five independent synthetic projects in a fresh ephemeral, read-only
  session with hooks, shell, web search, apps, plugins, image viewing
  and subagents disabled. We supplied the instructions directly. The
  test bypassed discovery, automatic bookmarks and transcript parsing.
  It provided a complete one-skill inventory per project. Ordinary
  reviews can have incomplete evidence and overlapping skills.
- **Cost of the comparison.** All six local methods ran together in
  1.145 seconds with the installed encoder. Median elapsed time for a
  five-case batch was 16.63 seconds for the skill, 15.67 for the CLI
  task and 17.38 with the extra check. Up to three calls ran at once.
  The skill used 117,748 total input tokens across ten batches, the CLI
  task 100,302 and the alternative 101,552. These counts include host
  context. They cannot predict account charges or single-case latency.
- **Scope audit.** Read each [finding](reviews.jsonl) for a purpose,
  a positive trigger, an exclusion and a distinction from existing
  coverage. For splits check both parts and what remains shared.
  Reciprocal examples can establish the boundary for both parts. Count
  each split as one proposal. The [audit](scope.json) records a verdict
  per proposal. The scoring script requires every proposal to have a
  verdict. It cannot determine whether a boundary makes sense on its own.
  All 57 proposals passed, including both parts of 28 splits. All 150
  findings referenced the supplied records. Citation presence alone
  cannot establish that the inference follows from them.

One author wrote the synthetic cases, assigned the answers and assessed
the explanations. There was no independent adjudication. Cases within
a batch share context. A single run per method and case cannot measure
repeatability, real-world accuracy or the benefit of applying proposed
changes. The paired interventions follow the idea of testing a specific
behaviour by changing the input in [CheckList](https://aclanthology.org/2020.acl-main.442/).

## Reproduce the scores offline

From `agent-kit/` with the project environment installed, use the tested
skill and CLI instructions from `38025cf`. The scorer checks each saved
prompt digest against the rendered input and rejects unexpected IDs.

```sh
out=docs/analysis/tailor/decisions
cases=tests/cases/decisions
.venv/bin/python "$cases/cli.py" --predictions "$out/local.json" | diff - "$out/scores.jsonl"
.venv/bin/python "$cases/trial.py" --score "$out" | diff - "$out/review-scores.jsonl"
```

To recompute the [local predictions](local.json), install the optional
[encoder](../../../../integrations/encoder/README.md) first. These
commands also render the 30 blinded prompts and response schema for
inspection. They do not send them to a provider.

```sh
work=$(mktemp -d)
.venv/bin/python "$cases/cli.py" > "$work/local.json"
.venv/bin/python "$cases/cli.py" --predictions "$work/local.json" | diff - "$out/scores.jsonl"
.venv/bin/python "$cases/trial.py" "$work"
```
