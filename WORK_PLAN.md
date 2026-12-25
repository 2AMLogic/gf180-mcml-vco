# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-25T08:15:41Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

_None._

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#2**: Ratify the target spec *(held)*
- **#7**: Coarse-code overlap and tuning-slope sign across corners
- **#61**: Run the DR-004 half-step check on the joined extracted netlist and find a step that passes

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

- **#63**: Measure the quadrature phase error of the four outputs on the schematic and joined netlists

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#7**: Coarse-code overlap and tuning-slope sign across corners
- **#61**: Run the DR-004 half-step check on the joined extracted netlist and find a step that passes
- **#62**: Attribute the joined layout's frequency loss to individual nets' wiring capacitance
- **#64**: Attest T1 items 9 and 10 with bound inventories and regenerate the tier report
- **#65**: Reuse finished_records from schematic_against_extracted in schematic_against_joined

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#67**: Reuse finished_records from schematic_against_extracted in schematic_against_joined
- **#68**: Attest T1 items 9 and 10 and regenerate the tier report (5/11)

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

_None._

## Proposed

Issues carrying `loom:curated`.

- **#7**: Coarse-code overlap and tuning-slope sign across corners *(curated)*
- **#61**: Run the DR-004 half-step check on the joined extracted netlist and find a step that passes *(curated)*
- **#62**: Attribute the joined layout's frequency loss to individual nets' wiring capacitance *(curated)*
- **#63**: Measure the quadrature phase error of the four outputs on the schematic and joined netlists *(curated)*
- **#64**: Attest T1 items 9 and 10 with bound inventories and regenerate the tier report *(curated)*

## Proposed (Architect / Hermit)

- **#65**: Reuse finished_records from schematic_against_extracted in schematic_against_joined *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 0 |
| Important | 3 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 1 |
| In Progress (`loom:building`) | 5 |
| Held, no other bucket | 1 |
| PRs awaiting review | 2 |
| Approved PRs awaiting merge | 0 |
| Curated | 5 |
| Architect / Hermit proposals | 1 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
