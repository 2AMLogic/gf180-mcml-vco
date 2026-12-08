#!/usr/bin/env python3
"""Schematic against the joined layout, corner by corner (issue #43).

    python3 sim/max-frequency-joined/diagnostics/schematic_against_joined.py \
        [--joined <record> ...] [--schematic <record> ...] [--tables corners|change|stress|all]

Reads the finished records of the two maximum-frequency benches that share a
circuit -- ``max-frequency-supply-load``, the exported supply-load netlist at
schematic level, and ``max-frequency-joined``, the upstream layout with its
eight open loop nodes joined, as extracted with parasitics -- and prints:

- ``corners``: for every corner of the matrix, the top frequency of each bench
  over the same fifteen tail currents and the change from one to the other,
  with what the joined sweep found at the corner: the tail current set and the
  amplitude at the top, and the points that neither sustained the oscillation
  nor stayed inside the PDK ratings;
- ``change``: the smallest and the largest change over the corners that
  oscillate on both netlists, at every supply; and the worst corner of the
  joined netlist against the target of the spec's top-frequency row, 2.5794 GHz
  (DR-004 item 1), with its margin stated plain;
- ``stress``: on the joined records, the worst of every rating quantity over
  all points, where it occurred and against which rating, and how many points
  fail which check.

A corner's top is read as ``top_frequency.py`` reads it: the highest frequency
among the corner's points that sustain the oscillation and pass the device
stress checks. With no record named, the records each bench is read through
are the ones its README states (a bench's matrix is run as several records; a
time-step check repeats points and is not among them). A record named that did
not finish is refused rather than skipped.

It writes no record and changes nothing: the tables it prints are a reading
of the records it names, and the READMEs state which records.
"""

from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR / "max-frequency-pfet-fingers" / "diagnostics"))
sys.path.insert(0, str(SIM_DIR / "max-frequency-extracted" / "diagnostics"))

import top_frequency as tf  # noqa: E402
from schematic_against_extracted import failures, points_by_corner, split_check, stress_tables, summary  # noqa: E402

JOINED = "max-frequency-joined"
SCHEMATIC = "max-frequency-supply-load"
#: The records each bench is read through when none is named. The schematic
#: bench's four sweep records (its first record and its two time-step checks
#: repeat their points and would be refused as duplicates); the joined bench's
#: fifteen, one per transistor x resistor bundle.
SCHEMATIC_RECORDS = (
    "20261206-191854-c3731c8", "20261206-191856-c3731c8", "20261206-194013-ccb53ff", "20261206-194825-cc1270e",
)
JOINED_RECORDS: tuple[str, ...] = (
    "20261208-221432-2376173",
    "20261208-221440-2376173",
    "20261208-221436-2376173",
    "20261208-222221-2376173",
    "20261208-222148-2376173",
    "20261208-222930-2376173",
    "20261208-221444-2376173",
    "20261208-222225-2376173",
    "20261208-221428-2376173",
    "20261208-222954-2376173",
    "20261208-222934-2376173",
    "20261208-222214-2376173",
    "20261208-223933-2376173",
    "20261208-222210-2376173",
    "20261208-222950-2376173",
)


def finished_records(slug: str, record_ids: list[str]) -> dict:
    """A bench's finished records merged: by id when given, else every
    finished record under its ``records/`` directory."""
    paths = (
        [SIM_DIR / slug / "records" / f"{record_id}.md" for record_id in record_ids]
        if record_ids
        else sorted((SIM_DIR / slug / "records").glob("*.md"))
    )
    records = []
    for path in paths:
        try:
            records.append(tf.parse_record(path))
        except tf.RecordError:
            if record_ids:
                raise
            continue
    if not records:
        raise tf.RecordError(f"no finished record under {SIM_DIR / slug / 'records'}")
    return tf.merge_records(records)


