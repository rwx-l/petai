# ADR-0002: Keep architectural decisions and delivery planning independent

Status: Accepted

## Context

Architecture decision records explain choices that shape future work.
Tickets describe outcomes the project intends to deliver.

Several architectural decisions may govern a single feature. A routine
bug fix may involve none. A team may also agree on a direction long
before it intends to implement it.

Requiring every ticket to reference a decision encourages unnecessary
records and weak associations. Automatically creating tickets from
accepted decisions can add work the team has yet to prioritise.

If nobody checks how decisions affect planned work, teams can miss
existing constraints, keep irrelevant links or carry out plans based
on superseded decisions.

## Decision

Keep architectural decisions and delivery planning independent. Check
how each affects the other whenever either changes.

Link a ticket to each choice the work implements, must respect,
validates or revisits. Keep the links on tickets so there is only one
set of references to maintain.

When considering a decision or changing its status, identify affected
plans and any missing work. Recommend backlog changes where needed.
Creating or modifying tickets requires an explicit planning request.

Neither a ticket nor a decision requires the other to exist.

## Consequences

Routine work can proceed without unnecessary architectural records.
Teams can agree on a direction without committing to its implementation.

Reviewers must search beyond existing links for relevant decisions and
affected work. This takes extra time and judgement during planning and
review.
