#!/usr/bin/env python3
"""Lock range, sign change, gap and the lowest frequency reached without a
gap, read off the records of the coarse-code bench (issue #7).

    python3 sim/coarse-code-continuity/diagnostics/tuning_continuity.py \\
        [--record <id> ...] [--write]

With no ``--record``, every finished record under the bench's ``records/``
is read. The script prints one document per corner -- and, with ``--write``,
puts each under ``tuning/<record>__<corner>.md``. A matched half-step comparison
goes alongside it in ``tuning/<full>__vs__<half>.md``. A corner summary follows.
It writes no record and changes nothing: the tables are a reading of the
records they name, and the README states which records.

How a corner is read (DR-005 and DR-006):

- A point is a sample of its load code. It counts toward an inferred lock range only
  when it passes the provisional crossing and amplitude rule and every device is inside its
  rating (the record's verdict is PASS): an operating point outside the
  ratings is not a result (DR-004 item 5).
- The tuning slope is read between two neighbouring grid points, as the
  change in frequency from one to the next. A change larger than DR-004's
  129 kHz has a sign; a smaller one is within the measurement uncertainty
  and has none.
- A lock range is a connected run of grid points -- nothing unusable between
  them -- on which every signed change has the same sign. Sign-less steps at
  a run's ends, or between two signed steps of one sign, belong to the range:
  nothing there contradicts the sign. Sign-less steps between a falling and a
  rising step belong to neither: they bracket the sign change, from the last
  point of the range before it to the first point of the range after it.
  When the two are the same point, the extremum is at that point.
- A run of usable points whose changes never have a sign has no lock range
  (DR-006: the code fails row 5 there), and neither has a run of one point,
  where no slope can be read. Both are said in the notes and contribute no
  frequency.
- A code's frequency span is the union of its lock ranges' spans. A corner's
  spans, over every code that has one, are merged; a gap is a frequency
  between two merged spans that no code reaches on a lock range, and its
  edges are the highest frequency below it and the lowest frequency above
  it. The lowest frequency reached without a gap from the top is the lower
  edge of the merged span that holds the corner's top frequency.
- A point with an amplitude in the window and no frequency there is one the
  window is too short to count (below the bench's floor) or one still
  starting: it is listed, never read as a stopped oscillation.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import cache
from hashlib import sha256
from itertools import product
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR))
from harness import cli, corners, oscillator, report, runner, stress

BENCH = "coarse-code-continuity"
# The published readings of these two historical records used the outer
# bounds of each code. Their corrected readings are separate documents.
REVISED_LOCK_RANGES = {"20261207-010915-d87033f", "20261207-012201-4ace1cb"}
#: The record reader of the top-frequency diagnostic (``parse_record`` and
#: its helpers): both benches write the same point table.
_READER = SIM_DIR / "max-frequency-pfet-fingers/diagnostics/top_frequency.py"

#: DR-004 item 4: the movement of a frequency when the maximum time step is
#: halved that a measurement supporting the row may not exceed. A change
#: between two neighbouring grid points smaller than it has no sign.
STEP_LIMIT_HZ = 129e3
#: DR-005: the nominal frequency a corner's gap-free span has to contain, and
#: the frequency its stretch asks it to reach down to.
NOMINAL_HZ = 2.578125e9
STRETCH_HZ = 1.25e9
HISTORICAL_COUNTING_RULE_NOTE = (
    "DR-004 provisionally counts six rising crossings and at least 1 mV differential amplitude "
    "(half peak-to-peak) over 20–90 ns. Both can occur early in a decaying transient. "
    "Onsets, lock ranges and sign changes below are inferred from points passing this rule. "
    "In the [fast-corner replay](../README.md#fast-corner-ring-down), the first qualifying "
    "samples of codes 6, 21 and 28 rang down at both steps. Each apparent initial rise "
    "then has only one remaining sample, leaving its slope and reversal unconfirmed."
)
#: A point with at least this differential amplitude in the window and no
#: frequency there is one the window cannot count, not a stopped oscillation:
#: ten times the sustained criterion's own floor.
ALIVE_V = 10e-3

_WINDOW_RE = re.compile(r"^- \*\*Measurement window\*\*: (.+?) to (.+?) after t = 0", re.MULTILINE)
_STEP_RE = re.compile(r"^- \*\*Maximum time step\*\*: (.+?) \(tran tmax\)", re.MULTILINE)
_STRESS_STEP_RE = re.compile(r"^- \*\*Stress maximum time step\*\*: (.+?) \(tran tmax\)", re.MULTILINE)
_ANALYSES_RE = re.compile(
    r"^- \*\*Analysis and measurement commands\*\*:\n((?:  - `[^`\n]+`\n)+)", re.MULTILINE
)
_EXCURSION_RE = re.compile(r"(\S+) max=[-+0-9.e]+ \(got ([-+0-9.e]+)\)")
_CYCLES_RE = re.compile(r"^- \*\*Averaged cycles\*\*: (\d+) ", re.MULTILINE)
_SCALE = {"f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "": 1.0, "k": 1e3}


def _reader():
    spec = importlib.util.spec_from_file_location("top_frequency", _READER)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


_records = _reader()
RecordError = _records.RecordError
parse_record = _records.parse_record
amps = _records.amps
corner_of = _records.corner_of


def seconds(text: str) -> float:
    """An ngspice time in seconds (``"20n"`` -> ``2e-8``), with the record's
    spelling allowed too (``"20 ns"``)."""
    match = re.fullmatch(r"([-+0-9.e]+) *(meg|[tgkmunpf])?[a-z]*", text.strip(), re.IGNORECASE)
    if not match or match.group(2) not in _SCALE:
        raise RecordError(f"not a time: {text!r}")
    return float(match.group(1)) * _SCALE[match.group(2)]


def ghz(hz: float, digits: int = 4) -> str:
    return f"{hz / 1e9:.{digits}f}"


def mhz(hz: float) -> str:
    return f"{hz / 1e6:.4f}"


def ua(current: float) -> str:
    """A current in microamps with the sweep labels' seven significant digits
    (``161.2699``), so a table reads the same number as the record's rows."""
    return f"{current * 1e6:.7g}"


def mv(volts: float) -> str:
    return f"{volts * 1e3:.6g}"


def volts(value: float) -> str:
    """A voltage as a record states it: in volts to four decimals, or in
    millivolts to three significant digits under 10 mV."""
    if abs(value) < 0.01:
        return f"{value * 1e3:.3g} mV"
    return f"{value:.4f} V"


def minus(text: str) -> str:
    """``text`` with a true minus sign, as the records spell negative temperatures."""
    return text.replace("-", "\u2212")


@dataclass(frozen=True)
class Sample:
    """One point of a load code: the tail current set, and what was measured."""

    current: float            # A, set: the sweep's value
    label: str                # the sweep's label of that current
    sustained: bool           # the window holds the criterion of a sustained oscillation
    usable: bool              # every device inside its rating over the whole transient
    amp: float                # V: half the peak-to-peak of the differential output in the window
    freq: float | None        # Hz, where the point is sustained; else None
    delivered: float | None   # A: the mean loop-tail current the two stages delivered
    verdict: str = "PASS"     # the record's verdict: PASS, or the checks the point failed

    @property
    def valid(self) -> bool:
        """Counts toward a lock range: sustained, inside the ratings, a frequency."""
        return self.freq is not None and self.usable


