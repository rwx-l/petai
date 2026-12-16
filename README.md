# Petai

Petai is a human-directed multi-agent workbench. This repository also
maintains Agent Kit, the reusable instructions used to develop it.

| Area | Start here | Tickets | Decisions |
| --- | --- | --- | --- |
| Workbench | [Petai](petai/) | [Petai backlog](petai/tickets/) | [Application decisions](petai/docs/adr/) |
| Reusable development guidance | [Agent Kit](agent-kit/) · [Skill sources](.agents/skills/) | [Agent Kit backlog](agent-kit/tickets/) | [Agent Kit decisions](agent-kit/docs/adr/) |
| Shared work | [Contributor guide](AGENTS.md) | [Ticket conventions](AGENTS.md#tickets) | [Repository decisions](docs/adr/) |

Each branch contains its own skill sources. Claude Code reaches the
same files through relative links in [`.claude/skills/`](.claude/skills/).
Use a checkout with symlink support. There is no separate Agent Kit
installation step for this repository.

Petai is available under its [MIT license](LICENSE). The reusable skills
retain the [Agent Kit MIT license](agent-kit/LICENSE).
