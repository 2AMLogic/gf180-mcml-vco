# max-frequency-supply-load

The maximum oscillation frequency of the MCML VCO core at every corner of the matrix (issue #6) on the supply-load variant of the exported netlist, at schematic level: [`design/netlist/vco_core_supply_load.spice`](../../design/netlist/vco_core_supply_load.spice), the loop load resistors tied straight to the supply with no PMOS fingers, which on the upstream author's statement is the circuit the upstream GDS implements. It has no load code, so its top frequency is taken over the tail current alone: fifteen points from 64 µA to 8192 µA at each of the 135 corners.

**In two lines.** The worst corner misses the target: 2.5670 GHz at ss transistors, high resistors, −40 °C, 2.97 V, −0.5 %, with 2580 µA of tail current set. That is schematic level before any layout parasitic and in ngspice, and not a spec result: the [spec](../../spec/target-spec.md) asks for the worst corner on the extracted netlist, which is issue #8.

The method -- circuit apart from the ring instance, measurement, window, the rule for the time step, how a point is judged -- is [`max-frequency-pfet-fingers`](../max-frequency-pfet-fingers/README.md)'s and is stated there, with the comparison between the two netlists. Here only what differs: the sweep runs on to 8192 µA and the step is 2.403846153 ps, because without the fingers this ring is faster and keeps pace with the programmed current far beyond the upstream's last point.

The active [testbench](testbench/tb.json) uses a 20–48 ns window and the
late-cycle counter. Its 41–48 ns final quarter can fit two complete periods
of a steady 500 MHz signal at any phase. The results below use the windows
and counter in their frozen records.

## The records

| Record | Points | What it is |
|---|---|---|
| [`20261206-190608-d1c9fb9`](records/20261206-190608-d1c9fb9.md) | 81 | The first record: `ff_res_min` with the step halved from the 3.125 ps this bench first took, a step sized for the slower fingered netlist, over the nine tail currents of that bench. It showed this netlist running near 4.9 GHz with its frequency still rising at 2048 µA, which set the step and the length of the sweep below; superseded. |
| [`20261206-191854-c3731c8`](records/20261206-191854-c3731c8.md) | 675 | **Part of the sweep: five transistor corners (`tt`, `ff` and `ss` with low and high resistors) at every temperature and supply, over fifteen tail currents.** |
| [`20261206-191856-c3731c8`](records/20261206-191856-c3731c8.md) | 810 | **Part of the sweep: six more (`tt`, `fs`, and `sf` with low and high resistors) at every temperature and supply, over fifteen tail currents.** |
| [`20261206-194013-ccb53ff`](records/20261206-194013-ccb53ff.md) | 270 | **Part of the sweep: the two the second job left out (`ff` and `ss` with typical resistors) at every temperature and supply, over fifteen tail currents.** |
| [`20261206-194825-cc1270e`](records/20261206-194825-cc1270e.md) | 270 | **Part of the sweep: the two it left out after them (`fs` and `sf` with typical resistors) at every temperature and supply, over fifteen tail currents.** |
| [`20261206-191855-c3731c8`](records/20261206-191855-c3731c8.md) | 135 | The time-step check at `ff_res_min`: the same 135 points at half the maximum time step. |
| [`20261206-193943-ccb53ff`](records/20261206-193943-ccb53ff.md) | 135 | The time-step check at `ss_res_max`, the slowest corner's transistor × resistor bundle: the same 135 points at half the maximum time step. |

All were taken on 2026-12-06 on the Spot batch fleet, ngspice-47 against gf180mcuD at open_pdks `f6eeac7`, and each states its window, time step, delivered tail currents and the worst terminal-pair voltage of every device over the whole transient.

At the time of these runs the batch fleet ran a deck-list job two units at a time under a one-hour ceiling, so the matrix was run as 4 jobs; `diagnostics/top_frequency.py` reads the records as one. The first two jobs between them left out the four corners with typical resistors beyond `tt`; two short jobs ran those.

To append a record, from `sim/`:

```
python3 -m harness.cli run max-frequency-supply-load --corners tt,ff_res_min,ff_res_max,ss_res_min,ss_res_max \
    --subset-reason "<why>" --backend batch --wait-for-capacity 600
python3 -m harness.cli run max-frequency-supply-load \
    --corners res_min,res_max,fs_res_min,fs_res_max,sf_res_min,sf_res_max \
    --subset-reason "<why>" --backend batch --wait-for-capacity 600
python3 -m harness.cli run max-frequency-supply-load --corners ff,ss,fs,sf \
    --subset-reason "<why>" --backend batch --wait-for-capacity 600
```

`python3 max-frequency-pfet-fingers/diagnostics/top_frequency.py --fingers <record> --supply 20261206-191854-c3731c8 --supply 20261206-191856-c3731c8 --supply 20261206-194013-ccb53ff --supply 20261206-194825-cc1270e` prints these tables.

## Result: supply-load netlist

Records [`20261206-191854-c3731c8`](records/20261206-191854-c3731c8.md), [`20261206-191856-c3731c8`](records/20261206-191856-c3731c8.md), [`20261206-194013-ccb53ff`](records/20261206-194013-ccb53ff.md), [`20261206-194825-cc1270e`](records/20261206-194825-cc1270e.md) hold all 2025 points: 135 corners over 15 tail currents. The top frequency of a corner is the highest frequency among its points that sustain the oscillation and stay inside the PDK ratings ([`diagnostics/top_frequency.py`](../max-frequency-pfet-fingers/diagnostics/top_frequency.py) reads them; it writes nothing).

**The worst corner misses the target.** Over all supplies the lowest top frequency of the supply-load netlist is **2.5670 GHz at ss transistors, high resistors, −40 °C, 2.97 V, −0.5 % against the 2.5794 GHz target**, 12.4 MHz short of it; over the supplies of 3.3 V and above it is **2.7238 GHz at ss transistors, high resistors, −40 °C, 3.30 V, +5.6 %**.

The record states the shortfall; the target is not proposed to be relaxed (DR-004). Halving the time step moves this corner's top by 0.21 MHz (83 ppm; the time-step check below), so the shortfall is not the step's doing.

134 of the 135 corners reach the target over all supplies and 90 of the 90 at 3.3 V and above. The highest top frequency is 4.9950 GHz (+93.6 %) at ff transistors, low resistors, 125 °C, 3.63 V.

The top lies between 812.7 µA and 8192 µA of tail current set. The mirror compresses at high current: at the worst corner each stage is delivered 697.2 µA of the 2580 µA set, with a differential amplitude of 2.015 V.

At 75 corners the top is the last point of the sweep, 8192 µA, so the frequency had not stopped rising there: 25 °C and 125 °C. The rise over the last step is at most 0.21 % at any of them, and it is shrinking from step to step, so if that goes on the true top of those corners is at most about 1.0 % above the frequency recorded. Those tops are lower bounds.

The oscillation stops at the bottom of the sweep at 116 corners: a tail current of 64 µA or less does not sustain it, ff and fs and sf and ss and tt transistors. Those points are recorded without a frequency; they are outcomes of the sweep, not failures of the bench.

Every point of the sweep stays inside the PDK ratings over the whole transient, start-up and kick included, so no point is excluded from a top.

### Top frequency at every corner, against the target

GHz, with the margin against the 2.5794141 GHz target in brackets.

| Transistor | Resistor | Temp (C) | 2.97 V | 3.30 V | 3.63 V |
|---|---|---|---|---|---|
| tt | typical | −40 | 3.3489 (+29.8 %) | 3.5348 (+37.0 %) | 3.7102 (+43.8 %) |
| tt | typical | 25 | 3.4392 (+33.3 %) | 3.6068 (+39.8 %) | 3.7589 (+45.7 %) |
| tt | typical | 125 | 3.5092 (+36.0 %) | 3.6577 (+41.8 %) | 3.7934 (+47.1 %) |
| tt | min | −40 | 3.8308 (+48.5 %) | 4.0202 (+55.9 %) | 4.1909 (+62.5 %) |
| tt | min | 25 | 3.9485 (+53.1 %) | 4.1225 (+59.8 %) | 4.2803 (+65.9 %) |
| tt | min | 125 | 4.0401 (+56.6 %) | 4.1945 (+62.6 %) | 4.3356 (+68.1 %) |
| tt | max | −40 | 2.9916 (+16.0 %) | 3.1756 (+23.1 %) | 3.3542 (+30.0 %) |
| tt | max | 25 | 3.0682 (+18.9 %) | 3.2307 (+25.3 %) | 3.3790 (+31.0 %) |
| tt | max | 125 | 3.1285 (+21.3 %) | 3.2711 (+26.8 %) | 3.4016 (+31.9 %) |
| ff | typical | −40 | 3.8992 (+51.2 %) | 4.1211 (+59.8 %) | 4.3184 (+67.4 %) |
| ff | typical | 25 | 3.9912 (+54.7 %) | 4.1820 (+62.1 %) | 4.3554 (+68.9 %) |
| ff | typical | 125 | 4.0697 (+57.8 %) | 4.2394 (+64.4 %) | 4.3945 (+70.4 %) |
| ff | min | −40 | 4.4336 (+71.9 %) | 4.6481 (+80.2 %) | 4.8532 (+88.2 %) |
| ff | min | 25 | 4.5578 (+76.7 %) | 4.7566 (+84.4 %) | 4.9369 (+91.4 %) |
| ff | min | 125 | 4.6560 (+80.5 %) | 4.8333 (+87.4 %) | 4.9950 (+93.6 %) |
| ff | max | −40 | 3.5037 (+35.8 %) | 3.7172 (+44.1 %) | 3.9230 (+52.1 %) |
| ff | max | 25 | 3.5766 (+38.7 %) | 3.7612 (+45.8 %) | 3.9293 (+52.3 %) |
| ff | max | 125 | 3.6449 (+41.3 %) | 3.8076 (+47.6 %) | 3.9566 (+53.4 %) |
| ss | typical | −40 | 2.8873 (+11.9 %) | 3.0475 (+18.1 %) | 3.1933 (+23.8 %) |
| ss | typical | 25 | 2.9780 (+15.5 %) | 3.1217 (+21.0 %) | 3.2521 (+26.1 %) |
| ss | typical | 125 | 3.0441 (+18.0 %) | 3.1702 (+22.9 %) | 3.2857 (+27.4 %) |
| ss | min | −40 | 3.3221 (+28.8 %) | 3.4844 (+35.1 %) | 3.6313 (+40.8 %) |
| ss | min | 25 | 3.4375 (+33.3 %) | 3.5858 (+39.0 %) | 3.7204 (+44.2 %) |
| ss | min | 125 | 3.5276 (+36.8 %) | 3.6561 (+41.7 %) | 3.7745 (+46.3 %) |
| ss | max | −40 | 2.5670 (−0.5 %) | 2.7238 (+5.6 %) | 2.8736 (+11.4 %) |
| ss | max | 25 | 2.6451 (+2.5 %) | 2.7850 (+8.0 %) | 2.9128 (+12.9 %) |
| ss | max | 125 | 2.7016 (+4.7 %) | 2.8236 (+9.5 %) | 2.9353 (+13.8 %) |
| fs | typical | −40 | 3.6929 (+43.2 %) | 3.8982 (+51.1 %) | 4.0875 (+58.5 %) |
| fs | typical | 25 | 3.7850 (+46.7 %) | 3.9666 (+53.8 %) | 4.1316 (+60.2 %) |
| fs | typical | 125 | 3.8612 (+49.7 %) | 4.0226 (+56.0 %) | 4.1701 (+61.7 %) |
| fs | min | −40 | 4.2064 (+63.1 %) | 4.4108 (+71.0 %) | 4.5992 (+78.3 %) |
| fs | min | 25 | 4.3293 (+67.8 %) | 4.5184 (+75.2 %) | 4.6898 (+81.8 %) |
| fs | min | 125 | 4.4254 (+71.6 %) | 4.5938 (+78.1 %) | 4.7473 (+84.0 %) |
| fs | max | −40 | 3.3105 (+28.3 %) | 3.5132 (+36.2 %) | 3.7076 (+43.7 %) |
| fs | max | 25 | 3.3872 (+31.3 %) | 3.5630 (+38.1 %) | 3.7232 (+44.3 %) |
| fs | max | 125 | 3.4536 (+33.9 %) | 3.6083 (+39.9 %) | 3.7500 (+45.4 %) |
| sf | typical | −40 | 3.0405 (+17.9 %) | 3.2106 (+24.5 %) | 3.3673 (+30.5 %) |
| sf | typical | 25 | 3.1306 (+21.4 %) | 3.2833 (+27.3 %) | 3.4219 (+32.7 %) |
| sf | typical | 125 | 3.1968 (+23.9 %) | 3.3313 (+29.2 %) | 3.4544 (+33.9 %) |
| sf | min | −40 | 3.4924 (+35.4 %) | 3.6652 (+42.1 %) | 3.8212 (+48.1 %) |
| sf | min | 25 | 3.6076 (+39.9 %) | 3.7656 (+46.0 %) | 3.9089 (+51.5 %) |
| sf | min | 125 | 3.6968 (+43.3 %) | 3.8353 (+48.7 %) | 3.9624 (+53.6 %) |
| sf | max | −40 | 2.7068 (+4.9 %) | 2.8729 (+11.4 %) | 3.0348 (+17.7 %) |
| sf | max | 25 | 2.7843 (+7.9 %) | 2.9328 (+13.7 %) | 3.0684 (+19.0 %) |
| sf | max | 125 | 2.8411 (+10.1 %) | 2.9708 (+15.2 %) | 3.0895 (+19.8 %) |

### Tail current at the top of every corner

Set, and delivered to each stage in brackets, in µA.

| Transistor | Resistor | Temp (C) | 2.97 V | 3.30 V | 3.63 V |
|---|---|---|---|---|---|
| tt | typical | −40 | 3251 (838.9) | 2580 (946.1) | 1290 (1016) |
| tt | typical | 25 | 8192 (896.9) | 8192 (1020) | 8192 (1143) |
| tt | typical | 125 | 8192 (922.9) | 8192 (1051) | 8192 (1179) |
| tt | min | −40 | 5161 (1002) | 4096 (1133) | 4096 (1269) |
| tt | min | 25 | 8192 (1060) | 8192 (1208) | 8192 (1355) |
| tt | min | 125 | 8192 (1083) | 8192 (1236) | 8192 (1390) |
| tt | max | −40 | 2048 (719.6) | 1024 (784.8) | 1024 (870.3) |
| tt | max | 25 | 5161 (772.2) | 5161 (876.9) | 4096 (976.8) |
| tt | max | 125 | 8192 (804.5) | 8192 (914.6) | 8192 (1025) |
| ff | typical | −40 | 2580 (865.2) | 1024 (914.6) | 1290 (1048) |
| ff | typical | 25 | 8192 (934.9) | 8192 (1059) | 8192 (1184) |
| ff | typical | 125 | 8192 (968.9) | 8192 (1099) | 8192 (1229) |
| ff | min | −40 | 4096 (1038) | 4096 (1176) | 1290 (1201) |
| ff | min | 25 | 8192 (1109) | 8192 (1259) | 8192 (1408) |
| ff | min | 125 | 8192 (1144) | 8192 (1299) | 8192 (1455) |
| ff | max | −40 | 812.7 (701.1) | 1024 (810.3) | 1024 (895.3) |
| ff | max | 25 | 5161 (802.8) | 5161 (908.7) | 5161 (1015) |
| ff | max | 125 | 8192 (841.5) | 8192 (953.2) | 8192 (1065) |
| ss | typical | −40 | 3251 (805.3) | 2580 (911.4) | 2580 (1023) |
| ss | typical | 25 | 8192 (856.8) | 8192 (978.4) | 8192 (1100) |
| ss | typical | 125 | 8192 (874.6) | 8192 (1001) | 8192 (1127) |
| ss | min | −40 | 5161 (958.3) | 4096 (1088) | 4096 (1223) |
| ss | min | 25 | 8192 (1007) | 8192 (1153) | 8192 (1299) |
| ss | min | 125 | 8192 (1019) | 8192 (1170) | 8192 (1321) |
| ss | max | −40 | 2580 (697.2) | 2048 (788) | 1024 (843.9) |
| ss | max | 25 | 6502 (743.3) | 5161 (843.7) | 4096 (942.4) |
| ss | max | 125 | 8192 (766) | 8192 (874.6) | 8192 (983.4) |
| fs | typical | −40 | 2580 (855.7) | 1024 (906) | 1290 (1038) |
| fs | typical | 25 | 8192 (923.4) | 8192 (1047) | 8192 (1172) |
| fs | typical | 125 | 8192 (954.8) | 8192 (1084) | 8192 (1214) |
| fs | min | −40 | 4096 (1025) | 4096 (1163) | 1290 (1191) |
| fs | min | 25 | 8192 (1094) | 8192 (1243) | 8192 (1392) |
| fs | min | 125 | 8192 (1125) | 8192 (1280) | 8192 (1435) |
| fs | max | −40 | 2048 (737.7) | 1024 (802.5) | 1024 (887.7) |
| fs | max | 25 | 5161 (793.5) | 5161 (899) | 5161 (1005) |
| fs | max | 125 | 8192 (830.2) | 8192 (941.3) | 8192 (1053) |
| sf | typical | −40 | 3251 (815.7) | 2580 (922.2) | 1290 (992.6) |
| sf | typical | 25 | 8192 (869.3) | 8192 (991.4) | 8192 (1114) |
| sf | typical | 125 | 8192 (889.9) | 8192 (1017) | 8192 (1144) |
| sf | min | −40 | 5161 (972) | 4096 (1102) | 4096 (1237) |
| sf | min | 25 | 8192 (1024) | 8192 (1170) | 8192 (1317) |
| sf | min | 125 | 8192 (1040) | 8192 (1192) | 8192 (1343) |
| sf | max | −40 | 2048 (700.9) | 2048 (796.7) | 1024 (852.2) |
| sf | max | 25 | 5161 (750.1) | 5161 (854.1) | 4096 (953.2) |
| sf | max | 125 | 8192 (778.1) | 8192 (887.2) | 8192 (996.5) |

### What transistor speed, resistor value and temperature cost

One factor at a time from the typical corner (tt, typical resistors, 25 °C, 3.3 V): the top frequency of the corner where that factor alone takes its slowest and its fastest level.

| Factor | Typical corner (GHz) | Slowest level | There (GHz) | Cost | Fastest level | There (GHz) | Gain |
|---|---|---|---|---|---|---|---|
| transistor speed | 3.6068 | ss | 3.1217 | −13.4 % | ff | 4.1820 | +15.9 % |
| resistor value | 3.6068 | max | 3.2307 | −10.4 % | min | 4.1225 | +14.3 % |
| temperature | 3.6068 | −40 °C | 3.5348 | −2.0 % | 125 °C | 3.6577 | +1.4 % |

On its own, **transistor speed** costs the most: 13.4 % of the typical corner's top frequency, against 10.4 % for resistor value and 2.0 % for temperature. The worst corner stacks the slow levels of all three with the lowest supply.

### Every corner against the target

The top frequency, the tail current set and delivered there, the differential amplitude, and what the sweep found at that corner.

| Transistor | Resistor | Temp (C) | Supply (V) | Top frequency (GHz) | Against target | Tail current set (uA) | Tail current delivered (uA) | Differential amplitude (V) | Note |
|---|---|---|---|---|---|---|---|---|---|
| tt | typical | −40 | 2.97 | 3.3489 | +29.83 % | 3251 | 838.865 | 1.9219 | not sustained at 64 uA |
| tt | typical | −40 | 3.30 | 3.5348 | +37.04 % | 2580.32 | 946.069 | 2.0890 | not sustained at 64 uA |
| tt | typical | −40 | 3.63 | 3.7102 | +43.84 % | 1290.16 | 1015.69 | 2.1813 | not sustained at 64 uA |
| tt | typical | 25 | 2.97 | 3.4392 | +33.33 % | 8192 | 896.914 | 1.8787 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | typical | 25 | 3.30 | 3.6068 | +39.83 % | 8192 | 1019.9 | 2.0721 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | typical | 25 | 3.63 | 3.7589 | +45.73 % | 8192 | 1143.04 | 2.2589 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | typical | 125 | 2.97 | 3.5092 | +36.05 % | 8192 | 922.873 | 1.6990 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | typical | 125 | 3.30 | 3.6577 | +41.80 % | 8192 | 1050.81 | 1.8860 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | typical | 125 | 3.63 | 3.7934 | +47.07 % | 8192 | 1179.07 | 2.0656 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | min | −40 | 2.97 | 3.8308 | +48.51 % | 5160.64 | 1002.12 | 1.9256 | not sustained at 64 uA |
| tt | min | −40 | 3.30 | 4.0202 | +55.86 % | 4096 | 1133.05 | 2.1120 | not sustained at 64 uA |
| tt | min | −40 | 3.63 | 4.1909 | +62.48 % | 4096 | 1269.46 | 2.3042 | not sustained at 64 uA |
| tt | min | 25 | 2.97 | 3.9485 | +53.08 % | 8192 | 1060.04 | 1.8290 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | min | 25 | 3.30 | 4.1225 | +59.83 % | 8192 | 1207.5 | 2.0311 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | min | 25 | 3.63 | 4.2803 | +65.94 % | 8192 | 1355.09 | 2.2255 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | min | 125 | 2.97 | 4.0401 | +56.63 % | 8192 | 1083.44 | 1.5787 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | min | 125 | 3.30 | 4.1945 | +62.61 % | 8192 | 1236.43 | 1.7672 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | min | 125 | 3.63 | 4.3356 | +68.08 % | 8192 | 1389.73 | 1.9478 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | max | −40 | 2.97 | 2.9916 | +15.98 % | 2048 | 719.59 | 1.8966 | stopped rising below the top of the sweep |
| tt | max | −40 | 3.30 | 3.1756 | +23.11 % | 1024 | 784.818 | 1.9901 | stopped rising below the top of the sweep |
| tt | max | −40 | 3.63 | 3.3542 | +30.04 % | 1024 | 870.335 | 2.1305 | stopped rising below the top of the sweep |
| tt | max | 25 | 2.97 | 3.0682 | +18.95 % | 5160.64 | 772.184 | 1.8790 | not sustained at 64 uA |
| tt | max | 25 | 3.30 | 3.2307 | +25.25 % | 5160.64 | 876.897 | 2.0612 | not sustained at 64 uA |
| tt | max | 25 | 3.63 | 3.3790 | +31.00 % | 4096 | 976.811 | 2.2260 | not sustained at 64 uA |
| tt | max | 125 | 2.97 | 3.1285 | +21.29 % | 8192 | 804.499 | 1.7590 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | max | 125 | 3.30 | 3.2711 | +26.81 % | 8192 | 914.592 | 1.9419 | at the top of the sweep: still rising; not sustained at 64 uA |
| tt | max | 125 | 3.63 | 3.4016 | +31.88 % | 8192 | 1025 | 2.1179 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | typical | −40 | 2.97 | 3.8992 | +51.17 % | 2580.32 | 865.221 | 1.8030 | stopped rising below the top of the sweep |
| ff | typical | −40 | 3.30 | 4.1211 | +59.77 % | 1024 | 914.569 | 1.8532 | stopped rising below the top of the sweep |
| ff | typical | −40 | 3.63 | 4.3184 | +67.42 % | 1290.16 | 1047.81 | 2.0387 | stopped rising below the top of the sweep |
| ff | typical | 25 | 2.97 | 3.9912 | +54.73 % | 8192 | 934.876 | 1.7868 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | typical | 25 | 3.30 | 4.1820 | +62.13 % | 8192 | 1059.32 | 1.9587 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | typical | 25 | 3.63 | 4.3554 | +68.85 % | 8192 | 1184.09 | 2.1247 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | typical | 125 | 2.97 | 4.0697 | +57.77 % | 8192 | 968.948 | 1.6128 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | typical | 125 | 3.30 | 4.2394 | +64.35 % | 8192 | 1098.86 | 1.7768 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | typical | 125 | 3.63 | 4.3945 | +70.37 % | 8192 | 1229.21 | 1.9347 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | −40 | 2.97 | 4.4336 | +71.88 % | 4096 | 1037.51 | 1.8328 | not sustained at 64 uA |
| ff | min | −40 | 3.30 | 4.6481 | +80.20 % | 4096 | 1175.5 | 2.0113 | not sustained at 64 uA |
| ff | min | −40 | 3.63 | 4.8532 | +88.15 % | 1290.16 | 1201.42 | 2.0314 | not sustained at 64 uA |
| ff | min | 25 | 2.97 | 4.5578 | +76.70 % | 8192 | 1109.39 | 1.7630 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | 25 | 3.30 | 4.7566 | +84.41 % | 8192 | 1258.74 | 1.9427 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | 25 | 3.63 | 4.9369 | +91.40 % | 8192 | 1408.38 | 2.1157 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | 125 | 2.97 | 4.6560 | +80.50 % | 8192 | 1143.7 | 1.5219 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | 125 | 3.30 | 4.8333 | +87.38 % | 8192 | 1299.18 | 1.6874 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | min | 125 | 3.63 | 4.9950 | +93.65 % | 8192 | 1455.15 | 1.8464 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | max | −40 | 2.97 | 3.5037 | +35.83 % | 812.749 | 701.073 | 1.6798 | stopped rising below the top of the sweep |
| ff | max | −40 | 3.30 | 3.7172 | +44.11 % | 1024 | 810.26 | 1.8509 | stopped rising below the top of the sweep |
| ff | max | −40 | 3.63 | 3.9230 | +52.09 % | 1024 | 895.336 | 1.9715 | stopped rising below the top of the sweep |
| ff | max | 25 | 2.97 | 3.5766 | +38.66 % | 5160.64 | 802.771 | 1.7705 | not sustained at 64 uA |
| ff | max | 25 | 3.30 | 3.7612 | +45.81 % | 5160.64 | 908.708 | 1.9325 | not sustained at 64 uA |
| ff | max | 25 | 3.63 | 3.9293 | +52.33 % | 5160.64 | 1014.87 | 2.0892 | not sustained at 64 uA |
| ff | max | 125 | 2.97 | 3.6449 | +41.31 % | 8192 | 841.542 | 1.6535 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | max | 125 | 3.30 | 3.8076 | +47.61 % | 8192 | 953.231 | 1.8136 | at the top of the sweep: still rising; not sustained at 64 uA |
| ff | max | 125 | 3.63 | 3.9566 | +53.39 % | 8192 | 1065.33 | 1.9679 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | typical | −40 | 2.97 | 2.8873 | +11.94 % | 3251 | 805.278 | 2.0054 | not sustained at 64 uA |
| ss | typical | −40 | 3.30 | 3.0475 | +18.15 % | 2580.32 | 911.422 | 2.1924 | not sustained at 64 uA |
| ss | typical | −40 | 3.63 | 3.1933 | +23.80 % | 2580.32 | 1022.63 | 2.3868 | not sustained at 64 uA |
| ss | typical | 25 | 2.97 | 2.9780 | +15.45 % | 8192 | 856.821 | 1.9368 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | typical | 25 | 3.30 | 3.1217 | +21.02 % | 8192 | 978.385 | 2.1533 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | typical | 25 | 3.63 | 3.2521 | +26.08 % | 8192 | 1099.96 | 2.3621 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | typical | 125 | 2.97 | 3.0441 | +18.01 % | 8192 | 874.59 | 1.7336 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | typical | 125 | 3.30 | 3.1702 | +22.90 % | 8192 | 1000.76 | 1.9452 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | typical | 125 | 3.63 | 3.2857 | +27.38 % | 8192 | 1127.04 | 2.1477 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | min | −40 | 2.97 | 3.3221 | +28.79 % | 5160.64 | 958.3 | 1.9754 | not sustained at 64 uA |
| ss | min | −40 | 3.30 | 3.4844 | +35.09 % | 4096 | 1087.97 | 2.1837 | not sustained at 64 uA |
| ss | min | −40 | 3.63 | 3.6313 | +40.78 % | 4096 | 1222.77 | 2.3963 | not sustained at 64 uA |
| ss | min | 25 | 2.97 | 3.4375 | +33.27 % | 8192 | 1007.28 | 1.8494 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | min | 25 | 3.30 | 3.5858 | +39.01 % | 8192 | 1153.08 | 2.0760 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | min | 25 | 3.63 | 3.7204 | +44.23 % | 8192 | 1298.66 | 2.2930 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | min | 125 | 2.97 | 3.5276 | +36.76 % | 8192 | 1019.48 | 1.5709 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | min | 125 | 3.30 | 3.6561 | +41.74 % | 8192 | 1170.42 | 1.7829 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | min | 125 | 3.63 | 3.7745 | +46.33 % | 8192 | 1321.24 | 1.9854 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | max | −40 | 2.97 | 2.5670 | −0.48 % | 2580.32 | 697.192 | 2.0146 | stopped rising below the top of the sweep |
| ss | max | −40 | 3.30 | 2.7238 | +5.60 % | 2048 | 787.982 | 2.1873 | stopped rising below the top of the sweep |
| ss | max | −40 | 3.63 | 2.8736 | +11.41 % | 1024 | 843.881 | 2.2743 | stopped rising below the top of the sweep |
| ss | max | 25 | 2.97 | 2.6451 | +2.55 % | 6501.99 | 743.257 | 1.9699 | not sustained at 64 uA |
| ss | max | 25 | 3.30 | 2.7850 | +7.97 % | 5160.64 | 843.685 | 2.1649 | not sustained at 64 uA |
| ss | max | 25 | 3.63 | 2.9128 | +12.93 % | 4096 | 942.378 | 2.3497 | not sustained at 64 uA |
| ss | max | 125 | 2.97 | 2.7016 | +4.74 % | 8192 | 765.978 | 1.8217 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | max | 125 | 3.30 | 2.8236 | +9.47 % | 8192 | 874.581 | 2.0289 | at the top of the sweep: still rising; not sustained at 64 uA |
| ss | max | 125 | 3.63 | 2.9353 | +13.80 % | 8192 | 983.353 | 2.2279 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | typical | −40 | 2.97 | 3.6929 | +43.17 % | 2580.32 | 855.651 | 1.8407 | not sustained at 64 uA |
| fs | typical | −40 | 3.30 | 3.8982 | +51.13 % | 1024 | 905.962 | 1.8991 | not sustained at 64 uA |
| fs | typical | −40 | 3.63 | 4.0875 | +58.47 % | 1290.16 | 1037.89 | 2.0896 | stopped rising below the top of the sweep |
| fs | typical | 25 | 2.97 | 3.7850 | +46.74 % | 8192 | 923.382 | 1.8192 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | typical | 25 | 3.30 | 3.9666 | +53.78 % | 8192 | 1047.34 | 1.9980 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | typical | 25 | 3.63 | 4.1316 | +60.17 % | 8192 | 1171.54 | 2.1707 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | typical | 125 | 2.97 | 3.8612 | +49.69 % | 8192 | 954.797 | 1.6392 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | typical | 125 | 3.30 | 4.0226 | +55.95 % | 8192 | 1084.01 | 1.8100 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | typical | 125 | 3.63 | 4.1701 | +61.67 % | 8192 | 1213.65 | 1.9744 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | min | −40 | 2.97 | 4.2064 | +63.08 % | 4096 | 1025.15 | 1.8627 | not sustained at 64 uA |
| fs | min | −40 | 3.30 | 4.4108 | +71.00 % | 4096 | 1162.61 | 2.0477 | not sustained at 64 uA |
| fs | min | −40 | 3.63 | 4.5992 | +78.30 % | 1290.16 | 1191.12 | 2.0785 | not sustained at 64 uA |
| fs | min | 25 | 2.97 | 4.3293 | +67.84 % | 8192 | 1094.4 | 1.7862 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | min | 25 | 3.30 | 4.5184 | +75.17 % | 8192 | 1243.09 | 1.9728 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | min | 25 | 3.63 | 4.6898 | +81.82 % | 8192 | 1392.01 | 2.1524 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | min | 125 | 2.97 | 4.4254 | +71.57 % | 8192 | 1125.15 | 1.5368 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | min | 125 | 3.30 | 4.5938 | +78.09 % | 8192 | 1279.75 | 1.7090 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | min | 125 | 3.63 | 4.7473 | +84.05 % | 8192 | 1434.78 | 1.8742 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | max | −40 | 2.97 | 3.3105 | +28.34 % | 2048 | 737.711 | 1.8171 | stopped rising below the top of the sweep |
| fs | max | −40 | 3.30 | 3.5132 | +36.20 % | 1024 | 802.476 | 1.9002 | stopped rising below the top of the sweep |
| fs | max | −40 | 3.63 | 3.7076 | +43.74 % | 1024 | 887.687 | 2.0280 | stopped rising below the top of the sweep |
| fs | max | 25 | 2.97 | 3.3872 | +31.32 % | 5160.64 | 793.518 | 1.8085 | not sustained at 64 uA |
| fs | max | 25 | 3.30 | 3.5630 | +38.13 % | 5160.64 | 899.03 | 1.9772 | not sustained at 64 uA |
| fs | max | 25 | 3.63 | 3.7232 | +44.34 % | 5160.64 | 1004.75 | 2.1404 | not sustained at 64 uA |
| fs | max | 125 | 2.97 | 3.4536 | +33.89 % | 8192 | 830.191 | 1.6874 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | max | 125 | 3.30 | 3.6083 | +39.89 % | 8192 | 941.326 | 1.8544 | at the top of the sweep: still rising; not sustained at 64 uA |
| fs | max | 125 | 3.63 | 3.7500 | +45.38 % | 8192 | 1052.85 | 2.0153 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | typical | −40 | 2.97 | 3.0405 | +17.88 % | 3251 | 815.689 | 1.9809 | not sustained at 64 uA |
| sf | typical | −40 | 3.30 | 3.2106 | +24.47 % | 2580.32 | 922.197 | 2.1606 | not sustained at 64 uA |
| sf | typical | −40 | 3.63 | 3.3673 | +30.55 % | 1290.16 | 992.572 | 2.2652 | not sustained at 64 uA |
| sf | typical | 25 | 2.97 | 3.1306 | +21.37 % | 8192 | 869.345 | 1.9230 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | typical | 25 | 3.30 | 3.2833 | +27.29 % | 8192 | 991.372 | 2.1316 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | typical | 25 | 3.63 | 3.4219 | +32.66 % | 8192 | 1113.52 | 2.3330 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | typical | 125 | 2.97 | 3.1968 | +23.94 % | 8192 | 889.89 | 1.7341 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | typical | 125 | 3.30 | 3.3313 | +29.15 % | 8192 | 1016.65 | 1.9380 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | typical | 125 | 3.63 | 3.4544 | +33.92 % | 8192 | 1143.6 | 2.1334 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | −40 | 2.97 | 3.4924 | +35.40 % | 5160.64 | 971.956 | 1.9639 | not sustained at 64 uA |
| sf | min | −40 | 3.30 | 3.6652 | +42.09 % | 4096 | 1102.11 | 2.1641 | not sustained at 64 uA |
| sf | min | −40 | 3.63 | 3.8212 | +48.14 % | 4096 | 1237.47 | 2.3695 | not sustained at 64 uA |
| sf | min | 25 | 2.97 | 3.6076 | +39.86 % | 8192 | 1023.99 | 1.8509 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | 25 | 3.30 | 3.7656 | +45.99 % | 8192 | 1170.32 | 2.0695 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | 25 | 3.63 | 3.9089 | +51.54 % | 8192 | 1316.58 | 2.2792 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | 125 | 2.97 | 3.6968 | +43.32 % | 8192 | 1040 | 1.5895 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | 125 | 3.30 | 3.8353 | +48.69 % | 8192 | 1191.6 | 1.7948 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | min | 125 | 3.63 | 3.9624 | +53.62 % | 8192 | 1343.25 | 1.9911 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | max | −40 | 2.97 | 2.7068 | +4.94 % | 2048 | 700.906 | 1.9685 | stopped rising below the top of the sweep |
| sf | max | −40 | 3.30 | 2.8729 | +11.38 % | 2048 | 796.65 | 2.1480 | stopped rising below the top of the sweep |
| sf | max | −40 | 3.63 | 3.0348 | +17.66 % | 1024 | 852.221 | 2.2272 | stopped rising below the top of the sweep |
| sf | max | 25 | 2.97 | 2.7843 | +7.94 % | 5160.64 | 750.055 | 1.9379 | not sustained at 64 uA |
| sf | max | 25 | 3.30 | 2.9328 | +13.70 % | 5160.64 | 854.057 | 2.1340 | not sustained at 64 uA |
| sf | max | 25 | 3.63 | 3.0684 | +18.96 % | 4096 | 953.205 | 2.3119 | not sustained at 64 uA |
| sf | max | 125 | 2.97 | 2.8411 | +10.14 % | 8192 | 778.089 | 1.8100 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | max | 125 | 3.30 | 2.9708 | +15.17 % | 8192 | 887.194 | 2.0095 | at the top of the sweep: still rising; not sustained at 64 uA |
| sf | max | 125 | 3.63 | 3.0895 | +19.78 % | 8192 | 996.532 | 2.2011 | at the top of the sweep: still rising; not sustained at 64 uA |

### The time-step check at fast transistors with low resistors

Record [`20261206-191855-c3731c8`](records/20261206-191855-c3731c8.md) repeats this bench at fast transistors with low resistors with the maximum time step halved (`--tmax-scale 0.5`: 1.20192308 ps against 2.403846153 ps). Over the 126 points that oscillate in both records the frequency moves by at most **1.807 MHz (363 ppm)**, at `ff_res_min_125c_3.63v_tail_current-6501.995u`, and by 0.351 MHz at the slowest of them, ff_res_min_-40c_2.97v_tail_current-322.5398u; the amplitude moves by at most 0.2 mV. Halving the step raises every one of these frequencies.

At the tops of the 9 corners the movement is between 0.910 MHz (205 ppm) and 1.807 MHz (362 ppm).

DR-004 item 4 asks that halving the step move a point by less than 129 kHz before its frequency supports the spec row; 126 of these 126 points move by that much or more. The decks of this bench therefore do not meet it. If the error keeps falling fourfold per halving, as trapezoidal integration predicts, the reading at the full step sits about four thirds of the movement from the step-independent frequency and the half-step reading one third of it. The bench that checks the row on the extracted netlist (#8) has to take a step about 3.7 times finer where the movement is largest, and carry this check again.

### The time-step check at slow transistors with high resistors

Record [`20261206-193943-ccb53ff`](records/20261206-193943-ccb53ff.md) repeats this bench at slow transistors with high resistors with the maximum time step halved (`--tmax-scale 0.5`: 1.20192308 ps against 2.403846153 ps). Over the 129 points that oscillate in both records the frequency moves by at most **0.370 MHz (130 ppm)**, at `ss_res_max_-40c_3.63v_tail_current-812.7493u`, and by 0.094 MHz at the slowest of them, ss_res_max_-40c_2.97v_tail_current-64u; the amplitude moves by at most 0.1 mV. Halving the step raises every one of these frequencies.

At the tops of the 9 corners the movement is between 0.194 MHz (73 ppm) and 0.349 MHz (121 ppm).

DR-004 item 4 asks that halving the step move a point by less than 129 kHz before its frequency supports the spec row; 120 of these 129 points move by that much or more. The decks of this bench therefore do not meet it. If the error keeps falling fourfold per halving, as trapezoidal integration predicts, the reading at the full step sits about four thirds of the movement from the step-independent frequency and the half-step reading one third of it. The worst corner of this page is 12.4 MHz from the target and the movement at its top 0.21 MHz, so the time step changes no conclusion here. The bench that checks the row on the extracted netlist (#8) has to take a step about 1.7 times finer where the movement is largest, and carry this check again.

## What is in the bench

- **The circuit** is [`device-stress-supply-load`](../device-stress-supply-load/testbench/tb.json)'s: the two bias mirrors, the kick, the four 1 GΩ resistors and the ring with its loop loads tied to the supply. It is the pfet-fingers bench's fragment apart from the ring instance; a test pins every shared card to that bench.
- **The sweep** shares the pfet-fingers bench's nine points and runs on to 8192 µA: every point of the octave step from 512 µA up. Without the fingers the ring keeps pace with the programmed current past 2 mA, and its frequency is still rising at 2048 µA. The sweep ends at 8192 µA, by which point the rise per step is down to 0.2 % at the corners still rising; no point of it reaches a rating.
- **The time step** is 2.403846153 ps, 80 steps per cycle at 5.2 GHz: this netlist runs about a third faster than the fingered one. Its fastest point recorded is 4.9950 GHz at ff transistors, low resistors, 125 °C, 3.63 V, which gives 83 steps per cycle.
- **The window and the measurement** are the pfet-fingers bench's. On this netlist 10 periods in 20 ns to 40 ns read the same frequency as 20 periods in 20 ns to 60 ns to within 0.25 ppm at the slowest corner, at slow transistors with low resistors at −40 °C, and at fast transistors with low resistors at −40 °C and at 125 °C, with the same amplitude to six significant digits.
- **The stress block** names the supply-load netlist's device table ([`design/netlist/vco_core_supply_load.devices.json`](../../design/netlist/vco_core_supply_load.devices.json)), as `device-stress-supply-load` does: 26 devices, each against its PDK rating over the whole transient (DR-008).
