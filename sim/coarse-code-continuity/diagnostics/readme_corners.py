#!/usr/bin/env python3
"""The per-corner sections, the one-line table and the coverage table of the
coarse-code bench's README, printed from its records (issue #7).

    python3 sim/coarse-code-continuity/diagnostics/readme_corners.py \\
        [--record <id> ...] [--table] [--coverage] [--no-bench]

For every record named -- by default every finished record of the bench at
the manifest's own maximum time step -- this prints the section the bench's
README gives a corner: its heading, the line that names the record, the
summary bullets of ``tuning_continuity.py``, a paragraph that states the
corner's facts, and the code table with shared frequencies and gaps for
each pair of numerically adjacent codes. With
``--table`` it prints the earliest complete full-step record per corner by
default, or the full-step records explicitly named. With ``--coverage``
it prints the matrix's coverage table: one line
per transistor x resistor bundle, one column per temperature and supply, each
cell a link to the earliest completed record of that PVT combination, and
under it how many of the 135 corners are recorded, the later records that
duplicate a corner held, and the matched half-step checks. Only full-step records count.

Every sentence of the paragraph is assembled from what ``tuning_continuity.py``
reads off the record, so a corner's section can go into the README as
printed. The top-frequency bench's reading of the corner
(``max-frequency-pfet-fingers``) is named beside this bench's top;
``--no-bench`` leaves it out.

The paragraph's minima and maxima clauses place each code's sign change as
the section's own code table does, both through ``CodeResult.extremum``: its
deepest minimum and its highest maximum, including a maximum one grid point
above the code's onset. The maxima sentences written by hand for the first
six corners leave such a maximum out, so at a corner that has one the
printed range can start lower than the committed one.

It writes nothing: the README states which records it reads, and
``tuning_continuity.py --write`` puts each corner's full reading under
``tuning/``.
"""

from __future__ import annotations

import argparse
import functools
import importlib.util
import re
import sys
from math import isclose
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
BENCH = "coarse-code-continuity"
#: The record reader of the top-frequency diagnostic: the top of every corner
#: of the fingered netlist, which the README names beside this bench's.
_TOP_FREQUENCY = SIM_DIR / "max-frequency-pfet-fingers/diagnostics/top_frequency.py"
#: The PDK rating a drain-bulk voltage is checked against, and the supply it
#: equals at the bench's highest supply.
RATING_V = 3.63
#: How the README's headings name a resistor corner (the summary says ``max``
#: and ``min``).
_RESISTORS = {"max": "high", "min": "low"}


@functools.lru_cache(maxsize=None)
def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module   # its dataclasses look themselves up here
    spec.loader.exec_module(module)
    return module


@functools.lru_cache(maxsize=None)
def tuning():
    return _load("tuning_continuity", Path(__file__).with_name("tuning_continuity.py"))


def ua(current: float) -> str:
    """A current in microamps to three significant digits, as the README
    spells one (``20.2 µA``, ``57 µA``, ``724 µA``, ``2048 µA``)."""
    return micro(current) + " µA"


def micro(current: float) -> str:
    """The number of :func:`ua`, without its unit."""
    text = f"{current * 1e6:.3g}"
    return f"{current * 1e6:.0f}" if "e" in text else text


def codes_text(codes: list[int]) -> str:
    """``code 30``, ``codes 1 and 2``, ``codes 10, 11, 16 and 17``, ``codes 0
    to 4 and 8``: a run of three or more consecutive codes as ``from to``."""
    runs: list[list[int]] = []
    for code in sorted(set(codes)):
        if runs and code == runs[-1][-1] + 1:
            runs[-1].append(code)
        else:
            runs.append([code])
    tokens = [f"{run[0]} to {run[-1]}" if len(run) >= 3 else str(code)
              for run in runs for code in ([run[0]] if len(run) >= 3 else run)]
    joined = ", ".join(tokens[:-1]) + (" and " if len(tokens) > 1 else "") + tokens[-1]
    return f"code {joined}" if len(set(codes)) == 1 else f"codes {joined}"


def _plural(kind: str) -> str:
    return {"minimum": "minima", "maximum": "maxima"}[kind]


