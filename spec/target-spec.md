# Target specification

- **Status: proposed** — no row is binding yet.
- **Date**: 2026-12-05 (drafted, issue #2)
- **Written by**: Builder agent, issue #2
- **Block**: a two-stage differential ring oscillator in current-mode logic
  with quadrature outputs, tuned coarsely by switched PMOS fingers in series
  with the loop loads and finely by tail current, on gf180mcuD.

Nothing here is binding. Ratification is a separate PR that flips this
status line, and it follows the corner results of #6 and #7. Until then a
simulation result is reported against these rows as provisional.

## How to read this file

- **Rows 0 to 8 are the README's draft table**, in the same order and with
  the same Target and Stretch wording. The columns after them say how each
  row is checked and what evidence stands behind it. Where a row's draft
  wording leaves something open, the Condition column states the proposed
  exact meaning and the row's record explains why.
- **Every row either is evidenced or says that it is not.** "Not yet
  evidenced" names the issue that will produce the evidence.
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
| 0 | Process, devices | gf180mcuD; `nfet_03v3`, `pfet_03v3`, `ppolyf_u_1k` | — | A constraint on design work, not a measurement: every PDK device in the simulated netlist is one of these three. Checked by the device survey of the exported netlists, whose `--check` mode runs in CI (`design/README.md`). | Device survey of the exported netlists and the upstream schematic, 2026-12-05 (DR-001). | DR-001 |
| 1 | Supply | 3.3 V nominal; the lower bound is set from corner evidence (issue #2) | operation down to 2.97 V | Nominal 3.3 V. The range's lower end is not yet set; its upper end is 3.63 V. The lower end is 2.97 V if every corner meets rows 3, 4 and 5 at 2.97 V, and 3.3 V if every corner meets them at 3.3 V and 3.63 V. If neither holds, the row records the shortfall and row 3 is not changed. Checked at 2.97, 3.3 and 3.63 V by the top-frequency corners (#6, #8); row 7 is checked at 3.63 V (#9). | Not yet evidenced — #6, #8, #9. | DR-002 |
| 2 | Temperature | −40 °C to 125 °C | — | The environment envelope. Evidence is recorded at −40, 25 and 125 °C, and a row holds over the envelope only if it holds at both ends. Nothing is claimed for the temperatures between those points. Checked with every corner run (#5, #6). | The 135-point matrix is exercised on a reference source: `sim/reference-oscillator/records/20261205-093221-52dcccf`, pass. The oscillator itself at −40 °C and 125 °C: not yet evidenced — #6. | DR-003 |
| 3 | Top oscillation frequency | ≥ 2.5794 GHz (2.578125 GHz + 500 ppm) at every transistor, resistor and temperature corner, extracted netlist | same with ≥ 10 % margin | At every corner, on the extracted netlist, the top frequency is at least 2.5794140625 GHz, which is 2.578125 GHz × 1.0005; the Target column rounds it to 2.5794 GHz. Stretch: at least 1.10 times the bound, 2.837355 GHz. The frequency comes from averaged zero-crossing periods after start-up and must not move by more than 129 kHz when the maximum time step is halved. An operating point counts only if it passes row 7. Checked by #6 on the two committed netlists (schematic) and by #8 (extracted). | The measurement is evidenced on a reference source: `sim/reference-oscillator/records/20261205-093221-52dcccf`, pass. The oscillator itself: not yet evidenced — #6, #8. | DR-004 |
| 4 | Tuning | continuous from the top frequency downward: adjacent coarse codes overlap in their tail-current range at every corner | continuous down to 1.25 GHz | At every corner, the frequencies reached on the lock ranges of row 5, over every coarse code that oscillates, form one unbroken interval. Its top is the corner's top frequency and it contains 2.578125 GHz. Stretch: the interval reaches down to 1.25 GHz at every corner. Applies to `vco_core_pfet_fingers`, the only committed netlist with coarse codes. Checked by the coarse-code sweep (#7). | Not yet evidenced — #7. | DR-005 |
| 5 | Tuning slope | monotonic in tail current over the range a loop would use, at every corner | — | At every corner, every coarse code that oscillates has a lock range: a connected interval of tail current on which the oscillation is sustained and the slope keeps one sign within the measurement uncertainty. The range a loop would use is the lock range. The sign is reported, not bound. Checked by #7. | Not yet evidenced — #7. | DR-006 |
| 6 | Outputs | differential quadrature: 0°/180° and 90°/270° | — | An interface statement, not a measurement: two differential pairs from the take-off nodes, nominally a quarter period apart because each of the two stages lags by that much. Not bound: phase error, amplitude, common mode, load. Amplitude is recorded with every frequency point. | Structure read from the upstream schematic (DR-007); not yet measured. | DR-007 |
| 7 | Device stress | every node inside its device's rated Vds/Vgs/Vdb, transients included | — | Over the whole transient, start-up included, every rated terminal-pair voltage of every device stays within the rating the PDK documentation gives it. The ratings and their source are recorded with the check. Checked at the highest supply and at every operating point behind a row 3 result (#9). | Not yet evidenced — #9. | DR-008 |
| 8 | Area | reported as measured; no ceiling set (upstream core is 26.87 × 121.15 µm) | — | No bound. Reported as the width and height of the bounding box, and the area, of this repo's own DRC-clean, LVS-matched layout. | Upstream core's bounding box confirmed from the GDS, 2026-12-05 (DR-009). No layout of this repo's design yet. | DR-009 |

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
| Start-up without a kick | Not in the draft. The upstream testbench starts the ring with a current pulse. | #10's first record: a latched or non-starting operating point brings a row and a design fix |
| Output amplitude, quadrature error, common mode | No stated requirement and no defined load | A consumer requirement that states the load and the swing |
| Supply current, power | Not in the draft. The tail current is swept to find the top frequency. | A current budget |
| Supply pushing | Not in the draft. No loop is in scope. | A loop requirement |
