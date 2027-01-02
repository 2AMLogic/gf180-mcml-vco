# sim-harness-core

The generic ~40% of an analog canary's `sim/` harness — PDK resolution, the
classic five-corner MOS sweep, fragment-based ngspice deck composition, and
append-only evidence recording. Scaffolded by `everyblock/scaffold.sh` into
`sim/harness/` for the `analog` and `mixed-signal` variants (block and chip
kind alike), so a new canary starts from working generic mechanics instead
of re-deriving the split between generic and block-specific by hand-reading
an existing canary's `sim/harness/` package end to end.

**Do not fork or vendor a sibling canary's harness wholesale.** Read one for
reference — `2AMLogic/gf180-sar-adc`'s `sim/harness/` is the implementation
this package was distilled from — but this package *is* the generic core
already extracted from that reading. Extend it in place per block; don't
re-derive it.

**This block's extensions are in place** (gf180-mcml-vco, issue #3), each
through the extension point the core documents: the resistor family crossed
with the MOS corners (`corners.py`), the oscillator measurement and the
`derive` hook it is generated through (`oscillator.py`, `testbench.py`), the
validated evidence fields every oscillator record carries (`evidence.py`),
the `dut` key and the corner-reporting record layout (`testbench.py`,
`runner.py`, `report.py`), and the `corner` command (`cli.py`). What a user
sees of all this is in [`../README.md`](../README.md).

## What's here

