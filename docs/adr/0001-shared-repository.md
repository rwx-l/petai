# ADR-0001: Develop Petai and Agent Kit in one repository

Status: Accepted

## Context

Work on Petai often reveals a problem in reusable development guidance.
Keeping the projects in separate repositories required us to publish a
revision, update a pinned copy and verify it before trying the correction
on the work that exposed it. Most of this feedback comes from Petai.

## Decision

Keep the application and the authoritative Agent Kit sources in the same
repository. A checkout contains both the application and the guidance
used to develop it. Each component owns its decisions. Reserve shared
records for choices that constrain both components.

## Consequences

A single review can show a reusable change and its effect on Petai.
Both remain independently reviewable. A branch can try the change before
publishing it to other projects.

A shared repository makes it easier to mistake a local preference for a
general rule. Petai-specific choices stay with the application. Revisit
the split if independent releases, contributors or other consumers make
separate ownership more valuable than coordinated changes.
