# Extracted row 4 tuning continuity

**Row 4 stays open at all three rails.** At typical MOS, typical resistors and 25 °C, the top component holds 2.578125 GHz at each rail, but the lock intervals of codes 29–30 are apart at all three rails. Codes 28–29 are also apart at 3.30 V and 3.63 V. These gaps fail the target at this combination.

With slow MOS and maximum resistors at −40 °C, the result is **unresolved**. At 3.63 V all 32 codes have measurements and four adjacent pairs need more evidence. At 2.97 and 3.30 V only code 30 has measurements. The other 43 DR-003 combinations per rail are unmeasured.

[DR-005](../../spec/decision-records/DR-005-tuning-continuity.md) · [Row 5 lock intervals](../tuning-slope-row5/) · [Row 3 operating points](../top-frequency-row3/) · [Drawn layout, GDS, LVS, DRC and extraction](../../layout/row3-core/)

This report takes no bench of its own. It merges the lock intervals that row 5 decides and compares adjacent codes. Seven more samples were taken on the row 5 bench where a row 4 comparison turned on an untested current, and they are judged by the row 5 rules.

| Table | Rows | Holds |
|---|---|---|
| [`corners.csv`](corners.csv) | 135, one per PVT point | The verdict, the top component and its two ends, the two frequency checks, the pair counts and every miss |
| [`components.csv`](components.csv) | one per component of a measured point | Both ends with their code and set current, any undecided sample or withheld change that could carry either end further, and the gap to the next component down |
| [`pairs.csv`](pairs.csv) | 31 per measured point | The shared frequencies of each adjacent pair, or its gap, whether other codes bridge it, and the two codes' qualifying readings |
| [`codes.csv`](codes.csv) | 32 per measured point | Each code's row 5 verdict, its lock intervals with current ends, sign and span, and its lowest and highest qualifying reading |
| [`intervals.csv`](intervals.csv) | one per lock interval merged | The interval, and whether it stands in the row 5 table or comes from a refinement run listed here |
| [`refinements.csv`](refinements.csv) | one per sample taken for this report | The whole row 5 sample row: both steps, delivered currents, amplitude, crossings, stress margins and logs |

## Result by rail

Extracted netlist, measured on `clk_0 − clk_2`. Counts are PVT combinations.

<!-- row4:summary -->
| VDD | All codes measured / required combinations | Some codes measured | Target met | Target not met | Unresolved | Not measured | Stretch met | Row 4 at this rail |
|---|---|---|---|---|---|---|---|---|
| 2.97 V | 1 / 45 | 1 | 0 | 1 | 1 | 43 | 0 | **open** |
| 3.30 V | 1 / 45 | 1 | 0 | 1 | 1 | 43 | 0 | **open** |
| 3.63 V | 2 / 45 | 0 | 0 | 1 | 1 | 43 | 0 | **open** |
<!-- /row4:summary -->

<!-- row4:corners -->
| VDD | MOS | Resistors | Temperature (°C) | Target | Components | Top component (GHz) | Starts at the highest qualifying reading | Holds 2.578125 GHz | Lower end set by | Holds 1.25 GHz | Adjacent pairs shared / apart / unresolved / open | Pairs apart |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.97 V | slow | maximum | -40 | **unresolved** | 1 | 0.254468 to 0.472131 | no | no | code 30 at 101.5937 µA | no | 0 / 0 / 0 / 31 | — |
| 2.97 V | typical | typical | 25 | **not met** | 3 | 0.951813 to 3.688978 | unresolved | yes | code 28 at 5160.637 µA | yes | 28 / 1 / 1 / 0 | 29–30 |
| 3.30 V | slow | maximum | -40 | **unresolved** | 1 | 0.286079 to 0.541304 | no | no | code 30 at 161.2699 µA | no | 0 / 0 / 0 / 31 | — |
| 3.30 V | typical | typical | 25 | **not met** | 3 | 1.103672 to 3.835919 | yes | yes | code 28 at 406.3747 µA | yes | 28 / 2 / 0 / 0 | 28–29, 29–30 |
| 3.63 V | slow | maximum | -40 | **unresolved** | 8 | 2.055417 to 3.177223 | unresolved | yes | code 24 at 322.5398 µA | no | 26 / 0 / 4 / 0 | — |
| 3.63 V | typical | typical | 25 | **not met** | 4 | 1.566643 to 4.006589 | yes | yes | code 27 at 5160.637 µA | no | 27 / 2 / 1 / 0 | 28–29, 29–30 |
<!-- /row4:corners -->

The top component is the merged span that holds the highest lock-interval frequency. "Starts at the highest qualifying reading" compares its upper end with every sustained, rated reading at that point, from the row 5 samples and the row 3 corner table. "Lower end set by" names the code and set current of the lowest reading on it. The 1.25 GHz column is the stretch, reported from the top component alone. It is a separate result and does not make a corner pass.

**Typical MOS and resistors, 25 °C.** At each rail the upper end equals the highest qualifying reading measured so far. At 2.97 V the top comparison remains unresolved. Code 29 at 90.50967 µA set did not settle at either step, so neither reading bounds the frequency it could reach over a longer window. The gap between codes 29 and 30 still fails the corner.

The 2.97 V and 3.30 V top components hold 1.25 GHz. The 3.63 V one stops at 1.566643 GHz, at load code 27 and 5160.637 µA set. No rail meets the stretch, because no rail meets the target.

