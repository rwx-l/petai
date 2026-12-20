# Debugging Tailor gap reviews

Measured on 20 December 2026. See [commands and privacy](../../tailor.md#debug-with-metrics)
and [definitions](triggers.md#local-metrics).

**Table of contents**

[What changed](#what-changed) · [Retrieval stress test](#retrieval-stress-test) ·
[Live synthetic review](#live-synthetic-review) · [Local overhead](#local-overhead) ·
[Reproduce offline](#reproduce-offline)

## What changed

A failed statistics insert used to roll back the saved conversation.
The worker now commits the archive, queue and evidence before its
independent telemetry transaction. [Failure injection](../../../tests/test_gaps.py)
forces SQLite to roll back writes to counters, checks, histograms and
spans in turn. Each case kept both the decision and the evidence with one
reviewer invocation. A failure in the underlying archive can still prevent
capture. A crash after the first commit can leave a missing measurement.

[Clock tests](../../../tests/test_metrics.py) delay a measurement past
midnight and commit it after a newer one. UTC day selection and the
cumulative start time both follow the observation time.

A capture span carries random trace and span IDs across the worker
boundary. The detached worker uses the official SDK to build child
spans from the measured intervals, after committing the result.
Initializing an independent SDK metrics provider on every short-lived
hook would reset each process's counters. SQLite keeps one cumulative
series across restarts. The official OTLP message classes provide the
wire format. The [loopback test](../../../tests/test_collector.py)
decodes both binary requests, checks acknowledgements and partial
success, and disconnects the receiver. Production collector storage,
authentication and TLS were outside the test.

## Retrieval stress test

Each batch had four labelled targets covering numbering, lint exceptions,
navigation and accessibility. The index contained no transcript evidence.
This isolates subject ranking. Each row combines two runs, with and without
the word “Markdown” in the distracting subjects. The ten available slots
are shared by all four observations.

| Distracting headings | Earlier pooled ranking | Per-observation reservation |
| ---: | ---: | ---: |
| 0 | 8/8 | 8/8 |
| 5 | 8/8 | 8/8 |
| 10 | 2/8 | 8/8 |
| 30 | 2/8 | 8/8 |
| 100 | 2/8 | 8/8 |
| Total | 22/40 | 40/40 |

Weighting rare words and reserving the strongest subject for each
observation kept MD004 in the comparison. Changes to weighting and
reservation were evaluated together. These are repeated variations on
four topics. A shared word can still be misleading. Only labelled
examples can measure whether the right gap made the shortlist.

## Live synthetic review

Twenty ephemeral Codex CLI 0.179.0 calls used a ChatGPT sign-in. The
[fixture](../../../tests/cases/gaps/cli.py) defines the expected records
and decisions separately from the requests. The [saved results](../../../tests/cases/gaps/results.jsonl)
contain record numbers, decision labels and usage. No archived chats
were submitted. These tests isolate two stages.

| Stage | Result | Scoring rule |
| --- | --- | --- |
| Discovery, ten cases | 9/9 expected records found, 9/10 returned observations matched | Match each expected record once. |
| Matching, ten cases | 9/10 targets, 10/10 relations, 9/10 both | Give the reviewer a fixed observation and two candidate summaries. Allow a new gap. |

The correction about disabling only MD004 yielded two observations on
one expected record. The strict record score counts one extra, which
could represent a legitimate second instruction. The final matching
case had overlapping candidates for handbook navigation and a linked
contents list. The reviewer chose the latter and classified the change
as a refinement. The fixture expected the former. The result remains
scored as a miss. This small sample cannot establish accuracy on natural
chats, consistency across repeated calls or the quality of unlabelled
historical evidence.

Codex reported 191,333 input tokens and 1,059 output tokens, including
7,552 cached input tokens and 57 reasoning output tokens. These are
[Codex turn usage fields](https://developers.openai.com/codex/noninteractive/).
The amounts include provider context. They do not establish the price,
quota impact or expected usage of another review.

## Local overhead

The [offline measurement](../../../tests/cases/gaps/overhead.py) ran
six trials of 50 OpenCode notifications each, alternating the order
of enabled and disabled pairs. Each trial had a fresh SQLite archive.
Every reply contributed one evidence link. The baseline bypassed
measurement writes and stage recording in the same build. Both paths
kept the schema. Timings exclude process launch, network calls, weekly
checks, real model inference and optional collector delivery.

| Median of three trial medians | Baseline | Instrumented | Difference |
| --- | ---: | ---: | ---: |
| Capture | 3.09 ms | 4.96 ms | +1.87 ms |
| Worker | 8.93 ms | 10.89 ms | +1.96 ms |
| SQLite file growth per 50 jobs | 52 KiB | 88 KiB | +36 KiB |

The [raw trials](../../../tests/cases/gaps/overhead.jsonl) include
10.74 ms for one SDK initialization before timing. A fresh worker can
pay this separately. File growth includes SQLite page allocation.
Trace retention is capped at 4,096 spans. Daily aggregate rows persist
and grow with active days, categories and histogram buckets.

## Reproduce offline

From `agent-kit/` use the locked environment. The first command scores
the saved live results. The other two use synthetic data only.

```sh
.venv/bin/python -I tests/cases/gaps/cli.py
.venv/bin/python -I tests/cases/gaps/retrieval.py
.venv/bin/python -I tests/cases/gaps/overhead.py
```

Only the first script accepts `--live`. That flag makes up to twenty
new review calls and can consume ChatGPT plan usage or credits.