def _have(codes: list[int], negative: bool = False) -> str:
    """A sentence subject with its verb, agreeing in number: ``codes 0 to 2
    have``; with ``negative``, ``code 3 does not have``."""
    verb = "does not have" if negative and len(codes) == 1 else "do not have" if negative \
        else "has" if len(codes) == 1 else "have"
    return f"{codes_text(codes)} {verb}"


def _at(result, frequency: float):
    """The lock-range sample at the reported edge, including on a split code."""
    return next(sample for lock in result.ranges for sample in lock.samples if sample.freq == frequency)


def _extrema(codes: dict, kind: str) -> list[tuple[float, int]]:
    """``(tail current, code)`` of each code's deepest minimum or highest
    maximum, as ``tuning_continuity.code_table`` places it."""
    found = []
    for code, result in sorted(codes.items()):
        sample = result.extremum(kind)
        if sample is not None:
            found.append((sample.current, code))
    return found


def _lie(extrema: list[tuple[float, int]]) -> str:
    low = min(current for current, _ in extrema)
    high = max(current for current, _ in extrema)
    if isclose(low, high, rel_tol=1e-9):
        return f"lie at {ua(low)} ({codes_text([code for _, code in extrema])})"
    def at(value: float) -> str:
        return codes_text([code for current, code in extrema if isclose(current, value, rel_tol=1e-9)])

    return f"lie between {ua(low)} ({at(low)}) and {ua(high)} ({at(high)})"


def _excursions(worst: dict[str, float]) -> list[str]:
    """What the points outside the ratings did, by device role: the loop-tail
    and take-off-tail junctions forward-biased (``xm5``, ``xm8``), the
    take-off pair's drains -- the ``clk`` outputs -- over the rating (``xm6``,
    ``xm7``); any other check by name, both stages' taken together at the
    larger value."""
    clauses = []
    for number, role in ((5, "tail devices"), (8, "take-off tail devices")):
        values = [value for check, value in worst.items() if check.endswith(f"xm{number}_vdb_fwd")]
        if values:
            clauses.append(f"the {role}' junctions are forward-biased by up to "
                           f"{tuning().volts(max(values))}")
    takeoff = [value for check, value in worst.items() if check.endswith("_vdb") and re.search(r"_xm[67]_vdb$", check)]
    if takeoff:
        peak = max(takeoff)
        above = (f", {tuning().volts(peak - RATING_V)} above the {RATING_V} V supply"
                 if peak > RATING_V else "")
        drains = [value for check, value in worst.items()
                  if check.endswith("_vds") and re.search(r"_xm[67]_vds$", check)]
        their = (f", and their |Vds| reaches {tuning().volts(max(drains))}" if drains else "")
        clauses.append(f"the take-off pair's drains, the `clk` outputs, reach {tuning().volts(peak)}{above}{their}")
    rest: dict[str, float] = {}
    for check, value in worst.items():
        if re.search(r"_xm[58]_vdb_fwd$", check) or re.search(r"_xm[67]_vd[bs]$", check):
            continue
        key = re.sub(r"^x[12]_", "", check)
        rest[key] = max(rest.get(key, float("-inf")), value)
    if rest:
        clauses.append("the worst excursions: " + ", ".join(f"{key} {tuning().volts(value)}"
                                                           for key, value in sorted(rest.items())))
    return clauses


def _unrated(summary) -> str:
    points = summary.unrated
    if not points:
        return "No oscillating point is outside the ratings."
    many = points != 1
    where = sorted(code for code, result in summary.codes.items() if result.outside_ratings)
    currents = sorted(sample.current for result in summary.codes.values()
                      for sample in result.outside_ratings)
    at = (f"at {ua(currents[0])}" if len(currents) == 1 or isclose(currents[0], currents[-1], rel_tol=1e-9)
          else f"from {micro(currents[0])} to {ua(currents[-1])}")
    text = (f"The {points} point{'s' if many else ''} outside the ratings {'are' if many else 'is'} "
            f"{codes_text(where)}, {at}, where " + "; ".join(_excursions(summary.worst)))
    counted = summary.counted
    them = "them" if many else "it"
    if counted is None or counted.top is None:
        return text + "."
    same = (counted.top[1] == summary.top[1] and counted.lowest_gap_free[1] == summary.lowest_gap_free[1]
            and isclose(counted.top[0], summary.top[0], rel_tol=1e-9)
            and isclose(counted.lowest_gap_free[0], summary.lowest_gap_free[0], rel_tol=1e-9)
            and [(g["lo"], g["hi"]) for g in counted.gaps] == [(g["lo"], g["hi"]) for g in summary.gaps])
    if same:
        return text + f"; counting {them} changes nothing."
    lowest = _at(counted.codes[counted.lowest_gap_free[1]], counted.lowest_gap_free[0])
    text += (f"; counting {them}, the lowest frequency reached without a gap from the top is "
             f"{tuning().ghz(counted.lowest_gap_free[0])} GHz, at code {counted.lowest_gap_free[1]} "
             f"and {ua(lowest.current)}")
    if not counted.gaps:
        text += ", and the spans meet all the way down with no gap"
    return text + "."


