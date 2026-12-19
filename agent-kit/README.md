# Agent Kit

Agent Kit is a collection of reusable instructions for coding agents.
Each **skill** is a folder with a `SKILL.md` file that describes when
to use it and how to do the work. Some skills include templates or
settings files.

For example, if you ask Codex to turn a feature request into tickets,
the ticket skill explains how to split the work and track dependencies.
When you’re ready to commit, a separate skill helps group the changes
so each commit is easy to review.

## Choose a skill

| Task | Skill |
| --- | --- |
| Plan work, pick the next ticket or close a finished one | [kitted-tickets](skills/kitted-tickets/SKILL.md) |
| Record a design decision or revisit an earlier one | [kitted-adr](skills/kitted-adr/SKILL.md) |
| Write and test Python code | [kitted-python](skills/kitted-python/SKILL.md) |
| Set up and check a Python project with uv | [kitted-python-project](skills/kitted-python-project/SKILL.md) |
| Write a standalone Python script with its own dependencies | [kitted-python-scripts](skills/kitted-python-scripts/SKILL.md) |
| Organise changes into reviewable commits | [kitted-commits](skills/kitted-commits/SKILL.md) |
| Review an agent’s choices and propose improvements or new skills | [kitted-tailor](skills/kitted-tailor/SKILL.md) |

For Python work, pair `kitted-python` with the setup you need. For a
standalone script, for example, add `kitted-python-scripts`.

## Use a skill in this checkout

Open the repository in Codex or Claude Code. Both read the same
[skill sources](skills/) through the repository’s `.agents/skills` and
`.claude/skills` links. With symlink support, you can use the skills
directly. Ask for a task in your own words or name a skill explicitly.

> Use kitted-adr to check whether our decision to store conversations
> locally deserves an architecture decision record. Explain why.

## Improve a skill

Stay in the agent where the work happened. In Codex, for example,
you can ask for a review of the current conversation.

> Use kitted-tailor to review the way we split this feature into tickets.
> Did the instructions leave anything unclear? Show me the evidence.

The review skill can [recommend keeping, changing, splitting or creating
a skill](docs/tailor.md#who-decides-whether-to-create-a-skill), or explain
why a rule belongs in this project. You approve any changes.

The optional [Tailor CLI](docs/tailor.md) lets you revisit saved conversations,
search across chats and bookmark decisions. [Petai](../petai/README.md)
is a separate application for chatting with Claude and reviewing saved
exchanges. You can use Agent Kit directly in Codex without it.

## Use a skill in another project

Select `rwx-l/petai` as the source in the [skills CLI](https://github.com/vercel-labs/skills).
Alternatively, copy each selected directory with its assets, any core
skill it requires and the [MIT license](LICENSE). If you installed from
the original Agent Kit repository, switch the source to `rwx-l/petai`
to receive updates.

## Working here

See the [Agent Kit backlog](tickets/) and [authoring guidance](AGENTS.md).
Add a skill under `skills/<name>/` and use the same name in its front
matter. Both discovery links cover the whole directory. Verify them
from a fresh checkout with symlink support.

Do not install this repository into itself or track these skills as
external dependencies in a lockfile. An installation in another project
has its own update cycle.

## Earlier history

The original [Agent Kit history through the import](https://github.com/rwx-l/agent-kit/commits/03aaab1e4b9ad0bff255941369accb45487238ef/)
records the development of the shared guidance.
