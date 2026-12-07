"""Summaries, spec checks, and append-only evidence records.

GENERIC CORE: record-id minting, grid summaries, per-axis sensitivity (the
guard against a corner sweep that silently pins one axis to typical),
spec-check evaluation, and an append-only Markdown writer. None of this
reads a block-specific field by name -- it works over ``tb.measure`` /
``tb.checks`` (both generic, see testbench.py) and
``evidence.BaseExtensions.render_lines()`` (block-extensible, see
evidence.py).

Record id shape: ``<YYYYMMDD>-<HHMMSS>-<short-git-sha>``. A block's own
CLAUDE.md / evidence convention should state that sim/ results are
append-only evidence; this module makes that mechanical rather than a
manual promise: it never overwrites an existing record, minting a new
(still conforming) record-id on collision instead, and a correction is
expected to reference the prior record via ``supersedes`` rather than
editing it in place. A recorded run reserves its id *before* simulating
(:func:`reserve_record_id`, an atomic ``mkdir`` of ``corners/<record-id>/``)
so its raw logs and composed decks land in a bundle no other run can share.

EXTENSION POINT: :func:`build_record` bundles ``evidence.as_dict()``
untouched into the record, so a block's replacement ``BaseExtensions``
subclass (see evidence.py) needs no change here. A block wanting additional
*record-level* sections beyond what is here (e.g. a bespoke plot or extra
provenance block) should post-process the dict :func:`build_record` returns
before calling :func:`render_markdown`, or fork that one function -- the
minting/summary/check machinery above it stays shared.
"""

from __future__ import annotations

import datetime as _dt
import getpass
import hashlib
import math
import platform
import re
import socket
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from . import HARNESS_VERSION, UPSTREAM_PATTERN
from .corners import (
    DEFAULT_SUPPLY_TOLERANCE,
    DEFAULT_TEMPERATURES_C,
    FAMILIES,
    FULL_MATRIX_BUNDLES,
)
from .evidence import BaseExtensions
from .pdk import Pdk
from .runner import (
    COMPACT_FORM,
    FULL_FORM,
    PointResult,
    compact_block,
    parse_compact,
    parse_measurements,
)
from .stress import PDK_RATINGS
from .testbench import AXES, Testbench

#: Subdirectories of ``sim/<experiment-slug>/`` this module writes into.
SNAPSHOT_DIR = "netlist-snapshots"
RECORDS_DIR = "records"
#: Per-record evidence bundles: ``corners/<record-id>/`` holds each point's
#: raw simulator log and composed deck (``full`` form), or -- the ``compact``
#: form, ``--evidence-form compact`` -- the one file :data:`COMPACT_FILENAME`
#: with every point's compact record (:func:`write_compact_points`).
EVIDENCE_DIR = "corners"
COMPACT_FILENAME = "points.txt"
#: Present in a bundle until its record is written; see reserve_record_id.
INCOMPLETE_MARKER = "INCOMPLETE"

#: Maximum number of absent tuples listed in coverage metadata; the exact
#: total is always reported separately.
COVERAGE_SAMPLE_LIMIT = 5

def _sweep_coords(point: dict) -> tuple:
    """The swept-parameter coordinates of a serialized point, as a sorted
    ``((axis, label), ...)`` tuple; ``()`` for an unswept point or a record
    written before sweeps existed."""
    return tuple(sorted((point.get("sweep") or {}).items()))


_AXIS_GROUP_KEY = {
    "process": lambda p: (p["temp_c"], p["vdd"], _sweep_coords(p)),
    "temperature": lambda p: (p["corner"], p["vdd"], _sweep_coords(p)),
    "supply": lambda p: (p["corner"], p["temp_c"], _sweep_coords(p)),
}
#: Names of the fixed axes (in key order) for each swept axis's slices.
_AXIS_FIXED = {
    "process": ("temp_c", "vdd"),
    "temperature": ("corner", "vdd"),
    "supply": ("corner", "temp_c"),
}
_AXIS_LEVEL = {
    "process": lambda p: p["corner"],
    "temperature": lambda p: p["temp_c"],
    "supply": lambda p: p["vdd"],
}


def _git(*args: str, cwd: Path) -> str:
    try:
        out = subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True, check=False
        )
        return out.stdout.strip()
    except OSError:  # pragma: no cover - git always present in a scaffolded repo
        return ""


def git_provenance(repo_root: Path) -> dict:
    commit = _git("rev-parse", "HEAD", cwd=repo_root)
    dirty = bool(_git("status", "--porcelain", cwd=repo_root))
    return {
        "commit": commit or "unknown",
        "short": (commit[:7] if commit else "unknown"),
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD", cwd=repo_root) or "unknown",
        "dirty": dirty,
    }


def format_record_id(short_sha: str, when: _dt.datetime) -> str:
    """``<YYYYMMDD>-<HHMMSS>-<short-git-sha>``."""
    return f"{when.strftime('%Y%m%d-%H%M%S')}-{short_sha}"


#: Shape of a record id as :func:`format_record_id` mints it. The sha part is
#: the 7-char short sha from :func:`git_provenance`, or the literal
#: ``unknown`` when git is unavailable. Anchored, with no path separators or
#: dots, so a value that matches can be joined onto a path safely.
RECORD_ID_RE = re.compile(r"^\d{8}-\d{6}-[0-9A-Za-z]+$")


def record_exists(experiment_dir: Path, record_id: str) -> bool:
    """Does ``record_id`` name a finished Markdown record in this experiment?

    For validating a reference to a prior record (``supersedes``), not for
    reservation: unlike :func:`_id_taken`, a netlist snapshot or an evidence
    bundle alone does not count -- only ``records/<record-id>.md`` as a
    regular file, which :func:`write_record` creates exclusively with its
    full text. A value not matching :data:`RECORD_ID_RE` is rejected before
    any path is built from it. Record contents are not parsed.
    """
    if not RECORD_ID_RE.fullmatch(record_id):  # fullmatch: no trailing "\n"
        return False
    return (experiment_dir / RECORDS_DIR / f"{record_id}.md").is_file()


def _id_taken(experiment_dir: Path, record_id: str) -> bool:
    return (experiment_dir / RECORDS_DIR / f"{record_id}.md").exists() or (
        experiment_dir / SNAPSHOT_DIR / f"{record_id}.spice"
    ).exists()


def reserve_record_id(
    repo_root: Path,
    experiment_dir: Path,
    when: _dt.datetime | None = None,
    git: dict | None = None,
) -> tuple[str, Path]:
    """Exclusively reserve a fresh ``<record-id>`` and its evidence bundle.

    Ownership is claimed by atomically creating
    ``<experiment_dir>/corners/<record-id>/`` (``mkdir`` without
    ``exist_ok``): of any number of concurrent callers, exactly one creates a
    given directory, and the others advance the timestamp and try the next
    id. The id shape stays ``<YYYYMMDD>-<HHMMSS>-<short-git-sha>``.

    The new bundle starts with an :data:`INCOMPLETE_MARKER` file; it is only
    removed by :func:`finalize_bundle` once the record has been written, so
    an interrupted or failed run leaves its diagnostics in place, explicitly
    marked as not a finished record. Returns ``(record_id, bundle_dir)``.
    """
    when = when or _dt.datetime.now(_dt.timezone.utc)
    short_sha = (git or git_provenance(repo_root))["short"]
    evidence_root = experiment_dir / EVIDENCE_DIR
    evidence_root.mkdir(parents=True, exist_ok=True)
    while True:
        record_id = format_record_id(short_sha, when)
        when += _dt.timedelta(seconds=1)
        if _id_taken(experiment_dir, record_id):
            continue
        bundle = evidence_root / record_id
        try:
            bundle.mkdir()
        except FileExistsError:
            continue
        (bundle / INCOMPLETE_MARKER).write_text(
            f"Evidence bundle reserved for record {record_id} at "
            f"{_dt.datetime.now(_dt.timezone.utc).isoformat()}.\n"
            "No finished record has been written for it; the files here are "
            "diagnostics only, not evidence.\n"
        )
        return record_id, bundle


def mark_incomplete(bundle_dir: Path, reason: str) -> None:
    """Record why a reserved bundle never became a finished record. Keeps
    every diagnostic already in the bundle; only appends to the marker."""
    marker = bundle_dir / INCOMPLETE_MARKER
    with marker.open("a") as fh:
        fh.write(f"{_dt.datetime.now(_dt.timezone.utc).isoformat()}: {reason}\n")


def finalize_bundle(bundle_dir: Path) -> None:
    """Drop the :data:`INCOMPLETE_MARKER` once the record has been written."""
    (bundle_dir / INCOMPLETE_MARKER).unlink(missing_ok=True)


