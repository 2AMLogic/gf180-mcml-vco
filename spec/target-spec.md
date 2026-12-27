# Target specification

- **Status: RATIFIED** — rows 0 to 8 are binding as written. A change to a
  row or a bound goes through a new decision record (`README.md`).
- **Date**: 2026-12-05 (drafted, issue #2); 2026-12-27 (evidence read in, DR-011)
- **Written by**: Builder agent, issue #2
- **Block**: a two-stage differential ring oscillator in current-mode logic
  with quadrature outputs, tuned coarsely by switched PMOS fingers in series
  with the loop loads and finely by tail current, on gf180mcuD.

The rows were drafted with their bounds and no results behind them. The
records that stand behind each row were read into its Evidence column on
2026-12-27 (DR-011), and no bound moved on that evidence: a row the records
read as missed keeps its bound, and the shortfall is in its Evidence cell. A
simulation result is reported against a row only by a record under `sim/` or
`layout/` that states its corner, supply, tail current, coarse code,
measurement window and maximum time step.

## How to read this file

- **Rows 0 to 8 are the README's table**, in the same order and with
  the same Target and Stretch wording. The columns after them say how each
  row is checked and what evidence stands behind it. Where a row's draft
  wording leaves something open, the Condition column states the exact
  meaning and the row's record explains why.
- **Every row either is evidenced or says which part is not and why.** Each
  Evidence cell names the records it rests on and states whether each is at
  schematic level or on an extracted netlist. A schematic result is never
  read as meeting an extracted-netlist row. Where a part is not yet
  evidenced the cell says so; as of 2026-12-27, `main` at `8ce8718c`, no
  issue is open for any of them.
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

| # | Parameter | Target | Stretch | Condition and check | Evidence | Record |
|---|---|---|---|---|---|---|
| 0 | Process, devices | gf180mcuD; `nfet_03v3`, `pfet_03v3`, `ppolyf_u_1k` | — | A constraint on design work, not a measurement: every PDK device in the simulated netlist is one of these three. Checked by the device survey of the exported netlists, whose `--check` mode runs in CI (`design/README.md`). | Schematic level: device survey of the exported netlists and the upstream schematic, 2026-12-05 (DR-001), checked in CI. Extracted: the joined netlist holds 52 `nfet_03v3` and 16 `ppolyf_u_1k` and no other PDK device (`sim/max-frequency-joined/README.md`, What was run). | DR-001 |
| 1 | Supply | 3.3 V nominal; the lower bound is set from corner evidence (issue #2) | operation down to 2.97 V | Nominal 3.3 V. The range's lower end is not yet set; its upper end is 3.63 V. The lower end is 2.97 V if every corner meets rows 3, 4 and 5 at 2.97 V, and 3.3 V if every corner meets them at 3.3 V and 3.63 V. If neither holds, the row records the shortfall and row 3 is not changed. Checked at 2.97, 3.3 and 3.63 V by the top-frequency corners (#6, #8); row 7 is checked at 3.63 V (#9). | DR-002's rule applied to the records on `main` at `8ce8718c`: neither branch holds, so the lower end stays unset. Row 3 alone decides it, on the extracted joined netlist (`sim/max-frequency-joined/README.md`): worst corner ss, max resistors, −40 °C, 1.9283 GHz at 2.97 V, −651.1 MHz, −25.24 %, with 19 of 45 corners below the bound; 2.0512 GHz at 3.30 V, −528.3 MHz, −20.48 %, 15 of 45; 2.1662 GHz at 3.63 V, −413.2 MHz, −16.02 %, 12 of 45. Rows 4 and 5 at schematic level do not hold at every corner at any supply either (row 4, row 5). Row 7 does not hold at 3.63 V, so by DR-002 item 2 the upper end does not stand on this record and the range is left to a superseding record. The stretch is not met. Schematic orientation only: 134 of 135 corners at or above the bound on the supply-load netlist (`sim/max-frequency-supply-load/README.md`). | DR-002 |
| 2 | Temperature | −40 °C to 125 °C | — | The environment envelope. Evidence is recorded at −40, 25 and 125 °C, and a row holds over the envelope only if it holds at both ends. Nothing is claimed for the temperatures between those points. Checked with every corner run (#5, #6). | The 135-point matrix on a reference source: `sim/reference-oscillator/records/20261205-093221-52dcccf`, pass. The oscillator itself has records at −40, 25 and 125 °C at every corner: at schematic level (`sim/max-frequency-supply-load/`, `sim/max-frequency-pfet-fingers/`, `sim/coarse-code-continuity/`) and on the extracted joined netlist, which oscillates at all 135 corners, both ends of the envelope included (`sim/max-frequency-joined/README.md`). Not yet evidenced: the devices' documented operating temperature range, which DR-003 item 6 reads when a stress record states it; the stress benches' PDK sources give voltage and current limits only (`sim/device-stress-*/records/`), and no issue is open for it. | DR-003 |
| 3 | Top oscillation frequency | ≥ 2.5794 GHz (2.578125 GHz + 500 ppm) at every transistor, resistor and temperature corner, extracted netlist | same with ≥ 10 % margin | At every corner, on the extracted netlist, the top frequency is at least 2.5794140625 GHz, which is 2.578125 GHz × 1.0005; the Target column rounds it to 2.5794 GHz. Stretch: at least 1.10 times the bound, 2.837355 GHz. The frequency comes from averaged zero-crossing periods after start-up and must not move by more than 129 kHz when the maximum time step is halved. An operating point counts only if it passes row 7. Checked by #6 on the two committed netlists (schematic) and by #8 (extracted). | The record reads: not met on the extracted netlist. The bound stands. `sim/max-frequency-joined/README.md`: the joined copy of the upstream GDS, which is the supply-load ring with no coarse-code fingers, oscillates at all 135 corners and is below the bound at 46 of them, 19 of 45 at 2.97 V, 15 of 45 at 3.30 V, 12 of 45 at 3.63 V. Worst corner ss, max resistors, −40 °C, 2.97 V: 1.9283 GHz, tail current 2580.3 µA set and 693 µA delivered to a stage, amplitude 1.034 V, −651.1 MHz, −25.24 %; the same corner reads 2.0512 GHz (−20.48 %) at 3.30 V and 2.1662 GHz (−16.02 %) at 3.63 V. Time-step check (#61, same file): the worst corner's top moves +78.8 kHz from the full step to half of it, inside DR-004's 129 kHz, and +18.2 kHz from half to a quarter; `ss_res_max` as a whole does not meet it at the full step (10 of 129 points, one a top), `ff_res_min` does not at the one halving finished (all 125 counted points, up to +708.7 kHz), and the other thirteen bundles were not re-run. At 78 corners the top is the sweep's ceiling, 8192 µA, and so a lower bound. Stretch: 77 of 135 corners are below 2.837355 GHz. The upstream GDS as drawn does not oscillate at any of its 2025 points (`sim/max-frequency-extracted/README.md`). Schematic level, orientation only: 2.5670 GHz, −0.5 %, on the supply-load netlist (`sim/max-frequency-supply-load/README.md`) and 1.3183 GHz, −48.9 %, on the fingered netlist at code 0 (`sim/max-frequency-pfet-fingers/README.md`). Not yet evidenced: the fingered design has no layout, so by DR-004 item 3 its extracted-netlist check is still to come; no issue is open for that layout. | DR-004 |
| 4 | Tuning | continuous from the top frequency downward: adjacent coarse codes overlap in their tail-current range at every corner | continuous down to 1.25 GHz | At every corner, the frequencies reached on the lock ranges of row 5, over every coarse code that oscillates, form one unbroken interval. Its top is the corner's top frequency and it contains 2.578125 GHz. Stretch: the interval reaches down to 1.25 GHz at every corner. Applies to `vco_core_pfet_fingers`, the only committed netlist with coarse codes. Checked by the coarse-code sweep (#7). | The record reads: not met at schematic level. The bound stands. `sim/coarse-code-continuity/README.md`, all 135 corners on `vco_core_pfet_fingers`, every code from 0 to 31 over 46 tail currents, under the bench's provisional counting rule: at 98 corners the lock ranges leave at least one gap (33 at 2.97 V, 20 at 3.30 V, 45 at 3.63 V), 0.9 to 267.4 MHz wide; at 97 the interval does not contain 2.578125 GHz, every corner whose top is below it; read together, 119 corners fail the row and 16 pass, 14 of those with ff transistors at 2.97 V and 3.30 V. At the worst top-frequency corner, ss, max resistors, 125 °C, 2.97 V, the top is 1.3186 GHz at code 0 and the lowest frequency reached without a gap is 0.1677 GHz at code 29, past one gap of 16.3 MHz; over all corners it is 0.1107 to 1.1322 GHz. Stretch: 1.25 GHz is reached at every corner. Code 31 never oscillates. Two limits on the reading: the rule admits a decaying transient (the fast-corner ring-down in that file), and at the one corner checked halving the time step moves points by up to 1.357 MHz, above the 129 kHz that gives a slope step its sign. Not yet evidenced: the extracted netlist, since the fingered design has no layout (DR-005 item 6); no issue is open for it. | DR-005 |
| 5 | Tuning slope | monotonic in tail current over the range a loop would use, at every corner | — | At every corner, every coarse code that oscillates has a lock range: a connected interval of tail current on which the oscillation is sustained and the slope keeps one sign within the measurement uncertainty. The range a loop would use is the lock range. The sign is reported, not bound. Checked by #7. | The record reads: not met at schematic level. The row stands. Same record: at 106 corners every code from 0 to 30 has a rated lock range, a connected run of grid points with one slope sign; code 31 never oscillates and contributes nothing. At 29 corners, all at 3.63 V, code 30 oscillates only outside the PDK ratings and has no rated lock range, which DR-006's consequences read as the code failing this row there. The sign is reported per code and corner in the records. The lock ranges are inferred under the provisional counting rule and at a time step whose halving moves points by more than the 129 kHz that gives a step a sign (one corner checked), so they are the bench's reading. Not yet evidenced: the extracted netlist; no issue is open for it. | DR-006 |
| 6 | Outputs | differential quadrature: 0°/180° and 90°/270° | — | An interface statement, not a measurement: two differential pairs from the take-off nodes, nominally a quarter period apart because each of the two stages lags by that much. Not bound: phase error, amplitude, common mode, load. Amplitude is recorded with every frequency point. | Structure read from the upstream schematic (DR-007). Phase measured, schematic and extracted, with no bound (#63): `sim/quadrature-supply-load/README.md`, with the records under `sim/quadrature-joined/records/` and `sim/quadrature-mismatch-supply-load/records/`. Schematic level: on the symmetric netlist the quadrature and in-pair errors are under 0.002° at the typical point and at the worst corner. Extracted: on the joined netlist they are not zero; the quadrature error is +2.517° at tt, 25 °C, 3.30 V (`20261225-085559-d5360f2`) and +2.713° at ss, max resistors, −40 °C, 2.97 V (`20261225-085605-d5360f2`), the in-pair errors reach 8.9°, and the two pairs' amplitudes differ (0.983 and 0.809 V; 1.034 and 0.848 V), at 2580.3 µA set; halving the step moves them by at most 0.003°. Schematic level, NMOS local mismatch on, seeds 1 to 100 at the typical point (`20261225-231346-fe4b393`): quadrature error of mean +0.11° and standard deviation 1.92°. Resistor mismatch is not modelled by the PDK, and no output load is defined. | DR-007 |
| 7 | Device stress | every node inside its device's rated Vds/Vgs/Vdb, transients included | — | Over the whole transient, start-up included, every rated terminal-pair voltage of every device stays within the rating the PDK documentation gives it. The ratings and their source are recorded with the check. Checked at the highest supply and at every operating point behind a row 3 result (#9). | The ratings and their PDK sources are recorded with the checks (DR-008 item 3): GF180MCU Design Manual 14.1.2, 14.1.4.1, 14.1.4.2, 14.3 and 10.3 (HRES.11), the Electrical Parameters Specification and the Model Reference Guide (`sim/device-stress-pfet-fingers/records/`, `sim/device-stress-supply-load/records/`). The dedicated schematic benches at 3.63 V pass at their single operating points: ten records, five per netlist, at −40, 25 and 125 °C, 1.0 mA at code 0 on the fingered netlist and 1.5 mA on the supply-load netlist. The sweeps hold points outside the ratings. Schematic level, fingered netlist: 120 of 135 corners of the coarse-code sweep, and at all 45 corners at 3.63 V the take-off outputs reach 3.6367 to 3.6451 V, above the supply, which is also the rating (`sim/coarse-code-continuity/README.md`); the no-kick start-up sweep holds points outside the ratings too (`sim/startup-no-kick/records/`). Extracted, joined netlist: no rated voltage or current is exceeded at any of 2025 points, the largest being 3.368 V of Vds, 3.534 V of Vdb, 3.428 V across a resistor and 0.955 mA through one, and 45 points are marked FAIL for two readings that the record says are not stress, none of them a corner's top (`sim/max-frequency-joined/README.md`); every operating point behind a row 3 top there is inside the ratings. The GDS as drawn reads outside at every point, on its floating nodes (`sim/max-frequency-extracted/README.md`). The code 0 sweeps on both schematic netlists stay inside at every point (`sim/max-frequency-supply-load/`, `sim/max-frequency-pfet-fingers/`). | DR-008 |
| 8 | Area | reported as measured; no ceiling set (upstream core is 26.87 × 121.15 µm) | — | No bound. Reported as the width and height of the bounding box, and the area, of this repo's own DRC-clean, LVS-matched layout. | Upstream core's bounding box confirmed from the GDS, 2026-12-05 (DR-009): 26.87 × 121.15 µm. Nothing of this repo's to report yet: the joined copy of the upstream GDS is DRC clean against the 61 checked rules but not LVS-matched, 14 findings and 8 errors with 24 of the schematic's 26 devices paired (`layout/joined-loop-nodes/README.md`), so it does not meet the row's reporting condition. No issue is open for a layout of this repo's own. | DR-009 |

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

- **Sustained oscillation**: after start-up the differential output keeps
  crossing through the whole measurement window, with at least N + 1
  like-edge zero crossings after the settle time, and its differential
  amplitude over that window is recorded. N is the bench's averaged-cycle
  count. A decaying ring-down is not an oscillation: one that stops
  crossing inside the window reports no frequency and fails.
- **Frequency**: N divided by the time from the first like-edge zero
  crossing after the settle time to the (N + 1)-th, which is the mean period
  over the window (`sim/harness/oscillator.py`). Every record states the
  window, N and the maximum time step.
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
| Start-up without a kick | Not in the draft. The upstream testbench starts the ring with a current pulse. | #10's first record: a latched or non-starting operating point brings a row and a design fix. **Triggered** on #10's records (DR-012): no operating point latches, but 445 of 1215 sustain from none of five starts (`sim/startup-no-kick/README.md`). The row is not in this table yet; it comes by its own record. |
| Output amplitude, quadrature error, common mode | No stated requirement and no defined load | A consumer requirement that states the load and the swing |
| Supply current, power | Not in the draft. The tail current is swept to find the top frequency. | A current budget |
| Supply pushing | Not in the draft. No loop is in scope. | A loop requirement |