**Slow MOS, maximum resistors, −40 °C.** At 3.63 V, 57 lock intervals form eight components. The top one contains 2.578125 GHz. Its upper end matches the row 3 reading, but unsettled samples of codes 13, 14, 22 and 30 leave the highest frequency unresolved. At the lower rails the single component covers only code 30. All 31 adjacent pairs there are open. The [pair table](pairs.csv) lists each missing code. Where code 31 is quiet, the pair 30–31 has no span to compare and is excluded from the four pair counts above.

## The merged spans

Components are numbered from the top. Each end is the unrounded 0.390625 ps reading of one lock interval's end sample.

<!-- row4:components -->
| VDD | MOS | Resistors | Temperature (°C) | Component | Lower end (GHz) | Upper end (GHz) | Lock intervals | Gap below (MHz) | Qualifying samples inside that gap |
|---|---|---|---|---|---|---|---|---|---|
| 2.97 V | slow | maximum | -40 | 1 | 0.254468 (code 30, 101.5937 µA) | 0.472131 (code 30, 40.31747 µA) | 2 | — | — |
| 2.97 V | typical | typical | 25 | 1 | 0.951813 (code 28, 5160.637 µA) | 3.688978 (code 0, 645.0796 µA) | 54 | 20.329 (unresolved) | 1 (codes 28) |
| 2.97 V | typical | typical | 25 | 2 | 0.682518 (code 29, 203.1873 µA) | 0.931483 (code 29, 101.5937 µA) | 2 | 217.150 (apart) | 3 (codes 29, 30) |
| 2.97 V | typical | typical | 25 | 3 | 0.300869 (code 30, 101.5937 µA) | 0.465368 (code 30, 50.79683 µA) | 3 | — | — |
| 3.30 V | slow | maximum | -40 | 1 | 0.286079 (code 30, 161.2699 µA) | 0.541304 (code 30, 40.31747 µA) | 3 | — | — |
| 3.30 V | typical | typical | 25 | 1 | 1.103672 (code 28, 406.3747 µA) | 3.835919 (code 0, 5160.637 µA) | 57 | 123.182 (apart) | 3 (codes 28, 29) |
| 3.30 V | typical | typical | 25 | 2 | 0.731881 (code 29, 256 µA) | 0.980490 (code 29, 128 µA) | 2 | 196.623 (apart) | 1 (codes 29) |
| 3.30 V | typical | typical | 25 | 3 | 0.339146 (code 30, 161.2699 µA) | 0.535258 (code 30, 50.79683 µA) | 3 | — | — |
| 3.63 V | slow | maximum | -40 | 1 | 2.055417 (code 24, 322.5398 µA) | 3.177223 (code 0, 5160.637 µA) | 47 | 5.352 (unresolved) | none |
| 3.63 V | slow | maximum | -40 | 2 | 1.915703 (code 25, 322.5398 µA) | 2.050065 (code 24, 1625.499 µA) | 2 | 7.818 (unresolved) | none |
| 3.63 V | slow | maximum | -40 | 3 | 1.785178 (code 26, 256 µA) | 1.907885 (code 26, 161.2699 µA) | 2 | 130.403 (unresolved) | 5 (codes 25, 26, 27) |
| 3.63 V | slow | maximum | -40 | 4 | 1.591585 (code 26, 5160.637 µA) | 1.654775 (code 26, 1290.159 µA) | 1 | 210.104 (unresolved) | 7 (codes 27, 28) |
| 3.63 V | slow | maximum | -40 | 5 | 1.338430 (code 27, 5160.637 µA) | 1.381481 (code 27, 1290.159 µA) | 1 | 241.619 (unresolved) | 5 (codes 27, 28) |
| 3.63 V | slow | maximum | -40 | 6 | 1.062528 (code 28, 5160.637 µA) | 1.096811 (code 28, 1024 µA) | 1 | 163.687 (unresolved) | 4 (codes 28, 29) |
| 3.63 V | slow | maximum | -40 | 7 | 0.730228 (code 29, 256 µA) | 0.898842 (code 29, 161.2699 µA) | 2 | 176.039 (unresolved) | 2 (codes 29) |
| 3.63 V | slow | maximum | -40 | 8 | 0.384053 (code 30, 101.5937 µA) | 0.554189 (code 30, 50.79683 µA) | 1 | — | — |
| 3.63 V | typical | typical | 25 | 1 | 1.566643 (code 27, 5160.637 µA) | 4.006589 (code 0, 5160.637 µA) | 55 | 68.831 (unresolved) | none |
| 3.63 V | typical | typical | 25 | 2 | 1.254833 (code 28, 5160.637 µA) | 1.497812 (code 28, 203.1873 µA) | 2 | 167.543 (apart) | 2 (codes 28) |
| 3.63 V | typical | typical | 25 | 3 | 0.859212 (code 29, 256 µA) | 1.087290 (code 29, 128 µA) | 2 | 261.179 (apart) | 2 (codes 29) |
| 3.63 V | typical | typical | 25 | 4 | 0.362868 (code 30, 161.2699 µA) | 0.598033 (code 30, 50.79683 µA) | 3 | — | — |
<!-- /row4:components -->

All 14 separations exceed the numerical guards of their endpoints. At the typical combination five are resolved. The 20.329 MHz separation at 2.97 V and the 68.831 MHz separation at 3.63 V remain unresolved because of the onset samples below. At the slow, cold combination all seven separations remain unresolved. The last column counts qualifying samples inside each gap that row 5 withholds from lock intervals. These readings alone cannot join components.

## Adjacent codes

Each cell gives the widest shared stretch of two codes' lock intervals, possibly at different tail currents. Where no overlap is established, the table gives the closest measured endpoints and the verdict. Extracted netlist, typical MOS, typical resistors, 25 °C.

