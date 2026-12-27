# max-frequency-extracted

The upstream layout as extracted, with parasitics, under the measurement of the
maximum-frequency benches (issue #8): `upstream/gds/tt_um_mcml_vco.gds`
through `klt extract --parasitics` at the pinned `klt`, swept over the same
fifteen tail currents as [`max-frequency-supply-load`](../max-frequency-supply-load/README.md)
at each of the 135 corners of the matrix. That bench is the schematic the
layout is said to implement; this one is the layout as drawn.

**In two lines.** The extracted netlist does not sustain oscillation at any
corner: of 2025 points, none, with a largest differential amplitude of 1.02 pV
and a largest tail current delivered to a stage of 7.0 × 10⁻¹⁷ A. The cause is
the layout's connectivity, not its parasitics: as the extraction and the LVS
show ([`layout/upstream-extraction/`](../../layout/upstream-extraction/README.md)),
in each stage the loop load resistors and the gates of the cross-coupled pair
sit on metal-1 islands that no via joins to the drain node, so the drain node
has no path to the supply and no tail current can flow. **The frequency change
from schematic to extracted has no number at any corner, and no worst-corner
margin can be stated on the extracted netlist.**

The active [testbench](testbench/tb.json) uses a 20–48 ns window and the
late-cycle counter. Its 41–48 ns final quarter can fit two complete periods
of a steady 500 MHz signal at any phase. The results below use the windows
and counter in their frozen records.

## The records

| Record | Points | What it is |
|---|---|---|
| [`20261207-003455-45c2ac6`](records/20261207-003455-45c2ac6.md) | 675 | **Part of the sweep: `tt`, `ff_res_min`, `ff_res_max`, `ss_res_min`, `ss_res_max`** at every temperature and supply, over fifteen tail currents. It holds the schematic's slowest corner, `ss_res_max`. |
| [`20261207-003458-45c2ac6`](records/20261207-003458-45c2ac6.md) | 270 | **Part of the sweep: `ff` and `ss` with typical resistors** at every temperature and supply, over fifteen tail currents. |
| [`20261207-003457-45c2ac6`](records/20261207-003457-45c2ac6.md) | 270 | **Part of the sweep: `fs` and `sf` with typical resistors** at every temperature and supply, over fifteen tail currents. |
| [`20261207-041641-45c2ac6`](records/20261207-041641-45c2ac6.md) | 270 | **Part of the sweep: `res_min`, `res_max`** (`tt` with low and high resistors) at every temperature and supply, over fifteen tail currents. |
| [`20261207-041639-45c2ac6`](records/20261207-041639-45c2ac6.md) | 270 | **Part of the sweep: `fs_res_min`, `fs_res_max`** at every temperature and supply, over fifteen tail currents. |
| [`20261207-041640-45c2ac6`](records/20261207-041640-45c2ac6.md) | 270 | **Part of the sweep: `sf_res_min`, `sf_res_max`** at every temperature and supply, over fifteen tail currents. |

All were taken on 2026-12-07 on the Spot batch fleet, ngspice-47 against
gf180mcuD at open_pdks `f6eeac7`, with the same manifest, the same fragment
and the same DUT (sha256 `50815315224ca462…`), and each states its window,
time step, delivered tail currents and the worst terminal-pair voltage of every
one of the 68 devices over the whole transient. Together they hold all 2025
points: 135 corners over 15 tail currents. Every record's status is `fail`,
because every point reads outside the PDK ratings (below).

At the time of these runs the batch fleet ran a deck-list job two units at a
time under a one-hour ceiling, so the matrix was run as six jobs. An earlier attempt at the last six
bundles as one 810-point job did not run and left no record; the three
270-point jobs above replaced it.

To append a record, from `sim/`:

```
python3 -m harness.cli run max-frequency-extracted --corners tt,ff_res_min,ff_res_max,ss_res_min,ss_res_max \
    --subset-reason "<why>" --backend batch --wait-for-capacity 600
python3 -m harness.cli run max-frequency-extracted --corners ff,ss --subset-reason "<why>" --backend batch --wait-for-capacity 600
python3 -m harness.cli run max-frequency-extracted --corners fs,sf --subset-reason "<why>" --backend batch --wait-for-capacity 600
python3 -m harness.cli run max-frequency-extracted --corners res_min,res_max --subset-reason "<why>" --backend batch --wait-for-capacity 600
python3 -m harness.cli run max-frequency-extracted --corners fs_res_min,fs_res_max --subset-reason "<why>" --backend batch --wait-for-capacity 600
python3 -m harness.cli run max-frequency-extracted --corners sf_res_min,sf_res_max --subset-reason "<why>" --backend batch --wait-for-capacity 600
```

`python3 sim/max-frequency-extracted/diagnostics/schematic_against_extracted.py`
prints the two tables of this page from the records; it writes nothing.

## What was run

| | |
|---|---|
| DUT | [`tt_um_mcml_vco.extracted.spice`](../../layout/upstream-extraction/tt_um_mcml_vco.extracted.spice): the parasitic-annotated netlist of the tile as `klt extract` wrote it at commit `046ba746`, renamed for ngspice and otherwise unchanged card for card |
| Devices | 52 `nfet_03v3` and 16 `ppolyf_u_1k`: the two stages, the tile's own bias mirrors, its tied-off devices |
| Parasitics | 277 series resistors, 45 capacitors to the substrate node and 30 coupling capacitors, a lumped R and C per net |
| Sweep, corners | The schematic bench's: fifteen tail currents from 64 µA to 8192 µA, fifteen transistor × resistor bundles at −40, 25 and 125 °C and 3.3 V ± 10 % |
| Measurement | The schematic bench's: 10 averaged rising zero-crossing periods of `v(clk_0_p) − v(clk_0_n)` from the first crossing after 20 ns, amplitude half the peak-to-peak between 20 ns and 40 ns, a 2.403846153 ps time step to 41 ns |
| A sustained point | At least 11 rising zero crossings inside the window and a differential amplitude of at least 1 mV; a point that is not sustained is recorded with its amplitude and its `clk_freq` reads −1 |

The method is [`max-frequency-pfet-fingers`](../max-frequency-pfet-fingers/README.md)'s
and is stated there. From [`max-frequency-supply-load`](../max-frequency-supply-load/README.md)
this bench differs only where the layout makes it differ:

- **The DUT is the tile as extracted**, with the bias mirrors it carries on
  chip: one diode-connected device per stage on each bias line, two in
  parallel. **Each bias source therefore pushes twice the schematic bench's
  current**, `2 * tail_current` into `ua[1]` and twice the take-off current
  into `ua[0]`, so `tail_current` keeps its meaning, the current a stage's loop
  tail is set to. Two measurements record what each stage is delivered.
- **The start-up kick is applied across stage 2's cross-coupled gates**, the
  nearest pins to where the schematic bench kicks, because the ring's nodes are
  not pins of the tile. It is the schematic bench's pulse, 5 µA for 80 ps at
  1 ns. On the schematic those gates sit behind the tail current; here each
  sits behind a 4 kΩ loop load.
- **The four 1 GΩ resistors are left out.** The tile has no pin for the loop
  nodes they tie.
- **The tile's 21 unused pins** carry nothing inside the tile but parasitics
  and are tied to ground.
- **The `stress` block covers all 68 extracted devices**, each against its PDK
  rating over the whole transient, start-up and kick included (DR-008).

## Result: no corner oscillates

**Since recorded (2026-12-08).** The layout with the eight nodes joined now
exists and oscillates: [`max-frequency-joined`](../max-frequency-joined/README.md)
runs this bench's sweep and measurement on its extracted netlist and tabulates
the frequency change from the schematic netlist to it, corner by corner. The
records below stand as the reading of the layout as drawn.

**Of 2025 points, none sustains the oscillation.** The differential amplitude
at the take-off pair is between 6.0 fV and 1.02 pV at every point; the largest
is 1.02 pV at `res_min_25c_3.63v_tail_current-1024u`. A kick of 5 µA has been
applied to every point and a tail current of up to 8192 µA set, and at every
one the two stages' loop tails are delivered at most 7.0 × 10⁻¹⁷ A: no current
flows, because the drain node of each stage has nothing pulling it up. The
oscillation does not start at the lowest tail current and does not stop at the
highest; it is absent over the whole sweep, at −40, 25 and 125 °C, at 2.97,
3.30 and 3.63 V, at every transistor corner and every resistor corner.

This is what the extraction and the LVS say the layout is
([`layout/upstream-extraction/README.md`](../../layout/upstream-extraction/README.md)).
Each stage's output node of the schematic is, in the layout, two nets: a drain
node carrying the forward pair's drain, the cross-coupled device's drain, the
take-off pair's gate and the next stage's gates, and a metal-1 island carrying
the loop load's lower end and the cross-coupled device's gate, with no via
between them. The load is tied to the supply at one end and to a gate at the
other; the drain node has no path to the supply. `klt lvs` reports the eight
nets as split, and the simulation shows what that means: no current, no
oscillation.

### Every corner: schematic against extracted

The schematic's top frequency at each corner is the supply-load bench's reading
at the same fifteen tail currents. The extracted columns are the largest
differential amplitude and the largest tail current delivered to a stage over
the corner's fifteen extracted points.

| Transistor | Resistor | Temp (C) | Supply (V) | Schematic top (GHz) | Extracted top (GHz) | Change | Extracted: largest amplitude (V) | Extracted: largest tail delivered to a stage (uA) | Note |
|---|---|---|---|---|---|---|---|---|---|
| tt | typical | -40 | 2.97 | 3.3489 | none | no oscillation | 1.84e-13 | 4.037e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00044 V |
| tt | typical | -40 | 3.30 | 3.5348 | none | no oscillation | 2.78e-14 | 4.264e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000427 V |
| tt | typical | -40 | 3.63 | 3.7102 | none | no oscillation | 2.6e-14 | 4.487e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| tt | typical | 25 | 2.97 | 3.4392 | none | no oscillation | 2.42e-14 | 4.334e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000493 V |
| tt | typical | 25 | 3.30 | 3.6068 | none | no oscillation | 2.26e-14 | 4.465e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000476 V |
| tt | typical | 25 | 3.63 | 3.7589 | none | no oscillation | 2.46e-14 | 4.468e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.65 V on xm43_vgd) |
| tt | typical | 125 | 2.97 | 3.5092 | none | no oscillation | 2.05e-14 | 3.576e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000568 V |
| tt | typical | 125 | 3.30 | 3.6577 | none | no oscillation | 2.2e-14 | 3.492e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000545 V |
| tt | typical | 125 | 3.63 | 3.7934 | none | no oscillation | 2.73e-14 | 3.552e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| tt | min | -40 | 2.97 | 3.8308 | none | no oscillation | 2.31e-14 | 4.329e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00041 V |
| tt | min | -40 | 3.30 | 4.0202 | none | no oscillation | 2.26e-14 | 4.028e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000397 V |
| tt | min | -40 | 3.63 | 4.1909 | none | no oscillation | 3.82e-14 | 4.595e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| tt | min | 25 | 2.97 | 3.9485 | none | no oscillation | 2.33e-14 | 3.912e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000453 V |
| tt | min | 25 | 3.30 | 4.1225 | none | no oscillation | 2.44e-14 | 4.325e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000437 V |
| tt | min | 25 | 3.63 | 4.2803 | none | no oscillation | 1.02e-12 | 4.336e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.647 V on xm43_vgd) |
| tt | min | 125 | 2.97 | 4.0401 | none | no oscillation | 2.33e-14 | 3.618e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000516 V |
| tt | min | 125 | 3.30 | 4.1945 | none | no oscillation | 2.47e-14 | 3.69e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000496 V |
| tt | min | 125 | 3.63 | 4.3356 | none | no oscillation | 3.44e-14 | 3.896e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.646 V on xm43_vgd) |
| tt | max | -40 | 2.97 | 2.9916 | none | no oscillation | 2.22e-14 | 4.515e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000466 V |
| tt | max | -40 | 3.30 | 3.1756 | none | no oscillation | 2.29e-14 | 4.512e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000451 V |
| tt | max | -40 | 3.63 | 3.3542 | none | no oscillation | 2.89e-14 | 4.138e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.655 V on xm43_vgd) |
| tt | max | 25 | 2.97 | 3.0682 | none | no oscillation | 2.51e-14 | 3.905e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000525 V |
| tt | max | 25 | 3.30 | 3.2307 | none | no oscillation | 2.22e-14 | 4.118e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000506 V |
| tt | max | 25 | 3.63 | 3.3790 | none | no oscillation | 2.48e-13 | 3.843e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.654 V on xm43_vgd) |
| tt | max | 125 | 2.97 | 3.1285 | none | no oscillation | 1.71e-13 | 3.297e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00061 V |
| tt | max | 125 | 3.30 | 3.2711 | none | no oscillation | 2.55e-14 | 3.923e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000586 V |
| tt | max | 125 | 3.63 | 3.4016 | none | no oscillation | 2.31e-14 | 3.343e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| ff | typical | -40 | 2.97 | 3.8992 | none | no oscillation | 2.26e-14 | 3.91e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000412 V |
| ff | typical | -40 | 3.30 | 4.1211 | none | no oscillation | 2.22e-14 | 4.223e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000401 V |
| ff | typical | -40 | 3.63 | 4.3184 | none | no oscillation | 2.24e-14 | 3.825e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| ff | typical | 25 | 2.97 | 3.9912 | none | no oscillation | 2.44e-14 | 4.475e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000457 V |
| ff | typical | 25 | 3.30 | 4.1820 | none | no oscillation | 2.55e-14 | 4.673e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000443 V |
| ff | typical | 25 | 3.63 | 4.3554 | none | no oscillation | 2.15e-14 | 4.388e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.651 V on xm43_vgd) |
| ff | typical | 125 | 2.97 | 4.0697 | none | no oscillation | 1.95e-14 | 4.105e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000526 V |
| ff | typical | 125 | 3.30 | 4.2394 | none | no oscillation | 2.7e-14 | 3.823e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000507 V |
| ff | typical | 125 | 3.63 | 4.3945 | none | no oscillation | 2.55e-14 | 3.339e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| ff | min | -40 | 2.97 | 4.4336 | none | no oscillation | 2.02e-14 | 4.225e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000382 V |
| ff | min | -40 | 3.30 | 4.6481 | none | no oscillation | 2.2e-14 | 3.748e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000371 V |
| ff | min | -40 | 3.63 | 4.8532 | none | no oscillation | 2.33e-14 | 4.002e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| ff | min | 25 | 2.97 | 4.5578 | none | no oscillation | 3.49e-13 | 4.143e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000421 V |
| ff | min | 25 | 3.30 | 4.7566 | none | no oscillation | 2.35e-14 | 4.017e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000408 V |
| ff | min | 25 | 3.63 | 4.9369 | none | no oscillation | 3.44e-14 | 4.456e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.647 V on xm43_vgd) |
| ff | min | 125 | 2.97 | 4.6560 | none | no oscillation | 2.3e-14 | 3.508e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000478 V |
| ff | min | 125 | 3.30 | 4.8333 | none | no oscillation | 2.4e-14 | 4.079e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00046 V |
| ff | min | 125 | 3.63 | 4.9950 | none | no oscillation | 2.85e-14 | 4.324e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.646 V on xm43_vgd) |
| ff | max | -40 | 2.97 | 3.5037 | none | no oscillation | 2.82e-14 | 4.282e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000434 V |
| ff | max | -40 | 3.30 | 3.7172 | none | no oscillation | 2.93e-14 | 4.549e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000423 V |
| ff | max | -40 | 3.63 | 3.9230 | none | no oscillation | 2.26e-14 | 4.431e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.656 V on xm43_vgd) |
| ff | max | 25 | 2.97 | 3.5766 | none | no oscillation | 2.47e-14 | 3.889e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000488 V |
| ff | max | 25 | 3.30 | 3.7612 | none | no oscillation | 2.33e-14 | 4.146e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000472 V |
| ff | max | 25 | 3.63 | 3.9293 | none | no oscillation | 2.78e-14 | 4.346e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.654 V on xm43_vgd) |
| ff | max | 125 | 2.97 | 3.6449 | none | no oscillation | 2.4e-14 | 4.153e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000565 V |
| ff | max | 125 | 3.30 | 3.8076 | none | no oscillation | 2.95e-14 | 4.124e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000544 V |
| ff | max | 125 | 3.63 | 3.9566 | none | no oscillation | 3.55e-14 | 3.537e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| ss | typical | -40 | 2.97 | 2.8873 | none | no oscillation | 3.09e-14 | 4.098e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000473 V |
| ss | typical | -40 | 3.30 | 3.0475 | none | no oscillation | 1.82e-14 | 3.999e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000455 V |
| ss | typical | -40 | 3.63 | 3.1933 | none | no oscillation | 2.8e-14 | 3.78e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| ss | typical | 25 | 2.97 | 2.9780 | none | no oscillation | 2.2e-14 | 4.874e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00053 V |
| ss | typical | 25 | 3.30 | 3.1217 | none | no oscillation | 2.38e-14 | 3.322e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000509 V |
| ss | typical | 25 | 3.63 | 3.2521 | none | no oscillation | 2.46e-13 | 4.802e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.65 V on xm43_vgd) |
| ss | typical | 125 | 2.97 | 3.0441 | none | no oscillation | 9.85e-13 | 6.911e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000611 V |
| ss | typical | 125 | 3.30 | 3.1702 | none | no oscillation | 1.89e-13 | 6.869e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000586 V |
| ss | typical | 125 | 3.63 | 3.2857 | none | no oscillation | 2.31e-14 | 6.639e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| ss | min | -40 | 2.97 | 3.3221 | none | no oscillation | 1.91e-14 | 3.968e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000438 V |
| ss | min | -40 | 3.30 | 3.4844 | none | no oscillation | 2.26e-14 | 3.604e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000423 V |
| ss | min | -40 | 3.63 | 3.6313 | none | no oscillation | 2.43e-13 | 4.052e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.648 V on xm43_vgd) |
| ss | min | 25 | 2.97 | 3.4375 | none | no oscillation | 2.51e-14 | 4.183e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000487 V |
| ss | min | 25 | 3.30 | 3.5858 | none | no oscillation | 2.38e-14 | 3.166e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000468 V |
| ss | min | 25 | 3.63 | 3.7204 | none | no oscillation | 2.15e-13 | 3.984e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.647 V on xm43_vgd) |
| ss | min | 125 | 2.97 | 3.5276 | none | no oscillation | 2.13e-14 | 6.888e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000554 V |
| ss | min | 125 | 3.30 | 3.6561 | none | no oscillation | 2.49e-14 | 6.889e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000531 V |
| ss | min | 125 | 3.63 | 3.7745 | none | no oscillation | 2.84e-14 | 6.917e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.646 V on xm43_vgd) |
| ss | max | -40 | 2.97 | 2.5670 | none | no oscillation | 2.6e-14 | 4.127e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000499 V |
| ss | max | -40 | 3.30 | 2.7238 | none | no oscillation | 2.04e-14 | 4.752e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000481 V |
| ss | max | -40 | 3.63 | 2.8736 | none | no oscillation | 2.64e-13 | 5.149e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.655 V on xm43_vgd) |
| ss | max | 25 | 2.97 | 2.6451 | none | no oscillation | 2.38e-14 | 3.816e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000566 V |
| ss | max | 25 | 3.30 | 2.7850 | none | no oscillation | 2.22e-14 | 3.885e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000542 V |
| ss | max | 25 | 3.63 | 2.9128 | none | no oscillation | 2.18e-13 | 4.627e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.653 V on xm43_vgd) |
| ss | max | 125 | 2.97 | 2.7016 | none | no oscillation | 2.35e-14 | 7.008e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000659 V |
| ss | max | 125 | 3.30 | 2.8236 | none | no oscillation | 2.4e-14 | 6.645e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00063 V |
| ss | max | 125 | 3.63 | 2.9353 | none | no oscillation | 2.95e-14 | 6.554e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| fs | typical | -40 | 2.97 | 3.6929 | none | no oscillation | 3.89e-13 | 4.477e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000421 V |
| fs | typical | -40 | 3.30 | 3.8982 | none | no oscillation | 3.04e-14 | 4.202e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000409 V |
| fs | typical | -40 | 3.63 | 4.0875 | none | no oscillation | 2.35e-14 | 4.677e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| fs | typical | 25 | 2.97 | 3.7850 | none | no oscillation | 2.26e-14 | 4.239e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000469 V |
| fs | typical | 25 | 3.30 | 3.9666 | none | no oscillation | 2.44e-14 | 3.835e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000453 V |
| fs | typical | 25 | 3.63 | 4.1316 | none | no oscillation | 2.13e-14 | 4.201e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.651 V on xm43_vgd) |
| fs | typical | 125 | 2.97 | 3.8612 | none | no oscillation | 2.45e-14 | 6.278e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000539 V |
| fs | typical | 125 | 3.30 | 4.0226 | none | no oscillation | 2.4e-14 | 5.633e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00052 V |
| fs | typical | 125 | 3.63 | 4.1701 | none | no oscillation | 2.33e-13 | 5.997e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| fs | min | -40 | 2.97 | 4.2064 | none | no oscillation | 3.69e-13 | 4.125e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000391 V |
| fs | min | -40 | 3.30 | 4.4108 | none | no oscillation | 2.51e-14 | 4.413e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000379 V |
| fs | min | -40 | 3.63 | 4.5992 | none | no oscillation | 2.69e-14 | 4.082e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| fs | min | 25 | 2.97 | 4.3293 | none | no oscillation | 2.04e-14 | 4.312e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000431 V |
| fs | min | 25 | 3.30 | 4.5184 | none | no oscillation | 2.22e-14 | 4.984e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000418 V |
| fs | min | 25 | 3.63 | 4.6898 | none | no oscillation | 4.02e-14 | 6.059e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.647 V on xm43_vgd) |
| fs | min | 125 | 2.97 | 4.4254 | none | no oscillation | 2.15e-14 | 5.856e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00049 V |
| fs | min | 125 | 3.30 | 4.5938 | none | no oscillation | 2.15e-14 | 5.519e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000472 V |
| fs | min | 125 | 3.63 | 4.7473 | none | no oscillation | 9.68e-13 | 5.034e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.646 V on xm43_vgd) |
| fs | max | -40 | 2.97 | 3.3105 | none | no oscillation | 1.97e-13 | 4.073e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000444 V |
| fs | max | -40 | 3.30 | 3.5132 | none | no oscillation | 2.69e-14 | 3.952e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000431 V |
| fs | max | -40 | 3.63 | 3.7076 | none | no oscillation | 2.4e-13 | 4.125e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.655 V on xm43_vgd) |
| fs | max | 25 | 2.97 | 3.3872 | none | no oscillation | 2.22e-14 | 4.223e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000499 V |
| fs | max | 25 | 3.30 | 3.5630 | none | no oscillation | 1.82e-14 | 3.709e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000483 V |
| fs | max | 25 | 3.63 | 3.7232 | none | no oscillation | 2.37e-13 | 4.692e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.654 V on xm43_vgd) |
| fs | max | 125 | 2.97 | 3.4536 | none | no oscillation | 1.92e-13 | 6.35e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00058 V |
| fs | max | 125 | 3.30 | 3.6083 | none | no oscillation | 2.45e-14 | 6.278e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000558 V |
| fs | max | 125 | 3.63 | 3.7500 | none | no oscillation | 8.46e-13 | 5.619e-11 | no sustained point of 15; 15 outside the ratings (vdb_fwd, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| sf | typical | -40 | 2.97 | 3.0405 | none | no oscillation | 2.11e-14 | 2.657e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000463 V |
| sf | typical | -40 | 3.30 | 3.2106 | none | no oscillation | 2.2e-14 | 2.788e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000446 V |
| sf | typical | -40 | 3.63 | 3.3673 | none | no oscillation | 2.15e-14 | 3.17e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |
| sf | typical | 25 | 2.97 | 3.1306 | none | no oscillation | 2.11e-14 | 4.059e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000518 V |
| sf | typical | 25 | 3.30 | 3.2833 | none | no oscillation | 2.22e-14 | 4.51e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000499 V |
| sf | typical | 25 | 3.63 | 3.4219 | none | no oscillation | 2.24e-14 | 5.184e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.65 V on xm43_vgd) |
| sf | typical | 125 | 2.97 | 3.1968 | none | no oscillation | 1.7e-13 | 2.075e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000597 V |
| sf | typical | 125 | 3.30 | 3.3313 | none | no oscillation | 2.13e-14 | 3.282e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000573 V |
| sf | typical | 125 | 3.63 | 3.4544 | none | no oscillation | 2.42e-14 | 3.794e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| sf | min | -40 | 2.97 | 3.4924 | none | no oscillation | 3.59e-13 | 3.12e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000429 V |
| sf | min | -40 | 3.30 | 3.6652 | none | no oscillation | 2.11e-14 | 3.166e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000415 V |
| sf | min | -40 | 3.63 | 3.8212 | none | no oscillation | 2.06e-14 | 3.283e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.649 V on xm43_vgd) |
| sf | min | 25 | 2.97 | 3.6076 | none | no oscillation | 1.65e-13 | 3.946e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000476 V |
| sf | min | 25 | 3.30 | 3.7656 | none | no oscillation | 2.8e-14 | 4.574e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000458 V |
| sf | min | 25 | 3.63 | 3.9089 | none | no oscillation | 1.95e-13 | 5.018e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.647 V on xm43_vgd) |
| sf | min | 125 | 2.97 | 3.6968 | none | no oscillation | 2.2e-14 | 3.359e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000541 V |
| sf | min | 125 | 3.30 | 3.8353 | none | no oscillation | 2.78e-14 | 3.008e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00052 V |
| sf | min | 125 | 3.63 | 3.9624 | none | no oscillation | 3.02e-14 | 4.096e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.646 V on xm43_vgd) |
| sf | max | -40 | 2.97 | 2.7068 | none | no oscillation | 1.97e-13 | 2.996e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000489 V |
| sf | max | -40 | 3.30 | 2.8729 | none | no oscillation | 2.29e-14 | 2.861e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000472 V |
| sf | max | -40 | 3.63 | 3.0348 | none | no oscillation | 2.44e-14 | 3.531e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.655 V on xm43_vgd) |
| sf | max | 25 | 2.97 | 2.7843 | none | no oscillation | 1.95e-14 | 3.141e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000552 V |
| sf | max | 25 | 3.30 | 2.9328 | none | no oscillation | 2.66e-14 | 3.2e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.00053 V |
| sf | max | 25 | 3.63 | 3.0684 | none | no oscillation | 3.38e-14 | 3.58e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.653 V on xm43_vgd) |
| sf | max | 125 | 2.97 | 2.8411 | none | no oscillation | 2.58e-14 | 2.178e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000643 V |
| sf | max | 125 | 3.30 | 2.9708 | none | no oscillation | 2.06e-14 | 2.998e-11 | no sustained point of 15; 15 fail the drain-bulk forward-bias check alone, by at most 0.000615 V |
| sf | max | 125 | 3.63 | 3.0895 | none | no oscillation | 3.4e-14 | 3.591e-11 | no sustained point of 15; 15 outside the ratings (vdb, vdb_fwd, vds, vgd, vgs, vsub; largest 3.652 V on xm43_vgd) |

