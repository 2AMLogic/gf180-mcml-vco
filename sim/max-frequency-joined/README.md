# max-frequency-joined

The upstream layout with its eight open loop nodes joined, as extracted with
parasitics, under the measurement of the maximum-frequency benches (issue
#43): `layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds` -- the upstream GDS
with two via-1 squares drawn into `vco_core_segment`, eight in the layout
([`layout/joined-loop-nodes/`](../../layout/joined-loop-nodes/README.md)) --
through `klt extract --parasitics` at the pinned `klt`, swept over the same
fifteen tail currents as [`max-frequency-supply-load`](../max-frequency-supply-load/README.md)
at each of the 135 corners of the matrix. That bench is the schematic the
layout implements; [`max-frequency-extracted`](../max-frequency-extracted/README.md)
is the same layout as drawn, which does not oscillate. This is the first
extracted netlist in this repository that is the supply-load ring, and the
first on which the spec's top-frequency row can be read.

**In two lines.** The joined netlist oscillates at every one of the 135
corners, and it is slower than the schematic at every one: **the top frequency
drops by 23.1 % to 26.4 %, median 24.5 %**, from −634.5 to −1238.3 MHz. At the
worst corner, ss transistors with the highest resistors at −40 °C and 2.97 V,
it reads **1.9283 GHz, a margin of −651.1 MHz, −25.24 %, against the 2.5794 GHz
target: the corner does not meet the target** on the extracted netlist, where
the schematic read 2.5670 GHz, −0.5 %.

The active [testbench](testbench/tb.json) uses a 20–48 ns window and the
late-cycle counter. Its 41–48 ns final quarter can fit two complete periods
of a steady 500 MHz signal at any phase. The results below use the windows
and counter in their frozen records.

## The records

One record per transistor × resistor bundle, each one `klt sim` batch job of
135 decks taken on the Spot batch fleet on 2026-12-08, ngspice-47 against
gf180mcuD at open_pdks `f6eeac7`, with the same manifest, the same fragment
and the same DUT (sha256 `270aa447ea16b129…`), on a netlist extracted at
`layout/toolchain.json`'s pinned `klt`. Together they hold all 2025 points:
135 corners over 15 tail currents. The finer- and coarser-step records of two
bundles are listed under [The time-step check](#the-time-step-check).

| Record | Bundle | Points | Status |
|---|---|---|---|
| [`20261208-221432-2376173`](records/20261208-221432-2376173.md) | `tt` | 135 | characterized |
| [`20261208-221440-2376173`](records/20261208-221440-2376173.md) | `res_min` | 135 | fail |
| [`20261208-221436-2376173`](records/20261208-221436-2376173.md) | `res_max` | 135 | characterized |
| [`20261208-222221-2376173`](records/20261208-222221-2376173.md) | `ff` | 135 | characterized |
| [`20261208-222148-2376173`](records/20261208-222148-2376173.md) | `ff_res_min` | 135 | fail |
| [`20261208-222930-2376173`](records/20261208-222930-2376173.md) | `ff_res_max` | 135 | fail |
| [`20261208-221444-2376173`](records/20261208-221444-2376173.md) | `ss` | 135 | fail |
| [`20261208-222225-2376173`](records/20261208-222225-2376173.md) | `ss_res_min` | 135 | fail |
| [`20261208-221428-2376173`](records/20261208-221428-2376173.md) | `ss_res_max` | 135 | characterized |
| [`20261208-222954-2376173`](records/20261208-222954-2376173.md) | `fs` | 135 | characterized |
| [`20261208-222934-2376173`](records/20261208-222934-2376173.md) | `fs_res_min` | 135 | characterized |
| [`20261208-222214-2376173`](records/20261208-222214-2376173.md) | `fs_res_max` | 135 | fail |
| [`20261208-223933-2376173`](records/20261208-223933-2376173.md) | `sf` | 135 | fail |
| [`20261208-222210-2376173`](records/20261208-222210-2376173.md) | `sf_res_min` | 135 | fail |
| [`20261208-222950-2376173`](records/20261208-222950-2376173.md) | `sf_res_max` | 135 | characterized |

Each record took 426 to 488 s on the fleet and is kept in the compact evidence
form (one `points.txt` per bundle; 5.7 MB for the fifteen), so the per-point
logs are not committed. The status is the harness's verdict on the stress
checks alone: `characterized` where every point stayed inside the PDK ratings,
`fail` where some point read outside one (below). No record fails for its
frequencies; a point that does not sustain the oscillation is a recorded
outcome, not a failure. Each record's nine corners are a subset of the matrix,
stated in the record with its reason.

To append a record, from `sim/` (two workers per job: see
[`sim/README.md`](../README.md) on `--batch-workers`):

```
python3 -m harness.cli run max-frequency-joined --corners <bundle> --subset-reason "<why>" \
    --backend batch --batch-workers 2 --wait-for-capacity 600 --capacity-retries 2 --evidence-form compact
```

`python3 sim/max-frequency-joined/diagnostics/schematic_against_joined.py`
prints the tables of this page from the records; it writes nothing.

## What was run

| | |
|---|---|
| DUT | [`tt_um_mcml_vco.extracted.spice`](../../layout/joined-loop-nodes/tt_um_mcml_vco.extracted.spice): the parasitic-annotated netlist of the joined tile as `klt extract` wrote it at commit `046ba746`, renamed for ngspice and otherwise unchanged card for card |
| Devices | 52 `nfet_03v3` and 16 `ppolyf_u_1k`: the two stages' rings, the tile's own bias mirrors, its sixteen tied-off devices |
| Parasitics | 277 series resistors, 37 capacitors to the substrate node and 17 coupling capacitors, a lumped R and C per net |
| Sweep, corners | The schematic bench's: fifteen tail currents from 64 µA to 8192 µA, fifteen transistor × resistor bundles at −40, 25 and 125 °C and 3.3 V ± 10 % |
| Measurement | The schematic bench's: 10 averaged rising zero-crossing periods of `v(clk_0_p) − v(clk_0_n)` from the first crossing after 20 ns, amplitude half the peak-to-peak between 20 ns and 40 ns, a 2.403846153 ps time step to 41 ns |
| A sustained point | At least 11 rising zero crossings inside the window and a differential amplitude of at least 1 mV |

The method is [`max-frequency-pfet-fingers`](../max-frequency-pfet-fingers/README.md)'s.
The fragment is the schematic bench's on the joined tile's pins and differs
from it where the tile makes it differ:

- **The tile carries its own bias mirrors**, one diode-connected device per
  stage on each bias line, so each bias source pushes twice the schematic
  bench's current: `2 * tail_current` into `ua[1]`, so that `tail_current`
  keeps its meaning, the current a stage's loop tail is set to. Two window
  measurements record what each stage is delivered.
- **The start-up kick and the four 1 GΩ resistors are the schematic bench's
  own**, on the loop nodes: with the nodes joined, stage 2's drain nodes
  (`out_n_1`, `out_p_1`) are pins of the tile, so the 5 µA kick lands across
  them as it does across the schematic's stage-2 outputs, and the four 1 GΩ
  resistors from the loop nodes to ground are back. The as-drawn bench had
  neither on the loop nodes, which were not pins.
- **The tile's 21 unused pins** carry nothing inside the tile but parasitics
  and are tied to ground.
- **The `stress` block covers all 68 extracted devices**, each against its PDK
  rating over the whole transient, start-up and kick included (DR-008).

## Result: every corner oscillates, every corner is slower

Of 2025 points, 1903 sustain the oscillation. The 64 µA point does not sustain
at 119 corners and the 322.5 µA point does not at the three ss, low-resistor,
125 °C corners; at every other point the ring oscillates, with a differential
amplitude at the take-off pair of up to 1.26 V, and of 0.70 to 1.19 V at the
corners' tops. Every corner has a valid point, so the top frequency below is a
number at every corner; at 78 of the 135 corners that top is the sweep's
ceiling, as the table marks.

### Every corner: schematic against joined

The schematic's top at each corner is the supply-load bench's reading at the
same fifteen tail currents; the joined top is this bench's. A corner's top is
its highest frequency among the points that sustain the oscillation and pass
the stress checks. "The top at the top of the sweep" marks a corner whose
highest valid point is the 8192 µA setting, the last of the sweep: its top is
the sweep's ceiling, and the corner's maximum may lie beyond it. The worst
corner below is not one of them.

| Transistor | Resistor | Temp (C) | Supply (V) | Schematic top (GHz) | Joined top (GHz) | Change (MHz) | Change | Joined: tail set at the top (uA) | Joined: amplitude at the top (V) | Joined: sustained of 15 | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| tt | typical | -40 | 2.97 | 3.3489 | 2.5000 | -849.0 | -25.35 % | 3251 | 0.965 | 14 | not sustained at 64u |
| tt | typical | -40 | 3.30 | 3.5348 | 2.6458 | -889.0 | -25.15 % | 2580.32 | 1.039 | 14 | not sustained at 64u |
| tt | typical | -40 | 3.63 | 3.7102 | 2.7806 | -929.6 | -25.05 % | 1290.16 | 1.058 | 14 | not sustained at 64u |
| tt | typical | 25 | 2.97 | 3.4392 | 2.5915 | -847.7 | -24.65 % | 8192 | 0.925 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | typical | 25 | 3.30 | 3.6068 | 2.7236 | -883.2 | -24.49 % | 8192 | 1.015 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | typical | 25 | 3.63 | 3.7589 | 2.8440 | -914.9 | -24.34 % | 8192 | 1.101 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | typical | 125 | 2.97 | 3.5092 | 2.6649 | -844.3 | -24.06 % | 8192 | 0.806 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | typical | 125 | 3.30 | 3.6577 | 2.7821 | -875.5 | -23.94 % | 8192 | 0.891 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | typical | 125 | 3.63 | 3.7934 | 2.8896 | -903.8 | -23.83 % | 8192 | 0.972 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | min | -40 | 2.97 | 3.8308 | 2.8712 | -959.6 | -25.05 % | 5160.64 | 0.949 | 14 | not sustained at 64u |
| tt | min | -40 | 3.30 | 4.0202 | 3.0207 | -999.5 | -24.86 % | 4096 | 1.033 | 14 | not sustained at 64u |
| tt | min | -40 | 3.63 | 4.1909 | 3.1563 | -1034.6 | -24.69 % | 4096 | 1.120 | 14 | not sustained at 64u; 1 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| tt | min | 25 | 2.97 | 3.9485 | 2.9825 | -966.0 | -24.46 % | 8192 | 0.883 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | min | 25 | 3.30 | 4.1225 | 3.1203 | -1002.3 | -24.31 % | 8192 | 0.975 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | min | 25 | 3.63 | 4.2803 | 3.2456 | -1034.8 | -24.18 % | 8192 | 1.062 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | min | 125 | 2.97 | 4.0401 | 3.0704 | -969.7 | -24.00 % | 8192 | 0.739 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | min | 125 | 3.30 | 4.1945 | 3.1923 | -1002.2 | -23.89 % | 8192 | 0.822 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | min | 125 | 3.63 | 4.3356 | 3.3039 | -1031.7 | -23.80 % | 8192 | 0.901 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | max | -40 | 2.97 | 2.9916 | 2.2252 | -766.5 | -25.62 % | 2048 | 0.964 | 15 | inside the sweep |
| tt | max | -40 | 3.30 | 3.1756 | 2.3666 | -809.0 | -25.47 % | 1625.5 | 1.025 | 15 | inside the sweep |
| tt | max | -40 | 3.63 | 3.3542 | 2.5032 | -851.1 | -25.37 % | 1024 | 1.031 | 15 | inside the sweep |
| tt | max | 25 | 2.97 | 3.0682 | 2.3056 | -762.5 | -24.85 % | 6501.99 | 0.946 | 14 | not sustained at 64u |
| tt | max | 25 | 3.30 | 3.2307 | 2.4332 | -797.5 | -24.69 % | 5160.64 | 1.025 | 14 | not sustained at 64u |
| tt | max | 25 | 3.63 | 3.3790 | 2.5501 | -828.8 | -24.53 % | 4096 | 1.097 | 14 | not sustained at 64u |
| tt | max | 125 | 2.97 | 3.1285 | 2.3729 | -755.6 | -24.15 % | 8192 | 0.848 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | max | 125 | 3.30 | 3.2711 | 2.4853 | -785.8 | -24.02 % | 8192 | 0.932 | 14 | not sustained at 64u; the top at the top of the sweep |
| tt | max | 125 | 3.63 | 3.4016 | 2.5885 | -813.1 | -23.90 % | 8192 | 1.012 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | typical | -40 | 2.97 | 3.8992 | 2.8846 | -1014.6 | -26.02 % | 2580.32 | 0.895 | 14 | not sustained at 64u |
| ff | typical | -40 | 3.30 | 4.1211 | 3.0491 | -1072.1 | -26.01 % | 2580.32 | 0.966 | 14 | not sustained at 64u |
| ff | typical | -40 | 3.63 | 4.3184 | 3.2066 | -1111.8 | -25.75 % | 1290.16 | 0.973 | 15 | inside the sweep |
| ff | typical | 25 | 2.97 | 3.9912 | 2.9812 | -1010.1 | -25.31 % | 8192 | 0.873 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | typical | 25 | 3.30 | 4.1820 | 3.1307 | -1051.3 | -25.14 % | 8192 | 0.951 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | typical | 25 | 3.63 | 4.3554 | 3.2670 | -1088.4 | -24.99 % | 8192 | 1.025 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | typical | 125 | 2.97 | 4.0697 | 3.0635 | -1006.1 | -24.72 % | 8192 | 0.758 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | typical | 125 | 3.30 | 4.2394 | 3.1966 | -1042.7 | -24.60 % | 8192 | 0.830 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | typical | 125 | 3.63 | 4.3945 | 3.3185 | -1076.0 | -24.48 % | 8192 | 0.900 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | min | -40 | 2.97 | 4.4336 | 3.2931 | -1140.5 | -25.72 % | 4096 | 0.896 | 14 | not sustained at 64u |
| ff | min | -40 | 3.30 | 4.6481 | 3.4620 | -1186.2 | -25.52 % | 4096 | 0.976 | 14 | not sustained at 64u |
| ff | min | -40 | 3.63 | 4.8532 | 3.6149 | -1238.3 | -25.52 % | 3251 | 1.042 | 14 | not sustained at 64u; 1 point(s) outside the ratings on xm46 (vdb_fwd) |
| ff | min | 25 | 2.97 | 4.5578 | 3.4125 | -1145.2 | -25.13 % | 8192 | 0.844 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | min | 25 | 3.30 | 4.7566 | 3.5689 | -1187.7 | -24.97 % | 8192 | 0.925 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | min | 25 | 3.63 | 4.9369 | 3.7112 | -1225.7 | -24.83 % | 8192 | 1.001 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | min | 125 | 2.97 | 4.6560 | 3.5062 | -1149.8 | -24.70 % | 8192 | 0.703 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | min | 125 | 3.30 | 4.8333 | 3.6452 | -1188.1 | -24.58 % | 8192 | 0.776 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | min | 125 | 3.63 | 4.9950 | 3.7721 | -1222.8 | -24.48 % | 8192 | 0.844 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | max | -40 | 2.97 | 3.5037 | 2.5801 | -923.5 | -26.36 % | 2048 | 0.890 | 15 | inside the sweep |
| ff | max | -40 | 3.30 | 3.7172 | 2.7440 | -973.3 | -26.18 % | 1024 | 0.896 | 15 | inside the sweep |
| ff | max | -40 | 3.63 | 3.9230 | 2.8994 | -1023.7 | -26.09 % | 1024 | 0.937 | 15 | 2 point(s) outside the ratings on xm65 (vsub) |
| ff | max | 25 | 2.97 | 3.5766 | 2.6644 | -912.2 | -25.51 % | 5160.64 | 0.876 | 14 | not sustained at 64u |
| ff | max | 25 | 3.30 | 3.7612 | 2.8086 | -952.6 | -25.33 % | 5160.64 | 0.949 | 14 | not sustained at 64u |
| ff | max | 25 | 3.63 | 3.9293 | 2.9405 | -988.8 | -25.17 % | 5160.64 | 1.018 | 14 | not sustained at 64u |
| ff | max | 125 | 2.97 | 3.6449 | 2.7409 | -904.0 | -24.80 % | 8192 | 0.789 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | max | 125 | 3.30 | 3.8076 | 2.8684 | -939.2 | -24.67 % | 8192 | 0.861 | 14 | not sustained at 64u; the top at the top of the sweep |
| ff | max | 125 | 3.63 | 3.9566 | 2.9853 | -971.2 | -24.55 % | 8192 | 0.929 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | typical | -40 | 2.97 | 2.8873 | 2.1764 | -710.9 | -24.62 % | 4096 | 1.017 | 14 | not sustained at 64u |
| ss | typical | -40 | 3.30 | 3.0475 | 2.3025 | -745.0 | -24.45 % | 3251 | 1.107 | 14 | not sustained at 64u; 3 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| ss | typical | -40 | 3.63 | 3.1933 | 2.4160 | -777.3 | -24.34 % | 1290.16 | 1.131 | 14 | not sustained at 64u; 5 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| ss | typical | 25 | 2.97 | 2.9780 | 2.2645 | -713.5 | -23.96 % | 8192 | 0.956 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | typical | 25 | 3.30 | 3.1217 | 2.3785 | -743.2 | -23.81 % | 8192 | 1.059 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | typical | 25 | 3.63 | 3.2521 | 2.4824 | -769.7 | -23.67 % | 8192 | 1.158 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | typical | 125 | 2.97 | 3.0441 | 2.3323 | -711.8 | -23.38 % | 8192 | 0.829 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | typical | 125 | 3.30 | 3.1702 | 2.4325 | -737.6 | -23.27 % | 8192 | 0.926 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | typical | 125 | 3.63 | 3.2857 | 2.5246 | -761.1 | -23.16 % | 8192 | 1.017 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | min | -40 | 2.97 | 3.3221 | 2.5143 | -807.8 | -24.32 % | 8192 | 0.986 | 14 | not sustained at 64u; 4 point(s) outside the ratings on xm26, xm46 (vdb_fwd); the top at the top of the sweep |
| ss | min | -40 | 3.30 | 3.4844 | 2.6427 | -841.8 | -24.16 % | 5160.64 | 1.081 | 14 | not sustained at 64u; 5 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| ss | min | -40 | 3.63 | 3.6313 | 2.7586 | -872.7 | -24.03 % | 6501.99 | 1.188 | 14 | not sustained at 64u; 6 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| ss | min | 25 | 2.97 | 3.4375 | 2.6202 | -817.3 | -23.78 % | 8192 | 0.898 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | min | 25 | 3.30 | 3.5858 | 2.7382 | -847.5 | -23.64 % | 8192 | 1.002 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | min | 25 | 3.63 | 3.7204 | 2.8458 | -874.6 | -23.51 % | 8192 | 1.101 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | min | 125 | 2.97 | 3.5276 | 2.7060 | -821.6 | -23.29 % | 8192 | 0.744 | 13 | not sustained at 64u, 322.5398u; the top at the top of the sweep |
| ss | min | 125 | 3.30 | 3.6561 | 2.8079 | -848.2 | -23.20 % | 8192 | 0.839 | 13 | not sustained at 64u, 322.5398u; the top at the top of the sweep |
| ss | min | 125 | 3.63 | 3.7745 | 2.9021 | -872.4 | -23.11 % | 8192 | 0.929 | 13 | not sustained at 64u, 322.5398u; the top at the top of the sweep |
| ss | max | -40 | 2.97 | 2.5670 | 1.9283 | -638.7 | -24.88 % | 2580.32 | 1.034 | 15 | inside the sweep |
| ss | max | -40 | 3.30 | 2.7238 | 2.0512 | -672.6 | -24.69 % | 2048 | 1.112 | 15 | inside the sweep |
| ss | max | -40 | 3.63 | 2.8736 | 2.1662 | -707.4 | -24.62 % | 1024 | 1.120 | 15 | inside the sweep |
| ss | max | 25 | 2.97 | 2.6451 | 2.0063 | -638.8 | -24.15 % | 8192 | 0.995 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | max | 25 | 3.30 | 2.7850 | 2.1165 | -668.6 | -24.01 % | 6501.99 | 1.090 | 14 | not sustained at 64u |
| ss | max | 25 | 3.63 | 2.9128 | 2.2177 | -695.1 | -23.86 % | 5160.64 | 1.177 | 14 | not sustained at 64u |
| ss | max | 125 | 2.97 | 2.7016 | 2.0671 | -634.5 | -23.49 % | 8192 | 0.883 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | max | 125 | 3.30 | 2.8236 | 2.1639 | -659.6 | -23.36 % | 8192 | 0.981 | 14 | not sustained at 64u; the top at the top of the sweep |
| ss | max | 125 | 3.63 | 2.9353 | 2.2529 | -682.4 | -23.25 % | 8192 | 1.073 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | typical | -40 | 2.97 | 3.6929 | 2.7452 | -947.7 | -25.66 % | 2580.32 | 0.915 | 14 | not sustained at 64u |
| fs | typical | -40 | 3.30 | 3.8982 | 2.9022 | -996.0 | -25.55 % | 2580.32 | 0.990 | 14 | not sustained at 64u |
| fs | typical | -40 | 3.63 | 4.0875 | 3.0500 | -1037.5 | -25.38 % | 1290.16 | 1.002 | 14 | not sustained at 64u |
| fs | typical | 25 | 2.97 | 3.7850 | 2.8399 | -945.2 | -24.97 % | 8192 | 0.890 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | typical | 25 | 3.30 | 3.9666 | 2.9825 | -984.1 | -24.81 % | 8192 | 0.972 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | typical | 25 | 3.63 | 4.1316 | 3.1125 | -1019.0 | -24.66 % | 8192 | 1.049 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | typical | 125 | 2.97 | 3.8612 | 2.9190 | -942.3 | -24.40 % | 8192 | 0.772 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | typical | 125 | 3.30 | 4.0226 | 3.0459 | -976.7 | -24.28 % | 8192 | 0.848 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | typical | 125 | 3.63 | 4.1701 | 3.1621 | -1008.0 | -24.17 % | 8192 | 0.920 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | min | -40 | 2.97 | 4.2064 | 3.1390 | -1067.3 | -25.37 % | 5160.64 | 0.919 | 14 | not sustained at 64u |
| fs | min | -40 | 3.30 | 4.4108 | 3.3002 | -1110.6 | -25.18 % | 4096 | 0.995 | 14 | not sustained at 64u |
| fs | min | -40 | 3.63 | 4.5992 | 3.4461 | -1153.1 | -25.07 % | 4096 | 1.075 | 14 | not sustained at 64u |
| fs | min | 25 | 2.97 | 4.3293 | 3.2557 | -1073.5 | -24.80 % | 8192 | 0.856 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | min | 25 | 3.30 | 4.5184 | 3.4048 | -1113.5 | -24.64 % | 8192 | 0.940 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | min | 25 | 3.63 | 4.6898 | 3.5404 | -1149.4 | -24.51 % | 8192 | 1.020 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | min | 125 | 2.97 | 4.4254 | 3.3469 | -1078.5 | -24.37 % | 8192 | 0.712 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | min | 125 | 3.30 | 4.5938 | 3.4792 | -1114.5 | -24.26 % | 8192 | 0.788 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | min | 125 | 3.63 | 4.7473 | 3.6001 | -1147.2 | -24.17 % | 8192 | 0.859 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | max | -40 | 2.97 | 3.3105 | 2.4522 | -858.2 | -25.92 % | 2048 | 0.915 | 15 | inside the sweep |
| fs | max | -40 | 3.30 | 3.5132 | 2.6065 | -906.6 | -25.81 % | 1024 | 0.924 | 15 | inside the sweep |
| fs | max | -40 | 3.63 | 3.7076 | 2.7543 | -953.3 | -25.71 % | 1024 | 0.969 | 15 | 1 point(s) outside the ratings on xm65 (vsub) |
| fs | max | 25 | 2.97 | 3.3872 | 2.5348 | -852.4 | -25.17 % | 5160.64 | 0.897 | 14 | not sustained at 64u |
| fs | max | 25 | 3.30 | 3.5630 | 2.6725 | -890.5 | -24.99 % | 5160.64 | 0.973 | 14 | not sustained at 64u |
| fs | max | 25 | 3.63 | 3.7232 | 2.7984 | -924.8 | -24.84 % | 5160.64 | 1.046 | 14 | not sustained at 64u |
| fs | max | 125 | 2.97 | 3.4536 | 2.6081 | -845.5 | -24.48 % | 8192 | 0.806 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | max | 125 | 3.30 | 3.6083 | 2.7297 | -878.7 | -24.35 % | 8192 | 0.882 | 14 | not sustained at 64u; the top at the top of the sweep |
| fs | max | 125 | 3.63 | 3.7500 | 2.8412 | -908.8 | -24.24 % | 8192 | 0.954 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | typical | -40 | 2.97 | 3.0405 | 2.2803 | -760.3 | -25.00 % | 3251 | 0.998 | 14 | not sustained at 64u |
| sf | typical | -40 | 3.30 | 3.2106 | 2.4140 | -796.6 | -24.81 % | 2580.32 | 1.080 | 14 | not sustained at 64u; 1 point(s) outside the ratings on xm46 (vdb_fwd) |
| sf | typical | -40 | 3.63 | 3.3673 | 2.5365 | -830.8 | -24.67 % | 2580.32 | 1.166 | 14 | not sustained at 64u; 1 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| sf | typical | 25 | 2.97 | 3.1306 | 2.3697 | -760.9 | -24.31 % | 8192 | 0.950 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | typical | 25 | 3.30 | 3.2833 | 2.4905 | -792.7 | -24.15 % | 8192 | 1.050 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | typical | 25 | 3.63 | 3.4219 | 2.6006 | -821.3 | -24.00 % | 8192 | 1.144 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | typical | 125 | 2.97 | 3.1968 | 2.4389 | -757.9 | -23.71 % | 8192 | 0.828 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | typical | 125 | 3.30 | 3.3313 | 2.5456 | -785.7 | -23.59 % | 8192 | 0.922 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | typical | 125 | 3.63 | 3.4544 | 2.6435 | -811.0 | -23.48 % | 8192 | 1.010 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | min | -40 | 2.97 | 3.4924 | 2.6300 | -862.4 | -24.69 % | 6501.99 | 0.976 | 14 | not sustained at 64u; 4 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| sf | min | -40 | 3.30 | 3.6652 | 2.7665 | -898.7 | -24.52 % | 5160.64 | 1.071 | 14 | not sustained at 64u; 5 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| sf | min | -40 | 3.63 | 3.8212 | 2.8892 | -932.0 | -24.39 % | 6501.99 | 1.176 | 14 | not sustained at 64u; 6 point(s) outside the ratings on xm26, xm46 (vdb_fwd) |
| sf | min | 25 | 2.97 | 3.6076 | 2.7376 | -870.0 | -24.11 % | 8192 | 0.897 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | min | 25 | 3.30 | 3.7656 | 2.8631 | -902.5 | -23.97 % | 8192 | 0.998 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | min | 25 | 3.63 | 3.9089 | 2.9774 | -931.5 | -23.83 % | 8192 | 1.094 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | min | 125 | 2.97 | 3.6968 | 2.8235 | -873.3 | -23.62 % | 8192 | 0.750 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | min | 125 | 3.30 | 3.8353 | 2.9332 | -902.1 | -23.52 % | 8192 | 0.842 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | min | 125 | 3.63 | 3.9624 | 3.0342 | -928.3 | -23.43 % | 8192 | 0.929 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | max | -40 | 2.97 | 2.7068 | 2.0228 | -684.0 | -25.27 % | 2580.32 | 1.018 | 15 | inside the sweep |
| sf | max | -40 | 3.30 | 2.8729 | 2.1526 | -720.3 | -25.07 % | 2048 | 1.091 | 15 | inside the sweep |
| sf | max | -40 | 3.63 | 3.0348 | 2.2759 | -758.9 | -25.01 % | 1024 | 1.092 | 15 | inside the sweep |
| sf | max | 25 | 2.97 | 2.7843 | 2.1018 | -682.4 | -24.51 % | 8192 | 0.985 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | max | 25 | 3.30 | 2.9328 | 2.2186 | -714.2 | -24.35 % | 5160.64 | 1.068 | 14 | not sustained at 64u |
| sf | max | 25 | 3.63 | 3.0684 | 2.3258 | -742.6 | -24.20 % | 4096 | 1.149 | 14 | not sustained at 64u |
| sf | max | 125 | 2.97 | 2.8411 | 2.1645 | -676.5 | -23.81 % | 8192 | 0.878 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | max | 125 | 3.30 | 2.9708 | 2.2672 | -703.5 | -23.68 % | 8192 | 0.971 | 14 | not sustained at 64u; the top at the top of the sweep |
| sf | max | 125 | 3.63 | 3.0895 | 2.3615 | -728.0 | -23.56 % | 8192 | 1.060 | 14 | not sustained at 64u; the top at the top of the sweep |

### The frequency change from the schematic to the joined netlist
Over the 135 corners of 135 that oscillate on both netlists, the joined netlist reads -1238.3 to -634.5 MHz against the schematic, a change of -26.36 % to -23.11 %, median -24.51 %.
| Supply (V) | Corners | Smallest change | Largest change | Median change |
|---|---|---|---|---|
| 2.97 | 45 | -26.36 % | -23.29 % | -24.69 % |
| 3.30 | 45 | -26.18 % | -23.20 % | -24.52 % |
| 3.63 | 45 | -26.09 % | -23.11 % | -24.39 % |
### The worst corner of the joined netlist against the target
Worst corner over every supply: ss transistors, max resistors, -40 C, 2.97 V: **1.9283 GHz**, tail current set 2580.32, 693.35 delivered to a stage, amplitude 1.034 V.
Against the target of 2.5794 GHz the margin is **-651.1 MHz, -25.24 %**: the corner does not meet the target.
Worst corner at 3.3 V and above: ss transistors, max resistors, -40 C, 3.30 V: **2.0512 GHz**, tail current set 2048, 783.525 delivered to a stage, amplitude 1.112 V.
Against the target of 2.5794 GHz the margin is **-528.3 MHz, -20.48 %**: the corner does not meet the target.

The worst corner is the same corner on both netlists -- ss transistors, the
highest resistors, −40 °C, the lowest supply -- and on the joined netlist it is
24.9 % lower.

### What the layout costs, and where

The change is nearly the same at every corner, −23 % to −26 %, which is not
what a resistor's tolerance or a transistor's speed would give: it is the
layout's own. `python3 sim/max-frequency-joined/diagnostics/what_the_layout_costs.py`
runs five single decks at one point. Each comparison requires a sustained
frequency on both decks. The table below is the historical run at tt,
−40 °C, 2.97 V and 812.7493 µA with the 20–40 ns counter.

tt, -40 C, 2.97 V, tail current set 812.7493u: one deck each, local ngspice, 10 averaged periods at the take-off pair
| Deck | Frequency (GHz) | Against the schematic | Amplitude at the take-off pair (V) | Tail delivered to a stage (uA) |
|---|---|---|---|---|
| schematic | 3.3193 | +0.0 % | 1.781 | 753.9 |
| schematic, tile areas | 3.1067 | -6.4 % | 1.819 | 754.3 |
| joined | 2.4685 | -25.6 % | 0.871 | 749.4 |
| joined, no wiring C | 3.0796 | -7.2 % | 1.783 | 750.0 |
| joined, half wiring C | 2.7406 | -17.4 % | 1.141 | 749.7 |

Read from the bottom up at that point:

- **The wiring's capacitance is most of it.** With every parasitic capacitor of
  the extracted netlist removed and its resistances kept, the joined netlist
  reads 3.0796 GHz; as extracted, 2.4685 GHz. A loop node carries 5.4 to 5.8
  fF of wiring capacitance in the lumped model against some 20 fF of device
  capacitance, and the take-off pins, `clk_0_p` and `clk_0_n`, carry 3.7 and
  6.6 fF behind their 40 kΩ loads: that is why the amplitude at the take-off
  pair is about half the schematic's (0.87 V against 1.78 V at this point) and
  grows back to 1.78 V with the capacitors gone. The frequency is measured at
  those pins; measured on the loop nodes themselves at this point it is the
  same number, 2.4686 against 2.4685 GHz.
- **The devices' junction areas are the next.** The schematic sizes each
  device as shared fingers (`nf=2` for the forward pair, `nf=6` for the tail,
  0.18 µm extensions); the tile draws the fingers as separate devices, each
  with its own diffusion. With the tile's areas the schematic reads 3.1067 GHz
  instead of 3.3193 GHz: −6.4 %.
- **What remains at "no wiring C"**, 3.0796 against 3.1067 GHz, about −0.9 %,
  is the wiring's resistance (every leg is under 36 Ω) and the devices as
  drawn, with the tile's doubled mirrors and its tied-off devices on the bias
  lines. Nothing more is attributed here; which nets' wiring carries the
  capacitance is taken apart [below](#which-nets-carry-it-group-by-group).

The delivered loop tail current agrees within 1 % between the two netlists at
every one of these decks, so the doubled mirrors are accounted for by the
twice-over bias current and take no part in the change.

#### Which nets carry it, group by group

The five decks above scale every parasitic capacitor together, so they say
what the wiring costs and not where. The same script with `--by-group`
(issue #62) puts each of the extracted netlist's 54 capacitor cards into
exactly one group and, at two points, runs the joined netlist as extracted,
with every group removed, with each group removed alone, and with 1 fF taken
from and added to each group alone for its slope: 52 decks, run as one
`klt sim` job of two workers on the batch fleet (`klt-sim-4d681d6b0907`,
2026-12-26, ngspice-47 on the fleet's worker at open_pdks `f6eeac7`). Every
deck's measurements, as the harness parsed them, are kept in
[`diagnostics/wiring-groups/20261226-071027-4d681d6b0907.json`](diagnostics/wiring-groups/20261226-071027-4d681d6b0907.json),
and the two tables below are printed from that file:

```
python3 sim/max-frequency-joined/diagnostics/what_the_layout_costs.py \
    --from sim/max-frequency-joined/diagnostics/wiring-groups/20261226-071027-4d681d6b0907.json
```

**These are diagnostic decks, not records: no specification row is read from
them.** Both points are on the extracted netlist
[`tt_um_mcml_vco.extracted.spice`](../../layout/joined-loop-nodes/tt_um_mcml_vco.extracted.spice)
(sha256 `270aa447ea16b129…`) under this bench's fragment:

| | `tt` point | `ss_res_max` point |
|---|---|---|
| Transistors, resistors | typical, typical | ss, the highest (`res_ss`) |
| Temperature, supply | −40 °C, 2.97 V | −40 °C, 2.97 V |
| Tail current set | 812.7493 µA | 2580.318 µA |
| Load code | none: the bench sweeps `tail_current` only, and the take-off pairs keep the tile's own 40 kΩ loads | the same |
| Measurement window | 10 averaged rising zero-crossing periods of `v(clk_0_p) − v(clk_0_n)` from the first crossing after 20 ns; amplitude half the peak-to-peak between 20 ns and 40 ns | the same |
| Time-step limit | 2.403846153 ps, to 41 ns | the same |
| As extracted | 2.4685 GHz, 0.871 V: the `joined` deck above | 1.9283 GHz, 1.034 V: the worst corner of record `20261208-221428-2376173` |

A card to the substrate node `vsubs` is counted by its net. The 17 cards
between two nets are one group, `coupling`, whatever they join: the six that
touch `GND` or `VDD` (1.28 fF from `GND` to `VDD`, 1.38 fF from `GND` to
`tail_bias`, 0.75 fF from `GND` to `takeoff_tail_bias`, 0.63 fF from `VDD` to
`clk_1_n`, and 0.02 fF each from `GND` to `out_n_1` and `out_p_1`) and the
eleven that join two other nets, 2.56 fF of them from `tail_bias` to
`takeoff_tail_bias`. A group's slope is taken with its 1 fF spread over its
cards in proportion to their size, so it is the group's average: for
`coupling`, whose cards sit on different nets, not that of its most active
card. The slope column reads "MHz gained per fF removed".

#### `tt`, −40 °C, 2.97 V, tail current set 812.7493 µA

| Group removed | Cards | Capacitance (fF) | Frequency (GHz) | Against joined (MHz) | Amplitude (V) | Slope (MHz gained per fF removed, +-1 fF) |
|---|---|---|---|---|---|---|
| none (as extracted) | 0 | 0.000 | 2.4685 | +0.0 | 0.871 | -- |
| loop nodes | 4 | 22.410 | 3.0258 | +557.3 | 0.732 | +20.27 |
| loop common sources | 2 | 8.235 | 2.4721 | +3.5 | 0.869 | +0.42 |
| take-off pins | 4 | 23.568 | 2.4690 | +0.4 | 1.950 | +0.06 |
| take-off common sources | 2 | 1.315 | 2.4685 | +0.0 | 0.868 | -0.00 |
| bias lines | 2 | 59.275 | 2.4685 | +0.0 | 0.871 | -0.00 |
| supplies | 2 | 215.683 | 2.4688 | +0.3 | 0.871 | +0.00 |
| unused pins | 21 | 1.930 | 2.4685 | +0.0 | 0.871 | +0.00 |
| coupling | 17 | 7.533 | 2.4994 | +30.9 | 0.866 | +4.03 |
| all | 54 | 339.950 | 3.0796 | +611.1 | 1.783 | -- |

The separate removals add to +592.4 MHz; removing all gives +611.1 MHz; all minus the sum is +18.6 MHz. Ratings: 308 checks on each of 26 decks, all inside. Tail delivered to a stage: 748.3 to 751.2 µA.

#### `ss_res_max`, −40 °C, 2.97 V, tail current set 2580.318 µA

| Group removed | Cards | Capacitance (fF) | Frequency (GHz) | Against joined (MHz) | Amplitude (V) | Slope (MHz gained per fF removed, +-1 fF) |
|---|---|---|---|---|---|---|
| none (as extracted) | 0 | 0.000 | 1.9283 | +0.0 | 1.034 | -- |
| loop nodes | 4 | 22.410 | 2.3529 | +424.6 | 0.862 | +15.54 |
| loop common sources | 2 | 8.235 | 1.9283 | -0.1 | 1.034 | -0.01 |
| take-off pins | 4 | 23.568 | 1.9284 | +0.0 | 2.173 | +0.07 |
| take-off common sources | 2 | 1.315 | 1.9284 | +0.0 | 1.034 | +0.03 |
| bias lines | 2 | 59.275 | 1.9283 | -0.0 | 1.034 | +0.00 |
| supplies | 2 | 215.683 | 1.9288 | +0.4 | 1.034 | +0.00 |
| unused pins | 21 | 1.930 | 1.9283 | +0.0 | 1.034 | +0.00 |
| coupling | 17 | 7.533 | 1.9530 | +24.6 | 1.023 | +3.22 |
| all | 54 | 339.950 | 2.3915 | +463.2 | 2.011 | -- |

The separate removals add to +449.6 MHz; removing all gives +463.2 MHz; all minus the sum is +13.6 MHz. Ratings: 308 checks on each of 26 decks, all inside. Tail delivered to a stage: 691.5 to 695.1 µA.

Read from the tables:

- **The loop nodes' wiring is the frequency cost.** `out_n`, `out_p`,
  `out_n_1` and `out_p_1` carry 22.4 fF to the substrate, 6.6 % of the wiring
  capacitance, and removing it alone gains 557.3 MHz at `tt` and 424.6 MHz at
  `ss_res_max`: 91 % and 92 % of the 611.1 and 463.2 MHz that all the wiring
  costs there. Its slope is 20.3 MHz per fF at `tt` and 15.5 MHz per fF at
  the worst corner. A new layout shortens this wiring first.
- **The capacitance between nets is the next.** Removing `coupling` alone
  gains 30.9 MHz at `tt` and 24.6 MHz at `ss_res_max`: 5 % of the whole from
  2.2 % of the capacitance. The run does not separate a group's cards. Those
  of this group that touch a loop node or a loop common source come to
  0.75 fF: 0.23 fF from `out_n_1` to `out_p_1`, 0.16 fF each from `net_11`
  and `net_15` to `out_p_1`, 0.07 fF each to `out_n_1`, 0.009 fF each from a
  take-off pin to a loop node, and 0.017 fF each from `GND` to `out_n_1` and
  `out_p_1`. The group's other 6.8 fF sit on the supplies, the bias lines and
  a take-off pin, where 277 fF and 23.6 fF to the substrate gain 0.7 MHz
  together at `tt`; so the 0.75 fF on the ring's own nets are the likely
  carriers. That is a reading of the netlist, not a measurement.
- **The take-off pins cost the amplitude, not the frequency.** `clk_0_n`,
  `clk_0_p`, `clk_1_n` and `clk_1_p` carry 23.6 fF behind their 40 kΩ loads,
  as much as the loop nodes do. Removing it gains 0.4 MHz at `tt` and 0.0 MHz
  at `ss_res_max`, and raises the amplitude at the take-off pair from 0.871 V
  to 1.950 V at `tt` and from 1.034 V to 2.173 V at `ss_res_max`. The ring's
  speed is set where the take-off pair loads its loop nodes, with its gates
  alone. A layout without tile pins behind the 40 kΩ loads would give the
  take-off pair back its amplitude; by these decks it would not make the ring
  faster.
- **The rest of the wiring capacitance costs nothing measurable.** `GND` and
  `VDD` (215.7 fF), the bias lines (59.3 fF) and the unused pins (1.9 fF) are
  81 % of the wiring capacitance and gain 0.3 MHz together at `tt` and
  0.4 MHz at `ss_res_max`. The loop common sources, `net_11` and `net_15`,
  gain 3.5 MHz at `tt` and nothing resolvable at `ss_res_max`.
- **The separate effects do not add up to the whole.** At `tt` the eight
  removals alone add to +592.4 MHz, and removing every group together gives
  +611.1 MHz: 18.6 MHz more, 3.0 % of the whole. At `ss_res_max` they add to
  +449.6 MHz against +463.2 MHz: 13.6 MHz more, 2.9 %. Each group costs a
  little more once the others are gone, as a delay that falls with the total
  capacitance has it.

Two limits on reading the tables. The bench's time-step check
([below](#the-time-step-check)) moved the points of `ss_res_max` by up to
144 kHz between the full and the half step, so a difference of a tenth of a
MHz at that corner is not resolved: the −0.1 MHz of the loop common sources
there is within it. And the slopes are taken 1 fF either side of the
extracted netlist, where every other group is still present.

All 52 decks sustained the oscillation and read inside all 308 rating checks.
Over all the decks the tail delivered to a stage stayed at 748.3 to 751.2 µA
at `tt` and 691.5 to 695.1 µA at `ss_res_max`, the joined deck's own figures
among them, so no variant moved the bias. The `as extracted` and `all
removed` decks at `tt` read 2.4685 and 3.0796 GHz, the figures of the five
decks above, which ran locally: there is no difference to explain. At
`ss_res_max` no all-removed figure was committed before; it reads 2.3915 GHz.

### The worst corner

**On the joined netlist the worst corner over every supply is ss transistors,
max resistors, −40 °C, 2.97 V: 1.9283 GHz**, with the tail current set to
2580.3 µA, 693 µA delivered to a stage and an amplitude of 1.034 V; its top
lies inside the sweep. **Against the target of 2.5794 GHz the margin is
−651.1 MHz, −25.24 %: the target is not met.** At 3.3 V and above the worst
corner is the same transistors and resistors at −40 °C and 3.30 V: 2.0512 GHz,
−528.3 MHz, −20.48 %. The largest top of any corner is 3.7721 GHz (ff, the
lowest resistors, 125 °C, 3.63 V), itself at the sweep's ceiling.

The schematic at the same worst corner reads 2.5670 GHz, −0.5 % against the
target. The row asked for the extracted netlist, and on the extracted netlist
the shortfall is a quarter of the target, not half a percent. No row of the
spec is met or failed by this record alone: a top frequency counts for the row
only after the time-step check (DR-004, 129 kHz when the step is halved). The
worst corner's top meets the limit at the full step. At `ff_res_min`, the
quarter step (600.9615382 fs) is the coarsest tested step for which every
eligible point passes when the step is halved. See
[The time-step check](#the-time-step-check).

### What every point reads outside the ratings

No device reaches a voltage or current rating at any point: the largest
readings are 3.368 V of `|Vds|`, 3.238 V of `|Vgs|` and `|Vgd|`, 3.534 V of
`|Vdb|`, 3.428 V across a resistor and 0.955 mA through one, against 3.63 V
and 1.0 mA. Forty-five points are marked FAIL for two readings that are not
stress:

### The worst of every rating quantity over all points
| Quantity | Largest over the record | Where (point, device) | Rating | Points over it |
|---|---|---|---|---|
| \|Vds\| | 3.36836 V | `res_max_-40c_3.63v_tail_current-8192u` | 3.63 V | 0 |
| \|Vgs\| | 3.23758 V | `ss_res_min_125c_3.63v_tail_current-8192u` | 3.63 V | 0 |
| \|Vgd\| | 3.23758 V | `ss_res_min_125c_3.63v_tail_current-8192u` | 3.63 V | 0 |
| \|Vdb\| | 3.534 V | `ss_res_min_125c_3.63v_tail_current-64u` | 3.63 V | 0 |
| Vdb_fwd | 1.12883e-06 V | `ss_res_min_-40c_3.63v_tail_current-2048u`, xm46_vdb_fwd | 0 V + 1 uV | 42 |
| \|Vres\| | 3.4275 V | `ff_res_max_-40c_3.63v_tail_current-8192u` | 3.63 V | 0 |
| \|Ires\| | 0.954537 mA | `ff_res_min_125c_3.63v_tail_current-8192u` | 1 mA | 0 |
### Points failing each check
| Check | Points | Devices it fails on |
|---|---|---|
| `vdb_fwd` | 78 | 2: xm26, xm46 |
| `vsub` | 3 | 1: xm65 |

- **`vdb_fwd` on `xm26` and `xm46`, 78 readings over 42 points.** The two devices are
  W 4 µm devices of the tied-off halves, the kind whose island the via put on
  ground: their gate is at ground, the terminal the extractor calls the source
  is on the loop bias line, and the drain and the bulk are on ground, the
  drain through a leg resistor no current crosses. The forward-bias check
  reads that leg's node against the bulk's, both at ground within the solver's
  tolerance, and 1.13 µV of numerical offset is over the 1 µV the check
  allows. It is a node the circuit does not define, as the as-drawn records
  said of their floating drain nodes; no junction is forward biased.
- **`vsub` on `xm65`, 3 point-readings at 3.63 V.** A 40 kΩ take-off load's
  substrate terminal reads `|Vsub|` of 3.63 V, the supply, where the rating is
  3.63 V: the comparison fails on the round-off of the reading.

Those readings make nine records `fail` and six `characterized`. None of the
45 points is a corner's top: a top is read off the points that passed.

## The time-step check

DR-004 item 4 asks that halving the maximum time step move a point by less than
129 kHz. Its status is `proposed` (issue #2). Two bundles of the joined netlist
were re-run for it (issue #61): `ss_res_max`, which holds the worst top, and
`ff_res_min`. Each record holds the same 135 points as the bundle's full-step
record, and each was taken with `--tmax-scale`:

| Record | Bundle | Maximum time step | Status |
|---|---|---|---|
| [`20261208-221428-2376173`](records/20261208-221428-2376173.md) | `ss_res_max` | 2.403846153 ps (full step) | characterized |
| [`20261225-023749-54d872f`](records/20261225-023749-54d872f.md) | `ss_res_max` | 1.201923076 ps | characterized |
| [`20261225-023758-54d872f`](records/20261225-023758-54d872f.md) | `ss_res_max` | 600.9615382 fs | characterized |
| [`20261225-023909-54d872f`](records/20261225-023909-54d872f.md) | `ss_res_max` | 3.605769229 ps (negative control) | characterized |
| [`20261208-222148-2376173`](records/20261208-222148-2376173.md) | `ff_res_min` | 2.403846153 ps (full step) | fail (ratings) |
| [`20261225-023752-54d872f`](records/20261225-023752-54d872f.md) | `ff_res_min` | 1.201923076 ps | fail (ratings) |
| [`20261229-185709-876e8dc`](records/20261229-185709-876e8dc.md) | `ff_res_min` | 600.9615382 fs | fail (ratings) |
| [`20261229-135133-d1f8acb`](records/20261229-135133-d1f8acb.md) | `ff_res_min` | 300.4807691 fs | fail (ratings) |

The half-, quarter- and eighth-step `ff_res_min` records use byte-identical
frozen copies of the manifest, bench fragment and extracted DUT. All three use
ngspice 47 and gf180mcuD at open_pdks `f6eeac7`. They average the same ten
rising zero-crossing periods in the 20–40 ns window and check device stress
through 41 ns. The generated analysis commands differ only in the maximum
step and the period of the crossing-count padding after the window. To repeat
the quarter-step run locally, start at the repository root and use the
record's revision for both the harness and the bench. The active bench runs
to 49 ns with the late-cycle counter.

```sh
git worktree add --detach ../vco-quarter-step 876e8dc016dda6c2b49155eedc8c5e5e54e703cc
cd ../vco-quarter-step/sim
python3 -m harness.cli corner max-frequency-joined ff_res_min --backend local \
    --jobs 8 --num-threads 1 --tmax-scale 0.25 --evidence-form compact
```

The tables below are printed by
`python3 sim/max-frequency-joined/diagnostics/time_step_check.py <coarser> <finer>`.
"Same point moved" is the finer record's frequency minus the coarser one's at
the coarser top's tail current. Only points that are sustained and inside the
PDK ratings in both records are counted. The diagnostic compares the absolute
change in frequency from `points.txt` with 129 kHz before rounding for display.

**What it shows.**

- **The worst corner meets the limit.** At ss, max resistors, −40 °C, 2.97 V
  on the extracted netlist with the tail current set to 2580.3 µA,
  the top moves +78.836 kHz from the full step to half of it, and +18.222 kHz
  from half to a quarter. It reads 1.928344, 1.928423 and 1.928441 GHz. The
  target of 2.5794 GHz is still not met.
- **`ss_res_max` as a whole does not meet it at the full step**: 10 of 129
  points, one of them a top (−40 °C, 3.63 V, +132.337 kHz), move 129 kHz or
  more. From half to a quarter step none of the 129 does.
- **`ff_res_min` first meets the limit from quarter to eighth step.** Full to
  half moves all 125 eligible points by at least 129 kHz. Half to quarter
  moves 46 by at least that much, including four of the nine tops. Quarter
  to eighth moves every eligible point by at most 40.410 kHz. All nine
  quarter-step tops remain eligible at the eighth step.
- **The coarsest qualifying steps measured** are 1.201923076 ps for
  `ss_res_max` and 600.9615382 fs for `ff_res_min`, each checked against half
  that step. All three finer `ff_res_min` records exclude the same ten
  points from the comparison. Nine have no sustained oscillation and one
  exceeds a device rating (−40 °C, 3.63 V, tail current 1625.499 µA).

### `ss_res_max`: full step against half

Records `20261208-221428-2376173` (2.403846153 ps) against `20261225-023749-54d872f` (1.201923076 ps):

| Corner | Temp (C) | Supply (V) | Top, coarser step (GHz) | Tail (uA) | Top, finer step (GHz) | Tail (uA) | Same point moved (kHz) | Against 129 kHz |
|---|---|---|---|---|---|---|---|---|
| ss, max R | -40 | 2.97 | 1.928344 | 2580.32 | 1.928423 | 2580.32 | +78.836 | below |
| ss, max R | -40 | 3.30 | 2.051155 | 2048 | 2.051249 | 2048 | +94.667 | below |
| ss, max R | -40 | 3.63 | 2.166224 | 1024 | 2.166356 | 1024 | +132.337 | **not below** |
| ss, max R | 25 | 2.97 | 2.006335 | 8192 | 2.006412 | 8192 | +76.485 | below |
| ss, max R | 25 | 3.30 | 2.116452 | 6501.99 | 2.116539 | 6501.99 | +87.351 | below |
| ss, max R | 25 | 3.63 | 2.217687 | 5160.64 | 2.217787 | 5160.64 | +99.843 | below |
| ss, max R | 125 | 2.97 | 2.067067 | 8192 | 2.067164 | 8192 | +96.996 | below |
| ss, max R | 125 | 3.30 | 2.163941 | 8192 | 2.164051 | 8192 | +109.579 | below |
| ss, max R | 125 | 3.63 | 2.252854 | 8192 | 2.252976 | 8192 | +122.323 | below |

Tops moved by 129 kHz or more: 1 of 9. Largest movement of any point that counts at both steps: +144.142 kHz at `ss_res_max_-40c_3.63v_tail_current-812.7493u`; 10 of 129 such points moved 129 kHz or more. Points that count at one step only: none.

### `ss_res_max`: half step against quarter

Records `20261225-023749-54d872f` (1.201923076 ps) against `20261225-023758-54d872f` (600.9615382 fs):

| Corner | Temp (C) | Supply (V) | Top, coarser step (GHz) | Tail (uA) | Top, finer step (GHz) | Tail (uA) | Same point moved (kHz) | Against 129 kHz |
|---|---|---|---|---|---|---|---|---|
| ss, max R | -40 | 2.97 | 1.928423 | 2580.32 | 1.928441 | 2580.32 | +18.222 | below |
| ss, max R | -40 | 3.30 | 2.051249 | 2048 | 2.051272 | 2048 | +22.301 | below |
| ss, max R | -40 | 3.63 | 2.166356 | 1024 | 2.166387 | 1024 | +30.975 | below |
| ss, max R | 25 | 2.97 | 2.006412 | 8192 | 2.006430 | 8192 | +18.116 | below |
| ss, max R | 25 | 3.30 | 2.116539 | 6501.99 | 2.116561 | 6501.99 | +21.503 | below |
| ss, max R | 25 | 3.63 | 2.217787 | 5160.64 | 2.217811 | 5160.64 | +24.593 | below |
| ss, max R | 125 | 2.97 | 2.067164 | 8192 | 2.067186 | 8192 | +22.648 | below |
| ss, max R | 125 | 3.30 | 2.164051 | 8192 | 2.164076 | 8192 | +25.757 | below |
| ss, max R | 125 | 3.63 | 2.252976 | 8192 | 2.253004 | 8192 | +28.425 | below |

Tops moved by 129 kHz or more: 0 of 9. Largest movement of any point that counts at both steps: +34.561 kHz at `ss_res_max_-40c_3.63v_tail_current-812.7493u`; 0 of 129 such points moved 129 kHz or more. Points that count at one step only: none.

### `ff_res_min`: full step against half

Records `20261208-222148-2376173` (2.403846153 ps) against `20261225-023752-54d872f` (1.201923076 ps):

| Corner | Temp (C) | Supply (V) | Top, coarser step (GHz) | Tail (uA) | Top, finer step (GHz) | Tail (uA) | Same point moved (kHz) | Against 129 kHz |
|---|---|---|---|---|---|---|---|---|
| ff, min R | -40 | 2.97 | 3.293091 | 4096 | 3.293438 | 4096 | +347.059 | **not below** |
| ff, min R | -40 | 3.30 | 3.461973 | 4096 | 3.462372 | 4096 | +399.155 | **not below** |
| ff, min R | -40 | 3.63 | 3.614877 | 3251 | 3.615341 | 3251 | +463.950 | **not below** |
| ff, min R | 25 | 2.97 | 3.412521 | 8192 | 3.412962 | 8192 | +441.414 | **not below** |
| ff, min R | 25 | 3.30 | 3.568946 | 8192 | 3.569450 | 8192 | +504.471 | **not below** |
| ff, min R | 25 | 3.63 | 3.711170 | 8192 | 3.711736 | 8192 | +566.148 | **not below** |
| ff, min R | 125 | 2.97 | 3.506161 | 8192 | 3.506740 | 8192 | +579.104 | **not below** |
| ff, min R | 125 | 3.30 | 3.645214 | 8192 | 3.645859 | 8192 | +644.562 | **not below** |
| ff, min R | 125 | 3.63 | 3.772113 | 8192 | 3.772822 | 8192 | +708.729 | **not below** |

Tops moved by 129 kHz or more: 9 of 9. Largest movement of any point that counts at both steps: +708.729 kHz at `ff_res_min_125c_3.63v_tail_current-8192u`; 125 of 125 such points moved 129 kHz or more. Points that count at one step only: none.

### `ff_res_min`: half step against quarter

Records `20261225-023752-54d872f` (1.201923076 ps) against `20261229-185709-876e8dc` (600.9615382 fs):

| Corner | Temp (C) | Supply (V) | Top, coarser step (GHz) | Tail (uA) | Top, finer step (GHz) | Tail (uA) | Same point moved (kHz) | Against 129 kHz |
|---|---|---|---|---|---|---|---|---|
| ff, min R | -40 | 2.97 | 3.293438 | 4096 | 3.293522 | 4096 | +84.607 | below |
| ff, min R | -40 | 3.30 | 3.462372 | 4096 | 3.462470 | 4096 | +97.106 | below |
| ff, min R | -40 | 3.63 | 3.615341 | 3251 | 3.615457 | 3251 | +116.333 | below |
| ff, min R | 25 | 2.97 | 3.412962 | 8192 | 3.413064 | 8192 | +101.343 | below |
| ff, min R | 25 | 3.30 | 3.569450 | 8192 | 3.569565 | 8192 | +114.672 | below |
| ff, min R | 25 | 3.63 | 3.711736 | 8192 | 3.711866 | 8192 | +129.508 | **not below** |
| ff, min R | 125 | 2.97 | 3.506740 | 8192 | 3.506876 | 8192 | +135.275 | **not below** |
| ff, min R | 125 | 3.30 | 3.645859 | 8192 | 3.646010 | 8192 | +151.538 | **not below** |
| ff, min R | 125 | 3.63 | 3.772822 | 8192 | 3.772988 | 8192 | +166.547 | **not below** |

Tops moved by 129 kHz or more: 4 of 9. Largest movement of any point that counts at both steps: +166.547 kHz at `ff_res_min_125c_3.63v_tail_current-8192u`; 46 of 125 such points moved 129 kHz or more. Points that count at one step only: none.

### `ff_res_min`: quarter step against eighth

Records `20261229-185709-876e8dc` (600.9615382 fs) against `20261229-135133-d1f8acb` (300.4807691 fs):

| Corner | Temp (C) | Supply (V) | Top, coarser step (GHz) | Tail (uA) | Top, finer step (GHz) | Tail (uA) | Same point moved (kHz) | Against 129 kHz |
|---|---|---|---|---|---|---|---|---|
| ff, min R | -40 | 2.97 | 3.293522 | 4096 | 3.293543 | 4096 | +20.610 | below |
| ff, min R | -40 | 3.30 | 3.462470 | 4096 | 3.462494 | 4096 | +23.978 | below |
| ff, min R | -40 | 3.63 | 3.615457 | 3251 | 3.615486 | 3251 | +28.758 | below |
| ff, min R | 25 | 2.97 | 3.413064 | 8192 | 3.413088 | 8192 | +24.463 | below |
| ff, min R | 25 | 3.30 | 3.569565 | 8192 | 3.569593 | 8192 | +28.032 | below |
| ff, min R | 25 | 3.63 | 3.711866 | 8192 | 3.711896 | 8192 | +30.312 | below |
| ff, min R | 125 | 2.97 | 3.506876 | 8192 | 3.506908 | 8192 | +31.976 | below |
| ff, min R | 125 | 3.30 | 3.646010 | 8192 | 3.646046 | 8192 | +35.892 | below |
| ff, min R | 125 | 3.63 | 3.772988 | 8192 | 3.773028 | 8192 | +39.860 | below |

Tops moved by 129 kHz or more: 0 of 9. Largest movement of any point that counts at both steps: +40.410 kHz at `ff_res_min_25c_3.63v_tail_current-1290.159u`; 0 of 125 such points moved 129 kHz or more. Points that count at one step only: none.

### `ff_res_min`: half step against eighth (two halvings)

This earlier comparison measures the combined signed movement over two
halvings. The two single-halving tables above test each step separately.

Records `20261225-023752-54d872f` (1.201923076 ps) against `20261229-135133-d1f8acb` (300.4807691 fs):

| Corner | Temp (C) | Supply (V) | Top, coarser step (GHz) | Tail (uA) | Top, finer step (GHz) | Tail (uA) | Same point moved (kHz) | Against 129 kHz |
|---|---|---|---|---|---|---|---|---|
| ff, min R | -40 | 2.97 | 3.293438 | 4096 | 3.293543 | 4096 | +105.217 | below |
| ff, min R | -40 | 3.30 | 3.462372 | 4096 | 3.462494 | 4096 | +121.083 | below |
| ff, min R | -40 | 3.63 | 3.615341 | 3251 | 3.615486 | 3251 | +145.090 | **not below** |
| ff, min R | 25 | 2.97 | 3.412962 | 8192 | 3.413088 | 8192 | +125.806 | below |
| ff, min R | 25 | 3.30 | 3.569450 | 8192 | 3.569593 | 8192 | +142.705 | **not below** |
| ff, min R | 25 | 3.63 | 3.711736 | 8192 | 3.711896 | 8192 | +159.820 | **not below** |
| ff, min R | 125 | 2.97 | 3.506740 | 8192 | 3.506908 | 8192 | +167.250 | **not below** |
| ff, min R | 125 | 3.30 | 3.645859 | 8192 | 3.646046 | 8192 | +187.431 | **not below** |
| ff, min R | 125 | 3.63 | 3.772822 | 8192 | 3.773028 | 8192 | +206.407 | **not below** |

Tops moved by 129 kHz or more: 6 of 9. Largest movement of any point that counts at both steps: +206.407 kHz at `ff_res_min_125c_3.63v_tail_current-8192u`; 82 of 125 such points moved 129 kHz or more. Points that count at one step only: none.

### Negative control: a coarser step

A step 1.5 times the manifest's, against the full step. All nine tops move
129 kHz or more, so the comparison does report a failing pair.

Records `20261225-023909-54d872f` (3.605769229 ps) against `20261208-221428-2376173` (2.403846153 ps):

| Corner | Temp (C) | Supply (V) | Top, coarser step (GHz) | Tail (uA) | Top, finer step (GHz) | Tail (uA) | Same point moved (kHz) | Against 129 kHz |
|---|---|---|---|---|---|---|---|---|
| ss, max R | -40 | 2.97 | 1.928205 | 2580.32 | 1.928344 | 2580.32 | +139.062 | **not below** |
| ss, max R | -40 | 3.30 | 2.050990 | 2048 | 2.051155 | 2048 | +164.910 | **not below** |
| ss, max R | -40 | 3.63 | 2.165992 | 1024 | 2.166224 | 1024 | +231.786 | **not below** |
| ss, max R | 25 | 2.97 | 2.006199 | 8192 | 2.006335 | 8192 | +136.049 | **not below** |
| ss, max R | 25 | 3.30 | 2.116298 | 6501.99 | 2.116452 | 6501.99 | +154.079 | **not below** |
| ss, max R | 25 | 3.63 | 2.217516 | 5160.64 | 2.217687 | 5160.64 | +170.646 | **not below** |
| ss, max R | 125 | 2.97 | 2.066892 | 8192 | 2.067067 | 8192 | +174.314 | **not below** |
| ss, max R | 125 | 3.30 | 2.163745 | 8192 | 2.163941 | 8192 | +196.185 | **not below** |
| ss, max R | 125 | 3.63 | 2.252635 | 8192 | 2.252854 | 8192 | +218.726 | **not below** |

Tops moved by 129 kHz or more: 9 of 9. Largest movement of any point that counts at both steps: +253.225 kHz at `ss_res_max_-40c_3.63v_tail_current-812.7493u`; 117 of 129 such points moved 129 kHz or more. Points that count at one step only: none.

## What this does not show

- **That the target is met, or by how much it could be.** The joined layout is
  the upstream author's with eight vias: its wiring capacitance, its
  single-finger devices and its tile wrapper are as drawn. A layout of this
  repository's own, with shared-finger devices, shorter loop-node wiring and no
  tile pins behind the 40 kΩ loads, has not been drawn; the cost measured here
  is what this layout costs, not what a layout must cost.
  [Which nets carry it](#which-nets-carry-it-group-by-group) says which of its
  wiring to shorten first.
- **Which cards of a group carry its cost.** Each group was removed as a
  whole and once: the 30.9 MHz of `coupling` is not followed to its cards,
  no other grouping was run, and no point but the two above.
- **A time-step check across the full matrix.** The half-to-quarter check
  qualifies `ss_res_max` and the quarter-to-eighth check qualifies
  `ff_res_min` on this extracted bench. The other thirteen bundles still
  need a half-step repeat for their frequencies to support DR-004.
- **Anything about silicon.** This is ngspice's reading of an extracted
  netlist at one PDK revision, not a measurement.

## Filed against the tool

- [klayout-tools#5332](https://github.com/2AMLogic/klayout-tools/issues/5332),
  commented on 2026-12-08 with this run's data: a `klt sim` deck-list job
  asked for four workers never completes a unit on the fleet's current runner,
  while the same decks with two finish in minutes, and `--cancel` leaves the
  Spot instance running. This bench's fifteen records were taken with
  `--batch-workers 2`; the first attempt, with the harness's default of four,
  produced no record.
- The two frictions of the as-drawn extraction stand
  ([klayout-tools#9207](https://github.com/2AMLogic/klayout-tools/issues/9207),
  [klayout-tools#9208](https://github.com/2AMLogic/klayout-tools/issues/9208));
  no new one was met in reading the joined layout.