<!-- row4:pairs-typical-25c -->
| Codes | 2.97 V: shared frequencies (GHz) | 3.30 V: shared frequencies (GHz) | 3.63 V: shared frequencies (GHz) |
|---|---|---|---|
| 0–1 | 3.580612 to 3.666535 (85.922 MHz) | 3.690690 to 3.770536 (79.847 MHz) | 3.826175 to 3.986341 (160.166 MHz) |
| 1–2 | 3.557183 to 3.642678 (85.495 MHz) | 3.668807 to 3.748273 (79.466 MHz) | 3.808221 to 3.964933 (156.712 MHz) |
| 2–3 | 3.532390 to 3.617342 (84.951 MHz) | 3.645722 to 3.748273 (102.551 MHz) | 3.789338 to 3.941943 (152.605 MHz) |
| 3–4 | 3.506157 to 3.588100 (81.943 MHz) | 3.614673 to 3.739046 (124.373 MHz) | 3.769183 to 3.915999 (146.816 MHz) |
| 4–5 | 3.476060 to 3.559160 (83.101 MHz) | 3.588367 to 3.710969 (122.602 MHz) | 3.746551 to 3.889585 (143.034 MHz) |
| 5–6 | 3.446364 to 3.528188 (81.823 MHz) | 3.562138 to 3.681006 (118.868 MHz) | 3.656387 to 3.861439 (205.052 MHz) |
| 6–7 | 3.414742 to 3.495041 (80.298 MHz) | 3.575328 to 3.648654 (73.326 MHz) | 3.629963 to 3.830921 (200.959 MHz) |
| 7–8 | 3.381028 to 3.401614 (20.586 MHz) | 3.575328 to 3.611616 (36.289 MHz) | 3.601583 to 3.796259 (194.676 MHz) |
| 8–9 | 3.347230 to 3.361060 (13.830 MHz) | 3.468437 to 3.573790 (105.353 MHz) | 3.569590 to 3.760486 (190.896 MHz) |
| 9–10 | 3.310471 to 3.317355 (6.884 MHz) | 3.432075 to 3.533029 (100.954 MHz) | 3.536967 to 3.721979 (185.012 MHz) |
| 10–11 | 3.271005 to 3.317355 (46.350 MHz) | 3.393132 to 3.488469 (95.337 MHz) | 3.502183 to 3.679699 (177.516 MHz) |
| 11–12 | 3.262700 to 3.349951 (87.251 MHz) | 3.351033 to 3.437015 (85.982 MHz) | 3.464453 to 3.631222 (166.768 MHz) |
| 12–13 | 3.209401 to 3.298969 (89.568 MHz) | 3.315081 to 3.422663 (107.582 MHz) | 3.421528 to 3.580331 (158.804 MHz) |
| 13–14 | 3.155559 to 3.243004 (87.444 MHz) | 3.268686 to 3.369911 (101.225 MHz) | 3.377201 to 3.524810 (147.609 MHz) |
| 14–15 | 3.096971 to 3.181413 (84.442 MHz) | 3.218474 to 3.311522 (93.048 MHz) | 3.315138 to 3.462800 (147.662 MHz) |
| 15–16 | 3.032956 to 3.107859 (74.903 MHz) | 3.163388 to 3.242535 (79.147 MHz) | 3.276799 to 3.390902 (114.103 MHz) |
| 16–17 | 2.957379 to 3.031662 (74.283 MHz) | 3.099313 to 3.170055 (70.742 MHz) | 3.216281 to 3.313543 (97.261 MHz) |
| 17–18 | 2.879499 to 2.946612 (67.112 MHz) | 3.032301 to 3.089292 (56.990 MHz) | 3.152502 to 3.227583 (75.082 MHz) |
| 18–19 | 2.793325 to 2.935917 (142.592 MHz) | 2.951791 to 2.998121 (46.330 MHz) | 3.077795 to 3.129277 (51.481 MHz) |
| 19–20 | 2.697170 to 2.823629 (126.459 MHz) | 2.860815 to 2.968091 (107.276 MHz) | 2.990322 to 3.012815 (22.492 MHz) |
| 20–21 | 2.581529 to 2.703361 (121.832 MHz) | 2.752281 to 2.852969 (100.688 MHz) | 2.887132 to 2.975459 (88.327 MHz) |
| 21–22 | 2.458832 to 2.564443 (105.611 MHz) | 2.635880 to 2.719950 (84.071 MHz) | 2.775198 to 2.846927 (71.729 MHz) |
| 22–23 | 2.319813 to 2.498665 (178.852 MHz) | 2.503685 to 2.563640 (59.955 MHz) | 2.648367 to 2.694603 (46.235 MHz) |
| 23–24 | 2.160692 to 2.297254 (136.562 MHz) | 2.350418 to 2.458412 (107.994 MHz) | 2.500342 to 2.590576 (90.234 MHz) |
| 24–25 | 1.878315 to 1.968806 (90.491 MHz) | 2.134630 to 2.175197 (40.567 MHz) | 2.361558 to 2.373537 (11.979 MHz) |
| 25–26 | 1.790819 to 1.897981 (107.162 MHz) | 1.991668 to 2.062918 (71.250 MHz) | 2.149513 to 2.199311 (49.798 MHz) |
| 26–27 | 1.534411 to 1.661039 (126.628 MHz) | 1.729443 to 1.821443 (92.000 MHz) | 1.863779 to 1.908424 (44.645 MHz) |
| 27–28 | 1.198590 to 1.256147 (57.557 MHz) | 1.387025 to 1.446316 (59.291 MHz) | **unresolved**: 1.497812 to 1.566643 (68.831 MHz) |
| 28–29 | **unresolved**: 0.931483 to 0.951813 (20.329 MHz) | **apart**: 0.980490 to 1.103672 (123.182 MHz) | **apart**: 1.087290 to 1.254833 (167.543 MHz) |
| 29–30 | **apart**: 0.465368 to 0.682518 (217.150 MHz) | **apart**: 0.535258 to 0.731881 (196.623 MHz) | **apart**: 0.598033 to 0.859212 (261.179 MHz) |
| 30–31 | no span: code 31: no observed oscillation | no span: code 31: no observed oscillation | no span: code 31: no observed oscillation |
<!-- /row4:pairs-typical-25c -->