def compact_header(record_id: str, stress_models: list[str]) -> list[str]:
    """The opening lines of a compact evidence file: what the form keeps,
    what it does not, and how a block is read. The same for every record
    but its id and the device models its stress block names."""
    return [
        (f"# Compact evidence of record {record_id}, sim-harness-core v{HARNESS_VERSION} "
         f"(--evidence-form {COMPACT_FORM}). Do not edit."),
        "# One block per point, opened by \"## <artifact id>\". A block is that point's ngspice output,",
        "# verbatim and in order, without what carries nothing: blank lines, the \"Reference value\"",
        "# notices, the solver and data-row notices and the initial-transient solution table. Every",
        "# measurement line (m_<name> = <value>), every .meas result and every Note, Warning and Error",
        "# line is kept.",
        "# The stress block's per-device lines are replaced by the largest value per device model and",
        "# metric with the device that printed it: s_<model>_<metric> = <value> <device>"
        + (f" (models: {', '.join(stress_models)})." if stress_models else " (none here)."),
        "# A point whose measurements are incomplete keeps all of its lines. The ratings these",
        "# lines are checked against are in the record (records/<record id>.md, \"Device ratings and",
        "# PDK sources\"), which also holds every point's verdict. A point's full output is",
        "# regenerated from frozen/ by harness.runner.compose_deck. See sim/harness/README.md.",
    ]


def write_compact_points(
    bundle: Path,
    record_id: str,
    results: list[PointResult],
    stress_groups: dict[str, tuple[str, str]] | None = None,
) -> Path:
    """Write a bundle's compact evidence, ``corners/<record-id>/points.txt``:
    :func:`compact_header`, then one block per result in grid order
    (:func:`runner.compact_block`), each read from the raw log the run left
    in its scratch workspace, which stays disposable. A result with no log
    -- a point the batch fleet never returned -- gets a block saying so, so
    the file holds every point of the grid as the record's table does.
    Returns the path.
    """
    models = sorted({model for model, _ in (stress_groups or {}).values()})
    lines = ["\n".join(compact_header(record_id, models)) + "\n"]
    for result in results:
        path = result.log_path
        output = (
            path.read_text(errors="replace") if path is not None and path.is_file()
            else "ERROR: no simulator output was kept for this point\n"
        )
        lines.append(compact_block(
            result.point.corner_id, output, stress_groups, reduce_stress=result.status == "ok",
        ))
    target = bundle / COMPACT_FILENAME
    target.write_text("".join(lines))
    return target


def summarize(results: list[PointResult], measure_names: list[str]) -> dict:
    """Min / max / mean / spread of each measurement across the PVT grid."""
    summary: dict[str, dict] = {}
    ok = [r for r in results if r.status == "ok"]
    for name in measure_names:
        samples = [(r.measurements[name], r.point.corner_id) for r in ok if name in r.measurements]
        if not samples:
            summary[name] = {"n": 0}
            continue
        values = [v for v, _ in samples]
        lo_value, lo_at = min(samples, key=lambda s: s[0])
        hi_value, hi_at = max(samples, key=lambda s: s[0])
        mean = sum(values) / len(values)
        spread_pct = (hi_value - lo_value) / abs(mean) * 100.0 if mean else None
        summary[name] = {
            "n": len(values),
            "min": lo_value,
            "min_at": lo_at,
            "max": hi_value,
            "max_at": hi_at,
            "mean": mean,
            "spread_pct": spread_pct,
        }
    return summary


def _spread_pct(values: list[float]) -> float | None:
    if len(values) < 2:
        return None
    mean = sum(values) / len(values)
    if not mean:
        return None
    return (max(values) - min(values)) / abs(mean) * 100.0


def axis_sensitivity(results: list[PointResult], measure_names: list[str]) -> dict:
    """Per-axis spread: does *each* PVT axis move each measurement?

    For axis ``a``, the grid is sliced into groups in which the other two
    axes are held fixed, so the only thing varying inside a group is ``a``.
    ``min_pct`` is the weakest slice (what a ``min_spread_pct_by_axis`` floor
    is checked against, so a single stuck slice cannot hide behind the
    others); ``max_pct`` is the strongest. Swept slices whose relative spread
    is undefined (zero mean) are listed in ``undefined_slices`` and make any
    configured per-axis check fail -- they are never dropped or read as 0.
    Fewer than two distinct levels
    means the axis was never swept -- reported as unverifiable, not a pass.
    """
    ok = [r for r in results if r.status == "ok"]
    points = [(r.point.as_dict(), r.measurements) for r in ok]

    out: dict[str, dict] = {}
    for name in measure_names:
        per_axis: dict[str, dict] = {}
        rows = [(p, m[name]) for p, m in points if name in m]
        for axis in AXES:
            levels = {_AXIS_LEVEL[axis](p) for p, _ in rows}
            groups: dict[tuple, list[float]] = defaultdict(list)
            for point, value in rows:
                groups[_AXIS_GROUP_KEY[axis](point)].append(value)
            spreads: list[float] = []
            undefined: list[dict] = []
            for key, values in groups.items():
                spread = _spread_pct(values)
                if spread is not None:
                    spreads.append(spread)
                elif len(values) >= 2:
                    # Swept slice whose relative spread is undefined (zero
                    # mean). Never drop it or call it 0: keep it so the
                    # per-axis checks can fail on it by name.
                    undefined.append(
                        {
                            "fixed": dict(zip(_AXIS_FIXED[axis], key)),
                            "reason": "zero mean -- relative spread undefined",
                            "values": list(values),
                        }
                    )
            per_axis[axis] = {
                "levels": len(levels),
                "groups": len(groups),
                "min_pct": min(spreads) if spreads else None,
                "max_pct": max(spreads) if spreads else None,
                "undefined_slices": undefined,
            }
        out[name] = per_axis
    return out


def evaluate_checks(
    checks: dict[str, dict],
    results: list[PointResult],
    summary: dict,
    sensitivity: dict | None = None,
    allow_unswept_axes: bool = False,
) -> list[dict]:
    """Return a list of check failures (empty list == everything passed).

    ``allow_unswept_axes`` downgrades "this axis was never swept, so its
    sensitivity is unverifiable" from a failure to a silent skip -- only set
    for runs already declared non-evidence (``--no-write``) or that carry a
    written subset justification.
    """
    sensitivity = sensitivity or {}
    failures: list[dict] = []

    def _bad(x) -> bool:
        # NaN makes every comparison False, i.e. a silent pass -- refuse it.
        return x is not None and (
            isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x)
        )

    def _nonfinite(name, kind, limit, value, at, **extra):
        failures.append(
            {"measurement": name, "kind": kind, **extra, "limit": limit, "value": value,
             "at": at, "note": "nonfinite limit or value -- cannot compare"}
        )

    for name, spec in checks.items():
        low = spec.get("min")
        high = spec.get("max")
        if low is not None or high is not None:
            for result in results:
                if result.status != "ok" or name not in result.measurements:
                    continue
                value = result.measurements[name]
                if _bad(value) or _bad(low) or _bad(high):
                    _nonfinite(name, "min/max", {"min": low, "max": high}, value,
                               result.point.corner_id)
                    continue
                if low is not None and value < low:
                    failures.append(
                        {"measurement": name, "kind": "min", "limit": low, "value": value,
                         "at": result.point.corner_id}
                    )
                if high is not None and value > high:
                    failures.append(
                        {"measurement": name, "kind": "max", "limit": high, "value": value,
                         "at": result.point.corner_id}
                    )
        for kind, limit in (
            ("max_spread_pct", spec.get("max_spread_pct")),
            ("min_spread_pct", spec.get("min_spread_pct")),
        ):
            if limit is None:
                continue
            observed = (summary.get(name) or {}).get("spread_pct")
            if _bad(limit) or _bad(observed):
                _nonfinite(name, kind, limit, observed, "grid")
                continue
            violated = (
                observed is None
                or (kind == "max_spread_pct" and observed > limit)
                or (kind == "min_spread_pct" and observed < limit)
            )
            if violated:
                failures.append(
                    {"measurement": name, "kind": kind, "limit": limit, "value": observed, "at": "grid"}
                )
        for kind, key, reduce_key in (
            ("min_spread_pct_by_axis", "min_spread_pct_by_axis", "min_pct"),
            ("max_spread_pct_by_axis", "max_spread_pct_by_axis", "max_pct"),
        ):
            for axis, limit in (spec.get(key) or {}).items():
                stats = (sensitivity.get(name) or {}).get(axis) or {}
                if stats.get("levels", 0) < 2:
                    if allow_unswept_axes:
                        continue
                    failures.append(
                        {"measurement": name, "kind": kind, "axis": axis, "limit": limit,
                         "value": None, "at": f"axis:{axis}",
                         "note": "axis was never swept — sensitivity unverifiable"}
                    )
                    continue
                undefined = stats.get("undefined_slices") or []
                if undefined and not _bad(limit):
                    for sl in undefined:
                        failures.append(
                            {"measurement": name, "kind": kind, "axis": axis, "limit": limit,
                             "value": None, "at": f"axis:{axis}", "fixed": sl["fixed"],
                             "note": f"swept slice at fixed {sl['fixed']} has undefined "
                                     f"relative spread ({sl['reason']}) -- cannot verify"}
                        )
                    continue
                observed = stats.get(reduce_key)
                if _bad(limit) or _bad(observed):
                    _nonfinite(name, kind, limit, observed, f"axis:{axis}", axis=axis)
                    continue
                violated = (
                    observed is None
                    or (kind == "min_spread_pct_by_axis" and observed < limit)
                    or (kind == "max_spread_pct_by_axis" and observed > limit)
                )
                if violated:
                    failures.append(
                        {"measurement": name, "kind": kind, "axis": axis, "limit": limit,
                         "value": observed, "at": f"axis:{axis}"}
                    )
    return failures


