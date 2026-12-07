#!/usr/bin/env python3
"""Lock range, sign change, gap and the lowest frequency reached without a
gap, read off the records of the coarse-code bench (issue #7).

    python3 sim/coarse-code-continuity/diagnostics/tuning_continuity.py \\
        [--record <id> ...] [--write]

With no ``--record``, every finished record under the bench's ``records/``
is read. The script prints one document per corner -- and, with ``--write``,
puts each under ``tuning/<record>__<corner>.md`` -- then one line per corner.
It writes no record and changes nothing: the tables are a reading of the
records they name, and the README states which records.

How a corner is read (DR-005 and DR-006):

- A point is a sample of its load code. It counts toward a lock range only
  when the oscillation is sustained there and every device is inside its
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
import re
import sys
from math import isclose
from dataclasses import dataclass, field
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
BENCH = "coarse-code-continuity"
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
#: A point with at least this differential amplitude in the window and no
#: frequency there is one the window cannot count, not a stopped oscillation:
#: ten times the sustained criterion's own floor.
ALIVE_V = 10e-3

_WINDOW_RE = re.compile(r"^- \*\*Measurement window\*\*: (.+?) to (.+?) after t = 0", re.MULTILINE)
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


def ghz(hz: float) -> str:
    return f"{hz / 1e9:.4f}"


def mhz(hz: float) -> str:
    return f"{hz / 1e6:.4f}"


def ua(current: float) -> str:
    return f"{current * 1e6:.6g}"


def mv(volts: float) -> str:
    return f"{volts * 1e3:.6g}"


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

    @property
    def interval(self) -> tuple[float, float] | None:
        """The code's frequency span: the union of its lock ranges' spans."""
        if not self.ranges:
            return None
        return (min(lock.f_lo for lock in self.ranges), max(lock.f_hi for lock in self.ranges))

    @property
    def oscillating(self) -> list[Sample]:
        return [sample for sample in self.samples if sample.sustained]


@dataclass
class CornerReading:
    """Every load code of one corner, as read from a record's rows."""

    corner: tuple[str, str, float, float]   # (transistor, resistor, temperature C, supply V)
    codes: dict[int, CodeResult]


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
    )


def measurement_floor(record: dict) -> float:
    """The slowest oscillation the record's window counts: its averaged
    cycles over the window's length, in Hz."""
    text = record["path"].read_text()
    window = _WINDOW_RE.search(text)
    cycles = _CYCLES_RE.search(text)
    if window is None or cycles is None:
        raise RecordError(f"{record['path']}: no measurement-window or averaged-cycles line")
    span = seconds(window.group(2)) - seconds(window.group(1))
    if span <= 0:
        raise RecordError(f"{record['path']}: the measurement window is empty")
    return int(cycles.group(1)) / span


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
              alive: float = ALIVE_V) -> CodeResult:
    """One load code from its samples in current order."""
    ranges: list[LockRange] = []
    changes: list[SignChange] = []
    notes: list[str] = []
    runs = _runs([(index, sample) for index, sample in enumerate(samples) if sample.valid])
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
    unmeasured = [sample for sample in samples if not sample.sustained and sample.amp >= alive]
    for sample in unmeasured:
        notes.append(f"no frequency in the window at {sample.label} (amplitude {mv(sample.amp)} mV: "
                     "slower than the window counts, or still starting)")
    if oscillating:
        for sample in samples[1:samples.index(oscillating[-1])]:
            if not sample.sustained and sample.amp < alive:
                notes.append(f"not sustained at {sample.label}, between sustained points")
    return CodeResult(code=code, samples=tuple(samples), ranges=ranges, changes=changes,
                      outside_ratings=outside, unmeasured=unmeasured, notes=notes)


def read_corner(record: dict) -> CornerReading:
    """One corner's rows, grouped by load code and read; a record of this
    bench holds one corner."""
    by_code: dict[int, list[Sample]] = {}
    for point in record["points"]:
        by_code.setdefault(int(point["load_code"]), []).append(sample_of(point))
    return CornerReading(
        corner=corner_of(record["points"][0]),
        codes={code: read_code(code, sorted(found, key=lambda sample: sample.current))
               for code, found in sorted(by_code.items())},
    )


def summarise(reading: CornerReading) -> CornerSummary:
    """A corner's codes together: the merged spans, the gaps between them,
    the top, and the lowest frequency reached from it without a gap."""
    spans = sorted((lo, hi, code) for code, result in reading.codes.items()
                   if (interval := result.interval) for lo, hi in (interval,))
    components: list[dict] = []
    for lo, hi, code in spans:
        if components and lo <= components[-1]["hi"]:
            component = components[-1]
            component["codes"].append(code)
            component["codes"].sort()
            if hi > component["hi"]:
                component["hi"], component["at_hi"] = hi, code
        else:
            components.append({"lo": lo, "hi": hi, "codes": [code], "at_lo": code, "at_hi": code})
    gaps = []
    for below, above in zip(components, components[1:]):
        gaps.append({
            "lo": below["hi"], "hi": above["lo"], "width": above["lo"] - below["hi"],
            "below_codes": sorted(code for _, hi, code in spans if isclose(hi, below["hi"], abs_tol=1.0)),
            "above_codes": sorted(code for lo, _, code in spans if isclose(lo, above["lo"], abs_tol=1.0)),
        })
    top = (components[-1]["hi"], components[-1]["at_hi"]) if components else None
    lowest = None
    if top is not None:
        component = next(c for c in components if c["lo"] <= top[0] <= c["hi"])
        lowest = (component["lo"], component["at_lo"])
    return CornerSummary(
        corner=reading.corner, codes=reading.codes, top=top, components=components, gaps=gaps,
        lowest_gap_free=lowest,
        contains_nominal=lowest is not None and lowest[0] <= NOMINAL_HZ <= top[0],
        reaches_stretch=lowest is not None and lowest[0] <= STRETCH_HZ,
    )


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


