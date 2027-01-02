# sim

Testbenches and PVT corner results (ngspice) for the MCML ring VCO. `harness/`
is the simulation harness: the generic core it was scaffolded with (see
[`harness/README.md`](harness/README.md)) plus this block's additions from
issue #3 — the resistor corner crossed with the MOS corners, the oscillator
frequency and amplitude measurement, and a command that runs one bench at one
corner — and from issue #5 — design-parameter sweeps, the time-step check and
a point-by-point comparison of two records. Results are **append-only
evidence**: a record under `sim/<slug>/records/` is never edited or deleted; a
re-run or a correction mints a new record.

## Running a bench

From `sim/`, with `ngspice` on `PATH` and the gf180mcu PDK installed where
`pdk.json` and `toolchain.json` say:

```
python3 -m harness.cli list
python3 -m harness.cli corner reference-oscillator ss_res_max
python3 -m harness.cli run reference-oscillator
python3 -m harness.cli run reference-oscillator --corners res --no-write
python3 -m harness.cli selftest corner-probe --corners res
python3 -m harness.cli run upstream-typical-point --subset-reason "<why>"
python3 -m harness.cli run upstream-typical-point --tmax-scale 0.5 --subset-reason "<why>"
python3 -m harness.cli compare upstream-typical-point <record> <record>
python3 -m harness.cli corner startup-no-kick tt --backend batch --wait-for-capacity 600
python3 -m harness.cli point coarse-code-continuity tt 25 3.3 --backend batch --num-threads 1 \
    --batch-workers 8 --wait-for-capacity 600 --evidence-form compact
```