def facts(summary, top: dict | None = None) -> str:
    """One paragraph of the corner's facts, every number read off the record
    by ``tuning_continuity.py``: which codes have a lock range, the top and
    where it sits, where the codes' minima and maxima lie, how far the spans
    run without a gap, and the points outside the ratings. ``top`` is the
    top-frequency bench's reading of the corner (``freq`` in Hz, ``set`` the
    tail current set there, in A), named beside this bench's top."""
    diag = tuning()
    codes = summary.codes
    if summary.top is None:
        return "No code has a lock range at this corner."
    with_range = sorted(code for code, result in codes.items() if result.ranges)
    without = sorted(code for code in codes if code not in with_range)
    out = []
    if without:
        out.append(f"{_have(with_range).capitalize()} a lock range; {_have(without, negative=True)} one.")
    else:
        out.append(f"{_have(with_range).capitalize()} a lock range.")
    passing = sum(len(result.oscillating) for result in codes.values())
    subject = "point passes" if passing == 1 else "points pass"
    out.append(f"{passing} {subject} the provisional crossing and amplitude rule.")
    code = summary.top[1]
    peak = _at(codes[code], summary.top[0])
    rising = (f", the grid's last current, where the frequency had not stopped rising"
              if peak is codes[code].samples[-1] else "")
    bench = (f" (the top-frequency bench: {diag.ghz(top['freq'])} GHz at {ua(top['set'])})"
             if top and top.get("freq") else "")
    out.append(f"The top is {diag.ghz(summary.top[0])} GHz at code {code} and {ua(peak.current)}"
               f"{rising}{bench}.")
    minima, maxima = _extrema(codes, "minimum"), _extrema(codes, "maximum")
    if minima and maxima:
        out.append(f"The {_plural('minimum')} {_lie(minima)}, the {_plural('maximum')} {_lie(maxima)}.")
    elif minima or maxima:
        kind, found, other = ("minimum", minima, "maximum") if minima else ("maximum", maxima, "minimum")
        out.append(f"No code has a {other} inside the grid; the {_plural(kind)} {_lie(found)}.")
    else:
        out.append("No code has a minimum or a maximum inside the grid.")
    for kind, found in (("minimum", minima), ("maximum", maxima)):
        lacking = [code for code in with_range
                   if not any(change.kind == kind for change in codes[code].changes)]
        if found and lacking:
            out.append(f"{_have(lacking).capitalize()} no {kind} inside the grid.")
    lowest = summary.lowest_gap_free
    if summary.gaps:
        times = {1: "once", 2: "twice"}.get(len(summary.gaps), f"{len(summary.gaps)} times")
        out.append(f"The spans break {times}, so the lowest frequency reached without a gap from the top is "
                   f"{diag.ghz(lowest[0])} GHz, at code {lowest[1]} and "
                   f"{ua(_at(codes[lowest[1]], lowest[0]).current)};")
    else:
        out.append(f"There is no gap: the codes' spans meet down to {diag.ghz(lowest[0])} GHz, at code "
                   f"{lowest[1]} and {ua(_at(codes[lowest[1]], lowest[0]).current)};")
    stretch = ("the stretch's 1.25 GHz is inside the interval" if summary.reaches_stretch
               else "the stretch's 1.25 GHz is not reached")
    if summary.contains_nominal:
        nominal = "the nominal 2.578125 GHz is inside the interval"
    elif summary.top[0] < diag.NOMINAL_HZ:
        nominal = (f"the nominal 2.578125 GHz is not inside the interval, the top being "
                   f"{(diag.NOMINAL_HZ - summary.top[0]) / diag.NOMINAL_HZ * 100:.2f} % under it")
    else:
        nominal = (f"the nominal 2.578125 GHz is not inside the interval, the lowest frequency reached "
                   f"being {(lowest[0] / diag.NOMINAL_HZ - 1) * 100:.2f} % above it")
    out.append(f"{stretch}, and {nominal}.")
    out.append(_unrated(summary))
    return " ".join(out)