def environment(
    pdk: Pdk,
    ngspice: str,
    repo_root: Path,
    git: dict | None = None,
    toolchain: dict | None = None,
) -> dict:
    """Reproducibility provenance for the record.

    ``git`` should be sampled *before* the run starts -- the harness writes
    its own per-corner logs into the tracked evidence tree, so sampling
    afterwards would report every record as taken against a dirty tree.
    """
    try:
        user = getpass.getuser()
    except Exception:  # pragma: no cover - unusual environments
        user = "unknown"
    return {
        "harness_version": HARNESS_VERSION,
        "harness_upstream": UPSTREAM_PATTERN,
        "ngspice": ngspice,
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "host": socket.gethostname(),
        "user": user,
        "pdk": pdk.provenance(),
        "git": git if git is not None else git_provenance(repo_root),
        "toolchain": toolchain or {},
    }


def _tuple_coverage(tuples: set, expected: set) -> dict:
    """Coverage of ``expected`` (process, temp, vdd) tuples by ``tuples``.

    Counts are over unique normalized tuples, so repeats never fill holes.
    ``absent_samples`` is the first COVERAGE_SAMPLE_LIMIT absent tuples in
    sorted order; ``absent`` is the exact total.
    """
    absent = sorted(expected - tuples)
    return {
        "complete": not absent,
        "expected": len(expected),
        "observed": len(tuples & expected),
        "absent": len(absent),
        "absent_samples": [
            {"corner": c, "temp_c": t, "vdd": v}
            for c, t, v in absent[:COVERAGE_SAMPLE_LIMIT]
        ],
    }


def _fmt_tuple(sample: dict) -> str:
    text = f"{sample['corner']}/{sample['temp_c']:g} C/{sample['vdd']:.2f} V"
    sweep = sample.get("sweep") or {}
    if sweep:
        text += " [" + ", ".join(f"{axis}={label}" for axis, label in sweep.items()) + "]"
    return text


def _coverage_from_record(record: dict) -> dict | None:
    """Coverage for a record: stored metadata, else derived from retained
    point coordinates (observed-axis product only), else None (unknown).
    ``matrix.full`` and raw counts are never used to infer completeness."""
    stored = (record.get("matrix") or {}).get("coverage")
    if stored is not None:
        return stored
    pts = record.get("points") or []
    try:
        tuples = {
            (p["corner"], round(float(p["temp_c"]), 6), round(float(p["vdd"]), 6))
            for p in pts
        }
    except (KeyError, TypeError, ValueError):
        return None
    if not tuples:
        return None
    expected = {
        (c, t, v)
        for c in {x[0] for x in tuples}
        for t in {x[1] for x in tuples}
        for v in {x[2] for x in tuples}
    }
    cov = _tuple_coverage(tuples, expected)
    cov["basis"] = "observed-axes"
    return cov


def _point_key(point) -> tuple:
    """Actual point identity (process, temperature, supply, swept levels),
    never the rounded ``corner_id`` artifact name.

    The swept coordinates close the identity: a swept bench holds one result
    per level at the same PVT point, and without them every level after the
    first would read as a duplicate."""
    return (
        point.corner.name,
        round(point.temp_c, 6),
        round(point.vdd, 6),
        tuple(sorted((value.axis, value.label) for value in point.sweep)),
    )


def _key_samples(keys) -> list[dict]:
    samples = []
    for corner, temp, vdd, sweep in sorted(keys)[:COVERAGE_SAMPLE_LIMIT]:
        sample = {"corner": corner, "temp_c": temp, "vdd": vdd}
        if sweep:
            sample["sweep"] = dict(sweep)
        samples.append(sample)
    return samples


def reconcile_results(points, results) -> dict:
    """Compare the requested PVT points with the supplied results.

    Exactly one result per requested point is required. Reports missing
    requested points, duplicated result identities, and results for points
    that were never requested (each as an exact count plus the first
    COVERAGE_SAMPLE_LIMIT sorted samples). An empty requested grid is a
    problem of its own: there is nothing for a verdict to be about.
    ``complete`` is False whenever ``problems`` is nonempty.
    """
    requested = {_point_key(p) for p in points}
    counts: dict[tuple, int] = {}
    for r in results:
        key = _point_key(r.point)
        counts[key] = counts.get(key, 0) + 1
    missing = requested - set(counts)
    duplicate = {k for k, n in counts.items() if n > 1 and k in requested}
    unexpected = set(counts) - requested
    problems: list[str] = []
    if not requested:
        problems.append("empty requested grid: no PVT points were requested")
    if missing:
        problems.append(f"{len(missing)} requested point(s) have no result")
    if duplicate:
        problems.append(f"{len(duplicate)} requested point(s) have more than one result")
    if unexpected:
        problems.append(f"{len(unexpected)} result identity(ies) were never requested")
    return {
        "complete": not problems,
        "requested": len(requested),
        "results": len(results),
        "missing": len(missing),
        "missing_samples": _key_samples(missing),
        "duplicate": len(duplicate),
        "duplicate_samples": _key_samples(duplicate),
        "unexpected": len(unexpected),
        "unexpected_samples": _key_samples(unexpected),
        "problems": problems,
    }


def matrix_conformance(tb: Testbench, points) -> dict:
    """Is this run the full PVT matrix, or a subset?

    This block's full matrix is every MOS section with every resistor section
    (:data:`corners.FULL_MATRIX_BUNDLES`) at each of
    :data:`corners.DEFAULT_TEMPERATURES_C` and the +/-10 % supplies. A MOS-only
    sweep is a subset whatever its corner count: it leaves the resistors at
    typical, and the load resistors set this oscillator's frequency.

    A block's evidence convention should require the "corner matrix run"
    field to state the full matrix unless the record states why a subset was
    used; this returns what is missing so the caller can insist on a written
    justification instead of quietly recording a thinner run.
    """
    temps = {round(p.temp_c, 6) for p in points}
    supplies = {round(p.vdd, 6) for p in points}
    process = {p.corner.name for p in points}

    required_temps = {round(t, 6) for t in DEFAULT_TEMPERATURES_C}
    nominal = tb.nominal_supply_v
    required_supplies = {
        round(nominal * (1.0 - DEFAULT_SUPPLY_TOLERANCE), 6),
        round(nominal, 6),
        round(nominal * (1.0 + DEFAULT_SUPPLY_TOLERANCE), 6),
    }

    missing: list[str] = []
    if not required_temps <= temps:
        missing.append(
            "temperature: missing " + ", ".join(f"{t:g} C" for t in sorted(required_temps - temps))
        )
    if not required_supplies <= supplies:
        missing.append(
            "supply: missing " + ", ".join(f"{v:.2f} V" for v in sorted(required_supplies - supplies))
        )
    bundles = {tuple(p.corner.sections) for p in points}
    absent = sorted(FULL_MATRIX_BUNDLES - bundles)
    if absent:
        missing.append(
            "process: missing " + ", ".join("/".join(bundle) for bundle in absent)
            + " (a full matrix is every MOS section with every resistor section)"
        )

    # Tuple coverage: every observed process must appear at every required
    # temperature/supply, and the observed axes must form a full Cartesian
    # product (holes involving extra temperatures/supplies count too).
    tuples = {(p.corner.name, round(p.temp_c, 6), round(p.vdd, 6)) for p in points}
    expected = {
        (c, t, v)
        for c in process
        for t in (required_temps | temps)
        for v in (required_supplies | supplies)
    }
    coverage = _tuple_coverage(tuples, expected)
    if coverage["absent"]:
        shown = ", ".join(_fmt_tuple(x) for x in coverage["absent_samples"])
        more = coverage["absent"] - len(coverage["absent_samples"])
        missing.append(
            f"tuples: {coverage['absent']} of {coverage['expected']} "
            f"process/temperature/supply combinations absent (e.g. {shown}"
            + (f", and {more} more" if more > 0 else "") + ")"
        )
    return {"full": not missing, "missing": missing, "coverage": coverage}


