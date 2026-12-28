#!/usr/bin/env python3
"""Schematic against extracted, corner by corner, and what the extracted
points stress (issue #8).

    python3 sim/max-frequency-extracted/diagnostics/schematic_against_extracted.py \
        [--extracted <record> ...] [--schematic <record> ...] [--tables corners|stress|all]

Reads the finished records of the two maximum-frequency benches that share a
circuit -- ``max-frequency-supply-load``, the exported supply-load netlist at
schematic level, and ``max-frequency-extracted``, the upstream layout as
extracted with parasitics -- and prints:

- ``corners``: for every corner of the matrix, the top frequency of each
  bench over the same fifteen tail currents, and what the extracted sweep
  found at the corner when it found no oscillation;
- ``stress``: on the extracted record, the worst of every rating quantity
  over all points, where it occurred and against which rating, and how many
  points fail which check.

With no record named, the records each bench is read through are the ones
its README states (the batch fleet bounds a job by time, so a bench's matrix
is run as several records; a time-step check repeats points and is not among
them). A record named that did not finish is refused rather than skipped.

It writes no record and changes nothing: the tables it prints are a reading
of the records it names, and the READMEs state which records.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR / "max-frequency-pfet-fingers" / "diagnostics"))

import top_frequency as tf  # noqa: E402

EXTRACTED = "max-frequency-extracted"
SCHEMATIC = "max-frequency-supply-load"
#: The records each bench is read through when none is named. The schematic
#: bench's four sweep records; its first record and its two time-step checks
#: repeat their points and would be refused as duplicates. The extracted
#: bench's six, one per batch job. The schematic records are also the ones
#: the joined bench is read against (``schematic_against_joined``).
SCHEMATIC_RECORDS = (
    "20261206-191854-c3731c8", "20261206-191856-c3731c8", "20261206-194013-ccb53ff", "20261206-194825-cc1270e",
)
EXTRACTED_RECORDS = (
    "20261207-003455-45c2ac6", "20261207-003457-45c2ac6", "20261207-003458-45c2ac6",
    "20261207-041639-45c2ac6", "20261207-041640-45c2ac6", "20261207-041641-45c2ac6",
)

#: The rating columns of a stress record, as its table spells them, with the
#: rating each is checked against and the unit it is printed in.
RATINGS = (
    ("max \\|Vds\\| (V)", "|Vds|", 3.63, "V"),
    ("max \\|Vgs\\| (V)", "|Vgs|", 3.63, "V"),
    ("max \\|Vgd\\| (V)", "|Vgd|", 3.63, "V"),
    ("max \\|Vdb\\| (V)", "|Vdb|", 3.63, "V"),
    ("max Vdb_fwd (V)", "Vdb_fwd", 0.0, "V"),
    ("max \\|Vres\\| (V)", "|Vres|", 3.63, "V"),
    ("max \\|Ires\\| (mA)", "|Ires|", 1.0, "mA"),
)

_FAILURE = re.compile(r"(\S+) max=([-+0-9.e]+) \(got ([-+0-9.e]+)\)")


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


def points_by_corner(record: dict) -> dict:
    by_corner: dict = {}
    for point in record["points"]:
        by_corner.setdefault(tf.corner_of(point), []).append(point)
    return by_corner


def summary(record: dict) -> dict:
    """What a record holds over all its points."""
    points = record["points"]
    loudest = max(points, key=lambda p: float(p["clk_vdiff_amp"]))
    return {
        "points": len(points),
        "corners": len(points_by_corner(record)),
        "sustained": sum(1 for p in points if p["clk_sustained"] == "1"),
        "outside_ratings": sum(1 for p in points if p["verdict"] != "PASS"),
        "largest_amplitude": float(loudest["clk_vdiff_amp"]),
        "at": loudest["corner-id"],
        "largest_delivered": max(
            max(float(p["loop_tail_1_current"]), float(p["loop_tail_2_current"])) for p in points
        ),
    }


def split_check(name: str) -> tuple[str, str]:
    """A check's name as (device, check): ``xm27_vdb_fwd`` -> ``xm27``, ``vdb_fwd``."""
    if name.endswith("_vdb_fwd"):
        return name[: -len("_vdb_fwd")], "vdb_fwd"
    device, _, check = name.rpartition("_")
    return device, check


def failures(point: dict) -> list[tuple[str, float, float]]:
    """A point's failed checks as (check, limit, got), in its verdict's order."""
    found = [(name, float(limit), float(got)) for name, limit, got in _FAILURE.findall(point["verdict"])]
    if not found and point["verdict"].startswith("FAIL - "):
        found = [(name, float("nan"), float("nan")) for name in point["verdict"][len("FAIL - "):].split("; ")]
    return found


def corner_note(points: list[dict]) -> str:
    """What the extracted sweep found at a corner that has no oscillation."""
    outside = [p for p in points if p["verdict"] != "PASS"]
    if not outside:
        return f"no sustained point of {len(points)}; every point inside the ratings"
    forward_only = all(all(name.endswith("_vdb_fwd") for name, _, _ in failures(p)) for p in outside)
    kinds = sorted({split_check(name)[1] for p in outside for name, _, _ in failures(p)})
    if forward_only:
        worst = max(got for p in outside for name, _, got in failures(p))
        return (f"no sustained point of {len(points)}; {len(outside)} fail the drain-bulk "
                f"forward-bias check alone, by at most {worst:.3g} V")
    worst = max(((got, name) for p in outside for name, _, got in failures(p)
                 if not name.endswith("_vdb_fwd")), default=(0.0, ""))
    return (f"no sustained point of {len(points)}; {len(outside)} outside the ratings "
            f"({', '.join(kinds)}; largest {worst[0]:.4g} V on {worst[1]})")