@dataclass(frozen=True)
class LockRange:
    """A connected run of grid points on which the frequency keeps one sign."""

    sign: int                 # +1: rising with the tail current; -1: falling
    samples: tuple[Sample, ...]

    @property
    def kind(self) -> str:
        return "rising" if self.sign > 0 else "falling"

    @property
    def i_lo(self) -> float:
        return self.samples[0].current

    @property
    def i_hi(self) -> float:
        return self.samples[-1].current

    @property
    def f_lo(self) -> float:
        return min(sample.freq for sample in self.samples)

    @property
    def f_hi(self) -> float:
        return max(sample.freq for sample in self.samples)


@dataclass(frozen=True)
class SignChange:
    """Where the sign of the tuning slope changes inside a code's usable
    points. ``before`` is the last point of the range ahead of the change
    and ``after`` the first point of the range behind it: the extremum lies
    between the two, at the one point when they are the same."""

    kind: str                 # "minimum" (falling, then rising) or "maximum"
    before: Sample
    after: Sample

    @property
    def text(self) -> str:
        span = (f" ({ghz(self.before.freq)} GHz)" if self.before is self.after
                else f" ({ghz(self.before.freq)} to {ghz(self.after.freq)} GHz)")
        return f"{self.kind} between {self.before.label} and {self.after.label}{span}"


@dataclass
class CodeResult:
    """One load code at one corner."""

    code: int
    samples: tuple[Sample, ...]
    ranges: list[LockRange] = field(default_factory=list)
    changes: list[SignChange] = field(default_factory=list)
    outside_ratings: list[Sample] = field(default_factory=list)   # oscillating, a device outside its rating
    unmeasured: list[Sample] = field(default_factory=list)        # amplitude in the window, no frequency
    notes: list[str] = field(default_factory=list)
    unrated: dict[str, float] = field(default_factory=dict)       # check -> the worst value a point reached

    @property
    def intervals(self) -> list[tuple[float, float]]:
        """The disjoint frequency intervals reached on this code's lock ranges."""
        spans = ((r.f_lo, r.f_hi, self.code) for r in self.ranges)
        return [(c["lo"], c["hi"]) for c in frequency_components(spans)]

    @property
    def oscillating(self) -> list[Sample]:
        return [sample for sample in self.samples if sample.sustained]

    def extremum(self, kind: str) -> Sample | None:
        """The point a reported ``"minimum"`` or ``"maximum"`` is at: the
        ``before`` sample of the matching sign change at the lowest frequency
        (a minimum) or the highest (a maximum), ranked before any display
        rounding and the first of two that tie; ``None`` where the code has
        no change of that kind."""
        matching = [change for change in self.changes if change.kind == kind]
        if not matching:
            return None
        pick = max if kind == "maximum" else min
        return pick(matching, key=lambda change: change.before.freq).before


@dataclass
class CornerReading:
    """Every load code of one corner, as read from a record's rows, and --
    where some oscillating point is outside the ratings -- the same codes
    read a second time with those points counted."""

    corner: tuple[str, str, float, float]   # (transistor, resistor, temperature C, supply V)
    codes: dict[int, CodeResult]
    counted: dict[int, CodeResult] | None = None


@dataclass
class CornerSummary:
    """What the corner's codes add up to (DR-005)."""

    corner: tuple[str, str, float, float]
    codes: dict[int, CodeResult]
    top: tuple[float, int] | None             # the highest frequency on any lock range, and its code
    components: list[dict]                    # the merged spans: lo, hi, codes, at_lo, at_hi
    gaps: list[dict]                          # lo, hi, width, below_codes, above_codes
    lowest_gap_free: tuple[float, int] | None # the lower edge of the merged span holding the top
    contains_nominal: bool
    reaches_stretch: bool
    unrated: int = 0                           # the oscillating points outside the ratings
    worst: dict[str, float] = field(default_factory=dict)   # check -> the worst value reached
    counted: CornerSummary | None = None       # the same with those points counted


def sample_of(point: dict) -> Sample:
    """One record row as a :class:`Sample`; the bench measures one output, ``clk``."""
    sustained = point["clk_sustained"] == "1"
    freq = float(point["clk_freq"])
    delivered = None
    if "loop_tail_1_current" in point and "loop_tail_2_current" in point:
        delivered = (float(point["loop_tail_1_current"]) + float(point["loop_tail_2_current"])) / 2
    return Sample(
        current=amps(point["tail_current"]),
        label=point["tail_current"],
        sustained=sustained,
        usable=point["verdict"] == "PASS",
        amp=float(point["clk_vdiff_amp"]),
        freq=freq if sustained and freq > 0 else None,
        delivered=delivered,
        verdict=point["verdict"],
    )


def late_cycle_criterion(text: str) -> str | None:
    """Read the generated late-cycle criterion, when recorded."""
    evidence = text.partition("## Evidence\n")[2].partition("\n## ")[0]
    criterion = re.search(r"^- \*\*Sustained-oscillation criterion\*\*: (.+)$", evidence, re.MULTILINE)
    if criterion and "final quarter" in criterion[1]:
        return criterion[1]
    return None


def measurement_floor(record: dict) -> float:
    """The record's counting floor in Hz, using DR-004's any-phase rule for late cycles."""
    text = record["path"].read_text()
    window = _WINDOW_RE.search(text)
    cycles = _CYCLES_RE.search(text)
    if window is None or cycles is None:
        raise RecordError(f"{record['path']}: no measurement-window or averaged-cycles line")
    span = seconds(window.group(2)) - seconds(window.group(1))
    if span <= 0:
        raise RecordError(f"{record['path']}: the measurement window is empty")
    configured = int(cycles.group(1))
    if late_cycle_criterion(text):
        return max((configured + 1) / span,
                   (oscillator.MIN_LATE_PERIODS + 1) / (span * oscillator.LATE_WINDOW_FRACTION))
    return configured / span


def analysis_commands(provenance: str) -> list[str]:
    blocks = _ANALYSES_RE.findall(provenance)
    return re.findall(r"^  - `([^`]+)`$", blocks[0], re.MULTILINE) if len(blocks) == 1 else []


def stated_step(record: dict) -> float:
    """The step agreed by the display, deck command and stress evidence."""
    text = record["path"].read_text()
    provenance = text.partition("## Input provenance\n")[2].partition("\n## ")[0]
    evidence = text.partition("## Evidence\n")[2].partition("\n## ")[0]
    display = _STEP_RE.findall(evidence)
    stress = _STRESS_STEP_RE.findall(evidence)
    transients = [line for line in analysis_commands(provenance)
                  if re.match(r"^\s*tran(?:\s|$)", line, re.IGNORECASE)]
    if len(display) != 1 or len(stress) != 1 or len(transients) != 1:
        raise RecordError("missing or ambiguous step in the evidence or transient command")
    step = seconds(display[0])
    transient_step = oscillator.parse_tran(transients[0], record["path"]).tmax
    if not all(isclose(value, step, rel_tol=1e-6) for value in (transient_step, seconds(stress[0]))):
        raise RecordError("displayed, transient command and stress maximum steps disagree")
    return step