def summary_table(summaries: list[CornerSummary]) -> str:
    """One line per corner."""
    lines = [
        "| Transistor | Resistor | Temp (C) | Supply (V) | Top frequency (GHz) | Code | "
        "Lowest without a gap (GHz) | Code | Gaps | Widest gap (MHz) | Contains 2.578125 GHz | "
        "Reaches 1.25 GHz |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s in summaries:
        mos, res, temp, supply = s.corner
        if s.top is None:
            lines.append(f"| {mos} | {res} | {temp:g} | {supply:.2f} | none | -- | -- | -- | -- | -- "
                         "| no | no |")
            continue
        widest = max((gap["width"] for gap in s.gaps), default=None)
        lines.append(
            f"| {mos} | {res} | {temp:g} | {supply:.2f} | {ghz(s.top[0])} | {s.top[1]} | "
            f"{ghz(s.lowest_gap_free[0])} | {s.lowest_gap_free[1]} | {len(s.gaps)} | "
            + (mhz(widest) if widest is not None else "--")
            + f" | {'yes' if s.contains_nominal else 'no'} | {'yes' if s.reaches_stretch else 'no'} |")
    return "\n".join(lines)


def summary_lines(summary: CornerSummary) -> list[str]:
    if summary.top is None:
        return ["No code has a lock range at this corner: none oscillates inside the ratings with "
                "a slope of a determined sign on more than one point."]
    out = [
        f"- Top frequency on a lock range: **{ghz(summary.top[0])} GHz**, at load code {summary.top[1]}.",
        f"- Lowest frequency reached without a gap from the top: **{ghz(summary.lowest_gap_free[0])} GHz**, "
        f"at load code {summary.lowest_gap_free[1]}.",
    ]
    if summary.gaps:
        out.append(f"- Gaps: {len(summary.gaps)}.")
        for gap in summary.gaps:
            out.append(f"  - From {ghz(gap['lo'])} GHz (code {', '.join(map(str, gap['below_codes']))}) "
                       f"up to {ghz(gap['hi'])} GHz (code {', '.join(map(str, gap['above_codes']))}): "
                       f"{mhz(gap['width'])} MHz that no code reaches on a lock range.")
    else:
        out.append("- Gaps: none. Every frequency from the top down to the lowest above lies on some "
                   "code's lock range.")
    out.append(f"- Contains 2.578125 GHz: {'yes' if summary.contains_nominal else 'no'}; reaches down "
               f"to 1.25 GHz: {'yes' if summary.reaches_stretch else 'no'}.")
    return out


def render(reading: CornerReading, record: dict | None = None, name: str | None = None) -> str:
    """One corner's document: what it was read from, what it adds up to, and
    every code's lock ranges. ``name`` is the corner's artifact id."""
    summary = summarise(reading)
    mos, res, temp, supply = reading.corner
    res = "" if res == "typical" else f"_{res}"
    lines = [f"# {name or mos + res + f'_{temp:g}c_{supply:.2f}v'}", ""]
    if record is not None:
        lines.append(
            f"A reading of record `{record['id']}` of `{BENCH}`: {mos} transistors, {res} resistors, "
            f"{temp:g} C, {supply:.2f} V, the exported schematic netlist in ngspice, at schematic "
            f"level with no layout parasitics. The floor of its measurement window is "
            f"{mhz(measurement_floor(record))} MHz; a change between neighbouring grid points "
            f"smaller than {mhz(STEP_LIMIT_HZ)} MHz has no sign (DR-004)."
        )
        lines.append("")
    lines += summary_lines(summary)
    lines += ["", corner_table(summary), ""]
    return "\n".join(lines)


def corner_documents(record: dict) -> list[tuple[str, str]]:
    """``(corner id, markdown)`` for every corner the record holds rows of."""
    by_corner: dict[str, list[dict]] = {}
    for point in record["points"]:
        by_corner.setdefault(corner_id(point), []).append(point)
    return [(name, render(read_corner(dict(record, points=rows)), record, name))
            for name, rows in by_corner.items()]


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--record", action="append", default=[], metavar="ID",
                        help="a record id of the bench; repeatable (default: every finished record)")
    parser.add_argument("--write", action="store_true",
                        help="also write each corner's document to tuning/<record>__<corner>.md")
    args = parser.parse_args(argv)
    try:
        records = load_records(args.record)
    except RecordError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    folder = SIM_DIR / BENCH / "tuning"
    summaries = []
    for record in records:
        if record["status"] == "error":
            print(f"skipping record {record['id']}: its status is error", file=sys.stderr)
            continue
        for name, text in corner_documents(record):
            print(text)
            if args.write:
                folder.mkdir(exist_ok=True)
                (folder / f"{record['id']}__{name}.md").write_text(text)
            rows = [point for point in record["points"] if corner_id(point) == name]
            summaries.append(summarise(read_corner(dict(record, points=rows))))
    if summaries:
        print("One line per corner:")
        print()
        print(summary_table(summaries))
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
