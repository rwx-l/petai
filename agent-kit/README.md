# Agent Kit

The [skills directory](skills/) holds the source for every skill. Each
folder contains a `SKILL.md` and any assets it needs. The repository's
`.agents/skills` and `.claude/skills` symlinks point here so Codex and
Claude Code see the same files.

## Tailor

Ask [kitted-tailor](skills/kitted-tailor/SKILL.md) to review the current
exchange without a saved transcript or CLI.

> Which of our skills, if any, should change after that correction?

A correction or a question about the work alone leaves review idle.
Review does not grant permission to edit skills.

If you previously installed `kitted-skill-improvement`, retire that copy
when updating Tailor so its automatic review instructions no longer run.

For a saved conversation, run `tailor` offline from the project whose
skills you want to review. The preview contains literal transcript text.
Select only the evidence you authorise sharing before giving it to a model.

```sh
tailor claude session.jsonl
tailor codex rollout.jsonl --start 2 --end 4 --skill kitted-tickets
tailor opencode session.json
tailor petai conversation.jsonl
```

Supply a Claude Code session transcript, a Codex rollout, an OpenCode
session export or a saved Petai transcript file. The first line of output
describes the review. Each subsequent line has a one-based `record` number.
Use `--start` and `--end` to include a correction and its context. The
optional `--skill` adds the current project's skill text and SHA-256 digest.
Tailor reads `.agents/skills/<name>/SKILL.md`. When `.agents/skills`
links to `../agent-kit/skills`, Tailor opens that directory from the
project root. It rejects other symlinks in the skill path.

The preview preserves literal text and prints to stdout. Review the excerpt
before sharing it. Petai also accepts a private history ID and can
[send a selected excerpt to Claude](../petai/README.md#review-a-correction-from-another-agent).

### Build or install Tailor

For a single Linux executable with Python bundled, run the following from
`agent-kit/`. Copy `dist/tailor` to a directory on your `PATH` on a compatible
Linux machine.

```sh
uvx --python 3.15 pyinstaller@6.22.3 --onefile --name tailor --paths src --specpath build src/tailor/cli.py
dist/tailor --help
```

For a uv-managed installation, run `uv tool install ./agent-kit` from the
repository root. This installs the `tailor` command.

## Working here

See the [Agent Kit backlog](tickets/) and [authoring guidance](AGENTS.md).
Add a skill under `skills/<name>/` and use the same name in its front
matter. Both discovery links cover the whole directory. Verify them
from a fresh checkout with symlink support.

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