### Five comparisons apart and six unresolved

The table lists pairs that have lock intervals on both codes but no established overlap. At the slow, cold combination, codes 26–27, 27–28 and 28–29 reach overlapping frequencies outside the lock intervals at 3.63 V. Codes 29–30 have a measured gap of 176.039 MHz between intervals and 107.918 MHz even counting all qualifying readings. Code 30's screen at 40.31747 µA set did not settle over 16–80 ns. A repeat could change its only interval, so the gap remains unresolved.

<!-- row4:misses -->
| VDD | MOS | Resistors | Temperature (°C) | Codes | Result | Gap (MHz) | Gap between lock intervals (GHz) | Bridged by other codes | Comparison using only qualifying readings |
|---|---|---|---|---|---|---|---|---|---|
| 2.97 V | typical | typical | 25 | 28–29 | unresolved — code 29 at 90.50967 µA (unresolved persistence) | 20.329 | 0.931483 (code 29, 101.5937 µA) to 0.951813 (code 28, 5160.637 µA) | no | apart: 0.931483 GHz at 101.5937 µA against 0.945607 GHz at 406.3747 µA |
| 2.97 V | typical | typical | 25 | 29–30 | apart | 217.150 | 0.465368 (code 30, 50.79683 µA) to 0.682518 (code 29, 203.1873 µA) | no | apart: 0.508424 GHz at 40.31747 µA against 0.612453 GHz at 256 µA |
| 3.30 V | typical | typical | 25 | 28–29 | apart | 123.182 | 0.980490 (code 29, 128 µA) to 1.103672 (code 28, 406.3747 µA) | no | apart: 1.053908 GHz at 101.5937 µA against 1.083643 GHz at 456.1401 µA |
| 3.30 V | typical | typical | 25 | 29–30 | apart | 196.623 | 0.535258 (code 30, 50.79683 µA) to 0.731881 (code 29, 256 µA) | no | apart: 0.535258 GHz at 50.79683 µA against 0.709009 GHz at 322.5398 µA |
| 3.63 V | slow | maximum | -40 | 26–27 | unresolved — code 26 at 406.3747-512 µA (refine local flattening); code 26 at 512-645.0796 µA (refine two-sample span); code 27 at 161.2699-203.1873 µA (refine two-sample span); code 27 at 203.1873-256 µA (refine local flattening) | 210.104 | 1.381481 (code 27, 1290.159 µA) to 1.591585 (code 26, 5160.637 µA) | no | overlap outside the lock intervals: 1.677443 GHz at 161.2699 µA against 1.591585 GHz at 5160.637 µA |
| 3.63 V | slow | maximum | -40 | 27–28 | unresolved — code 27 at 406.3747-512 µA (refine two-sample span); code 28 at 128-161.2699 µA (refine two-sample span); code 28 at 161.2699-203.1873 µA (refine local flattening) | 241.619 | 1.096811 (code 28, 1024 µA) to 1.338430 (code 27, 5160.637 µA) | no | overlap outside the lock intervals: 1.406015 GHz at 128 µA against 1.335363 GHz at 645.0796 µA |
| 3.63 V | slow | maximum | -40 | 28–29 | unresolved — code 28 at 322.5398-406.3747 µA (refine two-sample span); code 29 at 80.63495-101.5937 µA (refine local flattening) | 163.687 | 0.898842 (code 29, 161.2699 µA) to 1.062528 (code 28, 5160.637 µA) | no | overlap outside the lock intervals: 1.094507 GHz at 80.63495 µA against 1.014784 GHz at 512 µA |
| 3.63 V | slow | maximum | -40 | 29–30 | unresolved — code 29 at 101.5937-128 µA (refine local flattening); code 29 at 128-161.2699 µA (refine local flattening); code 29 at 406.3747-512 µA (refine two-sample span); code 29 at 80.63495-101.5937 µA (refine local flattening); code 30 at 40.31747 µA (unresolved persistence) | 176.039 | 0.554189 (code 30, 50.79683 µA) to 0.730228 (code 29, 256 µA) | no | apart: 0.554189 GHz at 50.79683 µA against 0.662108 GHz at 322.5398 µA |
| 3.63 V | typical | typical | 25 | 27–28 | unresolved — code 28 at 161.2699-203.1873 µA (different windows) | 68.831 | 1.497812 (code 28, 203.1873 µA) to 1.566643 (code 27, 5160.637 µA) | no | overlap outside the lock intervals: 1.585487 GHz at 161.2699 µA against 1.566643 GHz at 5160.637 µA |
| 3.63 V | typical | typical | 25 | 28–29 | apart | 167.543 | 1.087290 (code 29, 128 µA) to 1.254833 (code 28, 5160.637 µA) | no | apart: 1.087290 GHz at 128 µA against 1.209635 GHz at 512 µA |
| 3.63 V | typical | typical | 25 | 29–30 | apart | 261.179 | 0.598033 (code 30, 50.79683 µA) to 0.859212 (code 29, 256 µA) | no | apart: 0.598033 GHz at 50.79683 µA against 0.790480 GHz at 322.5398 µA |
<!-- /row4:misses -->

