# upstream-typical-point

The first bench of the real oscillator (issue #5). It runs the exported
schematic netlist with the switched PMOS load fingers
([`design/netlist/vco_core_pfet_fingers.spice`](../../design/netlist/vco_core_pfet_fingers.spice),
the upstream schematic as drawn) at the upstream author's typical corner --
tt, typical resistors, 25 °C, 3.3 V -- over load codes 0 and 1 and thirteen
tail currents, and compares what ngspice reads with what the upstream author
reports from Xyce.

Everything here is schematic level: no layout parasitics, and not a spec
result. The [spec](../../spec/target-spec.md) asks for the worst corner on
the extracted netlist; those are issues #6 and #8.

## The records

| Record | Maximum time step | What it is |
|---|---|---|
| [`20261205-113628-422d50b`](records/20261205-113628-422d50b.md) | 4.166666666 ps | The sweep: 26 points, load code 0 and 1 over thirteen tail currents. |
| [`20261205-113744-422d50b`](records/20261205-113744-422d50b.md) | 2.083333333 ps | The time-step check: the same 26 points at half the step. |

Each record states, per point, the corner, the load code, the tail current
set, the frequency, the sustained differential amplitude, the delivered
loop-tail current of each stage, the first and last crossing used, the
measurement window and the maximum time step. Both were taken on
ngspice-47 against gf180mcuD at open_pdks `f6eeac7` on 2026-12-05.

To append a new record, from `sim/`:

```
python3 -m harness.cli run upstream-typical-point --jobs 2 --num-threads 1 \
    --subset-reason "<why this is one corner>"
python3 -m harness.cli run upstream-typical-point --tmax-scale 0.5 ...   # the time-step check
python3 -m harness.cli compare upstream-typical-point <record> <record>
```

## Result

Frequency is 50 averaged rising zero-crossing periods of `v(clk_0) - v(clk_2)`
-- stage 1's take-off pair, the upstream's measured output -- from the first
crossing after 50 ns. Amplitude is half the peak-to-peak of the same signal
between 50 ns and 100 ns. Tail current *set* is the sweep's value, the
current pushed into the bias mirror; *delivered* is what each stage's tail
device passed, averaged over the window. The last two columns come from the
half-step record.

| Load code | Tail current set | Frequency | Amplitude | Loop tail delivered, stage 1 / stage 2 | At half the step: frequency | Change |
|---|---|---|---|---|---|---|
| 0 | 64 µA | 1.6552 GHz | 0.1495 V | 66.9 / 66.9 µA | 1.6554 GHz | +0.0115 % |
| 0 | 80.63 µA | 1.6139 GHz | 0.2775 V | 83.8 / 83.8 µA | 1.6141 GHz | +0.0103 % |
| 0 | 101.6 µA | 1.5841 GHz | 0.3953 V | 105.0 / 105.0 µA | 1.5843 GHz | +0.0093 % |
| 0 | 128 µA | 1.5662 GHz | 0.5252 V | 131.7 / 131.7 µA | 1.5664 GHz | +0.0081 % |
| 0 | 161.3 µA | 1.5582 GHz | 0.6800 V | 165.2 / 165.2 µA | 1.5583 GHz | +0.0067 % |
| 0 | 203.2 µA | 1.5648 GHz | 0.8677 V | 207.1 / 207.1 µA | 1.5649 GHz | +0.0064 % |
| 0 | 256 µA | 1.6278 GHz | 1.0821 V | 259.6 / 259.6 µA | 1.6280 GHz | +0.0099 % |
| 0 | 322.5 µA | 1.7717 GHz | 1.3094 V | 325.2 / 325.2 µA | 1.7720 GHz | +0.0148 % |
| 0 | 406.4 µA | 1.9631 GHz | 1.5554 V | 406.8 / 406.8 µA | 1.9635 GHz | +0.0202 % |
| 0 | 512 µA | 2.1806 GHz | 1.8236 V | 507.0 / 507.0 µA | 2.1812 GHz | +0.0253 % |
| 0 | 645.1 µA | 2.3132 GHz | 1.9868 V | 584.7 / 584.8 µA | 2.3138 GHz | +0.0251 % |
| 0 | 812.7 µA | 2.3128 GHz | 2.1065 V | 603.8 / 604.0 µA | 2.3134 GHz | +0.0232 % |
| 0 | 1024 µA | 2.3109 GHz | 2.1776 V | 613.2 / 613.3 µA | 2.3114 GHz | +0.0215 % |
| 1 | 64 µA | 1.6066 GHz | 0.1668 V | 66.9 / 66.9 µA | 1.6068 GHz | +0.0106 % |
| 1 | 80.63 µA | 1.5664 GHz | 0.2887 V | 83.8 / 83.8 µA | 1.5666 GHz | +0.0096 % |
| 1 | 101.6 µA | 1.5375 GHz | 0.4052 V | 105.0 / 105.0 µA | 1.5376 GHz | +0.0086 % |
| 1 | 128 µA | 1.5193 GHz | 0.5359 V | 131.7 / 131.7 µA | 1.5194 GHz | +0.0074 % |
| 1 | 161.3 µA | 1.5100 GHz | 0.6930 V | 165.1 / 165.1 µA | 1.5101 GHz | +0.0060 % |
| 1 | 203.2 µA | 1.5173 GHz | 0.8835 V | 207.1 / 207.1 µA | 1.5174 GHz | +0.0060 % |
| 1 | 256 µA | 1.5891 GHz | 1.0990 V | 259.5 / 259.5 µA | 1.5893 GHz | +0.0098 % |
| 1 | 322.5 µA | 1.7383 GHz | 1.3287 V | 325.0 / 325.0 µA | 1.7386 GHz | +0.0145 % |
| 1 | 406.4 µA | 1.9305 GHz | 1.5793 V | 406.5 / 406.5 µA | 1.9309 GHz | +0.0193 % |
| 1 | 512 µA | 2.1461 GHz | 1.8511 V | 505.9 / 505.9 µA | 2.1467 GHz | +0.0241 % |
| 1 | 645.1 µA | 2.2520 GHz | 2.0007 V | 572.0 / 571.9 µA | 2.2525 GHz | +0.0234 % |
| 1 | 812.7 µA | 2.2493 GHz | 2.1203 V | 587.9 / 587.9 µA | 2.2497 GHz | +0.0214 % |
| 1 | 1024 µA | 2.2473 GHz | 2.1911 V | 596.4 / 596.1 µA | 2.2477 GHz | +0.0197 % |

The tail currents are the points of the upstream's octave step
(`.STEP OCT vco_tail_current 4u 1024u 3`) from 64 µA to its last point.

What the sweep shows, at this one corner, in ngspice:

- **Every point oscillates**, with a sustained amplitude recorded.
- **Frequency is not monotonic in tail current.** It falls to a minimum at
  161.3 µA (1.510 GHz at code 1), rises to a maximum at 645.1 µA (2.252 GHz)
  and is flat above that. The upstream's plot shows only the rise.
- **Above about 0.5 mA the tail device runs out of headroom.** At 512 µA set,
  506 µA is delivered; at 645 µA, 572 µA; at 1024 µA, 596 µA. A frequency
  quoted "at 0.8 mA" is a frequency at 588 µA delivered.
- **Code 0 is 1.6 % to 3.2 % faster than code 1 at every current.** With
  every finger on the load resistance is at its lowest.

### Which load code is the upstream's fastest curve

Code 1. The upstream stepped `vco_load_pfet_code` from 1 to 31 and never
reached 0. Each bit of the code holds the gates of the fingers of its weight
at `bit × (VDD − VSS)`, so a set bit turns its fingers *off* and adds
resistance in series with the loop load: the fewer bits set, the less
resistance and the faster the oscillator. Code 1 has only the lightest
finger, 0.22 µm wide, off. It is the lowest code the upstream swept, so it is
the fastest curve of its plot -- though not of the schematic: code 0, which
the upstream did not sweep, is faster still.

### Does code 0 turn every finger on

Yes. Code 0 is `(vco_load_pfet_bit_0 … _4) = (0, 0, 0, 0, 0)`, the five bits
the export computes for it (`load_code_bits(0)`). Each VCVS `E1 … E5` then
holds its finger gates at 0 V against sources at VDD: every finger is on at
full overdrive. The simulation agrees: code 0 is the faster code, as the
lowest load resistance should be. `sim/tests/test_upstream_typical_point.py`
checks the bits against the export and the VCVS cards against the committed
netlist, so a re-pin cannot change either silently.

### The time-step check

With the maximum step halved, at all 26 points, the frequency rises by
between 0.0060 % and 0.0253 %, the amplitude moves by at most 0.031 % and the
delivered currents by at most 0.040 %. `harness.cli compare` prints the
table; the two record ids above are its arguments. The frequency and
amplitude do not depend on the time step at a scale that matters next to
anything else here.

The two absolute crossing times, `clk_t_first` and `clk_t_last`, move by up
to 0.95 % between the records. They are the times of the first and the 51st
crossing after 50 ns, and a crossing that falls a fraction of a period before
50 ns in one run falls after it in the other, so the count starts one period
later. The frequency is a span of 50 periods and does not see this.

## Comparison with the upstream figures

The upstream author reports, for this schematic at tt, 25 °C and 3.3 V in
Xyce, that the fastest load code rises from **about 2.0 GHz near 0.1 mA** of
tail current **to about 2.9 GHz near 0.8 mA**
([`upstream/README.md`](../../upstream/README.md)). Those are the author's
numbers, read from a plot. The two currents are points of the upstream's own
step, 101.6 µA and 812.7 µA.

| Load code 1 | Upstream figure | Xyce, the upstream's own deck as written | Xyce at 25 °C, 1 ps step, 50 crossings timed | ngspice, this bench |
|---|---|---|---|---|
| 101.6 µA (about 0.1 mA) | about 2.0 GHz | 1.8183 GHz | 1.8542 GHz | **1.5375 GHz** |
| 812.7 µA (about 0.8 mA) | about 2.9 GHz | 2.6836 GHz | 2.6815 GHz | **2.2493 GHz** |

**The port does not reproduce the upstream's figures.** ngspice reads 23 %
and 22 % below them. The disagreement is real, it is larger than the "few
percent" the issue expected, and it is not the time step and not the way the
frequency is counted:

- **The upstream's figures are Xyce's, to within the reading of a plot.**
  Xyce 7.10 on the upstream author's own deck, untouched (`.TRAN 100p 50n`,
  the deck's own `FREQ` measure, Xyce's default 27 °C), gives 1.82 and
  2.68 GHz at these two points: 9 % and 7 % under the plot.
