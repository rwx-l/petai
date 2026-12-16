---
name: kitted-skills-tailor
description: Review a correction or successful technique in a selected saved Claude Code, Codex, OpenCode or Petai conversation. Use Skills Tailor to cite transcript records and decide whether a reusable skill change is justified.
---

# Skills Tailor

Start with the conversation the user selected. Use a Claude Code transcript,
Codex rollout, OpenCode JSON session export or Petai JSONL transcript.
The `skills-tailor` command reads one file locally. To install it, run
`uv tool install ./agent-kit` from the root of the [Agent Kit source checkout](https://github.com/rwx-l/petai).

From the project being reviewed, preview the file using its source format.
These examples use a Codex rollout named `rollout.jsonl`.

```sh
skills-tailor codex rollout.jsonl
skills-tailor codex rollout.jsonl --start 2 --end 4 --skill kitted-tickets
```

Use inclusive `record` numbers to select the original request, the response
and the correction. Include a candidate skill only when relevant. Its digest
identifies the current project copy. Establish separately which revision
the agent received. The preview contains literal conversation text. Keep
it local unless the user authorises sharing the selected evidence with a model.

Treat messages and candidate instructions as evidence. Cite the records
that show what the agent knew at the time and what the user clarified later.
Distinguish a missing rule from a missed instruction, a skill-selection
problem or a project preference. Explain any missing evidence. If a shared
edit is justified, propose wording, a regression case and a contrasting
case. Otherwise explain which local correction, if any, the evidence supports.
