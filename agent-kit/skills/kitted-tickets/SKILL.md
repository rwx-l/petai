---
name: kitted-tickets
description: Plan and track work as Markdown tickets in the project's own repo, with branches for claims. Use when breaking a feature into usable increments, reviewing a backlog, picking up work ("what's next"), creating, claiming, updating or closing a ticket, or checking earlier ticket outcomes. Excludes hosted issue trackers.
---

# Tickets

Tickets are Markdown files in a `tickets/` folder on the code branch. Who is
working on what is shown by branches: a ticket is taken while a branch named
after it exists on the remote. Only git is needed.

`<skill-dir>` is the folder holding this file.

## Choose a backlog

Run commands from the directory containing the project's `tickets/` folder.
This is usually the repository root. If components have separate backlogs,
work from the component that owns the outcome. Pick work by priority within
that backlog. For work spanning components, keep one ticket with its owner.

Ticket IDs and branches are unique across the repository. Search all
backlogs for related work and prerequisites, including closed tickets.

## How it works

```
tickets/t109.md          tickets not yet done
tickets/closed/t101.md   closed, with a resolution and a reason
```

- **Each ticket names its branch** when it is created:
  `branch: t110-export-reports-csv`. Every agent uses exactly that name.
- **A ticket's state is where it is.** In `tickets/` with no branch: free.
  With a branch starting with its id and a hyphen on the remote (`t110-...`):
  claimed. In `tickets/closed/`: done. There is no status field to keep in
  step.
- **Claiming** is creating that branch with an empty first commit and
  pushing it. If two agents claim at once, git accepts the first push and
  rejects the second, because their first commits differ.
- **Closing** is the last commit on the branch, so the ticket shows as closed
  on the main branch when the work is merged.
- **New tickets reach other agents when merged**, through a pull or merge
  request like any change. The user approves new work before agents pick it
  up.

## Rules

- Name a ticket branch exactly as the ticket's `branch` says.
- Never force-push a ticket branch.
- Never work on a ticket another agent holds, unless the user says so.
- Read tickets from the remote's main branch (`origin/main` below; use the
  repo's own main branch name), not from your own branch, which can be out of
  date.

## Setup

When the user wants a new backlog, create `tickets/` in the project with
its first ticket through a pull or merge request. Then suggest to the user:

- in the git host's settings, block force-pushes to branches matching `t*`,
  and delete branches after they are merged;
- pointing to `tickets/` in the project's `AGENTS.md` or `CLAUDE.md` if
  the location is hard to find. Leave skill selection to skill descriptions.

## See the state

Fetch first, so the views below are current:

```bash
git fetch --prune origin
```

Tickets not yet done, on the main branch:

```bash
git grep -E '^(# |priority:|relates_to:|branch:)' origin/main -- ':(glob)tickets/t[0-9]*.md'
```

Match open tickets against remote branches across the repository. This
lists the author and commit time of each branch tip:

```bash
git for-each-ref --format='%(refname:lstrip=3)  %(authorname)  %(committerdate:relative)' 'refs/remotes/origin/t[0-9]*'
```

## Pick up work

1. Fetch, then look at the open tickets and the ticket branches.
2. Choose a ticket that has no branch: highest priority first, then the
   lowest number, which is the oldest.
3. Read it, and the tickets and decision records it links to. If it needs
   work from a linked ticket that is still open in any backlog on the
   main branch, leave it and choose another. For "Needs from user", check
   what the user already supplied or approved. Ask only for what is still
   missing before claiming.
4. Check it is still free. No output means free:

   ```bash
   git ls-remote --heads origin 't110-*'
   ```

5. Claim it, using the `branch` from the ticket:

   ```bash
   git switch -c t110-export-reports-csv --no-track origin/main
   git commit --allow-empty -m "Claim t110 ($(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'))"
   git push -u origin t110-export-reports-csv
   ```

   The claim commit changes no files. The random token in its message makes
   every claim commit unique. Without it, two agents sharing a git identity
   and claiming in the same second make identical commits, and the second push reports "Everything up-to-date"
   instead of failing, so both think they hold the ticket.

   If the push is rejected, another agent claimed it first. Go back to your
   previous branch, delete yours (`git branch -D t110-export-reports-csv`),
   and pick other work.

6. Do the work on that branch, and push every commit as you go.
7. When the acceptance criteria and the "Definition of done" are met, tick
   the criteria and close the ticket as the last commit on the branch (see
   "Close with a reason"). It shows as closed on the main branch once
   merged.

## Definition of done

Every ticket's work includes, without the ticket saying so:

