"""Fragment-based ngspice deck composition and execution for one PVT point.

GENERIC CORE: :func:`compose_deck` assembles a complete, self-contained
ngspice deck from a testbench's netlist *fragment* (see testbench.py) plus
the PDK models and corner sections for one :class:`corners.PvtPoint`. Every
line the harness itself owns (models, corner ``.lib`` sections, ``.temp``,
the ``.control`` measurement block) is generated here; the fragment supplies
only the circuit. :func:`run_point` / :func:`run_grid` invoke ngspice on the
composed deck and parse its ``print`` output back into named measurements.
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from collections.abc import Iterable, Iterator

from .corners import PvtPoint, check_unique_artifact_ids
from .pdk import Pdk
from .testbench import (
    _reserved_param_message,
    Testbench,
    reserved_param_collisions,
    validate_fragment_param_ownership,
)

NGSPICE = "ngspice"
DEFAULT_TIMEOUT_S = 300

# `print` output for a length-1 vector: "m_vout = 6.9043645202e-01"
_MEAS_RE = re.compile(r"^\s*m_(\w+)\s*=\s*([-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?)\s*$")
# Fatal/error diagnostics. Ordinary "Warning ..." lines are deliberately NOT
# matched. `: no such command available` is what `-b` prints (still exiting 0)
# when the control block has an unknown command, i.e. the analysis never ran.
_ERROR_RE = re.compile(
    r"^\s*(?:Error|ERROR|Fatal|fatal error|doAnalyses:|.*: no such command available)",
    re.MULTILINE,
)

# Exit codes `ngspice -b` may return for a run to count as completed.
# Verified against ngspice-46: a clean batch run exits 0; a netlist/parse
# error ("Error: ...", "Simulation interrupted due to error!") exits 1; an
# explicit `quit N` in the control block exits N. Only 0 is success; there is
# no documented benign nonzero exit, so none is whitelisted.
ACCEPTED_EXIT_CODES = frozenset({0})


def absolute_path(path: Path | str) -> Path:
    """Absolute form of ``path``, anchored at the caller's current directory.

    Lexically normalised (``..`` collapsed) but symlinks are not followed.
    Needed at the subprocess boundary: ngspice is spawned with ``cwd=workdir``,
    so a relative deck path in argv would be re-resolved against that cwd.
    """
    return Path(os.path.abspath(os.fspath(path)))


#: Opens the log line in which a composed deck states each transient it ran.
TRAN_ECHO = "harness_tran: "

#: The swept parameter that seeds a local-mismatch run (issue #63). ngspice
#: takes its random seed from ``.option seed=``, which accepts a literal and
#: not a ``.param``, so the harness writes the option line itself.
MISMATCH_SEED_PARAM = "mismatch_seed"


def _seed_option(sweep_params: tuple[tuple[str, str], ...]) -> list[str]:
    """``.option seed=N`` for a point that sweeps :data:`MISMATCH_SEED_PARAM`."""
    for key, value in sweep_params:
        if key == MISMATCH_SEED_PARAM:
            if not str(value).isdigit() or int(value) < 1:
                raise ValueError(f"{MISMATCH_SEED_PARAM} must be a positive integer, got {value!r}")
            return [f".option seed={int(value)}"]
    return []


class NgspiceMissing(RuntimeError):
    pass


def ngspice_version() -> str:
    exe = shutil.which(NGSPICE)
    if not exe:
        raise NgspiceMissing(
            "ngspice not found on PATH.\n"
            "  macOS:  brew install ngspice\n"
            "  Debian: apt-get install ngspice\n"
        )
    out = subprocess.run(
        [exe, "--version"], capture_output=True, text=True, check=False
    ).stdout
    for line in out.splitlines():
        if "ngspice-" in line:
            return line.strip().lstrip("* ").strip()
    return out.strip().splitlines()[0] if out.strip() else "unknown"


def compose_deck(
    tb: Testbench,
    pdk: Pdk,
    point: PvtPoint,
    num_threads: int = 0,
    *,
    portable_pdk: bool = False,
    staged_inputs: bool = False,
) -> str:
    """Build the complete, self-contained ngspice deck for one PVT point.

    ``num_threads`` (0 = leave ngspice's default alone) emits ``set
    num_threads=N`` at the top of the control block. It is a scheduling
    knob, not a circuit one -- an OpenMP-built ngspice defaults to one
    thread per processor, which on a busy host makes several concurrent
    points fight over the same cores. Grid throughput comes from the
    caller's ``jobs`` (see :func:`run_grid`), not from ngspice's internal
    threads; ``num_threads=1`` is usually the faster setting on a
    contended host.

    ``portable_pdk`` emits ``$PDK_ROOT/<variant>/<rel>`` for the PDK includes
    and ``.lib`` lines so an off-host ``klt sim`` deck runner expands them
    against its own PDK tree. ``staged_inputs`` emits bare basenames for the
    DUT files and bench fragment, resolved against the deck's directory when
    staged beside the deck.

    Composition refuses competing definitions of the harness-owned PVT
    parameters from either side: a ``params`` collision or a fragment
    top-level ``.param`` assignment to a reserved name (product#287)
    raises here as well as at manifest load, so a hand-built Testbench
    cannot bypass the validation.
    """
    for key in reserved_param_collisions(tb.params):
        raise ValueError(f"{tb.name}: {_reserved_param_message(key)}")
    # The swept levels of this point add their own .param lines beside the
    # manifest params; a hand-built point cannot sneak a PVT name in there.
    for key in reserved_param_collisions([name for name, _ in point.sweep_params()]):
        raise ValueError(f"{tb.name}: {_reserved_param_message(key, 'sweep')}")
    # The fragment include follows the harness's own .param lines, so a
    # fragment-level assignment to a reserved name would compete with them;
    # checked here as well so a hand-built Testbench cannot bypass the
    # load-time validation.
    validate_fragment_param_ownership(tb)
    lines: list[str] = [
        f"* {tb.name} @ {point.corner_id} -- GENERATED by sim/harness, do not edit",
        f"* corner={point.corner.name} ({point.corner.description})",
        f"* temp={point.temp_c} C  vdd={point.vdd} V  pdk={pdk.variant}@{pdk.version}",
    ]
    sweep_params = point.sweep_params()
    if sweep_params:
        lines.append("* swept: " + " ".join(f"{key}={value}" for key, value in sweep_params))
    lines += [
        "",
        "* ---- PVT parameters -------------------------------------------------",
        f".param vdd_nom={tb.nominal_supply_v!r}",
        f".param vdd_val={point.vdd!r}",
        f".param temp_c={point.temp_c!r}",
    ]
    for key, value in tb.params.items():
        lines.append(f".param {key}={value}")
    for key, value in sweep_params:
        lines.append(f".param {key}={value}")

    lines += ["", f"* ---- {pdk.name} models -----------------------------------------------"]
    if portable_pdk:
        design_ref = f"$PDK_ROOT/{pdk.variant}/{pdk.design_include_rel}" if pdk.design_include is not None else None
        model_ref = f"$PDK_ROOT/{pdk.variant}/{pdk.model_lib_rel}"
    else:
        design_ref = str(absolute_path(pdk.design_include)) if pdk.design_include is not None else None
        model_ref = str(absolute_path(pdk.model_lib))
    if design_ref is not None:
        lines.append(f'.include "{design_ref}"')
    for section in point.corner.sections:
        lines.append(f'.lib "{model_ref}" {section}')

    # Include the DUT netlists before the fragment that instantiates them.
    for dut_path in tb.dut_paths:
        dut_ref = dut_path.name if staged_inputs else str(absolute_path(dut_path))
        lines.append(f'.include "{dut_ref}"')

    lines += [
        "",
        f".temp {point.temp_c!r}",
    ]
    lines += _seed_option(sweep_params)
    for option in tb.options:
        lines.append(f".options {option}")

    frag_ref = tb.include_path.name if staged_inputs else str(absolute_path(tb.include_path))
    lines += [
        "",
        "* ---- testbench ------------------------------------------------------",
        f'.include "{frag_ref}"',
        "",
        "* ---- measurement ----------------------------------------------------",
        ".control",
        "set numdgt=10",
        "set noaskquit",
    ]
    if num_threads:
        lines.append(f"set num_threads={num_threads}")
    for analysis in tb.analyses:
        lines.append(f"  {analysis}")
        if analysis.startswith("tran "):
            # Put the executed transient, with its maximum step, in the raw log.
            lines.append(f"  echo {TRAN_ECHO}{analysis}")
    for name, expr in tb.measure.items():
        lines.append(f"  let m_{name} = {expr}")
    for name in tb.measure:
        lines.append(f"  print m_{name}")
    lines += [".endc", ".end", ""]
    return "\n".join(lines)


@dataclass
class PointResult:
    point: PvtPoint
    status: str                                   # "ok" | "failed" | "error"
    measurements: dict[str, float] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)
    seconds: float = 0.0
    deck: str = ""
    log: str = ""
    message: str = ""
    #: Absolute locations of the files named by ``deck`` / ``log`` (which stay
    #: bare basenames for backward compatibility). Not serialised as-is;
    #: :meth:`as_dict` turns them into ``base``-relative references.
    deck_path: Path | None = field(default=None, repr=False, compare=False)
    log_path: Path | None = field(default=None, repr=False, compare=False)

    @staticmethod
    def _ref(name: str, path: Path | None, base: Path | None) -> str:
        """``path`` relative to ``base`` (POSIX form) when it lies under it,
        else the bare basename ``name`` -- never an absolute host path."""
        if base is None or path is None:
            return name
        try:
            return absolute_path(path).relative_to(absolute_path(base)).as_posix()
        except ValueError:
            return name

    def as_dict(self, base: Path | None = None) -> dict:
        """Serialisable form. ``base`` (normally the experiment directory)
        turns ``deck`` / ``log`` into references relative to it that still
        resolve after scratch space is cleared, rather than bare file names."""
        record = self.point.as_dict()
        record.update(
            {
                "status": self.status,
                "measurements": self.measurements,
                "seconds": round(self.seconds, 3),
                "deck": self._ref(self.deck, self.deck_path, base),
                "log": self._ref(self.log, self.log_path, base),
            }
        )
        if self.missing:
            record["missing_measurements"] = self.missing
        if self.message:
            record["message"] = self.message
        return record


def parse_measurements(text: str) -> dict[str, float]:
    found: dict[str, float] = {}
    for line in text.splitlines():
        match = _MEAS_RE.match(line)
        if match:
            try:
                found[match.group(1)] = float(match.group(2))
            except ValueError:  # pragma: no cover - regex already constrains this
                continue
    return found


#: The evidence forms a recorded run can keep (``--evidence-form``). ``full``
#: is the simulator's whole output, one committed log per point in the
#: record's bundle. ``compact`` is one committed file per bundle holding, per
#: point, only what the verdict and the record's claims are read from
#: (:func:`compact_block`): a record of the coarse-code bench is 25 MB of
#: output in 1472 logs, and 2.3 MB in one file.
FULL_FORM = "full"
COMPACT_FORM = "compact"
EVIDENCE_FORMS = (FULL_FORM, COMPACT_FORM)

#: Opens one point's block of a compact evidence file: ``## <artifact id>``.
COMPACT_POINT_PREFIX = "## "
_COMPACT_POINT_RE = re.compile(r"^## (\S+)$")
#: A compact record's stress summary line: ``s_<model>_<metric> = <value> <device>``.
_STRESS_SUMMARY_RE = re.compile(r"^\s*s_(\w+)\s*=\s*(\S+)\s+(\S+)\s*$")
#: The simulator's initial-transient solution table: its title, then rules,
#: column titles and ``<node> <value>`` rows up to the first line that is none
#: of them. The operating point it prints is nothing any measurement is read
#: from, and a deck regenerated from the frozen inputs prints it again.
_TABLE_HEADER = "Initial Transient Solution"
_TABLE_RULE_RE = re.compile(r"^\s*[-+=|]+(?:\s+[-+=|]+)*\s*$")
_TABLE_TITLE_RE = re.compile(r"^[A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)*$")
_TABLE_ROW_RE = re.compile(r"^\S+\s+[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?\s*$")
#: Line shapes, outside that table, that carry nothing: blank lines; the
#: ``Reference value`` notice the simulator prints once per ``.meas`` line of
#: the deck, whose result is printed separately and is kept; the solver and
#: data-row notices. Every other line is kept, so an output this module has
#: never seen loses nothing.
_CHATTER_RES = (
    re.compile(r"^\s*$"),
    re.compile(r"^\s*Reference value\s*:"),
    re.compile(r"^Using .+ as .+ Solver$"),
    re.compile(r"^No\. of Data Rows : \d+$"),
)


def compact_block(
    corner_id: str,
    output: str,
    stress_groups: dict[str, tuple[str, str]] | None = None,
    *,
    reduce_stress: bool = True,
) -> str:
    """One point's block of a compact evidence file: ``## <corner id>``, then
    the point's ngspice output without its chatter.

    Kept verbatim and in order: every measurement line (``m_<name> =
    <value>``), every ``.meas`` result, the deck title and analysis lines and
    every ``Note`` / ``Warning`` / ``Error`` line -- everything that is not
    one of the shapes known to carry nothing (``_CHATTER_RES``, and the
    initial-transient solution table from its title to the first line that is
    not a rule, a column title or a ``<node> <value>`` row).

    The stress block's per-device lines are the bulk of a point's output --
    214 of its 221 measurement lines at the coarse-code bench -- and a rating
    check reads each of them only through its ``max`` limit. With
    ``stress_groups`` (``{measurement: (device model, metric)}``;
    ``stress.compact_groups``) they are replaced, where the first of them
    stood, by one line per device model and metric, ``s_<model>_<metric> =
    <value> <device>``, holding the largest value printed in the block and
    the device that printed it, the value as printed. Every stress check
    being a ``max`` check, the point's verdict follows from these lines as it
    does from the per-device ones.

    ``reduce_stress=False`` keeps every stress line: a point whose
    measurements are incomplete is kept whole, since a largest value over
    part of the devices would read as one over all of them.
    """
    lines = [f"{COMPACT_POINT_PREFIX}{corner_id}"]
    summary_at: int | None = None
    worst: dict[tuple[str, str], tuple[float, str, str]] = {}
    order: dict[tuple[str, str], int] = {}
    in_table = False
    for raw in output.splitlines():
        if raw.strip() == _TABLE_HEADER:
            in_table = True
            continue
        if in_table:
            if (not raw.strip() or _TABLE_RULE_RE.match(raw) or _TABLE_TITLE_RE.match(raw)
                    or _TABLE_ROW_RE.match(raw)):
                continue
            in_table = False
        if any(pattern.match(raw) for pattern in _CHATTER_RES):
            continue
        match = _MEAS_RE.match(raw)
        if match and reduce_stress and stress_groups and match.group(1) in stress_groups:
            model, metric = stress_groups[match.group(1)]
            key = (model, metric)
            value = float(match.group(2))
            order.setdefault(key, len(order))
            if key not in worst or value > worst[key][0]:
                device = match.group(1)[: -len(metric) - 1]
                worst[key] = (value, match.group(2), device)
            if summary_at is None:
                summary_at = len(lines)
            continue
        lines.append(raw)
    if summary_at is not None:
        lines[summary_at:summary_at] = [
            f"s_{model}_{metric} = {worst[(model, metric)][1]} {worst[(model, metric)][2]}"
            for model, metric in sorted(worst, key=lambda key: (key[0], order[key]))
        ]
    return "\n".join(lines) + "\n"


def iter_compact_points(
    lines: Iterable[str], devices: dict[str, str] | None = None
) -> Iterator[tuple[str, dict[str, float]]]:
    """Yield each compact block in file order, including empty or repeated point IDs.

    With ``devices``, it holds, while a block is yielded, the device each of
    that block's stress summary lines names, as ``{s_<model>_<metric>: device}``.
    """
    point_id = None
    block: dict[str, float] = {}
    for line in lines:
        head = _COMPACT_POINT_RE.match(line)
        if head:
            if point_id is not None:
                yield point_id, block
            point_id, block = head.group(1), {}
            if devices is not None:
                devices.clear()
            continue
        if point_id is None:
            continue
        match = _MEAS_RE.match(line)
        if match:
            try:
                block[match.group(1)] = float(match.group(2))
            except ValueError:  # pragma: no cover - regex already constrains this
                continue
            continue
        summary = _STRESS_SUMMARY_RE.match(line)
        if summary:
            try:
                block[f"s_{summary.group(1)}"] = float(summary.group(2))
            except ValueError:
                continue
            if devices is not None:
                devices[f"s_{summary.group(1)}"] = summary.group(3)
    if point_id is not None:
        yield point_id, block


def parse_compact(text: str) -> dict[str, dict[str, float]]:
    """``{artifact id: {measurement: value}}`` for a compact evidence file:
    each block's ``m_<name> = <value>`` lines as :func:`parse_measurements`
    reads them from a raw log, and its stress summary lines as
    ``s_<model>_<metric>``. The file's own header lines come before the first
    block and are skipped.
    """
    found: dict[str, dict[str, float]] = {}
    for point_id, block in iter_compact_points(text.splitlines()):
        found.setdefault(point_id, {}).update(block)
    return found


def _timeout_stream(data) -> str:
    """Normalize a TimeoutExpired stream (bytes, str or None) to text."""
    if data is None:
        return ""
    if isinstance(data, (bytes, bytearray)):
        return bytes(data).decode("utf-8", errors="replace")
    return str(data)


def run_point(
    tb: Testbench,
    pdk: Pdk,
    point: PvtPoint,
    workdir: Path,
    timeout_s: int = DEFAULT_TIMEOUT_S,
    log_dir: Path | None = None,
    num_threads: int = 0,
) -> PointResult:
    """Simulate one PVT point. Never raises for simulation failure.

    ``workdir`` holds the generated deck (scratch, disposable) and is
    ngspice's cwd. ``log_dir`` -- when given -- is where the raw ngspice
    output lands as ``<corner-id>.log``; that is the
    ``sim/<slug>/corners/<record-id>/`` directory a block's evidence
    convention should use. When it differs from ``workdir`` the composed
    deck is also retained there as ``<corner-id>.spice`` (a netlist snapshot
    alone does not freeze the generated model sections, ``.temp``,
    parameters and control block), and the result's ``deck`` names that
    retained copy. ``log_dir`` defaults to ``workdir`` so a throwaway run
    does not touch the evidence tree.
    """
    workdir = absolute_path(workdir)
    log_dir = workdir if log_dir is None else absolute_path(log_dir)
    workdir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    deck_path = workdir / f"{point.corner_id}.spice"
    log_path = log_dir / f"{point.corner_id}.log"
    deck_text = compose_deck(tb, pdk, point, num_threads=num_threads)
    deck_path.write_text(deck_text)
    kept_deck = deck_path
    if log_dir != workdir:
        kept_deck = log_dir / deck_path.name
        kept_deck.write_text(deck_text)
    refs = {
        "deck": kept_deck.name, "log": log_path.name,
        "deck_path": kept_deck, "log_path": log_path,
    }

    started = time.monotonic()
    try:
        proc = subprocess.run(
            [NGSPICE, "-b", str(deck_path)],
            capture_output=True,
            text=True,
            timeout=timeout_s,
            cwd=workdir,
            check=False,
        )
        output = proc.stdout + "\n" + proc.stderr
        returncode = proc.returncode
    except FileNotFoundError as exc:
        raise NgspiceMissing(str(exc)) from exc
    except subprocess.TimeoutExpired as exc:
        elapsed = time.monotonic() - started
        # Keep whatever the simulator emitted before it was killed; the
        # exception's streams may be bytes (even with text=True), str or None.
        partial = "".join(
            chunk if chunk.endswith("\n") else chunk + "\n"
            for chunk in (
                _timeout_stream(exc.stdout), _timeout_stream(exc.stderr)
            )
            if chunk
        )
        log_path.write_text(partial + f"TIMEOUT after {timeout_s}s\n")
        return PointResult(
            point=point,
            status="error",
            seconds=elapsed,
            **refs,
            message=f"ngspice timed out after {timeout_s}s",
        )
    elapsed = time.monotonic() - started
    log_path.write_text(output)
    return _evaluate_output(tb, point, output, returncode, elapsed, refs)


def _evaluate_output(
    tb: Testbench,
    point: PvtPoint,
    output: str,
    returncode: int | None,
    elapsed: float,
    refs: dict,
) -> PointResult:
    """Parse measurements and classify pass/failed for one completed deck run."""
    measurements = parse_measurements(output)
    missing = [name for name in tb.measure if name not in measurements]
    first_error = next(
        (line.strip() for line in output.splitlines() if _ERROR_RE.match(line)), ""
    )
    bad_exit = returncode not in ACCEPTED_EXIT_CODES
    # float() accepts overflow such as "1e999" -> inf; a nonfinite measurement
    # is never a result. Kept in `measurements` (and the raw log) for debugging.
    nonfinite = [n for n, v in measurements.items() if not math.isfinite(v)]

    if missing or bad_exit or first_error or nonfinite:
        # Raw log and any parsed measurements stay available for debugging,
        # but the point is never "ok": complete measurements do not excuse a
        # failed process or a fatal diagnostic.
        if first_error:
            message = first_error
            if bad_exit:
                message = f"ngspice exit {returncode}: {first_error}"
        elif bad_exit:
            message = f"ngspice exit {returncode}"
            if missing:
                message += ", measurements missing: " + ", ".join(missing)
        elif missing:
            message = "measurements missing: " + ", ".join(missing)
        else:
            message = f"ngspice exit {returncode}, no measurements parsed"
        if nonfinite and not (first_error or bad_exit):
            message = "nonfinite measurement(s): " + ", ".join(
                f"{n}={measurements[n]!r}" for n in nonfinite
            )
        elif nonfinite:
            message += "; nonfinite measurement(s): " + ", ".join(nonfinite)
        return PointResult(
            point=point,
            status="failed",
            measurements=measurements,
            missing=missing,
            seconds=elapsed,
            **refs,
            message=message,
        )

    return PointResult(
        point=point,
        status="ok",
        measurements=measurements,
        seconds=elapsed,
        **refs,
    )


class BatchRunError(RuntimeError):
    """The ``klt sim --backend batch`` submission could not complete."""


def _check_launch_timeout(klt_exe: str, seconds: int, workdir: Path) -> None:
    """Older clients silently ignore launch_timeout_s, even on a valid dry run.

    Probe with zero instead. Since klayout-tools #12051 a batch dry run
    rejects it by name even without fleet configuration.
    """
    if not 1 <= seconds <= 86400:
        raise BatchRunError("--launch-timeout must be between 1 and 86400 seconds")
    with tempfile.TemporaryDirectory(dir=workdir) as scratch:
        request = Path(scratch) / "probe.json"
        request.with_suffix(".spice").write_text("V1 a 0 1\nR1 a 0 1k\n")
        request.write_text(json.dumps({
            "netlist": "probe.spice", "analysis": {"kind": "tran", "args": "1n 2n"},
            "batch": {"launch_timeout_s": 0},
        }))
        try:
            probe = subprocess.run(
                [klt_exe, "sim", str(request), "--backend", "batch", "--dry-run", "--format", "text"],
                env={**os.environ, "KLT_BATCH_PROVISION_SCRIPT": ""},
                capture_output=True, text=True, timeout=60, check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise BatchRunError(f"could not check --launch-timeout support in {klt_exe}: {exc}") from exc
    if probe.returncode != 1 or "request.batch.launch_timeout_s must be a positive" not in probe.stderr:
        detail = probe.stderr.strip() or "the dry run did not reject a zero launch timeout"
        raise BatchRunError(
            f"--launch-timeout requires klt with batch.launch_timeout_s support (klayout-tools #12051). "
            f"No jobs submitted. {klt_exe}: {detail}"
        )


def _stage_batch_decks(
    tb: Testbench,
    pdk: Pdk,
    points: list[PvtPoint],
    workdir: Path,
    log_dir: Path,
    timeout_s: int,
    num_threads: int,
    refs_by_id: dict[str, dict],
) -> list[dict]:
    """Compose ``points`` as portable, self-staged decks under
    ``<workdir>/batch_decks/`` (the DUT and the fragment copied beside them),
    recording where each point's retained deck and log will be. Returns the
    request's ``decks`` entries, in grid order."""
    decks_dir = workdir / "batch_decks"
    decks_dir.mkdir(parents=True, exist_ok=True)
    # A recorded run's DUT and fragment are frozen read-only and copy2 keeps
    # that mode, so each file is copied once per run: the later slices of a
    # set stage their decks beside the first slice's copies.
    for source in (*tb.dut_paths, tb.include_path):
        copy = decks_dir / source.name
        if not copy.exists():
            shutil.copy2(absolute_path(source), copy)

    deck_entries: list[dict] = []
    for point in points:
        deck_text = compose_deck(
            tb, pdk, point, num_threads=num_threads,
            portable_pdk=True, staged_inputs=True,
        )
        deck_path = decks_dir / f"{point.corner_id}.spice"
        deck_path.write_text(deck_text)
        kept_deck = deck_path
        if log_dir != workdir:
            kept_deck = log_dir / deck_path.name
            kept_deck.write_text(deck_text)
        log_path = log_dir / f"{point.corner_id}.log"
        refs_by_id[point.corner_id] = {
            "deck": kept_deck.name,
            "log": log_path.name,
            "deck_path": kept_deck,
            "log_path": log_path,
        }
        deck_entries.append({
            "id": point.corner_id,
            "deck": str(deck_path),
            "timeout_s": timeout_s,
        })
    return deck_entries


def _batch_request(
    deck_entries: list[dict],
    pdk: Pdk,
    timeout_s: int,
    max_workers: int,
    capacity_wait_s: int,
    runner_version_check: str,
    launch_timeout_s: int | None = None,
) -> dict:
    """One ``klt sim`` deck-list request for the batch backend.

    ``launch_timeout_s`` bounds one launch call, which on a busy fleet can
    outlast klt's default of 900 s and end the run as ``batch_launch_unknown``.
    The capacity wait does not lengthen it."""
    request = {
        "backend": "batch",
        "models": {"pdk": pdk.variant},
        "decks": deck_entries,
        "options": {"max_workers": max_workers, "timeout_s": timeout_s},
        "batch": {
            "capacity_wait_s": capacity_wait_s,
            "runner_version_check": runner_version_check,
        },
    }
    if launch_timeout_s is not None:
        request["batch"]["launch_timeout_s"] = launch_timeout_s
    return request


def _check_worker_pdk(rep: dict, pdk: Pdk, job: str = "") -> None:
    """Refuse results from a fleet worker at another PDK revision than the
    pinned local tree: the harness checked the decks against the local models,
    so a worker at another revision simulated another library."""
    worker_pdk = (
        ((rep.get("environment") or {}).get("remote") or {})
        .get("worker_environment", {})
        .get("pdk", {})
    )
    worker_stamp = (worker_pdk or {}).get("stamp_text")
    if worker_stamp and pdk.version and worker_stamp.strip() != pdk.version.strip():
        raise BatchRunError(
            f"batch {job + ' ' if job else ''}worker PDK revision {worker_stamp!r} does not match "
            f"pinned local PDK revision {pdk.version!r}"
        )


def _collect_batch_report(
    tb: Testbench,
    points: list[PvtPoint],
    rep: dict,
    outdir: Path,
    refs_by_id: dict[str, dict],
    timeout_s: int,
) -> list[PointResult]:
    """The :class:`PointResult` of every point of one finished ``klt sim``
    report, its unit's streams kept as the point's raw log."""
    units_by_id = {u["id"]: u for u in rep.get("units", [])}
    results: list[PointResult] = []
    for point in points:
        refs = refs_by_id[point.corner_id]
        log_path: Path = refs["log_path"]
        unit = units_by_id.get(point.corner_id)
        if unit is None:
            log_path.write_text("ERROR: unit absent from klt sim batch report\n")
            results.append(
                PointResult(
                    point=point,
                    status="error",
                    **refs,
                    message="unit absent from klt sim batch report",
                )
            )
            continue
        stdout_text = ""
        stderr_text = ""
        if unit.get("stdout") and (outdir / unit["stdout"]).exists():
            stdout_text = (outdir / unit["stdout"]).read_text(errors="replace")
        if unit.get("stderr") and (outdir / unit["stderr"]).exists():
            stderr_text = (outdir / unit["stderr"]).read_text(errors="replace")
        combined = stdout_text + ("\n" if stdout_text and not stdout_text.endswith("\n") else "") + stderr_text
        if unit.get("timed_out"):
            log_path.write_text(combined + f"TIMEOUT after {timeout_s}s\n")
            results.append(
                PointResult(
                    point=point,
                    status="error",
                    seconds=float(unit.get("duration_s") or 0.0),
                    **refs,
                    message=f"ngspice timed out after {timeout_s}s",
                )
            )
            continue
        log_path.write_text(combined)
        results.append(
            _evaluate_output(
                tb,
                point,
                combined,
                unit.get("exit_code"),
                float(unit.get("duration_s") or 0.0),
                refs,
            )
        )
    return results


#: With ``units_per_job``, each fleet job is named ``job-<index>`` in the
#: request files, the member directories and every error that names one.
BATCH_JOB_PREFIX = "job-"
BATCH_CLIENT_LOGNAME = "klt_batch_client.log"


def client_log_path(workdir: Path) -> Path:
    """Where :func:`run_grid_batch` keeps the ``klt sim`` client's own output
    as the client writes it: the job's id first of all, then each refusal of
    a launch, so a job left pending is known by id while the client still
    waits for capacity, and after the run that submitted it is gone."""
    return workdir / BATCH_CLIENT_LOGNAME


def run_grid_batch(
    tb: Testbench,
    pdk: Pdk,
    points: list[PvtPoint],
    workdir: Path,
    timeout_s: int = DEFAULT_TIMEOUT_S,
    log_dir: Path | None = None,
    num_threads: int = 0,
    capacity_wait_s: int = 600,
    max_workers: int = 4,
    runner_version_check: str = "warn",
    units_per_job: int | None = None,
    max_in_flight: int = 4,
    capacity_retries: int = 0,
    retry_interrupted: int = 0,
    launch_timeout_s: int | None = None,
) -> list[PointResult]:
    """Run every PVT point off-host via ``klt sim`` ``decks`` mode on the Spot
    batch fleet, writing each unit's raw log into ``log_dir`` and parsing the
    same measurements as :func:`run_point`.

    The fleet kills a job at its whole-job ceiling (one hour) and runs a deck
    list with the pool the request asks for (``options.max_workers``, which this
    function always sets to ``max_workers``), so a grid too large for one job is run as a set
    of jobs: with ``units_per_job`` the points are cut, in grid order, into
    consecutive slices of at most that many points, each its own request, and
    one ``klt sim --batch-set`` invocation submits them all -- at most
    ``max_in_flight`` on the fleet at once, each with its own capacity wait of
    ``capacity_wait_s`` and up to ``capacity_retries`` re-submissions after a
    capacity refusal, and up to ``retry_interrupted`` resumptions of a job
    whose Spot instance the fleet reclaimed (``klt sim --batch-set
    --retry-interrupted``: only that job is re-run, from its own directory)
    -- and collects one report per slice. The results come
    back in grid order whatever order the jobs finished in. Without
    ``units_per_job`` (or when the grid fits it) the grid is one request and
    one job, as before.

    A job that returns no report (refused for capacity, failed before its
    report was written) fails the whole submission with :class:`BatchRunError`
    naming the job and the cause, as a single-job failure does; nothing is
    recorded from the jobs that did finish.
    """
    check_unique_artifact_ids(points)
    klt_exe = shutil.which("klt")
    if not klt_exe:
        raise BatchRunError("klt not found on PATH; cannot run --backend batch")

    workdir = absolute_path(workdir)
    log_dir = workdir if log_dir is None else absolute_path(log_dir)
    workdir.mkdir(parents=True, exist_ok=True)
    if launch_timeout_s is not None:
        _check_launch_timeout(klt_exe, launch_timeout_s, workdir)
    log_dir.mkdir(parents=True, exist_ok=True)

    slices: list[list[PvtPoint]] = [points]
    if units_per_job is not None and len(points) > units_per_job:
        slices = [points[i:i + units_per_job] for i in range(0, len(points), units_per_job)]
    refs_by_id: dict[str, dict] = {}

    def stage(part: list[PvtPoint]) -> list[dict]:
        return _stage_batch_decks(
            tb, pdk, part, workdir, log_dir, timeout_s, num_threads, refs_by_id
        )

    collected: list[tuple[str, dict, Path, list[PvtPoint]]] = []   # (job, report, its unit dir, its points)
    if len(slices) == 1:
        request = _batch_request(stage(points), pdk, timeout_s, max_workers, capacity_wait_s,
                                 runner_version_check, launch_timeout_s)
        req_path = workdir / "klt_batch_request.json"
        req_path.write_text(json.dumps(request, indent=2) + "\n")
        outdir = workdir / "klt_batch_out"
        report_path = workdir / "klt_batch_report.json"
        client_log = client_log_path(workdir)
        with client_log.open("w") as stream:
            proc = subprocess.run(
                [
                    klt_exe, "sim", str(req_path),
                    "--backend", "batch",
                    "--wait-for-capacity", str(capacity_wait_s),
                    "-o", str(outdir),
                    "--report-out", str(report_path),
                    "--format", "json",
                ],
                stdout=subprocess.PIPE,
                stderr=stream,
                text=True,
                check=False,
            )
        if not report_path.exists():
            detail = (client_log.read_text() or proc.stdout).strip()
            raise BatchRunError(
                f"klt sim batch failed without writing a report (exit {proc.returncode}): {detail}"
            )
        collected.append(("", json.loads(report_path.read_text()), outdir, points))
    else:
        requests: list[tuple[str, Path, list[PvtPoint]]] = []
        for index, part in enumerate(slices):
            job = f"{BATCH_JOB_PREFIX}{index:03d}"
            request = _batch_request(stage(part), pdk, timeout_s, max_workers, capacity_wait_s,
                                     runner_version_check, launch_timeout_s)
            req_path = workdir / f"{job}.request.json"
            req_path.write_text(json.dumps(request, indent=2) + "\n")
            requests.append((job, req_path, part))
        outdir = workdir / "klt_batch_out"
        envelope_path = workdir / "klt_batch_set.json"
        command = [
            klt_exe, "sim", "--batch-set", *(str(path) for _, path, _ in requests),
            "--backend", "batch",
            "--max-in-flight", str(max_in_flight),
            "--wait-for-capacity", str(capacity_wait_s),
        ]
        if capacity_retries > 0:
            command += ["--capacity-retries", str(capacity_retries)]
        if retry_interrupted > 0:
            command += ["--retry-interrupted", str(retry_interrupted)]
        command += ["-o", str(outdir), "--report-out", str(envelope_path), "--format", "json"]
        client_log = client_log_path(workdir)
        with client_log.open("w") as stream:
            proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=stream, text=True, check=False)
        if not envelope_path.exists():
            detail = (client_log.read_text() or proc.stdout).strip()
            raise BatchRunError(
                f"klt sim --batch-set failed without writing an envelope (exit {proc.returncode}): {detail}"
            )
        envelope = json.loads(envelope_path.read_text())
        members = {Path(entry.get("request", "")).name: entry
                   for entry in envelope.get("requests", [])}
        missing: list[str] = []
        for job, req_path, part in requests:
            entry = members.get(req_path.name)
            report_path = Path(entry.get("report") or "") if entry else Path()
            if not report_path.is_absolute():
                report_path = envelope_path.parent / report_path
            if entry is None or not entry.get("report") or not report_path.is_file():
                code = ((entry or {}).get("error") or {}).get("code") or "no report"
                missing.append(f"{job} ({code})")
                continue
            collected.append((job, json.loads(report_path.read_text()), report_path.parent, part))
        if missing:
            raise BatchRunError(
                f"klt sim --batch-set: {len(missing)} of {len(requests)} job(s) returned no "
                "report: " + ", ".join(missing)
            )

    for job, rep, _, _ in collected:
        _check_worker_pdk(rep, pdk, job)

    results: list[PointResult] = []
    for _job, rep, outdir, part in collected:
        results += _collect_batch_report(tb, part, rep, outdir, refs_by_id, timeout_s)
    return results


def run_grid(
    tb: Testbench,
    pdk: Pdk,
    points: list[PvtPoint],
    workdir: Path,
    jobs: int = 1,
    timeout_s: int = DEFAULT_TIMEOUT_S,
    log_dir: Path | None = None,
    num_threads: int = 0,
) -> list[PointResult]:
    """Run every PVT point; results come back in grid order regardless of jobs."""
    # Refuse before any worker starts: points sharing an id would overwrite
    # each other's deck/log in the shared workdir and evidence directory.
    check_unique_artifact_ids(points)
    # Resolve once, up front, so every worker agrees on the same directories.
    workdir = absolute_path(workdir)
    log_dir = None if log_dir is None else absolute_path(log_dir)
    results: list[PointResult | None] = [None] * len(points)

    def _one(index_point):
        index, point = index_point
        result = run_point(
            tb, pdk, point, workdir, timeout_s=timeout_s, log_dir=log_dir,
            num_threads=num_threads,
        )
        results[index] = result
        return result

    if jobs <= 1:
        for item in enumerate(points):
            _one(item)
    else:
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            list(pool.map(_one, enumerate(points)))

    return [r for r in results if r is not None]
