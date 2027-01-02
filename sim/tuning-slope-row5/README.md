# Extracted row 5 tuning-slope samples

**Row 5 qualification stays open at all three rails.** Of the 45 DR-003 combinations at each rail, one is measured at every code: typical MOS, typical resistors, 25 °C. There every oscillating load code has a rated lock interval. A second, slow MOS with maximum resistors at −40 °C, is measured at every code at 3.63 V, with a rated interval for each of its 31 oscillating codes, and at code 30 only at 2.97 and 3.30 V. Nothing here is a result for another corner. [DR-006](../../spec/decision-records/DR-006-tuning-slope.md) · [Drawn layout, GDS, LVS, DRC and extraction](../../layout/row3-core/)

The [code table](codes.csv) holds one row for each of the 135 × 32 combination codes, 4190 of them `not measured`. The [interval table](intervals.csv) gives the 245 lock intervals used as the baseline for [row 4](../tuning-continuity-row4/). That report adds seven samples from this bench to refine four intervals. The [sample table](samples.csv) gives the settings from the row 5 runs with their stress margins for #123.

## Result by rail

Extracted netlist, typical MOS, typical resistors, 25 °C. Counts are load codes.

| VDD | Combination / required | Rated interval | Oscillating, no rated interval | No observed oscillation | Unresolved |
|---:|---:|---:|---:|---:|---:|
| 2.97 V | 1 / 45 | 31 (codes 0–30) | 0 | 1 (code 31) | 0 |
| 3.30 V | 1 / 45 | 31 (codes 0–30) | 0 | 1 (code 31) | 0 |
| 3.63 V | 1 / 45 | 31 (codes 0–30) | 0 | 1 (code 31) | 0 |

| VDD | Deciding samples that qualify | Intervals (rising / falling) | Largest accepted step change (kHz) | Smallest late half peak-to-peak on an interval (mV) | Smallest voltage margin, codes 0–29 | Smallest voltage margin, code 30 |
|---:|---:|---:|---:|---:|---:|---:|
| 2.97 V | 411 | 59 (18 / 41) | 74.531 | 68.009 | 660.189 mV | 657.322 mV |
| 3.30 V | 408 | 62 (22 / 40) | 81.340 | 55.194 | 331.329 mV | 328.150 mV |
| 3.63 V | 391 | 62 (21 / 41) | 87.409 | 37.364 | 1.609 mV | 0.668 µV |

The voltage margin is the smallest headroom to the 3.63 V rating over the eight absolute terminal-pair quantities and both transients of a qualifying sample. At 3.63 V the supply equals the rating. Code 30's qualifying samples there clear the gate-to-bulk and resistor-to-substrate ratings by as little as 1.190 µV and 0.668 µV (2048 µA set). Those are passes of the recorded check with no practical headroom. Row 7 is judged in #123.

Across the three rails, 1,210 settings qualify at this combination. 6 of them are onset samples decided over a longer window than their neighbours, so they join no interval. 181 of the 183 retained intervals contain at least three samples. The other 2 (3.30 V, code 22, 1024–1149.401 µA set and 3.30 V, code 26, 812.7493–912.2803 µA set) hold two samples at consecutive grid points, the finest spacing the bench has. Their 809 adjacent differences clear the guard with matching signs at both steps. The narrowest span is 2.109 MHz at 2.97 V, code 16, 2048–3250.997 µA set.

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

