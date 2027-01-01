# Extracted row 5 tuning-slope samples

**Row 5 qualification stays open at all three rails.** One of the 45 DR-003 combinations is sampled at each rail: typical MOS, typical resistors, 25 °C. The other 44 per rail are not measured. At the sampled combination every oscillating load code has a rated lock interval at each rail. Nothing here is a result for another corner. [DR-006](../../spec/decision-records/DR-006-tuning-slope.md) · [Drawn layout, GDS, LVS, DRC and extraction](../../layout/row3-core/)

The [code table](codes.csv) holds one row for each of the 135 × 32 combination codes, 4224 of them `not measured`. The [interval table](intervals.csv) gives each lock interval for #121. The [sample table](samples.csv) gives every recorded setting with its stress margins for #123.

## Result by rail

Extracted netlist, typical MOS, typical resistors, 25 °C. Counts are load codes.

| VDD | Combinations measured / required | Rated interval | Oscillating, no rated interval | No observed oscillation | Unresolved | Not measured |
|---:|---:|---:|---:|---:|---:|---:|
| 2.97 V | 1 / 45 | 31 (codes 0–30) | 0 | 1 (code 31) | 0 | 1408 |
| 3.30 V | 1 / 45 | 31 (codes 0–30) | 0 | 1 (code 31) | 0 | 1408 |
| 3.63 V | 1 / 45 | 31 (codes 0–30) | 0 | 1 (code 31) | 0 | 1408 |

| VDD | Deciding samples that qualify | Intervals (rising / falling) | Largest accepted step change (kHz) | Smallest late half peak-to-peak (mV) | Smallest voltage margin, codes 0–29 | Smallest voltage margin, code 30 |
|---:|---:|---:|---:|---:|---:|---:|
| 2.97 V | 392 | 58 (18 / 40) | 74.531 | 68.009 | 660.189 mV | 657.322 mV |
| 3.30 V | 378 | 56 (20 / 36) | 81.340 | 55.194 | 331.329 mV | 328.150 mV |
| 3.63 V | 364 | 58 (21 / 37) | 87.409 | 37.364 | 1.609 mV | 0.668 µV |

The voltage margin is the smallest headroom to the 3.63 V rating over the eight absolute terminal-pair quantities and both transients of a qualifying sample. At 3.63 V the supply equals the rating. Code 30's qualifying samples there clear the gate-to-bulk and resistor-to-substrate ratings by as little as 1.190 µV and 0.668 µV (2048 µA set). Those are passes of the recorded check with no practical headroom. Row 7 is judged in #123.

Across the three rails, 1,134 settings qualify. The 172 retained intervals each contain at least three samples. Their 731 adjacent differences clear the guard with matching signs at both steps. The narrowest span is 2.109 MHz at 2.97 V, code 16, 2048–3250.997 µA set.

The following are the lowest and highest readings on the retained intervals at each rail. Whether the intervals join into one range is row 4's question (#121).

| VDD | Lowest (GHz), code 30 | Loop set (µA) | Highest (GHz), code 0 | Loop set (µA) |
|---:|---:|---:|---:|---:|
| 2.97 V | 0.300869 | 101.5937 | 3.688978 | 645.0796 |
| 3.30 V | 0.339146 | 161.2699 | 3.835919 | 5160.637 |
| 3.63 V | 0.362868 | 161.2699 | 4.006589 | 5160.637 |

### What changed with finer current spacing

The original three-per-octave survey gave 214 candidate intervals. Its endpoints sometimes hid a reversal. The current [interval table](intervals.csv) replaces that list for #121. All earlier raw measurements remain in place.

The refinements add 45 intermediate settings at both steps, with the same extraction, temperature, process and resistor corners as the survey.

- The [short-window list](refine-tt-25c.txt) and [code 30 list](../tuning-slope-row5-long/refine-tt-25c.txt) cover the twelve original two-sample spans and ten other suspect stretches at turns.
- The [additional list](refine-flat-tt-25c.txt) probes 21 places where the magnitude of the frequency change dips below both neighboring changes of the same sign. It also probes the adjacent stretch for codes 22 and 27 at 2.97 V, where two shallow changes occur together.

Of the 45 inserted settings, 18 reveal a resolved reversal at both steps, five leave at least one adjacent difference unresolved and 22 keep the same resolved sign on both sides. The additional list alone finds eight reversals at 2.97 V across codes 22–27, which appeared to fall throughout the original survey.

