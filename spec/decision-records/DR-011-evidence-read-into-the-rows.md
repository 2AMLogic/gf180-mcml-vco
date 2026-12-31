# DR-011: Evidence of record and qualification checks

- **Status: RATIFIED**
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

1. Each Evidence cell cites the December 27 evidence at `8ce8718c` and
   any later evidence cited below, names the netlist and explains which
   checks are still owed. The target and stretch bounds stay as drafted.
2. Put rows 0, 2, 6 and 8 forward for ratification. They define the
   allowed devices, sampled temperature envelope, nominal quadrature outputs
   and area-reporting method. The device operating-temperature comparison
   in DR-003 item 6 remains open. The four row records are DR-001, DR-003,
   DR-007 and DR-009. DR-010 and DR-012 record the disposition of absent
   rows. This record documents the evidence and the scope of the decision.
3. Leave rows 1, 3, 4, 5 and 7 and their row records proposed. Apply
   DR-002 to the whole candidate range. A 2.97–3.63 V range requires
   rows 3–5 at all three test supplies, and a 3.30–3.63 V range at both
   included supplies. Both require row 7 at 3.63 V. The fingered schematic
   records stress excursions at all 45 corners at that rail, so the range
   stays open. Row 1 gives the sampled shortfalls by supply.
4. Keep row 3's exact target of 2.5794140625 GHz. At every corner
   an unrounded, sustained, step-converged reading at or above the bound
   can establish attainment on the matching fingered extraction if all
   the stress checks pass and the measurement uncertainty does not span
   the bound (DR-004). Establishing a shortfall requires bounding the
   maximum over eligible codes and tail currents.
5. On the fingered extraction, check the union of lock ranges and every
   adjacent pair for row 4. Each range requires a resolved slope over a
   nonzero interval for row 5. Nine schematic corners meet both provisional
   tuning checks, and 126 miss at least one. At 3.63 V, code 30 has zero
   counted, rated samples at 18 corners and one sample at 11 corners.
   A single point supplies no slope.