### The worst corner

**On the extracted netlist no worst-corner margin can be stated, because no
corner oscillates.** The corner that is the schematic's slowest, ss transistors
with high resistors at −40 °C and 2.97 V, where the schematic reads 2.5670 GHz,
−0.5 % against the target, reads no oscillation as extracted at any of the
fifteen tail currents, with a differential amplitude of at most 2.6e-14 V
and at most 4.13e-17 A delivered to a stage. The same holds for every
other corner. The top-frequency row of the [spec](../../spec/target-spec.md)
asks for the worst corner on the extracted netlist, and the extracted netlist
that exists has no frequency at any corner: the row cannot be evaluated on it,
and it is not met.

### What every point reads outside the ratings

Every point of every record is marked FAIL, because each reads at least one
device outside its PDK rating over the transient. No point is a candidate for a
top frequency whatever it reads, since none oscillates, so none of these
readings excludes anything. They are stated here because the records carry
them, and because they are what a circuit with no pull-up does.

### The worst of every rating quantity over all points

| Quantity | Largest over the record | Where (point, device) | Rating | Points over it |
|---|---|---|---|---|
| \|Vds\| | 3.63001 V | `ss_res_min_25c_3.63v_tail_current-64u`, xm49_vds | 3.63 V | 540 |
| \|Vgs\| | 3.6555 V | `ff_res_max_-40c_3.63v_tail_current-64u`, xm43_vgs | 3.63 V | 675 |
| \|Vgd\| | 3.65556 V | `ff_res_max_-40c_3.63v_tail_current-64u`, xm43_vgd | 3.63 V | 675 |
| \|Vdb\| | 3.63 V | `tt_-40c_3.63v_tail_current-64u`, xm2_vdb | 3.63 V | 540 |
| Vdb_fwd | 0.000658845 V | `ss_res_max_125c_2.97v_tail_current-64u`, xm44_vdb_fwd | 0 V + 1 uV | 2025 |
| \|Vres\| | 0.0254501 V | `ff_res_max_-40c_3.63v_tail_current-8192u` | 3.63 V | 0 |
| \|Ires\| | 0.00491666 mA | `ff_res_min_125c_3.63v_tail_current-8192u` | 1 mA | 0 |