def analyze_results(
    tb: Testbench,
    points,
    results: list[PointResult],
    allow_unswept_axes: bool = False,
) -> dict:
    """The one result analysis behind both a run's terminal diagnostics and
    its saved record: summary, per-axis sensitivity, limit-check failures
    and grid reconciliation, plus the ok-point count.

    ``build_record`` runs exactly this; a caller printing diagnostics calls
    it directly (disposable run) or reads the failures and reconciliation
    out of the record it produced (recorded run) instead of repeating the
    four calls beside it.
    """
    measure_names = list(tb.measure)
    summary = summarize(results, measure_names)
    sensitivity = axis_sensitivity(results, measure_names)
    failures = evaluate_checks(
        tb.checks, results, summary, sensitivity, allow_unswept_axes=allow_unswept_axes
    )
    # Reconcile before any verdict: limit checks skip absent points, so a
    # short/duplicated/foreign result list would otherwise pass vacuously.
    reconciliation = reconcile_results(points, results)
    return {
        "summary": summary,
        "sensitivity": sensitivity,
        "failures": failures,
        "reconciliation": reconciliation,
        "n_ok": sum(1 for r in results if r.status == "ok"),
    }


def _sweep_axes(points) -> list[dict]:
    """The swept axes of a grid as a record states them: every axis with its
    levels in first-seen order, each level with the parameters it assigns."""
    axes: dict[str, dict] = {}
    for point in points:
        for value in point.sweep:
            entry = axes.setdefault(value.axis, {"name": value.axis, "levels": []})
            if all(level["label"] != value.label for level in entry["levels"]):
                entry["levels"].append({"label": value.label, "params": dict(value.params)})
    return list(axes.values())


def build_record(
    tb: Testbench,
    pdk: Pdk,
    points,
    results: list[PointResult],
    ngspice: str,
    repo_root: Path,
    record_id: str,
    started_utc: str,
    wall_seconds: float,
    claim: str = "",
    supersedes: str = "",
    statistical_convention: str = "",
    subset_reason: str = "",
    git: dict | None = None,
    extensions: BaseExtensions | None = None,
    allow_unswept_axes: bool = False,
    toolchain: dict | None = None,
    evidence_dir: Path | None = None,
    evidence_form: str = FULL_FORM,
) -> dict:
    """Assemble the record dict.

    ``evidence_dir`` is the record's reserved bundle (see
    :func:`reserve_record_id`); when given, the record names it and every
    point's ``deck`` / ``log`` is an experiment-relative path into it. Under
    the ``compact`` evidence form (:data:`runner.COMPACT_FORM`) the bundle
    holds one file for every point, so each point's ``log`` names that file
    and no deck is retained.
    """
    analysis = analyze_results(tb, points, results, allow_unswept_axes=allow_unswept_axes)
    failures = analysis["failures"]
    n_ok = analysis["n_ok"]
    extensions = extensions if extensions is not None else tb.evidence
    compact = evidence_form == COMPACT_FORM

    if not analysis["reconciliation"]["complete"] or n_ok != len(results):
        status = "error"
    elif failures:
        status = "fail"
    elif extensions.is_characterization:
        # Measured values with provenance, not a verified specification.
        status = "characterized"
    else:
        status = "pass"

    corners = []
    seen = set()
    for point in points:
        if point.corner.name not in seen:
            seen.add(point.corner.name)
            corners.append(
                {"name": point.corner.name, "sections": list(point.corner.sections),
                 "description": point.corner.description}
            )

    serialized = [r.as_dict(base=tb.experiment_dir) for r in results]
    if compact:
        shared = (
            PointResult._ref("", evidence_dir / COMPACT_FILENAME, tb.experiment_dir)
            if evidence_dir else COMPACT_FILENAME
        )
        for point in serialized:
            point["log"] = shared
            point["deck"] = ""

    return {
        "record_id": record_id,
        "experiment": tb.experiment,
        "status": status,
        "started_utc": started_utc,
        "wall_seconds": round(wall_seconds, 2),
        "claim": claim or tb.claim,
        "supersedes": supersedes,
        "statistical_convention": statistical_convention,
        "subset_reason": subset_reason,
        "matrix": matrix_conformance(tb, points),
        "testbench": tb.provenance(),
        "environment": environment(pdk, ngspice, repo_root, git, toolchain),
        "evidence": extensions.as_dict(),
        "evidence_form": evidence_form,
        "grid": {
            "corners": corners,
            "temperatures_c": sorted({p.temp_c for p in points}),
            "supplies_v": sorted({p.vdd for p in points}),
            "sweep": _sweep_axes(points),
            "points": len(points),
            "points_ok": n_ok,
            "results": len(results),
        },
        "reconciliation": analysis["reconciliation"],
        "measure": dict(tb.measure),
        "checks": {"spec": tb.checks, "passed": not failures, "failures": failures},
        "summary": analysis["summary"],
        "sensitivity": analysis["sensitivity"],
        "evidence_dir": (
            PointResult._ref("", evidence_dir, tb.experiment_dir) if evidence_dir else ""
        ),
        "points": serialized,
        "_evidence_lines": extensions.render_lines(),
    }


def _fmt(value) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        if value != 0 and (abs(value) < 1e-3 or abs(value) >= 1e5):
            return f"{value:.6e}"
        return f"{value:.6g}"
    return str(value)


def describe_failure(failure: dict) -> str:
    axis = failure.get("axis")
    where = f" on the {axis} axis" if axis else ""
    note = failure.get("note")
    if note:
        return f"{failure['measurement']} {failure['kind']}{where}: {note}"
    return (
        f"{failure['measurement']} {failure['kind']}{where}="
        f"{_fmt(failure['limit'])} (got {_fmt(failure['value'])})"
    )


class RecordExists(RuntimeError):
    """Refused to overwrite an existing append-only record."""


_SNAPSHOT_BANNER = "* ======================================================================"


def _snapshot_block(label: str, source: str, digest: str, body: bytes) -> bytes:
    """One frozen file of a netlist snapshot: a header naming where it came
    from and its sha256, then the verbatim bytes."""
    header = "\n".join(
        [
            _SNAPSHOT_BANNER,
            f"* {label:<21}: {source}",
            f"* sha256               : {digest}",
            _SNAPSHOT_BANNER,
            "",
        ]
    )
    return header.encode("utf-8") + body


def write_netlist_snapshot(tb: Testbench, experiment_dir: Path, record_id: str) -> Path:
    """Freeze the DUT netlist(s) and the bench fragment for this record, so a
    later edit under ``testbench/`` or ``design/`` never changes what an
    existing record refers to.

    Every file a composed deck included ahead of the harness's own lines is
    written into the one snapshot, in composition order -- each ``dut`` entry
    first (in manifest order), then the fragment that instantiates it -- each
    behind a header with its repository path and sha256, the same digests the
    record's ``testbench`` provenance carries. That keeps one snapshot per
    record while still pinning everything the record's numbers depend on: a
    bench that names no ``dut`` snapshots just the fragment, as before.
    """
    out_dir = experiment_dir / SNAPSHOT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{record_id}.spice"
    if path.exists():
        raise RecordExists(f"{path} already exists; append-only evidence is never rewritten")
    # The captured bytes every point was simulated from, never a later read
    # of the live files; one buffer feeds the whole file.
    chunks = [
        "\n".join(
            [
                f"* Frozen netlist snapshot for record {record_id}",
                "* This is a verbatim copy taken at record time. Do not edit.",
                "",
            ]
        ).encode("utf-8")
    ]
    chunks += [
        _snapshot_block("DUT netlist", tb.repo_rel(src), digest, body)
        for src, digest, body in zip(tb.dut, tb.dut_sha256(), tb.captured_dut(), strict=True)
    ]
    body = tb.captured_netlist()
    chunks.append(
        _snapshot_block(
            "testbench fragment", tb.repo_rel(tb.netlist), hashlib.sha256(body).hexdigest(), body
        )
    )
    try:
        with open(path, "xb") as fh:
            fh.write(b"".join(chunks))
    except FileExistsError as exc:
        raise RecordExists(
            f"{path} already exists; append-only evidence is never rewritten"
        ) from exc
    return path


