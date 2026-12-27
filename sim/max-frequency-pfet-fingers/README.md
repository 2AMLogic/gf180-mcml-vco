# max-frequency-pfet-fingers

The maximum oscillation frequency of the MCML VCO core at every corner of the matrix (issue #6), at schematic level: the exported netlist with the switched PMOS load fingers ([`design/netlist/vco_core_pfet_fingers.spice`](../../design/netlist/vco_core_pfet_fingers.spice), the upstream schematic as drawn) at load code 0, every finger on -- the fastest code, 1.6 % to 3.2 % faster than code 1 ([`upstream-typical-point`](../upstream-typical-point/README.md)). At each of the 135 corners -- fifteen transistor × resistor bundles, −40, 25 and 125 °C, 2.97, 3.30 and 3.63 V -- the tail current is swept upward over nine points from 64 µA to 2048 µA, and the top frequency of the corner is the highest frequency among its points that sustain the oscillation and stay inside the PDK ratings (DR-004 item 5: a frequency reached by exceeding a rating is not a result).

**In two lines.** On this netlist the worst corner misses the target: 1.3183 GHz at ss transistors, high resistors, 125 °C, 2.97 V, −48.9 %. On the supply-load netlist, the one the upstream layout implements, it misses it too: 2.5670 GHz at ss transistors, high resistors, −40 °C, 2.97 V, −0.5 %, with 2580 µA of tail current set, 3 times the upstream's last point. With every finger on, the fingers cost about 51 % of the frequency at the fingered netlist's slow corner in ngspice, whose reading of a multi-finger PMOS is a sixth below Xyce's ([`upstream-typical-point`](../upstream-typical-point/README.md)). Everything here is schematic level, no layout parasitics, and not a spec result: the [spec](../../spec/target-spec.md) asks for the worst corner on the extracted netlist, which is issue #8.

The companion bench [`max-frequency-supply-load`](../max-frequency-supply-load/README.md) runs the same measurement on the other committed netlist, the loop loads tied straight to the supply, with a sweep carried on to 8192 µA and a finer step because that netlist is faster. This README states the method and the comparison; that one carries its own tables.

The active [testbench](testbench/tb.json) uses a 20–48 ns window and the
late-cycle counter. Its 41–48 ns final quarter can fit two complete periods
of a steady 500 MHz signal at any phase. The results below use the windows
and counter in their frozen records.

## The records

| Record | Points | What it is |
|---|---|---|
| [`20261206-183157-ec8b28f`](records/20261206-183157-ec8b28f.md) | 144 | The first record: fast transistors with low resistors (`ff_res_min`) only, over sixteen tail currents, measured over 20 ns to 60 ns. It showed where the top of a corner lies and that the deck could be shortened; the full record supersedes it. |
| [`20261206-190521-d1c9fb9`](records/20261206-190521-d1c9fb9.md) | 1215 | **The sweep: every corner of the matrix over nine tail currents.** |
| [`20261206-190609-d1c9fb9`](records/20261206-190609-d1c9fb9.md) | 81 | The time-step check at `ff_res_min`: the same 81 points at half the maximum time step. |
| [`20261206-190608-d1c9fb9`](records/20261206-190608-d1c9fb9.md) | 81 | The time-step check at `ss_res_max`: the same 81 points at half the maximum time step. |

All were taken on 2026-12-06 on the Spot batch fleet, ngspice-47 against gf180mcuD at open_pdks `f6eeac7`, and each states its window, time step, delivered tail currents and the worst terminal-pair voltage of every device over the whole transient.

To append a record, from `sim/`:

```
python3 -m harness.cli run max-frequency-pfet-fingers --backend batch --wait-for-capacity 600
python3 -m harness.cli corner max-frequency-pfet-fingers ff_res_min --backend batch \
    --wait-for-capacity 600 --tmax-scale 0.5
python3 max-frequency-pfet-fingers/diagnostics/top_frequency.py --fingers 20261206-190521-d1c9fb9 \
    --supply 20261206-191854-c3731c8 --supply 20261206-191856-c3731c8 \
    --supply 20261206-194013-ccb53ff --supply 20261206-194825-cc1270e \
    --step-fingers 20261206-190609-d1c9fb9 --step-fingers 20261206-190608-d1c9fb9 \
    --step-supply 20261206-191855-c3731c8 --step-supply 20261206-193943-ccb53ff
```

`diagnostics/top_frequency.py` reads the records it is named and prints every table in the two READMEs; it writes no record.

## Result: pfet-fingers netlist

Record [`20261206-190521-d1c9fb9`](records/20261206-190521-d1c9fb9.md) holds all 1215 points: 135 corners over 9 tail currents. The top frequency of a corner is the highest frequency among its points that sustain the oscillation and stay inside the PDK ratings ([`diagnostics/top_frequency.py`](diagnostics/top_frequency.py) reads them; it writes nothing).

**The worst corner misses the target.** Over all supplies the lowest top frequency of the pfet-fingers netlist is **1.3183 GHz at ss transistors, high resistors, 125 °C, 2.97 V, −48.9 % against the 2.5794 GHz target**, 1261.2 MHz short of it; over the supplies of 3.3 V and above it is **1.5361 GHz at ss transistors, high resistors, 125 °C, 3.30 V, −40.4 %**.

The record states the shortfall; the target is not proposed to be relaxed (DR-004). Halving the time step moves this corner's top by 0.05 MHz (35 ppm; the time-step check below), so the shortfall is not the step's doing.

38 of the 135 corners reach the target over all supplies and 33 of the 90 at 3.3 V and above; none of the corners with ss transistors does. The highest top frequency is 3.6596 GHz (+41.9 %) at ff transistors, low resistors, −40 °C, 3.63 V.

The top lies between 512 µA and 2048 µA of tail current set. The mirror compresses at high current: at the worst corner each stage is delivered 361 µA of the 512 µA set, with a differential amplitude of 1.841 V.

At 31 corners the top is the last point of the sweep, 2048 µA, so the frequency had not stopped rising there: 25 °C and 125 °C. The rise over the last step is at most 0.21 % at any of them, and it is shrinking from step to step, so if that goes on the true top of those corners is at most about 1.6 % above the frequency recorded. Those tops are lower bounds.

The oscillation stops at the bottom of the sweep at 41 corners: a tail current of 64 µA or less does not sustain it (25 °C and 125 °C), ff and fs and sf and ss and tt transistors. Those points are recorded without a frequency; they are outcomes of the sweep, not failures of the bench.

Every point of the sweep stays inside the PDK ratings over the whole transient, start-up and kick included, so no point is excluded from a top.

### Top frequency at every corner, against the target

GHz, with the margin against the 2.5794141 GHz target in brackets.

| Transistor | Resistor | Temp (C) | 2.97 V | 3.30 V | 3.63 V |
|---|---|---|---|---|---|
| tt | typical | −40 | 2.2401 (−13.2 %) | 2.5174 (−2.4 %) | 2.7720 (+7.5 %) |
| tt | typical | 25 | 2.0408 (−20.9 %) | 2.3136 (−10.3 %) | 2.5623 (−0.7 %) |
| tt | typical | 125 | 1.8097 (−29.8 %) | 2.0683 (−19.8 %) | 2.3039 (−10.7 %) |
| tt | min | −40 | 2.3405 (−9.3 %) | 2.6486 (+2.7 %) | 2.9164 (+13.1 %) |
| tt | min | 25 | 2.0991 (−18.6 %) | 2.3940 (−7.2 %) | 2.6615 (+3.2 %) |
| tt | min | 125 | 1.8237 (−29.3 %) | 2.1009 (−18.6 %) | 2.3556 (−8.7 %) |
| tt | max | −40 | 2.1346 (−17.2 %) | 2.3941 (−7.2 %) | 2.6166 (+1.4 %) |
| tt | max | 25 | 1.9744 (−23.5 %) | 2.2279 (−13.6 %) | 2.4529 (−4.9 %) |
| tt | max | 125 | 1.7802 (−31.0 %) | 2.0209 (−21.7 %) | 2.2403 (−13.1 %) |
| ff | typical | −40 | 2.8746 (+11.4 %) | 3.1733 (+23.0 %) | 3.4346 (+33.2 %) |
| ff | typical | 25 | 2.6616 (+3.2 %) | 2.9566 (+14.6 %) | 3.2173 (+24.7 %) |
| ff | typical | 125 | 2.4048 (−6.8 %) | 2.6883 (+4.2 %) | 2.9458 (+14.2 %) |
| ff | min | −40 | 3.0346 (+17.6 %) | 3.3707 (+30.7 %) | 3.6596 (+41.9 %) |
| ff | min | 25 | 2.7614 (+7.1 %) | 3.0885 (+19.7 %) | 3.3772 (+30.9 %) |
| ff | min | 125 | 2.4491 (−5.1 %) | 2.7541 (+6.8 %) | 3.0352 (+17.7 %) |
| ff | max | −40 | 2.7136 (+5.2 %) | 2.9812 (+15.6 %) | 3.2307 (+25.2 %) |
| ff | max | 25 | 2.5510 (−1.1 %) | 2.8168 (+9.2 %) | 3.0607 (+18.7 %) |
| ff | max | 125 | 2.3448 (−9.1 %) | 2.6061 (+1.0 %) | 2.8405 (+10.1 %) |
| ss | typical | −40 | 1.7052 (−33.9 %) | 1.9631 (−23.9 %) | 2.1885 (−15.2 %) |
| ss | typical | 25 | 1.5272 (−40.8 %) | 1.7764 (−31.1 %) | 1.9975 (−22.6 %) |
| ss | typical | 125 | 1.3272 (−48.5 %) | 1.5570 (−39.6 %) | 1.7693 (−31.4 %) |
| ss | min | −40 | 1.7522 (−32.1 %) | 2.0379 (−21.0 %) | 2.2878 (−11.3 %) |
| ss | min | 25 | 1.5447 (−40.1 %) | 1.8168 (−29.6 %) | 2.0576 (−20.2 %) |
| ss | min | 125 | 1.3253 (−48.6 %) | 1.5695 (−39.2 %) | 1.7938 (−30.5 %) |
| ss | max | −40 | 1.6458 (−36.2 %) | 1.8809 (−27.1 %) | 2.0930 (−18.9 %) |
| ss | max | 25 | 1.4954 (−42.0 %) | 1.7249 (−33.1 %) | 1.9340 (−25.0 %) |
| ss | max | 125 | 1.3183 (−48.9 %) | 1.5361 (−40.4 %) | 1.7352 (−32.7 %) |
| fs | typical | −40 | 2.3485 (−9.0 %) | 2.6762 (+3.8 %) | 2.9609 (+14.8 %) |
| fs | typical | 25 | 2.1203 (−17.8 %) | 2.4348 (−5.6 %) | 2.7129 (+5.2 %) |
| fs | typical | 125 | 1.8588 (−27.9 %) | 2.1495 (−16.7 %) | 2.4204 (−6.2 %) |
| fs | min | −40 | 2.4236 (−6.0 %) | 2.7760 (+7.6 %) | 3.0945 (+20.0 %) |
| fs | min | 25 | 2.1483 (−16.7 %) | 2.4913 (−3.4 %) | 2.7965 (+8.4 %) |
| fs | min | 125 | 1.8566 (−28.0 %) | 2.1668 (−16.0 %) | 2.4500 (−5.0 %) |
| fs | max | −40 | 2.2670 (−12.1 %) | 2.5633 (−0.6 %) | 2.8153 (+9.1 %) |
| fs | max | 25 | 2.0724 (−19.7 %) | 2.3623 (−8.4 %) | 2.6176 (+1.5 %) |
| fs | max | 125 | 1.8441 (−28.5 %) | 2.1230 (−17.7 %) | 2.3730 (−8.0 %) |
| sf | typical | −40 | 2.1200 (−17.8 %) | 2.3628 (−8.4 %) | 2.5832 (+0.1 %) |
| sf | typical | 25 | 1.9560 (−24.2 %) | 2.1939 (−14.9 %) | 2.4087 (−6.6 %) |
| sf | typical | 125 | 1.7489 (−32.2 %) | 1.9757 (−23.4 %) | 2.1841 (−15.3 %) |
| sf | min | −40 | 2.2370 (−13.3 %) | 2.5100 (−2.7 %) | 2.7443 (+6.4 %) |
| sf | min | 25 | 2.0300 (−21.3 %) | 2.2888 (−11.3 %) | 2.5226 (−2.2 %) |
| sf | min | 125 | 1.7835 (−30.9 %) | 2.0269 (−21.4 %) | 2.2512 (−12.7 %) |
| sf | max | −40 | 2.0020 (−22.4 %) | 2.2261 (−13.7 %) | 2.4236 (−6.0 %) |
| sf | max | 25 | 1.8760 (−27.3 %) | 2.0940 (−18.8 %) | 2.2898 (−11.2 %) |
| sf | max | 125 | 1.7039 (−33.9 %) | 1.9155 (−25.7 %) | 2.1080 (−18.3 %) |

### Tail current at the top of every corner

Set, and delivered to each stage in brackets, in µA.

| Transistor | Resistor | Temp (C) | 2.97 V | 3.30 V | 3.63 V |
|---|---|---|---|---|---|
| tt | typical | −40 | 645.1 (527.9) | 812.7 (632.6) | 812.7 (719.9) |
| tt | typical | 25 | 645.1 (498.2) | 645.1 (584.8) | 812.7 (695.9) |
| tt | typical | 125 | 1625 (470.4) | 2048 (578.1) | 2048 (685.7) |
| tt | min | −40 | 645.1 (568.2) | 812.7 (688.9) | 812.7 (775.8) |
| tt | min | 25 | 645.1 (529.6) | 812.7 (648.9) | 812.7 (747) |
| tt | min | 125 | 645.1 (474.5) | 2048 (613.1) | 2048 (734.5) |
| tt | max | −40 | 645.1 (489.7) | 645.1 (567) | 812.7 (662.9) |
| tt | max | 25 | 1290 (483.2) | 645.1 (548.9) | 812.7 (646.5) |
| tt | max | 125 | 2048 (449.3) | 2048 (544) | 2048 (640.2) |
| ff | typical | −40 | 645.1 (579.7) | 812.7 (689.2) | 812.7 (768.1) |
| ff | typical | 25 | 2048 (596.3) | 812.7 (668.9) | 812.7 (754.3) |
| ff | typical | 125 | 2048 (552) | 2048 (660.4) | 2048 (770.9) |
| ff | min | −40 | 812.7 (656.1) | 812.7 (753) | 1024 (885.6) |
| ff | min | 25 | 2048 (648.8) | 812.7 (725) | 1024 (856.7) |
| ff | min | 125 | 2048 (589.8) | 2048 (712.5) | 2048 (838.3) |
| ff | max | −40 | 645.1 (535.1) | 645.1 (605.7) | 812.7 (708.6) |
| ff | max | 25 | 1625 (546.3) | 812.7 (617.4) | 812.7 (699.8) |
| ff | max | 125 | 2048 (516.3) | 2048 (613.1) | 2048 (711.3) |
| ss | typical | −40 | 512 (451.3) | 645.1 (553.4) | 812.7 (657.8) |
| ss | typical | 25 | 512 (418.1) | 645.1 (519.4) | 812.7 (623.9) |
| ss | typical | 125 | 512 (373.5) | 645.1 (469.9) | 1625 (590.3) |
| ss | min | −40 | 512 (474) | 645.1 (589.1) | 812.7 (709.4) |
| ss | min | 25 | 512 (435) | 645.1 (547.1) | 812.7 (664.5) |
| ss | min | 125 | 512 (384.8) | 512 (473.6) | 645.1 (583.8) |
| ss | max | −40 | 512 (426.7) | 645.1 (517.5) | 645.1 (590.1) |
| ss | max | 25 | 512 (399.9) | 645.1 (491.3) | 645.1 (569.3) |
| ss | max | 125 | 512 (361) | 1290 (463.9) | 2048 (562.8) |
| fs | typical | −40 | 645.1 (510.1) | 645.1 (597.1) | 812.7 (708.3) |
| fs | typical | 25 | 512 (462.4) | 645.1 (568.7) | 812.7 (679.1) |
| fs | typical | 125 | 512 (418.9) | 1625 (544.7) | 2048 (657.6) |
| fs | min | −40 | 645.1 (543.6) | 812.7 (666.2) | 812.7 (763.3) |
| fs | min | 25 | 512 (482.3) | 645.1 (600.3) | 812.7 (726.1) |
| fs | min | 125 | 512 (434) | 645.1 (545.8) | 812.7 (666) |
| fs | max | −40 | 512 (463.3) | 645.1 (558.3) | 812.7 (654.2) |
| fs | max | 25 | 512 (440.4) | 645.1 (535.8) | 812.7 (633.7) |
| fs | max | 125 | 1290 (419.6) | 2048 (520.6) | 2048 (619.1) |
| sf | typical | −40 | 645.1 (538.2) | 812.7 (642.1) | 812.7 (726) |
| sf | typical | 25 | 1625 (540) | 1625 (642.1) | 812.7 (706) |
| sf | typical | 125 | 2048 (497.2) | 2048 (600.2) | 2048 (705.6) |
| sf | min | −40 | 645.1 (582) | 812.7 (702.5) | 1024 (826) |
| sf | min | 25 | 1625 (582.8) | 1625 (699.5) | 1024 (791.6) |
| sf | min | 125 | 2048 (527.7) | 2048 (643.4) | 2048 (762.4) |
| sf | max | −40 | 645.1 (497) | 645.1 (571.3) | 812.7 (667.2) |
| sf | max | 25 | 1625 (500.6) | 1625 (591.3) | 812.7 (653.9) |
| sf | max | 125 | 2048 (467.9) | 2048 (560.3) | 2048 (654.6) |

### What transistor speed, resistor value and temperature cost

One factor at a time from the typical corner (tt, typical resistors, 25 °C, 3.3 V): the top frequency of the corner where that factor alone takes its slowest and its fastest level.

| Factor | Typical corner (GHz) | Slowest level | There (GHz) | Cost | Fastest level | There (GHz) | Gain |
|---|---|---|---|---|---|---|---|
| transistor speed | 2.3136 | ss | 1.7764 | −23.2 % | ff | 2.9566 | +27.8 % |
| resistor value | 2.3136 | max | 2.2279 | −3.7 % | min | 2.3940 | +3.5 % |
| temperature | 2.3136 | 125 °C | 2.0683 | −10.6 % | −40 °C | 2.5174 | +8.8 % |

On its own, **transistor speed** costs the most: 23.2 % of the typical corner's top frequency, against 3.7 % for resistor value and 10.6 % for temperature. The worst corner stacks the slow levels of all three with the lowest supply.

### Every corner against the target

The top frequency, the tail current set and delivered there, the differential amplitude, and what the sweep found at that corner.

| Transistor | Resistor | Temp (C) | Supply (V) | Top frequency (GHz) | Against target | Tail current set (uA) | Tail current delivered (uA) | Differential amplitude (V) | Note |
|---|---|---|---|---|---|---|---|---|---|
| tt | typical | −40 | 2.97 | 2.2401 | −13.16 % | 645.08 | 527.867 | 1.9381 | stopped rising below the top of the sweep |
| tt | typical | −40 | 3.30 | 2.5174 | −2.40 % | 812.749 | 632.623 | 2.1507 | stopped rising below the top of the sweep |
| tt | typical | −40 | 3.63 | 2.7720 | +7.47 % | 812.749 | 719.914 | 2.2343 | stopped rising below the top of the sweep |
| tt | typical | 25 | 2.97 | 2.0408 | −20.88 % | 645.08 | 498.247 | 1.8906 | stopped rising below the top of the sweep |
| tt | typical | 25 | 3.30 | 2.3136 | −10.31 % | 645.08 | 584.8 | 1.9864 | stopped rising below the top of the sweep |
| tt | typical | 25 | 3.63 | 2.5623 | −0.66 % | 812.749 | 695.883 | 2.2130 | stopped rising below the top of the sweep |
| tt | typical | 125 | 2.97 | 1.8097 | −29.84 % | 1625.5 | 470.419 | 1.9151 | not sustained at 64 uA |
| tt | typical | 125 | 3.30 | 2.0683 | −19.81 % | 2048 | 578.095 | 2.1255 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | typical | 125 | 3.63 | 2.3039 | −10.68 % | 2048 | 685.67 | 2.3073 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | min | −40 | 2.97 | 2.3405 | −9.26 % | 645.08 | 568.157 | 1.8538 | stopped rising below the top of the sweep |
| tt | min | −40 | 3.30 | 2.6486 | +2.68 % | 812.749 | 688.896 | 2.0778 | stopped rising below the top of the sweep |
| tt | min | −40 | 3.63 | 2.9164 | +13.06 % | 812.749 | 775.761 | 2.1630 | stopped rising below the top of the sweep |
| tt | min | 25 | 2.97 | 2.0991 | −18.62 % | 645.08 | 529.582 | 1.7831 | stopped rising below the top of the sweep |
| tt | min | 25 | 3.30 | 2.3940 | −7.19 % | 812.749 | 648.903 | 2.0130 | not sustained at 64 uA |
| tt | min | 25 | 3.63 | 2.6615 | +3.18 % | 812.749 | 747.041 | 2.1154 | not sustained at 64 uA |
| tt | min | 125 | 2.97 | 1.8237 | −29.30 % | 645.08 | 474.516 | 1.6319 | not sustained at 64 uA |
| tt | min | 125 | 3.30 | 2.1009 | −18.55 % | 2048 | 613.084 | 2.0194 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | min | 125 | 3.63 | 2.3556 | −8.68 % | 2048 | 734.485 | 2.2094 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | max | −40 | 2.97 | 2.1346 | −17.24 % | 645.08 | 489.66 | 1.9793 | stopped rising below the top of the sweep |
| tt | max | −40 | 3.30 | 2.3941 | −7.18 % | 645.08 | 567.034 | 2.0568 | stopped rising below the top of the sweep |
| tt | max | −40 | 3.63 | 2.6166 | +1.44 % | 812.749 | 662.868 | 2.2718 | stopped rising below the top of the sweep |
| tt | max | 25 | 2.97 | 1.9744 | −23.45 % | 1290.16 | 483.167 | 2.0810 | stopped rising below the top of the sweep |
| tt | max | 25 | 3.30 | 2.2279 | −13.63 % | 645.08 | 548.91 | 2.0455 | stopped rising below the top of the sweep |
| tt | max | 25 | 3.63 | 2.4529 | −4.91 % | 812.749 | 646.463 | 2.2598 | stopped rising below the top of the sweep |
| tt | max | 125 | 2.97 | 1.7802 | −30.98 % | 2048 | 449.312 | 1.9996 | at the top of the sweep: still rising |
| tt | max | 125 | 3.30 | 2.0209 | −21.65 % | 2048 | 543.953 | 2.1762 | at the top of the sweep: still rising |
| tt | max | 125 | 3.63 | 2.2403 | −13.15 % | 2048 | 640.154 | 2.3474 | at the top of the sweep: still rising |
| ff | typical | −40 | 2.97 | 2.8746 | +11.44 % | 645.08 | 579.731 | 1.7671 | stopped rising below the top of the sweep |
| ff | typical | −40 | 3.30 | 3.1733 | +23.02 % | 812.749 | 689.172 | 1.9636 | stopped rising below the top of the sweep |
| ff | typical | −40 | 3.63 | 3.4346 | +33.16 % | 812.749 | 768.149 | 2.0319 | stopped rising below the top of the sweep |
| ff | typical | 25 | 2.97 | 2.6616 | +3.19 % | 2048 | 596.344 | 1.9760 | at the top of the sweep: still rising |
| ff | typical | 25 | 3.30 | 2.9566 | +14.62 % | 812.749 | 668.931 | 1.9467 | stopped rising below the top of the sweep |
| ff | typical | 25 | 3.63 | 3.2173 | +24.73 % | 812.749 | 754.337 | 2.0268 | stopped rising below the top of the sweep |
| ff | typical | 125 | 2.97 | 2.4048 | −6.77 % | 2048 | 551.984 | 1.8446 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | typical | 125 | 3.30 | 2.6883 | +4.22 % | 2048 | 660.385 | 2.0108 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | typical | 125 | 3.63 | 2.9458 | +14.20 % | 2048 | 770.877 | 2.1719 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | −40 | 2.97 | 3.0346 | +17.65 % | 812.749 | 656.096 | 1.8348 | stopped rising below the top of the sweep |
| ff | min | −40 | 3.30 | 3.3707 | +30.68 % | 812.749 | 753.037 | 1.9121 | stopped rising below the top of the sweep |
| ff | min | −40 | 3.63 | 3.6596 | +41.88 % | 1024 | 885.616 | 2.1334 | stopped rising below the top of the sweep |
| ff | min | 25 | 2.97 | 2.7614 | +7.06 % | 2048 | 648.799 | 1.9493 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | 25 | 3.30 | 3.0885 | +19.74 % | 812.749 | 724.957 | 1.8820 | not sustained at 64 uA |
| ff | min | 25 | 3.63 | 3.3772 | +30.93 % | 1024 | 856.693 | 2.1026 | not sustained at 64 uA |
| ff | min | 125 | 2.97 | 2.4491 | −5.05 % | 2048 | 589.831 | 1.7775 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | 125 | 3.30 | 2.7541 | +6.77 % | 2048 | 712.529 | 1.9535 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | 125 | 3.63 | 3.0352 | +17.67 % | 2048 | 838.253 | 2.1226 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | max | −40 | 2.97 | 2.7136 | +5.20 % | 645.08 | 535.086 | 1.7962 | stopped rising below the top of the sweep |
| ff | max | −40 | 3.30 | 2.9812 | +15.58 % | 645.08 | 605.658 | 1.8606 | stopped rising below the top of the sweep |
| ff | max | −40 | 3.63 | 3.2307 | +25.25 % | 812.749 | 708.635 | 2.0565 | stopped rising below the top of the sweep |
| ff | max | 25 | 2.97 | 2.5510 | −1.10 % | 1625.5 | 546.271 | 1.9478 | stopped rising below the top of the sweep |
| ff | max | 25 | 3.30 | 2.8168 | +9.20 % | 812.749 | 617.36 | 1.9695 | stopped rising below the top of the sweep |
| ff | max | 25 | 3.63 | 3.0607 | +18.66 % | 812.749 | 699.828 | 2.0617 | stopped rising below the top of the sweep |
| ff | max | 125 | 2.97 | 2.3448 | −9.10 % | 2048 | 516.316 | 1.8699 | at the top of the sweep: still rising |
| ff | max | 125 | 3.30 | 2.6061 | +1.03 % | 2048 | 613.059 | 2.0273 | at the top of the sweep: still rising |
| ff | max | 125 | 3.63 | 2.8405 | +10.12 % | 2048 | 711.348 | 2.1812 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | typical | −40 | 2.97 | 1.7052 | −33.89 % | 512 | 451.315 | 1.9475 | stopped rising below the top of the sweep |
| ss | typical | −40 | 3.30 | 1.9631 | −23.89 % | 645.08 | 553.417 | 2.1800 | stopped rising below the top of the sweep |
| ss | typical | −40 | 3.63 | 2.1885 | −15.15 % | 812.749 | 657.777 | 2.4269 | stopped rising below the top of the sweep |
| ss | typical | 25 | 2.97 | 1.5272 | −40.79 % | 512 | 418.143 | 1.8747 | stopped rising below the top of the sweep |
| ss | typical | 25 | 3.30 | 1.7764 | −31.13 % | 645.08 | 519.423 | 2.1169 | stopped rising below the top of the sweep |
| ss | typical | 25 | 3.63 | 1.9975 | −22.56 % | 812.749 | 623.916 | 2.3647 | stopped rising below the top of the sweep |
| ss | typical | 125 | 2.97 | 1.3272 | −48.55 % | 512 | 373.468 | 1.7194 | stopped rising below the top of the sweep |
| ss | typical | 125 | 3.30 | 1.5570 | −39.64 % | 645.08 | 469.883 | 1.9627 | not sustained at 64 uA |
| ss | typical | 125 | 3.63 | 1.7693 | −31.41 % | 1625.5 | 590.347 | 2.3542 | not sustained at 64 uA |
| ss | min | −40 | 2.97 | 1.7522 | −32.07 % | 512 | 474.023 | 1.8215 | stopped rising below the top of the sweep |
| ss | min | −40 | 3.30 | 2.0379 | −20.99 % | 645.08 | 589.139 | 2.0621 | stopped rising below the top of the sweep |
| ss | min | −40 | 3.63 | 2.2878 | −11.31 % | 812.749 | 709.36 | 2.3143 | stopped rising below the top of the sweep |
| ss | min | 25 | 2.97 | 1.5447 | −40.11 % | 512 | 435.024 | 1.7190 | stopped rising below the top of the sweep |
| ss | min | 25 | 3.30 | 1.8168 | −29.57 % | 645.08 | 547.122 | 1.9673 | stopped rising below the top of the sweep |
| ss | min | 25 | 3.63 | 2.0576 | −20.23 % | 812.749 | 664.47 | 2.2243 | not sustained at 64 uA |
| ss | min | 125 | 2.97 | 1.3253 | −48.62 % | 512 | 384.821 | 1.5437 | not sustained at 64 uA |
| ss | min | 125 | 3.30 | 1.5695 | −39.15 % | 512 | 473.593 | 1.6736 | not sustained at 64 uA |
| ss | min | 125 | 3.63 | 1.7938 | −30.46 % | 645.08 | 583.766 | 1.9217 | not sustained at 64 uA |
| ss | max | −40 | 2.97 | 1.6458 | −36.20 % | 512 | 426.736 | 2.0229 | stopped rising below the top of the sweep |
| ss | max | −40 | 3.30 | 1.8809 | −27.08 % | 645.08 | 517.507 | 2.2481 | stopped rising below the top of the sweep |
| ss | max | −40 | 3.63 | 2.0930 | −18.86 % | 645.08 | 590.082 | 2.3269 | stopped rising below the top of the sweep |
| ss | max | 25 | 2.97 | 1.4954 | −42.03 % | 512 | 399.911 | 1.9743 | stopped rising below the top of the sweep |
| ss | max | 25 | 3.30 | 1.7249 | −33.13 % | 645.08 | 491.261 | 2.2053 | stopped rising below the top of the sweep |
| ss | max | 25 | 3.63 | 1.9340 | −25.02 % | 645.08 | 569.305 | 2.3064 | stopped rising below the top of the sweep |
| ss | max | 125 | 2.97 | 1.3183 | −48.89 % | 512 | 361.002 | 1.8407 | stopped rising below the top of the sweep |
| ss | max | 125 | 3.30 | 1.5361 | −40.45 % | 1290.16 | 463.85 | 2.2216 | stopped rising below the top of the sweep |
| ss | max | 125 | 3.63 | 1.7352 | −32.73 % | 2048 | 562.769 | 2.4720 | at the top of the sweep: still rising |
| fs | typical | −40 | 2.97 | 2.3485 | −8.95 % | 645.08 | 510.066 | 1.9049 | stopped rising below the top of the sweep |
| fs | typical | −40 | 3.30 | 2.6762 | +3.75 % | 645.08 | 597.124 | 1.9557 | stopped rising below the top of the sweep |
| fs | typical | −40 | 3.63 | 2.9609 | +14.79 % | 812.749 | 708.286 | 2.1619 | stopped rising below the top of the sweep |
| fs | typical | 25 | 2.97 | 2.1203 | −17.80 % | 512 | 462.405 | 1.7443 | stopped rising below the top of the sweep |
| fs | typical | 25 | 3.30 | 2.4348 | −5.61 % | 645.08 | 568.67 | 1.9414 | stopped rising below the top of the sweep |
| fs | typical | 25 | 3.63 | 2.7129 | +5.18 % | 812.749 | 679.09 | 2.1554 | stopped rising below the top of the sweep |
| fs | typical | 125 | 2.97 | 1.8588 | −27.94 % | 512 | 418.906 | 1.6542 | stopped rising below the top of the sweep |
| fs | typical | 125 | 3.30 | 2.1495 | −16.67 % | 1625.5 | 544.71 | 2.0815 | not sustained at 64 uA |
| fs | typical | 125 | 3.63 | 2.4204 | −6.16 % | 2048 | 657.562 | 2.2692 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | min | −40 | 2.97 | 2.4236 | −6.04 % | 645.08 | 543.638 | 1.8322 | stopped rising below the top of the sweep |
| fs | min | −40 | 3.30 | 2.7760 | +7.62 % | 812.749 | 666.219 | 2.0396 | stopped rising below the top of the sweep |
| fs | min | −40 | 3.63 | 3.0945 | +19.97 % | 812.749 | 763.29 | 2.0997 | stopped rising below the top of the sweep |
| fs | min | 25 | 2.97 | 2.1483 | −16.71 % | 512 | 482.271 | 1.6463 | stopped rising below the top of the sweep |
| fs | min | 25 | 3.30 | 2.4913 | −3.41 % | 645.08 | 600.328 | 1.8491 | stopped rising below the top of the sweep |
| fs | min | 25 | 3.63 | 2.7965 | +8.41 % | 812.749 | 726.062 | 2.0691 | not sustained at 64 uA |
| fs | min | 125 | 2.97 | 1.8566 | −28.02 % | 512 | 433.975 | 1.5313 | not sustained at 64 uA |
| fs | min | 125 | 3.30 | 2.1668 | −16.00 % | 645.08 | 545.771 | 1.7412 | not sustained at 64 uA |
| fs | min | 125 | 3.63 | 2.4500 | −5.02 % | 812.749 | 665.979 | 1.9632 | not sustained at 64 uA |
| fs | max | −40 | 2.97 | 2.2670 | −12.11 % | 512 | 463.34 | 1.8083 | stopped rising below the top of the sweep |
| fs | max | −40 | 3.30 | 2.5633 | −0.63 % | 645.08 | 558.291 | 1.9895 | stopped rising below the top of the sweep |
| fs | max | −40 | 3.63 | 2.8153 | +9.14 % | 812.749 | 654.211 | 2.1905 | stopped rising below the top of the sweep |
| fs | max | 25 | 2.97 | 2.0724 | −19.65 % | 512 | 440.413 | 1.8017 | stopped rising below the top of the sweep |
| fs | max | 25 | 3.30 | 2.3623 | −8.42 % | 645.08 | 535.839 | 1.9920 | stopped rising below the top of the sweep |
| fs | max | 25 | 3.63 | 2.6176 | +1.48 % | 812.749 | 633.747 | 2.1925 | stopped rising below the top of the sweep |
| fs | max | 125 | 2.97 | 1.8441 | −28.51 % | 1290.16 | 419.592 | 1.9397 | stopped rising below the top of the sweep |
| fs | max | 125 | 3.30 | 2.1230 | −17.70 % | 2048 | 520.552 | 2.1418 | at the top of the sweep: still rising |
| fs | max | 125 | 3.63 | 2.3730 | −8.00 % | 2048 | 619.135 | 2.2945 | at the top of the sweep: still rising |
| sf | typical | −40 | 2.97 | 2.1200 | −17.81 % | 645.08 | 538.207 | 1.9678 | stopped rising below the top of the sweep |
| sf | typical | −40 | 3.30 | 2.3628 | −8.40 % | 812.749 | 642.089 | 2.1952 | stopped rising below the top of the sweep |
| sf | typical | −40 | 3.63 | 2.5832 | +0.15 % | 812.749 | 726.037 | 2.3012 | stopped rising below the top of the sweep |
| sf | typical | 25 | 2.97 | 1.9560 | −24.17 % | 1625.5 | 539.952 | 2.0855 | stopped rising below the top of the sweep |
| sf | typical | 25 | 3.30 | 2.1939 | −14.95 % | 1625.5 | 642.116 | 2.2749 | stopped rising below the top of the sweep |
| sf | typical | 25 | 3.63 | 2.4087 | −6.62 % | 812.749 | 705.956 | 2.2616 | stopped rising below the top of the sweep |
| sf | typical | 125 | 2.97 | 1.7489 | −32.20 % | 2048 | 497.237 | 1.9268 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | typical | 125 | 3.30 | 1.9757 | −23.41 % | 2048 | 600.239 | 2.1315 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | typical | 125 | 3.63 | 2.1841 | −15.33 % | 2048 | 705.62 | 2.3285 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | −40 | 2.97 | 2.2370 | −13.27 % | 645.08 | 581.964 | 1.8717 | stopped rising below the top of the sweep |
| sf | min | −40 | 3.30 | 2.5100 | −2.69 % | 812.749 | 702.532 | 2.1090 | stopped rising below the top of the sweep |
| sf | min | −40 | 3.63 | 2.7443 | +6.39 % | 1024 | 825.994 | 2.3569 | stopped rising below the top of the sweep |
| sf | min | 25 | 2.97 | 2.0300 | −21.30 % | 1625.5 | 582.848 | 1.9925 | not sustained at 64 uA |
| sf | min | 25 | 3.30 | 2.2888 | −11.27 % | 1625.5 | 699.53 | 2.1944 | not sustained at 64 uA |
| sf | min | 25 | 3.63 | 2.5226 | −2.20 % | 1024 | 791.58 | 2.2716 | not sustained at 64 uA |
| sf | min | 125 | 2.97 | 1.7835 | −30.86 % | 2048 | 527.724 | 1.7943 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | 125 | 3.30 | 2.0269 | −21.42 % | 2048 | 643.397 | 2.0063 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | 125 | 3.63 | 2.2512 | −12.73 % | 2048 | 762.444 | 2.2117 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | max | −40 | 2.97 | 2.0020 | −22.38 % | 645.08 | 496.964 | 2.0199 | stopped rising below the top of the sweep |
| sf | max | −40 | 3.30 | 2.2261 | −13.70 % | 645.08 | 571.346 | 2.1206 | stopped rising below the top of the sweep |
| sf | max | −40 | 3.63 | 2.4236 | −6.04 % | 812.749 | 667.151 | 2.3485 | stopped rising below the top of the sweep |
| sf | max | 25 | 2.97 | 1.8760 | −27.27 % | 1625.5 | 500.598 | 2.1226 | stopped rising below the top of the sweep |
| sf | max | 25 | 3.30 | 2.0940 | −18.82 % | 1625.5 | 591.257 | 2.3015 | stopped rising below the top of the sweep |
| sf | max | 25 | 3.63 | 2.2898 | −11.23 % | 812.749 | 653.91 | 2.3189 | stopped rising below the top of the sweep |
| sf | max | 125 | 2.97 | 1.7039 | −33.94 % | 2048 | 467.857 | 2.0031 | at the top of the sweep: still rising |
| sf | max | 125 | 3.30 | 1.9155 | −25.74 % | 2048 | 560.335 | 2.1974 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | max | 125 | 3.63 | 2.1080 | −18.28 % | 2048 | 654.584 | 2.3848 | at the top of the sweep: still rising; not sustained at 64 uA |

### The typical corner repeats `upstream-typical-point`

Load code 0 at tt, typical resistors, 25 °C and 3.3 V: this bench against record [`20261205-120106-a62e0e9`](../upstream-typical-point/records/20261205-120106-a62e0e9.md) of issue #5, which measures 50 periods in 20 ns to 60 ns at a 4.166666666 ps step.

| Tail current set | `upstream-typical-point` (GHz) | This bench (GHz) | Change |
|---|---|---|---|
| 64u | 1.6552 | 1.6553 | +66 ppm |
| 322.5398u | 1.7717 | 1.7719 | +89 ppm |
| 512u | 2.1806 | 2.1810 | +151 ppm |
| 645.0796u | 2.3132 | 2.3136 | +150 ppm |
| 812.7493u | 2.3128 | 2.3132 | +139 ppm |
| 1024u | 2.3109 | 2.3112 | +129 ppm |

This bench reads 66 to 151 ppm higher: its step is finer (3.125 ps against 4.166666666 ps) and halving the step raises a frequency, as the time-step checks below show. The typical corner of this netlist misses the target by 265.8 MHz at its top.

### The time-step check at fast transistors with low resistors

Record [`20261206-190609-d1c9fb9`](records/20261206-190609-d1c9fb9.md) repeats this bench at fast transistors with low resistors with the maximum time step halved (`--tmax-scale 0.5`: 1.5625 ps against 3.125 ps). Over the 75 points that oscillate in both records the frequency moves by at most **1.353 MHz (380 ppm)**, at `ff_res_min_-40c_3.63v_load_code-0_tail_current-812.7493u`, and by 0.201 MHz at the slowest of them, ff_res_min_125c_2.97v_load_code-0_tail_current-322.5398u; the amplitude moves by at most 0.9 mV. Halving the step raises every one of these frequencies.

At the tops of the 9 corners the movement is between 0.280 MHz (114 ppm) and 1.272 MHz (348 ppm).

DR-004 item 4 asks that halving the step move a point by less than 129 kHz before its frequency supports the spec row; 75 of these 75 points move by that much or more. The decks of this bench therefore do not meet it. If the error keeps falling fourfold per halving, as trapezoidal integration predicts, the reading at the full step sits about four thirds of the movement from the step-independent frequency and the half-step reading one third of it. The bench that checks the row on the extracted netlist (#8) has to take a step about 3.2 times finer where the movement is largest, and carry this check again.

### The time-step check at slow transistors with high resistors

Record [`20261206-190608-d1c9fb9`](records/20261206-190608-d1c9fb9.md) repeats this bench at slow transistors with high resistors with the maximum time step halved (`--tmax-scale 0.5`: 1.5625 ps against 3.125 ps). Over the 81 points that oscillate in both records the frequency moves by at most **0.268 MHz (128 ppm)**, at `ss_res_max_-40c_3.63v_load_code-0_tail_current-645.0796u`, and by 0.032 MHz at the slowest of them, ss_res_max_125c_2.97v_load_code-0_tail_current-64u; the amplitude moves by at most 0.4 mV. Halving the step raises every one of these frequencies.

At the tops of the 9 corners the movement is between 0.046 MHz (35 ppm) and 0.268 MHz (128 ppm).

DR-004 item 4 asks that halving the step move a point by less than 129 kHz before its frequency supports the spec row; 21 of these 81 points move by that much or more. The decks of this bench therefore do not meet it. If the error keeps falling fourfold per halving, as trapezoidal integration predicts, the reading at the full step sits about four thirds of the movement from the step-independent frequency and the half-step reading one third of it. The worst corner of this page is 1.26 GHz from the target and the movement at its top 0.05 MHz, so the time step changes no conclusion here. The bench that checks the row on the extracted netlist (#8) has to take a step about 1.4 times finer where the movement is largest, and carry this check again.

## The two netlists side by side

- Over all supplies: the lowest top frequency is 1.3183 GHz (−48.9 %) with the fingers and 2.5670 GHz (−0.5 %) without them. At ss transistors, high resistors, 125 °C, 2.97 V the fingers cost 51 % of the frequency.

- Over the supplies of 3.3 V and above: the lowest top frequency is 1.5361 GHz (−40.4 %) with the fingers and 2.7238 GHz (+5.6 %) without them. At ss transistors, high resistors, 125 °C, 3.30 V the fingers cost 46 % of the frequency.

- At the typical corner the fingers cost 36 % (3.6068 GHz without them, 2.3136 GHz with them); at the slow corner above, 51 %. With every finger on their resistance is still in series with the 4 kΩ loop load, and in ngspice the eight- and sixteen-finger `pfet_03v3` devices conduct about half of what the same fingers conduct as single-finger devices (issue #5). The upstream layout has no fingers; the fingered schematic does, and on these numbers the fingers are what stands between the schematic and its target.

- The slowest temperature differs between the two. Along ss transistors with high resistors at 2.97 V the fingered netlist is slowest at 125 °C and the supply-load netlist at −40 °C; on the supply-load netlist 125 °C is the fastest temperature at every corner of the matrix.
- The fingered netlist is the slower one everywhere: its highest top frequency is 3.6596 GHz at ff transistors, low resistors, −40 °C, 3.63 V, the supply-load netlist's 4.9950 GHz at ff transistors, low resistors, 125 °C, 3.63 V.

## What is in the bench

- **The circuit** is [`upstream-typical-point`](../upstream-typical-point/README.md)'s, card for card: the two diode-connected bias mirrors fed by current sources, the 5 µA start-up kick at 1 ns across stage 2's outputs, the four 1 GΩ resistors and the ring. The bias parameter is `tail_current`; a test pins each card to that bench.
- **Load code 0** turns every PMOS finger on. The sweep axis `load_code` has that one level, so every record row names the code.
- **The sweep** is nine points of the upstream's octave step (`.STEP OCT vco_tail_current 4u 1024u 3`): its lowest point, 64 µA; 322.5 µA; and every point from 512 µA to 2048 µA. Above 512 µA the step has the upstream's own resolution, and it runs three points past the upstream's last one, 1024 µA, because that is where the step ended and not where the frequency stopped rising. Below 512 µA the frequency only falls from 64 µA to a dip and then rises (issue #5 at the typical corner; the first record here at fast transistors), so the points there are thinned to the two ends of that range.
- **The measurement**: 10 averaged rising zero-crossing periods of `v(clk_0) − v(clk_2)` from the first crossing after 20 ns; amplitude is half the peak-to-peak over the same 20 ns to 40 ns window; the delivered loop-tail current of each stage is averaged over it. A point is sustained with at least 11 crossings in the window and an amplitude of at least 1 mV; otherwise it is recorded without a frequency.
- **The time step** is 3.125 ps, 80 steps per cycle at 4 GHz. The fastest point recorded is 3.6596 GHz at ff transistors, low resistors, −40 °C, 3.63 V, which gives 87 steps per cycle.
- **The window is short so that the matrix fits the fleet.** At the time of these runs the batch fleet ran a deck-list job two units at a time and killed a job at one hour, so this bench's 1215 points ran as one job of about half an hour. 10 periods in 20 ns to 40 ns read the same frequency as 20 periods in 20 ns to 60 ns to within 0.18 ppm at the slowest corner, at slow transistors with low resistors at −40 °C, and at the fastest corner, and the same amplitude to six significant digits; the first record here used the longer window.
- **The stress block** names the fingered netlist's device table ([`design/netlist/vco_core_pfet_fingers.devices.json`](../../design/netlist/vco_core_pfet_fingers.devices.json)), as `upstream-typical-point` does: 46 devices, each against its PDK rating over the whole transient, start-up and kick included (DR-008).