def section(record: dict, top: dict | None = None) -> str:
    """The README's section for one finished record of the bench: heading,
    record line, summary bullets, the paragraph of facts, the code table."""
    diag = tuning()
    summary = diag.summarise(diag.read_corner(record))
    mos, res, temp, supply = summary.corner
    bullets = [line for line in diag.summary_lines(summary)
               if not (summary.unrated and line == diag.unrated_line(summary))]
    wall = re.match(r"([-+0-9.e]+)", record.get("wall") or "")
    seconds = f"{float(wall.group(1)):.0f}" if wall else "--"
    return "\n".join([
        f"### {mos} transistors, {_RESISTORS.get(res, res)} resistors, {diag.minus(f'{temp:g}')} °C, "
        f"{supply:.2f} V", "",
        f"Record [`{record['id']}`](records/{record['id']}.md), {len(record['points'])} points, "
        f"{seconds} s on the fleet.", "",
        *bullets, "",
        facts(summary, top), "",
        diag.code_table(summary), "",
    ])


def table(records: list[dict]) -> str:
    """The README's one-line-per-corner table over the records named."""
    diag = tuning()
    return diag.summary_table([diag.summarise(diag.read_corner(record)) for record in records])


def _pair(codes: dict, low: int) -> str:
    """How codes ``low`` and ``low + 1`` meet: whether they share a frequency
    on their lock ranges, and the open intervals between their spans, read
    from the same unrounded bounds as the code table's pair columns."""
    first, second = codes.get(low), codes.get(low + 1)
    if first is None or second is None:
        return "--"
    diag = tuning()
    pair = diag.adjacent_code_pair(first, second)
    if pair.no_range:
        return pair.no_range_text
    text = "share" if pair.overlaps else "do not share"
    if pair.gaps:
        text += "; miss by " + ", ".join(diag.mhz(hi - lo) + " MHz" for lo, hi in pair.gaps)
    return text


def _reaches_above(codes: dict, high: int, low: int) -> str:
    """``yes`` where code ``high``'s span tops out above code ``low``'s."""
    tops = [max((lock.f_hi for lock in codes[code].ranges), default=None) if code in codes else None
            for code in (high, low)]
    return "--" if None in tops else "yes" if tops[0] > tops[1] else "no"


def falling_above(codes: dict) -> dict[int, float]:
    """``{code: Hz}`` for each code whose rated lock ranges below its deepest
    minimum in tail current reach higher than every rated lock range above
    it: by how much, the part of the code's span only the falling stretch
    gives."""
    found = {}
    for code, result in sorted(codes.items()):
        dip = result.extremum("minimum")
        if dip is None:
            continue
        below = [lock.f_hi for lock in result.ranges if lock.i_hi <= dip.current * (1 + 1e-9)]
        above = [lock.f_hi for lock in result.ranges if lock.i_lo >= dip.current * (1 - 1e-9)]
        if below and above and max(below) > max(above):
            found[code] = max(below) - max(above)
    return found


def first_pass_table(summaries: list) -> str:
    """The tail current (µA) of code 0's first pass of the provisional rule at
    every covered corner, laid out as the coverage table is."""
    reader = _load("top_frequency", _TOP_FREQUENCY)
    diag = tuning()
    cells = {}
    for summary in summaries:
        code0 = summary.codes.get(0)
        if code0 is not None and code0.oscillating:
            cells[summary.corner] = ua(code0.oscillating[0].current).removesuffix(" µA")
    columns = [(temp, supply) for temp in reader.TEMPS for supply in reader.SUPPLIES]
    lines = ["| Transistor | Resistor | " + " | ".join(
        f"{diag.minus(f'{temp:g}')} °C, {supply:.2f} V" for temp, supply in columns) + " |",
        "|" + "---|" * (2 + len(columns))]
    for mos in reader.CORNER_ORDER:
        for res in reader.RES_ORDER:
            lines.append(f"| {mos} | {res} | " + " | ".join(
                cells.get((mos, res, float(temp), float(supply)), "--") for temp, supply in columns) + " |")
    return "\n".join(lines)


