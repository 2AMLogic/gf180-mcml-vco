# Top frequency of the re-centred fingered ring on its own extracted layout (issue #120)

**Row 3 is not met.** 93 of the 135 corners have a converged, stress-passing
extracted point at or above 2.5794140625 GHz. The other 42 do not, and the
supply range of DR-002 therefore stays open.

DUT: [`layout/fingered-core/`](../../layout/fingered-core/README.md) through
`klt extract --parasitics`, ngspice-47, gf180mcuD at open_pdks `f6eeac7`.
Every frequency below is extracted, not schematic. Start-up uses the 5 uA kick
(start-up without it is #124).

## Records

| Bench | Record | Step | What it covers |
|---|---|---|---|
| [`max-frequency-fingered-recentred`](../max-frequency-fingered-recentred/) | `20261231-165744-e4806b0` | 1.5625 ps | codes 0, 4, 8, 16 x five set currents, 135 corners (2700 points) |
| [`-high-codes`](../max-frequency-fingered-recentred-high-codes/) | `20261231-172507-b87a120` | 3.125 ps | codes 20 to 28 x five set currents, 125 C (1125 points) |
| `-high-codes` | `20261231-172508-b87a120` | 1.5625 ps | the same grid |
| [`-fine`](records/) | `20261231-175053-55316f6` | 0.78125 ps | five settings, 135 corners (675 points) |
| `-fine` | `20261231-175054-55316f6` | 0.390625 ps | the same grid |
| [`reference-late-counter`](../reference-late-counter/) | `20261231-164431-571aba0`, `20261231-164508-f526190` | 1.5625, 3.125 ps | counter bias on the 2.578125 GHz source |

The first two benches are surveys. Their steps are **too coarse to qualify a
point**: halving 3.125 ps moves this oscillator by about 1 MHz (median), against
DR-004's 129 kHz. Only the `-fine` pair qualifies witnesses. A 3.125 ps run of
the first bench was abandoned after a Spot interruption and left no record.

## Time step and counter bias

Between 0.78125 and 0.390625 ps the witnesses move by at most 104.9 kHz
(under 129 kHz). The late-cycle counter reads the 2.578125 GHz source as
2.578125e9 Hz (to the seven figures the record prints) at 3.125 ps and at
1.5625 ps. It was not re-run at the two finer steps.

## Result by supply

Per-corner witnesses, with code, set and delivered tail current, both readings,
their difference and the amplitude: [`WITNESSES.md`](WITNESSES.md). Temperature,
resistor and transistor corner are its row labels; windows, ratings and worst
terminal voltages of every point are in the records.

| Supply | Corners attaining (of 45) | Lowest attaining witness, finer step (GHz) | Lowest best passing sample of any corner (GHz) |
|---|---|---|---|
| 2.97 V | 35 | 2.615691 | 0.986 (`ss_res_min`, 125 C) |
| 3.30 V | 39 | 2.591068 | 1.219 (`ss_res_min`, 125 C) |
| 3.63 V | 19 | 2.586278 | 1.988 (`ss_res_min`, 125 C) |

The last column is a sample from the survey steps, not a bound: unsampled codes
and currents (17 to 19 and odd codes in particular) may do better.

## Why 42 corners do not attain

- **Loop gain at 125 C with low or typical resistors.** At codes 0 to 16 the
  ring does not oscillate there. Codes 20 to 28 restore it through more load
  resistance, but the passing samples are slower than the bound. This accounts
  for most of the corners with no sample at or above it.
- **Speed at `ss_res_max`, 2.97 V.** Best passing witnesses, code 0, 5160.637 uA
  set: 2.472382 GHz (-40 C), 2.534918 GHz (25 C), 2.551684 GHz (125 C), short by
  107.0, 44.5 and 27.7 MHz.
- **Row 7 at 3.63 V.** At the fine pair's settings, the take-off output exceeds
  the rail by some 10 uV (`vsub` 3.63001 V against 3.63 V) or switched-off PMOS
  fingers read a few microvolts of drain-bulk forward bias (`vdb_fwd` against
  1 uV). Those points fail and are not counted. Eight 3.63 V corners have a
  passing 1.5625 ps sample at or above the bound at a lower current
  (`ff_res_min` -40 and 25 C, `fs_res_min` -40 C, `res_min` -40 C, `sf_res_max`
  25 C, `sf_res_min` -40 C, `ss_res_max` 25 C, `ss_res_min` -40 C); they have no
  fine-step pair and so are not counted either.

## Limits

- DR-002: neither 2.97 V nor 3.30 V qualifies as the lower end, so the range is
  left open.
- The stress check covers Vds, Vgs, Vgd, Vdb, drain-body forward bias and the
  resistor ratings. It omits Vgb and source-body bias (#123).
- Corner maxima are not established: the frequency was still rising at the
  highest set current (5160.637 uA).
- Only the loop-tail current is recorded, not the take-off tail's.
- Tuning continuity (#121), slope (#122) and unaided start-up (#124) are not
  assessed.
- **Where to go next** (an unrecorded `--no-write` screen, not evidence): with
  1 um take-off loads in place of 1.5 um, `ss_res_max` 2.97 V read 2.67 GHz at
  -40 C and 2.74 GHz at 125 C. The take-off stage's loading of the loop looks
  like a lever on the three slow corners. The wider resistors were chosen only
  so that one current limit covers all resistors in the compact evidence form.
