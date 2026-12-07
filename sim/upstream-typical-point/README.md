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
| [`20261205-120106-a62e0e9`](records/20261205-120106-a62e0e9.md) | 4.166666666 ps | The sweep: 26 points, load code 0 and 1 over thirteen tail currents. |
| [`20261205-120255-a62e0e9`](records/20261205-120255-a62e0e9.md) | 2.083333333 ps | The time-step check: the same 26 points at half the step. |

Each record states, per point, the corner, the load code, the tail current
set, the frequency, the sustained differential amplitude, the delivered
loop-tail current of each stage, the first and last crossing used, the
measurement window and the maximum time step, and the worst terminal-pair
voltage of each of the 46 devices over the whole transient. Both were taken
on 2026-12-05 on ngspice-47 against gf180mcuD at open_pdks `f6eeac7`, with
the commands below, which send the grid to the batch fleet; a record does not
yet say which backend produced it.

Two earlier records stand superseded by these and are kept, as evidence is:
[`20261205-113628-422d50b`](records/20261205-113628-422d50b.md) and
[`20261205-113744-422d50b`](records/20261205-113744-422d50b.md). Their
fragment drew the upstream's start-up kick between stage 1's internal tail
nodes instead of across stage 2's outputs, and because that misplaced kick
left the 64 µA points still growing at 20 ns they measured from 50 ns; they
carry no stress check either. `harness.cli compare` finds their frequency
within 0.0001 % of the current records' at every one of the 26 points: the
kick decides how the ring starts, not how it runs.

To append a new record, from `sim/`:

```
python3 -m harness.cli run upstream-typical-point --backend batch --wait-for-capacity 600 \
    --subset-reason "<why this is one corner>"
python3 -m harness.cli run upstream-typical-point --backend batch --wait-for-capacity 600 \
    --tmax-scale 0.5 --supersedes <half-step record> --subset-reason "<why>"
python3 -m harness.cli compare upstream-typical-point <record> <record>
```

## Result

Frequency is 50 averaged rising zero-crossing periods of `v(clk_0) - v(clk_2)`
-- stage 1's take-off pair, the upstream's measured output -- from the first
crossing after 20 ns. Amplitude is half the peak-to-peak of the same signal
between 20 ns and 60 ns. Tail current *set* is the sweep's value, the
current pushed into the bias mirror; *delivered* is what each stage's tail
device passed, averaged over the window. The stress columns are the worst
over all 46 devices of the whole transient. The last two columns come from
the half-step record.

