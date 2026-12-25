# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-25T14:00:50Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

- **#68**: Attest T1 items 9 and 10 and regenerate the tier report (5/11) *(held: champion merge-risk hold)*

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#2**: Ratify the target spec *(held)*
- **#7**: Coarse-code overlap and tuning-slope sign across corners

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

- **#63**: Measure the quadrature phase error of the four outputs on the schematic and joined netlists
- **#71**: Delete three unreferenced definitions: _node_expr, SHA256_RE, SWEEP_ORDER

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#7**: Coarse-code overlap and tuning-slope sign across corners
- **#64**: Attest T1 items 9 and 10 with bound inventories and regenerate the tier report

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

_None._

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

- **#68**: Attest T1 items 9 and 10 and regenerate the tier report (5/11) — closes #64 *(held: champion merge-risk hold)*

## Proposed

Issues carrying `loom:curated`.

- **#7**: Coarse-code overlap and tuning-slope sign across corners *(curated)*
- **#62**: Attribute the joined layout's frequency loss to individual nets' wiring capacitance *(curated)* *(held)*
- **#63**: Measure the quadrature phase error of the four outputs on the schematic and joined netlists *(curated)*
- **#64**: Attest T1 items 9 and 10 with bound inventories and regenerate the tier report *(curated)*

## Proposed (Architect / Hermit)

- **#71**: Delete three unreferenced definitions: _node_expr, SHA256_RE, SWEEP_ORDER *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 1 |
| Very important | 0 |
| Important | 2 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 2 |
| In Progress (`loom:building`) | 2 |
| Held, no other bucket | 1 |
| PRs awaiting review | 0 |
| Approved PRs awaiting merge | 1 |
| Curated | 4 |
| Architect / Hermit proposals | 1 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
