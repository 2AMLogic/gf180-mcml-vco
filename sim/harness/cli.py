"""Command-line entry point wiring the generic core together.

GENERIC CORE. Three subcommands, each a thin driver over the modules next to
this file:

    list      discover(sim/) and print every experiment with a testbench
    run       load a testbench, select its corners (--corners if given, else
              the manifest's ``corners``, else corners.DEFAULT_CORNER_SET),
              resolve the PDK, check toolchain pins, build the PVT grid, run
              it, and (unless --no-write) write an append-only Markdown
              record. Selection is validated before anything is written, and
              a recorded run that is a subset of the mandated PVT matrix is
              refused unless --subset-reason gives a nonblank reason. A
              recorded run first reserves its record id by creating
              corners/<record-id>/, so each point's raw log and composed deck
              land in a bundle no other run shares; a bundle whose record was
              never written keeps an INCOMPLETE marker instead of being
              deleted
    selftest  run a testbench's selected corners (same selection rule as
              ``run``; needs >= 2 distinct corners) twice -- once normally,
              once sabotaged (corners.sabotage) -- and fail if the sabotaged
              run's per-axis sensitivity does not collapse. This is the
              harness's own negative control; see corners.sabotage's
              docstring for what it catches. Runs the same toolchain pin
              preflight as ``run`` (after corner/PDK resolution, before any
              workspace or grid); --allow-toolchain-drift overrides drift
              with a printed warning but never malformed pins.

BLOCK ADDITION (gf180-mcml-vco, issue #3): ``load`` here is the generic
loader plus this block's ``oscillator`` extension, both ``run`` and
``selftest`` check the selected corners' sections against the resolved
model library before anything is created (corners.missing_sections), and a
third subcommand,

    corner    run ONE named process corner of a testbench -- at every
              temperature and supply of its manifest -- and append an
              evidence record, e.g. ``harness.cli corner reference-oscillator
              ss_res_max``. It is ``run`` with the corner fixed and the
              record's justification written for it: one transistor x
              resistor corner is not a process-corner matrix, and the record
              says so rather than being refused as an unjustified subset.

BLOCK ADDITION (gf180-mcml-vco, issue #5): every grid a command runs is
the PVT grid crossed with the manifest's ``sweep`` axes (``_grid``), so a
bench that sweeps a tail current or a code is always run swept -- its
fragment may only be defined at a swept level. ``run`` and ``corner`` take
``--tmax-scale`` for the time-step check of an oscillator bench (the record
states the step taken and the step the manifest states), and a fourth
subcommand,

    compare   tabulate two finished records of one experiment point by
              point, from their committed raw logs; a time-step check is
              two records of one bench, the second run with --tmax-scale

BLOCK ADDITION (gf180-mcml-vco, issue #7): a fifth subcommand,

    point     run ONE named process corner of a testbench at ONE temperature
              and ONE supply of its manifest -- one PVT point -- and append an
              evidence record, e.g. ``harness.cli point max-frequency-pfet-fingers
              ss_res_max 125 2.97``. It is ``corner`` with the temperature and
              the supply fixed too, and the record's justification written for
              it. ``run``, ``corner`` and ``point`` take four flags for the
              batch backend: ``--units-per-job N`` cuts a grid too large for
              the fleet's whole-job ceiling into jobs of at most N points,
              ``--max-in-flight J`` bounds how many of them sit on the fleet at
              once, ``--capacity-retries R`` re-submits a job the fleet
              refused for capacity, and ``--retry-interrupted R`` resumes a
              job whose Spot instance the fleet reclaimed (``runner.run_grid_batch``).

BLOCK ADDITION (gf180-mcml-vco, issue #10): ``load`` also accepts the
``startup`` key (``startup.py``: the time to reach 90 % of the settled
amplitude and the direct component of every oscillator output, on an
``oscillator`` block that records a missing oscillation instead of failing
on it -- its ``sustained`` sub-block). A bench that starts the oscillator
without the kick is thereby a characterization whose non-starting points are
recorded outcomes: the point's ``<o>_sustained`` reads 0 and the manifest's
own check on it marks the row FAIL, where the same deck without
``sustained`` would have failed the point for want of a crossing.

Scratch workspaces: every ``run`` / ``selftest`` invocation simulates in its
own freshly created directory under the scratch parent -- ``--workdir`` when
given (relative paths resolve against the caller's cwd), else
``sim/<slug>/_build/`` (run) or ``sim/<slug>/_selftest/`` (selftest). Two
concurrent invocations of the same experiment therefore never share a deck,
log or simulator output file, while per-point filenames inside one
invocation's workspace stay ``<corner-id>.*``. Workspaces are kept after the
run (its location is printed) so failed runs stay diagnosable; nothing a
record links to lives there, so a workspace no run is using can be deleted
at any time.

EXTENSION POINT: a block wanting additional CLI flags (e.g.
``--allow-toolchain-drift``'s sibling for a block-specific override, or a
flag surfacing an extension corner set by name) should add a subparser here
that imports and calls into this module's functions rather than duplicating
them -- see gf180-sar-adc's harness/cli.py, which is this file's fuller,
block-specific descendant.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import difflib
import math
import sys
import tempfile
from pathlib import Path

from . import HARNESS_VERSION, oscillator, phase, startup, stress
from . import toolchain as toolchain_mod
from .corners import (
    CORNER_SETS,
    CORNERS,
    Corner,
    CornerSelectionError,
    DuplicateArtifactError,
    PvtPoint,
    build_grid,
    check_unique_artifact_ids,
    expand_sweep,
    missing_sections,
    parse_corner_list,
    resolve_corners,
    sabotage,
    select_corner_names,
    supply_points,
)
from .pdk import Pdk, PdkConfigError, PdkNotFound, find_pdk
from .report import (
    COMPACT_FILENAME,
    RECORDS_DIR,
    RecordExists,
    RecordMismatch,
    analyze_results,
    axis_sensitivity,
    build_record,
    compare_records,
    describe_failure,
    finalize_bundle,
    git_provenance,
    mark_incomplete,
    matrix_conformance,
    reconcile_results,
    record_exists,
    render_comparison,
    reserve_record_id,
    write_compact_points,
    write_netlist_snapshot,
    write_record,
)
from .runner import (
    COMPACT_FORM,
    DEFAULT_TIMEOUT_S,
    EVIDENCE_FORMS,
    FULL_FORM,
    BatchRunError,
    NgspiceMissing,
    absolute_path,
    client_log_path,
    ngspice_version,
    run_grid,
    run_grid_batch,
)
from .strict_json import load_strict
from .testbench import MANIFEST_NAME, InputFile, Testbench, discover, freeze
from .testbench import load as load_testbench

SIM_DIR = Path(__file__).resolve().parent.parent


def _derive_block(
    manifest: dict, path: Path, tmax_scale: float | None = None
) -> tuple[InputFile, ...]:
    """Block-specific manifest derivation hooks (oscillator, start-up and
    device stress), in the order their vectors depend on: the start-up lines
    read the oscillator's. ``tmax_scale`` is the oscillator's: the time-step
    check (``oscillator.derive``). Returns the committed files a hook read
    (the stress block's device table, when it names one) for the loader to
    freeze and hash."""
    oscillator.derive(manifest, path, tmax_scale=tmax_scale)
    startup.derive(manifest, path)
    phase.derive(manifest, path)
    return stress.derive(manifest, path)


def load(experiment: str, tmax_scale: float | None = None) -> Testbench:
    """Load an experiment's manifest with this block's extensions: ``oscillator``,
    ``startup`` and ``stress`` keys are accepted and their deck lines,
    measurements, checks and evidence fields are generated. Everything else is
    the generic loader's validation. A ``stress.devices`` that names a
    committed table file puts it on ``tb.inputs``, frozen with the run and
    named in the record's provenance.

    ``tmax_scale`` (``--tmax-scale``) is handed to the oscillator hook, which
    scales the ``tran`` line's maximum time step before anything is derived
    from it (the time-step check; ``oscillator.derive``).
    """
    return load_testbench(
        experiment,
        extra_keys=(
            *oscillator.EXTRA_KEYS, *startup.EXTRA_KEYS, *phase.EXTRA_KEYS, *stress.EXTRA_KEYS,
        ),
        derive=lambda manifest, path: _derive_block(manifest, path, tmax_scale),
    )


def _grid(
    tb: Testbench, corners: list[Corner], pvt: list[PvtPoint] | None = None
) -> list[PvtPoint]:
    """Every ngspice invocation of a run: the PVT grid of the manifest's
    temperatures and supplies -- or the ``pvt`` points a ``point`` run
    selected from it -- crossed with the bench's swept design-parameter axes
    when it declares any (``corners.expand_sweep``)."""
    if pvt is None:
        pvt = build_grid(corners, tb.temperatures_c, supply_points(tb.nominal_supply_v, tb.supply_tolerance))
    return expand_sweep(pvt, [axis.values for axis in tb.sweep])


class PointSelectionError(ValueError):
    """``point`` named a temperature or a supply the manifest's grid does not hold."""


def _point_pvt(
    tb: Testbench, corners: list[Corner], temperature, supply
) -> list[PvtPoint]:
    """The PVT points of a ``point`` run: those of the manifest's own grid
    that sit at ``temperature`` and ``supply``, in the grid's order.

    The values are matched, to a micro-unit, against the temperatures the
    manifest declares and the supplies its nominal supply and tolerance give:
    a ``point`` selects among the points a full ``run`` would take, so its
    decks, artifact ids and record rows are those of the full matrix's, never
    a condition the manifest does not state. Anything else is a
    :class:`PointSelectionError` naming what the manifest does hold.
    """
    try:
        wanted_t = round(float(temperature), 6)
        wanted_v = round(float(supply), 6)
    except (TypeError, ValueError):
        wanted_t = wanted_v = math.nan
    temps = {round(t, 6) for t in tb.temperatures_c}
    supplies = {round(v, 6) for v in supply_points(tb.nominal_supply_v, tb.supply_tolerance)}
    if wanted_t not in temps:
        raise PointSelectionError(
            f"temperature {temperature!s} C is not one of the manifest's ("
            + ", ".join(f"{t:g} C" for t in sorted(temps)) + ")"
        )
    if wanted_v not in supplies:
        raise PointSelectionError(
            f"supply {supply!s} V is not one of the manifest's ("
            + ", ".join(f"{v:g} V" for v in sorted(supplies)) + ")"
        )
    return [
        point
        for point in build_grid(corners, tb.temperatures_c, supply_points(tb.nominal_supply_v, tb.supply_tolerance))
        if round(point.temp_c, 6) == wanted_t and round(point.vdd, 6) == wanted_v
    ]


def cmd_list(args: argparse.Namespace) -> int:
    experiments = discover(SIM_DIR)
    if not experiments:
        print("no experiments with a testbench/tb.json under sim/ yet")
        return 0
    for path in experiments:
        print(path.name)
    return 0


def _resolve_pdk() -> Pdk | None:
    try:
        return find_pdk(SIM_DIR)
    except (PdkNotFound, PdkConfigError) as exc:
        print(str(exc), file=sys.stderr)
        return None


def _sections_ok(pdk, corners: list[Corner]) -> bool:
    """Does the resolved model library define every section these corners
    select? Prints why not and returns False otherwise.

    A corner naming a section the pinned library does not define is a
    harness defect, not a result: ngspice stops with "section definition
    ... not found" on every point. Checked here, before any workspace,
    record or bundle exists, so the defect costs nothing and is named once.
    """
    try:
        bad = missing_sections(corners, pdk.model_lib)
    except OSError as exc:
        print(f"error: could not read the model library {pdk.model_lib}: {exc}",
              file=sys.stderr)
        return False
    if bad:
        print("error: the model library " + str(pdk.model_lib) + " defines no "
              + "; ".join(f"section {', '.join(sections)} (corner {name})"
                          for name, sections in sorted(bad.items()))
              + ". Check the section tables in sim/harness/corners.py against this "
              "PDK revision; nothing was simulated.", file=sys.stderr)
        return False
    return True


def _select_corners(args: argparse.Namespace, tb) -> list[Corner] | None:
    """Resolve the run's corner selection, or print why not and return None.

    ``--corners`` (when given) overrides the manifest; otherwise the
    testbench manifest's ``corners`` is used (which itself defaults to
    corners.DEFAULT_CORNER_SET when the manifest omits it). Called before
    PDK resolution, simulator launch, or any evidence write, so a bad
    selection costs nothing.
    """
    try:
        cli_names = parse_corner_list(args.corners) if args.corners is not None else None
        return resolve_corners(select_corner_names(cli_names, tb.corners))
    except CornerSelectionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return None


def _allocate_workspace(parent: Path | str, kind: str) -> Path | None:
    """Create this invocation's exclusive scratch workspace under ``parent``.

    ``parent`` is ``--workdir`` (or the experiment's default scratch root);
    it is created if missing and made absolute against the caller's cwd.
    The workspace itself is ``<parent>/<kind>-<UTC timestamp>-<random>/``,
    created atomically by :func:`tempfile.mkdtemp`, so concurrent
    invocations sharing a parent each get a directory no other run writes
    to. Called once per invocation, before any record is reserved or
    simulator worker started; returns ``None`` (after printing why) if the
    workspace cannot be created.
    """
    parent = absolute_path(parent)
    stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    try:
        parent.mkdir(parents=True, exist_ok=True)
        workspace = Path(tempfile.mkdtemp(prefix=f"{kind}-{stamp}-", dir=parent))
    except OSError as exc:
        print(f"error: could not create a scratch workspace under {parent}: {exc}",
              file=sys.stderr)
        return None
    print(f"scratch workspace: {workspace}")
    return workspace


#: Subdirectory (of the evidence bundle or scratch workspace) holding the
#: run's frozen copy of the manifest and netlist fragment.
FROZEN_DIRNAME = "frozen"


def _freeze_inputs(tb, destination: Path) -> bool:
    """Freeze ``tb``'s captured inputs into ``destination``; False (after
    printing why) if that fails. Nothing has been simulated yet."""
    try:
        freeze(tb, destination)
    except OSError as exc:
        print(f"error: could not freeze testbench inputs into {destination}: {exc}",
              file=sys.stderr)
        return False
    return True


def _subset_reason_ok(tb, points, reason: str) -> bool:
    """May this *recorded* run proceed, given its matrix coverage?

    A run covering the full mandated PVT matrix (report.matrix_conformance)
    needs no justification. A subset is only recorded with a nonblank
    ``--subset-reason``; otherwise print the gaps and return False. Called
    after point selection and before any workspace is allocated, bundle
    reserved, or simulator worker launched. The reason documents an
    intentional limitation -- the record still says "Subset of the mandated
    PVT matrix" with its gaps; it is not upgraded to full-matrix evidence.
    Disposable runs (--no-write / --sabotage) never reach this check.
    """
    matrix = matrix_conformance(tb, points)
    if matrix["full"] or reason.strip():
        return True
    print("error: this run is a subset of the mandated PVT matrix ("
          + "; ".join(matrix["missing"]) + "); a recorded subset needs "
          "--subset-reason \"<why>\" (or explore it with --no-write)", file=sys.stderr)
    return False


def _supersedes_ok(tb, supersedes: str) -> bool:
    """Does a *recorded* run's ``--supersedes`` name a prior record?

    ``supersedes`` is the append-only evidence trail's only link from a
    correction to the record it replaces, and a record cannot be edited
    once written, so a dangling reference would be permanent. Blank means
    "no supersession". Otherwise the (already stripped) value must name a
    finished Markdown record of this same experiment
    (report.record_exists: ``records/<id>.md`` only -- a snapshot or bundle
    alone does not count, and a malformed id never reaches a path join).
    On failure print the nearest existing ids and return False; nothing is
    auto-corrected. Called before any workspace is allocated, bundle
    reserved, or simulator worker launched. Disposable runs (--no-write /
    --sabotage) never reach this check.
    """
    if not supersedes or record_exists(tb.experiment_dir, supersedes):
        return True
    records_dir = tb.experiment_dir / RECORDS_DIR
    known = sorted(p.stem for p in records_dir.glob("*.md")) if records_dir.is_dir() else []
    if not known:
        hint = "this experiment has no records yet"
    else:
        near = difflib.get_close_matches(supersedes, known, n=3)
        hint = ("nearest existing records: " + ", ".join(near)) if near else \
            ("no similar record id; most recent: " + ", ".join(known[-3:]))
    print(f"error: --supersedes {supersedes!r} does not name an existing record in "
          f"{records_dir} ({hint}); nothing was simulated", file=sys.stderr)
    return False


def _toolchain_preflight(
    pdk, allow_drift: bool, warn_on_override: bool = False
) -> "int | tuple[str, dict]":
    """Shared pin preflight for ``run`` and ``selftest``.

    Returns ``(ngspice_version, toolchain_summary)`` when simulation may
    proceed, else the exit code to return (diagnostic already printed).
    Malformed pins are never bypassable; drift is refused unless
    ``allow_drift``. Absent pin files keep the unpinned semantics.
    ``warn_on_override`` prints the drift when it is overridden (for
    commands with no saved Environment section to record it in).
    """
    try:
        ngspice = ngspice_version()
    except NgspiceMissing as exc:
        print(str(exc), file=sys.stderr)
        return 1

    try:  # a malformed pin file must not read as a satisfied toolchain
        pins = toolchain_mod.load_pins(SIM_DIR)
    except toolchain_mod.PinsError as exc:
        print(f"error: invalid toolchain pins: {exc}\n"
              "Fix sim/toolchain.json (or remove the bad key); nothing was simulated.",
              file=sys.stderr)
        return 1
    drifts = toolchain_mod.check(pdk.version, ngspice, sys.version.split()[0], pins)
    if drifts and not allow_drift:
        print(toolchain_mod.format_drifts(drifts), file=sys.stderr)
        return 3
    if drifts and warn_on_override:
        print("warning: --allow-toolchain-drift given; proceeding on a toolchain that "
              "does not match sim/toolchain.json. This result is qualified by the "
              "drift below.", file=sys.stderr)
        for drift in drifts:
            print(f"  - {drift}", file=sys.stderr)
    return ngspice, toolchain_mod.summary(drifts, pins, allowed=allow_drift)


def select_artifact_ids(points: list[PvtPoint], path: Path) -> list[PvtPoint]:
    """Select exact grid members, retaining the manifest order and point parameters."""
    ids = path.read_text().splitlines()
    if not ids or any(not name for name in ids):
        raise ValueError(f"{path}: expected one nonblank point ID on each line")
    selected = set(ids)
    if len(selected) != len(ids):
        raise ValueError(f"{path}: duplicate point ID")
    unknown = selected.difference(point.corner_id for point in points)
    if unknown:
        raise ValueError(f"{path}: point outside the selected grid: {min(unknown)}")
    return [point for point in points if point.corner_id in selected]


def cmd_run(args: argparse.Namespace) -> int:
    try:
        tb = load(args.experiment, tmax_scale=args.tmax_scale)
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.tmax_scale is not None:
        print(f"time-step check: maximum time step scaled by {args.tmax_scale:g}; this run's "
              f"decks take {tb.evidence.max_timestep}")

    corners = _select_corners(args, tb)
    if corners is None:
        return 2
    # A `point` run fixes the temperature and the supply too: refused here,
    # before the PDK is resolved or anything is created, when they are not
    # the manifest's own.
    pvt = None
    if getattr(args, "temperature", None) is not None:
        try:
            pvt = _point_pvt(tb, corners, args.temperature, args.supply)
        except PointSelectionError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

    pdk = _resolve_pdk()
    if pdk is None:
        return 1
    if not _sections_ok(pdk, corners):
        return 2

    pre = _toolchain_preflight(pdk, args.allow_toolchain_drift)
    if isinstance(pre, int):
        return pre
    ngspice, tc_summary = pre

    if args.sabotage:
        corners = sabotage(corners)
        args.no_write = True  # a sabotaged run must never enter the evidence tree

    points = _grid(tb, corners, pvt)
    try:  # before any record/bundle is reserved or worker launched
        check_unique_artifact_ids(points)
    except DuplicateArtifactError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if getattr(args, "point_list", None) is not None:
        try:
            points = select_artifact_ids(points, args.point_list)
        except (OSError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if not args.no_write and not _subset_reason_ok(tb, points, getattr(args, "subset_reason", "")):
        return 2
    args.supersedes = (args.supersedes or "").strip()
    if not args.no_write and not _supersedes_ok(tb, args.supersedes):
        return 2

    started = _dt.datetime.now(_dt.timezone.utc)
    git = git_provenance(SIM_DIR.parent)

    # This invocation's own scratch workspace (see the module docstring),
    # allocated before any record is reserved so a failure here leaves
    # nothing behind that looks like evidence.
    workdir = _allocate_workspace(
        args.workdir or tb.experiment_dir / "_build",
        "sabotage" if args.sabotage else "nowrite" if args.no_write else "run",
    )
    if workdir is None:
        return 1
    if args.no_write:
        # Disposable run: decks, logs and the frozen inputs stay in the
        # workspace, nothing is reserved or recorded.
        if not _freeze_inputs(tb, workdir / FROZEN_DIRNAME):
            return 1
        return _simulate_and_record(
            args, tb, pdk, points, workdir, None,
            started, git, ngspice, tc_summary, record_id=None,
        )

    # Recorded run: reserve the record id -- and with it the evidence bundle
    # corners/<record-id>/ -- *before* simulating, so every raw log and deck
    # lands in a directory this run alone owns and no later run overwrites.
    try:
        record_id, bundle = reserve_record_id(SIM_DIR.parent, tb.experiment_dir, started, git)
    except OSError as exc:
        print(f"error: could not reserve an evidence bundle: {exc}", file=sys.stderr)
        return 1
    try:
        # Freeze before any point launches: every deck includes this copy,
        # and the bundle keeps the exact inputs beside the evidence.
        if not _freeze_inputs(tb, bundle / FROZEN_DIRNAME):
            mark_incomplete(bundle, "could not freeze testbench inputs")
            return 1
        rc = _simulate_and_record(
            args, tb, pdk, points, workdir, bundle, started, git, ngspice, tc_summary,
            record_id=record_id,
        )
    except BaseException as exc:
        # Interrupted or crashed: keep the diagnostics, say plainly that this
        # bundle has no finished record, and let the exception propagate.
        mark_incomplete(bundle, f"run aborted: {type(exc).__name__}: {exc}")
        raise
    if rc is None:
        mark_incomplete(bundle, "record could not be written (see stderr of that run)")
        return 1
    finalize_bundle(bundle)
    return rc


def _stress_groups(tb: Testbench) -> dict[str, tuple[str, str]]:
    """``{stress measurement: (device model, metric)}`` the compact evidence
    form reduces a point's stress block by, from the bench's own ``stress``
    declaration: the spec :func:`stress.derive` parsed at load, read again
    from the manifest bytes the loader froze, with the checks it generated
    (``stress.compact_groups``). ``{}`` for a bench without a stress block,
    whose compact records then keep every line."""
    if tb.manifest_bytes is None or tb.directory is None:
        return {}
    manifest = load_strict(tb.manifest_bytes.decode("utf-8"))
    if stress.MANIFEST_KEY not in manifest:
        return {}
    spec = stress.parse_stress(manifest, tb.directory / MANIFEST_NAME)
    return stress.compact_groups(spec.devices, tb.checks)


def _simulate_and_record(
    args, tb, pdk, points, workdir, log_dir, started, git, ngspice, tc_summary, record_id
) -> int | None:
    """Run the grid and, for a recorded run (``record_id`` set), write its
    snapshot and record. Returns the exit code, or ``None`` if a reserved
    record could not be written."""
    backend = getattr(args, "backend", "local")
    evidence_form = getattr(args, "evidence_form", FULL_FORM)
    # Under the compact form the bundle takes no per-point log: the raw logs
    # and decks stay in the scratch workspace, and one file is written from
    # them once the grid is in. A disposable run keeps everything in scratch
    # whatever its form.
    compact = record_id is not None and evidence_form == COMPACT_FORM
    raw_dir = None if compact else log_dir
    # Resolved before the grid, so a stress block the form cannot reduce stops
    # the run with a clean error instead of after the whole grid.
    try:
        compact_groups = _stress_groups(tb) if compact else {}
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if backend == "batch":
        print(f"klt sim client log: {client_log_path(workdir)}", flush=True)
        try:
            results = run_grid_batch(
                tb, pdk, points, workdir, log_dir=raw_dir, timeout_s=args.timeout_s,
                num_threads=args.num_threads,
                capacity_wait_s=getattr(args, "wait_for_capacity", 600),
                max_workers=getattr(args, "batch_workers", 4),
                units_per_job=getattr(args, "units_per_job", None),
                max_in_flight=getattr(args, "max_in_flight", 4),
                capacity_retries=getattr(args, "capacity_retries", 0),
                retry_interrupted=getattr(args, "retry_interrupted", 0),
                launch_timeout_s=getattr(args, "launch_timeout", None),
            )
        except BatchRunError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return None if record_id is not None else 1
    else:
        results = run_grid(
            tb, pdk, points, workdir, jobs=args.jobs, log_dir=raw_dir,
            num_threads=args.num_threads, timeout_s=args.timeout_s
        )

    if record_id is None:
        # Disposable run: the same shared analysis the record builder runs
        # (report.analyze_results) drives the diagnostics directly.
        analysis = analyze_results(tb, points, results)
        _print_diagnostics(
            analysis["n_ok"], len(results), analysis["failures"], analysis["reconciliation"]
        )
        print("--no-write (or --sabotage): nothing recorded")
        print(f"decks and logs: {workdir}")
        ok = (analysis["reconciliation"]["complete"] and not analysis["failures"]
              and analysis["n_ok"] == len(results))
        return 0 if ok else 1

    wall_seconds = (_dt.datetime.now(_dt.timezone.utc) - started).total_seconds()
    if compact:
        write_compact_points(log_dir, record_id, results, compact_groups)
    record = build_record(
        tb, pdk, points, results, ngspice, SIM_DIR.parent, record_id,
        started.isoformat(), wall_seconds, claim=args.claim or tb.claim,
        supersedes=args.supersedes or "", subset_reason=getattr(args, "subset_reason", ""),
        git=git, toolchain=tc_summary, evidence_dir=log_dir, evidence_form=evidence_form,
    )
    # The record already carries the run's one analysis (build_record ran
    # it); print its failures and reconciliation so the terminal output,
    # exit status and saved evidence cannot disagree.
    _print_diagnostics(
        record["grid"]["points_ok"], len(results),
        record["checks"]["failures"], record["reconciliation"],
    )
    try:
        write_netlist_snapshot(tb, tb.experiment_dir, record_id)
        path = write_record(record, tb.experiment_dir)
    except RecordExists as exc:
        print(f"error: {exc}", file=sys.stderr)
        return None
    print(f"wrote {path}")
    if record.get("evidence_form") == COMPACT_FORM:
        print(f"compact evidence: {log_dir / COMPACT_FILENAME} "
              f"(raw logs and decks kept in scratch: {workdir})")
    else:
        print(f"raw logs and decks: {log_dir}")
    # The exit status is the record's verdict, so the two cannot disagree.
    return 0 if record["status"] in PASSING_STATUSES else 1


#: Record verdicts a recorded `run` exits 0 for (``error`` / ``fail`` exit 1).
PASSING_STATUSES = frozenset({"pass", "characterized"})


def _print_diagnostics(n_ok: int, n_results: int, failures, reconciliation: dict) -> None:
    """A run's terminal diagnostics, printed from one shared analysis: a
    disposable run from its own report.analyze_results call, a recorded run
    from the record that analysis already produced."""
    print(f"{n_ok}/{n_results} points ok")
    for failure in failures:
        print(f"FAIL: {describe_failure(failure)}", file=sys.stderr)
    _print_reconciliation(reconciliation)


def _print_reconciliation(reconciliation: dict) -> None:
    """Explain, on stderr, why a result set does not match its grid."""
    if reconciliation["complete"]:
        return
    print(f"ERROR: results do not reconcile with the requested grid "
          f"({reconciliation['results']} result(s) for "
          f"{reconciliation['requested']} requested point(s))", file=sys.stderr)
    for problem in reconciliation["problems"]:
        print(f"  - {problem}", file=sys.stderr)
    for kind in ("missing", "duplicate", "unexpected"):
        samples = reconciliation.get(f"{kind}_samples") or []
        if samples:
            shown = ", ".join(
                f"{s['corner']}/{s['temp_c']:g}C/{s['vdd']:g}V" for s in samples)
            more = reconciliation[kind] - len(samples)
            print(f"    {kind}: {shown}" + (f" (+{more} more)" if more > 0 else ""),
                  file=sys.stderr)


def _grid_incomplete(results, points, measure_names) -> str | None:
    """Why a selftest grid cannot support a sensitivity verdict, or None.

    A grid is usable only if it returned one result per requested point and
    every result is status ``ok`` with no ``missing`` and every requested
    measurement present (``axis_sensitivity`` silently drops anything else).
    """
    # Identity, not count: a duplicate replacing a missing point preserves
    # the length, so reconcile by PVT identity exactly as `run` does.
    reconciliation = reconcile_results(points, results)
    if not reconciliation["complete"]:
        return "; ".join(reconciliation["problems"])
    bad = [r for r in results if r.status != "ok"]
    if bad:
        return f"{len(bad)}/{len(results)} points did not succeed (status {bad[0].status})"
    for r in results:
        absent = sorted({*r.missing, *(n for n in measure_names if n not in r.measurements)})
        if absent:
            return f"point is missing measurements: {', '.join(absent)}"
    return None


def cmd_corner(args: argparse.Namespace) -> int:
    """Run one named process corner at every temperature and supply of its
    manifest, and append the evidence record (``run`` underneath)."""
    name = args.corner.strip()
    if name in CORNER_SETS and name not in CORNERS:
        names = CORNER_SETS[name]
        print(f"error: {name!r} is a corner set ({len(names)} corners: {', '.join(names)}); "
              "the corner command runs one corner -- name one of them, or use "
              f"'run --corners {name}'", file=sys.stderr)
        return 2
    if "," in name:
        print(f"error: {name!r} is a list of corners; the corner command runs one corner "
              f"-- name one, or use 'run --corners {name}'", file=sys.stderr)
        return 2
    args.corners = name
    args.sabotage = False
    args.subset_reason = (
        f"single named process corner {name!r}: one transistor x resistor corner at every "
        "temperature and supply of the manifest, run by 'harness.cli corner'; not a "
        "process-corner matrix"
    )
    return cmd_run(args)


def cmd_point(args: argparse.Namespace) -> int:
    """Run one named process corner at one temperature and one supply of its
    manifest -- one PVT point -- and append the evidence record (``run``
    underneath; ``corner`` with the environment fixed too)."""
    name = args.corner.strip()
    if name in CORNER_SETS and name not in CORNERS:
        names = CORNER_SETS[name]
        print(f"error: {name!r} is a corner set ({len(names)} corners: {', '.join(names)}); "
              "the 'point' command runs one corner -- name one of them, or use "
              f"'run --corners {name}'", file=sys.stderr)
        return 2
    if "," in name:
        print(f"error: {name!r} is a list of corners; the 'point' command runs one corner "
              f"-- name one, or use 'run --corners {name}'", file=sys.stderr)
        return 2
    args.corners = name
    args.sabotage = False
    args.subset_reason = (
        f"single PVT point {name!r} at {args.temperature:g} C and {args.supply:g} V: one "
        "transistor x resistor corner at one temperature and one supply of the manifest, run "
        "by 'harness.cli point'; not a process-corner matrix"
    )
    return cmd_run(args)


def cmd_selftest(args: argparse.Namespace) -> int:
    """Negative-control self-test: sabotaged corners must fail sensitivity."""
    try:
        tb = load(args.experiment)
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    # Same selection contract as `run`: --corners, else the manifest, else
    # the generic default -- so the negative control exercises the corners
    # the testbench actually records evidence with.
    normal = _select_corners(args, tb)
    if normal is None:
        return 2
    if len({corner.sections for corner in normal}) < 2:
        names = ", ".join(corner.name for corner in normal)
        print(f"error: selftest needs at least two corners with different model sections "
              f"to show corner switching takes effect; selection resolves to: {names}",
              file=sys.stderr)
        return 2

    pdk = _resolve_pdk()
    if pdk is None:
        return 1
    if not _sections_ok(pdk, normal):
        return 2

    # Same pin preflight as `run`, before any workspace or grid launch.
    pre = _toolchain_preflight(pdk, args.allow_toolchain_drift, warn_on_override=True)
    if isinstance(pre, int):
        return pre

    sabotaged = sabotage(normal)

    # One exclusive workspace per invocation, with the two grids as children,
    # so concurrent selftests never share a deck.
    workdir = _allocate_workspace(args.workdir or tb.experiment_dir / "_selftest", "selftest")
    if workdir is None:
        return 1
    if not _freeze_inputs(tb, workdir / FROZEN_DIRNAME):
        return 1
    # A swept bench is run swept: its fragment may only be defined at a
    # swept level (a current source set by ``tail_current``), and the
    # negative control is about corner sections, not about the sweep.
    normal_points = _grid(tb, normal)
    sabotaged_points = _grid(tb, sabotaged)
    normal_results = run_grid(tb, pdk, normal_points, workdir / "normal", jobs=args.jobs)
    sabotaged_results = run_grid(tb, pdk, sabotaged_points, workdir / "sabotaged", jobs=args.jobs)

    measure_names = list(tb.measure)
    # Simulator failure is not a collapsed sensitivity: both grids must be
    # complete and successful before process movement is judged. Scratch
    # dirs are kept for diagnosis.
    for label, results, points in (
        ("normal", normal_results, normal_points),
        ("sabotaged", sabotaged_results, sabotaged_points),
    ):
        problem = _grid_incomplete(results, points, measure_names)
        if problem:
            print(f"FAIL: {label} grid incomplete or failed — {problem}; "
                  f"diagnostics kept in {workdir}", file=sys.stderr)
            return 1
    normal_sensitivity = axis_sensitivity(normal_results, measure_names)
    sabotaged_sensitivity = axis_sensitivity(sabotaged_results, measure_names)

    process_moved_normally = any(
        (normal_sensitivity.get(name) or {}).get("process", {}).get("max_pct") not in (None, 0)
        for name in measure_names
    )
    process_moved_sabotaged = any(
        (sabotaged_sensitivity.get(name) or {}).get("process", {}).get("max_pct") not in (None, 0)
        for name in measure_names
    )

    # Sabotage keeps corner names, so a verifiable process comparison still
    # shows >= 2 levels; a measure with a zero mean has no defined spread, so
    # at least one measure must yield a measured (possibly zero) spread.
    sab_process = [(sabotaged_sensitivity.get(n) or {}).get("process", {}) for n in measure_names]
    if any(p.get("levels", 0) < 2 for p in sab_process) or all(
        p.get("max_pct") is None for p in sab_process
    ):
        print("FAIL: sabotaged grid has no measurable process comparison "
              "(fewer than two process levels or no defined spread)", file=sys.stderr)
        return 1
    if not process_moved_normally:
        print("FAIL: process corner had no measurable effect even without sabotage — "
              "the corner sweep may not be taking effect at all", file=sys.stderr)
        return 1
    if process_moved_sabotaged:
        print("FAIL: sabotaged run still shows process-corner sensitivity — corner "
              "switching is not taking effect (every corner simulated as typical)",
              file=sys.stderr)
        return 1
    print("ok: corner switching demonstrably changes the simulated result")
    return 0


def _int_at_least(minimum: int):
    """argparse type: an integer >= minimum, else a usage error (exit 2)."""
    def parse(text: str) -> int:
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"invalid integer value: {text!r}") from None
        if value < minimum:
            raise argparse.ArgumentTypeError(f"must be >= {minimum} (got {value})")
        return value
    return parse


def _tmax_scale(text: str) -> float:
    """argparse type: a factor for the oscillator bench's maximum time step
    that changes it (finite, positive, not 1), else a usage error (exit 2)."""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid number: {text!r}") from None
    if not math.isfinite(value) or value <= 0 or value == 1:
        raise argparse.ArgumentTypeError(
            f"must be a positive number other than 1 (0.5 halves the maximum step), got {text!r}"
        )
    return value


def _add_run_flags(parser: argparse.ArgumentParser) -> None:
    """The flags ``run`` and ``corner`` share: how to execute and record."""
    parser.add_argument("--jobs", type=_int_at_least(1), default=1)
    parser.add_argument("--num-threads", type=_int_at_least(0), default=0)
    parser.add_argument("--timeout-s", type=_int_at_least(1), default=DEFAULT_TIMEOUT_S,
                        help="wall-clock limit per ngspice point in seconds (default: %(default)s)")
    parser.add_argument("--backend", choices=("local", "batch"), default="local",
                        help="execution backend: local ngspice (default) or klt sim batch fleet")
    parser.add_argument("--wait-for-capacity", type=_int_at_least(0), default=600,
                        help="seconds to wait for batch fleet capacity (--backend batch)")
    parser.add_argument("--workdir", default="",
                        help="parent directory for this run's own scratch workspace "
                             "(default: sim/<slug>/_build/)")
    parser.add_argument("--claim", default="")
    parser.add_argument("--supersedes", default="")
    parser.add_argument("--no-write", action="store_true",
                        help="simulate but write no record")
    parser.add_argument("--allow-toolchain-drift", action="store_true")
    parser.add_argument("--evidence-form", choices=EVIDENCE_FORMS, default=FULL_FORM,
                        help="what a recorded run keeps per point in its bundle "
                             "corners/<record-id>/: 'full' (default) the simulator's whole "
                             "output as one log per point; 'compact' one file for the run "
                             "(points.txt) holding, per point, its measurement, .meas and "
                             "diagnostic lines verbatim and its stress block as the largest "
                             "value per device model and metric with the device that printed "
                             "it; the record states the form")
    parser.add_argument("--tmax-scale", type=_tmax_scale, default=None,
                        help="oscillator benches: multiply the manifest's maximum time step "
                             "(tran tmax) by this factor for the whole run, e.g. 0.5 for "
                             "the time-step check; the record states the step taken and the "
                             "one the manifest states")
    parser.add_argument("--batch-workers", type=_int_at_least(1), default=4,
                        help="--backend batch: the workers the request asks the fleet's job "
                             "for (options.max_workers; default 4)")
    parser.add_argument("--units-per-job", type=_int_at_least(1), default=None,
                        help="--backend batch: cut the grid, in order, into fleet jobs of at "
                             "most this many points each when it is larger, and submit them "
                             "as one set (the fleet kills a job at its whole-job ceiling); "
                             "default: the whole grid is one job")
    parser.add_argument("--max-in-flight", type=_int_at_least(1), default=4,
                        help="with --units-per-job: how many of the run's jobs sit on the "
                             "fleet at once (default 4)")
    parser.add_argument("--launch-timeout", type=_int_at_least(1), default=None,
                        help="--backend batch: seconds per launch call (1 to 86400, klt default 900). "
                             "Requires a klt client that supports batch.launch_timeout_s. "
                             "--wait-for-capacity does not lengthen a call")
    parser.add_argument("--capacity-retries", type=_int_at_least(0), default=0,
                        help="with --units-per-job: re-submit a job the fleet refused for "
                             "capacity up to this many more times, with doubling backoff "
                             "(default 0)")
    parser.add_argument("--retry-interrupted", type=_int_at_least(0), default=0,
                        help="with --units-per-job: resume a job whose Spot instance the fleet "
                             "reclaimed mid-run up to this many more times (klt sim --batch-set "
                             "--retry-interrupted; default 0)")


def _experiment_dir(name: str) -> Path:
    """The ``sim/<slug>/`` directory an experiment argument names: the slug
    directory, its ``testbench/`` subdirectory or its manifest, resolved the
    way :func:`testbench.load` resolves it (relative to the caller's cwd)."""
    path = Path(name)
    if path.is_file() and path.name == "tb.json":
        path = path.parent
    if (path / "testbench" / "tb.json").is_file():
        path = path / "testbench"
    return path.parent


def cmd_compare(args: argparse.Namespace) -> int:
    """Compare two finished records of one experiment point by point, from
    their committed evidence (raw logs or the compact form's file), and
    print the table (a time-step check is two records of one bench, the
    second run with ``--tmax-scale``)."""
    try:
        comparison = compare_records(
            _experiment_dir(args.experiment), args.first.strip(), args.second.strip()
        )
    except RecordMismatch as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(render_comparison(comparison), end="")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sim-harness", description=__doc__)
    parser.add_argument("--version", action="version", version=f"sim-harness-core {HARNESS_VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="list experiments with a testbench")
    p_list.set_defaults(func=cmd_list)

    p_compare = sub.add_parser(
        "compare",
        help="compare two finished records of an experiment point by point "
             "(e.g. a time-step check)")
    p_compare.add_argument("experiment", help="sim/<experiment-slug>/ (or its testbench/ dir)")
    p_compare.add_argument("first", help="record id of the first record")
    p_compare.add_argument("second", help="record id of the record it is compared with")
    p_compare.set_defaults(func=cmd_compare)

    p_run = sub.add_parser("run", help="run a testbench's PVT grid")
    p_run.add_argument("experiment", help="sim/<experiment-slug>/ (or its testbench/ dir)")
    p_run.add_argument("--corners", default=None,
                       help="comma-separated corner or corner-set names; overrides the "
                            "manifest's 'corners' (default: the manifest's selection)")
    p_run.add_argument("--point-list", type=Path,
                       help="file listing exact point IDs from this grid, one per line; "
                            "use to replay chosen operating settings at each PVT corner")
    p_run.add_argument("--subset-reason", default="",
                       help="why this recorded run covers only part of the mandated PVT "
                            "matrix; required (nonblank) for a recorded subset, recorded "
                            "verbatim beside the subset warning; not needed for a "
                            "full-matrix, --no-write or --sabotage run")
    p_run.add_argument("--sabotage", action="store_true",
                       help="force every corner to typical (implies --no-write)")
    _add_run_flags(p_run)
    p_run.set_defaults(func=cmd_run)

    p_corner = sub.add_parser(
        "corner",
        help="run one named process corner at every temperature and supply, and record it")
    p_corner.add_argument("experiment", help="sim/<experiment-slug>/ (or its testbench/ dir)")
    p_corner.add_argument("corner",
                          help="one registered process corner, e.g. tt, ff or ss_res_max "
                               "(not a corner set); every temperature and supply of the "
                               "manifest is run at it")
    _add_run_flags(p_corner)
    p_corner.set_defaults(func=cmd_corner, subset_reason="", sabotage=False)

    p_point = sub.add_parser(
        "point",
        help="run one named process corner at one temperature and one supply of its manifest, "
             "and record it")
    p_point.add_argument("experiment", help="sim/<experiment-slug>/ (or its testbench/ dir)")
    p_point.add_argument("corner",
                         help="one registered process corner, e.g. tt, ff or ss_res_max "
                              "(not a corner set)")
    p_point.add_argument("temperature", type=float,
                         help="one temperature of the manifest, in C, e.g. 25")
    p_point.add_argument("supply", type=float, help="one supply of the manifest, in V, e.g. 3.3")
    _add_run_flags(p_point)
    p_point.set_defaults(func=cmd_point, subset_reason="", sabotage=False)

    p_selftest = sub.add_parser("selftest", help="negative-control corner-switching self-test")
    p_selftest.add_argument("experiment")
    p_selftest.add_argument("--corners", default=None,
                            help="comma-separated corner or corner-set names; overrides the "
                                 "manifest's 'corners' (default: the manifest's selection)")
    p_selftest.add_argument("--jobs", type=_int_at_least(1), default=1)
    p_selftest.add_argument("--workdir", default="",
                            help="parent directory for this selftest's own scratch "
                                 "workspace (default: sim/<slug>/_selftest/)")
    p_selftest.add_argument("--allow-toolchain-drift", action="store_true",
                            help="proceed despite toolchain drift (printed as a warning; "
                                 "malformed pins still fail)")
    p_selftest.set_defaults(func=cmd_selftest)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