### Points failing each check

| Check | Points | Devices it fails on |
|---|---|---|
| `vdb_fwd` | 17973 | 11: xm15, xm17, xm24, xm27, xm29, xm35, xm36, xm37, xm38, xm43, xm44 |
| `vsub` | 4609 | 8: xm53, xm55, xm57, xm59, xm61, xm63, xm65, xm67 |
| `vgs` | 3141 | 5: xm1, xm23, xm24, xm43, xm49 |
| `vgd` | 3089 | 5: xm2, xm23, xm24, xm43, xm50 |
| `vds` | 1556 | 4: xm1, xm2, xm49, xm50 |
| `vdb` | 888 | 2: xm2, xm50 |

Three things are being read:

- **Junction forward bias on nodes with no direct path to anywhere, at every
  point.** Eleven devices read a drain-bulk forward bias of more than the 1 µV
  tolerance, by at most 659 µV: stage 2's forward pair, its cross-coupled pair
  and two of its loop-tail fingers on every point, and three of stage 1's
  devices on some. Their drains and sources sit on the drain nodes and the tail
  nodes, where no current flows and the solver holds each node within its own
  tolerance of an arbitrary voltage. A forward bias of 659 µV is not a
  conducting junction; it is a node the circuit does not define. At the 1350
  points at 2.97 V and 3.30 V this is the only reading outside a rating.