def manifest_step() -> float:
    """The maximum time step the committed manifest states: the fourth
    operand of its one ``tran`` line."""
    path = SIM_DIR / BENCH / "testbench/tb.json"
    try:
        return oscillator.parse_oscillator(json.loads(path.read_text()), path).tran.tmax
    except ValueError as exc:
        raise RecordError(str(exc)) from exc


def manifest_sweep() -> dict[str, list[str]]:
    """The committed manifest's swept axes as ``{axis: its level labels}``,
    the code/current points one corner of the bench holds."""
    manifest = json.loads((SIM_DIR / BENCH / "testbench/tb.json").read_text())
    return {axis["name"]: [
        str(value["label"]) if isinstance(value, dict) else str(value)
        for value in axis["values"]
    ] for axis in manifest["sweep"]}


#: The records committed with a raw log per point, before the compact form.
#: Every later record must keep the compact evidence (issue #7).
RAW_LOG_RECORDS = frozenset({
    "20261207-010914-d87033f", "20261207-010915-d87033f", "20261207-010916-d87033f",
    "20261207-012200-4ace1cb", "20261207-012201-4ace1cb", "20261207-012202-4ace1cb",
})
# Their published tuning documents predate the adjacent-code columns.
LEGACY_CODE_TABLE_RECORDS = RAW_LOG_RECORDS | {"20261226-105531-f244c2a"}

#: The table column each stress metric is rolled up into, and its scale. The
#: substrate voltage (``vsub``) has no column; only the verdict carries it.
_ROLLUPS = {
    "vds": ("max \\|Vds\\| (V)", 1.0), "vgs": ("max \\|Vgs\\| (V)", 1.0),
    "vgd": ("max \\|Vgd\\| (V)", 1.0), "vdb": ("max \\|Vdb\\| (V)", 1.0),
    "vdb_fwd": ("max Vdb_fwd (V)", 1.0), "vres": ("max \\|Vres\\| (V)", 1.0),
    "ires": ("max \\|Ires\\| (mA)", 1e3),
}


@cache
def bench_measurements() -> tuple[tuple[str, ...], dict, dict]:
    """The bench's plain measurement names, its stress groups as
    ``{measurement: (device model, metric)}``, and its rating checks."""
    tb = cli.load(str(SIM_DIR / BENCH))
    if tb.stress is None:
        raise stress.StressManifestError(
            f"{tb.directory / 'tb.json'}: the bench has no '{stress.MANIFEST_KEY}' declaration")
    groups = stress.bench_groups(tb)
    return tuple(name for name in tb.measure if name not in groups), groups, tb.checks


def block_supports(point: dict, block: dict[str, float], devices: dict[str, str]) -> bool:
    """Do a point's retained measurements give the row the record prints:
    every plain measurement, every stress column, and the rating verdict?"""
    plain, groups, checks = bench_measurements()
    if any(name not in block or point.get(name) != report._fmt(block[name]) for name in plain):
        return False

    failures = {}
    if point["verdict"] != "PASS":
        for text in point["verdict"].removeprefix("FAIL - ").split("; "):
            match = _EXCURSION_RE.fullmatch(text)
            if match is None or match[1] not in groups:
                return False
            failures[match[1]] = (text, float(match[2]))

    rolled: dict[str, float] = {}
    for model, metric in set(groups.values()):
        key = f"s_{model}_{metric}"
        device = devices.get(key)
        name = f"{device}_{metric}"
        if key not in block or groups.get(name) != (model, metric):
            return False
        value, limit = block[key], checks[name]["max"]
        rolled[metric] = max(rolled.get(metric, value), value)
        named = [found for check, found in failures.items() if groups[check] == (model, metric)]
        if value > limit:
            expected = f"{name} max={report._fmt(limit)} (got {report._fmt(value)})"
            if failures.get(name, ("",))[0] != expected:
                return False
            if any(found > float(report._fmt(value)) for _, found in named):
                return False
        elif named:
            return False
    return all(point.get(_ROLLUPS[metric][0]) == report._fmt(value * _ROLLUPS[metric][1])
               for metric, value in rolled.items() if metric in _ROLLUPS)


def retained_evidence(record: dict) -> bool:
    """Match the point table to its finished bundle: the compact measurements
    behind every row, or the raw logs of the records that predate that form."""
    path = record["path"]
    bundle = path.parents[1] / report.EVIDENCE_DIR / record["id"]
    expected = {point["corner-id"]: point for point in record["points"]}
    if (bundle / report.INCOMPLETE_MARKER).exists():
        return False
    evidence = path.read_text().partition("## Evidence\n")[2].partition("\n## ")[0]
    if "- **Evidence form**: `compact`" not in evidence:
        return (record["id"] in RAW_LOG_RECORDS
                and expected.keys() == {log.stem for log in bundle.glob("*.log") if log.is_file()})

    try:
        with (bundle / report.COMPACT_FILENAME).open() as stream:
            if not stream.readline().startswith(f"# Compact evidence of record {record['id']},"):
                return False
            devices: dict[str, str] = {}
            for point_id, block in runner.iter_compact_points(stream, devices):
                point = expected.pop(point_id, None)
                if point is None or not block_supports(point, block, devices):
                    return False
    except (OSError, UnicodeError):
        return False
    return not expected


def complete(record: dict) -> bool:
    """Does the table cover the manifest grid once at one PVT point with a
    finished evidence bundle for those same points? Electrical failures count."""
    if record["status"] not in {"pass", "fail", "characterized"} or not record["points"]:
        return False
    axes = manifest_sweep()
    expected = set(product(axes["load_code"], axes["tail_current"]))
    points = record["points"]
    if len(points) != len(expected):
        return False
    seen = set()
    try:
        first = points[0]
        pvt = corner_of(first)
        _, _, temp, supply = pvt
        if temp not in _records.TEMPS or supply not in _records.SUPPLIES:
            return False
        process = next(c for c in corners.resolve_corners(["mos_x_res"])
                       if c.sections == (first["mos"], first["resistor"]))
        prefix = corners.PvtPoint(process, temp, supply).corner_id
        for point in points:
            code, current = point["load_code"], point["tail_current"]
            if (corner_of(point) != pvt
                    or point["corner-id"] != f"{prefix}_load_code-{code}_tail_current-{current}"
                    or not (point["verdict"] == "PASS" or point["verdict"].startswith("FAIL - "))):
                return False
            seen.add((code, current))
    except (KeyError, ValueError, StopIteration):
        return False
    return seen == expected and retained_evidence(record)