def _worst(summary, pattern: str, form) -> str:
    """The largest value the points outside the ratings reached on the checks
    whose names match ``pattern``, in ``form``; ``--`` where there is none."""
    values = [value for check, value in summary.worst.items() if re.search(pattern, check)]
    return form(max(values)) if values else "--"


def facts_table(summaries: list) -> str:
    """One row per covered corner with the facts the README's summary
    sentences state across corners: the tail current of code 0's first pass of
    the provisional rule and that of its deepest minimum, the codes whose first
    pass is below the sweep's sixth current (a first pass can be a decaying
    transient, not a sustained oscillation), how codes 29 and 30 meet, whether each of codes
    8, 16 and 24 reaches above codes 7, 15 and 23, and how far the oscillating
    points outside the ratings went."""
    diag = tuning()
    below = diag.amps(diag.manifest_sweep()["tail_current"][5])
    lines = [
        "| Transistor | Resistor | Temp (C) | Supply (V) | Code 0's first rule pass | Code 0's minimum at | "
        "Codes with a first rule pass below " + diag.ua(below) + " µA | Codes 29 and 30 | "
        "Codes 8, 16 and 24 over 7, 15 and 23 | "
        "Take-off pair's drains | Tail junction forward-biased by | "
        "Falling stretch reaching above the rest |",
        "|" + "---|" * 12,
    ]
    for summary in summaries:
        mos, res, temp, supply = summary.corner
        codes = summary.codes
        code0 = codes.get(0)
        onset = ua(code0.oscillating[0].current) if code0 is not None and code0.oscillating else "--"
        dip = code0.extremum("minimum") if code0 is not None else None
        minimum = ua(dip.current) if dip is not None else "--"
        early = sorted(code for code, result in codes.items()
                       if result.oscillating and result.oscillating[0].current < below)
        falling = falling_above(codes)
        lines.append("| " + " | ".join([
            mos, res, diag.minus(f"{temp:g}"), f"{supply:.2f}", onset,
            minimum, codes_text(early) if early else "none", _pair(codes, 29),
            ", ".join(_reaches_above(codes, high, low) for high, low in ((8, 7), (16, 15), (24, 23))),
            _worst(summary, r"_xm[67]_vdb$", diag.volts), _worst(summary, r"_xm5_vdb_fwd$", diag.volts),
            f"{codes_text(list(falling))}, up to {diag.mhz(max(falling.values()))} MHz" if falling else "none",
        ]) + " |")
    return "\n".join(lines)


def link(record: dict) -> str:
    return f"[`{record['id']}`](records/{record['id']}.md)"


def completed_corners(complete: list[dict]) -> tuple[dict[tuple, dict], list[dict]]:
    """Select the earliest record per corner from the complete full-step
    records in record-id order; a later record of a corner held is a
    duplicate. The records arrive validated, each once."""
    diag = tuning()
    held = {}
    duplicates = []
    for record in complete:
        corner = diag.corner_of(record["points"][0])
        if corner in held:
            duplicates.append(record)
        else:
            held[corner] = record
    return held, duplicates


def complete_records(records: list[dict]) -> tuple[list[dict], dict[str, dict]]:
    """The complete full-step records among ``records``, in record-id order
    and each validated once, and the half-step checks matched over that list.
    A complete record is offered to the matcher before any corner selects
    it, since a later record of a corner already held may carry the matching
    frozen setup."""
    diag = tuning()
    base, halves = diag.partition_steps(records)
    complete = [record for record in base if diag.complete(record)]
    return complete, diag.match_steps(complete, halves)


