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
| 2.97 V | 369 | 66 (26 / 40) | 74.531 | 68.009 | 660.189 mV | 657.322 mV |
| 3.30 V | 364 | 76 (32 / 44) | 81.340 | 55.194 | 331.329 mV | 328.150 mV |
| 3.63 V | 356 | 72 (31 / 41) | 87.409 | 37.364 | 1.609 mV | 0.668 µV |

The voltage margin is the smallest headroom to the 3.63 V rating over the eight absolute terminal-pair quantities and both transients of a qualifying sample. At 3.63 V the supply equals the rating. Code 30's qualifying samples there clear the gate-to-bulk and resistor-to-substrate ratings by as little as 1.190 µV and 0.668 µV (2048 µA set). Those are passes of the recorded check with no practical headroom. Row 7 is judged in #123.

Every code from 0 to 30 has at least one interval of three or more samples at each rail. Intervals lie between 0.287219 and 3.688978 GHz at 2.97 V, 0.324140 and 3.835919 GHz at 3.30 V, and 0.362868 and 4.006589 GHz at 3.63 V. Those are the lowest and highest readings on any interval. Whether the intervals join into one range is row 4's question (#121).

### The shape of a code

Most codes fall with tail current from the lowest current at which they sustain, turn, and rise. The higher codes turn a second time and fall slowly to the highest current: from code 16 at 2.97 V, 19 at 3.30 V and 21 at 3.63 V. At 2.97 V codes 22 to 27 fall throughout. At 3.30 V code 0 falls from 3.791546 GHz at 645.0796 µA set to 3.680504 GHz at 1290.159 µA, then rises to 3.835919 GHz at 5160.637 µA. Both stretches are lock intervals. The sign is reported for each, and neither is preferred.

Between intervals the table brackets each turn to two adjacent sample spacings, two thirds of an octave of set current: 33, 42 and 41 sign changes at 2.97, 3.30 and 3.63 V. A further 7, 4 and 1 adjacent pairs differ by less than the guard and join nothing. They lie at a turn or on a nearly flat upper stretch, in codes 7, 16, 17, 19, 20 and 30.

Twelve intervals rest on two samples only (5 at 2.97 V, 7 at 3.30 V), and the narrowest spans 0.340 MHz. Their sign is resolved at both steps at those two currents and nowhere between. The six-per-octave grid of the bench holds the intermediate currents and none of them is run.

### Code 30 and code 31

Code 30 runs between 0.29 and 0.60 GHz, too slowly for three periods in the final quarter of the 16–40 ns window. It is judged on the 16–80 ns window alone.

| VDD | Falling | Rising | Falling | Other samples |
|---:|---|---|---|---|
| 2.97 V | 50.79683–128 µA, 0.465368 to 0.287219 GHz, 5 samples | 128–322.5398 µA, to 0.416245 GHz, 5 samples | 322.5398–2580.318 µA, to 0.406145 GHz, 10 samples | 40.31747 µA unresolved: 7.524 mV late amplitude without a settled run, screen step only |
| 3.30 V | 50.79683–128 µA, 0.535258 to 0.324140 GHz, 5 samples | 128–322.5398 µA, to 0.490968 GHz, 5 samples | 322.5398–4096 µA, to 0.476897 GHz, 12 samples | — |
| 3.63 V | 50.79683–161.2699 µA, 0.598033 to 0.362868 GHz, 6 samples | 161.2699–406.3747 µA, to 0.564532 GHz, 5 samples | 406.3747–2048 µA, to 0.548909 GHz, 8 samples | 2580.318–5160.637 µA exceed the gate-to-bulk and resistor-to-substrate ratings by up to 668.2 µV at the screen step |

