# Extracted fingered ring for row 3

The two stages retain the five-bit active-low PMOS load bank and 17-pin interface. Each stage adds two 12 µm × 1 µm poly resistors. One feeds the load sources. The other feeds their n-well taps and the two take-off loads, whose DC current biases the well below the external supply. At the selected settings the loop current draws the sources below the well. The separate feeds address the gate/bulk and junction limits observed on revision 2. [Revision 2 survey](../../sim/top-frequency-rev2/)

The forward and positive-feedback NMOS widths are 10 µm and 6 µm. The loop loads use 1.8 µm × 2.07 µm poly (nominal 1.15 kΩ), and the take-off loads use 1 µm × 11.5 µm (11.5 kΩ). Each load bit retains its binary-weighted width with 0.28 µm gates. The compact PMOS groups shorten local routing. Dimensions and mirror-size parameters come from the [schematic generator](../../design/row3_netlist.py) and [schematic](../../design/netlist/vco_core_pfet_fingers_row3.spice).

| Artifact | Verification |
|---|---|
| [GDS](vco_core_ring_pfet_fingers_recentred.gds) and [manifest](manifest.json) | SHA-256 `6fdf663c6e7e01ff5c34357b836c3aa868a8bb8144ac93a210805a66e2c80e9a`. |
| [Curated DRC](20270101T000608Z-046ba74.vco_core_ring_pfet_fingers_recentred.drc.json) | Zero violations across 50 checked rules. The report lists skipped and unmodelled rules. |
| [LVS reference](lvs-reference.spice), [request](lvs-request.json) and [result](20270101T000608Z-046ba74.vco_core_ring_pfet_fingers_recentred.lvs.json) | Match for 29 nets, 48 combined devices and 17 pins. Body connectivity verified. Stage-local load and well labels stay internal to the extracted interface. |
| [Connectivity](20270101T000608Z-046ba74.vco_core_ring_pfet_fingers_recentred.extract.json) and [PEX](20270101T000608Z-046ba74.vco_core_ring_pfet_fingers_recentred.pex.json) | 56 NMOS, 36 PMOS, 12 poly resistors. Star resistance, ground capacitance and vertical crossover coupling contribute 404 R, 29 C and 110 coupling C. Lateral coupling, fill and final-chip routing remain outside this extraction. |
| [ngspice DUT](vco_core_fingered.extracted.spice) and [device terminals](vco_core_fingered.devices.json) | DUT SHA-256 `035712de280cca3a340d74d58cfa7ae5446ffca12a35b0416e12a15fd0ca7081`. The terminal table also includes the two external bias-mirror transistors. |
| [PDK DRC marker database](pdk-drc.lyrdb) | The separate gf180mcuD runset reports eight standalone density markers, one each for DCF.1b, PL.8, M1.4 through M5.4 and MT.3. No antenna markers. Density closure requires the assembled die. |

## Reproduce

Use the [pinned layout toolchain](../toolchain.json), KLayout 0.30.12 and gf180mcuD open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`. From the repository root run the following. The output directory keeps this dated evidence intact.

```sh
python3 design/row3_netlist.py --check
PDK_ROOT="$HOME/.ciel" KLT=.venv/bin/klt .venv/bin/python layout/row3_core.py --out .loom-local/row3-replay
gds=vco_core_ring_pfet_fingers_recentred.gds
cmp "layout/row3-core/$gds" ".loom-local/row3-replay/$gds"
klayout -b -r "$HOME/.ciel/gf180mcuD/libs.tech/klayout/tech/drc/gf180mcu.drc" \
    -rd input=".loom-local/row3-replay/$gds" -rd report="$PWD/.loom-local/row3-replay/pdk-drc.lyrdb" \
    -rd variant=gf180mcuD -rd threads=1 -rd workers=1
```