| Load code | Tail current set | Frequency | Amplitude | Loop tail delivered, stage 1 / stage 2 | Worst of all devices: \|Vds\| / \|Vgs\| / \|Vgd\| / \|Vdb\| | Largest forward Vdb | Largest \|Vres\| / \|Ires\| | At half the step: frequency | Change |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 µA | 1.6552 GHz | 0.1495 V | 66.9 / 66.9 µA | 2.124 / 3.300 / 3.248 / 3.234 V | −0.052 V | 0.216 V / 45 µA | 1.6554 GHz | +0.0114 % |
| 0 | 80.63 µA | 1.6139 GHz | 0.2775 V | 83.8 / 83.8 µA | 2.081 / 3.300 / 3.251 / 3.260 V | −0.049 V | 0.325 V / 63 µA | 1.6141 GHz | +0.0103 % |
| 0 | 101.6 µA | 1.5841 GHz | 0.3953 V | 105.0 / 105.0 µA | 2.027 / 3.300 / 3.248 / 3.272 V | −0.052 V | 0.445 V / 83 µA | 1.5843 GHz | +0.0093 % |
| 0 | 128 µA | 1.5662 GHz | 0.5252 V | 131.7 / 131.7 µA | 1.961 / 3.300 / 3.239 / 3.278 V | −0.061 V | 0.588 V / 107 µA | 1.5664 GHz | +0.0081 % |
| 0 | 161.3 µA | 1.5582 GHz | 0.6800 V | 165.2 / 165.2 µA | 1.879 / 3.300 / 3.227 / 3.280 V | −0.073 V | 0.761 V / 137 µA | 1.5583 GHz | +0.0067 % |
| 0 | 203.2 µA | 1.5648 GHz | 0.8677 V | 207.1 / 207.1 µA | 1.777 / 3.300 / 3.209 / 3.280 V | −0.091 V | 0.971 V / 174 µA | 1.5649 GHz | +0.0064 % |
| 0 | 256 µA | 1.6278 GHz | 1.0821 V | 259.6 / 259.6 µA | 1.882 / 3.300 / 3.180 / 3.273 V | −0.120 V | 1.219 V / 213 µA | 1.6280 GHz | +0.0099 % |
| 0 | 322.5 µA | 1.7717 GHz | 1.3094 V | 325.2 / 325.2 µA | 2.112 / 3.300 / 3.127 / 3.254 V | −0.173 V | 1.492 V / 255 µA | 1.7720 GHz | +0.0148 % |
| 0 | 406.4 µA | 1.9631 GHz | 1.5554 V | 406.8 / 406.8 µA | 2.391 / 3.300 / 3.043 / 3.217 V | −0.257 V | 1.801 V / 303 µA | 1.9635 GHz | +0.0202 % |
| 0 | 512 µA | 2.1806 GHz | 1.8236 V | 507.0 / 507.0 µA | 2.718 / 3.300 / 2.918 / 3.158 V | −0.339 V | 2.146 V / 359 µA | 2.1812 GHz | +0.0253 % |
| 0 | 645.1 µA | 2.3132 GHz | 1.9868 V | 584.8 / 584.8 µA | 2.922 / 3.300 / 2.807 / 3.122 V | −0.166 V | 2.313 V / 393 µA | 2.3138 GHz | +0.0251 % |
| 0 | 812.7 µA | 2.3128 GHz | 2.1065 V | 603.9 / 603.9 µA | 2.978 / 3.300 / 2.783 / 3.121 V | −0.121 V | 2.429 V / 406 µA | 2.3134 GHz | +0.0232 % |
| 0 | 1024 µA | 2.3109 GHz | 2.1776 V | 613.2 / 613.4 µA | 3.009 / 3.300 / 2.771 / 3.122 V | −0.095 V | 2.502 V / 414 µA | 2.3114 GHz | +0.0215 % |
| 1 | 64 µA | 1.6066 GHz | 0.1668 V | 66.9 / 66.9 µA | 2.122 / 3.300 / 3.247 / 3.242 V | −0.053 V | 0.226 V / 46 µA | 1.6068 GHz | +0.0106 % |
| 1 | 80.63 µA | 1.5664 GHz | 0.2887 V | 83.8 / 83.8 µA | 2.079 / 3.300 / 3.249 / 3.265 V | −0.051 V | 0.333 V / 64 µA | 1.5666 GHz | +0.0096 % |
| 1 | 101.6 µA | 1.5375 GHz | 0.4052 V | 105.0 / 105.0 µA | 2.024 / 3.300 / 3.245 / 3.276 V | −0.055 V | 0.453 V / 83 µA | 1.5376 GHz | +0.0086 % |
| 1 | 128 µA | 1.5193 GHz | 0.5359 V | 131.7 / 131.7 µA | 1.957 / 3.300 / 3.236 / 3.281 V | −0.064 V | 0.596 V / 107 µA | 1.5194 GHz | +0.0074 % |
| 1 | 161.3 µA | 1.5100 GHz | 0.6930 V | 165.1 / 165.1 µA | 1.874 / 3.300 / 3.223 / 3.284 V | −0.077 V | 0.772 V / 138 µA | 1.5101 GHz | +0.0060 % |
| 1 | 203.2 µA | 1.5173 GHz | 0.8835 V | 207.1 / 207.1 µA | 1.770 / 3.300 / 3.204 / 3.284 V | −0.096 V | 0.985 V / 174 µA | 1.5174 GHz | +0.0060 % |
| 1 | 256 µA | 1.5891 GHz | 1.0990 V | 259.5 / 259.5 µA | 1.907 / 3.300 / 3.170 / 3.277 V | −0.130 V | 1.232 V / 212 µA | 1.5893 GHz | +0.0098 % |
| 1 | 322.5 µA | 1.7383 GHz | 1.3287 V | 325.0 / 325.0 µA | 2.145 / 3.300 / 3.111 / 3.258 V | −0.189 V | 1.507 V / 254 µA | 1.7386 GHz | +0.0146 % |
| 1 | 406.4 µA | 1.9305 GHz | 1.5793 V | 406.5 / 406.5 µA | 2.435 / 3.300 / 3.019 / 3.223 V | −0.281 V | 1.819 V / 302 µA | 1.9309 GHz | +0.0193 % |
| 1 | 512 µA | 2.1461 GHz | 1.8511 V | 505.9 / 505.9 µA | 2.773 / 3.300 / 2.880 / 3.167 V | −0.298 V | 2.161 V / 356 µA | 2.1467 GHz | +0.0241 % |
| 1 | 645.1 µA | 2.2520 GHz | 2.0007 V | 572.0 / 572.0 µA | 2.951 / 3.300 / 2.777 / 3.138 V | −0.156 V | 2.308 V / 384 µA | 2.2525 GHz | +0.0234 % |
| 1 | 812.7 µA | 2.2493 GHz | 2.1203 V | 588.0 / 587.9 µA | 3.001 / 3.300 / 2.755 / 3.137 V | −0.115 V | 2.424 V / 396 µA | 2.2497 GHz | +0.0214 % |
| 1 | 1024 µA | 2.2473 GHz | 2.1911 V | 596.4 / 596.1 µA | 3.031 / 3.300 / 2.743 / 3.138 V | −0.091 V | 2.497 V / 404 µA | 2.2477 GHz | +0.0197 % |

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
- **Every device stays inside its PDK ratings at every point.** Over the
  whole transient, start-up and kick included, the worst of the 46 devices
  reaches \|Vds\| 3.031 V, \|Vgs\| 3.300 V (a switched PMOS finger that is
  on: gate at VSS, source at VDD), \|Vgd\| 3.251 V and \|Vdb\| 3.284 V,
  against the 3.63 V rating. No drain-bulk junction is forward-biased. The
  largest voltage across a poly resistor is 2.502 V and the largest current
  through one 414 µA at W = 1 µm, against 1 mA.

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
between 0.0060 % and 0.0253 %, the amplitude moves by at most 0.031 %, the
delivered currents by at most 0.012 % and the crossing times by at most
0.024 %. `harness.cli compare` prints the table; the two record ids above are
its arguments. The frequency and amplitude do not depend on the time step at
a scale that matters next to anything else here.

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