- **Xyce's answer does not depend on its time step, and its `FREQ` measure
  counts crossings.** At a 1 ps maximum step Xyce reads 1.850 and 2.683 GHz
  by `FREQ`, and timing the crossings directly with `WHEN` gives 1.854 and
  2.682 GHz.
- **ngspice sits 17 % and 16 % below Xyce on the same netlist**, with the
  amplitude 14 % and 22 % lower.

The cause is in the ten switched PMOS load fingers, and
[`diagnostics/simulator_gap.py`](diagnostics/simulator_gap.py) shows it in
three steps. It is a diagnostic: it writes no record, and its outputs below
were taken on 2026-12-05 with the commands in its docstring.

**One device at a time** (`devices`). For a `pfet_03v3` at 25 °C, gate at
VSS, source at 3.3 V, drain 0.35 V below the supply:

| Device | ngspice model card | ngspice current | Xyce current |
|---|---|---|---|
| W = 0.22 µm, L = 0.70 µm, nf = 1 | `pfet_03v3.1` | 8.52 µA | 8.53 µA |
| 16 of that device in parallel (`m` = 16) | `pfet_03v3.1` | 136.40 µA | 136.42 µA |
| W = 0.44 µm, L = 0.70 µm, nf = 2 | `pfet_03v3.1` | 17.05 µA | 14.22 µA |
| W = 0.44 µm, L = 0.70 µm, nf = 1 | `pfet_03v3.1` | 14.21 µA | 14.22 µA |
| W = 0.88 µm, L = 0.70 µm, nf = 4 | `pfet_03v3.5` | 31.43 µA | 26.75 µA |
| W = 0.88 µm, L = 0.70 µm, nf = 1 | `pfet_03v3.5` | 26.75 µA | 26.75 µA |
| W = 1.76 µm, L = 0.70 µm, nf = 8 | `pfet_03v3.9` | 26.85 µA | 53.88 µA |
| W = 1.76 µm, L = 0.70 µm, nf = 1 | `pfet_03v3.9` | 53.88 µA | 53.88 µA |
| W = 3.52 µm, L = 0.70 µm, nf = 16 | `pfet_03v3.9` | 53.70 µA | 110.05 µA |
| W = 3.52 µm, L = 0.70 µm, nf = 1 | `pfet_03v3.9` | 110.04 µA | 110.05 µA |
| NMOS: W = 6 µm, L = 0.28 µm, nf = 2 | `nfet_03v3.8` | 365.8 µA | 369.7 µA |
| NMOS: W = 50 µm, L = 1.00 µm, nf = 6 | `nfet_03v3.13` | 258.9 µA | 259.7 µA |

