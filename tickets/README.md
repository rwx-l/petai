# Shared backlog

Petai and Agent Kit use one sequence of ticket IDs. Search open and
closed tickets on the main branch before allocating the next number.
Keep open tickets in this directory and resolved ones under `closed/`.
A ticket keeps its ID when it moves.

Use `petai` or `agent-kit` in the `tags` list to identify the component.
Use both for work spanning both components. Add area tags as useful.
Keep one branch per ticket.

Use paths relative to the repository root in `decisions` so links stay
unambiguous after closure. For example, the [repository decision](../docs/adr/0001-shared-repository.md)
has the path `docs/adr/0001-shared-repository.md`. Application decisions
start with `petai/docs/adr/` and Agent Kit decisions with `agent-kit/docs/adr/`.