Code 31 turns every load finger off. Its late half peak-to-peak stays below 1 pV at all 29 set currents of the screen at each rail, and at the step pairs taken at 64, 512 and 5160.637 µA. At 3.63 V its quiescent nodes sit up to 69.6 µV above the rating at every current, with no oscillation. At every rail its drain and source junction readings sit up to 0.26 µV on the forward side of 0 V. The recorded check passes those readings, because [the harness](../harness/stress.py) allows 1 µV for what the solver can resolve on a junction at 0 V. The margin columns of `samples.csv` are taken against 0 V itself, so they show these readings as negative.

### Samples left unresolved at the sampled combination

Eleven screen samples show late amplitude above 1 mV without a settled late run. Each is the sample just below the lowest current of its code's first interval, so that interval's lower end is bounded by an unresolved sample and not by an observed absence of oscillation. None is inside an interval. A longer window is not run for them.

| VDD | Code at set current (late half peak-to-peak) |
|---:|---|
| 2.97 V | 10 at 512 µA (12.562 mV); 18 at 406.3747 µA (4.817 mV); 25 at 256 µA (54.488 mV); 30 at 40.31747 µA (7.524 mV) |
| 3.30 V | 12 at 512 µA (26.913 mV); 19 at 406.3747 µA (1.822 mV); 23 at 322.5398 µA (2.379 mV); 29 at 101.5937 µA (50.710 mV) |
| 3.63 V | 13 at 512 µA (5.469 mV); 20 at 406.3747 µA (8.152 mV); 28 at 161.2699 µA (26.232 mV) |

## Why the historical sweep found no interval, and what changed