The two simulators agree to 0.02 % on every single-finger PMOS and to 1.1 %
on the NMOS devices, which are the whole rest of the ring. On the multi-finger
PMOS they part: by a fifth on the two- and four-finger devices, ngspice the
higher, and by a factor of two on the eight- and sixteen-finger ones, ngspice
the lower. ngspice bins a device by its total width -- 3.52 µm lands in
`pfet_03v3.9`, the card for 1.2 to 10 µm -- and then, as BSIM4 defines `nf`,
evaluates each 0.22 µm finger with that card's width-dependent terms. Xyce
gives a multi-finger device the same current as the single-finger device of
the same total width, as though `nf` did not enter the current at all. The
exported netlist draws every switched finger that way: `nf` = 1, 2, 4, 8 and
16, 0.22 µm per finger, in series with the loop load resistors.

**In the oscillator** (`fingers`). The exported netlist in ngspice, and the
same netlist with its ten fingers redrawn as single-finger devices of the
same total width and junction geometry -- the only difference the `nf` on
those ten devices:

| Load code 1 | ngspice, as exported | ngspice, fingers as nf = 1 | Xyce, crossings timed |
|---|---|---|---|
| 101.6 µA | 1.5375 GHz | 1.8523 GHz | 1.8542 GHz |
| 256 µA | 1.5891 GHz | 1.8774 GHz | — |
| 812.7 µA | 2.2493 GHz | 2.6819 GHz | 2.6815 GHz |

