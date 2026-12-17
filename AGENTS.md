# Working in this repository

Paths here are relative to the repository root. Read the guidance for
the area you are changing, including when you start in a subdirectory.

| Work | Instructions | Decision records | Tickets |
| --- | --- | --- | --- |
| Petai application | [petai/AGENTS.md](petai/AGENTS.md) | [petai/docs/adr/](petai/docs/adr/) | [Petai](petai/tickets/) |
| Agent Kit, including [skills](agent-kit/skills/) and the `.agents/skills` and `.claude/skills` links | [agent-kit/AGENTS.md](agent-kit/AGENTS.md) | [agent-kit/docs/adr/](agent-kit/docs/adr/) | [Agent Kit](agent-kit/tickets/) |
| Choices affecting both components | This file and both relevant guides | [docs/adr/](docs/adr/) | Owning component |

Read the applicable shared and component decisions. Number records within
each collection. Refer to a record by its path because numbers can repeat.
Keep a component's rules local to it.

## Tickets

Run ticket commands from `petai/` or `agent-kit/`. Pick work by priority
within that component. For work spanning both, keep one ticket in the
component that owns the outcome. Keep open tickets in its `tickets/`
directory and resolved tickets in `tickets/closed/`.

Use one sequence of ticket IDs across both components and one branch per
ticket. Check both backlogs on the main branch, including closed tickets,
before assigning the next number. Keep the ID when moving a ticket.
Tag each affected component with `petai` or `agent-kit`, using both when
work spans both. Use repository-relative paths in `decisions`.

## Changes spanning both components

- Approval to change the application covers application work only.
  Get explicit approval for substantive changes to shared guidance.
  Never relax a rule to make the current change pass.
- Keep reusable changes and dependent application edits in separate
  commits. Fix a confirmed guidance gap first. Check the new instructions
  through the path used in this checkout before revisiting dependent work.
  Preserve the first usable workflow as the application grows.