def comparison_rows(schematic: dict, layout: dict, key: str = "extracted") -> list[dict]:
    """One row per corner of the schematic record, in matrix order: the
    schematic top, the top of ``layout`` -- the record of a bench read at the
    layout level -- stored under ``key``, and that record's points at the
    corner. A corner not in ``layout`` has ``None`` under ``key``; a corner
    in it with no valid oscillation keeps its top, of ``None`` frequency."""
    tops = {(r["mos"], r["res"], float(r["temp"]), float(r["supply"])): r for r in tf.top_frequency(layout)}
    points = points_by_corner(layout)
    rows = []
    for row in tf.top_frequency(schematic):
        corner = (row["mos"], row["res"], float(row["temp"]), float(row["supply"]))
        rows.append({"corner": corner, "schematic": row, key: tops.get(corner),
                     "points": points.get(corner, [])})
    return rows


def corners_table(rows: list[dict]) -> str:
    lines = [
        "| Transistor | Resistor | Temp (C) | Supply (V) | Schematic top (GHz) | Extracted top (GHz) | Change | Extracted: largest amplitude (V) | Extracted: largest tail delivered to a stage (uA) | Note |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        mos, res, temp, supply = row["corner"]
        s, e, points = row["schematic"], row["extracted"], row["points"]
        if s["freq"] is None:
            lines.append(f"| {mos} | {res} | {temp:g} | {supply:.2f} | none | -- | -- | -- | -- | the schematic corner has no valid point |")
            continue
        if e is None:
            lines.append(f"| {mos} | {res} | {temp:g} | {supply:.2f} | {tf.ghz(s['freq'])} | -- | -- | -- | -- | not in the extracted record |")
            continue
        amplitude = max(float(p["clk_vdiff_amp"]) for p in points)
        delivered = max(max(float(p["loop_tail_1_current"]), float(p["loop_tail_2_current"])) for p in points)
        lines.append(
            f"| {mos} | {res} | {temp:g} | {supply:.2f} | {tf.ghz(s['freq'])} | none | no oscillation | "
            f"{amplitude:.3g} | {delivered * 1e6:.4g} | {corner_note(points)} |"
        )
    return "\n".join(lines)


def stress_tables(record: dict) -> str:
    points = record["points"]
    lines = [
        "### The worst of every rating quantity over all points",
        "",
        "| Quantity | Largest over the record | Where (point, device) | Rating | Points over it |",
        "|---|---|---|---|---|",
    ]
    for column, label, rating, unit in RATINGS:
        if column not in record["columns"]:
            continue
        worst = max(points, key=lambda p: float(p[column]))
        check = label.strip("|").lower()
        name, _, got = max((f for p in points for f in failures(p) if split_check(f[0])[1] == check),
                           key=lambda f: f[2], default=("", 0.0, 0.0))
        over = sum(1 for p in points if any(split_check(f[0])[1] == check for f in failures(p)))
        where = f"`{worst['corner-id']}`" + (f", {name}" if name else "")
        shown = label.replace("|", "\\|")
        lines.append(f"| {shown} | {float(worst[column]):.6g} {unit} | {where} | "
                     f"{rating:g} {unit}{' + 1 uV' if label == 'Vdb_fwd' else ''} | {over} |")
    counts: dict[str, int] = {}
    devices_of: dict[str, set[str]] = {}
    for point in points:
        for name, _, _ in failures(point):
            device, check = split_check(name)
            counts[check] = counts.get(check, 0) + 1
            devices_of.setdefault(check, set()).add(device)
    lines += ["", "### Points failing each check", "", "| Check | Points | Devices it fails on |", "|---|---|---|"]
    for key, count in sorted(counts.items(), key=lambda kv: -kv[1]):
        devices = sorted(devices_of[key], key=lambda d: int(d[2:]))
        lines.append(f"| `{key}` | {count} | {len(devices)}: {', '.join(devices)} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--extracted", action="append", default=[], metavar="RECORD",
                        help="a finished record of max-frequency-extracted (repeatable; default: every one)")
    parser.add_argument("--schematic", action="append", default=[], metavar="RECORD",
                        help="a finished record of max-frequency-supply-load (repeatable; default: every one)")
    parser.add_argument("--tables", default="all", choices=("all", "corners", "stress"))
    args = parser.parse_args(argv)
    try:
        schematic = finished_records(SCHEMATIC, args.schematic or list(SCHEMATIC_RECORDS))
        extracted = finished_records(EXTRACTED, args.extracted or list(EXTRACTED_RECORDS))
    except tf.RecordError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    rows = comparison_rows(schematic, extracted) if args.tables in ("all", "corners") else []
    s, e = summary(schematic), summary(extracted)
    print(f"schematic record(s) {schematic['id']}: {s['points']} points at {s['corners']} corners, "
          f"{s['sustained']} sustained, {s['outside_ratings']} outside the ratings")
    print(f"extracted record(s) {extracted['id']}: {e['points']} points at {e['corners']} corners, "
          f"{e['sustained']} sustained, {e['outside_ratings']} outside the ratings; largest differential "
          f"amplitude {e['largest_amplitude']:.3g} V at {e['at']}; largest tail current delivered to a "
          f"stage {e['largest_delivered']:.3g} A")
    held = [row for row in rows if row["extracted"] is not None]
    print(f"corners of the schematic record: {len(rows)}; held by the extracted record: {len(held)}; "
          f"with a sustained extracted point: {sum(1 for row in held if row['extracted']['freq'] is not None)}")
    if args.tables in ("all", "corners"):
        print()
        print(corners_table(rows))
    if args.tables in ("all", "stress"):
        print()
        print(stress_tables(extracted))
    return 0


if __name__ == "__main__":
    sys.exit(main())