def expected_analyses(provenance: str, scale: float | None) -> list[str] | None:
    """Generate the bench commands at this scale from the hashed manifest."""
    digest = re.search(r"^- \*\*Manifest sha256\*\*: `([0-9a-f]{64})`$", provenance, re.MULTILINE)
    if digest is None:
        return None
    retained = re.search(r"^- \*\*Retained manifest\*\*: `(corners/[\w-]+/frozen/tb\.json)`$",
                         provenance, re.MULTILINE)
    bench = SIM_DIR / BENCH
    paths = [bench / "testbench/tb.json"]
    if retained:
        paths.insert(0, bench / retained[1])
    for path in paths:
        if not path.is_file():
            continue
        data = path.read_bytes()
        if sha256(data).hexdigest() != digest[1]:
            continue
        try:
            manifest = json.loads(data)
            oscillator.derive(manifest, path, tmax_scale=scale)
            return manifest["analyses"]
        except ValueError:
            return None
    return None


def comparison_setup(record: dict, scale: float | None) -> tuple | None:
    """Identify the circuit, model revision and measurement setup from the
    recorded inputs and commands. Allow command changes generated by the
    requested time-step scale, including the oscillator's padding period."""
    text = record["path"].read_text()
    provenance = text.partition("## Input provenance\n")[2].partition("\n## ")[0]
    evidence = text.partition("## Evidence\n")[2].partition("\n## ")[0]
    for label in ("DUT netlist", "Bench fragment"):
        if not re.search(rf"^- \*\*{label}\*\*: .*`[0-9a-f]{{64}}`", provenance, re.MULTILINE):
            return None
    if not (_WINDOW_RE.search(evidence) and _CYCLES_RE.search(evidence)):
        return None

    analyses = analysis_commands(provenance)
    if not analyses or analyses != expected_analyses(provenance, scale):
        return None
    inputs = _ANALYSES_RE.sub("", provenance)
    setup = tuple(line for line in inputs.splitlines() if not line.startswith("- **Retained "))
    fields = tuple(line for line in evidence.splitlines() if not line.startswith((
        "- **Maximum time step**:", "- **Stress maximum time step**:", "- **Evidence form**:",
        "- **Note**: maximum time step scaled by ")))
    # A PDK root is local to a worker. The model name and open_pdks revision identify the models.
    model = re.search(r"^- PDK: ([^\n]+?), via ", text, re.MULTILINE)
    simulator = re.search(r"^- ngspice: (.+)$", text, re.MULTILINE)
    if model is None or simulator is None:
        return None
    return (corner_of(record["points"][0]), setup, fields, model[1], simulator[1])


def partition_steps(records: list[dict]) -> tuple[list[dict], list[dict]]:
    """The records at the manifest's maximum time step and those at half of
    it, each in record-id order. A record at another step is left out, and
    one whose stated step cannot be read is skipped with a note on stderr."""
    base = []
    halves = []
    own = manifest_step()
    for record in sorted(records, key=lambda r: r["id"]):
        if record["status"] == "error":
            continue
        try:
            step = stated_step(record)
        except ValueError as exc:
            print(f"skipping {record['id']}: {exc}", file=sys.stderr)
            continue
        if isclose(step, own, rel_tol=1e-6):
            base.append(record)
        elif isclose(step, own / 2, rel_tol=1e-6):
            halves.append(record)
    return base, halves


def match_steps(full_steps: Iterable[dict], halves: list[dict]) -> dict[str, dict]:
    """The newest eligible half-step for the earliest matching full-step
    record of each setup, keyed by that full record's id. ``full_steps`` holds
    the complete full-step records in record-id order and is read only until
    every half-step setup has its match; a record is not validated here."""
    newest = {}
    for half in halves:
        if complete(half):
            setup = comparison_setup(half, 0.5)
            if setup is not None:
                newest[setup] = half
    checks = {}
    if not newest:
        return checks
    for full in full_steps:
        setup = comparison_setup(full, None)
        if setup not in newest:
            continue
        # Legacy coverage checked log names. A time-step comparison also needs
        # the frequency in each log, just as it does for compact evidence.
        if full["id"] in RAW_LOG_RECORDS:
            try:
                frequency_rows(full, required=True)
            except (OSError, RecordError) as exc:
                print(f"skipping comparison for {full['id']}: {exc}", file=sys.stderr)
                continue
        checks[full["id"]] = newest.pop(setup)
        if not newest:
            break
    return checks


def split_records(records: list[dict]) -> tuple[list[dict], dict[str, dict]]:
    """Full-step readings, and the newest eligible half-step for the earliest
    matching full-step record of each setup, keyed by that full record's id.
    The complete full-step records reach the matcher as a lazy stream, so a
    record behind the last match is not validated."""
    base, halves = partition_steps(records)
    return base, match_steps((record for record in base if complete(record)), halves)


def corner_id(point: dict) -> str:
    """The PVT artifact id of a row -- its process corner, temperature and
    supply -- without the swept tags that follow its load code."""
    return point["corner-id"].split("_load_code-")[0]


def _sign(delta: float, threshold: float) -> int:
    return 1 if delta > threshold else -1 if delta < -threshold else 0


def _runs(valid: list[tuple[int, Sample]]) -> list[list[tuple[int, Sample]]]:
    """The connected runs of usable points: grid neighbours together, a run
    broken wherever the grid point between two of them is not usable."""
    runs: list[list[tuple[int, Sample]]] = []
    for index, sample in valid:
        if runs and index == runs[-1][-1][0] + 1:
            runs[-1].append((index, sample))
        else:
            runs.append([(index, sample)])
    return runs


def lock_ranges(run: list[tuple[int, Sample]], threshold: float = STEP_LIMIT_HZ
                ) -> tuple[list[LockRange], list[SignChange]]:
    """The lock ranges of one connected run of usable points, and the sign
    changes between them (the module docstring). ``run`` is ``(grid index,
    sample)`` pairs in current order."""
    at = dict(run)
    steps = [(left, right, _sign(b.freq - a.freq, threshold))
             for (left, a), (right, b) in zip(run, run[1:])]
    ranges: list[LockRange] = []
    changes: list[SignChange] = []
    sign_now, first, last, loose = 0, run[0][0], run[0][0], []
    for left, right, sign in steps:
        if sign == 0:
            loose.append((left, right))
            continue
        if sign_now == 0:
            first = loose[0][0] if loose else left   # sign-less steps at the start belong to the range
        elif sign != sign_now:
            ranges.append(LockRange(sign_now, tuple(at[i] for i in at if first <= i <= last)))
            changes.append(SignChange("minimum" if sign_now < 0 else "maximum", at[last], at[left]))
            first = left
        sign_now, last, loose = sign, right, []
    if sign_now != 0:
        if loose:
            last = loose[-1][1]   # and so do the ones at the end
        ranges.append(LockRange(sign_now, tuple(at[i] for i in at if first <= i <= last)))
    return ranges, changes