def comparison_rows(schematic: dict, joined: dict) -> list[dict]:
    """One row per corner of the schematic record, in matrix order: the
    schematic top, the joined top, and the joined record's points."""
    tops = {(r["mos"], r["res"], float(r["temp"]), float(r["supply"])): r for r in tf.top_frequency(joined)}
    points = points_by_corner(joined)
    rows = []
    for row in tf.top_frequency(schematic):
        corner = (row["mos"], row["res"], float(row["temp"]), float(row["supply"]))
        rows.append({"corner": corner, "schematic": row, "joined": tops.get(corner),
                     "points": points.get(corner, [])})
    return rows


def change(row: dict) -> float | None:
    """The frequency change from the schematic to the joined netlist at a corner, in MHz."""
    if row["joined"] is None or row["schematic"]["freq"] is None or row["joined"]["freq"] is None:
        return None
    return (row["joined"]["freq"] - row["schematic"]["freq"]) / 1e6


def corner_note(points: list[dict]) -> str:
    """What a joined sweep found at a corner that its top does not say: the
    points that did not sustain the oscillation, and those outside the
    ratings. Empty when every point sustained and stayed inside them."""
    if not points:
        return "not in the joined record"
    notes = []
    silent = [p["tail_current"] for p in points if p["clk_sustained"] != "1"]
    if silent:
        notes.append(f"not sustained at {', '.join(silent)}")
    outside = [p for p in points if p["verdict"] != "PASS"]
    if outside:
        devices = sorted({split_check(name)[0] for p in outside for name, _, _ in failures(p)})
        checks = sorted({split_check(name)[1] for p in outside for name, _, _ in failures(p)})
        notes.append(f"{len(outside)} point(s) outside the ratings on {', '.join(devices)} "
                     f"({', '.join(checks)})")
    return "; ".join(notes)