The [code table](codes.csv) brackets 45, 41 and 41 sign changes at 2.97, 3.30 and 3.63 V respectively. Another 7, 8 and 2 differences are unresolved. The [decision rules](#how-an-interval-is-decided) keep the uncertain stretches out of the reported intervals.

For example, on the extracted ring at 2.97 V, typical MOS and resistors, 25 °C, code 21, the original endpoints suggested a rise. The intermediate setting reveals a peak at both steps over 16–40 ns.

| Loop set current (µA) | Frequency at 0.78125 ps (MHz) | Frequency at 0.390625 ps (MHz) |
|---:|---:|---:|
| 1024 | 2442.544773 | 2442.565368 |
| 1149.401 | 2451.860540 | 2451.881203 |
| 1290.159 | 2445.531871 | 2445.551561 |

The finer-step changes are +9.316 MHz and −6.330 MHz. The entire 1024–1290.159 µA bracket is outside the rated intervals. At 3.30 V on the same extraction and corner, code 19 illustrates a different failure. Inserting 4597.605 µA between 4096 and 5160.637 µA gives −120.464 and −219.754 kHz at the finer step. Neither clears the 258.001 kHz guard. Neither join contributes to a lock interval.

### Code 30 and code 31

Code 30 runs between 0.29 and 0.60 GHz. Three periods below 0.5 GHz do not fit in the final quarter of the 16–40 ns window. All its settings use the 16–80 ns window. The table shows the retained intervals in order of increasing loop set current.

| VDD | Falling | Rising | Falling |
|---:|---|---|---|
| 2.97 V | 50.79683–101.5937 µA, 0.465368 to 0.300869 GHz, 4 samples | 161.2699–256 µA, 0.320446 to 0.415661 GHz, 3 samples | 322.5398–1024 µA, 0.416245 to 0.407648 GHz, 6 samples |
| 3.30 V | 50.79683–101.5937 µA, 0.535258 to 0.373012 GHz, 4 samples | 161.2699–256 µA, 0.339146 to 0.439239 GHz, 3 samples | 406.3747–2048 µA, 0.488830 to 0.477955 GHz, 8 samples |
| 3.63 V | 50.79683–128 µA, 0.598033 to 0.380282 GHz, 5 samples | 161.2699–322.5398 µA, 0.362868 to 0.520893 GHz, 4 samples | 512–2048 µA, 0.559918 to 0.548909 GHz, 7 samples |

At 3.30 V, the 322.5398–362.0387 µA change is only 45.959 kHz at the finer step. At 3.63 V, the screen exceeds the gate-to-bulk and resistor-to-substrate ratings by up to 668.2 µV from 2580.318 to 5160.637 µA.

Code 31 turns every load finger off. Its late half peak-to-peak stays below 1 pV at all 29 set currents of the screen at each rail, and at the step pairs taken at 64, 512 and 5160.637 µA. At 3.63 V its quiescent nodes sit up to 69.6 µV above the rating at every current, with no oscillation. At every rail its drain and source junction readings sit up to 0.26 µV on the forward side of 0 V. The recorded check passes those readings, because [the harness](../harness/stress.py) allows 1 µV for what the solver can resolve on a junction at 0 V. The margin columns of `samples.csv` are taken against 0 V itself, so they show these readings as negative.

### Samples left unresolved at the sampled combination

Eleven screen samples show late amplitude above 1 mV without a settled late run. Each is one screen setting below the first qualifying sample of its code. The onset of oscillation remains uncertain. None lies inside a rated interval. These settings still need a longer window.

| VDD | Code at set current (late half peak-to-peak) |
|---:|---|
| 2.97 V | 10 at 512 µA (12.562 mV); 18 at 406.3747 µA (4.817 mV); 25 at 256 µA (54.488 mV); 30 at 40.31747 µA (7.524 mV) |
| 3.30 V | 12 at 512 µA (26.913 mV); 19 at 406.3747 µA (1.822 mV); 23 at 322.5398 µA (2.379 mV); 29 at 101.5937 µA (50.710 mV) |
| 3.63 V | 13 at 512 µA (5.469 mV); 20 at 406.3747 µA (8.152 mV); 28 at 161.2699 µA (26.232 mV) |

## Why the historical sweep found no interval, and what changed

The [schematic sweep of the upstream design](../coarse-code-continuity/README.md#how-a-corner-is-read) left code 30 without a rated interval at 29 corners, all at 3.63 V. That record stands as written. Four things differ here.

- **Design.** In the upstream schematic the take-off loads tie to the supply, and its outputs reached 3.6367 to 3.6451 V against the 3.63 V rating. The [row 3 ring](../../layout/row3-core/README.md) feeds each stage's wells and take-off loads through a resistor, which holds them below the supply while current flows. At the sampled combination code 30 keeps 18 qualifying samples at 3.63 V, by the microvolt margins above, and exceeds the ratings from 2580.318 µA set upward.
- **Counter.** The historical counter accepted a ring-down. Every reading here uses the late-period rule of [DR-004](../../spec/decision-records/DR-004-top-oscillation-frequency.md) item 4 at `main` `bcb22d59`.
- **Window.** Three periods of the slower code 30 settings do not fit the 6 ns final quarter of the 16–40 ns window. In that window 14 of code 30's 15 sustained samples at 3.30 V read below 0.5 GHz and six more showed no settled run. Over 16–80 ns those 21 settings and the added intermediate setting sustain and converge.
- **Sign.** The historical reducer assigned a sign at 129 kHz from one step, where readings moved by up to 1.357 MHz. Here each reading is repeated at half the step and must move by less than 129 kHz, and a difference must clear twice the per-reading guard at both steps.

This is evidence for one combination per rail. The slow and fast combinations, where row 3's witnesses sit at other codes and currents, are not sampled.

## Measurement

The simulator is ngspice-47 with the gf180mcuD models from open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`. The DUT is the row 3 extraction, SHA-256 `035712de280cca3a340d74d58cfa7ae5446ffca12a35b0416e12a15fd0ca7081`, of GDS `6fdf663c6e7e01ff5c34357b836c3aa868a8bb8144ac93a210805a66e2c80e9a` (layout manifest `20270101T000608Z-046ba74`), which implements [`vco_core_pfet_fingers_row3.spice`](../../design/netlist/vco_core_pfet_fingers_row3.spice) (SHA-256 `7b14f1be5110487afdbec309eb777844bf26624faa0c5773cb899984ee74ccf1`). All three are at commit `74b9ab39`. Every record freezes its bench, extraction, bias mirrors and device table. The bench circuit is row 3's: the controls drive the five load gates between ground (on) and VDD (off), bit 0 least significant, and a single 5 µA differential kick at 1 ns starts the ring from its DC operating point.

Loop set current is the current into the external diode-connected mirror, and take-off set current is one tenth of it. The bench grid has 57 set currents, six per octave from 8 µA to 5160.637 µA. The screen takes every second one. The refinements insert intermediate settings at both deciding steps. Delivered current in the tables is the window average summed over the 16 loop or two take-off tail fingers of a stage, then the mean of the two stages. Set and delivered current differ: at code 0 and 5160.637 µA set the loop tails deliver 1622.2, 1872.6 and 2121.9 µA at the three rails.

The counter measures `clk_0 − clk_2` from 16 ns to 40 ns and evaluates persistence from 34 ns, in a 41 ns transient whose stress checks cover 0–41 ns. The long-window bench measures from 16 ns to 80 ns with persistence from 64 ns, in an 81 ns transient. A late run needs at least two contiguous complete periods above 1 mV half peak-to-peak, each period within one maximum time step of the last and the period amplitudes within 1 %. The last ten periods of that run, or all if fewer, give the frequency. The sample table records the first and last crossings used.

The initial runs at each rail screen all 32 codes at 3.125 ps, then repeat settings that sustained inside the ratings at 0.78125 ps and at 0.390625 ps. Code 31 takes three currents at the step pair. Code 30 repeats the survey and deciding measurements on the long bench. The [replay notes](#replay) explain the historical short-window selections. All 788 rating checks of [DR-008](../../spec/decision-records/DR-008-device-stress.md) are read at every step: six terminal-pair voltages and both junction forward biases of 94 MOS devices, and the drop, substrate voltage and current of 12 resistors.

| Window | Maximum step | Ideal 2,578,125,000 Hz reference | Absolute bias |
|---|---:|---:|---:|
| 16–40 ns | [0.78125 ps](../reference-late-counter/records/20261231-235334-50f463b.md) | 2,578,124,999.7 Hz | 0.3 Hz |
| 16–40 ns | [0.390625 ps](../reference-late-counter/records/20261231-235333-50f463b.md) | 2,578,125,000.0 Hz | 0.0 Hz at recorded precision |
| 16–80 ns | [0.78125 ps](../reference-late-counter-long/records/20270101-091956-ef3471f.md) | 2,578,124,999.4 Hz | 0.6 Hz |
| 16–80 ns | [0.390625 ps](../reference-late-counter-long/records/20270101-092000-ef3471f.md) | 2,578,124,999.8 Hz | 0.2 Hz |

The bench reproduces row 3's published readings at the three settings the two share, to the last printed digit at both steps.

## How an interval is decided

- **A sample qualifies** when both steps of its pair show a persistent late run, every rating check passes over both whole transients, the two frequencies differ by less than 129,000 Hz and both are at least the window's lowest frequency. That is three periods to the final quarter and eleven to the window: 0.5 GHz for 16–40 ns and 0.1875 GHz for 16–80 ns. The 3.125 ps screen has no half-step repeat and qualifies nothing.
- **A difference is resolved** when the frequency change between two adjacent qualifying samples exceeds its guard at both steps with the same sign. Each reading reserves 129,000 Hz, the larger reference bias of its pair and 0.05 Hz of print precision, as row 3 does. A difference reserves twice that: 258,000.7 Hz for 16–40 ns and 258,001.3 Hz for 16–80 ns. The sample table gives each difference at both steps beside this guard.
- **Each current uses its longest recorded window.** A retry supersedes only the same PVT, code and current. The earlier rows remain in `samples.csv`. A code can use more than one window, listed in `codes.csv`.
- **A join needs two consecutive eligible samples** with the same window and step pair, at most two bench grid spacings apart. A screen alone, a missing repeat, a failed transient, a stress excursion or an unresolved difference interrupts the run. The reader retains a failed point as a gap and ignores its partial log values.
- **A turn excludes both sides of its bracket.** When the sign changes at a sample, the bracket runs from the preceding current to the following one. An unresolved difference also excludes its immediate neighbors. These cuts apply after inserting any measured midpoints. The screen has its own unconfirmed brackets in `largest_step_sign_change_brackets`.
- **A local flattening can hide two turns.** For three equal survey spacings with the same sign, if the middle change is smaller in magnitude than both neighbors at either step, withhold all three until the spacing is refined.
- **An untested midpoint limits the claim.** Across a gap of two grid spacings, withhold a change no larger than twice the difference guard at either step. Even an equal split could not give two resolved changes at that step. After these cuts, a run of just two samples needs consecutive points of the full six-per-octave grid.
- **An interval** consists of the remaining connected samples with one resolved sign. The sample table keeps the measured `next_sign` and gives the reason for withholding a resolved join in `next_withheld`. Only `intervals.csv` supplies spans to #121.
- **A code** is classed as oscillating when at least one setting sustains at both steps in an adequate window, even if it has no rated interval. It has `no observed oscillation` only when every active reading is quiet. Other measured cases remain unresolved.

The guard is numerical. It does not quantify manufacturing or extraction-model uncertainty, and a turn narrower than the sample spacing between two adjacent samples is not excluded.

## Not measured

- 44 of the 45 process, resistor and temperature combinations at each rail: 132 of 135 PVT points, 4224 of 4320 combination codes.
- The remaining intermediate currents, including unrefined parts of turn brackets. The bracket cuts keep those uncertain portions out of the rated spans.
- Code 30 above 2048 µA set at 3.63 V at a step pair, where the screen shows rating excursions (see below).

## Evidence form for the remaining corners

The raw logs of the sampled combination average 62 kB each, 325 MB for 5,209 DUT logs. At that rate the remaining 132 PVT points need about 14 GB. The remaining corners are recorded in the harness's `compact` evidence form (`--evidence-form compact`, [harness README](../harness/README.md#evidence-forms)): one file per record, `corners/<record-id>/points.txt`, with a block per point.

The form used to refuse this bench. Its reduction keeps, per device model and metric, the largest value and the device that printed it, and refused any group whose devices had different limits: the twelve `ppolyf_u_1k` resistors share a model but carry three current limits, 12, 1.8 and 1 mA, each the HRES.11 rating scaled by the device's own drawn width ([`xm93`, `xm97`](../../layout/row3-core/vco_core_fingered.devices.json)). Such a group now stays out of the map, so each resistor's `ires` line is kept per device; every other stress line is reduced. A point's block holds 18 summary lines, 12 per-device currents and the 41 non-stress measurements, 6.6 kB against 62 kB.

| Record | Points | Outside the ratings | Raw logs | Compact | Per point |
|---|---:|---:|---:|---:|---:|
| 3.63 V screen, [`20270101-090651-3ad5937`](records/20270101-090651-3ad5937.md) | 928 | 33 (codes 30 and 31) | 54.4 MB | 6.10 MB | 6.6 kB |
| 3.30 V deciding, 0.390625 ps, [`20270101-091747-835049c`](records/20270101-091747-835049c.md) | 361 | 0 | 24.7 MB | 2.38 MB | 6.6 kB |

The shared row 3 reader ([`qualify.read_run`](../top-frequency-row3/qualify.py)) now reads either form, and [`test_evidence_form.py`](../tests/test_evidence_form.py) reduces those two records' raw logs to the compact form in memory and checks every point: the same 33 points fail as the record's own table marks FAIL, every other point passes, and every margin column of the sample table is identical. A summary line stands for every device of its group, so the `*_excursions` count of a compact record counts the devices of each failing group rather than the devices over the limit; the verdict and the margins, which the tables decide by, do not change. The three tables below are reproduced from the raw logs, which stay the evidence of record for the sampled combination.

At 11 percent of the raw size, the remaining 132 PVT points are about 1.5 GB of compact files, 12 MB per PVT point, committed as they are measured.

## Replay

From the repository root, with the pinned toolchain. Each run appends its own record and prints `wrote .../records/<record-id>.md`. The original DUT runs used the batch fleet (`c6i.4xlarge`, 16 workers, ngspice 47). A deck took 16 s, 44–59 s and 86–114 s at the three steps. The refinements used local ngspice 47 with the same pinned models and frozen bench inputs.

```sh
bench=sim/tuning-slope-row5 long=sim/tuning-slope-row5-long
fleet="--backend batch --wait-for-capacity 600 --num-threads 1 --batch-workers 16"
for rail in 2.97 3.30 3.63; do
    python3 -m sim.harness.cli run $bench --point-list $bench/screen-tt-25c-${rail}v.txt $fleet \
        --units-per-job 464 --timeout-s 60 --subset-reason "3.125 ps screen"
done
# Use the archived screens or substitute the IDs of the three new runs.
screens="20270101-090646-3ad5937 20270101-090247-3ad5937 20270101-090651-3ad5937"
python3 $bench/intervals.py --place --dut $screens --reference 20261231-235334-50f463b 20261231-235333-50f463b
for rail in 2.97 3.30 3.63; do
    for scale in 0.25 0.125; do
        python3 -m sim.harness.cli run $bench --point-list $bench/deciding-tt-25c-${rail}v.txt --tmax-scale $scale \
            $fleet --units-per-job 176 --timeout-s 900 --subset-reason "deciding step pair"
    done
done
python3 -m sim.harness.cli run $long --point-list $long/screen-tt-25c-code30.txt $fleet --timeout-s 300 \
    --subset-reason "3.125 ps screen, 16-80 ns"
for scale in 0.25 0.125; do
    python3 -m sim.harness.cli run $long --point-list $long/deciding-tt-25c-code30.txt --tmax-scale $scale \
        $fleet --timeout-s 1200 --subset-reason "deciding step pair, 16-80 ns"
    python3 -m sim.harness.cli point sim/reference-late-counter-long tt 25 3.30 --tmax-scale $scale --num-threads 1
done
for scale in 0.25 0.125; do
    for list in $bench/refine-tt-25c.txt $bench/refine-flat-tt-25c.txt $long/refine-tt-25c.txt; do
        python3 -m sim.harness.cli run "${list%/*}" --point-list "$list" --tmax-scale "$scale" \
            --num-threads 1 --jobs 3 --timeout-s 600 --subset-reason "Row 5 midpoint refinement at tt, 25 C"
    done
done
python3 $bench/intervals.py --check
```

**Historical short-window exception.** With the three archived screens, `--place` emits 1,051 IDs. The three committed `deciding-tt-25c-*.txt` lists contain 1,065. All 14 extra selections are code 30 at 3.30 V. They predate the check that three periods fit the last quarter of the window. Use the committed lists to reproduce those runs. The 16–80 ns results supersede those short-window settings. Use `--bench tuning-slope-row5-long` with `--place` for the long survey.

`--check` rebuilds the three tables from the records listed in `intervals.py` and fails if a committed table differs. `--write` rewrites them, and `--dut` with `--reference` judges other records. The shared row 3 reader checks each record's PDK and simulator pins, the frozen inputs against the bench and the transient command echoed in every completed log. The refinements ran alongside other evidence and reducer work, so some records report a dirty working tree. The frozen bench, DUT and device table match the original runs, as do the model and simulator pins.
