# gf180-mcml-vco

An MCML ring VCO on the [gf180mcu](https://github.com/google/gf180mcu-pdk) open PDK,
designed by AI agents driving
[klayout-tools](https://github.com/2AMLogic/klayout-tools) and the open-source
flow — xschem + ngspice, with layout, DRC, and LVS through klayout-tools.

It is a two-stage differential ring oscillator in current-mode logic with
quadrature outputs (0°, 90°, 180°, 270°), tuned coarsely by switched PMOS
fingers in series with the load resistors and finely by tail current. The
starting point is the `tt_um_mcml_vco` design by namibj
([namibj/tt_gf-0p3_mcml](https://github.com/namibj/tt_gf-0p3_mcml), Apache-2.0),
vendored unmodified under [`upstream/`](upstream/README.md). The question this
repo exists to answer first is whether that core still reaches its target
frequency at the slowest process, resistor and temperature corner, with
layout parasitics included.

## Status

```
Area (measured, post-layout): not yet measured
Design stage: schematic-sim
```

<!-- The two fields above move only as far as the evidence recorded in this
     repository supports — see the ladder below — and are otherwise left
     alone. They are a fixed-location summary a chip-level integrator reads
     without parsing the prose below, so the keys, their spelling, and their
     order do not change.

     Area (measured, post-layout): the as-built area of a DRC-clean,
     LVS-matched layout, as a number with units (e.g. 1.059 mm²), taken from
     this repo's own committed measurement. Never a target, a plan, or an
     estimate — the ratified bound is the AREA row of the target-specification
     table below. Until a layout exists, the literal "not yet measured".

     Design stage: exactly one token, from this ladder, in order —
     spec | schematic-sim | layout-DRC-LVS-clean | extracted-verified | silicon
     — describing what this repo has produced and recorded evidence for, never
     what it is aiming at. One token; not a range, not a hedge, not prose. -->

**The extracted fingered ring reaches the row 3 target and its 10% stretch
at all 135 tested corners.** The lowest qualifying point is 2.855030887 GHz
at 2.97 V, −40 °C, slow MOS and maximum resistors, with code 0 and
5160.637 µA set. The operating supply
range remains open pending tuning and rated-range stress verification.
[Operating points and raw records](sim/top-frequency-row3/) ·
[GDS, DRC, LVS and extraction](layout/row3-core/)

The upstream project supplied the schematic, testbench and taped-out GDS.
This repository exported the schematic to SPICE. The upstream author's
own result is a single typical-corner, schematic-level sweep, taken in Xyce.
This repo's first simulation of the oscillator is recorded under
[`sim/upstream-typical-point/`](sim/upstream-typical-point/README.md): the
exported netlist at the same corner in ngspice, which reads about a fifth
slower than the upstream's figures, for a cause traced to how the two
simulators read a multi-finger PMOS device. The other records under `sim/` are the
simulation harness's own self-tests, the schematic-level checks of issues #9 and #10, and
the coarse-code sweep of issue #7 at all 135 of its corners
([`sim/coarse-code-continuity/`](sim/coarse-code-continuity/README.md)); see
[`sim/README.md`](sim/README.md).

The same netlists have since been swept at every corner of the matrix, at schematic
level ([`sim/max-frequency-supply-load/`](sim/max-frequency-supply-load/README.md) and
[`sim/max-frequency-pfet-fingers/`](sim/max-frequency-pfet-fingers/README.md)). With the loop
loads tied straight to the supply, as the upstream layout has them, the slowest corner
reads 2.5670 GHz, −0.5 % against the target; with the switched PMOS
fingers the schematic adds, it reads 1.3183 GHz, −48.9 %. Those are ngspice's
numbers for a schematic with no layout parasitics, and not a spec result: the row asks
for the extracted netlist.

Every coarse code has been swept the same way at all 135 corners
([`sim/coarse-code-continuity/`](sim/coarse-code-continuity/README.md)). At the
typical corner the inferred lock ranges form one unbroken interval
from 2.3152 GHz down to 0.1559 GHz under the provisional counting rule.
At 98 of the 135 corners the two slowest codes do not meet on
their rated ranges: at 53 of them they leave a gap of 0.9 to 35.3 MHz,
at 16 by 173 MHz and more, and at 29 of them, all at 3.63 V, the
slowest code has no rated range in the provisional sweep. At those 29
corners, code 30 has zero or one sample that passes both the counting
and stress checks. Row 4 also checks each adjacent pair, even where
the overall span is continuous.

On the extracted fingered ring, row 4 misses its target at all three
rails with typical MOS and resistors at 25 °C
([`sim/tuning-continuity-row4/`](sim/tuning-continuity-row4/README.md)). The
merged lock-interval spans hold 2.578125 GHz at 2.97, 3.30 and 3.63 V. They
run from 3.688978 GHz (load code 0, 645.0796 µA set) down to 0.951813 GHz
(load code 28, 5160.637 µA set) at 2.97 V, from 3.835919 GHz (load code 0,
5160.637 µA set) down to 1.103672 GHz (load code 28, 406.3747 µA set) at
3.30 V, and from 4.006589 GHz (load code 0, 5160.637 µA set) down to
1.566643 GHz (load code 27, 5160.637 µA set) at 3.63 V. The lock intervals
of codes 29 and 30 are apart at all three rails, and those of 28 and 29
are apart at 3.30 V and 3.63 V. An unsettled onset leaves 28–29 unresolved
at 2.97 V. At 3.63 V, code 28's onset qualifies but its neighbor was
measured over a shorter window, leaving 27–28 unresolved.

With slow MOS and maximum resistors at −40 °C, the top component at
3.63 V spans 2.055417 to 3.177223 GHz. Four adjacent pairs remain
unresolved. Only code 30 has been sampled at 2.97 and 3.30 V for this
combination. The other 129 PVT points have no lock intervals yet.
Row 4 stays open at every rail.

The GDS itself has now been read through `klt`
([`layout/upstream-extraction/`](layout/upstream-extraction/README.md),
[`sim/max-frequency-extracted/`](sim/max-frequency-extracted/README.md)). It is
clean against the 61 rules the curated DRC deck checks, but it does not
implement the schematic: LVS against the supply-load netlist reports 40 errors,
because in each stage the loop load resistors and the cross-coupled pair's gates
sit on metal-1 islands that no via joins to the stage's drain node. The
extracted netlist, parasitics included, does not sustain oscillation at any of
the 135 corners at any tail current from 64 µA to 8192 µA.

Those nodes have since been joined, with eight via-1s on a copy of the GDS --
this repository's first layout
([`layout/joined-loop-nodes/`](layout/joined-loop-nodes/README.md)). The copy
is clean against the same 61 rules and is the supply-load ring as a netlist:
LVS pairs 24 of that schematic's 26 devices, and the eight errors that remain
are the tile's own, its doubled bias mirrors and its tied-off devices. Its
extracted netlist, parasitics included, oscillates at every one of the 135
corners ([`sim/max-frequency-joined/`](sim/max-frequency-joined/README.md)) and
is slower than the schematic at every one: the top frequency drops by 23.1 %
to 26.4 %, median 24.5 %. At the worst corner, ss transistors with the highest
resistors at −40 °C and 2.97 V, it reads 1.9283 GHz, a margin of −651.1 MHz,
−25.24 % against 2.5794 GHz in the original sweep. The finer-step reading
is 1.928441 GHz. These are sampled tops for the joined supply-load layout.
Row 3 requires the fingered design's extraction. The wiring capacitance
accounts for most of the measured drop, followed by the single-finger
devices' junction areas.

Deliberately not being built yet:

- **A phase-locked loop around the oscillator.** It waits on the open-loop
  tuning range being shown across corners.
- **A jitter or phase-noise claim.** No row below sets one, and none is made
  until a bench measures it.
- **A divider or output buffer** to bring the clock off-die. The upstream
  repository has test benches for these; they are not vendored here.

## Built agent-native

Every specification, decision record, testbench, and line of documentation in
this repo is produced by AI agents working from a specification and an
append-only evidence trail. Each claim traces to a recorded result. Where the
agents hit friction with the open-source tooling — most often
[klayout-tools](https://github.com/2AMLogic/klayout-tools) — that friction gets
filed as a public issue against the tool itself, so the fix benefits everyone
using gf180mcu, not just this repo.

## Target specification

| Parameter | Target | Stretch | Status on merge |
|---|---|---|---|
| Process, devices | gf180mcuD; `nfet_03v3`, `pfet_03v3`, `ppolyf_u_1k` | — | RATIFIED |
| Supply | 3.3 V nominal; the lower bound is set from corner evidence (issue #2) | operation down to 2.97 V | proposed |
| Temperature | −40 °C to 125 °C | — | RATIFIED |
| Top oscillation frequency | ≥ 2.5794 GHz (2.578125 GHz + 500 ppm) at every transistor, resistor and temperature corner, extracted netlist | same with ≥ 10 % margin | proposed |
| Tuning | continuous from the top frequency downward: adjacent coarse codes overlap in their tail-current range at every corner | continuous down to 1.25 GHz | proposed |
| Tuning slope | monotonic in tail current over the range a loop would use, at every corner | — | proposed |
| Outputs | differential quadrature: 0°/180° and 90°/270° | — | RATIFIED |
| Device stress | every node inside its device's rated Vds/Vgs/Vdb, transients included | — | proposed |
| Area | reported as measured; no ceiling set (upstream core is 26.87 × 121.15 µm) | — | RATIFIED |

The table is a summary. [`spec/target-spec.md`](spec/target-spec.md) repeats
its Target and Stretch columns word for word and adds, for each row, the
condition it is checked under, the evidence behind it and the decision record
that justifies it. The operating supply range is unresolved. The joined
extraction records frequency shortfalls for the supply-load layout. The
fingered design has [qualified row 3 settings](sim/top-frequency-row3/) on its
own extraction. Tuning coverage and slope checks on that layout remain open.
[Slope samples](sim/tuning-slope-row5/) cover all codes at one of the 45
process, resistor and temperature combinations on each rail, and at a
second combination on the 3.63 V rail.

On merge, rows 0, 2, 6 and 8 bind the device set, sampled temperature
envelope, output interface and area-reporting method. DR-003 requires the
temperature row to narrow through a superseding record if the devices'
documented operating ranges are narrower. The supply, frequency, tuning,
slope and stress rows remain proposed. The recorded misses and repair issues
are listed in [DR-011](spec/decision-records/DR-011-evidence-read-into-the-rows.md).

Ratification requires independent EE and market reviews at the current PR head,
operator ratification and a green `2am/ratification` status. A change to
a binding row or bound requires a new decision record. See
[`CLAUDE.md`](CLAUDE.md) and [`spec/README.md`](spec/README.md).

## Repo layout

```
design/        schematics (xschem)
layout/        GDS + DRC/LVS reports (klayout-tools driven)
measurements/  silicon characterization (empty until tape-out)
sim/           analog testbenches + PVT corner results
spec/          ratified spec + decision records
upstream/      the vendored upstream design, unmodified, with its provenance
WORK_LOG.md    merged PRs and closed issues, by date (maintained by the Guide role)
WORK_PLAN.md   backlog snapshot from GitHub label state (maintained by the Guide role)
```

## License

Apache License 2.0 — see [LICENSE](LICENSE). The files under `upstream/` are
by namibj, also under Apache License 2.0; see [`upstream/README.md`](upstream/README.md).