def read_code(code: int, samples: list[Sample], *, threshold: float = STEP_LIMIT_HZ,
              alive: float = ALIVE_V, count_unrated: bool = False) -> CodeResult:
    """One load code from its samples in current order. With ``count_unrated``,
    the oscillating points outside the ratings count toward lock ranges too."""
    ranges: list[LockRange] = []
    changes: list[SignChange] = []
    notes: list[str] = []
    runs = _runs([(index, sample) for index, sample in enumerate(samples)
                  if sample.valid or (count_unrated and sample.freq is not None)])
    for run in runs:
        if len(run) == 1:
            continue
        found, moved = lock_ranges(run, threshold)
        if not found:
            notes.append(f"no sign resolved within {mhz(threshold)} MHz from {run[0][1].label} "
                         f"to {run[-1][1].label}")
        ranges += found
        changes += moved
    singles = [sample.label for run in runs if len(run) == 1 for _, sample in run]
    if singles:
        why = "no slope can be read" if len(runs) == 1 else "no usable neighbour"
        notes.append("oscillates only at single points, "
                     + (", ".join(singles[:-1]) + " and " if len(singles) > 1 else "")
                     + singles[-1] + f" ({why})")
    oscillating = [sample for sample in samples if sample.sustained]
    if oscillating:
        if oscillating[0] is samples[0]:
            notes.append(f"still sustained at the grid's lowest current, {samples[0].label}")
        if oscillating[-1] is samples[-1]:
            notes.append(f"still sustained at the grid's highest current, {samples[-1].label}")
    outside = [sample for sample in samples if sample.sustained and not sample.usable]
    for sample in outside:
        notes.append(f"outside the PDK ratings at {sample.label}")
    unrated: dict[str, float] = {}
    for sample in outside:
        for check, value in _EXCURSION_RE.findall(sample.verdict):
            unrated[check] = max(unrated.get(check, float("-inf")), float(value))
    unmeasured = [sample for sample in samples if not sample.sustained and sample.amp >= alive]
    for sample in unmeasured:
        notes.append(f"no frequency in the window at {sample.label} (amplitude {mv(sample.amp)} mV: "
                     "slower than the window counts, or still starting)")
    if oscillating:
        for sample in samples[samples.index(oscillating[0]) + 1:samples.index(oscillating[-1])]:
            if not sample.sustained and sample.amp < alive:
                notes.append(f"not sustained at {sample.label}, between sustained points")
    return CodeResult(code=code, samples=tuple(samples), ranges=ranges, changes=changes,
                      outside_ratings=outside, unmeasured=unmeasured, notes=notes, unrated=unrated)


def frequency_rows(record: dict, *, required: bool) -> list[dict]:
    """Use the simulator frequencies before rounding. Table-only previews and
    historical standalone reports retain their printed values. A comparison
    requires matching frequencies for both steps, including legacy raw logs."""
    points = record["points"]
    if not required and ("path" not in record or "id" not in record):
        return points
    bundle = record["path"].parents[1] / report.EVIDENCE_DIR / record["id"]
    if not required and not (bundle / report.COMPACT_FILENAME).is_file():
        return points
    measurements = report._bundle_measurements(bundle)
    rows = []
    for point in points:
        point_id = point["corner-id"]
        freq = measurements.get(point_id, {}).get("clk_freq")
        if freq is None or report._fmt(freq) != point["clk_freq"]:
            if required:
                raise RecordError(f"{record['id']}: missing or inconsistent clk_freq for {point_id}")
            return points
        rows.append(dict(point, clk_freq=freq))
    return rows


def read_corner(record: dict, count_unrated: bool = False, *, require_frequencies: bool = False) -> CornerReading:
    """One corner's rows, grouped by load code and read; a record of this
    bench holds one corner. The reading also carries, as ``counted``, the
    codes read with the oscillating points outside the ratings counted, when
    there are any."""
    by_code: dict[int, list[Sample]] = {}
    for point in frequency_rows(record, required=require_frequencies):
        by_code.setdefault(int(point["load_code"]), []).append(sample_of(point))
    ordered = {code: sorted(found, key=lambda sample: sample.current) for code, found in by_code.items()}
    reading = CornerReading(
        corner=corner_of(record["points"][0]),
        codes={code: read_code(code, found, count_unrated=count_unrated)
               for code, found in sorted(ordered.items())},
    )
    if not count_unrated and any(result.outside_ratings for result in reading.codes.values()):
        reading.counted = {code: read_code(code, found, count_unrated=True)
                          for code, found in sorted(ordered.items())}
    return reading


def summarise(reading: CornerReading) -> CornerSummary:
    """A corner's codes together: the merged spans, the gaps between them,
    the top, and the lowest frequency reached from it without a gap -- and,
    where points are outside the ratings, the same with those counted."""
    summary = _summarise_codes(reading.corner, reading.codes)
    summary.unrated = sum(len(result.outside_ratings) for result in reading.codes.values())
    for result in reading.codes.values():
        for check, value in result.unrated.items():
            summary.worst[check] = max(summary.worst.get(check, float("-inf")), value)
    if reading.counted is not None:
        summary.counted = _summarise_codes(reading.corner, reading.counted)
    return summary


def frequency_components(spans: Iterable[tuple[float, float, int]]) -> list[dict]:
    """Merge touching or overlapping lock ranges and keep the codes at their edges."""
    components: list[dict] = []
    for lo, hi, code in sorted(spans):
        if not components or lo > components[-1]["hi"]:
            components.append({"lo": lo, "hi": hi, "codes": set(), "at_lo": code, "at_hi": code})
        component = components[-1]
        component["codes"].add(code)
        if hi > component["hi"]:
            component["hi"], component["at_hi"] = hi, code
    for component in components:
        component["codes"] = sorted(component["codes"])
    return components


def _summarise_codes(corner: tuple[str, str, float, float], codes: dict[int, CodeResult]) -> CornerSummary:
    spans = [(lock.f_lo, lock.f_hi, code) for code, result in codes.items() for lock in result.ranges]
    components = frequency_components(spans)
    gaps = []
    for below, above in zip(components, components[1:]):
        gaps.append({
            "lo": below["hi"], "hi": above["lo"], "width": above["lo"] - below["hi"],
            "below_codes": sorted({code for _, hi, code in spans if hi == below["hi"]}),
            "above_codes": sorted({code for lo, _, code in spans if lo == above["lo"]}),
        })
    top = (components[-1]["hi"], components[-1]["at_hi"]) if components else None
    lowest = (components[-1]["lo"], components[-1]["at_lo"]) if components else None
    return CornerSummary(
        corner=corner, codes=codes, top=top, components=components, gaps=gaps,
        lowest_gap_free=lowest,
        contains_nominal=lowest is not None and lowest[0] <= NOMINAL_HZ <= top[0],
        reaches_stretch=lowest is not None and lowest[0] <= STRETCH_HZ <= top[0],
    )