| Module | Generic core covers |
|---|---|
| `pdk.py` | PDK discovery: env var / `PDK_ROOT` / `sim/pdk.local.json` / `sim/pdk.json` / built-in search-root resolution order. PDK name, variant scheme, and model-file paths come from `sim/pdk.json` (block-authored config, not part of this package) rather than being hardcoded. |
| `corners.py` | The block's corner matrix: the classic five MOS corners, each a bundle of a MOS section (`typical`/`ff`/`ss`/`fs`/`sf` — note the spelling) and a resistor section (`res_typical`/`res_ff`/`res_ss`), the resistor-only corners `res_min`/`res_max` and the fifteen-combination set `mos_x_res` (`FULL_MATRIX_BUNDLES`). Plus the PVT-grid arithmetic (`Corner`, `PvtPoint`, `build_grid`, `supply_points`, `resolve_corners`), the `sabotage()` negative control and `missing_sections()` (the pre-run check of a corner's sections against the library). Issue #5 added the design-parameter sweep: `SweepAxis`, `SweepValue` and `expand_sweep()` cross a bench's swept levels with the PVT grid, one `PvtPoint` (with a `sweep` of levels, and an artifact id that says so) per combination. |
| `toolchain.py` | Toolchain pin/drift checking against `sim/toolchain.json` (PDK version, ngspice floor, Python floor). Fully generic already — no block-specific content. |
| `oscillator.py` | **Block-specific.** The averaged zero-crossing frequency and the sustained differential amplitude, generated from one `oscillator` manifest block: the deck's `meas` lines, the named measurements (`<o>_freq`, `<o>_vdiff_amp`, `<o>_t_first`, `<o>_t_last`) and the evidence fields. Its module docstring is the method definition, with the accuracy measured on ngspice-47 and the time step a bench should take. Issue #5 added the block's `window` map (further `meas` over the same window) and the `tmax_scale` of `derive()` -- the time-step check, a second run of the bench with the maximum step scaled. Issue #10 added the optional `sustained` sub-block: a missing oscillation recorded (`<o>_sustained` 0, the frequency and crossing times −1) instead of a failed point, the crossings counted on a copy of the signal padded beyond the window. |
| `startup.py` | **Block-specific.** Start-up time and latch detector generated from one `startup` manifest block (`{"t90_fraction": 0.9}`, issue #10), on an `oscillator` block that declares `sustained`: per output `<o>_t90`, the time after `t = 0` at which the output's magnitude first reaches the declared fraction of its settled amplitude (−1 s where the oscillation is not sustained; the crossing is looked for at a level the padding certainly crosses when it is not), and `<o>_dc`, the direct component over the window. Enforces `tstart == 0`. |
| `stress.py` | **Block-specific.** Whole-transient per-device stress checks (issue #9, DR-008) generated from one `stress` manifest block, plus the authoritative GF180MCU PDK ratings and document sources (`PDK_RATINGS`) for `nfet_03v3`, `pfet_03v3` and `ppolyf_u_1k`. Enforces `tstart == 0` so start-up and the kick pulse are never skipped, derives `vecmax` terminal-pair voltage and `HRES.11` resistor-current checks, and drives the per-device stress tables rendered by `report.py`. Issue #27 let `stress.devices` name a committed JSON table file (one per DUT netlist, `design/netlist/<netlist>.devices.json`) instead of carrying the array inline; the entries are validated the same way, and the file is the hook's input file. Issue #7 added `compact_groups()`, the map a point's stress block is reduced by in the compact evidence form (each stress measurement to its device model and metric), which refuses any stress check that is not a `max` check and, since issue #122, leaves a group of one model and metric whose devices have different limits out of the map, so that its lines stay per device. |
| `testbench.py` | The `tb.json` manifest schema: netlist-fragment discipline (forbidden directives and reserved PVT parameter names the harness owns), `checks` validation, `netlist_provenance` semantics. Two generic additions made for this block: the `dut` key (netlist files composed ahead of the fragment, frozen and snapshotted with it, held to the fragment's discipline) and the `derive` hook of `load()` (a block generates deck lines and measurements from one declaration; the core validates what it adds; what a hook generates for `measure`, `checks` or `evidence` it merges through `merge_generated()`, which keeps the manifest's own entries ahead of the generated ones and refuses a restated generated name in the hook's own exception class and wording). Issue #5 added the `sweep` key (design-parameter axes crossed with the PVT grid) and `swept_param_redefinitions()` (a swept name that the fragment or a DUT also assigns at its top level is refused at load). Issue #27 let a `derive` hook return the committed files it read (`InputFile`, kept on `Testbench.inputs`): resolved by the `dut` key's rules (`resolve_repo_file()`), frozen beside the fragment and named with their sha256 in the provenance like a `dut` file, never composed into a deck. |
| `runner.py` | `compose_deck()` — assembles one complete ngspice deck from a testbench fragment, the resolved PDK's models, and one PVT point's corner sections, with the `dut` netlists included ahead of the fragment (and portable `$PDK_ROOT` / staged-include mode for off-host `klt sim` `decks` runs). `run_point()`, `run_grid()` and `run_grid_batch()` execute decks locally or on the Spot batch fleet via `klt sim --backend batch` and parse measurements. With `units_per_job`, `run_grid_batch()` cuts the grid into consecutive slices, one request each, and submits them as one `klt sim --batch-set` (issue #7); every slice's worker must be at the pinned PDK revision. Issue #7 added the `compact` evidence form: `compact_block()` renders one point's ngspice output without its chatter -- the stress block reduced to the largest value per device model and metric with the device that printed it -- and `parse_compact()` reads such a file back by artifact id. |
| `evidence.py` | `BaseExtensions` — an open, unstructured evidence-record extension slot (`extra` dict + `notes`) — and this block's `OscillatorExtensions` subclass, whose named, all-or-nothing fields state every oscillator record's measurement window, averaged cycles, maximum time step and differential outputs, plus device-stress metadata and an optional `stress_record` citation. |
| `report.py` | Record-id minting (`<YYYYMMDD>-<HHMMSS>-<short-sha>`) and exclusive reservation of the record's `corners/<record-id>/` evidence bundle (raw per-point logs and composed decks, `INCOMPLETE` until the record is written), grid summaries, per-axis sensitivity, spec-check evaluation, and an append-only Markdown writer. `matrix_conformance` demands all fifteen MOS x resistor bundles; `render_markdown` is the `gf180-ldo` corner-reporting layout, plus `Device ratings and PDK sources` and `Per-device worst-case stress` sections for stress benches. A swept grid reconciles and renders by swept level too, and `compare_records()` matches two finished records of one experiment point by point from their committed evidence, raw logs or the compact form's file (`_bundle_measurements()` reads either; `write_compact_points()` writes the compact one). |
| `strict_json.py` | The `object_pairs_hook` both file loaders (`tb.json`, `toolchain.json`) decode through, refusing an object that declares the same key twice — the stdlib decoder would otherwise silently keep only the last value. `load_strict` adds the refusal of a `NaN` / `Infinity` constant in the same decode; `tb.json` and a `derive` hook's input file read through it. Fully generic already — no block-specific content. |
| `cli.py` | `list` / `run` / `corner` / `point` / `selftest` subcommands wiring the above together, with the block loader (`oscillator` and `stress` keys and their `derive` hooks), `--backend {local,batch}` / `--wait-for-capacity`, and the pre-run check of corner sections against the library. Issue #5 added the `compare` subcommand and `--tmax-scale`; every grid a command runs is `_grid()`, the PVT grid crossed with the bench's `sweep`. Issue #10 added the `startup` key to the block loader (`startup.derive`, run after `oscillator.derive`). Issue #7 added the `point` subcommand (one process corner at one temperature and one supply of the manifest) and, on `run`, `corner` and `point`, `--units-per-job` / `--max-in-flight` / `--capacity-retries` for a batch grid too large for one fleet job, and `--evidence-form {full,compact}` for what a recorded run keeps per point (see Evidence forms). |

Every module's docstring opens with a `GENERIC CORE` paragraph (what it is
safe to use unmodified) and, where one exists, an `EXTENSION POINT`
paragraph (what a block is expected to add, and how). Read those before
editing — they say which changes belong in *this* package versus which
belong in a block-specific replacement or subclass.

## Extension points — what a block layers on top

This core deliberately does not know:

- **This PDK's device model section names**, beyond the assumption that a
  `tt`/`ff`/`ss`/`fs`/`sf` sweep is the useful default (`corners.py`). Most
  open PDKs' ngspice model libraries use exactly these section names for the
  MOS family; if this PDK's do not, edit the `sections` tuples on
  `corners.CORNERS`' built-in entries — that is the one PDK-specific edit
  most blocks need before their first run.
- **Block-specific corners.** A capacitor-dominated block (e.g. a SAR ADC's
  CDAC) or a resistor/BJT-dominated one (e.g. a bandgap) needs corners this
  core does not define. Call `corners.register_corner()` /
  `register_corner_set()` to add them without editing the built-in set.
  *Taken here:* the resistor family is a second `FAMILIES` entry and the
  built-in corners' `sections` were edited to two-entry bundles, the one
  PDK-specific edit the docstring allows, because the five built-ins had to
  carry a resistor section too.
- **Block-specific evidence-schema fields.** Once a block has ratified its
  own evidence convention (which fields every record must carry — FFT
  metadata, linearity methodology, Monte Carlo convention, whatever this
  block's spec doc names), replace `evidence.BaseExtensions` with a subclass
  or a fresh dataclass carrying named, *validated* fields instead of routing
  everything through the generic `extra` bag. See
  `2AMLogic/gf180-sar-adc`'s `sim/harness/evidence.py` for a worked example:
  five named extension groups, each with its own required-field and
  allowed-value validation. *Taken here:* `evidence.OscillatorExtensions`.
- **A rendered Markdown record layout beyond the plain one in
  `report.render_markdown()`.** `report.build_record()` already returns
  everything a richer renderer needs (grid, summary, sensitivity,
  evidence, environment, and a `reconciliation` block comparing the
  requested PVT points with the supplied results); replace only the rendering function once a
  block's evidence convention wants a specific layout (a toolchain-drift
  banner, a rendered per-axis sensitivity table, etc.). *Taken here:* the
  `gf180-ldo` layout, in place in `render_markdown()`.

## Result reconciliation

`report.build_record()` requires a nonempty requested grid and exactly one
result per requested PVT point, matched on actual (process, temperature,
supply) identity rather than rounded artifact names. Missing, duplicate and
unexpected results, or an empty grid, give `status: "error"` (never `pass`)
with counts and samples under `record["reconciliation"]`; raw results,
error records and completed-point statistics are still recorded. Result
order does not matter.

`run` applies the same reconciliation to its exit code. A recorded run
exits 0 only when its record's status is `pass` or `characterized`, so the
exit code and the record verdict always agree. A `--no-write` run, which
saves no record, also requires complete reconciliation, all points ok and
every limit met. A mismatch prints its problems and sample identities to
stderr and exits 1. A recorded run still writes its error record first.

## Configuration this core reads (block-authored, not shipped here)

- `sim/pdk.json` — required. `{"name": ..., "default_variant": ...,
  "model_lib": "path/relative/to/variant/dir", "design_include": "...",
  "search_roots": [...]}`. See `pdk.py`'s module docstring for the full
  shape. Discovered install dirs (env var, `PDK_ROOT`, `search_roots`) are
  anchored to an absolute, lexically normalized path (`os.path.abspath`; no
  symlink resolution) against the cwd at discovery time, so a relative root
  such as `PDK_ROOT=../pdks` keeps working when ngspice runs in its own
  workdir. The `.include`/`.lib` lines in the deck are always absolute.
- `sim/pdk.local.json` — optional, git-ignored, same shape, overrides
  `pdk.json` per-machine.
- `sim/toolchain.json` — optional. `{"pdk_version": "...",
  "ngspice_min_major": N, "python_min": "3.11"}`. Absent means "nothing
  pinned" (reported, not a failure), as does a file holding only
  `_`-prefixed commentary keys. Present keys are validated before any drift
  comparison: unknown non-`_` keys, a blank or non-string `pdk_version`, an
  `ngspice_min_major` that is not a positive integer (null, boolean,
  fractional all rejected) and a `python_min` that is not a dotted numeric
  version are a `PinsError` naming the file and field; `run` exits 1 with
  that diagnostic before simulating or reserving a record. Mappings passed
  to `toolchain.check()`/`summary()` are validated the same way. A file that
  declares the same key twice — `_` commentary keys included — is likewise
  rejected at parse time, naming the file and the duplicate key
  (see `strict_json.py`).
- `sim/<experiment-slug>/testbench/tb.json` — one per experiment. See
  `testbench.py`'s module docstring for the manifest schema.

  Numeric fields are validated when the manifest loads, with errors naming
  the field: `nominal_supply_v` must be a finite number > 0;
  `supply_tolerance` a finite fraction with 0 <= tol < 1; `temperatures_c` a
  non-empty array of finite numbers; every `checks` limit (`min`, `max`,
  `*_spread_pct`, `*_spread_pct_by_axis` values) a finite number. Booleans,
  strings, `NaN` and `Infinity` are rejected. A measurement that parses to a
  nonfinite value (e.g. `1e999`) fails its simulation point; the log is kept.
  A `tb.json` that declares the same key twice — at the top level, in a
  `checks` entry or inside a `*_by_axis` map, even when both values are
  identical — is rejected when the manifest is parsed, naming the file and
  the duplicate key (see `strict_json.py`); the decoder would otherwise
  silently keep only the last value.

  Two of those keys compose netlist or deck lines for a bench, so that a
  testbench never carries a copy of a circuit or of a measurement:

  - `dut` — a non-empty array of repository-relative netlist files, included
    in order after the models and ahead of the fragment. Each must be
    self-contained and follows the fragment's own discipline (no `.include`,
    `.lib`, `.temp`, `.control`, `.end`, no top-level `.param` on a reserved
    PVT name). A recorded run freezes them beside the manifest and fragment
    and snapshots them with the fragment, each behind its sha256.
  - a `derive` hook's input files: a block's declaration may name a
    committed file instead of copying it (this block's: `stress.devices`,
    below). The hook resolves it by the `dut` key's rules
    (`testbench.resolve_repo_file()`) and returns what it read to the loader
    as an `InputFile`, which keeps it on `tb.inputs`. Such a file is never
    in a deck or the netlist snapshot; a recorded run freezes it beside the
    manifest, fragment and DUT files and names it with its sha256 in the
    record's provenance, as the DUT files. Its base name must differ from
    theirs and the fragment's.
  - `oscillator` (this block's key, accepted by `cli.load`) — the
    measurement declaration `{"t_start", "t_stop", "cycles", "outputs":
    {"<name>": [positive node, negative node]}}`. From it `oscillator.derive`
    adds the deck's `meas` lines, the measurements and the evidence fields;
    the manifest's own `measure` may be empty or absent and must not
    redefine a generated name. The `analyses` must hold exactly one
    four-operand `tran` line (`tran <tstep> <tstop> <tstart> <tmax>`) and
    the window must lie inside it. See `oscillator.py`. The block may also
    carry a `window` map of further measurements taken over that window.
    Frequency, tuning, quadrature and start-up benches set
    `sustained.require_late_cycle` to
    `true`. They count negative-to-positive crossings of the unshifted
    differential output, including transitions through exact-zero samples.
    They require N + 1 crossings in the window and at least two contiguous
    complete periods ending at the last rising
    crossing in the final quarter. Every period of the run must reach
    `min_amplitude` in differential half peak-to-peak, lie within one maximum
    time step of the last period, and keep the run's amplitudes within 1 % of
    the largest. The last crossing must be within the last period plus one
    maximum time step of the window's end. Frequency and its timestamps use
    the last N periods (or all, if fewer) of that run. The reported `<output>_vdiff_amp` is the quarter's
    half peak-to-peak. Frozen manifests without this setting reproduce
    the original whole-window amplitude and crossing rule.
  - `stress` (this block's key, accepted by `cli.load`): `{"devices": ...}`,
    the monitored devices as a JSON array inline or as the repository-relative
    path of one JSON file holding that array. One table per DUT netlist sits
    beside it (`design/netlist/<netlist>.devices.json`) and every bench of
    that DUT names it, as the `dut` key names the netlist. `stress.derive`
    adds the whole-transient per-device measurements, the PDK rating checks
    and the evidence fields, validating a table file's entries exactly as
    inline ones. The harness freezes that file with the run. For a full DR-008
    check, set `"mos_coverage": "all_terminal_pairs"` inside `stress`. This
    includes absolute gate/bulk and source/bulk voltages and signed source/body
    forward bias, in addition to the original four absolute voltages and signed
    drain/body check. Archived manifests replay their original coverage.
  - `sweep` — a non-empty array of `{"name": <identifier>, "values": [...]}`
    axes of design-parameter levels, each crossed with every PVT point of the
    run into one simulation per combination. A level is a string (it labels
    itself and sets the parameter named like the axis) or `{"label": ...,
    "params": {...}}` for one that sets several parameters. The swept
    `.param` lines are composed beside the manifest `params`, and a swept
    name that the fragment or a DUT file assigns at its top level is refused
    at load. See the "THE ``sweep`` KEY" paragraph of `testbench.py`.

  `analyses` (default `["op"]` when omitted) must be a non-empty array and
  `options` (default none) an array, each of non-blank strings; a bare
  string, object, `null`, non-string or blank entry is rejected at load,
  naming the manifest, field and entry index, before any simulator launch.
  Entries are full ngspice command / option text (e.g. `"tran 1n 100n"`);
  there is no command allowlist.

  Top-level keys are a closed set (`testbench.MANIFEST_KEYS`): an unknown
  key (`temperaturs_c`, `chekcs`, `corner`, ...) is rejected at load, naming
  the manifest, the unknown fields and the supported keys, so a typo cannot
  silently fall back to a default. Block-specific data goes in the `evidence`
  block (`evidence.from_manifest`); a block that deliberately reads extra
  top-level keys passes `testbench.load(dir, extra_keys=("my_key",))`.

  The netlist fragment keeps its own `.param` support under a **scope
  rule** (product#287): a *top-level* assignment to one of the three
  harness-owned names (`vdd_val` / `vdd_nom` / `temp_c` — any letter case,
  several assignments per directive, split across `+` continuation lines)
  is rejected when the manifest loads, before anything is frozen,
  reserved or launched — and again at deck composition, so a hand-built
  Testbench cannot bypass it — naming the fragment path and line, because
  it competes with the definition the harness emits ahead of the fragment
  include and would make the recorded PVT tuple ambiguous. Everything else
  stays supported: ordinary custom parameters, expression or comment
  *uses* of the reserved names (`.param ratio='vdd_val/2'` reads the
  harness's value), and subcircuit-local parameters — a `.param` inside a
  `.subckt` ... `.ends` body, or on the `.subckt` line itself. Move an
  intended supply/temperature choice to `nominal_supply_v` /
  `supply_tolerance` / `temperatures_c`, whose manifest `params` collision
  check this extends.

  A corner-matrix manifest must also carry at least one executable limit in
  `checks`; omitted, empty and description-only checks are rejected at load
  time (before any simulator launch or evidence reservation). A
  measurement-only experiment declares `"evidence": {"record_kind":
  "characterization", "data_provenance": "..."}`; its successful report reads
  `CHARACTERIZED` (status `characterized`), never "all spec checks satisfied".

## Running it

From `sim/`:

```
python3 -m harness.cli list
python3 -m harness.cli run <experiment-slug> --corners mos
python3 -m harness.cli corner <experiment-slug> <corner>
python3 -m harness.cli point <experiment-slug> <corner> <temperature> <supply>
python3 -m harness.cli selftest <experiment-slug>
```

`corner` runs one named process corner at every temperature and supply of
the manifest and appends the evidence record, writing the record's
justification for it; it is `run` with the corner fixed. `point` fixes the
temperature and the supply too: it is the manifest's own PVT point (any
other value is refused), with the bench's sweep, and its record says it is
one point.

A `--backend batch` grid is one fleet job unless it is given
`--units-per-job N`; then it is cut into consecutive slices of at most N
points, one request each, submitted as one `klt sim --batch-set` with at
most `--max-in-flight` jobs on the fleet at once, up to
`--capacity-retries` re-submissions of a job refused for capacity, and up to
`--retry-interrupted` resumptions of a job whose Spot instance the fleet
reclaimed mid-run (`klt sim --batch-set --retry-interrupted`: only that job
is re-run, from its own directory). A slice that returns no report fails the
run, naming the slice and the cause.

`--launch-timeout S` sets the limit for each launch call to 1–86400 seconds
(`batch.launch_timeout_s`). Use a `klt` client with
[klayout-tools #12051](https://github.com/2AMLogic/klayout-tools/pull/12051).
Older clients can silently ignore this field. Before submitting any jobs,
the harness checks that the client on `PATH` rejects a zero timeout by name
in a batch dry run. Omitting the option skips this check and leaves the
field unset for klt's default of 900 s.

`--wait-for-capacity` bounds the retry loop and does not lengthen a launch.
If a launch times out with `batch_launch_unknown`, check the job with
`klt sim <request> --job-status <job>` and cancel any pending job before
submitting again.

The `klt sim` client's own output — the job's id first of all, then each
refusal of a launch while it waits for capacity — is kept in
`<workdir>/klt_batch_client.log` as the client writes it, and a batch run
prints `klt sim client log: <path>` before it submits. A job the fleet never
admitted stays `pending` once the client's capacity wait has run out, and
`klt sim --list-jobs` shows only jobs that have an instance, so that file is
where its id is read for `klt sim --cancel <job id>`; when no report comes
back, the run's error quotes the file.

### Which corners a run uses

`run` and `selftest` pick their process corners in this order:

1. `--corners a,b,...` on the command line, when given — an explicit
   override, always authoritative;
2. otherwise the testbench manifest's `corners` array (`tb.json`), e.g.
   `"corners": ["mos"]` or a set the block registered with
   `register_corner_set()`;
3. otherwise, when the manifest has no `corners` key, the generic
   `corners.DEFAULT_CORNER_SET` (the five MOS corners).

An empty selection (`--corners ""`, `"corners": []`, a blank name) or a name
that is neither a registered corner nor a registered corner set is refused
with a one-line `error:` and a nonzero exit (2 for a bad selection, 1 for a
malformed manifest) *before* the PDK is resolved, any simulator worker
starts, or any evidence is written. `selftest` additionally needs at least
two corners with different model sections, since one corner cannot show that
corner switching takes effect.

### Toolchain preflight (`run` and `selftest`)

Both commands run the same pin preflight against `sim/toolchain.json`, after
corner selection and PDK resolution and before any scratch workspace is
allocated or grid launched. Malformed pins exit 1; drift (PDK revision
mismatch or unknown revision, ngspice below the floor or unparseable, Python
below the floor) exits 3, with zero simulator calls. A missing or
comment-only pin file keeps the unpinned semantics. `--allow-toolchain-drift`
(accepted by both) overrides drift only; `selftest` then prints each drift
and a warning on stderr, since it saves no Environment section, and the
verdict is qualified by it. It never bypasses malformed-pin validation.
`selftest` still writes no evidence record.

**Behaviour change.** Earlier versions of this core
ignored the manifest's `corners` on a plain `run`/`selftest` and always
swept the generic default unless `--corners` was passed. A manifest that
sets `corners` now gets exactly the selection it asks for — check existing
manifests' `corners` values before re-running, since a manifest naming a
smaller (or unregistered) set will now produce a different grid (or a
selection error) than it did before.

### Recording a subset of the PVT matrix

The mandated matrix is every MOS section with every resistor section
(`corners.FULL_MATRIX_BUNDLES`, fifteen corners) at -40/25/125 C and nominal
supply +/-10 %, with every process/temperature/supply tuple present
(`report.matrix_conformance`). The five MOS corners alone are a subset: they
leave the resistors at typical. A **recorded** `run` whose selected points
fall short of that is refused — one-line `error:` naming the gaps, exit 2 —
unless it carries a nonblank justification:

```
python3 -m harness.cli run <experiment-slug> --corners tt,ff \
    --subset-reason "bring-up: slow corners blocked on <issue>"
```

The check runs after corner selection and before the scratch workspace,
evidence bundle or any simulator worker exists, so a refused run leaves
nothing behind. The reason is recorded verbatim as the record's
`Justification:` line; it documents an intentional limitation and does **not**
turn the run into full-matrix evidence — the record still says "Subset of the
mandated PVT matrix" with its gaps, and evidence review judges whether the
reason is adequate. Full-matrix runs need no reason. `--no-write` and
`--sabotage` runs record nothing, so they explore reduced grids freely.

**Behaviour change.** Earlier versions recorded such a subset with
"Justification: (none given)". Scripts that record a reduced matrix must now
pass `--subset-reason` (or `--no-write`, if the run was never meant as
evidence).

**`--supersedes <record-id>`** links a corrected record to the one it
replaces. On a recorded run the value (surrounding whitespace stripped) must
name a finished record of the same experiment, `sim/<slug>/records/<record-id>.md`
— a netlist snapshot or `corners/<record-id>/` bundle alone does not count —
or the run is refused before anything is created (exit 2, error listing the
nearest existing ids). Blank means no supersession; `--no-write` and
`--sabotage` runs skip the check.

### Where a run writes

| Output | Location |
|---|---|
| Recorded run's record, netlist snapshot | `sim/<slug>/records/`, `sim/<slug>/netlist-snapshots/` (append-only) |
| Recorded run's per-point logs and retained decks | `sim/<slug>/corners/<record-id>/` (the evidence bundle; `INCOMPLETE` until the record is written) |
| Recorded run under `--evidence-form compact`: every point's compact record, in one file | `sim/<slug>/corners/<record-id>/points.txt` (the raw logs and decks stay in that invocation's scratch workspace) |
| Frozen inputs of a recorded run (exact `tb.json` and netlist fragment bytes) | `sim/<slug>/corners/<record-id>/frozen/` (read-only where the platform allows) |
| Frozen inputs of a `--no-write` / `--sabotage` run and of `selftest` | `frozen/` inside that invocation's scratch workspace (nothing permanent) |
| Executed decks and simulator scratch (`run`) | `<parent>/run-<UTC>-<random>/`, parent = `--workdir` or `sim/<slug>/_build/` |
| `--backend batch`: the `klt sim` client's own output, as it is written | `klt_batch_client.log` inside that invocation's scratch workspace |
| `--no-write` / `--sabotage` decks and logs | `<parent>/nowrite-…/` or `<parent>/sabotage-…/` (nothing under `corners/`) |
| `selftest` grids | `<parent>/selftest-…/normal/` and `…/sabotaged/`, parent = `--workdir` or `sim/<slug>/_selftest/` |

Every `run` / `selftest` invocation creates its **own** scratch workspace
under the parent (atomically, with `tempfile.mkdtemp`) before it reserves a
record or starts any simulator, and prints its location as `scratch
workspace: …`. `--workdir` names that parent, not the workspace itself; a
relative path resolves against your current directory. Two concurrent
invocations of the same experiment — even with the same `--workdir` and the
same point ids — therefore never read each other's deck or overwrite each
other's simulator output, so a recorded bundle's deck is always the deck its
run executed. Inside one workspace, per-point files keep their usual
`<corner-id>.*` names. If the workspace cannot be created, the run exits 1
before anything is launched or reserved.

**Frozen inputs (product#229).** `load()` reads `tb.json` and the netlist
fragment once; parsing, validation, the recorded `netlist_sha256` /
`manifest_sha256` and the `netlist-snapshots/<record-id>.spice` header and
body all derive from those captured bytes. Before any point launches, `run`
and `selftest` write them to a run-owned `frozen/` directory (exclusive
create, verified, read-only best effort) and every composed deck
`.include`s that absolute path, so editing `testbench/` mid-run cannot mix
circuit revisions into a grid or make a record hash later bytes. A recorded
run's retained decks therefore point into its own bundle, not scratch. The
include path is absolute at run time; replaying a retained deck from a
moved checkout needs that path rewritten. Invalid manifests or fragments are
rejected inside `load()`, before a workspace, bundle or simulator exists.

**Retention and cleanup.** Workspaces are never deleted automatically, so a
failed or interrupted run's decks, logs and simulator output stay available
for diagnosis. No record links into them — recorded evidence lives only in
`corners/<record-id>/` — so any workspace not in use by a running invocation
can be removed at any time, e.g. `rm -rf sim/<slug>/_build sim/<slug>/_selftest`
when no run is active. Scaffolded repos git-ignore `sim/*/_build/` and
`sim/*/_selftest/`. (Earlier versions reused one `_build/` / `_selftest/`
directory for every run, and wrote disposable logs to `corners/_scratch/`;
those leftovers can be deleted.)

### Evidence forms (`--evidence-form`)

A recorded run keeps one of two forms of per-point evidence in its bundle,
and its record says which (`Evidence form` under **Evidence**, and the Raw
evidence section). Both are append-only and both are read by `compare`.

- **`full`** (the default): the simulator's whole output for a point as one
  committed log, `corners/<record-id>/<corner-id>.log`. At the
  `coarse-code-continuity` bench a point prints 17 KB -- the deck title, the
  initial-transient solution table, one `Reference value` notice per `.meas`
  line of the deck, the `.meas` results, the measurements and the notes --
  so a record of 1472 points is 25 MB in 1472 files, and the 135-corner
  matrix about 3.4 GB in 200,000 (issue #7's brake on the remaining corners).
- **`compact`**: one committed file per bundle, `corners/<record-id>/points.txt`,
  with a block per point opened by `## <artifact id>` (`runner.compact_block`).
  A block is that point's output verbatim and in order without what carries
  nothing: blank lines, the `Reference value` notices, the solver and
  data-row notices and the solution table (from its title to the first line
  that is not a rule, a column title or a `<node> <value>` row). Every
  measurement line (`m_<name> = <value>`), every `.meas` result and every
  `Note` / `Warning` / `Error` line is kept, and a line of a shape the
  runner has never seen is kept too: only known chatter is dropped. The
  stress block's per-device lines -- 214 of the bench's 221 measurement
  lines -- are replaced, where the first of them stood, by the largest value
  per device model and metric with the device that printed it,
  `s_<model>_<metric> = <value> <device>`, the value as printed. Every stress
  check is a `max` check against a limit the device model's rating sets (for
  `ires`, the rating scaled by the device's own `width_um`), so a point's
  verdict and the smallest margin of each group's devices follow from these
  lines as they do from the per-device ones. `stress.compact_groups` refuses
  any stress check of another kind, and leaves a group whose devices have
  different limits (one resistor model at two drawn widths) out of the map,
  so the compact form keeps every one of its lines per device; a point whose
  measurements are incomplete keeps all of its lines. The same record is
  2.3 MB in one file, about a tenth, and `sim/tests/test_evidence_form.py`
  checks over the committed logs that every sampled point's summary
  reproduces the verdict its record carries and, for the row 5 bench with
  its three resistor widths, every verdict and margin of a record with 33
  failing points. The row 3 reader (`top-frequency-row3/qualify.read_run`,
  which the row 5 reducer shares) reads a bundle in either form: a summary
  line stands for every device of its group, each reading as the group's
  largest value, which decides its check and gives the group's smallest
  margin. Nothing else is read per device from the compact form, and the
  `*_excursions` count of a compact record counts the devices of each failing
  group, not only the devices over the limit.

Under `compact` the raw logs and decks stay in the invocation's scratch
workspace (`raw logs and decks kept in scratch: …`), disposable as ever; a
point's full output is regenerated from the committed frozen inputs by
`harness.runner.compose_deck`. The record's Raw evidence section names the
one file and lists only the points whose status is not `ok`, whose
diagnostics are in their blocks. `--no-write` records nothing in either form.

`harness/` needs no third-party dependencies — everything above is Python
standard library, so it runs the same way in a fresh agent container as on a
developer box, once `sim/pdk.json` points it at an installed PDK and
`ngspice` is on `PATH`.

## Why extend in place rather than fork this package per block

The five/eight-corner sweep, the deck-composition mechanics, the
toolchain-drift guard, and the append-only record writer are identical work
across every open-PDK analog canary this scaffold produces. A block that
forks this package and diverges immediately loses the ability to pull a
future core fix (a corrected `sabotage()` self-test, a `toolchain.py` bug
fix) without a manual merge. Extending through the documented extension
points — subclassing, registration functions, injected callables — keeps
that path open.

## Replaying selected operating points

A `run --point-list FILE` reads one complete artifact ID per line from the
bench's declared grid, including swept settings. The record keeps each
selected ID and its physical parameters. The usual subset justification is
required if any mandated PVT tuples are missing. For long extracted
transients, `--timeout-s N` sets the local or batch runner's wall-clock
limit per point (default 300 seconds). The [row 3 bench](../top-frequency-row3/)
includes a complete example.

## Migration: per-point artifact filenames (product#218)

Per-point deck/log names are `<process>_<temp>c_<supply>v.{spice,log}`. The
supply used to be fixed at two decimals, so 1.801 V and 1.804 V both wrote
`tt_27c_1.80v.*` and overwrote each other. The supply now keeps at least two
decimals and as many more (up to six) as the value needs: `1.80`, `1.62`,
`1.98` are unchanged (the default grid's names and order are identical),
while `1.801` becomes `tt_27c_1.801v.*`. Only grids with sub-0.01 V supply
resolution see new filenames. Consumers that rebuild names by hand should
read `corner_id` (or the record's `deck`/`log` links) instead. Already
recorded artifacts are not renamed or rewritten. A grid in which two points
still share an id is rejected up front (`run` exits 2; `run_grid` raises
`corners.DuplicateArtifactError`) before any worker starts.