## The measurement window

The upstream counted cycles from 20 ns; this bench measures from 20 ns too
and to 60 ns instead of 50 ns, so that the 50 averaged cycles of the
slowest point, 1.510 GHz, fit. The diagnostic's `startup` part gives the
amplitude of the differential output in each 10 ns of the run at the lowest
tail currents of the sweep:

| Load code, tail current | Amplitude per 10 ns, from 0 ns | Frequency from 10 ns | From 20 ns |
|---|---|---|---|
| 0, 64 µA | 0.1495 V throughout | 1.6552 GHz | 1.6552 GHz |
| 1, 64 µA | 0.1668 V throughout | 1.6066 GHz | 1.6066 GHz |
| 0, 80.6 µA | 0.279, then 0.2775 V | 1.6139 GHz | 1.6139 GHz |
| 1, 80.6 µA | 0.290, then 0.2887 V | 1.5664 GHz | 1.5664 GHz |
| 0, 101.6 µA | 0.400, then 0.3953 V | 1.5841 GHz | 1.5841 GHz |
| 1, 101.6 µA | 0.410, then 0.4052 V | 1.5375 GHz | 1.5375 GHz |

With the upstream's kick the envelope is at its final amplitude within the
first 10 ns at every current, and the frequency averaged from 10 ns equals
the frequency from 20 ns. The upstream's window start is after start-up
everywhere in the sweep, so this bench's frequencies are also the upstream's
window's.

Whether the ring starts without the kick, and how long it takes at every
corner, is issue #10.

## What is in the bench

[`testbench/tb.json`](testbench/tb.json) names the exported netlist as its
`dut`, and after it [`design/netlist/vco_bias_mirrors.spice`](../../design/README.md#the-bias-mirrors),
the upstream testbench's two bias mirrors as one shared block;
[`testbench/tb_vco_core_pfet_fingers.spice`](testbench/tb_vco_core_pfet_fingers.spice)
supplies and instantiates both. Everything in the fragment below the supply
is the upstream testbench's own, on the exported ring's node names: the two
diode-connected mirrors that turn two current sources into the ring's tail
biases (`XB`, fed `tail_current`), the 5 µA start-up kick at 1 ns across
stage 2's differential outputs, and four 1 GΩ resistors to ground. The bench
differs from the upstream testbench in nothing but the simulator, and a test
pins each of those elements to the upstream's own netlist, the mirrors'
device cards to the raw export itself. The bias current is swept as
`tail_current`, not under the DUT's own `vco_tail_current`: the DUT declares
that name at the top level and sizes no device with it, and a swept name the
DUT also assigns would silently not sweep. The harness refuses such a sweep
when the manifest loads.

The manifest's `stress` block names the fingered netlist's device table
([`design/netlist/vco_core_pfet_fingers.devices.json`](../../design/netlist/vco_core_pfet_fingers.devices.json)),
which [`device-stress-pfet-fingers`](../device-stress-pfet-fingers/testbench/tb.json)
names too: the 44 devices of the ring and the two bias mirrors, each checked
against its PDK ratings over the whole transient, as every simulation in this
repository is (DR-008).

## Diagnostics

[`diagnostics/simulator_gap.py`](diagnostics/simulator_gap.py) has four
parts, each printed to standard output and none writing a record:

| Part | Needs | Shows |
|---|---|---|
| `devices` | ngspice, the PDK; Xyce for its column | One device at a time in both simulators. |
| `fingers` | ngspice, the PDK | The oscillator as exported, and with its fingers as single-finger devices. |
| `xyce` | Xyce | The upstream author's own deck in Xyce, as written and with a fine step. |
| `startup` | ngspice, the PDK | Amplitude per 10 ns, and the frequency from 10 ns and from 20 ns. |