The [schematic sweep of the upstream design](../coarse-code-continuity/README.md#how-a-corner-is-read) left code 30 without a rated interval at 29 corners, all at 3.63 V. That record stands as written. Four things differ here.

- **Design.** In the upstream schematic the take-off loads tie to the supply, and its outputs reached 3.6367 to 3.6451 V against the 3.63 V rating. The [row 3 ring](../../layout/row3-core/README.md) feeds each stage's wells and take-off loads through a resistor, which holds them below the supply while current flows. At the sampled combination code 30 keeps 17 qualifying samples at 3.63 V, by the microvolt margins above, and exceeds the ratings from 2580.318 µA set upward.
- **Counter.** The historical counter accepted a ring-down. Every reading here uses the late-period rule of [DR-004](../../spec/decision-records/DR-004-top-oscillation-frequency.md) item 4 at `main` `bcb22d59`.
- **Window.** Three periods of code 30 do not fit the 6 ns final quarter of the 16–40 ns window. In that window 14 of code 30's 15 sustained samples at 3.30 V read below 0.5 GHz and six more showed no settled run. Over 16–80 ns all 21 sustain and converge.
- **Sign.** The historical reducer assigned a sign at 129 kHz from one step, where readings moved by up to 1.357 MHz. Here each reading is repeated at half the step and must move by less than 129 kHz, and a difference must clear twice the per-reading guard at both steps.

This is evidence for one combination per rail. The slow and fast combinations, where row 3's witnesses sit at other codes and currents, are not sampled.

## Measurement

The simulator is ngspice-47 with the gf180mcuD models from open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`. The DUT is the row 3 extraction, SHA-256 `035712de280cca3a340d74d58cfa7ae5446ffca12a35b0416e12a15fd0ca7081`, of GDS `6fdf663c6e7e01ff5c34357b836c3aa868a8bb8144ac93a210805a66e2c80e9a` (layout manifest `20270101T000608Z-046ba74`), which implements [`vco_core_pfet_fingers_row3.spice`](../../design/netlist/vco_core_pfet_fingers_row3.spice) (SHA-256 `7b14f1be5110487afdbec309eb777844bf26624faa0c5773cb899984ee74ccf1`). All three are at commit `74b9ab39`. Every record freezes its bench, extraction, bias mirrors and device table. The bench circuit is row 3's: the controls drive the five load gates between ground (on) and VDD (off), bit 0 least significant, and a single 5 µA differential kick at 1 ns starts the ring from its DC operating point.

Loop set current is the current into the external diode-connected mirror, and take-off set current is one tenth of it. The bench grid is 57 set currents, six per octave from 8 µA to 5160.637 µA; the runs here take every second one. Delivered current in the tables is the window average summed over the 16 loop or two take-off tail fingers of a stage, then the mean of the two stages. Set and delivered current differ: at code 0 and 5160.637 µA set the loop tails deliver 1622.2, 1872.6 and 2121.9 µA at the three rails.

The counter measures `clk_0 − clk_2` from 16 ns to 40 ns and evaluates persistence from 34 ns, in a 41 ns transient whose stress checks cover 0–41 ns. The long-window bench measures from 16 ns to 80 ns with persistence from 64 ns, in an 81 ns transient. A late run needs at least two contiguous complete periods above 1 mV half peak-to-peak, each period within one maximum time step of the last and the period amplitudes within 1 %. The last ten periods of that run, or all if fewer, give the frequency. The sample table records the first and last crossings used.

Each rail has three runs: a screen of all 32 codes at 3.125 ps, then every screen sample that sustained inside the ratings at 0.78125 ps and at 0.390625 ps. Code 31 takes three currents at the step pair. All 788 rating checks of [DR-008](../../spec/decision-records/DR-008-device-stress.md) are read at every step: six terminal-pair voltages and both junction forward biases of 94 MOS devices, and the drop, substrate voltage and current of 12 resistors.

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
- **An interval** is a run of adjacent qualifying samples whose differences all resolve with one sign. A single sample, an unqualified sample between two others, or an unresolved difference ends the run. Any screen-only sample between two deciding currents must be sustained inside the ratings and ordered the same way.
- **A code** is `sustained oscillation` when some sample sustains at both steps, with or without a rated interval. It is `no observed oscillation` when every reading's final quarter stays below 1 mV, and `unresolved` otherwise. A code measured over the longer window is judged on that window alone, and its 16–40 ns rows stay in the sample table as superseded.

The guard is numerical. It does not quantify manufacturing or extraction-model uncertainty, and a turn narrower than the sample spacing between two adjacent samples is not excluded.

## Not measured

- 44 of the 45 process, resistor and temperature combinations at each rail: 132 of 135 PVT points, 4224 of 4320 combination codes.
- The intermediate six-per-octave currents, at the two-sample intervals and at the turn brackets.
- A longer window for the eleven unresolved low-current samples.
- Code 30 above 2048 µA set at 3.63 V at a step pair. The screen shows rating excursions there.

The compact evidence form of the harness refuses this device table, because resistors of one model carry different current limits. Each recorded transient therefore keeps a raw log of 62 kB on average, 319 MB for these 5,121. At that rate the remaining 132 PVT points need about 14 GB.

## Replay

From the repository root, with the pinned toolchain. Each run appends its own record and prints `wrote .../records/<record-id>.md`. The published runs used the batch fleet (`c6i.4xlarge`, 16 workers, ngspice 47); a deck took 16 s, 44–59 s and 86–114 s at the three steps.

```sh
bench=sim/tuning-slope-row5 long=sim/tuning-slope-row5-long
fleet="--backend batch --wait-for-capacity 600 --num-threads 1 --batch-workers 16"
for rail in 2.97 3.30 3.63; do
    python3 -m sim.harness.cli run $bench --point-list $bench/screen-tt-25c-${rail}v.txt $fleet \
        --units-per-job 464 --timeout-s 60 --subset-reason "3.125 ps screen"
done
# With the three screen record IDs in $screens, and a reference pair for the window:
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
python3 $bench/intervals.py --check
```

`--place` prints the deciding list for the screens named; add `--bench tuning-slope-row5-long` for the long window. `--check` rebuilds the three tables from the records listed in `intervals.py` and fails if a committed table differs. `--write` rewrites them, and `--dut` with `--reference` judges other records. The reader is row 3's: it checks each record's PDK and simulator pins, its frozen inputs against the bench, and the one transient command echoed in every log.
