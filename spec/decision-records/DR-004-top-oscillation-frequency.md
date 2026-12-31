# DR-004: Top oscillation frequency

- **Status: proposed**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 3, Top oscillation frequency

## Context

The number is the upstream author's stated goal: a core that reaches
2.578125 GHz plus about 500 ppm across process, voltage and temperature. The
only result behind it is the upstream author's single typical-corner,
schematic-level sweep in Xyce, read from a plot: about 2.9 GHz near 0.8 mA of
tail current, with the cycles counted between 20 ns and 50 ns. It is not a
result of this repo and it says nothing about the slow corners, which is
where this row is decided. This repo has recorded no simulation of the
oscillator itself (main `a3aa7a0`, 2026-12-05).

## Decision

1. **Bound.** At every corner the top frequency is at least
   2.5794140625 GHz, which is 2.578125 GHz × (1 + 500 × 10⁻⁶). The Target
   column's 2.5794 GHz is this number rounded; the exact product is the
   bound.
2. **Quantity.** The top frequency of a corner is the highest frequency of a
   sustained oscillation at that corner, over every coarse code and every
   tail current, measured on the 0°/180° differential output (`clk_0` and
   `clk_2` in the committed netlists) from averaged zero-crossing periods
   after start-up. The amplitude, tail current and coarse code of the point
   are recorded with it.
3. **Netlist.** Extracted. The row is met only on the extracted netlist of
   the layout that implements the design. A schematic-level result is
   orientation and is reported as such. Of the two committed netlists
   (`design/README.md`), `vco_core_supply_load` is the one the upstream
   layout implements, and `vco_core_pfet_fingers` has no layout yet.
4. **Measurement.** A frequency measurement must pass all three checks.

   - Count at least N + 1 rising zero crossings after settling within the
     stated window. Use the unshifted differential output in the whole
     window and its final quarter. A rising crossing goes from negative to
     positive. If samples land on zero between those signs, count one
     crossing at the last zero sample. Starting at the last rising crossing,
     take the contiguous complete periods in the final quarter, each with
     differential half peak-to-peak of at least 1 mV. Stop at the first
     period below the floor and require at least two periods in the run.
     Every period in the run must be within one maximum time step of the
     last one, and their half peak-to-peak values may spread by no more than
     1 % of the largest. If either check fails, the point is unresolved.
     Use only the last N periods (or all, if fewer) for the mean period,
     frequency and crossing timestamps. The final crossing must be within
     the last period plus one maximum time step of the window's end. Record
     the quarter's half peak-to-peak. Extend the window if too few late
     cycles fit. At the lowest steady frequency of interest, allow at
     least N + 1 periods across the whole window and three periods in its
     final quarter, so both crossing counts can be met at any phase.
   - Repeat the point at half the maximum time step. The measured frequency
     must change by less than 129 kHz.
   - Check the bench against a source of known frequency. Its bias must be
     below 129 kHz.

   129 kHz is one tenth of the 500 ppm allowance, which is 1.289 MHz. Compare
   the unrounded finer-step frequency with the exact bound. If the measured
   uncertainty spans the bound, record the point as unresolved and refine
   the measurement before using it to establish attainment. The
   reference-source check uses the simulation harness's own
   tolerance of 50 ppm at 2.578125 GHz, which is the same 129 kHz (`sim/reference-oscillator/testbench/tb.json`).
5. **Valid operating points.** A point counts toward the top frequency only
   if it passes row 7. A frequency reached by exceeding a rating is a
   failing result.
6. **Corners.** Every corner of DR-003, at the supplies inside row 1's
   range.
7. **Stretch.** At every corner the top frequency is at least 1.10 times the
   bound, which is 2.837355 GHz. The draft's "10 % margin" is read as 10 %
   of the bound. If it was meant as 10 % of the nominal frequency, the
   stretch is 2.835938 GHz; the two readings differ by 1.4 MHz, and the
   review should say which is meant.

## Arithmetic

- 2.578125 GHz is 165/64 GHz.
- 2.578125 GHz × 1.0005 = 2.5794140625 GHz. The rounded figure 2.5794 GHz is
  14 kHz, or 5.5 ppm, below it.
- 2.578125 GHz × 500 × 10⁻⁶ = 1.289 MHz; a tenth of that is 129 kHz.
- 2.5794140625 GHz × 1.10 = 2.837355 GHz; 2.578125 GHz × 1.10 = 2.835938 GHz.

## Evidence recorded

The measurement's self-test is landed and passing:
`sim/reference-oscillator/records/20261205-093221-52dcccf.md` (main
`a3aa7a0`, 2026-12-05) passed at all 135 points of the corner matrix on an
ideal source, and `sim/harness/oscillator.py` records that the method read
17 ideal sources between 2.50 and 2.66 GHz to within 0.26 ppm at 80 time
steps per cycle and 3.1 ppm at 20. Both meet the 129 kHz reference-source
tolerance in item 4. That record used the historical whole-window counter and
stands for coverage of the corner matrix. The current late-cycle estimator is
checked at 2.5794140625 GHz at two time steps (2.4 and 1.2 ps) by
`test_the_late_frequency_averages_up_to_the_configured_count_near_the_bound`
in `sim/tests/test_startup.py`, within the same 129 kHz. Each deciding DUT
point also needs a late-cycle check and a half-step repeat. [DR-011](DR-011-evidence-read-into-the-rows.md#frequency-evidence)
records the later DUT sweeps and the limits of their historical counting rule.

## Alternatives considered

- **Make 2.5794 GHz the bound.** Not chosen. It is 5.5 ppm below the exact
  product. With the exact value stated there is one number, not two.
- **Accept schematic-level results for this row.** Not chosen. The row's own
  condition says extracted, and the question this repo exists to answer
  includes what the layout costs.
- **Set the bound from the upstream author's result**, about 2.9 GHz at the
  typical corner. Not chosen. The target is the need, not the design.
- **Relax the bound if the worst corner misses it.** Not chosen. The
  repository's rules forbid it; the record states the shortfall instead.
- **A tail-current ceiling in this row.** Not chosen. The draft sets none,
  and row 7 bounds the operating points instead. A current budget is listed
  under rows not in the specification.
- **No measurement requirement**, leaving "independent of the time step" to
  the bench. Not chosen. A 500 ppm allowance is 1.3 MHz, and a row cannot be
  graded by a measurement that moves by more than that.

## Consequences

- #6 and #8 carry the time-step check and the amplitude in every point. #9
  covers every operating point behind a top-frequency result.
- One sustained, stress-qualified point at or above the bound, with the
  measurement checks in item 4, establishes attainment at that corner.
  A shortfall requires a bound on the maximum over eligible codes and
  currents. A below-bound value at the last sampled current leaves the
  maximum open. DR-011 records how to treat older sweeps.
- #6 runs on both committed netlists, so the difference between them is
  the fingers' cost at the schematic level before any layout exists.
- The row can fail only when the extracted netlist of the fingered design
  exists. The only layout today is the upstream one, without the fingers;
  #8's extracted results describe that layout and bound what parasitics cost
  there, not this row's final check.
- If the worst corner misses the bound, the rest of the work on this design
  is in question. That is why this row comes first.
