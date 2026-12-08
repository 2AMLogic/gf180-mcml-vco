# The upstream GDS through `klt`: DRC, devices, parasitics, LVS

What `upstream/gds/tt_um_mcml_vco.gds` holds, read with the pinned `klt`
(issue #8): the curated gf180mcu DRC deck, a device and connectivity
extraction with and without parasitics, and an LVS against the schematic the
upstream author says the layout implements. Nothing under `upstream/` was
edited; every report here was written by `layout/extract_upstream.py` at
`layout/toolchain.json`'s pin, and `python3 layout/extract_upstream.py --check
--require-tools` verifies the set.

**In two lines.** The layout is clean against the 61 rules the curated deck
checks, but it is not the schematic: against `design/netlist/vco_core_supply_load.spice`
plus the upstream testbench's two bias mirrors, `klt lvs` reports 46 findings,
40 of them errors. The cause is structural. In each stage the loop load
resistors and the gates of the cross-coupled pair sit on metal-1 islands that
no via-1 lifts to the metal-2 that routes the stage's drain nodes, so the
nodes that drive the next stage and the take-off pair have no path to the
supply. The extracted netlist does not sustain oscillation at any corner
([`sim/max-frequency-extracted`](../../sim/max-frequency-extracted/README.md)),
and what the parasitics cost cannot be read off this layout.

## The run

| | |
|---|---|
| When | 2026-12-07T00:29Z |
| `klt` commit | `046ba74652fc096bd97071fc3237f7159dd40183` (`klt` 0.9.2, tag `v0.9.2`, not dirty) |
| Install | a venv inside the checkout, not the host tool: `uv venv .venv && uv pip install --python .venv/bin/python klayout==0.30.12 "klayout-tools @ git+https://github.com/2AMLogic/klayout-tools@046ba74652fc096bd97071fc3237f7159dd40183"` |
| KLayout engine | 0.30.12, the version this commit's own `uv.lock` tests against (`klayout_version_mismatch: false` in every report) |
| PDK | gf180mcuD at open_pdks `f6eeac7`, passed as `--pdk-root` (recorded as `scope: external`) |
| Input | `upstream/gds/tt_um_mcml_vco.gds`, sha256 `07386137…08b52d` (`upstream/SHA256SUMS`), top cell `tt_um_mcml_vco` |
| Exit statuses | `drc` 0, `extract` 0, `extract --parasitics` 0, `lvs` 3 (mismatch) |

The commands are in [`manifest.json`](manifest.json), which also records the
sha256 of every file here and of the inputs. The reports:

| Report | Command | Result |
|---|---|---|
| [`…drc.json`](20261207T002908Z-046ba74.tt_um_mcml_vco.drc.json) | `klt drc --deck gf180mcu` | `clean`, 0 violations over the 61 rules checked |
| [`…extract.json`](20261207T002908Z-046ba74.tt_um_mcml_vco.extract.json), [`…extract.spice`](20261207T002908Z-046ba74.tt_um_mcml_vco.extract.spice) | `klt extract --deck gf180mcu --pdk gf180mcuD` | 68 devices, 45 nets, 37 pins; no parasitics |
| [`…pex.json`](20261207T002908Z-046ba74.tt_um_mcml_vco.pex.json), [`…pex.spice`](20261207T002908Z-046ba74.tt_um_mcml_vco.pex.spice) | the same with `--parasitics` | the 68 devices and 277 R, 45 C and 30 coupling C |
| [`…lvs.json`](20261207T002908Z-046ba74.tt_um_mcml_vco.lvs.json) | `klt lvs lvs-request.json` | `mismatch`, 46 findings, 40 errors |

The DRC result is the one [`../pin-verification/`](../pin-verification/README.md)
recorded on 2026-12-05, reproduced here beside the other reports so that one
run answers the whole question. Its limits are the same: the same report lists
the 210 rules the curated deck does not model and the 65 that applied to no
geometry in this stream, so "clean" means no violation among the rules
checked, in this repository's terms not the foundry's.

Two derived files stand beside the reports: the LVS reference
([`lvs-reference.spice`](lvs-reference.spice), built from the committed
netlist) with its [`lvs-request.json`](lvs-request.json), and the bench DUT
[`tt_um_mcml_vco.extracted.spice`](tt_um_mcml_vco.extracted.spice) with its
name map ([`tt_um_mcml_vco.extracted.names.json`](tt_um_mcml_vco.extracted.names.json)).
`--check` rebuilds all four from the committed inputs and compares them byte
for byte.

## What the layout holds

The extraction finds 52 `nfet_03v3` and 16 `ppolyf_u_1k`, in two stages that
are each drawn as two mirrored halves (`vco_core_segment`, four instances).
Device names below are the extraction's (`$N`, in the netlist and in the name
map); sizes are as drawn.

| Per stage | Devices | Size | In the schematic |
|---|---|---|---|
| Forward pair | 4 devices in two parallel pairs (`$15`–`$18` in stage 1) | 2 × W 3 µm per side, L 0.28 µm: 6 µm per side | M1, M2: W 6 µm, `nf` 2, L 0.28 µm |
| Cross-coupled pair | 2 (`$23`, `$24`) | W 4 µm, L 0.28 µm | M3, M4: W 4 µm, L 0.28 µm |
| Loop tail source | 4 in parallel (`$7`–`$10`) | 4 × W 12.5 µm, L 1 µm: 50 µm | M5: W 50 µm, `nf` 6, L 1 µm |
| Take-off pair | 2 (`$1`, `$2`) | W 0.6 µm, L 0.28 µm | M6, M7 |
| Take-off tail source | 1 (`$5`) | W 5 µm, L 1 µm | M8 |
| Loop loads | 2 × 4 kΩ (`$57`, `$59`), L 4 µm, W 1 µm | — | XR1, XR2, tied to the supply |
| Take-off loads | 2 × 40 kΩ (`$53`, `$55`), L 40 µm, W 1 µm | — | XR3, XR4 |
| Loop bias mirror | 4 in parallel, diode-connected (`$11`–`$14`) | 4 × W 12.5 µm, L 1 µm: 50 µm | the testbench's XM1, once for the whole ring |
| Take-off bias mirror | 1, diode-connected (`$6`) | W 5 µm, L 1 µm | the testbench's XM2, once for the whole ring |

Every size matches its schematic counterpart. Three things do not:

- **The bias mirrors are on the tile, twice.** `ua[1]` (`vco_tail_bias`) and
  `ua[0]` (`vco_takeoff_tail_bias`) are the inputs of on-chip diode-connected
  mirrors, as `upstream/info.yaml` says they are; the committed netlist leaves
  the mirrors out as testbench elements. The layout has one mirror per stage
  on each line, both in parallel: 100 µm of diode against 50 µm in the
  testbench, and 10 µm against 5 µm. A current into a bias pin reaches each
  stage's tail device as half of it, where the testbench's mirror delivers it
  one to one.
- **Tied-off devices.** Per stage: four W 3 µm and two W 0.6 µm devices with
  gate and source at ground and drain on a bias line, two W 4 µm devices with
  drain on the loop bias line, source at ground and gate held at ground
  through a 4 kΩ resistor, two 4 kΩ and two 40 kΩ resistors with both ends at
  ground. They switch nothing; they load the bias lines and the islands below.
- **The loop loads and the cross-coupled gates are on islands.** This is the
  defect. In the schematic each stage's output node carries the forward pair's
  drain, the cross-coupled device's drain, the opposite cross-coupled device's
  gate, the loop load resistor, the take-off pair's gate and the next stage's
  input. In the layout each loop load resistor and the gate of the
  cross-coupled device on the same side sit together on a two-terminal net
  (`out_n` with `$57` and `$23`'s gate in stage 1), apart from the drain node,
  which is an anonymous net (`$13`) carrying the rest: the forward pair, the
  cross-coupled device's drain, the take-off gate and the next stage's gates.
  The extractor reports it as `split_net_labels`: the label `out_n` falls on
  four different nets, `out_p` on four.

The second and third points follow from the geometry. The metal-1 island under
each `out_n` / `out_p` label (label box plus the strip to its contact, about
3 µm × 1 µm) has metal-2 directly over it, and on the four that carry a real
load also a via-2 up to the metal-3 that routes the drain nodes around the
stage; none of the eight has a via-1 anywhere on it:

| Island (label, position in µm) | Metal-1 island bbox (µm) | Via-1 on the island | Metal-2 over it | Via-2 / metal-3 over it |
|---|---|---|---|---|
| `out_n` (165.66, 23.42) | 165.365–168.360 × 22.930–24.010 | none | yes | yes / yes |
| `out_p` (165.66, 25.02) | 165.365–168.360 × 24.430–25.510 | none | yes | yes / yes |
| `out_p` (165.66, 31.71) | 165.365–168.360 × 31.220–32.300 | none | yes | yes / yes |
| `out_n` (165.66, 33.31) | 165.365–168.360 × 32.720–33.800 | none | yes | yes / yes |
| `out_n` (220.84, 23.42) | 218.140–221.135 × 22.930–24.010 | none | yes | no / no |
| `out_p` (220.84, 25.02) | 218.140–221.135 × 24.430–25.510 | none | yes | no / no |
| `out_p` (220.84, 31.71) | 218.140–221.135 × 31.220–32.300 | none | yes | no / no |
| `out_n` (220.84, 33.31) | 218.140–221.135 × 32.720–33.800 | none | yes | no / no |

(Read from the GDS alone by `layout/extract_upstream.py --islands`: the
metal-1 under each label, flooded through the stream's wiring, metal-1 34/0,
via-1 35/0, metal-2 36/0, via-2 38/0, metal-3 42/0 and contact 33/0 down to
poly-2 30/0. On every island the flood reaches three contacts and two poly-2
shapes, the load's end and the gate, and nothing else.) The four at x ≈ 220 µm are the tied-off halves' copies; the four at
x ≈ 165 µm are the loads. On every one of them the metal-2 passes over the
metal-1 without ever touching the island below it; on the four at x ≈ 165 µm
it goes on to the drain node, the take-off gate and the next stage. The result
is what the extraction says: a loop load resistor with one end at the supply
and the other on a cross-coupled gate, and a drain node with nothing pulling
it up.

(Corrected 2026-12-08, after the islands were joined: this paragraph first
said that on every island the metal-2 "goes on to the drain node, the take-off
gate and the next stage". So it does over the four that carry the loads; over
the four at x ≈ 220 µm it is the ground net, as
[`layout/joined-loop-nodes/`](../joined-loop-nodes/README.md) records from the
joined copy. The reports this page reads are unchanged, and the conclusion
drawn from them stands.)

The tile wrapper is as `upstream/lef/tt_um_mcml_vco.lef` and `.mag` describe:
pins `ua[0]`–`ua[7]`, `ui_in`, `uio_in`, `uo_out`, `uio_out`, `uio_oe`, `clk`,
`ena`, `rst_n`, `VDPWR` and `VGND` on metal-4 belts. The ground net merges 26
labels (`GND`, `VGND` and the unused `uo_out`, `uio_out`, `uio_oe` pins); the
supply net merges `VDD` and `VDPWR`. The core's labels differ from
`upstream/info.yaml` on one pair: the layout labels `ua[2]` `clk_0_n` and
`ua[3]` `clk_0_p`, where `info.yaml` lists `ua[2]` as `clk_0_p`. The layout's
own labels are used here.

## LVS against the supply-load netlist

The reference is [`lvs-reference.spice`](lvs-reference.spice):
`design/netlist/vco_core_supply_load.spice`, the ring with its loop loads tied
to the supply and no PMOS fingers, at its nominal parameters as
`design/export_netlist.py` evaluates them (a layout carries geometry, not
parameter expressions), plus the upstream testbench's two bias mirrors: a
diode-connected device with the loop tail's W, L and `nf` on `vco_tail_bias`
and one with the take-off tail's on `vco_takeoff_tail_bias`. The mirrors are
the testbench's XM1 and XM2, which the tile implements on-chip; without them
the comparison would count the tile's mirrors as extra devices rather than
measure them. The ring's ports map onto the tile's pins (`clk_0`→`clk_0_p`,
`clk_1`→`clk_1_p`, `clk_2`→`clk_0_n`, `clk_3`→`clk_1_n`), and the two `clk`
pairs are declared swappable, since the ring is symmetric in them.

The request ([`lvs-request.json`](lvs-request.json)) extracts the layout
inline in the plain-element form, declares the tile's eight circuit pins and
renames them to their declared names, converts the reference from the
schematic's subcircuit-call form, flattens it, combines parallel devices on
both sides (so the layout's four 12.5 µm fingers meet the schematic's one
50 µm `nf` 6 device), and anchors the eight pins by name.

**Result: `mismatch`, 46 findings, 40 errors.** After combining, the layout
has 37 devices and the reference 26; 16 devices, 7 nets and all 8 pins pair.

| Category | Count | What it says |
|---|---|---|
| `device.property` | 2 errors | The two paired mirror devices differ in width: 100 µm on the layout against 50 µm (`vco_tail_bias`), 10 µm against 5 µm (`vco_takeoff_tail_bias`). The layout's mirrors are twice the testbench's. |
| `device.unmatched`, reference side | 8 errors | Both stages' loop loads (XR1, XR2) and cross-coupled pairs (M3, M4) have no counterpart: they are the devices on the wrong nets. |
| `device.unmatched`, layout side | 19 errors | The tied-off devices listed above, and the devices whose nets the islands split, have no counterpart in the schematic. |
| `net.split` | 8 errors | The reference's `out_n` and `out_p` nets are each divided across four layout nets: the drain node, and the islands that should be part of it. |
| `hints.rejected` | 3 errors | `GND`, `vco_tail_bias` and `vco_takeoff_tail_bias` are pinned on both sides, and the comparer could not confirm the pairing: the ground net carries every tied-off device on the layout side, and each bias net twice the mirror. |
| `device.geometry_not_compared`, `device.placeholder_value` | 2 warnings | A converted resistor's value is a placeholder, so the resistors paired on topology alone; their geometry (4 µm and 40 µm by 1 µm) is read from the extraction, where the 4 kΩ and 40 kΩ values match the schematic. |
| `topology`, `topology.flattened`, `topology.top_level_pins_anchored` | 4 warnings | Disclosures: two deck classes no side uses, the flattened reference, the eight anchored pins. |

Every mismatch is in the report; the ids it gives layout devices (`$7`,
`$26`, …) are KLayout's for the combined netlist and do not correspond to the
extraction's device names above.

What the LVS does not show: that the layout would work if the eight via-1s
were drawn. With the loads on the drain nodes the devices pair and the sizes
agree, but that netlist is not this page's; it has been drawn since, as
[`layout/joined-loop-nodes/`](../joined-loop-nodes/README.md), whose reports
answer the question: 24 of the 26 devices pair, and the netlist oscillates.

## Parasitics

`klt extract --parasitics` writes a lumped model: per net one series
resistance spread as a star across the net's device terminals (one leg
resistor per terminal), one capacitor from the net to the substrate node, and
one capacitor per vertical overlap between two nets on adjacent metal levels.
The substrate node is held by a 1 TΩ tie. In total 277 resistors (2.1 kΩ of
series resistance summed), 45 ground capacitors (332 fF) and 30 coupling
capacitors (8.0 fF), on the nets that matter:

| Bench name | Layout net | R (Ω), by layer | C to ground (fF) | Coupling (fF) |
|---|---|---|---|---|
| `net_13`, `net_16`, `net_18`, `net_21` | `\$13`, `\$16`, `\$18`, `\$21`: the four drain nodes | 69.9 to 71.0, of which 62.0 is poly | 4.63 to 4.98 | to the stage's tail node 0.158 or 0.067; to the other drain node of the stage 0.085 or 0.093; 0.038 to an island |
| `net_10`, `net_19` | `\$10`, `\$19`: the tail nodes | 9.2 | 4.12 | 0.158 to a drain node |
| `tail_bias` | `ua[1]\|vco_tail_bias` | 624.9, of which 599.8 is poly | 34.56 | 2.564 to `takeoff_tail_bias`, 1.382 to ground |
| `takeoff_tail_bias` | `ua[0]\|vco_takeoff_tail_bias` | 211.2, of which 197.6 is poly | 24.72 | 2.564 to `tail_bias`, 0.752 to ground |
| `clk_0_n`, `clk_0_p`, `clk_1_n`, `clk_1_p` | the take-off outputs and tile pins | 16.6 to 22.9 (poly 11.4, metal-3 3.7 to 10.0) | 3.75 to 8.07 | 0.629 (`clk_1_n` to the supply), 0.174 |
| `out_n`, `out_p` (four each) | the islands | 34.1, of which 33.3 is poly | 0.76 | 0.038 to a drain node |
| `VDD`, `GND` | the supply and ground nets | 107.5 and 498.9 | 62.89 and 149.6 | 1.283 between them |

The model's limits, in the report's own words: it is quasi-static (one R and C
per net, no skin effect), the resistance is one lumped value per net unless a
distributed ladder is asked for, and the deck curates no lateral (same-layer,
sidewall) coupling coefficient for any gf180mcu metal level, so
`--critical-net` and `--critical-net-all` write no lateral capacitor for this
layout (klt says so in the report's warnings). `--resistance-graph` adds
detail to the JSON and no element to the netlist here. Fringe and sidewall
capacitance between a stage's two drain nodes, 1.6 µm apart on the same
poly jumper, are therefore not in the netlist.

## The bench DUT

ngspice reads the extracted netlist but its control language cannot name a
node or an instance that holds `$` or `|`, so the harness's measurements
could not reach an anonymous net (`\$13`), a disambiguated label (`out_n$1`)
or a device (`X$7`). [`tt_um_mcml_vco.extracted.spice`](tt_um_mcml_vco.extracted.spice)
is the parasitic-annotated netlist with every net and instance renamed, card
for card the same circuit: 68 devices, 277 R, 45 C and 30 coupling C, the
`.GLOBAL vsubs` and its tie. An anonymous net `$N` is `net_N`, a device `X$N`
is `XMN`, and the eight nets the bench uses take the names in the first
column above; every other name is its first label with every character
outside `[A-Za-z0-9_]` replaced by `_`. The full mapping is
[`tt_um_mcml_vco.extracted.names.json`](tt_um_mcml_vco.extracted.names.json),
the DUT's header states the source netlist's sha256, and `--check` rebuilds
the DUT from the committed parasitic netlist and compares it byte for byte.

## Reproducing

From the repository root, with the pin installed in `.venv` and the PDK found
by `klt pdk find` or named by `PDK_ROOT`:

```
KLT=.venv/bin/klt python3 layout/extract_upstream.py                   # the flow; never overwrites a report
KLT=.venv/bin/klt python3 layout/extract_upstream.py --check --require-tools
python3 layout/extract_upstream.py --check                             # offline: derived files and hashes
python3 layout/toolchain_pin.py --klt .venv/bin/klt
python3 layout/extract_upstream.py --stress-block                      # the bench's stress.devices
.venv/bin/python layout/extract_upstream.py --islands                   # the eight islands, as JSON
```

The flow refuses to run on a `klt` that is not the pinned commit or that lacks
a required command (`layout/toolchain_pin.py`), and refuses to overwrite a
report of the same stamp. A re-run adds a new stamped set; the DUT, the name
map, the reference and the request are rewritten to match the newest set.
The flow was run a second time on 2026-12-07 into a scratch directory with
the same pin and the same PDK: the extracted and the parasitic-annotated
netlist came out byte for byte as the committed ones, the DRC was `clean`
again, and the LVS report again held the same 46 findings. A third run on
2026-12-08, the same way, gave the DRC report and both netlists byte for byte
and the same summary in the other three reports, which differ only in the
output paths and timings they record.

## Filed against the tool

Friction met here, filed at `2AMLogic/klayout-tools` and described there in
terms of the tool, not this design:

- [klayout-tools#9207](https://github.com/2AMLogic/klayout-tools/issues/9207):
  `klt extract`'s anonymous, merged-label and device names parse in ngspice
  but cannot be named from its control language, so an external testbench
  cannot measure them.
- [klayout-tools#9208](https://github.com/2AMLogic/klayout-tools/issues/9208):
  with `combine_devices`, an LVS report's mismatch entries name layout
  devices by post-combine ids that no written netlist carries.

Two more were found already filed: `--critical-net` writes no lateral
capacitor on this deck ([klayout-tools#5742](https://github.com/2AMLogic/klayout-tools/issues/5742),
closed by a later change), and a report from an install whose KLayout is not
the build's expected one carries `klayout_version_mismatch: true`.
