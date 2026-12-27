# DR-011: Evidence of record and qualification checks

- **Status: ratified**
- **Date**: 2026-12-27
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Rows** 0 to 8 of [the target specification](../target-spec.md).
  Records the evidence and clarifies how rows 1 to 5 and 7 are checked.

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

1. Each Evidence cell cites the records on `main` at `8ce8718c`, names the
   netlist and explains which checks are still owed. The target and stretch
   bounds stay as drafted.
2. Row 3's bound is 2.5794140625 GHz. The joined supply-load extraction
   records sampled shortfalls at all three test supplies. A maximum at
   the sweep ceiling can still rise, and the fine-step repeats cover
   just two process/resistor bundles. A verdict on the fingered design
   needs a bounded maximum on its own extraction, with sustained,
   stress-qualified and step-converged deciding points (DR-004 and DR-008).
3. DR-002 leaves the supply range unset. Neither branch for the lower end
   is established on the fingered design. At the highest test supply of
   3.63 V, the fingered schematic sweep records stress excursions at
   all 45 corners. Row 1 gives the joined layout's shortfalls at the
   three test supplies and leaves the operating range to a superseding
  record.
4. Row 2 sets a sampled test envelope. The oscillator runs cover −40, 25
   and 125 °C. Qualification of the device operating temperature range
   requires the comparison in DR-003 item 6.
5. Row 4 requires both an unbroken frequency union containing nominal
   and a shared frequency for each adjacent pair with lock ranges.
   Applying both checks to the provisional schematic ranges gives
   9 of 135 corners meeting both and 126 missing at least one. Row 5
   records 18 corners with no rated sample for code 30 and 11 with one
   sample, all at 3.63 V. Extracted checks for both rows require late-window
   persistence and converged slope signs.
6. All nine rows are put forward for ratification with DR-001 to DR-010.
   The operator can ratify a subset.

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

- Ratification takes effect when the pull request merges after the required
  reviews and operator ratification.
- The [T1 baseline](../../signoff/README.md#baseline-t1-grading-summary)
  uses the [draft specification at commit `d2ae004f`](https://github.com/2AMLogic/gf180-mcml-vco/blob/d2ae004f35ab63749cfa9a8e8c82885191eaf126/spec/target-spec.md).
  The graded report describes that revision. The baseline can be updated
  with separate signoff work.
- The reviews settle DR-004 item 7's stretch reading (10 % of the bound or
  of nominal frequency) and confirm or replace DR-005's 1.25 GHz stretch.
- DR-012 records why the start-up condition was triggered.