@dataclass
class StepComparison:
    """One corner at the manifest's maximum time step against the same corner
    at half of it (``--tmax-scale 0.5``): how far a frequency and the
    difference between two neighbours move, and whether any lock range or
    sign change is a different one; and the oscillating points outside the
    ratings at each step, with the worst excursion of each check."""

    corner: tuple[str, str, float, float]
    points: int                  # sustained with a rated frequency in both records
    max_delta_hz: float          # the largest movement of one frequency
    max_delta_ppm: float         # ... as a fraction of that frequency
    max_step_delta_hz: float     # the largest movement of a difference between neighbours
    moved: dict[int, str]        # the codes whose lock ranges or sign changes differ, and how
    codes: list[int] = field(default_factory=list)   # every code the two records both hold
    outside: tuple[int, int, int] = (0, 0, 0)   # oscillating points outside the ratings: full step, half, both
    worst: dict[str, tuple[float | None, float | None]] = field(default_factory=dict)
    # check -> its worst excursion over the corner at the full step and at half of it


def _worst(codes: dict[int, CodeResult]) -> dict[str, float]:
    """``{check: the worst value it reached over the corner}`` over the
    oscillating points outside the ratings."""
    worst: dict[str, float] = {}
    for result in codes.values():
        for check, value in result.unrated.items():
            worst[check] = max(worst.get(check, float("-inf")), value)
    return worst


def _outside(codes: dict[int, CodeResult]) -> dict[tuple[int, str], Sample]:
    """``{(code, current label): point}`` of the oscillating points outside
    the ratings."""
    return {(code, sample.label): sample
            for code, result in codes.items() for sample in result.outside_ratings}


def _excursion(check: str, value: float | None) -> str:
    if value is None:
        return "none"
    if check.endswith("_ires"):
        return f"{value * 1e3:.6g} mA"
    return volts(value)


def _shape(result: CodeResult) -> tuple:
    return (tuple((lock.sign, lock.i_lo, lock.i_hi) for lock in result.ranges),
            tuple((change.kind, change.before.current, change.after.current) for change in result.changes))


def _shape_text(result: CodeResult) -> str:
    text = ", ".join(f"{lock.kind} {ua(lock.i_lo)} to {ua(lock.i_hi)}" for lock in result.ranges) \
        or "no lock range"
    changes = "; ".join(change.text for change in result.changes)
    return text + (f"; {changes}" if changes else "")


def compare_step(full: CornerReading, half: CornerReading) -> StepComparison:
    compared = StepComparison(corner=full.corner, points=0, max_delta_hz=0.0, max_delta_ppm=0.0,
                              max_step_delta_hz=0.0, moved={})
    for code, result in sorted(full.codes.items()):
        other = half.codes.get(code)
        if other is None:
            continue
        compared.codes.append(code)
        mine = {sample.label: sample for sample in result.samples if sample.valid}
        theirs = {sample.label: sample for sample in other.samples if sample.valid}
        shared = [sample.label for sample in result.samples
                  if sample.label in mine and sample.label in theirs]
        for label in shared:
            delta = abs(theirs[label].freq - mine[label].freq)
            if delta > compared.max_delta_hz:
                compared.max_delta_hz = delta
                compared.max_delta_ppm = delta / mine[label].freq * 1e6
        at = {sample.label: index for index, sample in enumerate(result.samples)}
        for before, after in zip(shared, shared[1:]):
            if at[after] - at[before] == 1:   # neighbours on the grid
                step = abs((theirs[after].freq - theirs[before].freq)
                           - (mine[after].freq - mine[before].freq))
                compared.max_step_delta_hz = max(compared.max_step_delta_hz, step)
        compared.points += len(shared)
        if _shape(result) != _shape(other):
            compared.moved[code] = f"full: {_shape_text(result)}; half: {_shape_text(other)}"
    full_outside, half_outside = _outside(full.codes), _outside(half.codes)
    compared.outside = (len(full_outside), len(half_outside),
                        len(full_outside.keys() & half_outside.keys()))
    full_worst, half_worst = _worst(full.codes), _worst(half.codes)
    compared.worst = {check: (full_worst.get(check), half_worst.get(check))
                      for check in sorted(full_worst.keys() | half_worst.keys())}
    return compared


def step_lines(compared: StepComparison) -> list[str]:
    if compared.points == 0:
        out = ["The two records share no point passing the counting rule inside the ratings at both steps."]
    else:
        out = [f"- Over {compared.points} points passing the counting rule inside the ratings in both records, halving the "
               f"maximum time step moves a frequency by at most {mhz(compared.max_delta_hz)} MHz "
               f"({compared.max_delta_ppm:.0f} ppm), and the difference between two neighbouring points "
               f"by at most {compared.max_step_delta_hz / 1e3:.1f} kHz, against the "
               f"{mhz(STEP_LIMIT_HZ)} MHz that gives a change a sign."]
    if compared.moved:
        out.append(f"- The lock ranges or the sign changes of {len(compared.moved)} code(s) read "
                   "differently at half the step: " + ", ".join(map(str, sorted(compared.moved))) + ".")
    else:
        out.append("- The inferred lock ranges and sign changes use the same current samples at both steps.")
    full, half, both = compared.outside
    line = (f"- Points passing the counting rule outside the ratings: {full} at the manifest's step and {half} at "
            f"half of it, {both} of them the same points.")
    if compared.worst:
        line += (" The worst excursions, at the manifest's step and at half of it: "
                 + "; ".join(f"{check} {_excursion(check, a)} and {_excursion(check, b)}"
                             for check, (a, b) in compared.worst.items()) + ".")
    out.append(line)
    return out


def step_table(compared: StepComparison) -> str:
    """One row per code compared: whether it reads the same at half the step,
    and, where it does not, both readings."""
    lines = ["| Code | At half the step | Full step; half step |", "|---|---|---|"]
    for code in compared.codes:
        if code in compared.moved:
            lines.append(f"| {code} | moved | {compared.moved[code]} |")
        else:
            lines.append(f"| {code} | same |  |")
    return "\n".join(lines)


def corner_table(summary: CornerSummary) -> str:
    """One row per lock range of every code; a code without one gets a row
    that says so; a code's notes follow its rows."""
    lines = [
        "| Code | Lock range | Tail current (uA) | Frequency (GHz) | Points | Sign change | Note |",
        "|---|---|---|---|---|---|---|",
    ]
    for code, result in sorted(summary.codes.items()):
        events = "; ".join(change.text for change in result.changes)
        notes = "; ".join(result.notes)
        if result.ranges:
            for number, lock in enumerate(result.ranges):
                lines.append(f"| {code} | {lock.kind} | {ua(lock.i_lo)} to {ua(lock.i_hi)} | "
                             f"{ghz(lock.f_lo)} to {ghz(lock.f_hi)} | {len(lock.samples)} | "
                             f"{events if number == 0 else ''} | {notes if number == 0 else ''} |")
        else:
            lines.append(f"| {code} | none | -- | -- | 0 | {events} | {notes} |")
    return "\n".join(lines)


