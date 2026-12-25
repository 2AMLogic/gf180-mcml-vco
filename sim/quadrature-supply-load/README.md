# quadrature-supply-load

The spacing of the four output edges (issue #63): the quadrature error between the two differential pairs and the 180° error within each pair, on the supply-load schematic netlist (`clk_0`/`clk_2` and `clk_1`/`clk_3`) and on the joined extracted netlist (`clk_0_p`/`clk_0_n` and `clk_1_p`/`clk_1_n`, [`quadrature-joined`](../quadrature-joined/testbench/tb.json)).

**These are characterization figures. No bound exists on phase error, and none of this is a pass of row 6 of the [spec](../../spec/target-spec.md)** ([DR-007](../../spec/decision-records/DR-007-outputs.md): a bound nobody derives is not set).

## How it is measured

- **Circuit, window and step**: those of the two maximum-frequency benches. 10 periods from the first crossing after 20 ns, window 20 ns to 40 ns, maximum time step 2.403846153 ps.
- **Current**: 2580.318 µA of tail current set at both points. It is the current of the worst corner's top frequency; the typical point takes the same value so the two differ in PVT only.
- **Edges**: mean of the 11 rising crossings that bound the 10 periods. Differential edges cross 0 V. Single-ended edges cross their pair's common level, the window average of (v(p) + v(n))/2.
- **Signs**: B − A is pair B's differential rising edge minus pair A's. Positive means B follows A, so here B reads nearer **+90°**. Quadrature error is that angle minus +90°. In-pair error is (n edge − p edge) minus 180°. Picoseconds are degrees / 360 × the period.
- A point without sustained oscillation reads -999 in every phase figure: no figure.
- **Stress**: every run, mismatch samples included, carries the whole-transient device-stress block; each record holds the per-device result.
- **Self-test**: [`reference-four-phase`](../reference-four-phase/testbench/tb.json), an ideal source with offsets of +2.65° between the differential edges and +2.1° / −1.6° within the pairs, in both orders of the two pairs, recovered within 0.01° by the same code.

## Reading the results

- **The schematic is symmetric**, so its errors are zero to within the measurement's resolution: under 0.002°, no larger than what halving the step moves them.
- **The joined layout is not.** Its errors are a few degrees: up to 2.7° (3.9 ps) in quadrature and 8.9° (12.8 ps) within pair A, both at the worst corner. The amplitudes of the two pairs differ too. These are layout figures only: no device mismatch is included in them.
- **The single-ended outputs are very sensitive to loading**: 5 fF on `clk_0` moves pair A's in-pair error by tens of degrees. The take-off loads are 40 kΩ. No output load is defined for this block, and none is applied here.
- **The seeded mismatch run has not been taken** (issue #63, still open for it). The bench [`quadrature-mismatch-supply-load`](../quadrature-mismatch-supply-load/testbench/tb.json) is committed (seeds 1 to 100), but on 2026-12-25 the batch fleet refused every submit for capacity (`batch_no_capacity` on the shared vCPU budget, or `batch_concurrency_cap`), both from about 08:57 to 11:16 UTC and from 14:12 to 16:48 UTC, so **no mismatch mean or spread is reported here**. The summary script reports each recorded PVT point separately and names any sample that is missing, does not sustain oscillation or does not pass its checks. A sample that fails a check stays in the mean and spread; only one without a phase figure is left out.
- **When taken, mismatch** will cover the NMOS devices only (ring and bias mirrors, global variation off). `ppolyf_u_1k` has no local mismatch term in the pinned PDK, so **load-resistor mismatch is not modeled** and the spread is not the whole spread. It will be a schematic figure: it does not include the layout's offset above.

The tables below are printed by [`diagnostics/phase_summary.py`](diagnostics/phase_summary.py) from the committed records.

## Errors at the manifest's time step

| Netlist | Point | B - A (deg) | Quadrature error, deg (ps) | In-pair error A, deg (ps) | In-pair error B, deg (ps) | Amplitude A / B (V) | Frequency (GHz) | Record |
|---|---|---|---|---|---|---|---|---|
| schematic | typical: tt, typical R, 25 C, 3.30 V | +90.000 | -0.000 (-0.000) | -0.000 (-0.000) | -0.001 (-0.001) | 2.018 / 2.018 | 3.5927 | `20261225-085550-d5360f2` |
| schematic | worst corner: ss, max R, -40 C, 2.97 V | +90.000 | +0.000 (+0.000) | -0.000 (-0.000) | +0.001 (+0.001) | 2.015 / 2.015 | 2.5670 | `20261225-085554-d5360f2` |
| joined, extracted | typical: tt, typical R, 25 C, 3.30 V | +92.517 | +2.517 (+2.577) | +7.841 (+8.029) | +4.231 (+4.332) | 0.983 / 0.809 | 2.7128 | `20261225-085559-d5360f2` |
| joined, extracted | worst corner: ss, max R, -40 C, 2.97 V | +92.713 | +2.713 (+3.908) | +8.869 (+12.776) | +4.730 (+6.813) | 1.034 / 0.848 | 1.9283 | `20261225-085605-d5360f2` |

## Effect of halving the time step (halved minus full)

| Netlist | Point | Quadrature error, deg (ps) | In-pair error A, deg (ps) | In-pair error B, deg (ps) | Record at the halved step |
|---|---|---|---|---|---|
| schematic | typical: tt, typical R, 25 C, 3.30 V | +0.001 (+0.000) | -0.001 (-0.001) | -0.002 (-0.001) | `20261225-085613-d5360f2` |
| schematic | worst corner: ss, max R, -40 C, 2.97 V | -0.000 (-0.000) | -0.000 (-0.000) | -0.001 (-0.001) | `20261225-085622-d5360f2` |
| joined, extracted | typical: tt, typical R, 25 C, 3.30 V | +0.000 (+0.000) | +0.001 (+0.000) | +0.001 (+0.001) | `20261225-085630-d5360f2` |
| joined, extracted | worst corner: ss, max R, -40 C, 2.97 V | -0.001 (-0.002) | -0.001 (-0.002) | +0.003 (+0.004) | `20261225-085644-d5360f2` |

## Negative control: 5 fF added to clk_0 (schematic)

| Point | Figure | Unmodified, deg | With 5 fF, deg | Moved by, deg | Halving the step moved the unmodified value by, deg |
|---|---|---|---|---|---|
| typical: tt, typical R, 25 C, 3.30 V | quad_err | -0.0003 | -10.7714 | -10.7711 | +0.0005 |
| typical: tt, typical R, 25 C, 3.30 V | in_a_err | -0.0002 | -43.5202 | -43.5200 | -0.0008 |
| typical: tt, typical R, 25 C, 3.30 V | in_b_err | -0.0010 | -0.2359 | -0.2349 | -0.0015 |
| worst corner: ss, max R, -40 C, 2.97 V | quad_err | +0.0002 | -12.2307 | -12.2309 | -0.0001 |
| worst corner: ss, max R, -40 C, 2.97 V | in_a_err | -0.0004 | -51.8647 | -51.8643 | -0.0001 |
| worst corner: ss, max R, -40 C, 2.97 V | in_b_err | +0.0013 | -0.1854 | -0.1866 | -0.0007 |

## Seeded NMOS local mismatch (schematic)

No record yet.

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
