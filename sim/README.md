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
```

| Command | What it does |
|---|---|
| `list` | Benches that have a `testbench/tb.json`. |
| `corner <bench> <corner>` | Runs **one** named process corner at every temperature and supply of the bench, and appends an evidence record. The record states that it is one corner, not a matrix. |
| `run <bench> [--corners ...]` | Runs the bench's corner set (or the corners named), crossed with the bench's swept design parameters when it declares any, and appends a record. A recorded run that is not the full matrix is refused unless `--subset-reason` says why. `--no-write` simulates without recording. |
| `selftest <bench>` | The negative control: runs the corners normally and once with every corner forced to typical, and fails unless the process sensitivity collapses. |
| `compare <bench> <record> <record>` | Matches two finished records of a bench point by point, from their committed raw logs, and prints each measurement's two values and the change between them. |

`--jobs` is how many points run at once and `--num-threads 1` pins each
ngspice to one thread; on a shared host take both, the second because an
OpenMP ngspice otherwise starts one thread per processor.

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
| [`upstream-typical-point`](upstream-typical-point/README.md) | the exported schematic netlist with the switched PMOS load fingers, at tt, typical resistors, 25 °C, 3.3 V | The first bench of the real oscillator (issue #5): load codes 0 and 1 over thirteen tail currents, a characterization record that is compared with the upstream author's Xyce figures. |

Neither is a design result. They exist so that the first bench of the real
oscillator (issue #5) starts from a measurement and a corner matrix that are
already verified. A bench for the oscillator follows the same shape as
`reference-oscillator`: the exported netlist named under `dut`, a fragment
that only supplies and instantiates it, and an `oscillator` block declaring
the window — the harness writes the measurement.

## What an oscillator record states

Every record of an oscillator bench carries, and every point of it shows:

- **Measurement window** — `t_start` to `t_stop`, after start-up.
- **Averaged cycles** — the number of rising zero-crossing periods averaged
  per differential output: frequency is `N / (t_(N+1) − t_1)`.
- **Maximum time step** — the deck's explicit `tran` time-step limit.
- **Differential outputs** — the `v(p) − v(n)` pairs measured.
- Per point: corner, MOS section, resistor section, temperature, supply, the
  frequency, the sustained differential amplitude (half the peak-to-peak of
  `v(p) − v(n)` in the window), the first and last crossing used, and a
  PASS / FAIL / ERROR verdict.

A point with fewer than N + 1 rising crossings after `t_start` reports no
frequency and fails; a decaying ring-down never becomes a number. The
method, its accuracy and the time step a bench should take are in
[`harness/oscillator.py`](harness/oscillator.py).

An `oscillator` block may add a `window` map, further measurements taken
over the same window — the delivered tail current of a stage, averaged — and
the time-step check is a second recorded run of the same bench with
`--tmax-scale 0.5`: that run's record states the step its decks took and the
step the manifest states, and `compare` tabulates the two records.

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
