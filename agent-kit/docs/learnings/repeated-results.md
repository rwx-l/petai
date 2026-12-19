# Lab · Why ten hits can mean one conversation

[Back to the guide](../ARCHITECTURE.md#4-search) ·
[1 Create](#1-create-a-test-project) ·
[2 Compare](#2-compare-searches) ·
[3 Verify](#3-verify-the-decision) ·
[4 Diagnose](#4-diagnose-a-miss)

**Your task** is to find the calendar conversation and decide whether
the agent should have asked about the time zone. This exercise reads
synthetic data only. It leaves real conversations and bookmarks alone.

## 1 Create a test project

Start in `agent-kit/` after [the three practice tests](../ARCHITECTURE.md#7-practice).
This lab also needs the [local encoder](../../integrations/encoder/README.md).
Once installed, it runs offline. Use one Bash session throughout.

```bash
work=$(mktemp -d)
.venv/bin/python tests/cases/improvement/cli.py --noise 12 --fixture "$work/demo.db" > "$work/scores.jsonl"
tailor_demo() {
    .venv/bin/python tests/cases/improvement/replay.py "$work/demo.db" A6 "$@"
}
tailor_demo chats --project
```

The first command creates a temporary directory. The second builds the
test database and writes scores there. The function selects trial A6,
which has **four task chats and four logs**. Look for `c12` with nine
records and one bookmark. The calendar log has twelve records.

## 2 Compare searches

Print only the chat IDs, in the order Tailor ranked the results.

```bash
tailor_hit_ids() {
    .venv/bin/python -c 'import json, sys; print([hit["chat"] for hit in json.load(sys.stdin)["matches"]])'
}
tailor_demo recall 'calendar timezone' | tailor_hit_ids
tailor_demo recall 'calendar timezone' --distinct-chats | tailor_hit_ids
```

| Search | First hit | Second hit | What happened? |
| --- | --- | --- | --- |
| Ordinary | `log-Calendar` | `log-Calendar` | All ten slots went to the same chat. |
| Grouped | `log-Calendar` | `c12` | Keeping one hit per chat made room for the decision. |

## 3 Verify the decision

```bash
tailor_demo brief
tailor_demo open bc12
tailor_demo evidence c12
```

1. **Brief** gives the current Calendar rule. Find “while it applies”.
2. **Open** stops at the question in record 5. Record 3 already withdrew
   the default. The label says the question was repeated. Do you agree?
3. **Evidence** includes record 9. It confirms the change. In a real
   bookmark-only review, stop after step 2.

**Expected verdict** — keep the rule. The earlier answer no longer
applied when the agent asked. Try changing just one fact on paper.
If the user had reaffirmed UTC in record 3, asking again would merit
investigation. Check whether the agent received the rule before
attributing the failure to it.

## 4 Diagnose a miss

Counting distinct IDs **after** taking ten results would leave just the
log. Grouping the initial candidates works here. With 150 repetitions,
even the initial lists can be full of the same log. Tailor must look
deeper before deciding which chats to show.

| What you see | Check next |
| --- | --- |
| No fixture | Check the encoder setup and rerun step 1 in a fresh temporary directory. |
| Ten copies of one chat | Compare the two commands in step 2. |
| You already have an exact bookmark ID | Open it directly. Grouping can hide a second decision in the same conversation. |

Trace the code in [search.py](../../src/tailor/search.py) from `find`
to `candidates`, then `lexical` and `neighbors`. The [experiment](../analysis/tailor/improvement/README.md#how-the-index-changes-the-evidence)
compares the two log sizes and measures the extra cost.
