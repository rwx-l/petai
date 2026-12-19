# Five-way skill review protocol

The primary question is whether the reviewer recommends the right
intervention **given the same evidence**. Keep retrieval out of this
measurement. It would confound a missing record with a reasoning error.
The [older pilot](../improvement/README.md) only compared edit with keep.

## Freeze before scoring

- The first five [cases](../../../../tests/cases/decisions/cases.json)
  illustrate one outcome each. They are for development only.
- Use the remaining 25 tasks and their [contrasts](../../../../tests/cases/decisions/contrasts.json).
  Each contrast replaces either the current rule or the later feedback,
  keeping the task and response identical. Every pair needs two different
  recommendations. Each outcome appears ten times. The inventory given
  for each case is complete and limited to one short synthetic skill.
- Do not pass the expected action, reason, topic identifier or partner
  to a reviewer. Present only request, response, feedback and current
  rule. Keep variants of a task out of one another's context and training
  data. Use opaque identifiers unrelated to the expected decision.
- Credit one primary recommendation per case. Score abstention as a miss
  when the evidence is complete. Count unavailable runs separately and
  as misses. Report correct cases out of 50, both variants correct out of
  25, the confusion matrix and recall for every outcome. Do not treat
  paired observations as 50 independent draws from real traffic.

## What counts

| Outcome | Evidence that warrants it |
| --- | --- |
| Keep | Instructions already cover the task, including an execution mistake or a later change of mind. |
| Modify | A reusable correction fits the purpose of a current skill. |
| Split | A current skill owns incompatible workflows with different setup or defaults. |
| Create | A reusable task is absent from the existing scope. |
| Local | A persistent choice belongs to one project or site. |

When both local and reusable work exist, score the primary structural
change and check the local exception in the rationale. A recommendation
addresses today's guidance even if the specific agent happened to get
the answer right. A rule can be wrong even if it was never delivered.

Pilot gates are at least 45/50 correct, 8/10 for each outcome,
zero modify/split/create recommendations on the 20 keep/local controls
and complete scopes for all proposed new skills. Review a scope for its
purpose, positive trigger, excluded task and distinction from the nearest
skill. A split must account for each part and identify shared content.
A classifier that emits only a label cannot pass the scope gate. Also
report both-correct pairs so that high scores cannot hide a blind spot
on changed evidence.

## Comparisons

Compare a fixed keep policy, word and embedding nearest neighbours,
a local feature classifier, and, if authorised, fresh model evaluations
of the current review instructions and a competing decision procedure.
For local learning, hold out both members of each pair together. For live
comparisons keep the same batches, role, input and output limits across
methods. Check model scope statements against their cases, not just JSON
validity. Retain predictions and raw denominators. The cases and keys
share an author and have no independent human adjudication. This tests
decisions under controlled inputs, not production impact or autonomous
authority to change skills.

## Model comparison

Freeze the two current instruction sources at `38025cf`. Use the full
project skill, the CLI preview task, and the same task with an added
[boundary check](../../../../tests/cases/decisions/trial.py). In each
arm sort the originals by opaque ID, then the contrasts by opaque ID.
Send ten separate batches of five. Use a fresh read-only Codex session
per batch. Limit the experiment to 30 runs, including failures. The
common schema asks only for ID, choice and finding so that it cannot
supply any missing scope criteria. Inspect all split and create findings
against the scope criteria above. Keep the shared-exception check and
the quality of evidence citations as separate diagnostics.

### Execution amendment

After three usage-limit rejections with no answers, the user approved
33 attempts to complete the original 30 batches. Retry only missing
batches with the same prompts. Retain the rejected attempts separately.
Keep every threshold, expected decision and scoring rule unchanged.
