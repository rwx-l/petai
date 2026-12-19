# Petai

Petai is a human-directed multi-agent workbench. This repository also
maintains Agent Kit, the reusable instructions used to develop it.

| Area | Start here | Tickets | Decisions |
| --- | --- | --- | --- |
| Workbench | [Petai](petai/) | [Petai backlog](petai/tickets/) | [Application decisions](petai/docs/adr/) |
| Reusable development guidance | [Agent Kit](agent-kit/) · [Skill sources](agent-kit/skills/) | [Agent Kit backlog](agent-kit/tickets/) | [Agent Kit decisions](agent-kit/docs/adr/) |
| Shared work | [Contributor guide](AGENTS.md) | [Ticket conventions](AGENTS.md#tickets) | [Repository decisions](docs/adr/) |

**Learning Tailor?** [Start with a six-message conversation](agent-kit/README.md#tailor).
Try an offline review, then learn how search, bookmarks and automatic
context work. The [illustrated developer guide](agent-kit/docs/ARCHITECTURE.md)
traces the same ideas through the code.

Edit skills in [`agent-kit/skills/`](agent-kit/skills/). Codex and Claude
Code discover them through the relative symlinks `.agents/skills` and
`.claude/skills`. A checkout with symlink support needs no separate
skill installation.

Petai is available under its [MIT license](LICENSE). The reusable skills
retain the [Agent Kit MIT license](agent-kit/LICENSE).