def coverage(records: list[dict], checks: dict[str, dict] | None = None) -> str:
    """The README's coverage table over the records named, with the lines
    that follow it.

    One line per transistor x resistor bundle and one column per temperature
    and supply of the matrix, every cell of the 135: a link to the earliest
    completed record of that PVT combination at the manifest's own maximum
    time step, or ``--``. A record is completed by ``tuning_continuity.complete``,
    once per record; a later completed record of a corner already held is a
    duplicate and adds nothing, and is named under the table. A complete,
    comparable half-step record and its full-step baseline are named below
    the table."""
    reader = _load("top_frequency", _TOP_FREQUENCY)
    diag = tuning()
    # Callers may supply the full-step and alternate-step records separately.
    # Apply the same eligibility rules even when an index was supplied.
    if checks:
        records = [*records, *checks.values()]
    complete, checks = complete_records(records)
    held, duplicates = completed_corners(complete)
    columns = [(temp, supply) for temp in reader.TEMPS for supply in reader.SUPPLIES]
    lines = [
        "| Transistor | Resistor | " + " | ".join(
            f"{diag.minus(f'{temp:g}')} °C, {supply:.2f} V" for temp, supply in columns) + " |",
        "|" + "---|" * (2 + len(columns)),
    ]
    for mos in reader.CORNER_ORDER:
        for res in reader.RES_ORDER:
            cells = []
            for temp, supply in columns:
                record = held.get((mos, res, float(temp), float(supply)))
                cells.append("--" if record is None else link(record))
            lines.append(f"| {mos} | {res} | " + " | ".join(cells) + " |")
    total = len(reader.CORNER_ORDER) * len(reader.RES_ORDER) * len(columns)
    lines += ["", f"**{len(held)} of {total} corners recorded**, each by the earliest completed "
              "record of its PVT combination at the manifest's maximum time step."]
    if duplicates:
        lines.append("Later completed records of corners already held are duplicates and are not "
                     "counted: " + ", ".join(link(record) for record in duplicates) + ".")
    for full_id, record in checks.items():
        mos, res, temp, supply = diag.corner_of(record["points"][0])
        lines.append(f"Time-step check, not counted: {link(record)}, at a maximum time step of "
                     f"{diag.ps(diag.stated_step(record))} ps: {mos} transistors, "
                     f"{_RESISTORS.get(res, res)} resistors, {diag.minus(f'{temp:g}')} °C, "
                     f"{supply:.2f} V. [Comparison with `{full_id}`](tuning/{full_id}__vs__{record['id']}.md).")
    return "\n".join(lines)


def top_bench() -> dict:
    """``{(transistor, resistor, temperature, supply): {freq, set}}``: the
    top-frequency bench's reading of every corner it holds; ``{}`` when that
    bench has no finished full-matrix record."""
    try:
        reader = _load("top_frequency", _TOP_FREQUENCY)
        return {(row["mos"], row["res"], row["temp"], row["supply"]): row
                for row in reader.top_frequency(reader.newest_full_record("max-frequency-pfet-fingers"))}
    except (ValueError, OSError):   # RecordError: no finished full-matrix record to read
        return {}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--record", action="append", default=[], metavar="ID",
                        help="a record id of the bench; repeatable (default: every finished record)")
    parser.add_argument("--table", action="store_true",
                        help="print the result table (default: earliest complete full step per corner)")
    parser.add_argument("--coverage", action="store_true",
                        help="print the matrix's coverage table instead: a cell per PVT "
                             "combination, linking its earliest completed record")
    parser.add_argument("--facts", action="store_true",
                        help="print the cross-corner facts table instead: one row per covered "
                             "corner with what the README's summary sentences state across corners")
    parser.add_argument("--first-pass", action="store_true",
                        help="print the grid of code 0's first rule pass over the covered corners instead")
    parser.add_argument("--no-bench", action="store_true",
                        help="do not name the top-frequency bench's reading beside this bench's top")
    args = parser.parse_args(argv)
    diag = tuning()
    try:
        records = diag.load_records(args.record)
        if args.coverage:
            print(coverage(records))
            return 0
        if (args.table or args.facts or args.first_pass) and not args.record:
            base, _ = complete_records(records)
        else:
            base, _ = diag.split_records(records)
    except (diag.RecordError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.table or args.facts or args.first_pass:
        if not args.record:
            held, _ = completed_corners(base)
            base = list(held.values())
        summaries = [diag.summarise(diag.read_corner(record)) for record in base]
        form = facts_table if args.facts else first_pass_table if args.first_pass else diag.summary_table
        print(form(summaries))
        return 0
    tops = {} if args.no_bench else top_bench()
    for record in base:
        corner = diag.corner_of(record["points"][0])
        print(section(record, tops.get(corner)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