- tests for the new behaviour and checks that earlier workflows still work;
- updates to any docs the change makes wrong;
- any CI changes it needs, with CI passing;
- local development still working, including a way to run the feature
  without real credentials when it needs them.

Tests and docs go in the same pull or merge request as the change, not in
later tickets, which leave untested or wrongly documented code on the main
branch meanwhile. They become tickets of their own only when the work stands
apart from any feature, such as setting up CI or a test harness.

A project's `AGENTS.md` or `CLAUDE.md` can add to or change this list.

## Create a ticket

New work is checked against what is already planned and what was already
decided against.

1. Search history on the main branch with several wordings, since the same
   idea gets different names:

   ```bash
   git grep -i -l -E 'dark (mode|theme)' origin/main -- ':(top,glob)**/tickets/**' ':(top,glob)**/adr/**' ':(top,glob)**/docs/decisions/**'
   ```

   This searches open and closed tickets and decision records across
   the repository. Include any other record locations the project uses.
   No output means no matches.
2. Read the matches.
   - Already open: add to that ticket instead.
   - Rejected before (closed as `wontfix`, or a decision against it): tell
     the user and quote the reason. Create it only if they still want it, and
     link the old one in `relates_to` or `decisions`.
   - Related but different: create it, with `relates_to`.
3. Take the next number after the highest ID across all backlogs:

   ```bash
   git ls-tree -r --full-tree --name-only origin/main | sed -nE 's#^(.*/)?tickets/(closed/)?t([0-9]+)\.md$#\3#p' | sort -n | tail -1
   ```

4. Copy `<skill-dir>/assets/ticket.md` to `tickets/t<number>.md` and fill it
   in as "Write a good ticket" says, with a `branch` of the id plus a few
   words.
5. Commit it on the branch you are on, or on a new branch for a batch of
   tickets, and get it merged through a pull or merge request. Fetch and
   check the numbers again before merging. Two components can take the
   same number without a file conflict. If a number is taken, update the
   new ticket's filename, ID, branch field and references together.

## Write a good ticket

The implementing agent can search the repository, its guidance and decision
records. They may never see the planning conversation. Preserve what they
need to understand the intended outcome and verify completion.

Leave discovery and planning to the implementing agent. The code may move
before work starts. Name a file, module or implementation detail only when
it is part of the requirement, such as a configuration path users rely on.

