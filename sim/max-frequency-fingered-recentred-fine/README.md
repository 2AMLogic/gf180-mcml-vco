# Top frequency of the re-centred fingered ring on its own extracted layout (issue #120)

**Row 3 is not met, and no corner is shown to attain it.** 93 of the 135
corners are *candidates*: they have a converged extracted point at or above
2.5794140625 GHz that passes the checks the records ran. Those checks are not
the whole of DR-008. The other 42 corners have no such point. The supply range
of DR-002 stays open.

DUT: **layout revision 1** of
[`layout/fingered-core/`](../../layout/fingered-core/README.md) through
`klt extract --parasitics`, ngspice-47, gf180mcuD at open_pdks `f6eeac7`
(extracted netlist sha256 `dd33c9b66c51256905e835d819d997db5961431ee04f98df155f0b7053980fde`,
frozen under each record's `corners/<id>/frozen/`). The layout now in the tree
is revision 2, which **none of these records measured**; see the layout README.
Every frequency below is extracted, not schematic. Start-up uses the 5 uA kick
(start-up without it is #124).

## No corner is shown to attain row 3

The stress check in these records omits Vgb and source-body bias (#123), and
the omission matters. In the PR #127 review, a replay of one candidate
(`typical` MOS, `res_typical`, 25 C, 3.63 V, code 0, 5160.637 uA set,
0.390625 ps, ngspice-47: 3.4104974716 GHz, 0.62615 V amplitude) measured
**3.6300477457 V** peak gate-to-bulk on XM147, above the 3.63 V rating, and the
same peak at 0.78125 ps. That setting **fails**, although the records mark it
PASS. It is a review replay, not a record in this tree. The other candidates
have not been checked for Vgb or source-body stress either way; #123 owns that
campaign. Row 3 attainment is reserved for points with complete DR-008
evidence.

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

| Supply | Candidate corners (of 45) | Lowest candidate, finer step (GHz) | Corners with a sustained PASS survey sample | Lowest of their best samples (GHz) | Corners with no such sample |
|---|---|---|---|---|---|
| 2.97 V | 35 | 2.615691 | 38 | 2.472293 (`ss_res_max`, -40 C) | 7, all 125 C: `ff_res_min`, `fs_res_min`, `sf_res_min`, `sf`, `ss_res_min`, `ss`, `res_min` |
| 3.30 V | 39 | 2.591068 | 39 | 2.590967 (`ss_res_max`, -40 C) | 6, all 125 C: `ff_res_min`, `fs_res_min`, `sf_res_min`, `ss_res_min`, `ss`, `res_min` |
| 3.63 V | 19 | 2.586278 | 28 | 1.988112 (`ss_res_min`, 125 C) | 17: `ff_res_min`, `fs_res_min`, `sf_res_min`, `res_min` 125 C; `ff_res_max`, `fs_res_max` -40 and 25 C; `ff`, `fs`, `sf`, `ss`, `tt` -40 C; `sf_res_max`, `ss_res_max` -40 C; `res_max` -40 and 25 C |

The survey columns come from
[`diagnostics/survey_summary.py`](diagnostics/survey_summary.py): only samples
with a sustained oscillation and verdict PASS count. They are samples from the
survey steps, not bounds: unsampled codes and currents (17 to 19 and odd codes
in particular) may do better.

## Why 42 corners are not candidates

- **125 C with low or typical resistors.** Many of these corners do not sustain
  an oscillation at the low codes: the broad survey shows a sustained
  oscillation at a sampled code from 0 to 16 in only 12 of the 30, among them
  typical MOS and resistors at 3.30 V and code 0. Codes 20 to 28 restore
  oscillation in more of them through more load resistance, but the passing
  samples are slower than the bound, and some corners have no passing sample.
- **Speed at `ss_res_max`, 2.97 V.** Best passing witnesses, code 0, 5160.637 uA
  set: 2.472382 GHz (-40 C), 2.534918 GHz (25 C), 2.551684 GHz (125 C), short by
  107.0, 44.5 and 27.7 MHz. These are revision 1 figures; the routing defect
  fixed in revision 2 loaded the loop.
- **Row 7 at 3.63 V.** At the fine pair's settings, a take-off load resistor's
  terminal-to-substrate voltage exceeds the rating by some 10 uV (`vsub`, the
  larger of the two terminals' peaks, 3.63001 V against 3.63 V) or switched-off
  PMOS fingers read a few microvolts of drain-bulk forward bias (`vdb_fwd` against
  1 uV). Those points fail and are not counted. In a review replay of one of
  them (typical, -40 C, code 0, 5160.637 uA set, 0.390625 ps; not re-run here)
  XM169's local VDD terminal reached 3.6300155663 V to substrate while its
  clock terminal peaked at 2.739 V, and every clock pin stayed below 2.74 V.
  Which terminal peaked at the other failing points was not measured. Eight 3.63 V corners have a
  passing 1.5625 ps sample at or above the bound at a lower current
  (`ff_res_min` -40 and 25 C, `fs_res_min` -40 C, `res_min` -40 C, `sf_res_max`
  25 C, `sf_res_min` -40 C, `ss_res_max` 25 C, `ss_res_min` -40 C); they have no
  fine-step pair and so are not counted either.

## Limits

- **All frequencies here are of layout revision 1.** Revision 2 corrects a
  router defect and has not been swept. No figure above may be quoted for it.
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
