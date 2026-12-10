# The joined layout: the upstream GDS with its eight open loop nodes closed

The first layout of this repository (issue #43): a copy of
`upstream/gds/tt_um_mcml_vco.gds` with two via-1 squares drawn into
`vco_core_segment`, the cell each stage of the ring is made of -- eight in the
layout, since the cell is instantiated four times -- and nothing else.
Nothing under `upstream/` is written.
[`join_loop_nodes.py`](../join_loop_nodes.py) draws them and
[`extract_upstream.py`](../extract_upstream.py) reads the result at the pinned
`klt` (`layout/toolchain.json`), with the same flow and the same limits as
[`../upstream-extraction/`](../upstream-extraction/README.md).

**In two lines.** The joined layout is clean against the 61 rules the curated
deck checks, and it is the supply-load ring: every stage's loop loads and
cross-coupled pair now sit on its drain nodes, and `klt lvs` against
`design/netlist/vco_core_supply_load.spice` falls from 46 findings and 40
errors to 14 and 8, pairing 24 of that schematic's 26 devices. What is left is
what the schematic does not have -- the tile's doubled bias mirrors and twelve
tied-off devices -- so the layout is not LVS-clean, and the netlist is the
first extracted one in this repository that oscillates
([`sim/max-frequency-joined`](../../sim/max-frequency-joined/README.md)).

## What was drawn, and where

The defect is in `vco_core_segment`: under each of its two `out_n` / `out_p`
labels the metal-1 island -- a resistor's end and a gate -- lies under the
metal-2 that routes the stage's drain node, and no via-1 joins them. The
island's metal-1, the metal-2 over it, the gate contacts and the label are all
shapes of that cell, so the via joins two shapes of one cell and each of the
four instances carries it.

Each via is the gf180mcu cut, a fixed 0.26 µm square (DRM V1.1), on the
layout's 0.005 µm grid, inside the metal-1 under its label and inside the
metal-2 over it by 0.015 µm on every side -- one grid step over the deck's
rule for metal-2 (V1.4a, 0.01 µm; metal-1's is nothing). The overlap of the two
conductors is an inverted T: the 0.99 × 0.59 µm pad under the label, with the
two gate contacts in it, and below them a neck 0.29 µm wide where the metal-1
strip to the resistor's end still lies under the metal-2. The pad itself
leaves a via no more than 0.025 µm from a contact, so the rule takes the
position farthest from every contact: the neck, centred, 0.24 µm below the
nearer gate contact and 0.015 µm from the metal-2 on three sides. There is no
rule between a via-1 and a contact in the deck; a cut beside a cut is poor
practice, and this is the farthest the overlap allows. The nearest via-1 the
cell already holds is 6.76 µm away. The positions, in the segment cell's
frame, are in [`vias.json`](vias.json) with the clearances:

| Label (µm) | Via-1 (µm), segment frame | From the nearest contact | Metal-1 and metal-2 around it | As the four instances place it (µm), top frame |
|---|---|---|---|---|
| `out_n` (−7.25, 12.96) | −7.025, 12.475; −6.765, 12.735 | 0.24 µm | 0.015 µm at the least | x 165.885–166.145 and 220.355–220.615, y 23.645–23.905 and 32.825–33.085 |
| `out_p` (−5.65, 12.96) | −6.135, 12.475; −5.875, 12.735 | 0.24 µm | 0.015 µm at the least | the same x, y 24.535–24.795 and 31.935–32.195 |

The file was written without timestamps, so the pinned KLayout's writer gives
the same bytes every time (sha256 `d821e68c…c6cdbd`), and
`join_loop_nodes.py --check` rebuilds it from the committed upstream GDS and
compares byte for byte, then flat: the joined layout differs from the upstream
one in nothing but eight via-1 squares. `--check --offline` needs no KLayout
module and runs in CI: it reads both files as GDSII record streams and checks
that the joined one is the upstream one -- header, library name and units
alike, every element as written -- plus the two squares of `vias.json`, by
the hashes the record names.

## What the eight vias join

Not what the as-drawn reading said. [`../upstream-extraction/README.md`](../upstream-extraction/README.md)
reads eight islands under the four labels' worth of `out_n` / `out_p` texts,
four at x ≈ 165 µm and four at x ≈ 220 µm, and says that on every one of them
the metal-2 over the island "goes on to the drain node, the take-off gate and
the next stage". Joined, the islands say otherwise (`extract_upstream.py
--islands --gds layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds`):

- **The four at x ≈ 165 µm are the loop nodes.** Each carries a 4 kΩ loop
  load's lower end and a cross-coupled device's gate; its via joins it to the
  drain node under it. The net now holds, as the schematic's output node does,
  the forward pair's drain, the cross-coupled device's drain, the opposite
  cross-coupled device's gate, the loop load, the take-off pair's gate and the
  next stage's gates: eight device terminals where the island had two.
- **The four at x ≈ 220 µm are the tied-off halves' copies, and their
  metal-2 is the ground net.** Each carries the gate of a W 4 µm device with
  its drain on the loop bias line and its source at ground, and one end of a
  4 kΩ resistor whose other end is at ground. The via ties that gate and that
  resistor's end to ground directly, as the resistor already held the gate:
  nothing switches there before or after. The ground net takes the four
  islands' `out_n` / `out_p` labels, 136 device terminals in all.

So the ring has four open loop nodes, not eight; the other four islands are
labelled like them because the segment cell is drawn twice in each stage, and
their via closes a connection to ground that changes no device's state. The
extractor still lists `out_n` and `out_p` as labels that fall on more than one
net (three each: two stages' loop nodes and the ground net), because both
stages label their nodes alike and the tied-off halves carry the same texts.
That is a property of the layout's labels, not an open.

## The run

| | |
|---|---|
| When | 2026-12-08T21:24Z |
| `klt` commit | `046ba74652fc096bd97071fc3237f7159dd40183` (`klt` 0.9.2, tag `v0.9.2`, not dirty) |
| Install | a venv inside the checkout, not the host tool: `uv venv .venv && uv pip install --python .venv/bin/python klayout==0.30.12 "klayout-tools @ git+https://github.com/2AMLogic/klayout-tools@046ba74652fc096bd97071fc3237f7159dd40183"` |
| KLayout engine | 0.30.12, the version this commit's own `uv.lock` tests against (`klayout_version_mismatch: false` in every report) |
| PDK | gf180mcuD at open_pdks `f6eeac7`, found by `klt pdk find` (recorded as `scope: external`) |
| Input | [`tt_um_mcml_vco_joined.gds`](tt_um_mcml_vco_joined.gds), sha256 `d821e68c74d9579c38df62ab0f4e820109453742fa2d13bff7bab078fcc6cdbd`, from `upstream/gds/tt_um_mcml_vco.gds` (sha256 `07386137…08b52d`) |
| Exit statuses | `drc` 0, `extract` 0, `extract --parasitics` 0, `lvs` 3 (mismatch) |

The commands are in [`manifest.json`](manifest.json), which records the sha256
of every file here and of the inputs. The reports:

| Report | Command | Result |
|---|---|---|
| [`…drc.json`](20261208T212439Z-046ba74.tt_um_mcml_vco.drc.json) | `klt drc --deck gf180mcu` | `clean`, 0 violations over the 61 rules checked |
| [`…extract.json`](20261208T212439Z-046ba74.tt_um_mcml_vco.extract.json), [`…extract.spice`](20261208T212439Z-046ba74.tt_um_mcml_vco.extract.spice) | `klt extract --deck gf180mcu --pdk gf180mcuD` | 68 devices, 37 nets, 33 pins; no parasitics |
| [`…pex.json`](20261208T212439Z-046ba74.tt_um_mcml_vco.pex.json), [`…pex.spice`](20261208T212439Z-046ba74.tt_um_mcml_vco.pex.spice) | the same with `--parasitics` | the 68 devices and 277 R, 37 C and 17 coupling C |
| [`…lvs.json`](20261208T212439Z-046ba74.tt_um_mcml_vco.lvs.json) | `klt lvs lvs-request.json` | `mismatch`, 14 findings, 8 errors |

Beside the reports stand the LVS reference ([`lvs-reference.spice`](lvs-reference.spice),
the committed supply-load netlist plus the testbench's two bias mirrors, byte
for byte the upstream-extraction one's with its header naming this GDS) with
its [`lvs-request.json`](lvs-request.json), and the bench DUT
[`tt_um_mcml_vco.extracted.spice`](tt_um_mcml_vco.extracted.spice) with its
name map ([`tt_um_mcml_vco.extracted.names.json`](tt_um_mcml_vco.extracted.names.json)).
`extract_upstream.py --check` rebuilds the four from the committed inputs and
compares them byte for byte.

## DRC

`clean`: no violation among the 61 rules the curated deck checks, with the
same 210 rules it does not model and the same 65 that apply to no geometry in
this stream as [`../pin-verification/`](../pin-verification/README.md) and the
upstream-extraction report record. "Clean" means the same here: no violation
among the rules checked, in this repository's terms not the foundry's. The two
new squares pass the deck's via-1 rules by the numbers above: 0.26 µm exactly
(`via1.width.1`), 6.76 µm from the nearest via-1 (`via1.space.1`, 0.26 µm),
0.015 µm of metal-1 (`metal1.enclosing.via1.1`, 0) and of metal-2
(`metal2.enclosing.via1.1`, 0.01 µm).

What the deck does not model and this layout does not test: the end-of-line
companions of the enclosure rules (`V1.3c`/`V1.3d`, `V1.4b`/`V1.4c`), which
condition a 0.06 µm margin on a narrow metal under 0.34 µm. The metal-2 over
each via is 1.0 µm wide and the metal-1 strip 0.38 µm, so neither is narrow;
the rule stands unverified by the tool.

## LVS against the supply-load netlist

The reference and the request are the upstream-extraction ones': the
supply-load ring at its nominal parameters plus the two bias mirrors, combined
devices on both sides, the eight circuit pins anchored, the two `clk` pairs
swappable.

**Result: `mismatch`, 14 findings, 8 errors** (46 and 40 as drawn). After
combining, the layout has 29 devices and the reference 26; **24 devices, 13
nets and all 8 pins pair** (16, 7 and 8 as drawn). Every loop load and every
cross-coupled device of both stages now has its counterpart, on the right
nets: the loads between the supply and the drain nodes, the cross-coupled
pairs gate-to-opposite-drain.

| Category | Count | What it says |
|---|---|---|
| `device.property` | 2 errors | Unchanged: the two paired mirror devices differ in width, 100 µm against 50 µm (`vco_tail_bias`) and 10 µm against 5 µm (`vco_takeoff_tail_bias`). The layout has one mirror per stage on each line, twice the testbench's. |
| `device.unmatched`, layout side | 3 errors | The tied-off devices, combined: the twelve W 3 µm and W 0.6 µm devices with gate and source at ground, and the eight resistors with both ends at ground (four 4 kΩ, of which the four at x ≈ 220 µm are tied off by their via, and four 40 kΩ). They switch nothing and have no counterpart. |
| `hints.rejected` | 3 errors | Unchanged in kind: `GND`, `vco_tail_bias` and `vco_takeoff_tail_bias` are pinned on both sides and the comparer could not confirm the pairing -- the ground net carries every tied-off device, and each bias net twice the mirror. |
| `device.geometry_not_compared`, `device.placeholder_value` | 2 warnings | A converted resistor's value is a placeholder, so the resistors paired on topology alone; their geometry is read from the extraction, where the 4 kΩ and 40 kΩ values match the schematic's. |
| `topology`, `topology.flattened`, `topology.top_level_pins_anchored` | 4 warnings | Disclosures: two deck classes no side uses, the flattened reference, the eight anchored pins. |

The `net.split` errors and the nineteen unmatched devices of the as-drawn
report are gone with the islands. One thing to know when reading the report's
net correspondence: the comparer pairs the layout's stage-2 `out_p` with the
reference's `STAGE2_OUT_N` and the layout's `out_p_1` with `STAGE2_OUT_P`, the
other way round from the labels, because the second stage is a mirrored
instance of the segment cell. The ring is symmetric in each stage's pair; it
is a naming of the layout's, and the bench reads the nodes by the layout's
labels.

**Not LVS-clean.** The eight errors are the tile's own: its doubled mirrors
and its tied-off devices. They are the same mismatches the upstream-extraction
report recorded, fewer only because the islands no longer split the loop
nodes; clearing them needs a layout without the tied-off halves and with one
mirror per line, which is this repository's own layout to draw, not this copy.

## Parasitics

`klt extract --parasitics` writes the same lumped model as before, one
series R per net terminal, one capacitor per net to the substrate node and one
per vertical overlap: 277 resistors (2.1 kΩ summed, unchanged), 37
capacitors (332.4 fF) and 17 coupling capacitors (7.53 fF) -- eight fewer
ground capacitors and thirteen fewer coupling capacitors than as drawn, the
eight islands' own. On the four loop nodes:

| Bench name | Stage | R (Ω) | C to ground (fF) | Coupling (fF) |
|---|---|---|---|---|
| `out_n`, `out_p` | 1 | 104.1 and 105.0, of which 95.3 is poly | 5.43 and 5.70 | 0.233 between the stage's two loop nodes (`out_n_1`–`out_p_1`, stage 2); 0.158 or 0.067 to the stage's tail node; 0.017 to ground; 0.0085 to a `clk` pin |
| `out_n_1`, `out_p_1` | 2 | 104.1 and 105.1, of which 95.3 is poly | 5.50 and 5.79 | as stage 1 |

The drain node alone, as drawn, was 69.9 to 71.0 Ω (62.0 poly) with 4.63 to
4.98 fF; the island alone 34.1 Ω (33.3 poly) with 0.76 fF. Joined, the loop
node is the two nearly summed: about 34 Ω more, nearly all of it the gate and
resistor poly of the island, and 0.5 to 1.1 fF more. The tail nodes (`net_11`,
`net_15`), the bias lines, the `clk` pins, the supply and the ground are as
[`../upstream-extraction/README.md`](../upstream-extraction/README.md) tabulates
them, the ground net 152.8 fF where it was 149.6 fF. The extractor's integrity
check finds no open net, no island and no orphan node among the 37.

The model's limits are the upstream-extraction README's: quasi-static, one
lumped R and C per net, no lateral coupling coefficient on any gf180mcu metal
level, so the fringe and sidewall capacitance between a stage's two drain
nodes on the same poly jumper is not in the netlist.

## The bench DUT

[`tt_um_mcml_vco.extracted.spice`](tt_um_mcml_vco.extracted.spice) is the
parasitic-annotated netlist renamed for ngspice by the same rules as the
upstream-extraction DUT: 52 `nfet_03v3` and 16 `ppolyf_u_1k`, 277 R, 37 C and
17 coupling C, the `.GLOBAL vsubs` and its tie, card for card the extracted
circuit. Its 33 pins, in the DUT's header order, are the tile's: `GND`, `VDD`,
the four `clk` pins, the four loop nodes `out_n`, `out_n_1`, `out_p`,
`out_p_1` -- the layout's `out_n` / `out_p` labels on the two stages' drain
nodes -- the two bias pins, and the tile's 21 unused pins, which carry nothing
inside the tile but parasitics.

## Reproducing

From the repository root, with the pin installed in `.venv` and the PDK found
by `klt pdk find` or named by `PDK_ROOT`:

```
.venv/bin/python layout/join_loop_nodes.py                   # draw; never overwrites
.venv/bin/python layout/join_loop_nodes.py --check           # the committed pair, rebuilt and compared
python3 layout/join_loop_nodes.py --check --offline          # the record streams only; no KLayout module
KLT=.venv/bin/klt python3 layout/extract_upstream.py --gds layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds \
    --out-dir layout/joined-loop-nodes                       # the flow; never overwrites a report
KLT=.venv/bin/klt python3 layout/extract_upstream.py --check --require-tools \
    --gds layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds --out-dir layout/joined-loop-nodes
python3 layout/extract_upstream.py --check --gds layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds --out-dir layout/joined-loop-nodes
.venv/bin/python layout/extract_upstream.py --islands --gds layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds
python3 layout/extract_upstream.py --stress-block --out-dir layout/joined-loop-nodes
```

## Filed against the tool

No new `klt` gap was met in drawing or reading this layout: `klt drc`,
`klt extract` and `klt lvs` ran on the joined copy as they had on the
upstream one, and the two frictions already filed against the as-drawn
extraction stand as they were --
[klayout-tools#9207](https://github.com/2AMLogic/klayout-tools/issues/9207),
the names `klt extract` writes that ngspice's control language cannot name,
and [klayout-tools#9208](https://github.com/2AMLogic/klayout-tools/issues/9208),
layout device ids in an LVS report that map to no written netlist (the
combined devices `$19`, `$3` and `$54` above are named by those ids).
