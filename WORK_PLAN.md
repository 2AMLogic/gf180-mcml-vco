# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-07T06:34:06Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

_None._

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

- **#8**: Extract the upstream GDS and re-run the top-frequency corners with parasitics

## Important

`loom:important`; taken before unlabelled work.

- **#2**: Ratify the target spec *(held)*
- **#7**: Coarse-code overlap and tuning-slope sign across corners

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

- **#8**: Extract the upstream GDS and re-run the top-frequency corners with parasitics

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#7**: Coarse-code overlap and tuning-slope sign across corners
- **#29**: Share the upstream bias mirrors through the `dut` key instead of a copy in every bench fragment
- **#31**: Share one row builder between the two corner-table loops in report.py
- **#32**: Share one toolchain-readiness check between the sim/tests modules instead of a copy in each

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#33**: refactor(sim): share the upstream bias mirrors through one dut block
- **#34**: refactor(sim): build the corner table's rows from one column list

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

- **#35**: refactor(sim): share one toolchain-readiness check between the test modules — closes #32

## Proposed

Issues carrying `loom:curated`.

_None._

## Proposed (Architect / Hermit)

_None._

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 1 |
| Important | 2 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 1 |
| In Progress (`loom:building`) | 4 |
| Held, no other bucket | 1 |
| PRs awaiting review | 2 |
| Approved PRs awaiting merge | 1 |
| Curated | 0 |
| Architect / Hermit proposals | 0 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