def _coverage_line(record: dict) -> str:
    cov = _coverage_from_record(record)
    if cov is None:
        return "Tuple coverage unknown (record predates coverage metadata)."
    basis = (" over the recorded axes"
             if cov.get("basis") == "observed-axes" else "")
    if cov["complete"]:
        return (f"Full-factorial tuple coverage{basis} "
                f"(process x temperature x supply): all {cov['expected']} "
                "combinations present.")
    shown = ", ".join(_fmt_tuple(x) for x in cov["absent_samples"])
    return (f"**Sparse tuple coverage{basis}**: {cov['absent']} of "
            f"{cov['expected']} combinations absent (e.g. {shown}).")


def _family_sections(corners: list[dict]) -> dict[str, list[str]]:
    """``{family: [sections used, in first-seen order]}`` over a record's
    corners, one entry per device family the corner bundles name
    (:data:`corners.FAMILIES` order)."""
    out: dict[str, list[str]] = {}
    for index, family in enumerate(FAMILIES):
        for corner in corners:
            sections = corner.get("sections") or []
            if index >= len(sections):
                continue
            out.setdefault(family, [])
            if sections[index] not in out[family]:
                out[family].append(sections[index])
    return out


def _sweep_level_lines(grid: dict) -> list[str]:
    """One bullet per swept axis of a grid: its levels, and -- where the axis
    sets parameters other than its own name, as a code resolved into bits --
    what each level assigns."""
    lines: list[str] = []
    for axis in grid.get("sweep") or []:
        levels = axis["levels"]
        names = {name for level in levels for name in level["params"]}
        if names == {axis["name"]}:
            text = ", ".join(level["label"] for level in levels)
        else:
            text = "; ".join(
                f"{level['label']} ("
                + ", ".join(f"{name}={value}" for name, value in level["params"].items()) + ")"
                for level in levels
            )
        lines.append(
            f"  - Swept parameter `{axis['name']}` ({len(levels)} level(s)): {text}"
        )
    return lines


def _corner_matrix_lines(record: dict) -> list[str]:
    """The "Corner matrix run" block: what was swept, in the layout of
    ``gf180-ldo``'s records (process, temperature, supply, coverage, and the
    full-matrix verdict with its justification when it is a subset)."""
    grid = record["grid"]
    lines = [
        "- **Corner matrix run**:",
        f"  - Process ({len(grid['corners'])} corner(s)): "
        + ", ".join(c["name"] for c in grid["corners"]),
    ]
    for family, sections in _family_sections(grid["corners"]).items():
        lines.append(f"  - {family} sections: " + ", ".join(sections))
    lines += [
        "  - Temperature: " + ", ".join(f"{t:g} C" for t in grid["temperatures_c"]),
        "  - Supply: " + ", ".join(f"{v:.2f} V" for v in grid["supplies_v"]),
        *_sweep_level_lines(grid),
        f"  - Requested matrix coverage: {grid['points']} points requested",
        (f"  - Completed result coverage: {grid['points_ok']} of "
         f"{grid['points']} requested points completed"
         + (f" ({grid['results']} results supplied)" if "results" in grid else "")),
        "  - " + _coverage_line(record),
    ]
    if record["matrix"]["full"]:
        lines.append("  - Full PVT matrix.")
    else:
        lines.append("  - **Subset of the mandated PVT matrix.** Gaps: "
                     + "; ".join(record["matrix"]["missing"]) + ".")
        lines.append("  - Justification: " + (record["subset_reason"] or "(none given)"))
    return lines


def _stress_devices(record: dict) -> list[dict]:
    return list((record.get("evidence") or {}).get("stress_devices") or [])


def _stress_measurement_names(devices: list[dict]) -> set[str]:
    names: set[str] = set()
    for dev in devices:
        prefix = dev["name"]
        if dev["kind"] in ("nmos", "pmos"):
            names.update(
                f"{prefix}_{suffix}" for suffix in ("vds", "vgs", "vgd", "vdb", "vdb_fwd")
            )
        else:
            names.update((f"{prefix}_vres", f"{prefix}_vsub"))
            if "current_max_a" in dev:
                names.add(f"{prefix}_ires")
    return names


def _stress_ratings_lines(devices: list[dict]) -> list[str]:
    """Authoritative PDK device ratings and document sources for monitored models."""
    models = sorted({dev["model"] for dev in devices})
    lines = ["", "## Device ratings and PDK sources", ""]
    lines += [
        "| Device model | Operating rating | Reference breakdowns / notes |",
        "|---|---|---|",
    ]
    for model in models:
        rating = PDK_RATINGS.get(model)
        if rating is None:
            continue
        summary_md = rating.summary.replace("|", "\\|")
        note_md = rating.breakdown_note.replace("|", "\\|")
        lines.append(f"| `{model}` | {summary_md} | {note_md} |")
    lines += ["", "Sources:", ""]
    seen_urls: set[tuple[str, str]] = set()
    for model in models:
        rating = PDK_RATINGS.get(model)
        if rating is None:
            continue
        for src in rating.sources:
            key = (src.document, src.section)
            if key in seen_urls:
                continue
            seen_urls.add(key)
            lines.append(
                f"- **{src.document}**, §{src.section} ({src.url}): {src.statement}"
            )
    return lines