Redrawn, ngspice reads Xyce's frequency to within 0.11 %. The whole of the
gap between the two simulators is how each reads a multi-finger `pfet_03v3`.

**Neither reading is confirmed.** Sixteen 0.22 µm fingers drawn as sixteen
single-finger devices in parallel conduct 136 µA where Xyce's sixteen-finger
device conducts 110 µA and ngspice's 54 µA, so neither multi-finger reading
is what the narrowest model card gives a finger of that width. Which matches
silicon is a question for the PDK's owners, not something this repository
can settle with two simulators and one model file. Until it is settled, a
frequency claim for this circuit depends on which simulator made it, by
about a sixth.

## Why the window opens at 50 ns

The upstream counted cycles from 20 ns. At 64 uA that is inside the
start-up: the diagnostic's `startup` part gives the amplitude of the
differential output in each 10 ns of the run.

| Load code, tail current | Amplitude per 10 ns, from 0 ns | Frequency from 20 ns | From 50 ns |
|---|---|---|---|
| 0, 64 µA | 0, 0, 0.0002, 0.074, then 0.1495 V | 1.7719 GHz | 1.6552 GHz |
| 1, 64 µA | 0, 0, 0.026, then 0.1668 V | 1.6900 GHz | 1.6066 GHz |
| 0, 101.6 µA | 0.400, then 0.3953 V | 1.5841 GHz | 1.5841 GHz |
| 1, 101.6 µA | 0.410, then 0.4052 V | 1.5375 GHz | 1.5375 GHz |

At 64 µA the envelope is still growing at 20 ns and reaches its final
amplitude between 30 and 50 ns, so a frequency averaged from 20 ns includes
cycles of the growing oscillation.
From 80.6 µA up, the frequency from 20 ns equals the frequency from 50 ns.
The bench therefore measures every point from 50 ns, and at every point
above 64 µA its frequency is also the upstream's-window frequency. The
comparison above is at 101.6 µA and 812.7 µA, where the two windows agree.

Whether the ring starts without the kick, and how long it takes at every
corner, is issue #10.

## What is in the bench

[`testbench/tb.json`](testbench/tb.json) names the exported netlist as its
`dut`; [`testbench/tb_vco_core_pfet_fingers.spice`](testbench/tb_vco_core_pfet_fingers.spice)
only supplies and instantiates it. Everything in the fragment below the
supply is the upstream testbench's own, rebuilt on the exported ring's node
names: the two diode-connected mirrors that turn two current sources into the
ring's tail biases, the 5 µA start-up kick at 1 ns, and four 1 GΩ resistors
to ground. The bench differs from the upstream testbench in nothing but the
simulator. The bias current is swept as `tail_current`, not under the DUT's
own `vco_tail_current`: the DUT declares that name at the top level and
sizes no device with it, and a swept name the DUT also assigns would
silently not sweep. The harness refuses such a sweep when the manifest
loads.

## Diagnostics

[`diagnostics/simulator_gap.py`](diagnostics/simulator_gap.py) has four
parts, each printed to standard output and none writing a record:

| Part | Needs | Shows |
|---|---|---|
| `devices` | ngspice, the PDK; Xyce for its column | One device at a time in both simulators. |
| `fingers` | ngspice, the PDK | The oscillator as exported, and with its fingers as single-finger devices. |
| `xyce` | Xyce | The upstream author's own deck in Xyce, as written and with a fine step. |
| `startup` | ngspice, the PDK | Amplitude per 10 ns, and the frequency from 20 ns and from 50 ns. |
