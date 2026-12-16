# Working on Agent Kit

These rules cover `agent-kit/` and the reusable sources in
`.agents/skills/` at the repository root. Each skill has a directory
containing its `SKILL.md` and any supporting files. Edit that source.
The matching entry under `.claude/skills/` is a relative symlink.

Run [Agent Kit ticket](tickets/) commands from `agent-kit/`, including
for work on skills at the repository root. Follow the
[repository ticket conventions](../AGENTS.md#tickets).

Keep application-specific decisions in the application. Before changing
a shared rule, explain what would improve in another project and obtain
explicit approval. Never weaken a check to make the current task pass.

## What a skill is

- A skill is instructions an agent follows. Everything in it is copied into
  every project that installs it, so every line must be worth reading there.
- Bundle a script only if it is small, keeps no state, and is useless outside
  the skill. A bigger tool lives in its own repo, and the skill says how to
  install and use it.
- Settings files a skill tells agents to copy or pass to a tool go in the
  skill's `assets/` folder.

## Where a rule belongs

Some skills form a family: a core skill with rules for a whole area, plus
specialised skills for particular setups (for example, Python in general,
Python projects, Python scripts).

- Before adding a rule to a specialised skill, ask whether it holds for every
  sibling too. If it does, it goes in the core skill. Only guidance that
  depends on one setup belongs in a specialised skill.
- When reviewing a specialised skill, ask the same of each rule already in
  it: would a sibling need it as well?

## Dependencies between skills

- A specialised skill may refer to its core skill by name. The core never
  names its specialised skills, and siblings never refer to each other.
- Any other skill stands alone and must work when installed by itself.

## Splitting

Split a skill when it serves two contexts with different setups or
defaults. Length alone does not warrant a split.

## Name and description

- `name` in the front matter matches the folder name and starts with
  `kitted-`.
- The description says what the skill does and when to use it, in terms
  that set it apart from its siblings, so they don't compete for the same
  requests.

## Wording

- Neutral about git hosts: no GitHub- or GitLab-specific terms. Write "pull
  or merge request" and "the git host's branch protection".
- Plain words, short sentences, rules an agent can act on. Say why when the
  reason isn't obvious.

## Check before committing

- Run every command the skill tells agents to run, exactly as written, and
  check every fact it states: tool versions, defaults, what a linter
  catches. Don't rely on memory; claims in this repo have changed once tested.
- If the skill bundles a script, its tests pass and it meets this repo's
  Python rules.
- Check that each Claude link reaches the expected source and that any
  references inside a skill still resolve when its folder stands alone.
- Keep a reusable change in its own commit. Reread the updated source
  before applying it to dependent work in this checkout.