No other measured span bridges these gaps. The last column compares the slower code's highest qualifying reading with the faster code's lowest, including readings outside lock intervals. It excludes undecided samples. For example, at 2.97 V the qualifying readings of codes 28–29 are 14.124 MHz apart, but the next lower current of code 29 has yet to settle. The pair and the corresponding break in the union remain unresolved.

## Why the spans break at typical MOS and resistors, 25 °C

At load codes 26 to 30, a code's frequency against tail current has one shape at each rail in the [row 5 sample table](../tuning-slope-row5/samples.csv). From the first current that sustains, the frequency falls to a minimum, rises to a local maximum and then falls slowly to the highest current. Row 5 keeps the stretches where the slope has one resolved sign and withholds a bracket around each turn. That leaves each of these codes two or three lock intervals, and two kinds of break between them.

### Refining the current grid

In the published row 5 table, five breaks lay beside an unsampled grid current, either inside a turn bracket two grid spacings wide or between a code's first qualifying sample and the last quiet one. Two of the five also separated adjacent codes. Seven intermediate currents were run at both deciding steps ([list](refine-tt-25c.txt)). Extracted netlist, typical MOS, typical resistors, 25 °C, 16–40 ns window.

<!-- row4:refinement-samples -->
| VDD | Code | Loop set (µA) | Loop delivered (µA) | Verdict by the row 5 rules | 0.78125 ps (Hz) | 0.390625 ps (Hz) | Change (kHz) | Late half peak-to-peak (mV) | Checks over a rating, each step | Change to the next sample up |
|---|---|---|---|---|---|---|---|---|---|---|
| 2.97 V | 28 | 362.0387 | 359.32 | eligible | 964,465,654.2 | 964,466,354.2 | 0.700 | 531.917 | 0 and 0 | falling, withheld: turn bracket |
| 2.97 V | 28 | 724.0773 | 611.13 | eligible | 982,172,597.6 | 982,173,531.9 | 0.934 | 1003.297 | 0 and 0 | falling |
| 2.97 V | 29 | 90.50967 | 92.53 | unresolved persistence | — | — | — | 28.186 | 0 and 0 | — |
| 3.30 V | 27 | 574.7006 | 568.73 | eligible | 1,436,695,309.4 | 1,436,698,730.8 | 3.421 | 702.952 | 0 and 0 | falling, withheld: turn bracket |
| 3.30 V | 28 | 143.6751 | 146.76 | no observed oscillation | — | — | — | 0.406 | 0 and 0 | — |
| 3.63 V | 27 | 228.0701 | 232.27 | eligible | 1,908,414,027.2 | 1,908,424,271.4 | 10.244 | 113.090 | 0 and 0 | falling |
| 3.63 V | 27 | 574.7006 | 572.23 | eligible | 1,595,126,912.8 | 1,595,131,766.7 | 4.854 | 655.276 | 0 and 0 | falling, withheld: turn bracket |
<!-- /row4:refinement-samples -->

Five qualify and extend a lock interval. Two do not. Load code 29 at 2.97 V and 90.50967 µA set shows 28.186 mV in the final quarter with no settled late run at either step, so it is neither an oscillation nor a quiet point over this window. Load code 28 at 3.30 V and 143.6751 µA set is quiet at 0.406 mV over this window, so on this evidence that code's lock interval does not reach below 161.2699 µA. All 14 transients pass the 788 rating checks.

The table compares the published row 5 intervals with the result after adding the seven samples. At 2.97 V the count of apart pairs falls by one because 28–29 becomes unresolved. At 3.63 V, 26–27 gains a measured overlap and 27–28 remains unresolved.

<!-- row4:refinement -->
| VDD | MOS | Resistors | Temperature (°C) | Components | Lower end of the top component (GHz) | Holds 1.25 GHz | Adjacent pairs apart | Pairs apart | Unresolved pairs |
|---|---|---|---|---|---|---|---|---|---|
| 2.97 V | slow | maximum | -40 | 1 | 0.254468 | no | 0 | — | 0 |
| 2.97 V | typical | typical | 25 | 4 → 3 | 1.014159 → 0.951813 | yes | 2 → 1 | 28–29 29–30 → 29–30 | 0 → 1 |
| 3.30 V | slow | maximum | -40 | 1 | 0.286079 | no | 0 | — | 0 |
| 3.30 V | typical | typical | 25 | 4 → 3 | 1.465012 → 1.103672 | no → yes | 2 | 28–29 29–30 | 0 |
| 3.63 V | slow | maximum | -40 | 8 | 2.055417 | no | 0 | — | 4 |
| 3.63 V | typical | typical | 25 | 6 → 4 | 1.863779 → 1.566643 | no | 3 → 2 | 26–27 28–29 29–30 → 28–29 29–30 | 1 |
<!-- /row4:refinement -->

Four of the five breaks closed. Four lock intervals changed at the typical combination. The other 179 there and all 62 at the slow, cold combination stand as row 5 published them ([`intervals.csv`](intervals.csv), column `source`). At 2.97 V load code 28's two intervals now share 0.964466 to 0.982174 GHz. At 3.30 V load code 27 reaches down to 1.436699 GHz at 574.7006 µA set, below load code 28's highest 1.453975 GHz at 161.2699 µA, so the top component runs on to 1.103672 GHz and holds 1.25 GHz. At 3.63 V load code 27 reaches up to 1.908424 GHz at 228.0701 µA set, above load code 26's lowest 1.863779 GHz at 5160.637 µA, so codes 26 and 27 share 44.645 MHz, and its two intervals meet.