@dataclass(frozen=True)
class AdjacentPair:
    """How two numerically consecutive codes meet on their lock ranges, in
    Hz before any rounding. ``overlaps``: the frequencies both reach, each a
    ``(lo, hi)`` that is a point contact where its two bounds are equal.
    ``gaps``: the open intervals between the merged spans of the pair, each
    the span below's ``hi`` and the span above's ``lo``. ``no_range``: the
    codes of the pair that reach no frequency; then there are no overlaps
    and no gaps."""

    overlaps: tuple[tuple[float, float], ...]
    gaps: tuple[tuple[float, float], ...]
    no_range: tuple[int, ...]

    @property
    def no_range_text(self) -> str:
        """``no range for 30``, ``no range for 30 and 31``."""
        return "no range for " + " and ".join(map(str, self.no_range))


def adjacent_code_pair(first: CodeResult, second: CodeResult) -> AdjacentPair:
    """Where the lock ranges of two consecutive codes meet, before rounding:
    the one calculation both tables of a pair read."""
    intervals = {result.code: result.intervals for result in (first, second)}
    no_range = tuple(code for code, spans in intervals.items() if not spans)
    if no_range:
        return AdjacentPair((), (), no_range)
    overlaps = []
    for (lo1, hi1), (lo2, hi2) in product(intervals[first.code], intervals[second.code]):
        lo, hi = max(lo1, lo2), min(hi1, hi2)
        if lo <= hi:
            overlaps.append((lo, hi))
    combined = frequency_components(
        (lo, hi, code) for code, spans in intervals.items() for lo, hi in spans
    )
    gaps = tuple((lower["hi"], upper["lo"]) for lower, upper in zip(combined, combined[1:]))
    return AdjacentPair(tuple(overlaps), gaps, ())


def adjacent_code_cells(first: CodeResult, second: CodeResult | None) -> tuple[str, str]:
    """Shared frequencies and uncovered intervals within two consecutive codes' combined span."""
    if second is None:
        return "--", "--"
    pair = adjacent_code_pair(first, second)
    if pair.no_range:
        return pair.no_range_text, "--"
    shared = [f"{ghz(lo, 6)} (touch)" if lo == hi else f"{ghz(lo, 6)} to {ghz(hi, 6)}"
              for lo, hi in pair.overlaps]
    gaps = [f"{ghz(lo, 6)} to {ghz(hi, 6)}" for lo, hi in pair.gaps]
    return ", ".join(shared) or "none", ", ".join(gaps) or "none"


def code_table(summary: CornerSummary, *, historical: bool = False, adjacent: bool = True) -> str:
    """One row per code: where it starts to oscillate, its deepest minimum and
    its highest maximum (the grid point the sign change is at, and the
    frequency there), the span of its lock ranges, and how many of its
    oscillating points are outside the ratings."""
    onset_column = "Oscillates from" if historical else "First rule pass"
    lines = [
        f"| Code | {onset_column} (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | "
        "There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings |",
        "|---|---|---|---|---|---|---|---|",
    ]
    if adjacent:
        lines[0] += " Shared with code N+1 (GHz) | Gaps within this pair (GHz) |"
        lines[1] += "---|---|"
    for code, result in sorted(summary.codes.items()):
        oscillating = result.oscillating
        onset = ua(oscillating[0].current) if oscillating else "none"
        dip, peak = result.extremum("minimum"), result.extremum("maximum")
        minimum = "-- | --" if dip is None else f"{ua(dip.current)} | {ghz(dip.freq)}"
        maximum = "-- | --" if peak is None else f"{ua(peak.current)} | {ghz(peak.freq)}"
        span = ", ".join(f"{ghz(lo)} to {ghz(hi)}" for lo, hi in result.intervals) or "--"
        lines.append(f"| {code} | {onset} | {minimum} | {maximum} | {span} | "
                     f"{len(result.outside_ratings)} |")
        if adjacent:
            shared, gaps = adjacent_code_cells(result, summary.codes.get(code + 1))
            lines[-1] += f" {shared} | {gaps} |"
    return "\n".join(lines)


