# startup-no-kick

The start-up of the MCML VCO core without the upstream testbench's kick
(issue #10), at every corner of the matrix. The upstream testbench starts the
ring with a 5 µA, 80 ps current pulse at 1 ns. A bench that always kicks
cannot tell a ring that starts on its own from one that latches, or from one
that rings down to rest. This bench removes the kick and starts the ring two
ways: from a supply ramp whose only disturbance is a small deliberate
asymmetry, and from each of the four latched initial conditions of the two
stages.

Everything here is schematic level: the exported netlist with the switched
PMOS load fingers
([`design/netlist/vco_core_pfet_fingers.spice`](../../design/netlist/vco_core_pfet_fingers.spice)),
no layout parasitics, and not a spec result.

## The bench

[`testbench/tb_startup_no_kick.spice`](testbench/tb_startup_no_kick.spice) is
the [`upstream-typical-point`](../upstream-typical-point/README.md) fragment
with its kick taken out and three things in its place:

- **The supply ramps.** One PWL source from 0 to the supply over 10 ns. The
  two bias mirrors are fed by current sources as before, so the tail current
  is programmed from `t = 0`.
- **The asymmetry.** `G3` draws 1 µA × `v(vdd)/vdd_nom` out of stage 1's
  `out_p`: zero at 0 V and 0.9, 1.0 or 1.1 µA once the supply settles at
  2.97, 3.30 or 3.63 V, respectively. At nominal supply this gives about 4 mV
  across the 4 kΩ loop load, the order of the input offset of a 6 µm × 0.28 µm
  pair, and 1.6 % of the lowest tail current swept. With
  the kick gone it is the only thing that decides which way the ring leaves
  the symmetry of the ramp.
- **The initial conditions.** An `.ic` line holds the four loop nodes at the
  swept `ic_s1_p`, `ic_s1_n`, `ic_s2_p` and `ic_s2_n` in the operating point
  and lets go at the first time point.

The sweep `start` axis has five levels:

| Level | Supply | Loop nodes at `t = 0` |
|---|---|---|
| `ramp` | ramps, 0 to `vdd_val` over 10 ns | 0, which is where the ramp starts anyway |
| `latched_pp` | `vdd_val` from `t = 0` | stage 1: `out_p` = `vdd_val`, `out_n` = 0; stage 2 the same |
| `latched_nn` | `vdd_val` from `t = 0` | stage 1: `out_p` = 0, `out_n` = `vdd_val`; stage 2 the same |
| `latched_pn` | `vdd_val` from `t = 0` | stage 1 as `pp`, stage 2 as `nn` |
| `latched_np` | `vdd_val` from `t = 0` | stage 1 as `nn`, stage 2 as `pp` |

The four latched levels are the four latched initial conditions of the two
stages; the asymmetry breaks their symmetry, so all four are run. They are
crossed with load codes 0 (every finger on), 16 (the heaviest finger off) and
30 (only the lightest finger on), and with tail currents 64 µA, the lowest
point of the upstream's octave step, 128 µA, the schematic's default, and
1024 µA, its highest, at all fifteen transistor × resistor corners, three
temperatures and three supplies: 6075 points, 405 to a corner's record.

**Historical records below.** The original counter required at least 21
rising zero crossings of `v(clk_0) - v(clk_2)` (stage 1's take-off pair)
and at least 1 mV differential half peak-to-peak over the whole 60–100 ns
window. It averaged the first 20 periods. Both counters require 21 crossings
in 40 ns, so a steady signal below 500 MHz fails the count. The verdicts
and time-to-90 % readings below use the historical rule.

**Active bench.** The [manifest](testbench/tb.json) enables the
[DR-004 check](../../spec/decision-records/DR-004-top-oscillation-frequency.md).
The final quarter (90–100 ns) must contain at least two contiguous complete
periods ending at the last rising crossing. Each counted period must reach
1 mV differential half peak-to-peak. Every period of the run in that quarter
must be within one maximum time step of the last, with amplitudes spread by
at most 1 % of the largest, and the last crossing must be within the last
period plus one maximum time step of 100 ns. Frequency uses up to 20
periods from this run.
Extend the window if too few cycles fit to decide.

When the check fails, `clk_sustained` reads 0 and `clk_freq`, `clk_t_first`
and `clk_t_last` read −1. The simulation still records `clk_vdiff_amp` over
90–100 ns in new runs and 60–100 ns historically. `clk_dc` averages the
whole 60–100 ns window in both cases.

**Time to 90 %.** `clk_t90` ([`harness/startup.py`](../harness/startup.py)) is
the time after `t = 0` at which `|v(clk_0) - v(clk_2)|` first rises through
90 % of `clk_vdiff_amp` for that run. It reads −1 s where the oscillation
fails the check.

The deck runs to 102.4 ns at a 4.166666666 ps maximum time step, with 2.4 ns
of padding after the window that lets the crossing count succeed at a point
with no oscillation. The `stress` block names the fingered netlist's device
table ([`design/netlist/vco_core_pfet_fingers.devices.json`](../../design/netlist/vco_core_pfet_fingers.devices.json)),
as the device-stress bench does: 46 devices against their PDK ratings over
the whole transient (DR-008).

## The records

One record per transistor × resistor corner, each at −40, 25 and 125 °C and
2.97, 3.30 and 3.63 V, taken on 2026-12-06 on ngspice-47 against gf180mcuD at
open_pdks `f6eeac7`, on the batch fleet; and one more, the `tt` record again
at half the maximum time step (2.083333333 ps), the time-step check.

| Corner | Record | Sustained, of 405 | Not sustained | Wall time (s) |
|---|---|---|---|---|
| `tt` | [`20261206-124048-25192d9`](records/20261206-124048-25192d9.md) | 255 | 150 | 1010.83 |
| `res_min` | [`20261206-125448-25192d9`](records/20261206-125448-25192d9.md) | 240 | 165 | 1257.94 |
| `res_max` | [`20261206-125451-25192d9`](records/20261206-125451-25192d9.md) | 265 | 140 | 1223.82 |
| `ff` | [`20261206-125454-25192d9`](records/20261206-125454-25192d9.md) | 265 | 140 | 1254.34 |
| `ff_res_min` | [`20261206-125457-25192d9`](records/20261206-125457-25192d9.md) | 245 | 160 | 1025.18 |
| `ff_res_max` | [`20261206-125500-25192d9`](records/20261206-125500-25192d9.md) | 270 | 135 | 1228.55 |
| `ss` | [`20261206-125503-25192d9`](records/20261206-125503-25192d9.md) | 260 | 145 | 1226.38 |
| `ss_res_min` | [`20261206-125506-25192d9`](records/20261206-125506-25192d9.md) | 246 | 159 | 1227.98 |
| `ss_res_max` | [`20261206-125509-25192d9`](records/20261206-125509-25192d9.md) | 270 | 135 | 1227.49 |
| `fs` | [`20261206-125512-25192d9`](records/20261206-125512-25192d9.md) | 260 | 145 | 1245.46 |
| `fs_res_min` | [`20261206-125515-25192d9`](records/20261206-125515-25192d9.md) | 250 | 155 | 1228.39 |
| `fs_res_max` | [`20261206-125518-25192d9`](records/20261206-125518-25192d9.md) | 270 | 135 | 1225.39 |
| `sf` | [`20261206-131207-25192d9`](records/20261206-131207-25192d9.md) | 255 | 150 | 1202.73 |
| `sf_res_min` | [`20261206-131521-25192d9`](records/20261206-131521-25192d9.md) | 235 | 170 | 1216.21 |
| `sf_res_max` | [`20261206-131534-25192d9`](records/20261206-131534-25192d9.md) | 260 | 145 | 1199.07 |

Every record carries status **fail**, because every corner has operating
points that do not meet the criterion without the kick (below).
Every one of the 6075 points completed; no point failed for a simulator
reason.

To append a record, from `sim/`:

```
python3 -m harness.cli corner startup-no-kick <corner> --backend batch --wait-for-capacity 600
python3 -m harness.cli corner startup-no-kick <corner> --backend batch --wait-for-capacity 600 --tmax-scale 0.5
python3 -m harness.cli compare startup-no-kick <record> <record>
```

## Result

Of 6075 points, 3846 are sustained and 2229 are not. Counted by operating
point — a corner, a temperature, a supply, a load code and a tail current,
1215 of them:

- **769 meet the criterion from all five starts.**
- **445 meet it from none.** These are 46 points at rest and 399 code-30
  points that swing but are not counted (below). The second group is not
  known to be non-starting.
- **One is marginal:** `ss_res_min`, 25 °C, 3.30 V, code 0, 64 µA sustains
  from `ramp` (`clk_vdiff_amp` = 1.19 mV, `clk_t90` = 4.15 ns) and from none
  of the four latched starts (0.60 mV).

At every point that is not sustained the take-off output (`clk_0 - clk_2`)
either rests or swings with too few crossings to be counted. That is stage 1's separately biased take-off pair; the
bench reads neither stage's loop nodes, so these records do not establish
whether a point latches internally. At the swinging points (code 30) the direct component is at most 3.85 % of the
amplitude. At the 46 at-rest points both quantities are sub-millivolt: the
amplitude is at most 0.2469 mV and the direct component at most 1.0906 mV,
so the direct component can exceed the amplitude there, but both are three
orders of magnitude below the take-off pair's oscillating swing. The largest
direct component in any of the 6,075 rows is 75.75 mV.

### Start or no start, per corner

Sustained points out of 45 (three temperatures × three supplies × five
starts) for each load code and tail current:

| Corner | code 0, 64 µA | code 0, 128 µA | code 0, 1024 µA | code 16, 64 µA | code 16, 128 µA | code 16, 1024 µA | code 30, 64 µA | code 30, 128 µA | code 30, 1024 µA |
|---|---|---|---|---|---|---|---|---|---|
| `tt` | 30 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `res_min` | 15 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `res_max` | 40 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `ff` | 30 | 45 | 45 | 45 | 45 | 45 | 0 | 5 | 5 |
| `ff_res_min` | 15 | 45 | 45 | 40 | 45 | 45 | 0 | 5 | 5 |
| `ff_res_max` | 35 | 45 | 45 | 45 | 45 | 45 | 0 | 5 | 5 |
| `ss` | 35 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `ss_res_min` | 21 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `ss_res_max` | 45 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `fs` | 35 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `fs_res_min` | 25 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `fs_res_max` | 45 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `sf` | 30 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |
| `sf_res_min` | 15 | 45 | 45 | 40 | 45 | 45 | 0 | 0 | 0 |
| `sf_res_max` | 35 | 45 | 45 | 45 | 45 | 45 | 0 | 0 | 0 |

What the sweep shows:

- **Codes 0 and 16 at 128 µA and 1024 µA start from every start at every
  corner, temperature and supply.** All 2700 points are sustained, from the
  ramp with only the supply-scaled asymmetry and from each of the four latched
  initial conditions.
- **Code 0 at 64 µA does not sustain at the hot corner of the matrix.** At
  every corner except `ss_res_max` and `fs_res_max` there are temperatures and
  supplies where the ring rings during the ramp and then decays to rest, and
  the latched starts decay the same way. It fails first at 125 °C, then at
  25 °C where the resistors are low (`res_min`, `ff_res_min`, `sf_res_min`:
  only −40 °C sustains), and never at `ss_res_max` or `fs_res_max`. Code 16
  at 64 µA fails only at `ff_res_min` and `sf_res_min`, 125 °C, 3.63 V.
- **Code 30 is not classified.** At 399 of its 405 operating points the
  output swings, with 0.26 V to 3.03 V of amplitude, but does not cross 21
  times in 40 ns. A waveform probed at one point while the bench was built
  showed an envelope rising and falling with a period near 14 ns; the records
  hold neither the envelope's shape nor its period, so this is not carried
  to the other points. A steady signal below 500 MHz gives the same verdict:
  at `tt`, 25 °C, 3.30 V, 128 µA the
  [coarse-code sweep](../coarse-code-continuity/records/20261207-010914-d87033f.md#L1499),
  which kicks the ring and counts with a lower floor, records 291.9365 MHz at
  0.685 V. That reading does not establish persistence. At the 399 points the loop-tail
  devices deliver 26.5 µA to 88.2 µA (up to 87.2 µA on stage 1 and 88.2 µA on
  stage 2) of the 64 µA to 1024 µA set: with only the
  lightest finger in series with the loop load the outputs sit low and the
  tail has no headroom for the programmed current. The six counted points are `ff`, `ff_res_min` and
  `ff_res_max` at −40 °C and 3.63 V, at 128 µA and 1024 µA.
- **How the ring is started does not change the verdict.** At 1214 of
  the 1215 operating points the five starts agree. The one exception is the
  marginal `ss_res_min` point above.

### Time to reach 90 % of the settled amplitude

`clk_t90` in ns, minimum to maximum over the three temperatures and three
supplies, for the ramp starts; `—` where no point is sustained.

| Corner | code 0, 64 µA | code 0, 128 µA | code 0, 1024 µA | code 16, 64 µA | code 16, 128 µA | code 16, 1024 µA | code 30, 128 µA | code 30, 1024 µA |
|---|---|---|---|---|---|---|---|---|
| `tt` | 3.91–5.01 | 4.32–5.14 | 8.64–9.12 | 4.52–5.39 | 4.66–5.66 | 8.39–9.29 | — | — |
| `res_min` | 3.95–4.67 | 4.26–5.12 | 8.58–9.14 | 3.96–5.37 | 4.64–5.63 | 8.39–9.58 | — | — |
| `res_max` | 4.06–5.03 | 4.36–5.17 | 8.51–9.11 | 4.54–5.40 | 4.68–5.68 | 8.40–9.12 | — | — |
| `ff` | 3.42–4.38 | 3.76–4.49 | 8.48–8.99 | 3.90–4.69 | 4.08–5.57 | 8.30–9.02 | 9.32 | 9.57 |
| `ff_res_min` | 3.48–4.11 | 3.68–4.47 | 8.39–9.16 | 3.66–4.67 | 4.06–5.57 | 8.29–9.06 | 9.30 | 9.57 |
| `ff_res_max` | 3.71–4.40 | 4.20–5.00 | 8.44–8.93 | 3.95–4.71 | 4.10–5.58 | 8.33–9.00 | 9.34 | 9.56 |
| `ss` | 4.43–5.33 | 4.90–5.86 | 8.78–9.35 | 5.12–6.15 | 5.27–6.46 | 8.79–9.32 | — | — |
| `ss_res_min` | 4.15–5.27 | 4.88–5.84 | 8.75–9.37 | 4.66–6.13 | 5.25–6.44 | 8.80–9.85 | — | — |
| `ss_res_max` | 4.26–5.70 | 4.92–5.88 | 8.74–9.24 | 5.14–6.17 | 5.29–6.49 | 8.72–9.26 | — | — |
| `fs` | 4.11–4.96 | 4.54–5.46 | 8.33–9.03 | 4.75–5.72 | 4.90–5.92 | 7.98–9.33 | — | — |
| `fs_res_min` | 4.01–4.92 | 4.50–5.45 | 8.23–9.06 | 4.30–5.70 | 4.89–5.90 | 8.28–9.46 | — | — |
| `fs_res_max` | 3.97–5.32 | 4.56–5.48 | 8.25–8.89 | 4.78–5.73 | 4.92–5.93 | 7.96–9.31 | — | — |
| `sf` | 3.73–4.78 | 4.45–5.30 | 8.73–9.17 | 4.30–5.08 | 4.45–6.10 | 8.74–9.32 | — | — |
| `sf_res_min` | 4.02–4.72 | 4.11–5.28 | 8.83–9.47 | 4.03–5.05 | 4.41–6.09 | 8.74–9.48 | — | — |
| `sf_res_max` | 4.11–4.82 | 4.48–5.33 | 8.63–9.17 | 4.32–5.11 | 5.03–6.10 | 8.72–9.30 | — | — |

From the ramp, over all 770 sustained ramp points (the 769 operating points
that sustain from all five starts plus the marginal `ss_res_min` ramp point),
the ring reaches 90 % of its settled amplitude 3.42 ns to 9.85 ns after the
ramp begins — before the supply is up. It oscillates while the supply is still
rising, at a larger amplitude than it settles to, because the load fingers are
resistive at a low `VSG`; `clk_t90` is that first arrival. From a latched
initial condition it reaches 90 % in 0 ns to 2.43 ns: letting go of the latch
is itself a full-swing event.

The time-step check below leaves every verdict where it is.

### Operating points that do not meet the criterion

**At rest.** The output rings during the ramp and decays to below 0.25 mV
with a direct component below 1.1 mV; every start ends the same way.

| Corner | Code | Tail | Not sustained at | Sustained at |
|---|---|---|---|---|
| `tt`, `ff`, `sf` | 0 | 64 µA | 125 °C, all three supplies | −40 °C and 25 °C |
| `ff_res_max`, `ss`, `fs`, `sf_res_max` | 0 | 64 µA | 125 °C at 3.30 V and 3.63 V | −40 °C, 25 °C, and 125 °C at 2.97 V |
| `res_max` | 0 | 64 µA | 125 °C at 3.63 V | the other eight |
| `ss_res_min` | 0 | 64 µA | 125 °C, all three supplies; 25 °C at 3.30 V from the four latched starts and at 3.63 V from all five | −40 °C; 25 °C at 2.97 V, and at 3.30 V from `ramp` only |
| `fs_res_min` | 0 | 64 µA | 125 °C, all three supplies; 25 °C at 3.63 V | −40 °C, 25 °C at 2.97 V and 3.30 V |
| `res_min`, `ff_res_min`, `sf_res_min` | 0 | 64 µA | 25 °C and 125 °C, all three supplies | −40 °C only |
| `ss_res_max`, `fs_res_max` | 0 | 64 µA | none | all nine |
| `ff_res_min`, `sf_res_min` | 16 | 64 µA | 125 °C at 3.63 V | the other eight |

**Swinging but not counted.** Code 30 at every corner, temperature and supply and at all
three tail currents, except at `ff`, `ff_res_min` and `ff_res_max` at −40 °C
and 3.63 V with 128 µA and 1024 µA. The records hold each point's amplitude,
direct component and delivered tail current.

### The kick does not change these verdicts

A diagnostic, not a record: [`diagnostics/kick_control.py`](diagnostics/kick_control.py)
runs points of this bench the way the upstream testbench starts them, with a
DC supply from `t = 0` and the 5 µA, 80 ps kick at 1 ns, and reads the same
measurements. At twelve operating points that do not meet the criterion
without the kick, spread over every kind above, they do not meet it with the
kick either; the control that meets it without the kick meets it with it.

| Corner | Temperature | Supply | Code | Tail | With the kick: sustained | Amplitude | This bench, without it |
|---|---|---|---|---|---|---|---|
| `tt` | 125 °C | 3.30 V | 0 | 64 µA | 0 | 0.03 nV | 0 of 5 |
| `res_min` | 25 °C | 3.30 V | 0 | 64 µA | 0 | 0.03 nV | 0 of 5 |
| `ss_res_min` | 25 °C | 3.30 V | 0 | 64 µA | 0 | 0.55 mV | 1 of 5 |
| `ss_res_min` | 125 °C | 2.97 V | 0 | 64 µA | 0 | 0.09 nV | 0 of 5 |
| `res_max` | 125 °C | 3.63 V | 0 | 64 µA | 0 | 17 µV | 0 of 5 |
| `ff_res_min` | 25 °C | 3.30 V | 0 | 64 µA | 0 | 0.03 nV | 0 of 5 |
| `sf_res_min` | 25 °C | 3.30 V | 0 | 64 µA | 0 | 0.03 nV | 0 of 5 |
| `ff_res_min` | 125 °C | 3.63 V | 16 | 64 µA | 0 | 0.55 nV | 0 of 5 |
| `tt` | 25 °C | 3.30 V | 30 | 128 µA | 0 | 0.68 V | 0 of 5 |
| `tt` | −40 °C | 3.30 V | 30 | 64 µA | 0 | 0.53 V | 0 of 5 |
| `ss` | 25 °C | 3.30 V | 30 | 1024 µA | 0 | 1.95 V | 0 of 5 |
| `ss_res_max` | −40 °C | 3.63 V | 30 | 1024 µA | 0 | 2.98 V | 0 of 5 |
| `ff` | −40 °C | 3.63 V | 30 | 128 µA | **1** | 0.90 V | 5 of 5 |

None of the twelve is a point where the kick alone changes the verdict. The
code-30 rows are subject to the same 500 MHz floor with the kick as without,
so they do not show that those points fail to oscillate.

### Device stress in this bench

Every point carries the whole-transient check of the 46 devices (DR-008).

- **From the ramp, codes 0 and 16 pass every rating check at 737 of 810
  points**, with two small classes of excursions on the remaining 73. At
  3.63 V, the take-off pair's drains and the take-off load resistors rise
  above the supply during start-up at 18 of the 810 points: code 16 at 128 µA
  at 16 points and at 1024 µA at 2, the worst 3.6384 V, 8.4 mV over the
  3.63 V rating. At −40 °C across all three supplies (22 points at 2.97 V, 17
  at 3.30 V, 16 at 3.63 V; 31 at code 0 and 24 at code 16, at 128 µA and
  1024 µA), the take-off pair's tail node (`xm8`) dips below ground by
  1.02 µV to 525.9 µV (0.53 mV, worst at `ss_res_min`, −40 °C, 2.97 V,
  code 16, 1024 µA; `xm5` also reaches 1.05 µV to 1.70 µV at 6 of those 55
  points), which the forward-bias check flags above its 1 µV tolerance.
- **Code 30 overshoots further.** Every one of the 135 code 30 ramp points at
  3.63 V puts the take-off outputs 1.4 mV to 9.0 mV over the rating, and at
  121 of the 405 code 30 ramp points (across all three supplies, worst at
  `ss_res_min`, −40 °C, 3.30 V, 1024 µA) the tail nodes dip below ground by
  4.2 µV to 2.08 mV (`xm5` up to 2.08 mV, `xm8` up to 0.63 mV).
- **The latched starts are harsher than any real start-up, and it shows.** A
  stage released from opposite rails moves its outputs at several times
  their natural slew. Every one of the 4860 latched points forward-biases
  some drain-bulk junction, by up to 124 mV, and every latched point at
  3.63 V goes over the voltage rating, by up to 121 mV (3.7506 V at
  `ss_res_max`). These rows are marked FAIL on their stress checks. That is
  the price of imposing opposite rails at `t = 0`, not a
  property of the oscillator in operation: the ramp start of the same
  operating point is the in-operation evidence, where codes 0 and 16 pass
  every rating check at 737 of 810 points and otherwise see only the
  ≤ 8.4 mV 3.63 V overshoot (18 points) and ≤ 0.53 mV −40 °C tail dip (55
  points) above.

### The time-step check

[`20261206-125951-25192d9`](records/20261206-125951-25192d9.md) is the `tt`
record again with the maximum time step halved to 2.083333333 ps. Over its
405 points, `harness.cli compare` finds no change in `clk_sustained`: no
point starts at one step and not at the other. Where the oscillation is
sustained the frequency moves by at most 0.037 % and the amplitude by at
most 0.034 %. The time to 90 % moves by at most 0.46 ps from the ramp. From
a latched start it moves by up to 218 ps on a time of 0 ns to 1 ns: when a
forced latch lets go is the less repeatable part of the measurement, which
is one more reason to read start-up time from the ramp.

## What this says about the kick

On this schematic, in ngspice, the upstream's start-up kick is not what makes
the oscillator start where the criterion can see it. Wherever a point meets
the criterion it does so from a supply ramp with the supply-scaled asymmetry as the only disturbance,
and from each of the four latched initial conditions of the two stages, at
every one of the 1215 operating points but the marginal `ss_res_min` one
(which meets it from the ramp alone).
These are statements about the take-off output. Whether a point that is not
sustained there holds its loop nodes apart is not measured.

The 46 at-rest points do not start: all are at 64 µA, mostly at the hot end of
the matrix. [DR-012](../../spec/decision-records/DR-012-start-up-row-owed.md#comparison-with-the-tuning-sweep)
identifies three at provisional lock-range endpoints in the kicked sweep.
The 399 code-30 points are open. Classifying them needs a window
long enough for the rates the coarse-code sweep records, and a check that the
last cycles persist.
