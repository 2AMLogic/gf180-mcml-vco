# quadrature-supply-load

The spacing of the four output edges (issue #63): the quadrature error between the two differential pairs and the 180° error within each pair, on the supply-load schematic netlist (`clk_0`/`clk_2` and `clk_1`/`clk_3`) and on the joined extracted netlist (`clk_0_p`/`clk_0_n` and `clk_1_p`/`clk_1_n`, [`quadrature-joined`](../quadrature-joined/testbench/tb.json)).

**These are characterization figures. No bound exists on phase error, and none of this is a pass of row 6 of the [spec](../../spec/target-spec.md)** ([DR-007](../../spec/decision-records/DR-007-outputs.md): a bound nobody derives is not set).

## How it is measured

- **Circuit, window and step** match the two maximum-frequency benches. The historical records used 20–40 ns. New runs use 20–48 ns with the same 2.403846153 ps maximum time step. Phase still uses the first ten periods after 20 ns.
- **Current**: 2580.318 µA of tail current set at both points. It is the current at the joined layout's lowest sampled top frequency. The typical point takes the same value so the two differ in PVT only.
- **Edges**: mean of the 11 rising crossings that bound the 10 periods. Differential edges cross 0 V. Single-ended edges cross their pair's common level, the window average of (v(p) + v(n))/2.
- **Signs**: B − A is pair B's differential rising edge minus pair A's. Positive means B follows A, so here B reads nearer **+90°**. Quadrature error is that angle minus +90°. In-pair error is (n edge − p edge) minus 180°. Picoseconds are degrees / 360 × the period.
- `phase_valid` requires both pairs to sustain and all 11 crossings of each of the six signals to lie in the window. The first and last differential crossings of pair A set the period for the angle and time calculations. Otherwise the deck returns -999 for each phase figure and the summary shows a dash.
- **Stress**: every run, mismatch samples included, carries the whole-transient device-stress block; each record holds the per-device result.
- **Self-test**: [`reference-four-phase`](../reference-four-phase/testbench/tb.json), an ideal source with offsets of +2.65° between the differential edges and +2.1° / −1.6° within the pairs, in both orders of the two pairs, recovered within 0.01° by the same code.

## Reading the results

- **The schematic is symmetric**, so its errors are zero to within the measurement's resolution: under 0.002°, no larger than what halving the step moves them.
- **The joined layout has phase errors.** Of the two sampled PVT points, the larger errors occur at the worst sampled top-frequency corner, reaching 2.7° (3.9 ps) in quadrature and 8.9° (12.8 ps) within pair A. The amplitudes of the two pairs differ too. These are layout figures only: no device mismatch is included in them.
- **The single-ended outputs are very sensitive to loading**: 5 fF on `clk_0` moves pair A's in-pair error by tens of degrees. The take-off loads are 40 kΩ. No output load is defined for this block, and none is applied here.
- **NMOS local mismatch moves the edges by a few degrees** (the seeded run: seeds 1 to 100 at the typical point on the schematic, tables below). At the manifest's time step the quadrature error has mean +0.11° and standard deviation 1.92° (1.48 ps) over the 100 samples, the in-pair error +0.12° and 2.31° (1.79 ps) in pair A, and +0.09° and 2.31° (1.79 ps) in pair B. The samples reach -4.07° to +4.61° in quadrature and -6.22° to +5.81° within the pairs. Halving the time step moves no sample's error by more than 0.01°. For scale, the joined layout's quadrature offset above (+2.5° to +2.7°) is inside the samples' range, and its in-pair offset in pair A (+7.8° to +8.9°) is beyond it.
- **All 100 samples sustain the oscillation and pass the stress check**, at both time steps. The summary script reports each recorded PVT point separately and names any sample that is missing, does not sustain oscillation or does not pass its checks; none is. A sample that fails a check stays in the mean and spread; only one without a phase figure is left out.
- **The mismatch covers the NMOS devices only** (ring and bias mirrors, global variation off). `ppolyf_u_1k` has no local mismatch term in the pinned PDK, so **resistor mismatch is not modeled** and the spread is not the whole spread. It is a schematic figure: it does not include the layout's offset above.

The tables below are printed by [`diagnostics/phase_summary.py`](diagnostics/phase_summary.py) from the committed records.

## Errors at the manifest's time step

| Netlist | Point | B - A (deg) | Quadrature error, deg (ps) | In-pair error A, deg (ps) | In-pair error B, deg (ps) | Amplitude A / B (V) | Frequency (GHz) | Record |
|---|---|---|---|---|---|---|---|---|
| schematic | typical: tt, typical R, 25 C, 3.30 V | +90.000 | -0.000 (-0.000) | -0.000 (-0.000) | -0.001 (-0.001) | 2.018 / 2.018 | 3.5927 | `20261225-085550-d5360f2` |
| schematic | worst sampled top-frequency corner: ss, max R, -40 C, 2.97 V | +90.000 | +0.000 (+0.000) | -0.000 (-0.000) | +0.001 (+0.001) | 2.015 / 2.015 | 2.5670 | `20261225-085554-d5360f2` |
| joined, extracted | typical: tt, typical R, 25 C, 3.30 V | +92.517 | +2.517 (+2.577) | +7.841 (+8.029) | +4.231 (+4.332) | 0.983 / 0.809 | 2.7128 | `20261225-085559-d5360f2` |
| joined, extracted | worst sampled top-frequency corner: ss, max R, -40 C, 2.97 V | +92.713 | +2.713 (+3.908) | +8.869 (+12.776) | +4.730 (+6.813) | 1.034 / 0.848 | 1.9283 | `20261225-085605-d5360f2` |

## Effect of halving the time step (halved minus full)

| Netlist | Point | Quadrature error, deg (ps) | In-pair error A, deg (ps) | In-pair error B, deg (ps) | Record at the halved step |
|---|---|---|---|---|---|
| schematic | typical: tt, typical R, 25 C, 3.30 V | +0.001 (+0.000) | -0.001 (-0.001) | -0.002 (-0.001) | `20261225-085613-d5360f2` |
| schematic | worst sampled top-frequency corner: ss, max R, -40 C, 2.97 V | -0.000 (-0.000) | -0.000 (-0.000) | -0.001 (-0.001) | `20261225-085622-d5360f2` |
| joined, extracted | typical: tt, typical R, 25 C, 3.30 V | +0.000 (+0.000) | +0.001 (+0.000) | +0.001 (+0.001) | `20261225-085630-d5360f2` |
| joined, extracted | worst sampled top-frequency corner: ss, max R, -40 C, 2.97 V | -0.001 (-0.002) | -0.001 (-0.002) | +0.003 (+0.004) | `20261225-085644-d5360f2` |

## Negative control: 5 fF added to clk_0 (schematic)

| Point | Figure | Unmodified, deg | With 5 fF, deg | Moved by, deg | Halving the step moved the unmodified value by, deg |
|---|---|---|---|---|---|
| typical: tt, typical R, 25 C, 3.30 V | quad_err | -0.0003 | -10.7714 | -10.7711 | +0.0005 |
| typical: tt, typical R, 25 C, 3.30 V | in_a_err | -0.0002 | -43.5202 | -43.5200 | -0.0008 |
| typical: tt, typical R, 25 C, 3.30 V | in_b_err | -0.0010 | -0.2359 | -0.2349 | -0.0015 |
| worst sampled top-frequency corner: ss, max R, -40 C, 2.97 V | quad_err | +0.0002 | -12.2307 | -12.2309 | -0.0001 |
| worst sampled top-frequency corner: ss, max R, -40 C, 2.97 V | in_a_err | -0.0004 | -51.8647 | -51.8643 | -0.0001 |
| worst sampled top-frequency corner: ss, max R, -40 C, 2.97 V | in_b_err | +0.0013 | -0.1854 | -0.1866 | -0.0007 |

## Seeded NMOS local mismatch (schematic)

The bench [`quadrature-mismatch-supply-load`](../quadrature-mismatch-supply-load/testbench/tb.json) is this bench's circuit with the PDK's local mismatch switched on, one ngspice run per seed, seeds 1 to 100 (`.option seed=N`). One PVT point: tt, typical resistors, 25 C, 3.30 V, tail current set 2580.318 uA, schematic netlist. Two records, one at the manifest's time step and one at half of it; the tables are printed by the summary script.

### PVT point `tt_25c_3.30v`

| Time step | Samples requested | Measured | Not measured | Without a phase figure | Verdict not PASS (stress check) | Record |
|---|---|---|---|---|---|---|
| full | 100 | 100 | 0 | 0 | 0 | `20261225-231346-fe4b393` |
| halved | 100 | 100 | 0 | 0 | 0 | `20261225-211206-fe4b393` |

| Figure | Unit | Samples | Mean | Standard deviation | Minimum | Maximum | Mean at halved step | Standard deviation at halved step | Largest per-seed change on halving |
|---|---|---|---|---|---|---|---|---|---|
| quad_err | deg | 100 | +0.106 | 1.920 | -4.067 | +4.610 | +0.106 | 1.920 | 0.0084 |
| quad_err | ps | 100 | +0.081 | 1.483 | -3.129 | +3.528 | +0.081 | 1.483 | 0.0062 |
| in_a_err | deg | 100 | +0.124 | 2.313 | -5.003 | +5.811 | +0.124 | 2.313 | 0.0096 |
| in_a_err | ps | 100 | +0.096 | 1.787 | -3.862 | +4.500 | +0.095 | 1.787 | 0.0071 |
| in_b_err | deg | 100 | +0.090 | 2.312 | -6.221 | +5.025 | +0.089 | 2.313 | 0.0077 |
| in_b_err | ps | 100 | +0.070 | 1.788 | -4.761 | +3.897 | +0.070 | 1.788 | 0.0058 |

Largest stress figure over the samples (V; ires in A), with the seed that printed it:

| Device model and figure | Full step | Halved step |
|---|---|---|
| `nfet_03v3_vdb` | 2.78527 (seed 42) | 2.7851 (seed 42) |
| `nfet_03v3_vdb_fwd` | -0.0785324 (seed 74) | -0.0785004 (seed 74) |
| `nfet_03v3_vds` | 2.69437 (seed 42) | 2.69472 (seed 42) |
| `nfet_03v3_vgd` | 1.97155 (seed 42) | 1.97133 (seed 42) |
| `nfet_03v3_vgs` | 2.09386 (seed 5) | 2.09404 (seed 5) |
| `ppolyf_u_1k_ires` | 0.000677729 (seed 28) | 0.000677724 (seed 28) |
| `ppolyf_u_1k_vres` | 2.91291 (seed 28) | 2.91289 (seed 28) |
| `ppolyf_u_1k_vsub` | 3.3 (seed 100) | 3.3 (seed 100) |

Seeds: 1 to 100; 100 carry a phase figure at both steps.

**Resistor mismatch is not modeled.** The mismatch covers the NMOS devices only, ring and bias mirrors, with global variation off: `ppolyf_u_1k` has no local mismatch term in the pinned PDK, so the spread is not the whole spread.

Stress: every sample carries the whole-transient device-stress block, and each record holds the per-device result and every sample's verdict: 100 PASS in each record. The largest figures over the samples are below the ratings in the records: 3.63 V for the `nfet_03v3` voltages and the `ppolyf_u_1k` voltages, the 0 V limit for `Vdb_fwd`, and 1 mA for `|Ires|` at the resistors' 1 um width.

## Reproducing

From `sim/`:

```
python3 -m harness.cli point reference-four-phase tt 25 3.3
for bench in quadrature-supply-load quadrature-joined; do
    python3 -m harness.cli point $bench tt 25 3.3
    python3 -m harness.cli point $bench ss_res_max -40 2.97
done                                   # and again with --tmax-scale 0.5
python3 -m harness.cli point quadrature-mismatch-supply-load tt 25 3.3 --backend batch \
    --wait-for-capacity 600 --batch-workers 2 --evidence-form compact   # and with --tmax-scale 0.5
python3 quadrature-supply-load/diagnostics/phase_summary.py
```
