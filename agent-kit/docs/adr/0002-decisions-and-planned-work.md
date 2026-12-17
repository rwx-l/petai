# ADR-0002: Check how decisions and planned work affect each other

Status: Accepted

## Context

The plan to consolidate Tailor's review guidance cited a proposal for
offline evaluation. Both mentioned contrasting cases, but the review
already used them independently. The link survived a change in delivery
order. Following existing links alone can also miss a decision that
constrains the work.

## Decision

Check the relationship in both directions. When planning or reviewing
work, identify the choices each ticket implements, must respect, tests
or calls into question. Keep the links on the ticket. A ticket may
have several applicable decisions or none.

When considering a decision or changing its status, check which plans
would change and what work is missing. Recommend changes where needed.
Acceptance settles the choice. Edit the backlog only when the user has
asked to plan that work.

## Consequences

Reviewers must search beyond existing links. They can trace a choice
back to affected tickets without maintaining a second list in the record.
Routine work can proceed without an architectural decision, and a team
can settle a direction before it is ready to plan delivery.
