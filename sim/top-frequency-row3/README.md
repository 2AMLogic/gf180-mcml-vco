# Extracted row 3 operating points

The [corner table](corners.csv) gives one selectable operating point for each of the 135 combinations in DR-003. Its two log columns identify the raw simulator output on the same DUT and setting. The [setting list](settings.txt) uses the exact point IDs accepted by the harness. [Drawn layout, GDS, LVS, DRC and extraction](../../layout/row3-core/)

## Result by rail

The extracted ring meets the row 3 target and stretch at all 135 tested corners. The maximum-step repeat and whole-transient stress checks pass at each selected setting. The DR-002 operating supply range remains open pending tuning coverage, tuning slope and stress across the rated range.

| VDD | Qualified / required | Stretch | Lowest finer reading (GHz) | Lower edge after numerical guard (GHz) | Largest accepted step change (kHz) |
|---:|---:|---:|---:|---:|---:|
| 2.97 V | 45 / 45 | 45 / 45 | 2.855030887 | 2.854901887 | 116.814 |
| 3.30 V | 45 / 45 | 45 / 45 | 3.025979789 | 3.025850789 | 124.422 |
| 3.63 V | 45 / 45 | 45 / 45 | 3.177222506 | 3.177093505 | 112.153 |

At each rail the lowest witness is slow MOS with maximum resistors at −40 °C. At 2.97 V, code 0 and 5160.637 µA set, the loop tails delivered 1381.972 and 1386.445 µA. The take-off tails delivered 107.639 and 105.389 µA. The late differential half peak-to-peak was 0.951875 V. The measured pair is 2,855,005,689.384178 Hz and 2,855,030,886.913289 Hz. Even the lower guarded edge is 17.546 MHz above stretch. [Coarser log](corners/20270101-001429-74b9ab3/ss_res_max_-40c_2.97v_tail_current-5160.637u-code0.log) · [Finer log](corners/20270101-002038-ed7cfe9/ss_res_max_-40c_2.97v_tail_current-5160.637u-code0.log)

For 128 corners the 0.78125 / 0.390625 ps pair converged. Seven fast-MOS settings changed by 134.641–161.526 kHz at this first halving. At 0.390625 / 0.1953125 ps the largest change among those seven was 39.182 kHz. The table's `prior_*` fields preserve their rejected comparisons. [0.78125 ps record](records/20270101-001429-74b9ab3.md) · [0.390625 ps record](records/20270101-002038-ed7cfe9.md) · [0.1953125 ps record](records/20270101-004318-e1375cf.md)

Across both accepted steps at all settings, the smallest gate/bulk margin was 32.322 mV. The drain/body forward-bias margin was at least 73.776 µV. The smallest source/body forward-bias margin was 0 V on a tied junction. No measured source or drain was forward biased. The minimum resistor terminal/substrate margin was 16.015 mV and the minimum current-density margin was 0.091488 mA/µm. The corner table gives all six MOS voltage margins and all three resistor margins for each point.

## Measurement

