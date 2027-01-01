# Target specification

- **Status: partial ratification.** Rows 0, 2, 6 and 8 are marked **RATIFIED**
  to take effect on merge after the required reviews and operator ratification.
  Rows 1, 3, 4, 5 and 7 remain **proposed**. Row 2 sets the sampled test envelope.
- **Date**: 2026-12-05 (drafted, issue #2); 2026-12-27 (evidence read in, DR-011)
- **Written by**: Builder agent, issue #2
- **Block**: a two-stage differential ring oscillator in current-mode logic
  with quadrature outputs, tuned coarsely by switched PMOS fingers in series
  with the loop loads and finely by tail current, on gf180mcuD.

The rows were drafted with their bounds and no results behind them. The
records that stand behind each row were read into its Evidence column on
2026-12-27 (DR-011). The Evidence column gives the netlist, measured
shortfalls and outstanding checks. A simulation result is reported against
a row only by a record under `sim/` or `layout/` that states its corner,
supply, tail current, coarse code, measurement window and maximum time step.

## How to read this file

- **Rows 0 to 8 are the README's table**, in the same order and with
  the same Target and Stretch wording. The columns after them say how each
  row is checked and what evidence stands behind it. Where a row's draft
  wording leaves something open, the Condition column states the exact
  meaning and the row's record explains why.
- **Every row either is evidenced or says which part is not and why.** Each
  Evidence cell names the records it rests on and states whether each is at
  schematic level or on an extracted netlist. Extracted-netlist rows
  require evidence from the matching layout. The cells also name the
  checks still owed.
- **A row is a target, not a result.** Nothing in this file says the design
  meets a row. That is claimed only by an evidence record that states its
  corner, supply, tail current, coarse code, measurement window and maximum
  time step.
- **One corner** is one point of MOS process {tt, ss, ff, sf, fs} × resistor
  {typical, min, max} × temperature {−40, 25, 125} °C × supply {2.97, 3.3,
  3.63} V: 135 points, the matrix the simulation harness runs
  (`sim/README.md`). A row that says "every corner" fails if one point
  fails.

## Rows

| # | Parameter | Target | Stretch | Condition and check | Evidence | Record | Status on merge |
|---|---|---|---|---|---|---|---|
| 0 | Process, devices | gf180mcuD; `nfet_03v3`, `pfet_03v3`, `ppolyf_u_1k` | — | A constraint on design work, not a measurement: every PDK device in the simulated netlist is one of these three. Checked by the device survey of the exported netlists, whose `--check` mode runs in CI (`design/README.md`). | Schematic level: device survey of the exported netlists and the upstream schematic, 2026-12-05 (DR-001), checked in CI. Extracted: the joined netlist holds 52 `nfet_03v3` and 16 `ppolyf_u_1k` and no other PDK device (`sim/max-frequency-joined/README.md`, What was run). | DR-001 | RATIFIED |
| 1 | Supply | 3.3 V nominal; the lower bound is set from corner evidence (issue #2) | operation down to 2.97 V | Nominal 3.3 V. The operating range stays open until row 7 holds at 3.63 V and every process, resistor and temperature corner meets rows 3–5 at every included test supply. For a 2.97 V lower end, qualify 2.97, 3.30 and 3.63 V. For a 3.30 V lower end, qualify both 3.30 and 3.63 V. Report shortfalls by supply while the range is open. See DR-002. | The operating range and the 2.97 V stretch remain unresolved. The fingered design needs qualified results for rows 3, 4 and 5. The schematic fingered sweep records stress excursions at all 45 corners at 3.63 V (row 7), so DR-002 item 2 leaves the range to a superseding record. For the extracted joined supply-load layout, the worst sampled tops at the finer step (ss, max resistors, −40 °C) are 1.928441 GHz at 2.97 V (−651.0 MHz, −25.24 %), 2.051272 GHz at 3.30 V (−528.1 MHz, −20.48 %) and 2.166387 GHz at 3.63 V (−413.0 MHz, −16.01 %). The full-step sweep has 19, 15 and 12 of 45 sampled tops below the target at those supplies, respectively. See [joined frequency sweep and time-step check](../sim/max-frequency-joined/README.md#the-time-step-check) and the qualification limits in row 3. | DR-002 | proposed |
| 2 | Temperature | −40 °C to 125 °C | — | The sampled test envelope is −40, 25 and 125 °C. A row must hold at both endpoints to hold over the tested envelope. This row defines simulation coverage. Qualifying an operating temperature range requires the documented device range comparison in DR-003 item 6. If the documented range is narrower, the row narrows through a superseding record. | The [reference-source self-test](../sim/reference-oscillator/records/20261205-093221-52dcccf.md) passes at all 135 points. The oscillator was tested at all three temperatures in the [supply-load](../sim/max-frequency-supply-load/README.md) and [fingered](../sim/max-frequency-pfet-fingers/README.md) schematic runs and on the [joined](../sim/max-frequency-joined/README.md) and [fingered](../sim/top-frequency-row3/corners.csv) extractions. The [device comparison](../sim/README.md#electrical-limits-and-operating-temperatures) found typical chip design guidance for −40 °C to 125 °C and model characterization data. None of the three DR-001 devices has explicit operating endpoints in the sources checked. Their common rated range remains unresolved (DR-003 item 6, [DR-013](decision-records/DR-013-temperature-and-stress-evidence.md)). | DR-003 | RATIFIED |
| 3 | Top oscillation frequency | ≥ 2.5794 GHz (2.578125 GHz + 500 ppm) at every transistor, resistor and temperature corner, extracted netlist | same with ≥ 10 % margin | At every corner the extracted fingered design must reach at least 2.5794140625 GHz (2.578125 GHz × 1.0005) at a sustained operating point that passes row 7. The maximum is over coarse code and tail current. Stretch is 1.10 times the bound (2.837355 GHz). Measure averaged zero-crossing periods after start-up and verify that halving the maximum time step moves the deciding point by less than 129 kHz. The reference-source self-test must meet the same limit. Compare the unrounded finer-step reading with the exact bound. If the measurement uncertainty spans the bound, the point is unresolved. See DR-004. | Open. The fingered design has [schematic measurements](../sim/max-frequency-pfet-fingers/README.md) and awaits extraction. The [joined supply-load extraction](../sim/max-frequency-joined/README.md) has 46 of 135 sampled maxima below the bound, including 21 at the current ceiling. Its stress coverage is partial (row 7). [DR-011](decision-records/DR-011-evidence-read-into-the-rows.md#frequency-evidence) gives the sweep limits and time-step results. | DR-004 | proposed |
| 4 | Tuning | continuous from the top frequency downward: adjacent coarse codes overlap in their tail-current range at every corner | continuous down to 1.25 GHz | At each corner on the extracted fingered design, the lock-range frequency spans of each numerically adjacent pair of codes with lock ranges must share a frequency. The union of all lock-range spans must also form a single interval that starts at the corner's row 3 top and contains 2.578125 GHz. For the stretch, that interval must also contain 1.25 GHz. A code with no rated lock range contributes no span. See DR-005 and row 5. | The [fingered schematic sweep](../sim/coarse-code-continuity/README.md#result-one-line-per-corner) gives provisional lock ranges at all 135 corners. The union is gapped at 98 corners and the top interval misses 2.578125 GHz at 97. Of the 16 corners with an ungapped union containing nominal, 7 have an adjacent pair with no shared frequency. Across the 135 corners, 9 meet both sampled checks and 126 miss at least one. The 9 split into 2 at 2.97 V and 7 at 3.30 V. At ff, low resistors, −40 °C, 2.97 V, code 23 ends at 1.097488 GHz and code 24 starts at 1.155785 GHz even though the union is continuous through nominal. The smallest individual union gap is 0.1948 MHz. At the slowest sampled corner (ss, high resistors, 125 °C, 2.97 V, code 0 at 456 µA), the interval from 1.3186 GHz ends at 0.1677 GHz immediately above the 16.3 MHz gap down to 0.1514 GHz. The top interval contains 1.25 GHz in all 135 sampled readings, an observation about the interval alone. Qualification requires fingered extraction, late-window persistence and time-step-converged slope signs (row 5). | DR-005 | proposed |
| 5 | Tuning slope | monotonic in tail current over the range a loop would use, at every corner | — | On the extracted fingered design at each corner, every oscillating code must have a rated lock range. That is a connected, nonzero interval of tail current on which the oscillation is sustained and the slope keeps one sign within measurement uncertainty. Report the sign. See DR-006. | The [fingered schematic sweep](../sim/coarse-code-continuity/README.md#how-a-corner-is-read) infers lock ranges for codes 0–30 at 106 corners under the provisional counting rule. At the other 29 corners, all at 3.63 V, code 30 has no inferred rated interval. Of those 29 corners, 18 have zero samples passing the counting and stress checks and 11 have one at 8 µA. One sample cannot establish a slope. Code 31 has no oscillating sample. In the [fast-corner replay](../sim/coarse-code-continuity/README.md#fast-corner-ring-down), code 6 at 45.25483 µA is counted despite amplitude decaying from 1.716 mV to 0.190 µV. Halving the step moves a measured frequency by up to 1.357 MHz and changes an adjacent-point difference by up to 219 kHz against the 129 kHz sign threshold. Rows 4 and 5 need a late-window persistence check and converged slope signs at the deciding points on the extracted fingered design. | DR-006 | proposed |
| 6 | Outputs | differential quadrature: 0°/180° and 90°/270° | — | Two differential take-off pairs with nominal phases a quarter period apart. The row specifies the pairs and their nominal phases only. An interoperating circuit needs separate limits for swing, common mode, load and phase error. See the cited records for observed swing and phase at their stated conditions. | Structure read from the upstream schematic (DR-007). Phase measured, schematic and extracted, with no bound (#63): `sim/quadrature-supply-load/README.md`, with the records under `sim/quadrature-joined/records/` and `sim/quadrature-mismatch-supply-load/records/`. Schematic level: on the symmetric netlist the quadrature and in-pair errors are under 0.002° at the typical point and at the worst sampled top-frequency corner. Extracted: on the joined netlist they are not zero; the quadrature error is +2.517° at tt, 25 °C, 3.30 V (`20261225-085559-d5360f2`) and +2.713° at ss, max resistors, −40 °C, 2.97 V (`20261225-085605-d5360f2`), the in-pair errors reach 8.9°, and the two pairs' amplitudes differ (0.983 and 0.809 V; 1.034 and 0.848 V), at 2580.3 µA set; halving the step moves them by at most 0.003°. Schematic level, NMOS local mismatch on, seeds 1 to 100 at the typical point (`20261225-231346-fe4b393`): quadrature error of mean +0.11° and standard deviation 1.92°. Resistor mismatch is not modelled by the PDK, and no output load is defined. | DR-007 | RATIFIED |
| 7 | Device stress | every node inside its device's rated Vds/Vgs/Vdb, transients included | — | Throughout the transient, including start-up, every rated terminal-pair voltage and current must stay within its documented PDK limit. For MOSFETs this includes gate-to-bulk voltage and source-to-body forward bias. Record the ratings and their sources. Check the highest tested supply and every operating point used for row 3. See DR-008. | The [extracted fingered ring](../layout/row3-core/README.md) passes all 788 electrical checks over 0–41 ns, including start-up and the kick, at both accepted steps for [one setting per corner](../sim/top-frequency-row3/corners.csv). That covers 45/45 at each of 2.97, 3.30 and 3.63 V. Minimum margins at 3.63 V include 32.322 mV gate to bulk and 16.015 mV resistor terminal to substrate. [DR-013](decision-records/DR-013-temperature-and-stress-evidence.md) traces the margins and earlier failures. Stress across tuning intervals (#122) and the DR-002 supply range remain open. The [fingered schematic sweep](../sim/coarse-code-continuity/README.md#result-one-line-per-corner) had excursions at 120 of 135 corners under the provisional counter, including all 45 at 3.63 V. The [revision 2 extraction](../sim/top-frequency-rev2/README.md) failed gate-to-bulk checks at all 45 upper-rail settings. The [joined supply-load tops](../sim/max-frequency-joined/README.md#the-worst-of-every-rating-quantity-over-all-points) passed only partial checks that omitted Vgb and source-to-body forward bias. | DR-008 | proposed |
| 8 | Area | reported as measured; no ceiling set (upstream core is 26.87 × 121.15 µm) | — | No bound. Reported as the width and height of the bounding box, and the area, of this repo's own DRC-clean, LVS-matched layout. | Upstream core's bounding box confirmed from the GDS, 2026-12-05 (DR-009): 26.87 × 121.15 µm. Nothing of this repo's to report yet: the joined copy of the upstream GDS is DRC clean against the 61 checked rules but not LVS-matched, 14 findings and 8 errors with 24 of the schematic's 26 devices paired (`layout/joined-loop-nodes/README.md`), so it does not meet the row's reporting condition. The matching fingered layout is tracked in [#120](https://github.com/2AMLogic/gf180-mcml-vco/issues/120). | DR-009 | RATIFIED |

## Where the numbers come from

- **Row 3**: the upstream author's stated goal, a core that reaches
  2.578125 GHz plus about 500 ppm across process, voltage and temperature.
  The bound is the exact product; DR-004 has the arithmetic.
- **Row 1**: the upstream author's proposed minimum of no less than 3.3 V,
  and 2.97 V, which is 3.3 V less 10 %.
- **Row 2 and the corner set**: the envelope the corner matrix of #3 and #6
  samples.
- **Row 4 stretch**: a round figure the draft chose. No requirement in this
  repo derives it; DR-005 says so.
- **Row 8**: the upstream layout, measured from the vendored GDS (DR-009).
- **Row 3's 129 kHz**: one tenth of the 500 ppm allowance, a measurement
  requirement DR-004 proposes for review.

Rows 0, 5 and 7 carry no number. Row 6's angles state the interface; they
are not a bound on phase error.

## Definitions

- **Sustained oscillation for rows 3–5.** Let the measurement window start
  after settling and end at the stated stop time. Count at least N + 1
  rising zero crossings of the differential output within that window.
  Starting from the last rising crossing in the final quarter, count
  backward through complete periods with differential half peak-to-peak
  of at least 1 mV. Stop at the first period below the floor.
  Every above-floor period in that contiguous
  run back through the final quarter must be settled: each within one
  maximum time step of the last period, and their differential half
  peak-to-peak values spread by no more than 1 % of the largest.
  A changing rate or envelope leaves the point unresolved. The run must
  contain at least two periods, and its last crossing must be within the
  last period plus one maximum time step of the window's end. Record the final quarter's half peak-to-peak
  for every point. Extend a window too short to resolve the late cycles
  before classifying the operating point.
  DR-004 specifies the measurement and DR-011 gives the disposition of
  records taken with the historical counter.
- **Frequency.** Use the first and last rising crossings of the last N
  periods (or all, if fewer) of the qualifying run. With M periods between them and Δt seconds between those crossings,
  the mean period is Δt/M seconds and the frequency is M/Δt hertz. Every
  record states the window, N and the maximum time step.
- **Top frequency of a corner**: the highest frequency of a sustained
  oscillation at that corner, over every coarse code and tail current, at
  operating points that pass row 7.
- **Coarse code**: the 5-bit setting of the switched PMOS load fingers,
  five binary-weighted fingers on each side of the loop load: 32 codes. A bit
  of 0 turns its fingers on and a bit of 1 turns them off, so code 0 turns
  every finger on and code 31 leaves the loop loads with no path to the
  supply (`design/README.md`). Which code gives the top frequency is a
  result, not an input.
- **Tail current**: the loop tail current a bench programs through the
  bias mirror that `design/README.md` describes. The exported ring takes
  gate voltages and generates no bias of its own. A record states the
  programmed tail current and the actual current in the stage's tail device.
- **Lock range**: see row 5.
- **The two committed netlists** (`design/netlist/`): `vco_core_pfet_fingers`,
  the upstream schematic as drawn, and `vco_core_supply_load`, the circuit
  the upstream layout implements, with the loop loads tied to the supply and
  no fingers. Only the first has coarse codes; only the second has a layout.
- **Extracted netlist**: the simulated circuit with parasitic capacitances,
  and resistances where the extractor supplies them, taken from the layout
  that implements it.

## Rows not in this specification

| Absent row | Why it is absent | What would bring it in |
|---|---|---|
| Period jitter, phase noise | No stated requirement, no bench, no derivation (DR-010) | The three conditions DR-010 lists |
| Start-up without a kick | Not in the draft. The upstream testbench starts the ring with a current pulse. | #10's first record: a latched or non-starting operating point brings a row and a design fix. **Triggered** on #10's records (DR-012) by 46 of 1215 operating points that come to rest from all five starts, at the take-off output (`sim/startup-no-kick/README.md`). The bench's 21-crossing criterion rejects 445, but it cannot count below 500 MHz, so the other 399 (code 30) are unclassified. The bench does not read the loop nodes, so internal latching is not ruled out. The row is not in this table yet; it comes by its own record. |
| Output amplitude, quadrature error, common mode | No stated requirement and no defined load | A consumer requirement that states the load and the swing |
| Supply current, power | Not in the draft. The tail current is swept to find the top frequency. | A current budget |
| Supply pushing | Not in the draft. No loop is in scope. | A loop requirement |