The row 4 reducer includes the two extra runs alongside all the records listed by row 5. The published row 5 tables are unchanged.

### The step between the highest codes

The load bank is binary weighted, so load code N leaves 31 − N unit fingers on (each 0.7 µm wide and 0.28 µm long, in series with the 1.15 kΩ loop load). The relative step grows as fewer fingers stay on. Moving from code 26 to 27 drops a fifth of the fingers, while moving from code 29 to 30 drops half.

Every qualifying reading of each code, inside a lock interval or not. Extracted netlist, typical MOS, typical resistors, 25 °C.

<!-- row4:reach-typical-25c -->
| Code | Unit fingers on | Fingers on over the next code's | 2.97 V: lowest to highest qualifying reading (GHz), and their ratio | 3.30 V | 3.63 V |
|---|---|---|---|---|---|
| 22 | 9 | 1.125 | 2.252441 to 2.564443 (1.139) | 2.490573 to 2.719950 (1.092) | 2.638728 to 2.846927 (1.079) |
| 23 | 8 | 1.143 | 2.078625 to 2.498665 (1.202) | 2.338699 to 2.563640 (1.096) | 2.491260 to 2.694603 (1.082) |
| 24 | 7 | 1.167 | 1.878315 to 2.297254 (1.223) | 2.134630 to 2.458412 (1.152) | 2.319376 to 2.590576 (1.117) |
| 25 | 6 | 1.200 | 1.662528 to 2.170762 (1.306) | 1.906260 to 2.237020 (1.174) | 2.113874 to 2.373537 (1.123) |
| 26 | 5 | 1.250 | 1.436753 to 1.897981 (1.321) | 1.657490 to 2.062918 (1.245) | 1.863779 to 2.199311 (1.180) |
| 27 | 4 | 1.333 | 1.198590 to 1.661039 (1.386) | 1.387025 to 1.821443 (1.313) | 1.566643 to 1.908424 (1.218) |
| 28 | 3 | 1.500 | 0.945607 to 1.301251 (1.376) | 1.083643 to 1.453975 (1.342) | 1.209635 to 1.585487 (1.311) |
| 29 | 2 | 2.000 | 0.612453 to 0.931483 (1.521) | 0.709009 to 1.053908 (1.486) | 0.790480 to 1.087290 (1.375) |
| 30 | 1 | — | 0.287219 to 0.508424 (1.770) | 0.324140 to 0.535258 (1.651) | 0.360972 to 0.598033 (1.657) |
<!-- /row4:reach-typical-25c -->

For codes 27 to 30, the ratio of the highest to the lowest qualifying reading shrinks as the supply rises. Codes 0 to 27 form one component at each rail, and all 27 of their adjacent pairs share a frequency.

The five resolved misses are 29.734 to 192.446 MHz wide when counting every qualifying reading, including those outside lock intervals. Codes 29–30 are apart at all three rails and 28–29 are apart at 3.30 V and 3.63 V. The smallest separation uses the new code 28 midpoint at 456.1401 µA set at 3.30 V.

Two comparisons still need adjacent measurements at both steps over the same sufficiently long window.

- **28–29 at 2.97 V.** At 90.50967 µA set, code 29 shows 28.186 mV without a settled run over 16–40 ns. This sample precedes the falling interval starting at 101.5937 µA. Its high end could extend towards code 28.
- **27–28 at 3.63 V.** At 161.2699 µA set, code 28 sustains 34.148 mV over 16–640 ns. The [0.78125 ps reading](../tuning-slope-row5-settle/records/20270101-181157-eebb564.md) is 1.585481 GHz and the [0.390625 ps repeat](../tuning-slope-row5-settle/records/20270102-042005-b05c99a.md) is 1.585487 GHz. Both exceed code 27's lower end of 1.566643 GHz. The next current, 203.1873 µA, was measured over 16–40 ns. Row 5 withholds the change across these windows, leaving the overlap unresolved.

### Against the historical sweep

