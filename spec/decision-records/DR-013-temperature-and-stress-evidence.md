# DR-013: Device temperature ratings and stress at the extracted row 3 settings

- **Status: proposed**
- **Date**: 2027-01-01
- **Decided by**: Builder agent, [issue #123](https://github.com/2AMLogic/gf180-mcml-vco/issues/123)
- **Supersedes**: none
- **Rows**: 2 (Temperature) and 7 (Device stress)

## Context

The [row 3 bench](../../sim/top-frequency-row3/README.md) now pairs each
selected frequency with stress measurements on the same extracted fingered
ring. [DR-003 item 6](DR-003-temperature-envelope-and-corner-set.md#decision) separately requires documented operating temperatures.
This record updates only the Evidence cells using results checked at
`bcb22d59` on 2027-01-01.

## Decision

Keep row 2 ratified for samples at −40, 25 and 125 °C. The [device-by-device
comparison](../../sim/README.md#electrical-limits-and-operating-temperatures)
found no explicit operating range for `nfet_03v3`, `pfet_03v3` or
`ppolyf_u_1k`. Whether their intersection covers −40 °C to 125 °C remains
unresolved. Credit the [DR-008](DR-008-device-stress.md) electrical pass
only at the 135 selected settings.

## Earlier stress results

At 3.63 V, the [fingered schematic](../../sim/device-stress-pfet-fingers/records/)
passed the checks run at code 0 and 1.0 mA. The [supply-load schematic](../../sim/device-stress-supply-load/records/)
passed at 1.5 mA.
The [joined supply-load extraction](../../sim/max-frequency-joined/README.md#the-worst-of-every-rating-quantity-over-all-points)
passed those checks at its sampled tops. Its report attributes 45 flags
at other points to numerical offsets and round-off. The checks omitted
Vgb and source-to-body forward bias.
[XM1](../../layout/joined-loop-nodes/tt_um_mcml_vco.extracted.spice) has
distinct source and bulk nodes, so those tops still lack full coverage.

In the [fingered schematic sweep](../../sim/coarse-code-continuity/README.md#result-one-line-per-corner),
120/135 corners had a stress failure among points counted by the provisional
counter. At 2.97 and 3.30 V, 40/45 and 35/45 corners respectively had
drain-to-body forward bias. At 3.63 V all 45 had take-off peaks of
3.6367–3.6451 V.

[Stage 1 XR3 and XR4](../../design/netlist/vco_core_pfet_fingers.spice) connect `clk_2` and
`clk_0` to VDD with substrate at VSS. The check takes the larger absolute
terminal voltage relative to VSS (0 V). At typical MOS and resistors, 25 °C,
3.63 V, code 27 and 161.2699 µA set (0–91 ns, 3.125 ps maximum step),
the [recorded peaks](../../sim/coarse-code-continuity/records/20261226-171826-8f35a9e.md#L1367)
of 3.64069 and 3.64072 V exceeded 3.63 V by 10.69 and 10.72 mV, even though
the end-to-end drops stayed within the limit. The drains of XM6 and XM7
share those nodes, so both devices also failed Vdb.

The separate [revision 2 extraction](../../sim/top-frequency-rev2/README.md) used
code 0 and 5160.637 µA set (0–41 ns, 3.125 ps maximum step). At 3.63 V,
[45/45 failed Vgb](../../sim/top-frequency-rev2/records/20270101-000301-50f463b.md#per-device-worst-case-stress)
(peak 3.6300824074 V), 36 failed Vgd, 3 failed Vgs, 37 exceeded the resistor
terminal-to-substrate limit and 8 exceeded 1.5 mA at 1.5 µm width.
Both lower rails passed the stress checks at this setting.

## Extracted row 3 settings

The [new layout](../../layout/row3-core/README.md) gives the PMOS sources
and wells separate resistive feeds. Take-off current pulls the well feed
below VDD and loop current pulls the sources below the well at the selected
settings. The design also shortens the PMOS wiring, resizes the transistors
and widens the loop loads from 1.5 to 1.8 µm. The [extraction](../../layout/row3-core/vco_core_fingered.extracted.spice)
and [device table](../../layout/row3-core/vco_core_fingered.devices.json)
match the frozen inputs. The [bench](../../sim/top-frequency-row3/testbench/tb.json)
checks 94 MOSFETs including the two bias mirrors (six absolute voltages and
both forward biases each) and 12 resistors (three checks each). All 788
checks pass over 0–41 ns including start-up and the 5 µA kick at 1 ns.

The [settings](../../sim/top-frequency-row3/settings.txt) specify code and
loop set current per corner. The per-device records for [0.78125](../../sim/top-frequency-row3/records/20270101-001429-74b9ab3.md#per-device-worst-case-stress)
and [0.390625 ps](../../sim/top-frequency-row3/records/20270101-002038-ed7cfe9.md#per-device-worst-case-stress)
supply 128 accepted pairs. [Seven fast-MOS corners](../../sim/top-frequency-row3/refine-ff.txt) needed 0.390625 and
[0.1953125 ps](../../sim/top-frequency-row3/records/20270101-004318-e1375cf.md#per-device-worst-case-stress)
to bring the frequency change below 129 kHz.

The [corner table](../../sim/top-frequency-row3/corners.csv) gives 45/45
passing settings at each supply. See the [minimum margins by rail](../../sim/README.md#stress-margins-on-the-extracted-fingered-ring). At 3.63 V the smallest
terminal-to-substrate margin is 16.015 mV, the smallest Vgb margin
32.322 mV and the smallest current density margin 0.091488 mA/µm.
The closest drain to forward bias has 73.776 µV margin at 3.30 V.
A tied source and body have zero margin at every rail.

## Alternatives considered

Qualifying the whole envelope from chip design guidance, model data or
a single setting per corner would leave device ratings and other codes
and currents unchecked.

## Consequences

If the documented intersection proves narrower, DR-003 requires narrowing
row 2 through a superseding record with fresh EE and market reviews and
operator ratification. Row 7 stays proposed and the [DR-002 supply range](DR-002-supply-range-from-corner-evidence.md#decision)
stays open pending tuning slope and continuity evidence. [#122](https://github.com/2AMLogic/gf180-mcml-vco/issues/122)
must check the whole transient at every sample supporting a rated lock
interval on this extraction, including the lower rails. Failed or unresolved
samples cannot support the continuity check in [#121](https://github.com/2AMLogic/gf180-mcml-vco/issues/121).
The kick leaves unaided start-up to [#124](https://github.com/2AMLogic/gf180-mcml-vco/issues/124).