def _stress_per_device_lines(record: dict, devices: list[dict]) -> list[str]:
    """Per-device worst-case table across the record's completed points."""
    ok_points = [p for p in record.get("points", []) if p.get("status") == "ok"]
    mos_devs = [d for d in devices if d["kind"] in ("nmos", "pmos")]
    res_devs = [d for d in devices if d["kind"] == "resistor"]
    lines = ["", "## Per-device worst-case stress"]

    def _worst(metric: str) -> tuple[float | None, str]:
        best_val: float | None = None
        best_at = ""
        for p in ok_points:
            m = p.get("measurements") or {}
            if metric not in m:
                continue
            val = m[metric]
            if best_val is None or val > best_val:
                best_val = val
                best_at = p["corner_id"]
        return best_val, best_at

    if mos_devs:
        lines += [
            "",
            "### MOSFETs (`nfet_03v3`, `pfet_03v3`)",
            "",
            (
                "| Device | Model | Role | Worst \\|Vds\\| (V) | Worst \\|Vgs\\| (V) | "
                "Worst \\|Vgd\\| (V) | Worst \\|Vdb\\| (V) | Worst Vdb_fwd (V) | Rating (V) | "
                "V Margin (V) | Worst at | Verdict |"
            ),
            "|---|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for dev in mos_devs:
            name = dev["name"]
            vmax = dev["voltage_max_v"]
            fwd_max = dev.get("vdb_fwd_max_v", 0.0) + dev.get("vdb_fwd_tolerance_v", 0.0)
            vds, at_ds = _worst(f"{name}_vds")
            vgs, at_gs = _worst(f"{name}_vgs")
            vgd, at_gd = _worst(f"{name}_vgd")
            vdb, at_db = _worst(f"{name}_vdb")
            fwd, at_fwd = _worst(f"{name}_vdb_fwd")
            v_entries = [(v, at) for v, at in ((vds, at_ds), (vgs, at_gs), (vgd, at_gd), (vdb, at_db)) if v is not None]
            if not v_entries:
                lines.append(
                    f"| `{name}` | `{dev['model']}` | {dev['role']} | n/a | n/a | n/a | n/a | n/a | "
                    f"<= {vmax:g} | n/a | n/a | ERROR |"
                )
                continue
            peak_v, peak_at = max(v_entries, key=lambda x: x[0])
            margin = vmax - peak_v
            failed_v = peak_v > vmax
            failed_fwd = fwd is not None and fwd > fwd_max
            if failed_v and failed_fwd:
                verdict = "FAIL (V, fwd)"
            elif failed_v:
                verdict = "FAIL (V)"
            elif failed_fwd:
                verdict = "FAIL (fwd)"
                peak_at = at_fwd
            else:
                verdict = "PASS"
            lines.append(
                f"| `{name}` | `{dev['model']}` | {dev['role']} "
                f"| {_fmt(vds)} | {_fmt(vgs)} | {_fmt(vgd)} | {_fmt(vdb)} | {_fmt(fwd)} "
                f"| <= {vmax:g} | {margin:.4f} | `{peak_at}` | {verdict} |"
            )

    if res_devs:
        has_i = any("current_max_a" in d for d in res_devs)
        lines += ["", "### Resistors (`ppolyf_u_1k`)", ""]
        if has_i:
            lines += [
                (
                    "| Device | Model | Role | Worst \\|Vres\\| (V) | Worst \\|Vsub\\| (V) | "
                    "Worst \\|Ires\\| (mA) | V Rating (V) | V Margin (V) | I Rating (mA) | Worst at | Verdict |"
                ),
                "|---|---|---|---|---|---|---|---|---|---|---|",
            ]
        else:
            lines += [
                (
                    "| Device | Model | Role | Worst \\|Vres\\| (V) | Worst \\|Vsub\\| (V) | "
                    "V Rating (V) | V Margin (V) | Worst at | Verdict |"
                ),
                "|---|---|---|---|---|---|---|---|---|",
            ]
        for dev in res_devs:
            name = dev["name"]
            vmax = dev["voltage_max_v"]
            vres, at_r = _worst(f"{name}_vres")
            vsub, at_s = _worst(f"{name}_vsub")
            ires, at_i = _worst(f"{name}_ires") if "current_max_a" in dev else (None, "")
            v_entries = [(v, at) for v, at in ((vres, at_r), (vsub, at_s)) if v is not None]
            if not v_entries:
                extra = " | n/a | n/a" if has_i else ""
                lines.append(
                    f"| `{name}` | `{dev['model']}` | {dev['role']} | n/a | n/a{extra} | "
                    f"<= {vmax:g} | n/a | n/a | ERROR |"
                )
                continue
            peak_v, peak_at = max(v_entries, key=lambda x: x[0])
            v_margin = vmax - peak_v
            failed_v = peak_v > vmax
            imax_a = dev.get("current_max_a")
            failed_i = imax_a is not None and ires is not None and ires > imax_a
            if failed_v and failed_i:
                verdict = "FAIL (V, I)"
            elif failed_v:
                verdict = "FAIL (V)"
            elif failed_i:
                verdict = "FAIL (I)"
                peak_at = at_i
            else:
                verdict = "PASS"
            if has_i:
                ires_ma = f"{ires * 1e3:.4f}" if ires is not None else "n/a"
                imax_ma = f"<= {imax_a * 1e3:g}" if imax_a is not None else "n/a"
                lines.append(
                    f"| `{name}` | `{dev['model']}` | {dev['role']} "
                    f"| {_fmt(vres)} | {_fmt(vsub)} | {ires_ma} "
                    f"| <= {vmax:g} | {v_margin:.4f} | {imax_ma} | `{peak_at}` | {verdict} |"
                )
            else:
                lines.append(
                    f"| `{name}` | `{dev['model']}` | {dev['role']} "
                    f"| {_fmt(vres)} | {_fmt(vsub)} "
                    f"| <= {vmax:g} | {v_margin:.4f} | `{peak_at}` | {verdict} |"
                )
    return lines


def _input_provenance_lines(record: dict) -> list[str]:
    """The "Input provenance" block: what was simulated and how it was
    measured -- every netlist with its sha256, the analysis and measurement
    commands of the deck, and the model sections each corner selected."""
    tbp = record.get("testbench") or {}
    lines: list[str] = []
    if not (tbp.get("manifest_sha256") or tbp.get("netlist_sha256")):
        return lines
    lines += ["", "## Input provenance"]
    if tbp.get("netlist_provenance"):
        lines.append(f"- **Netlist provenance**: {tbp['netlist_provenance']}")
    for entry in tbp.get("dut") or []:
        lines.append(f"- **DUT netlist**: `{entry['path']}` (sha256 `{entry['sha256']}`)")
    lines.append(f"- **Bench fragment**: `{tbp['netlist']}` "
                 f"(sha256 `{tbp.get('netlist_sha256')}`)")
    lines.append(f"- **Manifest sha256**: `{tbp.get('manifest_sha256')}`")
    for entry in tbp.get("inputs") or []:
        lines.append(f"- **Input file**: `{entry['path']}` (sha256 `{entry['sha256']}`)")
    if tbp.get("frozen_manifest") and tbp.get("frozen_netlist"):
        lines.append(f"- **Retained manifest**: `{tbp['frozen_manifest']}`")
        lines.append(f"- **Retained netlist fragment**: `{tbp['frozen_netlist']}`")
    if tbp.get("frozen_dut"):
        lines.append("- **Retained DUT netlist(s)**: "
                     + ", ".join(f"`{ref}`" for ref in tbp["frozen_dut"]))
    if tbp.get("frozen_inputs"):
        lines.append("- **Retained input file(s)**: "
                     + ", ".join(f"`{ref}`" for ref in tbp["frozen_inputs"]))
    if tbp.get("analyses"):
        lines.append("- **Analysis and measurement commands**:")
        lines += [f"  - `{command}`" for command in tbp["analyses"]]
    if record.get("measure"):
        stress_devs = _stress_devices(record)
        stress_names = _stress_measurement_names(stress_devs)
        non_stress = [(k, v) for k, v in record["measure"].items() if k not in stress_names]
        lines.append("- **Measurements**:")
        lines += [f"  - `{name} = {expr}`" for name, expr in non_stress]
        if stress_devs:
            n_stress = len(record["measure"]) - len(non_stress)
            lines.append(
                f"  - plus {n_stress} whole-transient per-device stress measurements "
                f"over {len(stress_devs)} monitored devices (derived from `stress.devices`)"
            )
    params = tbp.get("params") or {}
    if params:
        lines.append("- **Operating conditions** (deck parameters): "
                     + ", ".join(f"`{key} = {value}`" for key, value in params.items()))
    lines += ["", "Per-corner model sections used:", ""]
    for corner in record["grid"]["corners"]:
        lines.append(f"- `{corner['name']}`: {' '.join(corner['sections'])}")
    return lines


def _limits_text(spec: dict) -> str:
    return ", ".join(
        f"{key}={_fmt(spec[key])}"
        for key in ("min", "max", "max_spread_pct", "min_spread_pct")
        if key in spec
    ) or "none"


def _point_verdict(point: dict, failures_at: dict[str, list[str]]) -> str:
    if point["status"] != "ok":
        return f"ERROR - {point.get('message', point['status'])}"
    problems = failures_at.get(point["corner_id"], [])
    return "FAIL - " + "; ".join(problems) if problems else "PASS"


def _corner_table_lines(record: dict) -> list[str]:
    """Every point as a row: its corner, the model section of each device
    family, temperature, supply, one column per swept parameter axis, each
    measurement, and its verdict. This is ``gf180-ldo``'s corner table, with
    one column per device family so a MOS x resistor run can be read axis by
    axis.

    A value column is a label, the measurement names it reduces, and the
    scale it reduces them at, rendered as the worst of those names: a plain
    measurement is one name at scale 1. For a device-stress record,
    per-device stress measurements are rolled up into worst-across-devices
    columns here and broken out in full by :func:`_stress_per_device_lines`
    immediately below."""
    stress_devs = _stress_devices(record)
    families = _family_sections(record["grid"]["corners"])
    swept = [axis["name"] for axis in record["grid"].get("sweep") or []]
    failures_at: dict[str, list[str]] = {}
    for failure in record["checks"]["failures"]:
        failures_at.setdefault(failure["at"], []).append(describe_failure(failure))

    stress_names = _stress_measurement_names(stress_devs)
    plain = [k for k in record["measure"] if k not in stress_names]
    mos_names = [d["name"] for d in stress_devs if d["kind"] in ("nmos", "pmos")]
    res_names = [d["name"] for d in stress_devs if d["kind"] == "resistor"]
    res_i_names = [d["name"] for d in stress_devs if d["kind"] == "resistor" and "current_max_a" in d]

    rollups: list[tuple[str, list[str], float]] = []
    if mos_names:
        rollups += [
            ("max \\|Vds\\| (V)", [f"{n}_vds" for n in mos_names], 1.0),
            ("max \\|Vgs\\| (V)", [f"{n}_vgs" for n in mos_names], 1.0),
            ("max \\|Vgd\\| (V)", [f"{n}_vgd" for n in mos_names], 1.0),
            ("max \\|Vdb\\| (V)", [f"{n}_vdb" for n in mos_names], 1.0),
            ("max Vdb_fwd (V)", [f"{n}_vdb_fwd" for n in mos_names], 1.0),
        ]
    if res_names:
        rollups.append(("max \\|Vres\\| (V)", [f"{n}_vres" for n in res_names], 1.0))
    if res_i_names:
        rollups.append(("max \\|Ires\\| (mA)", [f"{n}_ires" for n in res_i_names], 1e3))

    columns = [(name, [name], 1.0) for name in plain] + rollups
    header = ["corner-id", *families, "temp (C)", "supply (V)", *swept,
              *(label for label, _, _ in columns), "verdict"]
    lines = ["", "  | " + " | ".join(header) + " |",
             "  |" + "---|" * len(header)]
    for point in record.get("points", []):
        sections = point.get("corner_sections") or []
        cells = [f"`{point['corner_id']}`"]
        cells += [sections[list(families).index(family)] if len(sections) > list(families).index(family) else ""
                  for family in families]
        cells += [f"{point['temp_c']:g}", f"{point['vdd']:.2f}"]
        level = point.get("sweep") or {}
        cells += [level.get(axis, "") for axis in swept]
        measured = point.get("measurements") or {}
        for _, keys, scale in columns:
            vals = [measured[k] * scale for k in keys if k in measured]
            cells.append(_fmt(max(vals)) if vals else "")
        cells.append(_point_verdict(point, failures_at))
        lines.append("  | " + " | ".join(cells) + " |")
    return lines


def _summary_lines(record: dict) -> list[str]:
    """The "Summary" table: each measurement's min, max, mean and spread
    across the completed points, beside the limits it was checked against."""
    stress_devs = _stress_devices(record)
    stress_names = _stress_measurement_names(stress_devs)
    items = [
        (name, stats)
        for name, stats in record["summary"].items()
        if not stress_devs or name not in stress_names
    ]
    if stress_devs and not items:
        return []
    lines = ["", "## Summary", ""]
    lines += ["| measurement | min | max | mean | spread % | limits |",
              "|---|---|---|---|---|---|"]
    for name, stats in items:
        limits = _limits_text((record["checks"].get("spec") or {}).get(name, {}))
        if not stats.get("n", 0):
            lines.append(f"| `{name}` | no successful measurements | | | | {limits} |")
            continue
        lines.append(
            f"| `{name}` | {_fmt(stats['min'])} (`{stats['min_at']}`) "
            f"| {_fmt(stats['max'])} (`{stats['max_at']}`) "
            f"| {_fmt(stats['mean'])} | {_fmt(stats['spread_pct'])} | {limits} |"
        )
    return lines


def _compact_evidence_lines(record: dict) -> list[str]:
    """The Raw evidence section of a record kept in the ``compact`` form: one
    file holds every point's block, so the section says how to read a block
    and lists only the points whose status is not ``ok`` -- the ones a reader
    looks for the diagnostics of -- instead of a line per point.
    """
    points = record.get("points", [])
    not_ok = [p for p in points if p["status"] != "ok"]
    lines = [
        "",
        "## Raw evidence",
        (f"Per-point compact records (evidence form `compact`), relative to "
         f"`sim/{record['experiment']}/`: `{record['evidence_dir']}/{COMPACT_FILENAME}`. Every "
         f"point of the grid has one block, opened by `## <artifact id>`, holding that point's "
        "ngspice output verbatim and in order -- every measurement (`m_<name> = <value>`), every "
        "`.meas` result and every Note, Warning and Error line -- without the initial-transient "
        "solution table and the `Reference value` lines. The stress block's per-device lines are "
        "replaced by the largest value per device model and metric with the device that printed "
        "it (`s_<model>_<metric> = <value> <device>`), which is what every stress check, a `max` "
        "check with one limit per group, is decided by; a point whose measurements are incomplete keeps all of its lines. "
        "The file's header says the same. A point's full output is regenerated from the committed "
        "frozen inputs by `harness.runner.compose_deck`, and `harness.cli compare` reads this "
        "form as it reads raw logs."),
        "",
    ]
    if not_ok:
        lines.append(f"{len(not_ok)} of {len(points)} points have a status other than `ok`; "
                     "each one's diagnostics are in its block:")
        for point in not_ok:
            line = f"- `{point['corner_id']}` {point['status']}"
            if point.get("message"):
                line += f" - {point['message']}"
            lines.append(line)
    else:
        lines.append(f"Every one of the {len(points)} points has status `ok`; none is listed "
                     "here.")
    return lines


def render_markdown(record: dict) -> str:
    """Render a built record as a Markdown evidence record.

    The layout follows ``2AMLogic/gf180-ldo``'s corner records (issue #3):
    a "Corner matrix run" block, input provenance with every netlist hash and
    the deck's own analysis and measurement commands, a per-point corner
    table with a PASS / FAIL / ERROR verdict per row, a summary table with
    the limits beside the spread, and the environment. The block's own
    evidence fields (``evidence.render_lines``) render between provenance
    and result.
    """
    grid = record["grid"]
    lines = [
        f"# {record['record_id']}",
        "",
        f"**Status**: {record['status']}",
        f"**Experiment**: {record['experiment']}",
        f"**Started (UTC)**: {record['started_utc']}",
        f"**Wall time**: {record['wall_seconds']}s",
    ]
    if record.get("supersedes"):
        lines.append(f"**Supersedes**: {record['supersedes']}")
    lines += ["", f"**Claim**: {record['claim'] or '(none stated)'}", ""]

    if record["statistical_convention"]:
        lines.append(f"- **Statistical convention**: {record['statistical_convention']}")
    lines += _corner_matrix_lines(record)
    lines += _input_provenance_lines(record)

    lines += ["", "## Evidence"]
    lines += record.get("_evidence_lines", []) or ["- (no extension fields)"]
    if record.get("evidence_form") == COMPACT_FORM and record.get("evidence_dir"):
        lines.append(
            "- **Evidence form**: `compact` -- one block per point in "
            f"`{record.get('evidence_dir', '')}/{COMPACT_FILENAME}`, each point's measurement, "
            "`.meas` and diagnostic lines verbatim and its stress block as the largest value per "
            "device model and metric with the device that printed it (see Raw evidence)"
        )

    stress_devs = _stress_devices(record)
    if stress_devs:
        lines += _stress_ratings_lines(stress_devs)

    lines += ["", "## Result"]
    # The overall verdict follows the record's own status (build_record), never
    # checks.passed alone: limit checks skip unsuccessful points, so an error
    # record can have an empty failure list.
    status = record.get("status") or ("pass" if record["checks"]["passed"] else "fail")
    failures = record["checks"]["failures"]
    if status == "error":
        bad = [p for p in record.get("points", []) if p.get("status") != "ok"]
        total = grid["points"]
        recon = record.get("reconciliation") or {}
        if bad or recon.get("complete", True):
            lines.append(
                f"**ERROR** - {len(bad) or total - grid['points_ok']} of {total} simulation "
                "points did not complete successfully; results are incomplete and no "
                "overall pass is claimed."
            )
        else:
            lines.append(
                "**ERROR** - supplied results do not match the requested grid; "
                "no overall pass is claimed."
            )
        if not recon.get("complete", True):
            lines += ["", "### Result/grid mismatch diagnostics",
                      f"- Requested {recon['requested']} unique points; "
                      f"{recon['results']} results supplied."]
            lines += [f"- {msg}" for msg in recon["problems"]]
            for label, key in (("Missing", "missing"), ("Duplicate", "duplicate"),
                               ("Unexpected", "unexpected")):
                if recon[key]:
                    shown = ", ".join(_fmt_tuple(x) for x in recon[key + "_samples"])
                    more = recon[key] - len(recon[key + "_samples"])
                    lines.append(f"- {label} ({recon[key]}): {shown}"
                                 + (f", and {more} more" if more > 0 else ""))
            lines.append("")
        grid_failures = [f for f in failures if f.get("at") in (None, "grid")
                         or str(f.get("at", "")).startswith("axis:")]
        lines.append("### Limit checks (completed points only)")
        if grid_failures:
            lines += [f"- {describe_failure(f)}" for f in grid_failures]
        else:
            lines.append("- No grid-level limit violation among completed points (not a pass: "
                         "unsuccessful points were not evaluated).")
    elif status == "characterized":
        lines.append(
            "**CHARACTERIZED** - all simulation points completed; values are measured "
            "characterization, not verification of a specification (see Summary)."
        )
    elif status == "pass":
        lines.append("**PASS** - all spec checks satisfied.")
    else:
        lines.append("**FAIL**")
        at_points = {p["corner_id"] for p in record.get("points", [])}
        grid_failures = [f for f in failures if f.get("at") not in at_points]
        n_failing = len({f["at"] for f in failures if f.get("at") in at_points})
        if n_failing:
            lines.append(f"- {n_failing} of {len(record.get('points', []))} points violate "
                         "a limit; each is marked FAIL in the corner table below.")
        for failure in grid_failures:
            lines.append(f"- {describe_failure(failure)}")

    lines += _corner_table_lines(record)
    if stress_devs:
        lines += _stress_per_device_lines(record, stress_devs)

    if record.get("evidence_form") == COMPACT_FORM and record.get("evidence_dir"):
        lines += _compact_evidence_lines(record)
    elif record.get("evidence_dir"):
        lines += [
            "",
            "## Raw evidence",
            f"Per-point raw simulator logs, relative to `sim/{record['experiment']}/`: "
            f"`{record['evidence_dir']}/`. Each log's composed deck sits beside it but is "
            "not committed -- it names absolute paths of the host that ran it -- and is "
            "regenerated from the committed frozen inputs by `harness.runner.compose_deck`.",
            "",
        ]
        for point in record.get("points", []):
            line = (f"- `{point['corner_id']}` {point['status']}: "
                    f"log `{point['log']}`, deck `{point['deck']}`")
            if point.get("message"):
                line += f" - {point['message']}"
            lines.append(line)

    lines += _summary_lines(record)

    env = record["environment"]
    lines += [
        "",
        "## Environment",
        f"- Harness: v{env['harness_version']} (upstream pattern: {env['harness_upstream']})",
        f"- ngspice: {env['ngspice']}",
        (f"- PDK: {env['pdk'].get('name')} {env['pdk'].get('variant')} "
         f"({env['pdk'].get('version')}, via {env['pdk'].get('discovered_via')})"),
        f"- Python: {env['python']} on {env['platform']}",
        f"- git: {env['git'].get('short')} on {env['git'].get('branch')}"
        + (" (dirty)" if env["git"].get("dirty") else ""),
    ]
    toolchain = env.get("toolchain") or {}
    if toolchain.get("pinned"):
        state = "satisfied" if toolchain.get("conforms") else "DRIFTED"
        lines.append(f"- Toolchain pins: **{state}**")
    lines.append("")
    return "\n".join(lines)


def write_record(record: dict, experiment_dir: Path) -> Path:
    """Append-only write of the Markdown record. Never overwrites."""
    records_dir = experiment_dir / RECORDS_DIR
    records_dir.mkdir(parents=True, exist_ok=True)
    path = records_dir / f"{record['record_id']}.md"
    if path.exists():
        raise RecordExists(f"{path} already exists; append-only evidence is never rewritten")
    text = render_markdown(record)
    # Exclusive create is the real protection: the exists() check above is
    # only a friendly early diagnostic and cannot stop a concurrent writer.
    try:
        with open(path, "x", encoding="utf-8") as fh:
            fh.write(text)
    except FileExistsError as exc:
        raise RecordExists(
            f"{path} already exists; append-only evidence is never rewritten"
        ) from exc
    return path


class RecordMismatch(ValueError):
    """Two records cannot be compared: an id that names no finished record,
    or two bundles with no point in common."""


def _bundle_measurements(bundle: Path) -> dict[str, dict[str, float]]:
    """``{artifact id: {measurement: value}}`` for one record's bundle, read
    from its committed evidence in either form. The ``compact`` form
    (``corners/<record-id>/points.txt``) is read block by block
    (:func:`runner.parse_compact`): its ``m_<name> = <value>`` lines as the
    raw logs hold them, and its stress summary lines as ``s_<model>_<metric>``.
    Otherwise each committed raw log (``corners/<record-id>/<corner-id>.log``)
    is read for the ``m_<name> = <value>`` lines the runner printed from the
    deck's own control block, at the ten significant digits the deck asked
    for. A point with no measurement in it (the deck never got to the
    control block) is left out, as it has nothing to compare."""
    compact = bundle / COMPACT_FILENAME
    if compact.is_file():
        return {stem: values for stem, values in parse_compact(compact.read_text(errors="replace")).items() if values}
    found: dict[str, dict[str, float]] = {}
    for log in sorted(bundle.glob("*.log")):
        measurements = parse_measurements(log.read_text(errors="replace"))
        if measurements:
            found[log.stem] = measurements
    return found


def compare_records(experiment_dir: Path, first: str, second: str) -> dict:
    """Point-by-point comparison of two finished records of one experiment.

    Both records' bundles are read (:func:`_bundle_measurements`) and their
    points matched by artifact id, which names the corner, the temperature,
    the supply and every swept level of a point -- so a point is only ever
    compared with the same point. For each matched point and each measurement
    both logs hold, ``delta_pct`` is ``(second - first) / |first| x 100``;
    ``None`` when the first value is zero or either is not finite, which is
    reported rather than read as 0.

    The summary gives, per measurement, how many matched points carry it and
    the largest absolute change with the point it occurred at. Points in one
    bundle only are listed, never silently dropped. What the two records are
    -- a time-step check, a re-run after a fix, two benches -- is the
    caller's to say; nothing here judges the sizes.

    Raises :class:`RecordMismatch` for an id that names no finished record
    (so a typo is not a comparison with an empty bundle) or when no point is
    shared.
    """
    records_dir = experiment_dir / RECORDS_DIR
    for record_id in (first, second):
        if not record_exists(experiment_dir, record_id):
            raise RecordMismatch(
                f"{record_id!r} does not name a finished record in {records_dir}"
            )
    evidence_dir = experiment_dir / EVIDENCE_DIR
    before = _bundle_measurements(evidence_dir / first)
    after = _bundle_measurements(evidence_dir / second)
    shared = sorted(before.keys() & after.keys())
    rows: list[dict] = []
    for stem in shared:
        cells: dict[str, dict] = {}
        for name in sorted(before[stem].keys() & after[stem].keys()):
            x, y = before[stem][name], after[stem][name]
            delta = (
                (y - x) / abs(x) * 100.0
                if x != 0 and math.isfinite(x) and math.isfinite(y)
                else None
            )
            cells[name] = {"first": x, "second": y, "delta_pct": delta}
        rows.append({"point": stem, "measurements": cells})

    summary: dict[str, dict] = {}
    for name in sorted({name for row in rows for name in row["measurements"]}):
        changes = [
            (abs(row["measurements"][name]["delta_pct"]), row["point"])
            for row in rows
            if name in row["measurements"] and row["measurements"][name]["delta_pct"] is not None
        ]
        summary[name] = {
            "points": sum(1 for row in rows if name in row["measurements"]),
            "max_abs_delta_pct": max(changes)[0] if changes else None,
            "max_at": max(changes)[1] if changes else None,
        }
    if not rows:
        raise RecordMismatch(
            f"records {first!r} and {second!r} share no point: "
            f"{len(before)} and {len(after)} log(s) with measurements, none by the same artifact id"
        )
    return {
        "first": first,
        "second": second,
        "matched": len(shared),
        "only_first": sorted(before.keys() - after.keys()),
        "only_second": sorted(after.keys() - before.keys()),
        "rows": rows,
        "summary": summary,
    }


def _delta_text(value) -> str:
    if value is None:
        return "n/a"
    sign = "+" if value >= 0 else ""
    return f"{sign}{value:.4g} %"


def render_comparison(comparison: dict) -> str:
    """A comparison as Markdown: one row per matched point with each
    measurement's two values and the change from the first record to the
    second, under a summary row per measurement."""
    first, second = comparison["first"], comparison["second"]
    lines = [
        f"# Records `{first}` and `{second}` compared",
        "",
        (
            f"{comparison['matched']} point(s) matched by artifact id; "
            f"{len(comparison['only_first'])} only in `{first}`, "
            f"{len(comparison['only_second'])} only in `{second}`."
        ),
        "",
        (
            "Change is `(second - first) / |first| x 100 %`, read from each record's committed "
            "evidence bundle (raw logs, or `points.txt` for the compact form)."
        ),
        "",
        "| measurement | matched points | largest abs. change | at |",
        "|---|---|---|---|",
    ]
    for name, stats in comparison["summary"].items():
        largest = stats["max_abs_delta_pct"]
        lines.append(
            f"| `{name}` | {stats['points']} | "
            + ("n/a" if largest is None else f"{largest:.4g} %")
            + f" | `{stats['max_at'] or ''}` |"
        )
    names = list(comparison["summary"])
    header = ["point"]
    for name in names:
        header += [f"{name} first", f"{name} second", "change"]
    lines += ["", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for row in comparison["rows"]:
        cells = [f"`{row['point']}`"]
        for name in names:
            cell = row["measurements"].get(name)
            cells += (
                ["", "", ""] if cell is None
                else [_fmt(cell["first"]), _fmt(cell["second"]), _delta_text(cell["delta_pct"])]
            )
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")
    return "\n".join(lines)