def summary_table(summaries: list[CornerSummary]) -> str:
    """One line per corner. The last three columns are about the oscillating
    points outside the PDK ratings: how many, and the lowest frequency reached
    without a gap once they are counted."""
    lines = [
        "| Transistor | Resistor | Temp (C) | Supply (V) | Top frequency (GHz) | Code | "
        "Lowest without a gap (GHz) | Code | Gaps | Widest gap (MHz) | Contains 2.578125 GHz | "
        "Reaches 1.25 GHz | Points outside the ratings | Lowest without a gap, those counted (GHz) | Code |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s in summaries:
        mos, res, temp, supply = s.corner
        if s.top is None:
            top_cells = "none | -- | -- | -- | -- | -- | no | no"
        else:
            widest = max((gap["width"] for gap in s.gaps), default=None)
            top_cells = (
                f"{ghz(s.top[0])} | {s.top[1]} | {ghz(s.lowest_gap_free[0])} | {s.lowest_gap_free[1]} | "
                f"{len(s.gaps)} | " + (mhz(widest) if widest is not None else "--")
                + f" | {'yes' if s.contains_nominal else 'no'} | {'yes' if s.reaches_stretch else 'no'}")
        counted = s.counted
        if counted is None:
            counted_cells = f"{s.unrated} | -- | --"
        elif counted.top is None:
            counted_cells = f"{s.unrated} | none | --"
        else:
            counted_cells = (f"{s.unrated} | {ghz(counted.lowest_gap_free[0])} | "
                             f"{counted.lowest_gap_free[1]}")
        lines.append(f"| {mos} | {res} | {minus(f'{temp:g}')} | {supply:.2f} | {top_cells} | {counted_cells} |")
    return "\n".join(lines)


def summary_lines(summary: CornerSummary) -> list[str]:
    stress = [unrated_line(summary)] if summary.unrated else []
    return stress + continuity_lines(summary)


def continuity_lines(summary: CornerSummary, digits: int = 4) -> list[str]:
    """The rated lock spans and gaps, with finer precision in step comparisons."""
    if summary.top is None:
        return ["No code has a lock range at this corner: none oscillates inside the ratings with "
                "a slope of a determined sign on more than one point."]
    out = [
        f"- Top frequency on a lock range: **{ghz(summary.top[0], digits)} GHz**, "
        f"at load code {summary.top[1]}.",
        f"- Lowest frequency reached without a gap from the top: "
        f"**{ghz(summary.lowest_gap_free[0], digits)} GHz**, at load code {summary.lowest_gap_free[1]}.",
    ]
    if summary.gaps:
        out.append(f"- Gaps: {len(summary.gaps)}.")
        for gap in summary.gaps:
            out.append(f"  - From {ghz(gap['lo'], digits)} GHz (code {', '.join(map(str, gap['below_codes']))}) "
                       f"up to {ghz(gap['hi'], digits)} GHz (code {', '.join(map(str, gap['above_codes']))}): "
                       f"{mhz(gap['width'])} MHz that no code reaches on a lock range.")
    else:
        out.append("- Gaps: none. Every frequency from the top down to the lowest above lies on some "
                   "code's lock range.")
    out.append(f"- Contains 2.578125 GHz: {'yes' if summary.contains_nominal else 'no'}; reaches down "
               f"to 1.25 GHz: {'yes' if summary.reaches_stretch else 'no'}.")
    return out


def unrated_line(summary: CornerSummary) -> str:
    """The oscillating points outside the PDK ratings: how many, the worst
    excursion of each check, and what counting them would give."""
    points = summary.unrated
    worst = ", ".join(f"{check} {_excursion(check, value)}" for check, value in sorted(summary.worst.items()))
    many = points != 1
    text = (f"- {points} point{'s are' if many else ' is'} outside the PDK ratings and "
            f"{'are' if many else 'is'} left out of every lock range; the worst excursions: {worst}.")
    counted = summary.counted
    if counted is not None and counted.top is not None:
        gaps = f"{len(counted.gaps)} gap{'s' if len(counted.gaps) != 1 else ''}"
        text += (f" Those points counted, the top is {ghz(counted.top[0])} GHz and the lowest frequency "
                 f"reached without a gap {ghz(counted.lowest_gap_free[0])} GHz, with {gaps}.")
    return text


def counting_rule_note(record: dict) -> str:
    """Use the record's criterion and preserve the note in the historical reports."""
    criterion = late_cycle_criterion(record["path"].read_text())
    if criterion:
        return f"Recorded criterion: {criterion}. The phase-independent floor covers both crossing counts."
    return HISTORICAL_COUNTING_RULE_NOTE


def render(summary: CornerSummary, record: dict | None = None, name: str | None = None) -> str:
    """One corner's document: what it was read from, what it adds up to, and
    every code's lock ranges. ``name`` is the
    corner's artifact id."""
    historical = record is not None and record["id"] in RAW_LOG_RECORDS
    mos, res, temp, supply = summary.corner
    suffix = "" if res == "typical" else f"_{res}"
    lines = [f"# {name or mos + suffix + f'_{temp:g}c_{supply:.2f}v'}", ""]
    if record is not None:
        lines.append(
            f"A reading of record `{record['id']}` of `{BENCH}`: {mos} transistors, {res} resistors, "
            f"{temp:g} C, {supply:.2f} V, the exported schematic netlist in ngspice, at schematic "
            f"level with no layout parasitics. The floor of its measurement window is "
            f"{mhz(measurement_floor(record))} MHz; a change between neighbouring grid points "
            f"smaller than {mhz(STEP_LIMIT_HZ)} MHz has no sign (DR-004)."
        )
        lines.append("")
        if not historical:  # Preserve the published historical readings.
            lines += [counting_rule_note(record), ""]
        if name and record["id"] in REVISED_LOCK_RANGES:
            original = f"{record['id']}__{name}.md"
            lines += [f"This reading merges each rated lock range separately. "
                      f"[Source record](../records/{record['id']}.md) · [Original tuning report]({original}).", ""]
    lines += summary_lines(summary)
    adjacent = record is None or record["id"] not in LEGACY_CODE_TABLE_RECORDS
    caption = ("Each row compares a code with its numerical neighbour. Pair gaps can be covered by "
               "other codes." if adjacent else "One row per code:")
    lines += ["", caption, "", code_table(summary, historical=historical, adjacent=adjacent), "",
              "Every lock range:", "", corner_table(summary), ""]
    return "\n".join(lines)


def step_document(full: dict, half: dict) -> str:
    """The comparison of a validated pair, published alongside their readings."""
    full_reading = read_corner(full, require_frequencies=True)
    half_reading = read_corner(half, require_frequencies=True)
    compared = compare_step(full_reading, half_reading)
    lines = [f"# Time-step check for {corner_id(full['points'][0])}", "",
             f"Full step: [`{full['id']}`](../records/{full['id']}.md) ({ps(stated_step(full))} ps).",
             f"Half step: [`{half['id']}`](../records/{half['id']}.md) ({ps(stated_step(half))} ps).", "",
             counting_rule_note(full), "",
             "Frequency differences use the retained ngspice measurements before rounding.", "",
             *step_lines(compared), "",
             "## Full-step tuning continuity", "", *continuity_lines(summarise(full_reading), digits=6), "",
             "## Half-step tuning continuity", "", *continuity_lines(summarise(half_reading), digits=6), "",
             "## Per-code comparison", "", step_table(compared), ""]
    return "\n".join(lines)


def ps(seconds_value: float) -> str:
    return f"{seconds_value * 1e12:.6g}"


def corner_documents(record: dict) -> list[tuple[str, str, CornerSummary]]:
    """Return each corner's artifact ID, Markdown and summary in record order."""
    by_corner: dict[str, list[dict]] = {}
    for point in record["points"]:
        by_corner.setdefault(corner_id(point), []).append(point)
    documents = []
    for name, rows in by_corner.items():
        summary = summarise(read_corner(dict(record, points=rows)))
        documents.append((name, render(summary, record, name), summary))
    return documents


def corner_filename(record_id: str, corner: str) -> str:
    suffix = "__lock-ranges" if record_id in REVISED_LOCK_RANGES else ""
    return f"{record_id}__{corner}{suffix}.md"


def load_records(ids: list[str]) -> list[dict]:
    """The records named, or every finished record of the bench."""
    folder = SIM_DIR / BENCH / "records"
    if ids:
        return [parse_record(folder / f"{record_id}.md") for record_id in ids]
    found = []
    for path in sorted(folder.glob("*.md")):
        try:
            found.append(parse_record(path))
        except RecordError:
            continue
    return found


def publish(path: Path, text: str) -> None:
    """Publish a complete reading once, including when two writers overlap."""
    if path.exists():
        return
    with TemporaryDirectory(dir=path.parent) as scratch:
        draft = Path(scratch) / path.name
        draft.write_text(text)
        try:
            path.hardlink_to(draft)
        except FileExistsError:
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--record", action="append", default=[], metavar="ID",
                        help="a record id of the bench; repeatable (default: every finished record)")
    parser.add_argument("--write", action="store_true",
                        help="add corner readings and matched time-step comparisons under tuning/")
    args = parser.parse_args(argv)
    try:
        base, checks = split_records(load_records(args.record))
    except (RecordError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    folder = SIM_DIR / BENCH / "tuning"
    summaries = []
    if args.write:
        folder.mkdir(exist_ok=True)
    refused = False
    for record in base:
        # A published reading is permanent, so only a finished corner earns one.
        publishable = args.write and complete(record)
        if args.write and not publishable:
            refused = True
            print(f"not publishing {record['id']}: the record or its evidence is incomplete",
                  file=sys.stderr)
        documents = []
        for name, text, summary in corner_documents(record):
            documents.append((corner_filename(record["id"], name), text))
            summaries.append(summary)
        half = checks.get(record["id"])
        if half is not None:
            documents.append((f"{record['id']}__vs__{half['id']}.md", step_document(record, half)))
        for filename, text in documents:
            print(text)
            if publishable:
                publish(folder / filename, text)
    if summaries:
        print("Corner summaries by full-step record")
        print()
        print(summary_table(summaries))
        print()
    # Scanning every record passes over unfinished ones; naming one is an error.
    return 1 if refused and args.record else 0


if __name__ == "__main__":
    raise SystemExit(main())