6. The operator's [2026-12-31 ruling on #108](https://github.com/2AMLogic/gf180-mcml-vco/pull/108#issuecomment-8254709759)
   keeps the limits and the recorded misses. DR-003 item 6 retains the
   requirement to narrow the temperature row through a superseding record
   if the devices' documented ranges require it. Track the repairs and
   qualifying evidence separately.

   - Row 3, speed and matching fingered layout: [#120](https://github.com/2AMLogic/gf180-mcml-vco/issues/120).
   - Row 4, continuous tuning: [#121](https://github.com/2AMLogic/gf180-mcml-vco/issues/121).
   - Row 5, rated lock ranges and resolved slope: [#122](https://github.com/2AMLogic/gf180-mcml-vco/issues/122).
   - Row 7, device stress and rating coverage: [#123](https://github.com/2AMLogic/gf180-mcml-vco/issues/123).
   - DR-012, the triggered start-up requirement and design fix: [#124](https://github.com/2AMLogic/gf180-mcml-vco/issues/124).

## Frequency evidence

The [joined supply-load extraction](../../sim/max-frequency-joined/README.md#the-time-step-check)
has no PMOS load fingers. At the full step, 46 of 135 sampled maxima
fall below the target and 77 fall below the stretch. At 78 corners,
including 21 of the 46 shortfalls, the largest sample is at the 8192 µA
current ceiling. At ss, max resistors, −40 °C, the finer-step values in
row 1 use 2580.32, 2048 and 1024 µA at 2.97, 3.30 and 3.63 V respectively.
The first and second step halvings move the sampled top by +78.836 and
+18.222 kHz at 2.97 V and by +132.337 and +30.975 kHz at 3.63 V. All nine
`ff_res_min` tops move by more than 129 kHz from full to half step. The
December 29 [quarter-step](../../sim/max-frequency-joined/records/20261229-185709-876e8dc.md)
and [eighth-step](../../sim/max-frequency-joined/records/20261229-135133-d1f8acb.md)
records converge within 40.410 kHz across all 125 eligible points, including
those nine tops, under the historical counter. Thirteen process/resistor
bundles lack a repeat. The joined stress checks omit
gate-to-bulk voltage and source-to-body forward bias (row 7).

The [fingered schematic sweep](../../sim/max-frequency-pfet-fingers/README.md)
gives a worst sampled top of 1.3183 GHz at code 0, ss, high resistors,
125 °C, 2.97 V and 512 µA set. The [original GDS extraction](../../sim/max-frequency-extracted/README.md)
counted no oscillation at 2025 sampled points.

## Disposition of the earlier counter

The records through `8ce8718c` and the December 29 supplements used the
whole-window amplitude and the time of the (N + 1)-th crossing. The
[fast-corner replay](../../sim/coarse-code-continuity/README.md#fast-corner-ring-down)
shows why an early burst can pass both checks. Keep the historical
counts, frequency maxima, lock ranges, slope signs and stretch readings
as provisional observations. To use a deciding point for rows 3–5,
repeat it on the matching extraction under DR-004's late-cycle rule at
both time steps and qualify its stress under DR-008.

DR-004 examines the contiguous run of complete periods ending at
the final rising crossing in the last quarter. Every period in it must
reach 1 mV differential half peak-to-peak, and the run must contain at least
two periods. Each period must be within one maximum time step of the last,
and the per-period amplitudes may spread by no more than 1 % of the largest.
The last crossing must be within the last period plus one maximum time step
of the window's end. Frequency and both crossing timestamps use the last
N periods of the run. This is a finite-window check: an envelope moving by
less than 1 % across the run is not detected. The period tolerance is an
absolute time step, so the same step allows less relative drift at slower
frequencies. A slow-to-settle point can remain unresolved and require a
longer window. Track unresolved points separately from measured shortfalls.

A burst can supply the peak and trough between the last two rising edges
even if the last edge is a slow return through zero. That gap also increases
the mean period. Comparing every period with the last one rejects
the gap independently of the mean. The [ideal-source tests](../../sim/tests/test_startup.py)
exercise the recovery traces, a 50 µV 4 GHz signal followed by a 0.5 V
1.25 GHz signal, and steady 250 MHz and 500 MHz sources. The mixed signal's
quiet periods do not enter the average. Extending its window leaves the
amplitude transition outside the counted run and the half-step results
converge within 129 kHz.

The active [top-frequency benches](../../sim/max-frequency-pfet-fingers/testbench/tb.json)
use 20–48 ns with a 7 ns final quarter, which fits two complete periods at
500 MHz at any phase. The [active tuning bench](../../sim/coarse-code-continuity/testbench/tb.json)
uses 20–188 ns with a 42 ns final quarter. This resolves the historical
84.48 MHz schematic point at ss, maximum resistors, 125 °C, 2.97 V, code 30
and 11.31371 µA set in the [two-step regression](../../sim/tests/test_coarse_code_continuity.py).
If too few cycles fit at another point, extend the window and record it before
classifying that point. Row 6 specifies the nominal output pairs and phases.

## Alternatives considered

Ratifying all nine rows now would bind the supply and performance rows
while the matching fingered extraction and stress coverage are still
owed. The four selected rows can be specified from their design sources,
test coverage and reporting definitions. Lowering the frequency bound to
the joined layout's sampled top would change the design target based on a
different load topology.

## Consequences

- Ratification takes effect when the pull request merges after the required
  reviews and operator ratification.
- The [T1 item 5 baseline](../../signoff/README.md#baseline-t1-grading-summary)
  uses the [draft specification at commit `d2ae004f`](https://github.com/2AMLogic/gf180-mcml-vco/blob/d2ae004f35ab63749cfa9a8e8c82885191eaf126/spec/target-spec.md).
  Updating its verification evidence is separate signoff work.
- Future ratification of the performance rows must settle DR-004 item 7's
  stretch reading and confirm or replace DR-005's 1.25 GHz stretch.
- DR-012 records why the start-up condition was triggered.
