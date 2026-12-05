# upstream/ — the vendored starting design

These files are copied unmodified from
[namibj/tt_gf-0p3_mcml](https://github.com/namibj/tt_gf-0p3_mcml), a Tiny
Tapeout analog project (`tt_um_mcml_vco`, 1x2 analog tile, six analog pins) by
namibj, licensed under the Apache License 2.0. Upstream's `LICENSE` file is
the same licence text as this repository's root [LICENSE](../LICENSE), so it
is not duplicated here.

| | |
|---|---|
| Upstream commit | `0afdfee092d921fd1e6c776b8b5be3b28ba95abc` ("Fixed short caught by bailey", 2026-07-05) |
| Checksums | [SHA256SUMS](SHA256SUMS); verify with `cd upstream && shasum -a 256 -c SHA256SUMS` |
| Paths | the same as upstream, relative to this directory |

Nothing here is edited. Design changes go in `design/` and `layout/`. A newer
upstream revision arrives as a new copy with this table and the checksums
updated in the same change.

## What is here

| File | What it is |
|---|---|
| `xschem/vco_core_segment.sch`, `.sym` | one oscillator stage: forward pair, cross-coupled pair, take-off pair, two tail sources, four `ppolyf_u_1k` load resistors and the switched PMOS load fingers |
| `xschem/vco_core_tb.sch` | the two-stage ring testbench, written for Xyce (`.STEP`, `.MEASURE ... FREQ`) |
| `gds/tt_um_mcml_vco.gds` | the layout, with the bias-input short of the first submission fixed |
| `lef/tt_um_mcml_vco.lef`, `tt_um_mcml_vco.mag`, `src/project.v`, `info.yaml` | the Tiny Tapeout tile wrapper views and project description |

## What the author has said about it

These statements are the upstream author's, recorded here as context. None of
them is a result of this repo.

- Analog pins: `ua[0]` is the current-mirror input for the take-off pair tail,
  `ua[1]` is the current-mirror input for the loop tail, `ua[2]`/`ua[3]` are
  the 0°/180° take-off nodes and `ua[4]`/`ua[5]` are the 90°/270° take-off
  nodes.
- There is no netlist to run LVS against.
- The layout and the schematic differ: in the layout the loop load resistors
  connect directly to the supply, while the schematic has switched PMOS
  fingers between each loop load resistor and the supply. The fingers are the
  planned coarse tuning.
- A typical-corner (tt, 25 °C, 3.3 V) schematic sweep in Xyce showed the
  fastest load code rising to about 2.9 GHz at about 0.8 mA of tail current.
  The frequency was measured by counting cycles between 20 ns and 50 ns.