The [code table](codes.csv) brackets 45, 41 and 41 sign changes at 2.97, 3.30 and 3.63 V respectively. Another 7, 8 and 2 differences are unresolved. A further 3, 2 and 1 joins set a sample decided over a longer window beside one decided over a shorter window. The reducer does not compare them, and they are left open. The [decision rules](#how-an-interval-is-decided) keep the uncertain stretches out of the reported intervals.

For example, on the extracted ring at 2.97 V, typical MOS and resistors, 25 °C, code 21, the original endpoints suggested a rise. The intermediate setting reveals a peak at both steps over 16–40 ns.

| Loop set current (µA) | Frequency at 0.78125 ps (MHz) | Frequency at 0.390625 ps (MHz) |
|---:|---:|---:|
| 1024 | 2442.544773 | 2442.565368 |
| 1149.401 | 2451.860540 | 2451.881203 |
| 1290.159 | 2445.531871 | 2445.551561 |

The finer-step changes are +9.316 MHz and −6.330 MHz. The entire 1024–1290.159 µA bracket is outside the rated intervals. At 3.30 V on the same extraction and corner, code 19 illustrates a different failure. Inserting 4597.605 µA between 4096 and 5160.637 µA gives −120.464 and −219.754 kHz at the finer step. Neither clears the 258.001 kHz guard. Neither join contributes to a lock interval.

#### Midpoints beside a sharp change of slope

A dip test misses a change that collapses without recovering, as at 3.30 V, code 18. `intervals.py --refine` lists the untested bench-grid midpoints beside two successive resolved changes of one sign whose sizes per grid spacing differ sixfold or more. Sixfold is a screening choice, not a proof that smaller ratios hide nothing. It gave 63 settings at typical MOS, typical resistors, 25 °C ([61 over 16–40 ns](refine-drop-tt-25c.txt), [two over 16–80 ns](../tuning-slope-row5-long/refine-drop-tt-25c.txt)), all now measured at both steps and all eligible.

- 39 keep one resolved sign on both sides.
- 24 show a resolved reversal at both steps. Each lies inside a bracket that was already excluded, so no published interval had hidden a turn. The narrower brackets let 23 codes' intervals lengthen or gain a span, and none shortened.
- The finer spacing exposed [seven more such midpoints](refine-drop2-tt-25c.txt). All seven are eligible and keep one sign on both sides. `--refine` then lists nothing further at this combination.

At 3.30 V, code 18, every difference from 1290.159 to 2580.318 µA set is resolved and rising at both steps (extracted netlist, typical MOS, typical resistors, 25 °C, 16–40 ns). The slope collapses near 1600 µA set without a sampled reversal. The smallest step, 1824.561–2048 µA, clears the 258.001 kHz guard by a factor of 2.9. The bench grid has no point inside it.

| Loop set (µA) | 0.78125 ps (Hz) | 0.390625 ps (Hz) | Change to the next, 0.390625 ps (kHz) |
|---:|---:|---:|---:|
| 1290.159 | 2,958,319,479.885 | 2,958,356,629.017 | +35,622.881 |
| 1448.155 | 2,993,941,255.260 | 2,993,979,509.579 | +12,695.847 |
| 1625.499 | 3,006,637,697.911 | 3,006,675,357.001 | +1,659.744 |
| 1824.561 | 3,008,298,771.927 | 3,008,335,100.908 | +737.143 |
| 2048 | 3,009,036,926.019 | 3,009,072,243.815 | +1,979.589 |
| 2580.318 | 3,011,017,747.396 | 3,011,051,832.523 | +1,868.709 |

### Code 30 and code 31

Code 30 runs between 0.29 and 0.60 GHz. Three periods below 0.5 GHz do not fit in the final quarter of the 16–40 ns window. All its settings use the 16–80 ns window. The table shows the retained intervals in order of increasing loop set current.

| VDD | Falling | Rising | Falling |
|---:|---|---|---|
| 2.97 V | 50.79683–101.5937 µA, 0.465368 to 0.300869 GHz, 4 samples | 161.2699–256 µA, 0.320446 to 0.415661 GHz, 4 samples | 322.5398–1024 µA, 0.416245 to 0.407648 GHz, 6 samples |
| 3.30 V | 50.79683–101.5937 µA, 0.535258 to 0.373012 GHz, 4 samples | 161.2699–256 µA, 0.339146 to 0.439239 GHz, 3 samples | 406.3747–2048 µA, 0.488830 to 0.477955 GHz, 8 samples |
| 3.63 V | 50.79683–128 µA, 0.598033 to 0.380282 GHz, 5 samples | 161.2699–322.5398 µA, 0.362868 to 0.520893 GHz, 5 samples | 512–2048 µA, 0.559918 to 0.548909 GHz, 7 samples |

At 3.30 V, the 322.5398–362.0387 µA change is only 45.959 kHz at the finer step.

At 3.63 V the four settings above 2048 µA set are now measured at both deciding steps over 16–80 ns (extracted netlist, typical MOS, typical resistors, 25 °C, load code 30). Each sustains and converges, and each exceeds the gate-to-bulk and resistor-to-substrate ratings at both steps, over the whole 81 ns transient.

| Loop set (µA) | Delivered loop / take-off (µA) | 0.78125 ps (Hz) | 0.390625 ps (Hz) | Change (Hz) | Late half peak-to-peak (V) | Checks over the rating, each step | Gate-to-bulk over by (µV) | Resistor-to-substrate over by (µV) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2580.318 | 366.17 / 65.27 | 548,256,656.963 | 548,256,761.050 | 104.087 | 1.450404 | 4 of 788 | 200.266 | 187.286 |
| 3250.997 | 366.43 / 66.60 | 547,728,961.639 | 547,729,065.710 | 104.071 | 1.493054 | 7 of 788 | 377.740 | 353.263 |
| 4096 | 366.58 / 67.73 | 547,299,547.373 | 547,299,654.208 | 106.836 | 1.529625 | 9 of 788 | 532.940 | 498.410 |
| 5160.637 | 366.70 / 68.69 | 546,947,816.111 | 546,947,925.552 | 109.441 | 1.561220 | 9 of 788 | 667.807 | 624.542 |

The excursions grow with current, from 0.19 mV to 0.67 mV over the 3.63 V rating. The four settings are `stress excursion` rows in the sample table and are excluded from every interval. Code 30's top interval at 3.63 V ends at 2048 µA set, where the same two ratings are cleared by 1.190 µV and 0.668 µV.

Code 31 turns every load finger off. Its late half peak-to-peak stays below 1 pV at all 29 set currents of the screen at each rail, and at the step pairs taken at 64, 512 and 5160.637 µA. At 3.63 V its quiescent nodes sit up to 69.6 µV above the rating at every current, with no oscillation. At every rail its drain and source junction readings sit up to 0.26 µV on the forward side of 0 V. The recorded check passes those readings, because [the harness](../harness/stress.py) allows 1 µV for what the solver can resolve on a junction at 0 V. The margin columns of `samples.csv` are taken against 0 V itself, so they show these readings as negative.

### Onset samples repeated over longer windows

Eleven screen samples showed late amplitude above 1 mV without a settled late run. Each is one screen setting below the first qualifying sample of its code. The ten of codes 10–29 were repeated at both deciding steps over 16–80 ns. Code 30 at 2.97 V, already screened over 16–80 ns, was repeated over 16–160 ns. The seven still without a verdict were then repeated over 16–640 ns. All eleven are now decided: 6 oscillate and 5 do not. The oscillating ones join no rated interval: each was decided over a different window from its neighbour, and the reducer does not compare readings across windows.

Extracted netlist, typical MOS, typical resistors, 25 °C. Each window cell gives the late half peak-to-peak of `clk_0 − clk_2` in that window's final quarter, at its finest completed step. The 16–40 ns cells are the 3.125 ps screen. Code 30 at 2.97 V is the exception: its 16–40 ns cell is a step pair and its 16–80 ns cell is the 3.125 ps screen. The other longer-window cells are step pairs at 0.78125 ps and 0.390625 ps, and the last column gives the two frequencies in that order.

| VDD | Code | Loop set (µA) | 16–40 ns | 16–80 ns | 16–160 ns | 16–640 ns | Decided by the longest window |
|---:|---:|---:|---|---|---|---|---|
| 2.97 V | 10 | 512 | 12.562 mV, no settled run | 14.745 mV, no settled run | — | 18.636 mV, settled run | **Oscillates.** 3,442,539,435.8 Hz and 3,442,600,850.0 Hz, 61.414 kHz apart. Loop tails deliver 507.60 µA. |
| 2.97 V | 18 | 406.3747 | 4.817 mV, no settled run | 2.426 mV, no settled run | — | under 0.001 mV, quiet | **No oscillation.** The start-up ring-down is below 1 mV in the final quarter at both steps. |
| 2.97 V | 25 | 256 | 54.488 mV, no settled run | 55.332 mV, settled run | — | — | **Oscillates.** 2,170,746,705.2 Hz and 2,170,762,034.0 Hz, 15.329 kHz apart. Loop tails deliver 256.60 µA. |
| 2.97 V | 30 | 40.31747 | 6.352 mV, settled run | 7.524 mV, no settled run | 9.225 mV, no settled run | 10.397 mV, settled run | **Oscillates.** 508,423,949.0 Hz and 508,424,146.0 Hz, 0.197 kHz apart. Loop tails deliver 41.98 µA. |
| 3.30 V | 12 | 512 | 26.913 mV, no settled run | 35.819 mV, no settled run | — | 36.814 mV, settled run | **Oscillates.** 3,470,722,639.6 Hz and 3,470,785,497.3 Hz, 62.858 kHz apart. Loop tails deliver 510.48 µA. |
| 3.30 V | 19 | 406.3747 | 1.822 mV, no settled run | 0.374 mV, quiet | — | — | **No oscillation.** The start-up ring-down is below 1 mV in the final quarter at both steps. |
| 3.30 V | 23 | 322.5398 | 2.379 mV, no settled run | 0.608 mV, quiet | — | — | **No oscillation.** The start-up ring-down is below 1 mV in the final quarter at both steps. |
| 3.30 V | 29 | 101.5937 | 50.710 mV, no settled run | 51.453 mV, settled run | — | — | **Oscillates.** 1,053,906,765.9 Hz and 1,053,908,497.9 Hz, 1.732 kHz apart. Loop tails deliver 104.58 µA. |
| 3.63 V | 13 | 512 | 5.469 mV, no settled run | 3.218 mV, no settled run | — | 0.002 mV, quiet | **No oscillation.** The start-up ring-down is below 1 mV in the final quarter at both steps. |
| 3.63 V | 20 | 406.3747 | 8.152 mV, no settled run | 6.577 mV, no settled run | — | 0.549 mV, quiet | **No oscillation.** The start-up ring-down is below 1 mV in the final quarter at both steps. |
| 3.63 V | 28 | 161.2699 | 26.232 mV, no settled run | 33.378 mV, no settled run | — | 34.148 mV, settled run | **Oscillates.** 1,585,481,199.8 Hz and 1,585,487,179.1 Hz, 5.979 kHz apart. Loop tails deliver 165.59 µA. |

Every completed transient of these samples passes all 788 rating checks. The amplitudes show what the shorter windows could not separate: a slow start-up that settles to a small oscillation, and a start-up ring-down that takes hundreds of nanoseconds to fall below 1 mV. A quiet cell is a reading below the 1 mV floor, not a reading of zero.

**A settled late run in a short window is not proof of steady state at small amplitude.** Code 30 at 2.97 V and 40.31747 µA set read a settled run over 16–40 ns at all three steps: 510,586,242.9 Hz at 0.78125 ps and 510,586,441.4 Hz at 0.390625 ps, with 6.352 mV. Over 16–80 ns and 16–160 ns it showed no settled run while the amplitude grew to 9.225 mV. Over 16–640 ns it settles at 10.397 mV and reads 508,423,949.0 Hz and 508,424,146.0 Hz, 2.162 MHz lower at each step. The short-window reading was superseded and never supported an interval.

32 other settings hold a settled reading at one step in two windows, 16–40 ns and 16–80 ns. All are load code 30. The two windows agree within 5.755 kHz, at 3.30 V and 50.79683 µA set with 55.2 mV, and within 124 Hz at the others, whose amplitudes are 68 mV or more. No setting of codes 0–29 inside a rated interval has been repeated over a second window.

## Why the historical sweep found no interval, and what changed

The [schematic sweep of the upstream design](../coarse-code-continuity/README.md#how-a-corner-is-read) left code 30 without a rated interval at 29 corners, all at 3.63 V. That record stands as written. Four things differ here.

- **Design.** In the upstream schematic the take-off loads tie to the supply, and its outputs reached 3.6367 to 3.6451 V against the 3.63 V rating. The [row 3 ring](../../layout/row3-core/README.md) feeds each stage's wells and take-off loads through a resistor, which holds them below the supply while current flows. At typical MOS and resistors, 25 °C, code 30 has 19 qualifying samples at 3.63 V, by the microvolt margins above, and exceeds the ratings at both steps from 2580.318 µA set upward.
- **Counter.** The historical counter accepted a ring-down. Every reading here uses the late-period rule of [DR-004](../../spec/decision-records/DR-004-top-oscillation-frequency.md) item 4 at `main` `bcb22d59`.
- **Window.** Three periods of the slower code 30 settings do not fit the 6 ns final quarter of the 16–40 ns window. In that window 14 of code 30's 15 sustained samples at 3.30 V read below 0.5 GHz and six more showed no settled run. Over 16–80 ns those 21 settings and the added intermediate setting sustain and converge.
- **Sign.** The historical reducer assigned a sign at 129 kHz from one step, where readings moved by up to 1.357 MHz. Here each reading is repeated at half the step and must move by less than 129 kHz, and a difference must clear twice the per-reading guard at both steps.

The comparison above covers typical MOS and resistors at 25 °C. The slow, cold combination below has a shorter rated span for code 30 at 3.63 V. The fast combinations remain unmeasured.

## Second combination: slow MOS, maximum resistors, −40 °C

This is where row 3 found its lowest top frequency at every rail. It was sampled to run the whole procedure once in the compact form, and because issue #122 asks whether the load bank should be settled before the remaining corners are run. Extracted netlist throughout.

**Code 30** (16–80 ns, both steps, all qualifying):

| VDD | Slope | Loop set (µA) | Samples | Frequency at the ends, 0.390625 ps (GHz) | Smallest late half peak-to-peak | Smallest gate-to-bulk / substrate margin |
|---:|---|---:|---:|---:|---:|---:|
| 2.97 V | falling | 40.31747–101.5937 | 5 | 0.472131 to 0.254468 | 55.8 mV | 660.982 / 658.883 mV |
| 2.97 V | falling | 322.5398–645.0796 | 4 | 0.331979 to 0.326656 | 697.3 mV | 657.112 / 657.157 mV |
| 3.30 V | falling | 40.31747–101.5937 | 5 | 0.541304 to 0.321580 | 36.4 mV | 331.104 / 329.682 mV |
| 3.30 V | rising | 161.2699–256 | 3 | 0.286079 to 0.374184 | 368.8 mV | 329.115 / 329.137 mV |
| 3.30 V | falling | 406.3747–812.7493 | 4 | 0.397344 to 0.391219 | 858.7 mV | 327.803 / 327.892 mV |
| 3.63 V | falling | 50.79683–101.5937 | 4 | 0.554189 to 0.384053 | 78.8 mV | 1.230 / 0.501 mV |

The [3.125 ps screen](../tuning-slope-row5-long/corners/20270102-044610-f9f6060/points.txt) excludes the following code 30 settings. At 2.97 and 3.30 V the table gives junction forward voltages against a 1 µV allowance. At 3.63 V it gives the excess over the 3.63 V rating. All peaks cover the full 81 ns transient.

| VDD | Excluded loop settings (µA) | Stress peaks |
|---:|---|---|
| 2.97 V | 2580.318 through 5160.637 | At 5160.637 µA, NMOS source-to-body 352.282 µV (`xm37`) and drain-to-body 346.075 µV (`xm55`). |
| 3.30 V | 5160.637 | NMOS source-to-body 54.749 µV (`xm19`) and drain-to-body 47.626 µV (`xm1`). |
| 3.63 V | 128 | MOS drain-to-body 0.691 mV over and resistor-to-substrate 0.685 mV over. |
| 3.63 V | 161.2699 | MOS drain-to-body 1.032 mV over and resistor-to-substrate 1.025 mV over. |
| 3.63 V | 322.5398, 406.3747 and 645.0796 through 5160.637 | Gate-to-bulk up to 2.145 mV over and resistor-to-substrate up to 2.022 mV over. |

At 3.63 V, 203.1873, 256 and 512 µA set qualify at both steps but form no interval. The bench needs a midpoint between the first two, and the third stands alone. Code 30 therefore has just the falling interval at low current on this rail. Row 7 is judged in #123.

**Codes 0–29 at 3.63 V** (16–40 ns). 420 of 420 step pairs qualify and give 56 intervals, 20 rising and 36 falling, 1 to 2 per code, on all 30 codes. They span 0.730228 GHz to 3.177223 GHz. The largest step change is 40.443 kHz, the smallest late half peak-to-peak on an interval 50.168 mV and the smallest voltage margin of a qualifying sample 1.153 mV. Code 31 shows no oscillation at 29 screened currents and at the three step pairs.

At 3.63 V the lowest qualifying reading of code 29 is 0.662108 GHz and the highest of code 30's rated interval is 0.554189 GHz, both at 0.390625 ps. The [row 4 comparison](../tuning-continuity-row4/) remains unresolved here. Code 30 has an unsettled screen at 40.31747 µA set and code 29 still needs intermediate samples. At typical MOS, typical resistors and 25 °C, the same pair has a resolved gap.

These readings have not been through the refinement rounds above: `--refine` and the withheld joins of `samples.csv` show where midpoints are still wanted.

## Measurement

The simulator is ngspice-47 with the gf180mcuD models from open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`. The DUT is the row 3 extraction, SHA-256 `035712de280cca3a340d74d58cfa7ae5446ffca12a35b0416e12a15fd0ca7081`, of GDS `6fdf663c6e7e01ff5c34357b836c3aa868a8bb8144ac93a210805a66e2c80e9a` (layout manifest `20270101T000608Z-046ba74`), which implements [`vco_core_pfet_fingers_row3.spice`](../../design/netlist/vco_core_pfet_fingers_row3.spice) (SHA-256 `7b14f1be5110487afdbec309eb777844bf26624faa0c5773cb899984ee74ccf1`). All three are at commit `74b9ab39`. Every record freezes its bench, extraction, bias mirrors and device table. The bench circuit is row 3's: the controls drive the five load gates between ground (on) and VDD (off), bit 0 least significant, and a single 5 µA differential kick at 1 ns starts the ring from its DC operating point.

Loop set current is the current into the external diode-connected mirror, and take-off set current is one tenth of it. The bench grid has 57 set currents, six per octave from 8 µA to 5160.637 µA. The screen takes every second one. The refinements insert intermediate settings at both deciding steps. Delivered current in the tables is the window average summed over the 16 loop or two take-off tail fingers of a stage, then the mean of the two stages. Set and delivered current differ: at code 0 and 5160.637 µA set the loop tails deliver 1622.2, 1872.6 and 2121.9 µA at the three rails.

The counter measures `clk_0 − clk_2` from 16 ns to 40 ns and evaluates persistence from 34 ns, in a 41 ns transient whose stress checks cover 0–41 ns. The long-window bench measures from 16 ns to 80 ns with persistence from 64 ns, in an 81 ns transient. Two further benches repeat single onset settings over 16–160 ns (persistence from 124 ns, 161 ns transient) and 16–640 ns (persistence from 484 ns, 641 ns transient). Each bench's stress checks cover its whole transient from 0 ns. A late run needs at least two contiguous complete periods above 1 mV half peak-to-peak, each period within one maximum time step of the last and the period amplitudes within 1 %. The last ten periods of that run, or all if fewer, give the frequency. The sample table records the first and last crossings used.

The initial runs at each rail screen all 32 codes at 3.125 ps, then repeat settings that sustained inside the ratings at 0.78125 ps and at 0.390625 ps. Code 31 takes three currents at the step pair. Code 30 repeats the survey and deciding measurements on the long bench. The [replay notes](#replay) explain the historical short-window selections. All 788 rating checks of [DR-008](../../spec/decision-records/DR-008-device-stress.md) are read at every step: six terminal-pair voltages and both junction forward biases of 94 MOS devices, and the drop, substrate voltage and current of 12 resistors.

| Window | Maximum step | Ideal 2,578,125,000 Hz reference | Absolute bias |
|---|---:|---:|---:|
| 16–40 ns | [0.78125 ps](../reference-late-counter/records/20261231-235334-50f463b.md) | 2,578,124,999.7 Hz | 0.3 Hz |
| 16–40 ns | [0.390625 ps](../reference-late-counter/records/20261231-235333-50f463b.md) | 2,578,125,000.0 Hz | 0.0 Hz at recorded precision |
| 16–80 ns | [0.78125 ps](../reference-late-counter-long/records/20270101-091956-ef3471f.md) | 2,578,124,999.4 Hz | 0.6 Hz |
| 16–80 ns | [0.390625 ps](../reference-late-counter-long/records/20270101-092000-ef3471f.md) | 2,578,124,999.8 Hz | 0.2 Hz |
| 16–160 ns | [0.78125 ps](../reference-late-counter-xlong/records/20270101-160523-5edf327.md) | 2,578,124,999.0 Hz | 1.0 Hz |
| 16–160 ns | [0.390625 ps](../reference-late-counter-xlong/records/20270101-160526-5edf327.md) | 2,578,124,999.8 Hz | 0.2 Hz |
| 16–640 ns | [0.78125 ps](../reference-late-counter-settle/records/20270101-175410-eebb564.md) | 2,578,125,000.1 Hz | 0.1 Hz |
| 16–640 ns | [0.390625 ps](../reference-late-counter-settle/records/20270101-175526-eebb564.md) | 2,578,125,000.2 Hz | 0.2 Hz |

The bench reproduces row 3's published readings at the four settings the two share, to the last printed digit at both steps.

## How an interval is decided

- **A sample qualifies** when both steps of its pair show a persistent late run, every rating check passes over both whole transients, the two frequencies differ by less than 129,000 Hz and both are at least the window's lowest frequency. That is three periods to the final quarter and eleven to the window: 0.5 GHz for 16–40 ns, 0.1875 GHz for 16–80 ns, 83.3 MHz for 16–160 ns and 19.2 MHz for 16–640 ns. The 3.125 ps screen has no half-step repeat and qualifies nothing.
- **A difference is resolved** when the frequency change between two adjacent qualifying samples exceeds its guard at both steps with the same sign. Each reading reserves 129,000 Hz, the larger reference bias of its pair and 0.05 Hz of print precision, as row 3 does. A difference reserves twice that: 258,000.7 Hz for 16–40 ns, 258,001.3 Hz for 16–80 ns, 258,002.1 Hz for 16–160 ns and 258,000.5 Hz for 16–640 ns. The sample table gives each difference at both steps beside this guard.
- **Each current uses its longest recorded window.** A retry supersedes only the same PVT, code and current. The earlier rows remain in `samples.csv`. A code can use more than one window, listed in `codes.csv`.
- **A join needs two consecutive eligible samples** with the same window and step pair, at most two bench grid spacings apart. A screen alone, a missing repeat, a failed transient, a stress excursion or an unresolved difference interrupts the run. The reader retains a failed point as a gap and ignores its partial log values.
- **A turn excludes both sides of its bracket.** When the sign changes at a sample, the bracket runs from the preceding current to the following one. An unresolved difference also excludes its immediate neighbors. These cuts apply after inserting any measured midpoints. The screen has its own unconfirmed brackets in `largest_step_sign_change_brackets`.
- **A local flattening can hide two turns.** For three equal survey spacings with the same sign, if the middle change is smaller in magnitude than both neighbors at either step, withhold all three until the spacing is refined.
- **An untested midpoint limits the claim.** Across a gap of two grid spacings, withhold a change no larger than twice the difference guard at either step. Even an equal split could not give two resolved changes at that step. After these cuts, a run of just two samples needs consecutive points of the full six-per-octave grid.
- **An interval** consists of the remaining connected samples with one resolved sign. The sample table keeps the measured `next_sign` and gives the reason for withholding a resolved join in `next_withheld`. Row 4 applies the same rules to its additional samples and merges only the resulting lock intervals.
- **A code** is classed as oscillating when at least one setting sustains at both steps in an adequate window, even if it has no rated interval. It has `no observed oscillation` only when every active reading is quiet. Other measured cases remain unresolved.

The guard is numerical. It does not quantify manufacturing or extraction-model uncertainty, and a turn narrower than the sample spacing between two adjacent samples is not excluded.

## Not measured

- 4,190 of 4,320 combination codes. At each rail 43 combinations are entirely unmeasured. At 2.97 and 3.30 V the slow, cold combination also lacks the 31 codes other than code 30.
- The remaining intermediate currents, including unrefined parts of turn brackets. The bracket cuts keep those uncertain portions out of the rated spans.
- Turns that the sharp-slope screen cannot see: ratios below six, and anything narrower than the bench grid of six currents per octave.
- A second window for the samples of codes 0–29 inside rated intervals. Only code 30's samples are measured over two windows ([above](#onset-samples-repeated-over-longer-windows)).
- The neighbours of the oscillating onset samples over the same long window. Until then those samples join no interval.

## Evidence form for the remaining corners

The three tables use both raw logs and [compact evidence](../harness/README.md#evidence-forms). At typical MOS and resistors, 25 °C, the screens, original step pairs, earlier refinements and onset runs have 5,258 raw DUT logs (329 MB, including failed attempts). The 70 sharp-slope midpoints at both steps and all runs at the slow, cold combination use `--evidence-form compact`. Each compact record has one `corners/<record-id>/points.txt` file with a block per point.

The form used to refuse this bench. Its reduction keeps, per device model and metric, the largest value and the device that printed it, and refused any group whose devices had different limits: the twelve `ppolyf_u_1k` resistors share a model but carry three current limits, 12, 1.8 and 1 mA, each the HRES.11 rating scaled by the device's own drawn width ([`xm93`, `xm97`](../../layout/row3-core/vco_core_fingered.devices.json)). Such a group now stays out of the map, so each resistor's `ires` line is kept per device; every other stress line is reduced. A point's block holds 18 summary lines, 12 per-device currents and the 41 non-stress measurements, 6.6 kB against 62 kB.

| Record | Points | Outside the ratings | Raw logs | Compact | Per point |
|---|---:|---:|---:|---:|---:|
| 3.63 V screen, [`20270101-090651-3ad5937`](records/20270101-090651-3ad5937.md) | 928 | 33 (codes 30 and 31) | 54.4 MB | 6.10 MB | 6.6 kB |
| 3.30 V deciding, 0.390625 ps, [`20270101-091747-835049c`](records/20270101-091747-835049c.md) | 361 | 0 | 24.7 MB | 2.38 MB | 6.6 kB |

The shared row 3 reader ([`qualify.read_run`](../top-frequency-row3/qualify.py)) reads either form. [`Row5BenchCompactTests`](../tests/test_evidence_form.py) reduces the 3.63 V screen in memory and checks all 928 points. The same 33 fail as in the raw record, and every stress margin agrees. A compact summary line represents a whole group, so `*_excursions` counts every device in each failing group. This can change the count while preserving the verdict and margins.

The 899-point screen at the slow, cold combination takes 5.9 MB. At about 11 percent of the raw size, or 12 MB per PVT point, the 131 PVT points still missing one or more codes would need roughly 1.6 GB in compact form.

**Evidence references and placement.** The `*_log` columns name the raw log or the compact block at `corners/<record-id>/points.txt#<point id>`. `--place` builds point IDs from the table rows. It selects 1,051 IDs across the three archived typical screens. On the complete 928-point 3.63 V screen, both forms give the same [352 deciding IDs](deciding-tt-25c-3.63v.txt) in order. [`Row5CompactScreenTests`](../tests/test_evidence_form.py) separately checks references on a 116-point subset and simulates a failed measurement at code 0, 1024 µA set. That test drops the failed point from both selections.

## Replay

From the repository root, with the pinned toolchain. Each run appends its own record and prints `wrote .../records/<record-id>.md`. The original DUT runs used the batch fleet (`c6i.4xlarge`, 16 workers, ngspice 47). A deck took 16 s, 44–59 s and 86–114 s at the three steps. The first refinements used local ngspice 47 with the same pinned models and frozen bench inputs. The sharp-slope refinements ran on the fleet.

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
small="--backend batch --wait-for-capacity 600 --num-threads 1"
xlong=sim/tuning-slope-row5-xlong settle=sim/tuning-slope-row5-settle
for scale in 0.25 0.125; do
    python3 -m sim.harness.cli run $long --point-list $long/extend-tt-25c.txt --tmax-scale $scale $small \
        --batch-workers 10 --timeout-s 900 --subset-reason "ten onset samples of codes 10-29, 16-80 ns"
    python3 -m sim.harness.cli run $long --point-list $long/high-tt-25c-3.63v-code30.txt --tmax-scale $scale $small \
        --batch-workers 4 --timeout-s 900 --subset-reason "code 30 above 2048 uA set at 3.63 V, 16-80 ns"
    for window in xlong settle; do
        python3 -m sim.harness.cli point sim/reference-late-counter-$window tt 25 3.30 --tmax-scale $scale \
            --num-threads 1 --timeout-s 600
    done
    # One operating point: local, one deck at a time.
    python3 -m sim.harness.cli run $xlong --point-list $xlong/extend-tt-25c.txt --tmax-scale $scale \
        --backend local --jobs 1 --num-threads 1 --timeout-s 5400 --subset-reason "code 30 onset at 2.97 V, 16-160 ns"
done
python3 -m sim.harness.cli run $settle --point-list $settle/onset-tt-25c.txt --tmax-scale 0.25 $small \
    --batch-workers 7 --timeout-s 3000 --subset-reason "seven onset samples, 16-640 ns"
# 0.390625 ps as recorded: the seven-deck job completed two decks and lost five (see the fleet notes below).
# The retry lists repeat those five at most two decks at a time.
python3 -m sim.harness.cli run $settle --point-list $settle/onset-tt-25c.txt --tmax-scale 0.125 $small \
    --batch-workers 7 --timeout-s 3000 --subset-reason "seven onset samples, 16-640 ns"
# The successful retry of part b is in the 2027-01-02 commands below.
for part in a c; do
    python3 -m sim.harness.cli run $settle --point-list $settle/retry-$part-tt-25c.txt --tmax-scale 0.125 $small \
        --batch-workers 2 --timeout-s 3000 --subset-reason "16-640 ns repeat of decks the seven-deck job lost"
done
python3 $bench/intervals.py --check
```

**Fleet notes for the runs added on 2027-01-01.** The batch fleet stood at its shared vCPU bound throughout. Submissions were refused with `batch_no_capacity` and repeated with the same arguments until one was admitted. A refused submission simulates nothing, yet the harness writes a record in which every point reads `unit absent from klt sim batch report`. Those records hold no measurement and are not kept. Ten submissions ended that way: `klt-sim-17ce7c838528` and `klt-sim-78b689f6df24` (ten onset samples, 0.78125 ps), `klt-sim-41ab13bacd9a` and `klt-sim-c86814bd44bb` (the same ten, 0.390625 ps), `klt-sim-2598d1d7e275` and `klt-sim-01ad59d0825c` (seven samples over 16–640 ns) and `klt-sim-05f34ada54a8`, `klt-sim-60e426576341`, `klt-sim-be3b77a95829` and `klt-sim-277a0d071f96` (16–640 ns repeats of codes 13 and 28 at 3.63 V). The job time below is the fleet's own elapsed time. A record's wall time also counts the wait for capacity.

| Run | Record | Fleet job | Instance | Decks at once | Job time |
|---|---|---|---|---:|---|
| 16–80 ns, code 30 above 2048 µA set, 0.78125 ps | [`20270101-175042-ffcf1ac`](../tuning-slope-row5-long/records/20270101-175042-ffcf1ac.md) | `klt-sim-cc5fa48d82cf` | `m6i.4xlarge` | 4 | 79 s |
| 16–80 ns, code 30 above 2048 µA set, 0.390625 ps | [`20270101-175047-ffcf1ac`](../tuning-slope-row5-long/records/20270101-175047-ffcf1ac.md) | `klt-sim-44456f70c315` | `m6i.4xlarge` | 4 | 142 s |
| 16–80 ns, ten onset samples, 0.78125 ps | [`20270101-182308-14bcf9f`](../tuning-slope-row5-long/records/20270101-182308-14bcf9f.md) | `klt-sim-711d7cfd20dd` | `m6i.4xlarge` | 10 | 142 s |
| 16–80 ns, ten onset samples, 0.390625 ps | [`20270101-181733-eebb564`](../tuning-slope-row5-long/records/20270101-181733-eebb564.md) | `klt-sim-90bc5751195c` | `c7i.4xlarge` | 10 | 158 s |
| 16–640 ns, seven onset samples, 0.78125 ps | [`20270101-181157-eebb564`](../tuning-slope-row5-settle/records/20270101-181157-eebb564.md) | `klt-sim-a832009a8eb9` | `m6i.4xlarge` | 7 | 540 s |
| 16–640 ns, seven onset samples, 0.390625 ps | [`20270101-181132-eebb564`](../tuning-slope-row5-settle/records/20270101-181132-eebb564.md) | `klt-sim-336a6a733031` | `c7i.4xlarge` | 7 | 865 s, five decks killed |
| 16–640 ns repeat, codes 10 and 30 at 2.97 V, 0.390625 ps | [`20270101-183657-14bcf9f`](../tuning-slope-row5-settle/records/20270101-183657-14bcf9f.md) | `klt-sim-61e62f53264c` | `m6i.4xlarge` | 2 | 1067 s |
| 16–640 ns repeat, code 18 at 2.97 V, 0.390625 ps | [`20270101-183708-14bcf9f`](../tuning-slope-row5-settle/records/20270101-183708-14bcf9f.md) | `klt-sim-8550e4ecbdec` | `m6i.4xlarge` | 1 | 1036 s |

Job `klt-sim-336a6a733031` ran seven 641 ns decks at 0.390625 ps at once on a `c7i.4xlarge`, which has 32 GiB. Two completed. Five ended with `ngspice exit -9`, a kill signal whose sender the job report does not name. The same seven decks at 0.78125 ps completed together on an `m6i.4xlarge`, which has 64 GiB. Running out of memory is the likely cause and is not confirmed: the instance's memory use was not captured. The justification lines of the repeat runs say "killed for memory", and that wording is this inference. The five points were resubmitted at most two decks at a time. Three completed on 64 GiB instances, in the last two rows above, and decided their samples. The repeat of codes 13 and 28 at 3.63 V was refused for capacity on all four attempts that day. On 2027-01-02 job `klt-sim-50b88e84309c` ran both at 0.390625 ps, and [`20270102-042005-b05c99a`](../tuning-slope-row5-settle/records/20270102-042005-b05c99a.md) supersedes those two failed points of `20270101-181132-eebb564`, which stay in that record as failures.

Eight further submissions were refused or withdrawn before any point ran, and none left a measurement. Four were a six-sample 16–160 ns list that the 16–640 ns window replaced: `klt-sim-f52cc6b68da0`, `klt-sim-2e2c89aa4887`, `klt-sim-426730d70a40` and `klt-sim-d56524ac1067`. Two were the code 30 onset point over 16–160 ns, `klt-sim-79889474c8c8` and `klt-sim-4b92255faa4b`. Two were duplicates, `klt-sim-e556ea772e9c` and `klt-sim-8868c3a87279`. A third submission of the code 30 onset point, `klt-sim-8c5dd810ec18`, finished on the fleet after its client had been stopped, so it left no record. That one operating point was then run locally at both steps, one deck at a time ([`20270101-181547-eebb564`](../tuning-slope-row5-xlong/records/20270101-181547-eebb564.md), [`20270101-182149-14bcf9f`](../tuning-slope-row5-xlong/records/20270101-182149-14bcf9f.md)).

**Historical short-window exception.** With the three archived screens, `--place` emits 1,051 IDs. The three committed `deciding-tt-25c-*.txt` lists contain 1,065. All 14 extra selections are code 30 at 3.30 V. They predate the check that three periods fit the last quarter of the window. Use the committed lists to reproduce those runs. The 16–80 ns results supersede those short-window settings. Use `--bench tuning-slope-row5-long` with `--place` for the long survey.

**Runs added on 2027-01-02.** Set `GF180_PDK_PATH` to the pinned PDK if the host's default tree is another revision. For these batch commands put the `klt` client from [klayout-tools commit `e829a2975615`](https://github.com/2AMLogic/klayout-tools/commit/e829a29756159a51628a677b6f4a18de61ea3818) on `PATH`. This build supports [`batch.launch_timeout_s`](../harness/README.md). The harness checks support before submission because older clients such as `0.9.2.dev111+g978f7464fae1` silently ignore the override.

The 423-point deciding list runs in two jobs of 400 and 23 points. The client warns that the sum of the per-deck timeouts exceeds the one-hour job ceiling. The decks run in parallel on 16 workers. Raising the launch timeout leaves that job ceiling unchanged.

```sh
fleet="--backend batch --wait-for-capacity 1800 --launch-timeout 3600 --num-threads 1"
compact="$fleet --batch-workers 16 --timeout-s 900 --evidence-form compact"
python3 -m sim.harness.cli run $settle --point-list $settle/retry-b-tt-25c.txt --tmax-scale 0.125 $fleet \
    --batch-workers 2 --timeout-s 3000 --subset-reason "two onset decks, 16-640 ns"
python3 -m sim.harness.cli run $bench --point-list $bench/screen-ss_res_max-m40c-3.63v.txt $compact --subset-reason "3.125 ps screen"
python3 -m sim.harness.cli run $long --point-list $long/screen-ss_res_max-m40c-code30.txt $compact --subset-reason "3.125 ps screen, 16-80 ns"
for scale in 0.25 0.125; do
    for list in $bench/refine-drop-tt-25c.txt $bench/refine-drop2-tt-25c.txt $long/refine-drop-tt-25c.txt \
            $bench/deciding-ss_res_max-m40c-3.63v.txt $long/deciding-ss_res_max-m40c-code30.txt; do
        python3 -m sim.harness.cli run "${list%/*}" --point-list "$list" --tmax-scale $scale $compact \
            --units-per-job 400 --subset-reason "step pair"
    done
done
```

The `deciding-ss_res_max-*` lists are the `--place` output of the two screens, and the `refine-drop*` lists are the `--refine` output of the tables before each round. `screen-ss_res_max-m40c-2.97v.txt` and `-3.30v.txt` are prepared and not run.

| Run | Record | Fleet job | Instance | Points | Job time |
|---|---|---|---|---:|---:|
| 16–640 ns, codes 13 and 28 at 3.63 V, 0.390625 ps | [`20270102-042005-b05c99a`](../tuning-slope-row5-settle/records/20270102-042005-b05c99a.md) | `klt-sim-50b88e84309c` | `m6i.4xlarge` | 2 | 1064 s |
| 16–40 ns, 61 midpoints, 0.78125 ps | [`20270102-044600-f9f6060`](records/20270102-044600-f9f6060.md) | `klt-sim-07de2114a080` | `c7i.4xlarge` | 61 | 189 s |
| 16–40 ns, 61 midpoints, 0.390625 ps | [`20270102-044604-f9f6060`](records/20270102-044604-f9f6060.md) | `klt-sim-96d0ab14e35b` | `m6i.4xlarge` | 61 | 469 s |
| 16–80 ns, two midpoints, 0.78125 ps | [`20270102-044605-f9f6060`](../tuning-slope-row5-long/records/20270102-044605-f9f6060.md) | `klt-sim-b5ed627818b8` | `c7i.4xlarge` | 2 | 65 s |
| 16–80 ns, two midpoints, 0.390625 ps | [`20270102-044608-f9f6060`](../tuning-slope-row5-long/records/20270102-044608-f9f6060.md) | `klt-sim-cced54c2a725` | `m6i.4xlarge` | 2 | 141 s |
| 16–40 ns, seven midpoints, 0.78125 ps | [`20270102-055535-ab909bf`](records/20270102-055535-ab909bf.md) | `klt-sim-76459fa894b4` | `m6i.4xlarge` | 7 | 48 s |
| 16–40 ns, seven midpoints, 0.390625 ps | [`20270102-055537-ab909bf`](records/20270102-055537-ab909bf.md) | `klt-sim-c6fc84bdae55` | `c7i.4xlarge` | 7 | 68 s |
| 16–40 ns, slow cold corner screen, 3.63 V, 3.125 ps | [`20270102-050512-2f58b89`](records/20270102-050512-2f58b89.md) | `klt-sim-cd543ecf29f7` | `c7i.4xlarge` | 899 | 787 s |
| 16–80 ns, slow cold corner screen, code 30, 3.125 ps | [`20270102-044610-f9f6060`](../tuning-slope-row5-long/records/20270102-044610-f9f6060.md) | `klt-sim-d300b386ea68` | `m6i.4xlarge` | 87 | 222 s |
| 16–80 ns, slow cold corner pair, code 30, 0.78125 ps | [`20270102-051508-4f55f13`](../tuning-slope-row5-long/records/20270102-051508-4f55f13.md) | `klt-sim-ef85866f7891` | `c7i.4xlarge` | 46 | 273 s |
| 16–80 ns, slow cold corner pair, code 30, 0.390625 ps | [`20270102-051510-4f55f13`](../tuning-slope-row5-long/records/20270102-051510-4f55f13.md) | `klt-sim-194fb7d3ebde` | `m6i.4xlarge` | 46 | 678 s |
| 16–40 ns, slow cold corner pair, 3.63 V, 0.78125 ps | [`20270102-054800-4f55f13`](records/20270102-054800-4f55f13.md) | `klt-sim-154480af6858`, `klt-sim-32b0f5bc8527` | `m6i.4xlarge` | 400 + 23 | 1526 s, 109 s |
| 16–40 ns, slow cold corner pair, 3.63 V, 0.390625 ps | [`20270102-054801-4f55f13`](records/20270102-054801-4f55f13.md) | `klt-sim-f262dd8f3a1c`, `klt-sim-dfc3e3fd133c` | `m6i.4xlarge`, `c7i.4xlarge` | 400 + 23 | 2905 s, 154 s |

The fleet was again at its shared vCPU bound. Eleven jobs ended as `batch_launch_unknown` because one launch call outlasted klt's 900 s default. The affected jobs were `klt-sim-cc01aa4ea78e`, `klt-sim-081e3f6e862f`, `klt-sim-c909450033bd`, `klt-sim-bd1a4bb3bde8`, `klt-sim-40154e61169a`, `klt-sim-addff8700845`, `klt-sim-4936a0aeadd9`, `klt-sim-062361581b7d`, `klt-sim-55a5d57ac17d`, `klt-sim-03562f71c263` and `klt-sim-30821a4b7752`. Each was cancelled before the same points were submitted again. None ran a point, and their empty records are not kept. The later runs completed, but their records do not identify the submitting client or its effective launch timeout.

`--check` rebuilds the three tables from the records listed in `intervals.py` and fails if a committed table differs. `--write` rewrites them, `--refine` lists midpoints to add, and `--dut` with `--reference` judges other records. The shared row 3 reader checks each record's PDK and simulator pins, the frozen inputs against the bench and the transient command echoed in every completed log. The refinements ran alongside other evidence and reducer work, so some records report a dirty working tree. The frozen bench, DUT and device table match the original runs, as do the model and simulator pins.
