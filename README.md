# Petai

Petai is a human-directed multi-agent workbench. This repository also
maintains Agent Kit, a collection of reusable skills for coding agents.

| Area | Start here | Tickets | Decisions |
| --- | --- | --- | --- |
| Workbench | [Petai](petai/) | [Petai backlog](petai/tickets/) | [Application decisions](petai/docs/adr/) |
| Reusable development guidance | [Agent Kit](agent-kit/) · [Skill sources](agent-kit/skills/) | [Agent Kit backlog](agent-kit/tickets/) | [Agent Kit decisions](agent-kit/docs/adr/) |
| Shared work | [Contributor guide](AGENTS.md) | [Ticket conventions](AGENTS.md#tickets) | [Repository decisions](docs/adr/) |

[Choose a skill](agent-kit/README.md#choose-a-skill) to use in Codex or
Claude Code. To review how an agent applied its instructions, start with
[the Tailor guide](agent-kit/docs/tailor.md).

Edit skills in [`agent-kit/skills/`](agent-kit/skills/). Codex and Claude
Code discover them through the relative symlinks `.agents/skills` and
`.claude/skills`. A checkout with symlink support needs no separate
skill installation.

Petai is available under its [MIT license](LICENSE). The reusable skills
retain the [Agent Kit MIT license](agent-kit/LICENSE).