The simulator is ngspice-47 with the gf180mcuD models from open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`. Every record freezes its bench, extraction, bias mirrors and device table. The extracted ring has SHA-256 `035712de280cca3a340d74d58cfa7ae5446ffca12a35b0416e12a15fd0ca7081`. The controls drive the five load gates between ground (on) and VDD (off), with bit 0 least significant. Loop set current is the current through the external diode-connected mirror. Take-off set current is one tenth of it. Delivered currents in the table sum the window-averaged channel currents of all 16 loop or two take-off tail fingers in each stage. The external setting and delivered currents can differ substantially.

The ring starts at its DC operating point with a single 5 µA differential kick at 1 ns. Whole-transient stress checks cover 0–41 ns. The counter measures `clk_0 − clk_2` from 16–40 ns, evaluating persistence in the final 34–40 ns. A late run requires at least two contiguous complete cycles above 1 mV half peak-to-peak, with each period within one maximum time step of the last and a cycle-amplitude spread at most 1%. The final rising crossing must be within a period plus one step of 40 ns. The last ten periods of that run (or all if fewer) give frequency. The table records the actual first and last crossings used, the final quarter's half peak-to-peak amplitude and delivered currents from 16–40 ns. [DR-004](../../spec/decision-records/DR-004-top-oscillation-frequency.md)

The reducer reads the full numeric output, requires persistence and all 788 rating checks at both steps, and compares the finer frequency against **2,579,414,062.5 Hz**. Stretch is **2,837,355,468.75 Hz**. Halving the step must change the reading by less than 129,000 Hz. For comparison with either threshold, the table reserves ±(129,000 Hz + the larger measured reference bias of the pair + 0.05 Hz for reference print precision). This is a numerical guard for the simulated readings. It does not quantify manufacturing or extraction-model uncertainty. Each qualified point establishes a lower bound on that corner's attainable maximum.

| Maximum step | Ideal 2,578,125,000 Hz reference | Absolute bias |
|---:|---:|---:|
| [0.78125 ps](../reference-late-counter/records/20261231-235334-50f463b.md) | 2,578,124,999.7 Hz | 0.3 Hz |
| [0.390625 ps](../reference-late-counter/records/20261231-235333-50f463b.md) | 2,578,125,000.0 Hz | 0.0 Hz at recorded precision |
| [0.1953125 ps](../reference-late-counter/records/20270101-000914-50f463b.md) | 2,578,125,000.0 Hz | 0.0 Hz at recorded precision |

Each [raw record](records/) cites the GF180MCU Design Manual and Electrical Parameters Specification. For each of the 94 MOS devices, including both bias diodes, it records six peak absolute terminal voltages and both signed peak junction forward biases. All 12 poly resistors have a peak end-to-end drop, peak of either terminal relative to substrate and peak current against HRES.11's 1 mA/µm of drawn width. The CSV shows the smallest margin across all devices and both transients for each quantity. The absolute voltage limit is 3.63 V. Signed junction margins are relative to 0 V forward bias with the harness's 1 µV solver tolerance. A tied junction has zero physical headroom. [DR-008](../../spec/decision-records/DR-008-device-stress.md)

## Setting selection

The [revision 2 survey](../top-frequency-rev2/) motivated separate resistive feeds for the PMOS sources and wells, revised transistor and load sizing, and shorter PMOS-bank wiring. A 3.125 ps screen of the resulting layout identified settings for refinement. At `sf_res_min`, 125 °C and 2.97 V, the initial code 8 at 5160.637 µA set produced only 0.469 mV late amplitude. In the ten-setting follow-up, nine settings failed persistence, all ten passed the measured stress limits, and code 12 at the same current sustained 3.282582 GHz at that step. The pair in the corner table qualifies the selected setting. [Ten-setting record and raw evidence](records/20270101-001322-50f463b.md)

## Replay

From the repository root, run the following with the pinned toolchain. The time limit is wall time per point. Each run creates its own append-only bundle and prints `wrote .../records/<record-id>.md`. Pass the new IDs to the reducer: `--dut` takes the three DUT runs and `--reference` the three reference runs. It exits nonzero if any of the 135 corners is not qualified, including lost persistence or a pair that misses convergence. A fresh run may need a different refinement list from `refine-ff.txt`; the reducer names those corners.

```sh
bench=sim/top-frequency-row3
record_of() {  # run one command, echo its output, keep the record ID it wrote
    local out
    out=$("$@") || true  # a failing run still writes a record; the reducer judges it
    printf '%s\n' "$out" >&2
    printf '%s\n' "$out" | sed -n 's|^wrote .*/records/\(.*\)\.md$|\1|p'
}
dut=() reference=()
dut+=("$(record_of python3 -m sim.harness.cli run "$bench" --point-list "$bench/settings.txt" --tmax-scale 0.25 --jobs 6 --num-threads 1)")
dut+=("$(record_of python3 -m sim.harness.cli run "$bench" --point-list "$bench/settings.txt" --tmax-scale 0.125 --jobs 7 --num-threads 1 --timeout-s 900)")
dut+=("$(record_of python3 -m sim.harness.cli run "$bench" --point-list "$bench/refine-ff.txt" --tmax-scale 0.0625 --jobs 3 --num-threads 1 --timeout-s 900 \
    --subset-reason "Refine fast-MOS settings whose 0.78125/0.390625 ps readings differ by at least 129 kHz.")")
python3 -m sim.harness.cli point "$bench" sf_res_min 125 2.97 --jobs 6 --num-threads 1
for scale in 0.25 0.125 0.0625; do
    reference+=("$(record_of python3 -m sim.harness.cli point sim/reference-late-counter tt 25 3.30 --tmax-scale "$scale" --num-threads 1)")
done
python3 "$bench/qualify.py" --dut "${dut[@]}" --reference "${reference[@]}" > replay-corners.csv
```

`python3 "$bench/qualify.py" --check` is separate: it rebuilds the published table from the archived records and verifies `corners.csv`. Both modes tie every log to the maximum time step in its record. The harness now echoes each executed transient into the simulator output (`harness_tran: tran ...`), and the reducer requires that line to equal the record's. The published logs predate the echo, so the reducer instead requires their exact archived bytes, listed in [published-logs.sha256](published-logs.sha256). That list shows the logs are unchanged since publication; it cannot by itself show which step produced them.