| Command | What it does |
|---|---|
| `list` | Benches that have a `testbench/tb.json`. |
| `corner <bench> <corner>` | Runs **one** named process corner at every temperature and supply of the bench, and appends an evidence record. The record states that it is one corner, not a matrix. |
| `point <bench> <corner> <temperature> <supply>` | Runs **one** named process corner of the bench at **one** temperature and **one** supply of its manifest -- one PVT point, with the bench's sweep -- and appends an evidence record. A temperature or a supply the manifest does not hold is refused before anything runs. The record states that it is one point, not a matrix. |
| `run <bench> [--corners ...]` | Runs the bench's corner set (or the corners named), crossed with the bench's swept design parameters when it declares any, and appends a record. A recorded run that is not the full matrix is refused unless `--subset-reason` says why. `--no-write` simulates without recording. |
| `selftest <bench>` | The negative control: runs the corners normally and once with every corner forced to typical, and fails unless the process sensitivity collapses. |
| `compare <bench> <record> <record>` | Matches two finished records of a bench point by point, from their committed evidence (raw logs or the compact form's `points.txt`), and prints each measurement's two values and the change between them. |

`--jobs` is how many points run at once and `--num-threads 1` pins each
ngspice to one thread; on a shared host take both, the second because an
OpenMP ngspice otherwise starts one thread per processor.

`--backend batch` sends every deck to the Spot batch fleet as one `klt sim`
deck-list job, whose points run with the pool the request asks for
(`--batch-workers`, default 4; the harness always names it), as live jobs showed
on 2026-12-23
([klayout-tools#5332](https://github.com/2AMLogic/klayout-tools/issues/5332)).
The fleet kills a job at its whole-job ceiling, one hour, so a grid too large for
one job is run as a set: `--units-per-job N` cuts it, in grid order, into consecutive slices of
at most N points, each its own job, and one `klt sim --batch-set` invocation
submits them -- at most `--max-in-flight J` (default 4) on the fleet at
once, each waiting up to `--wait-for-capacity` seconds for capacity and
re-submitted up to `--capacity-retries R` times after a capacity refusal,
and resumed up to `--retry-interrupted R` times after the fleet reclaimed
its Spot instance -- and collects one report per slice. Size a job for the
fleet as it runs today, from a per-point time measured on the fleet at that
pool, and keep a job's points well under what an hour holds. Before
submitting, read `klt sim --list-jobs`: a fleet whose launch reservations
exceed its vCPU budget launches only a few instances, and a member that is
not launched inside `--wait-for-capacity` stays `pending` on the fleet after
the client gives it up. While
[klayout-tools#11029](https://github.com/2AMLogic/klayout-tools/issues/11029)
is open, `--capacity-retries` resubmits such a member as a new job and leaves
the first pending, so leave it at 0 and cancel by job id. A request gives
every deck the same per-deck ceiling (`DEFAULT_TIMEOUT_S`, 300 s), and a deck
that needs longer is killed there whatever the job's size, so size a job from
decks that finish inside it; the harness CLI has no option for that ceiling.
Every slice's worker must be at the
pinned PDK revision, and a job that returns no report fails the run, naming
the job and the cause. Without `--units-per-job` the grid is one job.

`--batch-workers N` is how many workers each request asks the fleet's job for
(`options.max_workers`; default 4). On 2026-12-08, on the fleet's runner of that
day (`klt` 0.10.0), deck-list jobs asked for four workers were seen `executing`
with no finished unit while the same decks asked for two finished in minutes,
and the records of `max-frequency-joined` were taken with `--batch-workers 2`.
[klayout-tools#5332](https://github.com/2AMLogic/klayout-tools/issues/5332)
(closed 2026-12-23) found those jobs slow, not stuck: ngspice thread
oversubscription, removed by `--num-threads 1`, so pass that with
`--backend batch` as well.

`--evidence-form compact` (issue #7) records a run's per-point evidence as
one file per bundle, `corners/<record-id>/points.txt`, instead of one raw
log per point: each point's measurement, `.meas` and diagnostic lines
verbatim, and its stress block as the largest value per device model and
metric with the device that printed it, which every stress check is decided
by. At the coarse-code bench that is 2.3 MB in one file against 25 MB in
1472 (the whole 135-corner matrix: about 310 MB against 3.4 GB). The record
states the form; the six records already committed hold raw logs and stay
as they are (append-only). What is kept and what is not:
[`harness/README.md`](harness/README.md#evidence-forms---evidence-form).

Before anything is simulated, the harness checks the selected corners' model
sections against the resolved library (a corner naming a section the PDK does
not define is refused), then the pins in `toolchain.json` (another PDK
revision, an older ngspice or Python is a drift, exit 3).

## The corner matrix

A process corner is a bundle of two library sections, because gf180mcu has no
global corner switch: a MOS section and a resistor section of
`libs.tech/ngspice/sm141064.ngspice`.

| Transistor corner \ Resistor corner | typical (`res_typical`) | min (`res_ff`, 800 ohm/sq) | max (`res_ss`, 1200 ohm/sq) |
|---|---|---|---|
| `tt` (section `typical`) | `tt` | `res_min` | `res_max` |
| `ff` | `ff` | `ff_res_min` | `ff_res_max` |
| `ss` | `ss` | `ss_res_min` | `ss_res_max` |
| `fs` | `fs` | `fs_res_min` | `fs_res_max` |
| `sf` | `sf` | `sf_res_min` | `sf_res_max` |

Two spellings to know:

- The library's typical MOS section is `typical`, not `tt`; the corner keeps
  the name `tt` so its artifact ids stay `tt_25c_3.30v`.
- For a resistor the library's "fast" corner is the *low* resistance. The
  corners are named for the resistance: `res_min` selects `res_ff` and
  `res_max` selects `res_ss`.

Corner sets: `mos` (the five transistor corners, resistors typical), `res`
(`tt`, `res_min`, `res_max`), and `mos_x_res` — all fifteen. Every set is run
at −40, 25 and 125 °C and at 3.3 V ± 10 % (2.97, 3.30, 3.63 V), so the full
matrix is 15 × 3 × 3 = 135 points.

## Design-parameter sweeps

A bench that varies the circuit, not only its environment, declares a
`sweep`: axes of levels, each crossed with every PVT point of the run into
one simulation per combination. [`upstream-typical-point`](upstream-typical-point/README.md)
sweeps a load code over thirteen tail currents at one corner.

```json
"sweep": [
  {"name": "tail_current", "values": ["64u", "128u"]},
  {"name": "load_code", "values": [{"label": "0", "params": {"bit_0": 0}}, {"label": "1", "params": {"bit_0": 1}}]}
]
```

A string level labels itself and sets the parameter named like its axis; an
object level names its label and sets several parameters (a code resolved
into the bits the DUT takes). The harness composes each level's `.param`
lines beside the manifest `params`, and a swept point's artifact id carries
one `<axis>-<label>` tag per axis (`tt_25c_3.30v_load_code-0_tail_current-64u`),
its record row one column per axis. A swept name that the fragment or a DUT
file also assigns at its top level is refused when the manifest loads:
ngspice honours the last assignment, so the sweep would not take effect
while the record claimed one.

**A full matrix here is all fifteen bundles at every temperature and
supply.** The five transistor corners alone, which the generic core calls a
full matrix, leave the resistors at typical — and the load resistors set this
oscillator's frequency. A recorded run of fewer than the fifteen is refused
without `--subset-reason`, or written by `corner` with its own justification.

## Benches

| Slug | DUT | What it is for |
|---|---|---|
| [`reference-oscillator`](reference-oscillator/testbench/tb.json) | an ideal differential source: 2.578125 GHz, 0.4 V peak to peak, 0.5 ns start-up | The measurement's self-test. Every point of the full matrix must read the known frequency within 50 ppm and the known amplitude within 0.1 %. |
| [`corner-probe`](corner-probe/testbench/tb.json) | one diode-connected NMOS and one poly resistor, each at 10 µA | The negative control. It is the only bench whose result depends on the model sections a corner selects, so it is the only one that can show corner switching taking effect. |
| [`device-stress-pfet-fingers`](device-stress-pfet-fingers/testbench/tb.json) | `design/netlist/vco_core_pfet_fingers.spice` (code 0, 1.0 mA, 3.63 V) + bias mirrors (46 devices) | Whole-transient device-stress check (`t = 0` to `30 ns`, start-up and kick included, `tmax = 2.5 ps`) against GF180MCU PDK ratings for every `nfet_03v3`, `pfet_03v3` and `ppolyf_u_1k` (issue #9, DR-008). |
| [`device-stress-supply-load`](device-stress-supply-load/testbench/tb.json) | `design/netlist/vco_core_supply_load.spice` (1.5 mA, 3.63 V) + bias mirrors (26 devices) | Same whole-transient device-stress check (`t = 0` to `30 ns`, `tmax = 2.0 ps`) on the supply-load netlist variant matching the upstream layout description (issue #9, DR-008). |
| [`upstream-typical-point`](upstream-typical-point/README.md) | the exported schematic netlist with the switched PMOS load fingers, at tt, typical resistors, 25 °C, 3.3 V | The first bench of the real oscillator (issue #5): load codes 0 and 1 over thirteen tail currents, a characterization record that is compared with the upstream author's Xyce figures. |
| [`startup-no-kick`](startup-no-kick/README.md) | the same netlist, with the kick removed: a supply ramp and a supply-scaled asymmetry (1 µA nominal), or each of the four latched initial conditions of the two stages | Start-up without the kick at every corner (issue #10): three load codes and three tail currents from five starts, one record per transistor × resistor corner; a point that does not reach sustained oscillation is recorded and fails the `clk_sustained` check. |
| [`max-frequency-pfet-fingers`](max-frequency-pfet-fingers/README.md) | `design/netlist/vco_core_pfet_fingers.spice` at load code 0 + bias mirrors (46 devices) | Maximum oscillation frequency at every corner of the matrix (issue #6), schematic level: nine tail currents from 64 µA to 2048 µA swept upward at each of the 135 corners; the top of a corner is read off its points that sustain the oscillation inside the PDK ratings. |
| [`max-frequency-supply-load`](max-frequency-supply-load/README.md) | `design/netlist/vco_core_supply_load.spice` + bias mirrors (26 devices) | The same measurement on the supply-load netlist variant (issue #6), with fifteen tail currents to 8192 µA and a 2.403846153 ps step because that netlist is faster; the two benches differ in the fingers alone. |
| [`coarse-code-continuity`](coarse-code-continuity/README.md) | `design/netlist/vco_core_pfet_fingers.spice` + bias mirrors (46 devices) | Coarse-code overlap and tuning-slope sign at every corner (issue #7), schematic level: every load code from 0 to 31 over 46 tail currents at six points per octave from 8 µA to 1024 µA, one record per PVT corner; from each record `diagnostics/tuning_continuity.py` reads each code's lock ranges, where the slope changes sign, and the gaps between the codes. |
| [`max-frequency-extracted`](max-frequency-extracted/README.md) | [`layout/upstream-extraction/tt_um_mcml_vco.extracted.spice`](../layout/upstream-extraction/README.md): the upstream GDS through `klt extract --parasitics` at the pinned `klt`, renamed for ngspice (68 devices, 277 R, 45 C, 30 coupling C) | The same sweep and measurement on the upstream layout as extracted (issue #8): fifteen tail currents at each of the 135 corners. No point sustains the oscillation, because the layout's loop loads and cross-coupled gates sit on metal-1 islands no via joins to the drain nodes; the comparison with the schematic bench is in its README. |
| [`max-frequency-joined`](max-frequency-joined/README.md) | [`layout/joined-loop-nodes/tt_um_mcml_vco.extracted.spice`](../layout/joined-loop-nodes/README.md): the upstream GDS with its eight open loop nodes closed by via-1s, through `klt extract --parasitics` at the pinned `klt`, renamed for ngspice (68 devices, 277 R, 37 C, 17 coupling C) | The same sweep and measurement on the first extracted netlist in this repository that is the supply-load ring (issue #43): fifteen tail currents at each of the 135 corners, one record per transistor × resistor bundle. Its README tabulates the schematic's top frequency against the joined netlist's at every corner, and states the worst corner's margin. |
| [`max-frequency-fingered-recentred`](max-frequency-fingered-recentred/testbench/tb.json) | [`layout/fingered-core/`](../layout/fingered-core/README.md): the re-centred fingered ring drawn and extracted here (172 devices) | Extracted survey (issue #120): load codes 0, 4, 8, 16 over five tail currents at 135 corners. |
| [`max-frequency-fingered-recentred-high-codes`](max-frequency-fingered-recentred-high-codes/testbench/tb.json) | as above | Codes 20 to 28 at 125 C (issue #120). |
| [`max-frequency-fingered-recentred-fine`](max-frequency-fingered-recentred-fine/README.md) | as above | Converged witnesses at 0.78 and 0.39 ps on layout revision 1: 93 of 135 corners are candidates under the recorded checks; **none is shown to attain row 3** (DR-008 evidence is incomplete, and one replayed candidate exceeds the gate-to-bulk rating). This revision leaves row 3 open. |
| [Revision 2 survey](top-frequency-rev2/) | [Revision 2](../layout/fingered-core/) | 135 corners at code 0 with all MOS terminal pairs and both body junctions. |
| [Row 3 operating points](top-frequency-row3/) | [Separately fed fingered ring](../layout/row3-core/) | Per-corner settings, maximum-step pairs and whole-transient stress margins. |
| [`reference-late-counter`](reference-late-counter/testbench/tb.json) | the ideal source of `reference-oscillator` | Bias of the late-cycle counter at that window (issue #120). |
| [Row 5 tuning-slope samples](tuning-slope-row5/) | [Separately fed fingered ring](../layout/row3-core/) | Every load code over tail current (issue #122): screens, maximum-step pairs, lock intervals and whole-transient stress margins. One of the 45 DR-003 combinations is sampled at each rail. |
| [Row 4 tuning continuity](tuning-continuity-row4/) | as above | The row 5 lock-interval spans merged at each PVT point and compared between adjacent load codes (issue #121). The report gives the components, checks the top component against 2.578125 GHz and 1.25 GHz, and identifies overlaps, gaps and unresolved comparisons. It reduces the row 5 records, the row 3 corner table and the row 5 bench runs taken at its deciding endpoints. One of the 45 DR-003 combinations is measured at each rail. |
| [`tuning-slope-row5-long`](tuning-slope-row5-long/testbench/tb.json) | as above | The same bench over a 16–80 ns window, for codes whose late periods do not fit three to the final quarter of 16–40 ns. Reported with the row 5 samples. |
| [`reference-late-counter-long`](reference-late-counter-long/testbench/tb.json) | the ideal source of `reference-oscillator` | Bias of the late-cycle counter over the 16–80 ns window (issue #122). |
| [`tuning-slope-row5-xlong`](tuning-slope-row5-xlong/testbench/tb.json), [`tuning-slope-row5-settle`](tuning-slope-row5-settle/testbench/tb.json) | as above | The same bench over 16–160 ns and 16–640 ns windows, for onset settings whose late amplitude is still growing or decaying in the shorter windows. Reported with the row 5 samples. |
| [`reference-late-counter-xlong`](reference-late-counter-xlong/testbench/tb.json), [`reference-late-counter-settle`](reference-late-counter-settle/testbench/tb.json) | the ideal source of `reference-oscillator` | Bias of the late-cycle counter over the 16–160 ns and 16–640 ns windows (issue #122). |
| [`reference-four-phase`](reference-four-phase/testbench/tb.json) | an ideal four-phase source at 2.578125 GHz with stated offsets between and within its two pairs | The phase measurement's self-test (issue #63): each offset is recovered within 0.01°, with the second pair after the first and before it. |
| [`quadrature-supply-load`](quadrature-supply-load/README.md) | `design/netlist/vco_core_supply_load.spice` + bias mirrors (26 devices) | Edge spacing of the four outputs (issue #63): quadrature error between the pairs and 180° error within each, at the typical point and the worst top-frequency corner, with a 5 fF negative control. Characterization, no bound. Its README also reports the joined and mismatch benches below. |
| [`quadrature-joined`](quadrature-supply-load/README.md) | `layout/joined-loop-nodes/tt_um_mcml_vco.extracted.spice` (68 devices) | The same measurement on the joined extracted netlist (issue #63). |
| [`quadrature-mismatch-supply-load`](quadrature-supply-load/README.md) | as `quadrature-supply-load`, with NMOS local mismatch on, seeds 1 to 100 | Spread of the same figures at the typical point (issue #63), seeds 1 to 100 at the manifest's time step and at half of it. Every sample sustains the oscillation and passes the stress check. Characterization, no bound. Resistor mismatch is not modeled by the PDK. |

`reference-oscillator` and `corner-probe` are harness self-tests, not design
results. `upstream-typical-point` is the first frequency characterization of
the oscillator (issue #5): one corner, load code against tail current, with
the stress check at every point, compared in
[its README](upstream-typical-point/README.md) with the upstream author's
Xyce figures. The device-stress benches are schematic-level checks of the exported
upstream netlists at the highest supply (`3.63 V`) and chosen bounding tail
currents (1.0 mA and 1.5 mA programmed; not measured peak-frequency points: those are the
`max-frequency-*` benches', where a corner's top lies between 512 µA and 8192 µA set). The two
`max-frequency-*` benches (issue #6) sweep the tail current upward at every corner of the
matrix on each committed netlist and carry the stress block at every point.
`max-frequency-extracted` (issue #8) does the same on the upstream layout as
extracted and carries its own `stress` block over all 68 extracted devices, as
DR-008 asks of a later maximum-frequency bench; any later one must do the same
or cite a passing stress record at the same operating point via
`evidence.stress_record`. `max-frequency-joined` (issue #43) does the same on
the joined layout, over the same 68 devices on the nets its vias give them.
The `coarse-code-continuity` bench (issue #7) sweeps every load code at all
135 corners, one record per corner; [its README](coarse-code-continuity/README.md)
states which corners, and what the records say about each code's lock range and the gaps
between the codes.

Each of the seven schematic benches names its DUT's stress device table instead of carrying a
copy (issue #27): `design/netlist/vco_core_pfet_fingers.devices.json` (46 devices)
for the five benches on the fingered netlist and
`design/netlist/vco_core_supply_load.devices.json` (26 devices) for the two on the
supply-load one, as `"stress": {"devices": "<repository path>"}`. A test checks
each table against its netlist's own device cards, terminals included, so a new
bench gains the block with one line and a table cannot drift from the netlist.
The two on the extracted tiles, as drawn and joined, each read a DUT no
other bench reads, so each table sits inline in its manifest, as
`python3 layout/extract_upstream.py --stress-block` writes it from the DUT
(`--out-dir layout/joined-loop-nodes` for the joined tile); one test per bench
holds the two equal and the coverage test holds each table to its DUT's own
device cards the same way.

## Device stress ratings and evidence (issue #9)

### Electrical limits and operating temperatures

The [stress checks](harness/stress.py) use the [pinned gf180mcuD installation](toolchain.json)
(open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`). Its `.config/nodeinfo.json`
identifies [gf180mcu-pdk `a897aa30`][pdk-docs] and the [primitive models
`b6866b82`][pdk-models] (`sm141064.ngspice`, YI-141-SM064 rev 9).
The published revision histories end at [Design Manual (DRM) rev 13][drm-rev], [Electrical Parameters Specification (EP) rev 10][ep-rev]
and [LV Model Reference Guide rev 9][lv-rev].

| DR-001 device | Electrical limits applied over the full transient | Operating temperature rating and sources checked |
|---|---|---|
| `nfet_03v3` | All six absolute terminal-pair voltages ≤ 3.63 V. Vb − Vd and Vb − Vs ≤ 0 V. [DRM §§14.1.2, 14.1.4.1–2][chip], [§14.3][latch] and [§14.3.3][latch-special]. | **Unresolved.** [DRM §14.1.1][chip] gives chip guidance. [EP §1.0, NCH][lv-ep] gives leakage at 25 °C. [LV §1.4.1][mos] and [§2.1][mos-temp] identify the NMOS and its model extraction temperatures. |
| `pfet_03v3` | All six absolute terminal-pair voltages ≤ 3.63 V. Vd − Vb and Vs − Vb ≤ 0 V. [DRM §§14.1.2, 14.1.4.1–2][chip], [§14.3][latch] and [§14.3.3][latch-special]. | **Unresolved.** [DRM §14.1.1][chip] gives chip guidance. [EP §1.0, PCH][lv-ep] gives leakage at 25 °C. [LV §1.4.1][mos] and [§2.1][mos-temp] identify the PMOS and its model extraction temperatures. |
| `ppolyf_u_1k` | Absolute drop (`Vres`) and peak absolute terminal-to-substrate voltage (`Vsub`) ≤ 3.63 V, applying [DRM §14.1.2][chip] to the 3.3 V area. Peak absolute current per drawn width ≤ 1.0 mA/µm ([DRM §10.3, HRES.11][hres]). | **Unresolved.** [DRM §14.1.1][chip] gives chip guidance. [EP §6.1A][poly-ep] gives a temperature coefficient. [LV §1.4.4][poly] identifies the resistor and [§§4.0–4.2][poly-model] describe its temperature dependence. |

[DRM §14.1.1][chip] describes −40 °C to 125 °C as a typical circuit design
range and flags hot-carrier degradation below 0 °C (R-QR-MI-008). The
150 °C junction limit in §14.1.3 applies to burn-in. Neither section specifies
operating endpoints for these devices. The [MOS models][mos-temp] use DC data
at −40, 25 and 125 °C. The [resistor model data][poly-temp] span 11 discrete
temperatures from −40 to 175 °C.

**The intersection of the three rated operating ranges is unknown.** The
[extracted ring simulations](top-frequency-row3/corners.csv) cover all three
DR-003 test temperatures. Neither simulation nor model characterization
qualifies the devices for operation over that envelope. See [DR-013](../spec/decision-records/DR-013-temperature-and-stress-evidence.md).

The [row 3 bench](top-frequency-row3/testbench/tb.json) uses `all_terminal_pairs`
to check Vds, Vgs, Vgd, Vgb, Vdb, Vsb and both signed junction biases. It
applies the 3.3 V supply limit with 10 % tolerance and the thin-oxide DC
gate limit throughout start-up and switching. The breakdown values in
[EP §5.4][oxide] and [§5.5][junction] do not set operating limits. The earlier schematic runs below
checked Vds, Vgs, Vgd, Vdb and drain-to-body forward bias on MOS devices.

[pdk-docs]: https://github.com/google/gf180mcu-pdk/tree/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs
[pdk-models]: https://github.com/fossi-foundation/globalfoundries-pdk-libs-gf180mcu_fd_pr/blob/b6866b82e2bd560a29f3576c19106ff7b8b41b10/models/ngspice/sm141064.spice#L15-L78
[drm-rev]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/physical_verification/design_manual/tables_clear/01_Document_rev2_3_4.csv
[ep-rev]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/spice/elec_specs/tables_clear/9_Appendix.csv
[lv-rev]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/model_parameters/LV/tables_clear/00_rev.csv
[chip]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/physical_verification/design_manual/drm_14_1.rst
[latch]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/physical_verification/design_manual/drm_14_3.rst
[latch-special]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/physical_verification/design_manual/drm_14_3_3.rst
[lv-ep]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/spice/elec_specs/tables_clear/1_Low_Voltage_Devices.csv
[mos]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/model_parameters/LV/tables_clear/03_MOSFETs.csv
[mos-temp]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/model_parameters/LV/LV_2_1.rst
[hres]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/physical_verification/design_manual/tables_clear/33_ANALOG_DEVICE3_84.csv
[poly-ep]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/spice/elec_specs/tables_clear/6_Passive_Elements1.csv
[poly]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/model_parameters/LV/tables_clear/06_Resistors.csv
[poly-model]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/model_parameters/LV/LV_4.rst
[poly-temp]: https://github.com/fossi-foundation/globalfoundries-pdk-libs-gf180mcu_fd_pr/blob/b6866b82e2bd560a29f3576c19106ff7b8b41b10/models/180MCU_SPICE_DATA_clean/gf180mcu_data/RES_r/ppolyf_u_1k_res_temp_meas.csv
[oxide]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/spice/elec_specs/elec_specs_5_4.rst
[junction]: https://github.com/google/gf180mcu-pdk/blob/a897aa30369d3bcec87d9d50ce9b01f320f854ef/docs/analog/spice/elec_specs/elec_specs_5_5.rst

### Schematic stress records

Per-corner schematic stress records at `3.63 V` across `−40, 25, 125 °C`
(all **PASS**, whole transient `0` to `30 ns` including start-up and kick):

| Variant / operating point | Corner | Worst `\|Vds\|` (V) | Worst `\|Vgs\|` (V) | Worst `\|Vdb\|` (V) | Worst `\|Vres\|` (V) | Worst `\|Ires\|` (mA) | Record |
|---|---|---|---|---|---|---|---|
| `vco_core_pfet_fingers` (code 0, 1.0 mA) | `ff_res_min` | 3.110 | 3.630 | 3.403 | 2.707 | 0.574 | [`20261205-105351-6e3c417`](device-stress-pfet-fingers/records/20261205-105351-6e3c417.md) |
| `vco_core_pfet_fingers` (code 0, 1.0 mA) | `ff_res_max` | 2.952 | 3.630 | 3.167 | 3.056 | 0.457 | [`20261205-105447-86fad08`](device-stress-pfet-fingers/records/20261205-105447-86fad08.md) |
| `vco_core_pfet_fingers` (code 0, 1.0 mA) | `ss_res_min` | 3.436 | 3.630 | 3.609 | 2.696 | 0.496 | [`20261205-105543-481ea15`](device-stress-pfet-fingers/records/20261205-105543-481ea15.md) |
| `vco_core_pfet_fingers` (code 0, 1.0 mA) | `ss_res_max` | 3.358 | 3.630 | 3.505 | 3.046 | 0.409 | [`20261205-105639-bb63052`](device-stress-pfet-fingers/records/20261205-105639-bb63052.md) |
| `vco_core_pfet_fingers` (code 0, 1.0 mA) | `tt` | 3.239 | 3.630 | 3.448 | 2.916 | 0.482 | [`20261205-105736-8f2117c`](device-stress-pfet-fingers/records/20261205-105736-8f2117c.md) |
| `vco_core_supply_load` (1.5 mA) | `ff_res_min` | 2.674 | 2.104 | 2.853 | 3.153 | 0.867 | [`20261205-105840-4ce4f90`](device-stress-supply-load/records/20261205-105840-4ce4f90.md) |
| `vco_core_supply_load` (1.5 mA) | `ff_res_max` | 2.591 | 1.987 | 2.709 | 3.324 | 0.646 | [`20261205-105937-a1e90ed`](device-stress-supply-load/records/20261205-105937-a1e90ed.md) |
| `vco_core_supply_load` (1.5 mA) | `ss_res_min` | 2.991 | 2.365 | 3.147 | 3.116 | 0.846 | [`20261205-110032-af5d937`](device-stress-supply-load/records/20261205-110032-af5d937.md) |
| `vco_core_supply_load` (1.5 mA) | `ss_res_max` | 2.943 | 2.281 | 3.028 | 3.298 | 0.634 | [`20261205-110128-33e4191`](device-stress-supply-load/records/20261205-110128-33e4191.md) |
| `vco_core_supply_load` (1.5 mA) | `tt` | 2.818 | 2.191 | 2.943 | 3.243 | 0.736 | [`20261205-110223-adec5eb`](device-stress-supply-load/records/20261205-110223-adec5eb.md) |

Key margins at `3.63 V`: on `vco_core_pfet_fingers`, every switched PMOS finger
(`XM9`–`XM18`) sits at `|Vgs| = 3.630 V` (0.000 V margin to the DRM §14.1.4.2
thin-oxide gate DC rating) when on, and the take-off NMOS pair (`XM6`/`XM7`)
reaches `|Vdb| = 3.609 V` (0.021 V margin) at `ss_res_min`, `125 °C`. On
`vco_core_supply_load`, `XR1`/`XR2` reach `0.867 mA` at `ff_res_min`, `125 °C`
(0.133 mA margin to `HRES.11`). Every drain-bulk junction stays reverse-biased
(`Vdb_fwd <= -0.059 V`) across all corners.

The forward-bias check compares against the rating plus 1 µV, ngspice's own
voltage tolerance ([`harness/stress.py`](harness/stress.py),
`FORWARD_BIAS_TOLERANCE_V`, issue #10): a transient that starts from an
unpowered circuit has every junction at 0 V bias in its operating point,
which the solver leaves at ±10⁻¹³ V, either sign. The rating is unchanged
and no record above is affected; records written since state the limit as
`max=1e-06` on those checks.

At schematic level the top frequency of every corner is now recorded (issue #6:
[`max-frequency-pfet-fingers`](max-frequency-pfet-fingers/README.md) and
[`max-frequency-supply-load`](max-frequency-supply-load/README.md)). The worst corner reads
2.5670 GHz on the supply-load netlist (−0.5 % against the 2.5794 GHz target)
and 1.3183 GHz on the fingered netlist (−48.9 %). The original upstream extraction
([`max-frequency-extracted`](max-frequency-extracted/README.md), issue #8) does
not sustain oscillation at any corner, because as drawn its loop loads and
cross-coupled gates are cut off from the drain nodes. Each stress record above also
records the sustained frequency and differential amplitude at its exact operating point.

### Stress margins on the extracted fingered ring

On the [row 3 extraction](../layout/row3-core/README.md), one [setting](top-frequency-row3/settings.txt)
per corner passes all 788 checks at both accepted steps over 0–41 ns,
including start-up and the kick. With the loop current set to 5160.637 µA,
the bench uses code 0 at 96 corners, code 8 at 14 and code 12 at one. The
other 24 use code 8 at 2048 µA, all at 3.63 V. Take-off set current is one tenth
of loop set current. [DR-013](../spec/decision-records/DR-013-temperature-and-stress-evidence.md#extracted-row-3-settings)
links the step pairs and per-device results. These points alone do not
establish stress compliance across a tuning interval.

Run `python3 sim/top-frequency-row3/qualify.py --check` from the root to
rebuild and verify [corners.csv](top-frequency-row3/corners.csv).
Group by `rail_V`, count `qualified` rows and take each margin column's
minimum. Each row already takes the worst device over both accepted logs
(`coarse_log` and `fine_log`), excluding rejected `prior_*` steps.

| Check | 2.97 V | 3.30 V | 3.63 V |
|---|---:|---:|---:|
| Passing settings | 45/45 | 45/45 | 45/45 |
| Vds margin (mV) | 981.145 | 674.151 | 494.117 |
| Vgs margin (mV) | 1022.301 | 756.048 | 478.377 |
| Vgd margin (mV) | 1022.943 | 756.814 | 479.055 |
| Vgb margin (mV) | 677.585 | 344.257 | 32.322 |
| Vdb margin (mV) | 896.121 | 613.622 | 368.674 |
| Vsb margin (mV) | 1633.079 | 1472.540 | 1150.017 |
| Drain forward-bias margin (µV) | 84.957 | 73.776 | 126.925 |
| Source forward-bias margin (µV) | 0 | 0 | 0 |
| Resistor drop margin (mV) | 1780.536 | 1555.943 | 1409.926 |
| Terminal-to-substrate margin (mV) | 668.653 | 337.006 | 16.015 |
| Current density margin (mA/µm) | 0.231440 | 0.131963 | 0.091488 |

At 3.63 V, code 0 and 5160.637 µA set, slow MOS with maximum resistors
gives the smallest terminal-to-substrate margin on the well feed
[XM95 at −40 °C](top-frequency-row3/corners/20270101-002038-ed7cfe9/ss_res_max_-40c_3.63v_tail_current-5160.637u-code0.log)
and the smallest gate-to-bulk margin on [XM92 at 25 °C](top-frequency-row3/corners/20270101-002038-ed7cfe9/ss_res_max_25c_3.63v_tail_current-5160.637u-code0.log).
[XM100 at −40 °C with minimum resistors](top-frequency-row3/corners/20270101-001429-74b9ab3/ss_res_min_-40c_3.63v_tail_current-5160.637u-code0.log)
sets the smallest current density margin. Forward-bias margins use the physical
0 V limit. A tied source and body have zero margin. The harness's 1 µV
solver tolerance adds no headroom.

## What an oscillator record states

Every record of an oscillator bench carries, and every point of it shows:

- **Measurement window** — `t_start` to `t_stop`, after start-up.
- **Averaged cycles** — the configured count N. For M periods between the
  first and last crossings used, frequency is `M / (t_last − t_first)`.
- **Maximum time step** — the deck's explicit `tran` time-step limit.
- **Differential outputs** — the `v(p) − v(n)` pairs measured.
- Per point: corner, MOS section, resistor section, temperature, supply, the
  frequency, differential half peak-to-peak amplitude, the first and last
  crossing used, and a PASS / FAIL / ERROR verdict.

A point with fewer than N + 1 rising crossings after `t_start` reports no
frequency. The method, its accuracy and the time step a bench should take are in
[`harness/oscillator.py`](harness/oscillator.py).

An `oscillator` block may add a `window` map, further measurements taken
over the same window — the delivered tail current of a stage, averaged — and
the time-step check is a second recorded run of the same bench with
`--tmax-scale 0.5`: that run's record states the step its decks took and the
step the manifest states, and `compare` tabulates the two records.

**A missing oscillation, recorded rather than failed** (issue #10). By
default a point without `cycles + 1` rising crossings in its window fails. A
bench whose question is whether the circuit oscillates declares
`"sustained": {"min_amplitude": "1m"}` in its `oscillator` block, and the
point becomes a recorded outcome. The historical counter requires at least
`cycles + 1` rising crossings and the amplitude floor over the whole window.
With `require_late_cycle: true` in `sustained`, the bench measures a
contiguous run of two to N complete periods ending at the last rising
crossing in the final quarter. Every period of the
run must meet the amplitude floor and be settled in duration and amplitude.
The bench checks the last edge's recency and reports amplitude over the
whole quarter. [DR-004](../spec/decision-records/DR-004-top-oscillation-frequency.md)
When `<o>_sustained` reads 0, `<o>_freq`, `<o>_t_first` and `<o>_t_last`
read −1 while `<o>_vdiff_amp` still states the amplitude. The crossings are
counted on a copy of the signal padded beyond the window, and the `(cycles +
1)`-th crossing's time says whether it lies inside the window
([`harness/oscillator.py`](harness/oscillator.py)). Whether a 0 fails the
record is the manifest's own `checks` to say. Beside it, a `startup` block
(`{"t90_fraction": 0.9}`, [`harness/startup.py`](harness/startup.py)) adds
`<o>_t90`, the time after `t = 0` at which the output's magnitude first
reaches the declared fraction of its settled amplitude (−1 s where the
oscillation is not sustained), and `<o>_dc`, the direct component left in
the output over the window.

## What a four-phase record adds

A bench with a `phase` block on top of its `oscillator` block (issue #63) also
reports the spacing of the two differential pairs' edges and of the two legs
within each pair. The edge definitions, thresholds, sign convention and the
value that stands for "no figure" (-999, at a point that does not sustain the
oscillation) are in [`harness/phase.py`](harness/phase.py) and repeated in
every record. A sweep axis named `mismatch_seed` makes the harness write
`.option seed=N` into each deck; the fragment switches the PDK's mismatch on.

## Pins

[`toolchain.json`](toolchain.json): the open_pdks revision of the PDK
(`open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`, as `SOURCES` spells
it), ngspice ≥ 47, Python ≥ 3.10. A run on anything else is refused unless
`--allow-toolchain-drift` is given, and the override is recorded.

## Tests

```
npm test                                   # or, from the repository root:
python3 -m unittest discover -s sim/tests -t sim/tests
```

The unit tests need neither the PDK nor ngspice. The integration tests in
`test_cli.py` run the real benches against the pinned PDK and are skipped
when it is not installed.