def corners_table(rows: list[dict]) -> str:
    lines = [
        "| Transistor | Resistor | Temp (C) | Supply (V) | Schematic top (GHz) | Joined top (GHz) | Change (MHz) | Change | Joined: tail set at the top (uA) | Joined: amplitude at the top (V) | Joined: sustained of 15 | Note |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        mos, res, temp, supply = row["corner"]
        s, j, points = row["schematic"], row["joined"], row["points"]
        sustained = sum(1 for p in points if p["clk_sustained"] == "1")
        if s["freq"] is None:
            lines.append(f"| {mos} | {res} | {temp:g} | {supply:.2f} | none | -- | -- | -- | -- | -- | -- | the schematic corner has no valid point |")
            continue
        if j is None:
            lines.append(f"| {mos} | {res} | {temp:g} | {supply:.2f} | {tf.ghz(s['freq'])} | -- | -- | -- | -- | -- | -- | not in the joined record |")
            continue
        head = f"| {mos} | {res} | {temp:g} | {supply:.2f} | {tf.ghz(s['freq'])} | "
        if j["freq"] is None:
            lines.append(head + f"none | -- | -- | -- | -- | {sustained} | {corner_note(points)} |")
            continue
        moved = change(row)
        note = "; ".join(part for part in (corner_note(points), "the top at the top of the sweep" if j["at_top_of_sweep"] else "")
                         if part)
        lines.append(
            head + f"{tf.ghz(j['freq'])} | {moved:+.1f} | {100 * moved / (s['freq'] / 1e6):+.2f} % | "
            f"{tf.ua(j['set'])} | {j['amp']:.3f} | {sustained} | {note or 'inside the sweep'} |"
        )
    return "\n".join(lines)


def change_tables(rows: list[dict]) -> str:
    both = [row for row in rows if change(row) is not None]
    lines = ["### The frequency change from the schematic to the joined netlist", ""]
    if not both:
        lines.append("No corner oscillates on both netlists.")
        return "\n".join(lines)
    moved = [change(row) for row in both]
    relative = [100 * m / (row["schematic"]["freq"] / 1e6) for m, row in zip(moved, both, strict=True)]
    lines += [
        f"Over the {len(both)} corners of {len(rows)} that oscillate on both netlists, the joined netlist reads "
        f"{min(moved):+.1f} to {max(moved):+.1f} MHz against the schematic, a change of "
        f"{min(relative):+.2f} % to {max(relative):+.2f} %, median {statistics.median(relative):+.2f} %.",
        "",
        "| Supply (V) | Corners | Smallest change | Largest change | Median change |",
        "|---|---|---|---|---|",
    ]
    for supply in tf.SUPPLIES:
        here = [row for row in both if row["corner"][3] == supply]
        if not here:
            continue
        values = [100 * change(row) / (row["schematic"]["freq"] / 1e6) for row in here]
        lines.append(f"| {supply:.2f} | {len(here)} | {min(values):+.2f} % | {max(values):+.2f} % | "
                     f"{statistics.median(values):+.2f} % |")
    return "\n".join(lines)


def worst_table(joined: dict) -> str:
    rows = tf.top_frequency(joined)
    lines = ["### The worst corner of the joined netlist against the target", ""]
    valid_rows = [row for row in rows if row["freq"] is not None]
    if len(valid_rows) < len(rows):
        lines += [f"{len(valid_rows)} of {len(rows)} corners have a valid point on the joined netlist.", ""]
    for min_supply, label in ((0.0, "over every supply"), (tf.NOMINAL_SUPPLY_V, f"at {tf.NOMINAL_SUPPLY_V:g} V and above")):
        worst = tf.worst(valid_rows, min_supply)
        if worst is None:
            lines.append(f"No corner has a valid point {label}.")
            continue
        margin_hz = worst["freq"] - tf.TARGET_HZ
        lines += [
            f"Worst corner {label}: {worst['mos']} transistors, {worst['res']} resistors, {worst['temp']:g} C, "
            f"{worst['supply']:.2f} V: **{tf.ghz(worst['freq'])} GHz**, tail current set {tf.ua(worst['set'])}, "
            f"{tf.ua(worst['delivered'])} delivered to a stage, amplitude {worst['amp']:.3f} V.",
            "",
            (f"Against the target of {tf.ghz(tf.TARGET_HZ)} GHz the margin is **{margin_hz / 1e6:+.1f} MHz, "
             f"{100 * margin_hz / tf.TARGET_HZ:+.2f} %**: the corner "
             f"{'meets' if margin_hz >= 0 else 'does not meet'} the target."),
            "",
        ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--joined", action="append", default=[], metavar="RECORD",
                        help=f"a finished record of {JOINED} (repeatable; default: the fifteen its README states)")
    parser.add_argument("--schematic", action="append", default=[], metavar="RECORD",
                        help=f"a finished record of {SCHEMATIC} (repeatable; default: the four its README states)")
    parser.add_argument("--tables", default="all", choices=("all", "corners", "change", "stress"))
    args = parser.parse_args(argv)
    try:
        schematic = finished_records(SCHEMATIC, args.schematic or list(SCHEMATIC_RECORDS))
        joined = finished_records(JOINED, args.joined or list(JOINED_RECORDS))
    except tf.RecordError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    rows = comparison_rows(schematic, joined) if args.tables in ("all", "corners", "change") else []
    s, j = summary(schematic), summary(joined)
    print(f"schematic record(s) {schematic['id']}: {s['points']} points at {s['corners']} corners, "
          f"{s['sustained']} sustained, {s['outside_ratings']} outside the ratings")
    print(f"joined record(s) {joined['id']}: {j['points']} points at {j['corners']} corners, "
          f"{j['sustained']} sustained, {j['outside_ratings']} outside the ratings; largest differential "
          f"amplitude {j['largest_amplitude']:.3g} V at {j['at']}; largest tail current delivered to a "
          f"stage {j['largest_delivered']:.3g} A")
    held = [row for row in rows if row["joined"] is not None]
    print(f"corners of the schematic record: {len(rows)}; held by the joined record: {len(held)}; "
          f"with a valid joined point: {sum(1 for row in held if row['joined']['freq'] is not None)}")
    if args.tables in ("all", "corners"):
        print()
        print(corners_table(rows))
    if args.tables in ("all", "change"):
        print()
        print(change_tables(rows))
        print()
        print(worst_table(joined))
    if args.tables in ("all", "stress"):
        print()
        print(stress_tables(joined))
    return 0


if __name__ == "__main__":
    sys.exit(main())
