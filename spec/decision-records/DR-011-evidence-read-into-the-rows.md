# DR-011: Evidence of record read into the rows, no bound changed

- **Status: ratified**
- **Date**: 2026-12-27
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: none. It changes no row and no bound; it records how the evidence
  of record is applied to rows 0 to 8 of `../target-spec.md`.

## Context

Rows 0 to 8 were drafted on 2026-12-05 with their bounds and, in most
Evidence cells, the words "not yet evidenced" beside the issue that would
produce the evidence: #6, #7, #8 and #9 for rows 1 to 5 and 7. Those
issues are closed and their records are on `main`, checked at `8ce8718c`
(2026-12-27):

- `sim/max-frequency-supply-load/` and `sim/max-frequency-pfet-fingers/`
  (#6): the top frequency at all 135 corners, schematic level, on each
  committed netlist.
- `sim/max-frequency-extracted/` (#8): the upstream GDS as drawn, which does
  not oscillate at any corner.
- `sim/max-frequency-joined/` (#43) with its time-step check (#61): the
  joined copy of that GDS, the first extracted netlist that oscillates.
- `sim/coarse-code-continuity/` (#7): every coarse code at all 135 corners,
  schematic level.
- `sim/device-stress-*/` (#9), `sim/startup-no-kick/` (#10), the quadrature
  benches (#63) and `layout/joined-loop-nodes/` (#43).

The table's rule is that every row traces to a recorded result or is marked
as not yet evidenced, and that a binding row is not relaxed to make a result
pass (`../README.md`). `ROADMAP.md` leaves two choices to the operator at
ratification: whether to ratify the whole table or some of its rows, and
whether row 3's bound stands as written.

## Decision

1. Each Evidence cell of rows 0 to 8 cites the records on `main` at
   `8ce8718c` and states its netlist level. A schematic result is reported as
   schematic and is never read as meeting an extracted-netlist row. A part
   that is not yet evidenced says so and why; no closed issue is named as
   pending evidence.
2. No Target, Stretch or bound changes. A row that the records read as
   missed keeps its bound with the shortfall in its Evidence cell: rows 3, 4,
   5 and 7.
3. Row 3's bound stays 2.5794140625 GHz. It is the need, from the upstream
   author's goal, not the design; a bound moved to the evidence would grade
   nothing. DR-004 rejected the same alternative before any result existed.
4. DR-002's rule is applied as written. Row 3 is not met at any supply, so
   neither branch holds and the lower end of row 1 stays unset; because row 7
   does not hold at 3.63 V, DR-002 item 2 leaves the range to a superseding
   record.
5. All nine rows are put for ratification as written, with DR-001 to
   DR-010. A partial ratification is the operator's choice at ratification;
   the rows with the least behind them are named under Consequences.

## Alternatives considered

- **Move row 3's bound to the evidence**, about 2.0 GHz at the worst corner
  on the joined netlist. Not chosen. It is what `../README.md` forbids, and
  the redesigned layout would then have nothing to be graded against.
- **Propose a partial ratification**, of the rows with extracted-level
  evidence only. Not chosen as the proposal. The rows the design misses are
  the ones a redesign needs binding, and each cell already says what is
  schematic. The operator can still ratify a subset.
- **Wait for the fingered design's layout** before ratifying. Not chosen.
  That layout has no issue, and `ROADMAP.md` says the redesign is to be
  re-centred on a binding target.
- **Let the schematic figures stand as the results of rows 3 to 5.** Not
    chosen. DR-004 item 3 makes the row an extracted-netlist row.

## Consequences

- The status line of `../target-spec.md` and of every decision record read
  `ratified` from the merge of the pull request that carries this record.
- Rows 4 and 5 rest on schematic-level records only, under a counting rule
  the bench itself calls provisional; rows 1 and 3 are read on the joined
  copy of the upstream GDS, not on a layout of this repo's design. Those are
  the rows a partial ratification would leave proposed.
- `signoff/block-manifest.json` still records the spec as `ratified: false`
  and `signoff/check_signoff.py` requires it to; the signoff baseline gets
  its own update, not this record.
- Two readings are the reviews' to settle: DR-004 item 7's stretch, 10 % of
  the bound or of the nominal frequency, and DR-005's 1.25 GHz stretch
  figure, which the market review confirms or replaces.
- The start-up condition in the table's absent rows is triggered; DR-012
  records that.
