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
successful work and code as well as mistakes. The tradeoff is another
provider request per reply, with account usage and privacy implications.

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
   available. Refuse a rewritten prefix instead of joining unrelated text.
2. Search earlier user messages and their preceding questions in the same
   project. Weight rare shared words more highly, break ties by arrival
   order and send at most 20 matching exchanges within 16,000 characters.
   The limit reduces unrelated disclosure. It can miss synonyms or a
   superseding answer. Imported record order reflects ingestion.
3. Ask the model to compare meaning, scope and superseding instructions.
   Favour recall for small choices. Require a distinct literal quote in a
   new record and an earlier user answer for a repeated question.
   Reject invented quotes, wrong speakers and duplicate locations. A
   valid quote proves where to look. The reviewer can still misread it.
4. Opening an ID verifies its prefix digest and points to the span in the
   complete containing record. Resolution records a human-directed
   inspection. It never turns a model prediction into a skill edit.

## Evidence

Run the [paired cases](../../../tests/tailor-review.md#when-to-bookmark)
with synthetic transcripts. Check host delivery separately from model
judgement. Measure missed choices against individually labelled spans
and count spurious repeats separately. Check that replay creates no
extra calls, earlier IDs exclude follow-ups and unrelated projects
contribute no answers. A small smoke test cannot estimate recall in
everyday work.