- **At 3.63 V, a device straight across the supply reads exactly its rating.**
  The take-off pair's drains sit at the supply through their 40 kΩ loads and
  their sources near ground, so `|Vds|` reads 3.63 V and `|Vdb|` 3.63 V against
  the 3.63 V limit, and the loads' substrate terminal reads `|Vsub|` of 3.63 V
  for the same reason. The limit is met, and the comparison fails on the
  round-off of the reading, at most 10 µV over. The schematic bench reads no
  such equality because there the output nodes swing and nothing sits still
  across the whole supply.
- **At 3.63 V, the kick lifts the cross-coupled gates above the supply.** The
  5 µA kick lands on stage 2's cross-coupled gates, each behind a 4 kΩ loop
  load: 5 µA into 4 kΩ is 20 mV. `|Vgs|` and `|Vgd|` of the cross-coupled
  devices and `|Vsub|` of the loop loads read at most 3.6555 V, 25.5 mV over
  the rating. On the schematic the same kick lands on outputs that carry tail
  current, and moves them far less.

None of the resistors is over its voltage or current rating at any point: no
more than 25.5 mV across a resistor and 4.9 µA through one.

### What this does not show

- **What the parasitics cost.** That needs an extracted netlist of a layout
  that oscillates. The netlist simulated here has the parasitics of the
  upstream layout (2.1 kΩ of series resistance summed, 332 fF to the
  substrate, 8.0 fF of coupling), but it does not implement the ring, so the
  difference between the schematic's frequency and this bench's is not a
  parasitic effect and is not a number. It is read on the joined layout by
  [`max-frequency-joined`](../max-frequency-joined/README.md).
- **That a layout with the eight nodes joined would oscillate, or at what
  frequency.** Nothing here is taken on that netlist. It has been drawn since
  as [`layout/joined-loop-nodes/`](../../layout/joined-loop-nodes/README.md)
  and simulated as [`max-frequency-joined`](../max-frequency-joined/README.md).
- **A time-step check.** No point produces a frequency, so the check DR-004
  asks of a point whose frequency would support the spec row does not arise.
  The absence of oscillation is a property of the netlist's connectivity, which
  the LVS report and the island reading of the GDS show, and not of the step.
- **Anything about silicon.** This is ngspice's reading of an extracted
  netlist at one PDK revision, not a measurement.
