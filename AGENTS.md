# Working in this repository

Paths here are relative to the repository root. Read the guidance for
the area you are changing, including when you start in a subdirectory.

| Work | Instructions | Decision records |
| --- | --- | --- |
| Petai application | [petai/AGENTS.md](petai/AGENTS.md) | [petai/docs/adr/](petai/docs/adr/) |
| Agent Kit, including `.agents/skills/` and `.claude/skills/` | [agent-kit/AGENTS.md](agent-kit/AGENTS.md) | [agent-kit/docs/adr/](agent-kit/docs/adr/) |
| Choices affecting both components | This file and both relevant guides | [docs/adr/](docs/adr/) |

Read the applicable shared and component decisions. Number records within
each collection. Refer to a record by its path because numbers can repeat.
Keep a component's rules local to it.

Use the [shared backlog](tickets/README.md) for both components. Run
ticket commands from the repository root.

## Changes spanning both components

- Approval to change the application covers application work only.
  Get explicit approval for substantive changes to shared guidance.
  Never relax a rule to make the current change pass.
- Keep reusable changes and dependent application edits in separate
  commits. Fix a confirmed guidance gap first. Check the new instructions
  through the path used in this checkout before revisiting dependent work.
  Preserve the first usable workflow as the application grows.