The [historical schematic sweep](../coarse-code-continuity/README.md#result-one-line-per-corner) ran the upstream sizing with the provisional counter. At this combination its merged spans topped out at 2.0408, 2.3152 and 2.5623 GHz at the three rails, below 2.578125 GHz at each, with one gap, none and three. Across its 135 corners the union was gapped at 98 and missed 2.578125 GHz at 97. Of the 16 corners that passed both, seven had load codes 23 and 24 apart.

On the extracted row 3 ring at this combination the top component holds 2.578125 GHz at each rail, from 3.688978, 3.835919 and 4.006589 GHz down. Load codes 23 and 24 share 136.562, 107.994 and 90.234 MHz. The resolved misses are among load codes 28 to 30. Nothing here compares the other 132 corners, and the historical figures were never qualified results.

## What is not repaired

The seven extra samples close four breaks at the typical combination. Even if both remaining onset comparisons prove to bridge their gaps, codes 29–30 still fail the adjacent-pair check at every rail there. This report makes no circuit change.

At this combination the step from five fingers to four (26–27) shares a frequency at every rail, by 44.645 MHz at 3.63 V. The step from four to three (27–28) shares 57.557 MHz at 2.97 V and 59.291 MHz at 3.30 V and is unresolved at 3.63 V. The step from three to two (28–29) is unresolved at 2.97 V and apart at the two higher rails. These results alone cannot size a load bank. Changing it would require a new layout, extraction and measurements for rows 3 and 5.

## How a corner is decided

- **Spans come from row 5.** A span is one lock interval: connected samples, each sustained at 0.78125 ps and at 0.390625 ps with the two readings less than 129 kHz apart, each inside every rating over both whole transients, with one resolved slope sign between neighbours ([row 5 rules](../tuning-slope-row5/README.md#how-an-interval-is-decided)). Nothing is joined across a failed, unrated or unresolved current.
- **An endpoint keeps its guard.** Each end is an unrounded finer-step reading and reserves 129,000 Hz, the larger reference bias of its step pair and 0.05 Hz of print precision: 129,000.35 Hz over 16–40 ns and 129,000.65 Hz over 16–80 ns. Two ends are compared only beyond the sum of their guards. Closer than that is `unresolved`, and an unresolved comparison joins nothing and fails nothing.
- **Sharing a frequency.** Two spans share a frequency only if both high ends lie above both low ends by more than the guards of the two ends compared. The guards differ between windows, so the outermost readings alone do not decide this. The reported margin and guard are those of the closest of these comparisons.
- **Components.** Spans merge only on a resolved shared frequency, by the same rule. A point meets the union check with exactly one component. The reported ends are the outermost measured readings.
- **Top.** The top component's upper end is compared with every sustained, rated reading at the point, from the row 5 samples and the row 3 corner table. A reading at an operating point the component already holds is on it. Any other reading must lie below the upper end by more than both guards. Inside them, above or below, the comparison is `unresolved`. To establish a miss, at least one independent reading minus its guard must exceed the highest end the component could reach, including that end's guard. The highest measured frequency is reported separately.
- **2.578125 GHz and 1.25 GHz.** Each must lie inside the top component by more than the end's guard. Inside a guard is `unresolved`. The `holds` columns report what the measured top component holds, and `result` and `misses` whether that is settled. If closing unresolved breaks, or something still undecided, could bring a target into that component, the target comparison stays `unresolved`.
- **Adjacent pairs.** Codes N and N+1 are compared whenever both have a lock interval, every interval of one against every interval of the other. The widest resolved shared stretch is reported with its two ends. Otherwise the closest approach is reported as a gap, with whether other codes bridge it. A resolved apart pair still fails even if bridged.
- **Undecided samples.** A sample is undecided until it qualifies, is quiet or exceeds a rating over the longest window at its current. Its slope on either side is unknown. What it could add to a lock interval depends on the samples next to it, taken by runs of neighbouring undecided samples.
  - **Two or more in a row** could hold a lock interval of their own, so they have no limit in either direction.
  - **One between two qualifying readings** can add only the range between them. If the frequency turned at the sample instead, row 5 would withhold both changes as a turn bracket. This needs row 5 to compare the sample with both readings. If they were measured over different windows or step pairs, or one is more than two grid steps away, the sample is treated as beside each reading separately.
  - **One beside a single qualifying reading** can extend only from that reading. It continues the sign of the change on the reading's other side, even if that change is withheld as a turn bracket, because the turn is then farther on. On a falling slope a smaller current could raise the high end and a larger one could lower the low end. On a rising slope the directions reverse. If that sign is unresolved or there is no such change, it could go either way.
  - **One with no qualifying reading beside it** adds nothing, since an interval needs two samples.
  - **A turn counts only where row 5 would compare the two samples.** Across windows, step pairs or more than two grid steps, row 5 withholds the new change whatever its sign. A sample that qualifies there could therefore add everything between its own reading and the neighbour's, on either side, until the neighbour is repeated over the same window. A surviving step bounds that reading as under *Missing steps* below. With none it has no limit.
  - **A change inside the difference guard at either step leaves the slope unresolved.** If the coarse readings are that close, row 5 withholds the change even when the fine readings differ by more than the guard. The fine reading could then reach up to 129 kHz beyond the guard around the neighbour's coarse reading. A retry keeps the surviving step fixed. The component table omits a possible retry extension that stays within the guard at the fine step.
  - **Limits assume a retry at the sample's own window and step pair.** A sample that settles only over a longer window, or converges only at a finer step, brings new comparisons, which are judged once it is measured.
- **Withheld changes.** Row 5 also withholds the change between two qualifying readings when it or a neighbouring change is unresolved, when the grid there needs refining, or when the two were measured over different windows. Once resolved, that change could join an interval, so it could add the frequencies between its two readings and no more. A turn bracket is different. Its slopes are resolved on both sides, so it adds nothing.
- **What they leave open.** A pair, a break between components, or a missed 2.578125 GHz, 1.25 GHz or highest qualifying reading stays `unresolved` if an undecided sample or withheld change could close it. Otherwise the miss is resolved. Neither one extends the measured span.
- **What they could undo.** An undecided sample has no comparison with its neighbours yet. Completing it could show a turn or an unresolved difference, and row 5 would then withhold the change beside it. Where the grid spacing and the sizes of the changes allow a local flattening, that reaches one change farther. This applies only where row 5 could compare the two samples, so not across more than two grid steps, nor with a neighbour over a shorter window. A shared frequency, a single component, 2.578125 GHz, 1.25 GHz or the top counts as held only if it is still held without those changes. Otherwise it is `unresolved`, and the tables keep the measured endpoints. An overlap that does not need them stands. A single component is also `unresolved` if something undecided could form an interval apart from it.
- **Gaps that could go.** A gap needs a lock interval on both sides that no undecided sample could take away. A code that could lose every interval leaves the union checks unresolved, as an open code does.
- **Possible new highest readings.** The [row 3 operating point](../top-frequency-row3/README.md#measurement) establishes a lower bound on the corner's maximum. Even an isolated sample or one at a turn counts toward that maximum if it qualifies under [DR-004](../../spec/decision-records/DR-004-top-oscillation-frequency.md). The top comparison stays `unresolved` if completing a sample could put it above the upper end or within the combined guards, even if it could add nothing to a lock interval. The tables keep the measured frequencies.
- **Missing steps.** Retrying a failed step preserves the other reading at that window. A qualifying finer reading must differ from the coarse reading by less than 129 kHz. If the finer reading survived, its frequency is fixed. Both steps must sustain oscillation and pass the ratings. The guard uses the reference bias for that window and step pair, reserving the full 129 kHz bias allowance if no pair supplies it. A screen alone, two failed steps or a sample needing a longer window give no upper bound.
- **Codes without a span.** A code with no observed oscillation contributes nothing and is not a gap. A code that oscillates without a lock interval, is unresolved or is not measured leaves its pairs `open`, and leaves the union checks unresolved, since it could still bridge a break. Its undecided samples and withheld changes count like any other code's, so a break they could close is `unresolved` in the component table and in the break counts. A code with no samples could be at any frequency.
- **Verdict.** `met` needs one component that starts at the highest qualifying reading and holds 2.578125 GHz, every required pair shared, a qualified row 3 top and a row 5 verdict for all 32 codes. Any resolved miss is `not met`. Anything else is `unresolved`. A rail is qualified only with 45 of 45 `met`.

The guard is numerical. It does not cover manufacturing or extraction-model uncertainty.

## Evidence

The simulator is ngspice-47 with the gf180mcuD models from open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`. The DUT is the row 3 extraction, SHA-256 `035712de280cca3a340d74d58cfa7ae5446ffca12a35b0416e12a15fd0ca7081`, of GDS `6fdf663c6e7e01ff5c34357b836c3aa868a8bb8144ac93a210805a66e2c80e9a`, which implements [`vco_core_pfet_fingers_row3.spice`](../../design/netlist/vco_core_pfet_fingers_row3.spice) (SHA-256 `7b14f1be5110487afdbec309eb777844bf26624faa0c5773cb899984ee74ccf1`). The bench is the [row 5 bench](../tuning-slope-row5/testbench/tb.json), manifest SHA-256 `e0371e41b6f30d31f3e913213517145056d30a6ad95077be1c249cb8faf28a05`: the counter measures `clk_0 − clk_2` from 16 ns to 40 ns with persistence from 34 ns, in a 41 ns transient whose stress checks cover 0–41 ns. The row 5 report gives the counter rule, the reference-source bias at each step and the 788 rating checks.

The spans are those of the row 5 records listed in [its reducer](../tuning-slope-row5/intervals.py), with two more runs of the same bench:

| Record | Maximum step | Points | Fleet job |
|---|---|---|---|
| [`20270101-223521-dc94a7c`](../tuning-slope-row5/records/20270101-223521-dc94a7c.md) | 0.78125 ps | 7 of 7 completed | `klt-sim-18b746f5b51c`, launched after one capacity refusal |
| [`20270101-223547-dc94a7c`](../tuning-slope-row5/records/20270101-223547-dc94a7c.md) | 0.390625 ps | 7 of 7 completed | `klt-sim-976fc4319677`, launched after two capacity refusals |

Both records identify commit `dc94a7c`. Only the 0.390625 ps record, `20270101-223547-dc94a7c`, is marked dirty. The two records have identical hashes for the frozen bench manifest, bench fragment, extraction, bias mirrors and device table.

## Not measured

- 43 of the 45 process, resistor and temperature combinations at each rail have no row 5 samples. At slow MOS, maximum resistors and −40 °C, codes 0–29 and 31 still need measurements at 2.97 and 3.30 V. At 3.63 V the same combination needs further onset and midpoint measurements.
- Load code 29 at 2.97 V between 90.50967 and 101.5937 µA set, over a window long enough to settle it. Its 90.50967 µA sample is not decided over 16–40 ns. Row 5 compares no readings across windows, so a longer window there would need its neighbours repeated too.
- The neighbour of typical code 28's 161.2699 µA onset at 3.63 V over the same 16–640 ns window.
- Currents between grid points. The bench grid is six per octave, and a turn bracket cannot be narrower than two of its spacings.
- Any change to the load bank, at schematic level or extracted.
- A second window for the samples of load codes 0 to 29 inside lock intervals, as the row 5 report lists.

## Replay

From the repository root, with the pinned toolchain. Each run appends its own record and prints `wrote .../records/<record-id>.md`.

```sh
bench=sim/tuning-slope-row5 row4=sim/tuning-continuity-row4
for scale in 0.25 0.125; do
    python3 -m sim.harness.cli run $bench --point-list $row4/refine-tt-25c.txt --tmax-scale $scale \
        --backend batch --wait-for-capacity 600 --num-threads 1 --batch-workers 7 --timeout-s 900 \
        --subset-reason "Row 4 deciding endpoints at typical MOS and resistors, 25 C"
done
python3 $row4/continuity.py --check
```

`--check` rebuilds the six tables and the generated tables of this report from the row 5 records, the two runs above and the row 3 corner table, and fails if any committed file differs. `--write` rewrites them. To add runs, list their record IDs in `REFINEMENTS` in [`continuity.py`](continuity.py). When the row 5 reducer lists the same records itself, they are read once.
