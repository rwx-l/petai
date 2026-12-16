# Agent Kit

The [skill directories](../.agents/skills/) are the source. Each contains
a `SKILL.md` and any assets it needs. Petai uses these files directly.
The links in [Claude Code's directory](../.claude/skills/) resolve to
the same files.

The [Skills Tailor feature analyses](docs/analysis/skills-tailor/README.md) compare
ways to investigate agent behaviour. The [review guide](docs/analysis/skills-tailor/review-guide.md)
shows how to choose and check a remedy for a specific incident.

## Working here

Read the [authoring guidance](AGENTS.md). When adding a skill, give its
folder and front matter the same name. Add a relative link from
`.claude/skills/<name>` to `../../.agents/skills/<name>`. Verify both
paths from a fresh checkout with symlink support.

Do not install this repository into itself or track these skills as
external dependencies in a lockfile. An installation in another project
has its own update cycle.

## Using a skill elsewhere

Select `rwx-l/petai` as the source in the [skills CLI](https://github.com/vercel-labs/skills).
Alternatively, copy each selected directory with its assets, any core
skill it requires and the [MIT license](LICENSE). Consumers of the
previous source need to change their source explicitly to follow this
repository.

## Earlier history

The original [Agent Kit history through the import](https://github.com/rwx-l/agent-kit/commits/03aaab1e4b9ad0bff255941369accb45487238ef/)
records the development of the shared guidance.