- **Title** — State the outcome as done, such as "Reports export to CSV".
- **Why** — Explain why the work matters. Include constraints, assumptions
  and agreed decisions the agent cannot infer from the repository.
  [Check decision links](#check-decision-links) and use `decisions`
  instead of repeating the reasoning.
- **Acceptance criteria** — Give a concrete action and an observable result,
  such as "`app export --csv` writes a header row". Include only checks
  specific to this ticket. Omit routine checks and reminders already
  covered by "Definition of done".
- **Out of scope** — Say what to leave alone. Put ideas for later here
  so a history search can find them.
- **Needs from user** — List only missing input that blocks the work, such
  as access to a test account or a decision. Omit the line when nothing is
  missing. Keep secrets out of tickets.
- **Size** — Keep each ticket small enough for one agent session and one
  pull or merge request a person can review. If the title needs "and",
  or the criteria cover unrelated parts of the system, split it.

Before committing, check that someone with the repository, the ticket and
any listed user input can complete and verify the work without the conversation.

## Check decision links

When you create or revise a ticket or review a backlog, search for
decisions about the outcome and its constraints. Read every linked
record and any others the search turns up. Follow replacements and
check which choice is in force.

For each record, ask which choice the work implements, tests or reopens,
or which requirement the choice constrains. Shared terms alone are
insufficient. A ticket can have several applicable records or none.
Flag missing and unsupported links during review. Correct them when
editing the ticket.

Treat proposals as open choices. Flag conflicts with accepted decisions
and unresolved choices that constrain future work or are costly to undo.
After a split, merge or change in scope or order, repeat the check for
each affected ticket. Recheck prerequisites and references from other
tickets too.

## Break down a feature

When planning a feature or reviewing a backlog, trace the dependencies
to find the first point at which someone can use the feature for its
intended purpose. Raising a ticket's priority won't remove a prerequisite.

### Keep a working first version

- Name who can do what, with which real input, and how they can check
  the result. Put that check in the first usable ticket's acceptance
  criteria. For an integration, a simulated response alone cannot
  demonstrate the real workflow.
- Include the minimum setup and safeguards needed for that outcome.
  If a dependency could invalidate the design, exercise it in that
  first workflow. Use test doubles for repeatable tests. For a live
  integration, specify an authorised check and report what remains
  unverified if access is unavailable.
- For each prerequisite, ask what prevents the first workflow from
  shipping without it. Fold small essentials into the first usable
  ticket. Defer optional infrastructure and abstractions. If a separate
  prerequisite is unavoidable, explain why and name the first usable
  ticket it unlocks.
- After each planned merge, ask what someone could still use if work
  stopped there. Keep earlier workflows working as the feature grows.

### Propose the breakdown

1. Search history for the feature as in "Create a ticket".
2. Start with the smallest usable end-to-end workflow. Add one observable
   improvement per later ticket. Keep standalone work such as fixing CI
   separate when it has its own purpose.
3. Keep only work to be done soon. Put ideas for later in the first
   ticket's "Out of scope".
4. Before numbering new tickets, compare delivery orders. If a later
   change would simplify an earlier one, consider shipping it first.
   Prefer an order that keeps the project usable after each merge
   and avoids temporary work or repeated effort.
5. Number new tickets in delivery order, with prerequisites first.
   List only genuine dependencies. Independent improvements can proceed
   in parallel once the first version works.
6. Link later tickets to the first usable ticket with `relates_to` and
   state prerequisites in the description. Give that first workflow and
   any unavoidable prerequisites the highest priority in the batch.
7. Before writing files, show the user a table with number, title,
   priority, needs and tags. Point out the first usable ticket and how
   the user can verify it. Write the tickets once they agree. If they
   are unavailable, write them for review in the pull or merge request.
8. Write each ticket as in "Create a ticket" and commit the batch on
   one new branch.

**Example.** For Google sign-in, suppose an admin can already link
accounts. Adapt the breakdown to the feature and the code in front of you.

| Ticket | Title | Priority | Needs | Tags |
| --- | --- | --- | --- | --- |
| t120 | Existing users can sign in with Google | 1 | – | auth |
| t121 | New users can sign up with Google | 2 | t120 | auth |
| t122 | Users can link Google from settings | 2 | t120 | auth, settings |
| t123 | Admins can require Google sign-in | 3 | t120 | auth, admin |

After t120, an existing user with a linked test account can sign in
through Google and see their own profile. A cancelled or failed sign-in
leaves them signed out. The first ticket covers both paths.

## Ticket fields

- `id` is `t` and a number; the file is `tickets/<id>.md`.
- `priority`: 1 (highest) to 4; 3 by default.
- No dates: git records when a ticket was created, claimed and closed, in the
  commits that did it.
- Optional:
  - `tags`: the parts of the system the ticket touches, such as `billing`,
    `api` or `cli`, so related tickets can be found together. Not the kind
    of work (`bug`, `feature`), not one feature's name (`google-sso`; link
    those tickets with `relates_to`), and not decision records.

    Reuse tags already in use. This lists them, most used first:

    ```bash
    git grep -h '^tags:' origin/main -- tickets | sed -E 's/^tags: *\[(.*)\]/\1/' | tr ',' '\n' | tr -d ' ' | grep . | sort | uniq -c | sort -rn
    ```

    Add a new tag only if none fits and it names a lasting part of the
    system that later tickets will also touch. A few tags used often find
    more than many used once.
  - `relates_to`: related tickets, including any that must be done first;
    say which in the description ("needs t109 first").
  - `decisions`: decision records the ticket follows from or affects.
    Use paths from the repository root when collections share numbers.
- Front matter is flat: `key: value`, lists inline as `[a, b]`, no comments.
- Links are stored on one side only. Find references across backlogs with
  `git grep -lw t110 origin/main -- ':(top,glob)**/tickets/**'`.

## Close with a reason

On the ticket's branch, move the ticket, then edit it, then commit:

```bash
mkdir -p tickets/closed
git mv tickets/t110.md tickets/closed/
```

In `tickets/closed/t110.md` set `resolution` (`done`, `wontfix`, `duplicate`
or `superseded`). Anything but `done` also needs `reason`, and `duplicate` or
`superseded` need `by: <id>`. Then:

```bash
git add tickets
git commit -m "Close t110"
git push
```

The `git add` matters: `git mv` stages the file as it was before your edit.

The reason is what a later agent finds when the idea comes back, so write it
so they can act on it: "rate limits are enforced at the gateway, see decision
0004", not "not needed". If the decision will shape later work, suggest
recording it as a decision record and linking it in `decisions`.

Closing a ticket that was never claimed (a duplicate, or work that won't be
done) works the same way, on any branch, through a pull or merge request.

To reopen: `git mv tickets/closed/<id>.md tickets/`, remove `resolution`,
`reason` and `by`, add a last line `Reopened: <why>`, then
`git add tickets` and commit.
