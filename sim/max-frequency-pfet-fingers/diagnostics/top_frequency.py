#!/usr/bin/env python3
"""Top oscillation frequency per corner, read off the records of the two
maximum-frequency benches (issue #6).

    python3 sim/max-frequency-pfet-fingers/diagnostics/top_frequency.py \
        --fingers <record> --supply <record> [--supply <record> ...] \
        [--step-fingers <record> ...] [--step-supply <record> ...]

When ``--fingers`` or ``--supply`` is omitted, the script looks for a single
finished 135-corner record under that bench's ``records/`` directory; pass
repeatable flags whenever a bench's matrix was split across multiple records.

Each bench sweeps the tail current upward at every corner of the matrix and
records every point. This script reads a finished record of each bench
(``records/<id>.md``, the point table of its Result section) -- or several of
one bench, when its matrix was run as more than one job -- and prints what
issue #6 asks for, per variant:

- the top frequency of each of the 135 corners: the highest frequency among
  the corner's points that sustain the oscillation and pass the device-stress
  checks (DR-004 item 5: a frequency reached by exceeding a rating is not a
  result), with the tail current set there, the tail current delivered, and
  the differential amplitude;
- the margin of the worst corner against the target, over all supplies and
  over the supplies of 3.3 V and above;
- what each of transistor speed, resistor value and temperature costs, one
  factor at a time from the typical corner;
- with the records of a half-step run (``--tmax-scale 0.5``), how far each
  point moves when the maximum time step is halved.

It writes no record and changes nothing: the tables it prints are a reading
of the records it names, and the READMEs state which records.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
FINGERS = "max-frequency-pfet-fingers"
SUPPLY = "max-frequency-supply-load"
VARIANTS = ((FINGERS, "fingers"), (SUPPLY, "supply"))

#: DR-004 item 1: 2.578125 GHz x (1 + 500 ppm), the exact product.
TARGET_HZ = 2.578125e9 * 1.0005
#: DR-004 item 4: a frequency measurement supports the row only if halving
#: the maximum time step moves it by less than this.
STEP_LIMIT_HZ = 129e3
#: The supply restriction of the second report: 3.3 V and above.
NOMINAL_SUPPLY_V = 3.3

MOS_NAME = {"typical": "tt", "ff": "ff", "ss": "ss", "fs": "fs", "sf": "sf"}
RES_NAME = {"res_typical": "typical", "res_ff": "min", "res_ss": "max"}
CORNER_ORDER = ("tt", "ff", "ss", "fs", "sf")
RES_ORDER = ("typical", "min", "max")
SWEEP_ORDER = {"typical": 0, "min": 1, "max": 2}
TEMPS = (-40, 25, 125)
SUPPLIES = (2.97, 3.3, 3.63)

_SCALE = {"f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "": 1.0, "k": 1e3}
_CURRENT_RE = re.compile(r"^([-+]?[0-9.]+)([a-z]*)$")
_ROW_RE = re.compile(r"^\s*\|\s*`([^`]+)`\s*\|")
_STATUS_RE = re.compile(r"^\*\*Status\*\*: (\S+)", re.MULTILINE)
_STARTED_RE = re.compile(r"^\*\*Started \(UTC\)\*\*: (\S+)", re.MULTILINE)
_WALL_RE = re.compile(r"^\*\*Wall time\*\*: (\S+)", re.MULTILINE)


class RecordError(ValueError):
    """The record cannot be read as a finished record of a max-frequency bench."""


def amps(label: str) -> float:
    """An ngspice current label in ampères (``"64u"`` -> ``64e-6``)."""
    match = _CURRENT_RE.match(label.strip())
    if not match or match.group(2) not in _SCALE:
        raise RecordError(f"not a current label: {label!r}")
    return float(match.group(1)) * _SCALE[match.group(2)]


def ghz(hz: float) -> str:
    return f"{hz / 1e9:.4f}"


def ua(a: float) -> str:
    return f"{a * 1e6:.6g}"


def pct(hz: float) -> str:
    """Margin of ``hz`` against the target, in per cent of it (a true minus sign)."""
    return f"{(hz - TARGET_HZ) / TARGET_HZ * 100:+.2f} %".replace("-", "\u2212")


def split_cells(line: str) -> list[str]:
    """The cells of one table row; a leading/trailing pipe is optional."""
    return [cell.strip() for cell in line.strip().strip("|").split(" | ")]


def parse_record(path: Path) -> dict:
    """One finished record: its status and start, and every point of its
    table as a dict keyed by column name."""
    text = path.read_text()
    if "**INCOMPLETE**" in text.splitlines()[0:3]:
        raise RecordError(f"{path}: the run did not finish")
    status = _STATUS_RE.search(text)
    if status is None:
        raise RecordError(f"{path}: no Status line; not a finished record")
    lines = text.splitlines()
    header = next(
        (i for i, line in enumerate(lines)
         if line.lstrip().startswith("| corner-id |")), None)
    if header is None:
        raise RecordError(f"{path}: no point table")
    columns = split_cells(lines[header])
    points = []
    for line in lines[header + 2:]:
        if not line.lstrip().startswith("|"):
            break
        if not _ROW_RE.match(line):
            continue
        cells = split_cells(line)
        if len(cells) != len(columns):
            raise RecordError(f"{path}: a row has {len(cells)} cells for {len(columns)} columns")
        point = dict(zip(columns, cells, strict=True))
        point["corner-id"] = point["corner-id"].strip("`")
        points.append(point)
    started = _STARTED_RE.search(text)
    wall = _WALL_RE.search(text)
    return {
        "id": path.stem,
        "path": path,
        "status": status.group(1),
        "started": started.group(1) if started else "",
        "wall": wall.group(1) if wall else "",
        "columns": columns,
        "points": points,
    }


def corner_of(point: dict) -> tuple[str, str, float, float]:
    """(transistor corner, resistor corner, temperature, supply) of a point."""
    return (
        MOS_NAME[point["mos"]],
        RES_NAME[point["resistor"]],
        float(point["temp (C)"]),
        float(point["supply (V)"]),
    )


def valid(point: dict) -> bool:
    """A point that counts toward a top frequency: a sustained oscillation
    inside the PDK ratings."""
    return point["verdict"] == "PASS" and point["clk_sustained"] == "1" and float(point["clk_freq"]) > 0


def failures(point: dict) -> list[str]:
    """The checks a failing point failed, in its verdict's order."""
    verdict = point["verdict"]
    if verdict == "PASS":
        return []
    found = re.findall(r"(\S+) max=[-+0-9.e]+ \(got [-+0-9.e]+\)", verdict)
    if not found and verdict.startswith("FAIL - "):
        found = [verdict[len("FAIL - "):]]
    return list(dict.fromkeys(found))


def top_frequency(record: dict) -> list[dict]:
    """The top of every corner of a record, in matrix order.

    A corner with no valid point has ``freq`` ``None``.
    """
    by_corner: dict[tuple, list[dict]] = {}
    for point in record["points"]:
        by_corner.setdefault(corner_of(point), []).append(point)
    rows = []
    for mos in CORNER_ORDER:
        for res in RES_ORDER:
            for temp in TEMPS:
                for supply in SUPPLIES:
                    points = by_corner.get((mos, res, float(temp), float(supply)))
                    if points is None:
                        continue
                    points.sort(key=lambda p: amps(p["tail_current"]))
                    best = None
                    for point in points:
                        if valid(point) and (best is None or float(point["clk_freq"]) > float(best["clk_freq"])):
                            best = point
                    row = {
                        "mos": mos, "res": res, "temp": temp, "supply": supply,
                        "freq": None, "point": None, "set": None, "delivered": None,
                        "amp": None, "at_top_of_sweep": False,
                        "not_sustained": [p["tail_current"] for p in points if p["clk_sustained"] != "1"],
                        "outside_ratings": [p["tail_current"] for p in points if p["verdict"] != "PASS"],
                        "failed_checks": sorted({c for p in points if p["verdict"] != "PASS" for c in failures(p)}),
                        "points": len(points),
                    }
                    if best is not None:
                        row.update(
                            freq=float(best["clk_freq"]),
                            point=best,
                            set=amps(best["tail_current"]),
                            delivered=(float(best["loop_tail_1_current"])
                                       + float(best["loop_tail_2_current"])) / 2,
                            amp=float(best["clk_vdiff_amp"]),
                            at_top_of_sweep=best is points[-1],
                        )
                    rows.append(row)
    return rows


def worst(rows: list[dict], min_supply: float = 0.0) -> dict | None:
    measured = [r for r in rows if r["freq"] is not None and r["supply"] >= min_supply - 1e-9]
    return min(measured, key=lambda r: r["freq"], default=None)


def best(rows: list[dict], min_supply: float = 0.0) -> dict | None:
    measured = [r for r in rows if r["freq"] is not None and r["supply"] >= min_supply - 1e-9]
    return max(measured, key=lambda r: r["freq"], default=None)


def one_factor_costs(rows: list[dict]) -> list[dict]:
    """What each factor costs on its own, from the typical corner (tt,
    typical resistors, 25 C, 3.3 V): the lowest top frequency reached when
    that factor alone takes its slowest level, and the highest when it takes
    its fastest."""
    nominal = next(
        (r for r in rows if (r["mos"], r["res"], r["temp"], r["supply"]) == ("tt", "typical", 25.0, 3.3)
         and r["freq"] is not None), None)
    if nominal is None:
        return []
    factors = (
        ("transistor speed", "mos", lambda r: r["res"] == "typical" and r["temp"] == 25.0 and r["supply"] == 3.3),
        ("resistor value", "res", lambda r: r["mos"] == "tt" and r["temp"] == 25.0 and r["supply"] == 3.3),
        ("temperature", "temp", lambda r: r["mos"] == "tt" and r["res"] == "typical" and r["supply"] == 3.3),
    )
    out = []
    for name, key, fixed in factors:
        levels = [r for r in rows if fixed(r) and r["freq"] is not None]
        low = min(levels, key=lambda r: r["freq"])
        high = max(levels, key=lambda r: r["freq"])
        out.append({
            "factor": name,
            "nominal": nominal,
            "lowest": low,
            "highest": high,
            "cost_pct": (nominal["freq"] - low["freq"]) / nominal["freq"] * 100,
            "gain_pct": (high["freq"] - nominal["freq"]) / nominal["freq"] * 100,
        })
    return out


def level_name(row: dict, key: str) -> str:
    if key == "temp":
        return f"{row['temp']:g} C"
    return row[key]


def step_movement(full: dict, half: dict) -> list[dict]:
    """Per point of the half-step record: the frequency at the manifest's
    step and at half of it, for the points that oscillate in both."""
    base = {p["corner-id"]: p for p in full["points"]}
    out = []
    for point in half["points"]:
        other = base.get(point["corner-id"])
        if other is None or not valid(point) or not valid(other):
            continue
        f_full, f_half = float(other["clk_freq"]), float(point["clk_freq"])
        out.append({
            "id": point["corner-id"], "corner": corner_of(point), "tail": point["tail_current"],
            "full": f_full, "half": f_half, "delta": f_half - f_full,
            "delta_ppm": (f_half - f_full) / f_full * 1e6,
        })
    return out


def load_record(slug: str, record_id: str) -> dict:
    path = SIM_DIR / slug / "records" / f"{record_id}.md"
    if not path.is_file():
        raise RecordError(f"no record {record_id} under {path.parent}")
    return parse_record(path)


def merge_records(records: list[dict]) -> dict:
    """Several finished records of one bench as one: their points in the
    order given. A variant whose matrix was run as more than one job (the
    batch fleet bounds a job by time) is read through this."""
    if len(records) == 1:
        return records[0]
    ids = [record["id"] for record in records]
    seen: dict[str, str] = {}
    for record in records:
        for point in record["points"]:
            if point["corner-id"] in seen:
                raise RecordError(
                    f"records {', '.join(ids)} both hold the point {point['corner-id']}"
                )
            seen[point["corner-id"]] = record["id"]
    return {
        "id": ", ".join(ids),
        "path": records[0]["path"],
        "status": "error" if any(r["status"] == "error" for r in records) else records[0]["status"],
        "started": ", ".join(record["started"] for record in records),
        "wall": ", ".join(record["wall"] for record in records),
        "columns": records[0]["columns"],
        "points": [point for record in records for point in record["points"]],
    }


def load_records(slug: str, record_ids: list[str]) -> dict:
    """One bench's records by id, merged; with no id, the newest record that
    holds every corner of the matrix."""
    if record_ids:
        return merge_records([load_record(slug, record_id) for record_id in record_ids])
    return newest_full_record(slug)


def newest_full_record(slug: str) -> dict:
    """The newest finished record whose table holds every corner of the matrix."""
    records = sorted((SIM_DIR / slug / "records").glob("*.md"))
    for path in reversed(records):
        try:
            record = parse_record(path)
        except RecordError:
            continue
        if len({corner_of(p) for p in record["points"]}) == 135 and record["status"] != "error":
            return record
    raise RecordError(f"no finished full-matrix record under {SIM_DIR / slug / 'records'}")


def corner_rows_table(rows: list[dict]) -> str:
    lines = [
        "| Transistor | Resistor | Temp (C) | Supply (V) | Top frequency (GHz) | Against target | Tail current set (uA) | Tail current delivered (uA) | Differential amplitude (V) | Note |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        if r["freq"] is None:
            note = "no sustained oscillation inside the ratings" + (
                f"; outside the ratings at {', '.join(ua(amps(c)) for c in r['outside_ratings'])} uA"
                if r["outside_ratings"] else "")
            lines.append(f"| {r['mos']} | {r['res']} | {r['temp']:g} | {r['supply']:.2f} | none | -- | -- | -- | -- | {note} |")
            continue
        notes = []
        if r["at_top_of_sweep"]:
            notes.append("at the top of the sweep: still rising")
        if r["not_sustained"]:
            notes.append("not sustained at " + ", ".join(ua(amps(c)) for c in r["not_sustained"]) + " uA")
        if r["outside_ratings"]:
            notes.append("outside the ratings at " + ", ".join(ua(amps(c)) for c in r["outside_ratings"]) + " uA")
        lines.append(
            f"| {r['mos']} | {r['res']} | {r['temp']:g} | {r['supply']:.2f} | {ghz(r['freq'])} | "
            f"{pct(r['freq'])} | {ua(r['set'])} | {ua(r['delivered'])} | {r['amp']:.4f} | "
            + ("; ".join(notes) or "stopped rising below the top of the sweep") + " |")
    return "\n".join(lines)


def frequency_grid(rows: list[dict], value) -> str:
    """One line per transistor x resistor corner and temperature, one column
    per supply, of ``value(row)``. A corner the record does not hold is
    ``--``; a transistor x resistor corner held at no temperature is left out."""
    lines = [
        "| Transistor | Resistor | Temp (C) | 2.97 V | 3.30 V | 3.63 V |",
        "|---|---|---|---|---|---|",
    ]
    lookup = {(r["mos"], r["res"], r["temp"], r["supply"]): r for r in rows}
    for mos in CORNER_ORDER:
        for res in RES_ORDER:
            temps = [temp for temp in TEMPS
                     if any((mos, res, temp, float(s)) in lookup for s in SUPPLIES)]
            for temp in temps:
                cells = [
                    value(lookup[(mos, res, temp, float(s))])
                    if (mos, res, temp, float(s)) in lookup else "--"
                    for s in SUPPLIES
                ]
                lines.append(f"| {mos} | {res} | {temp:g} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def summary(rows: list[dict], label: str) -> list[str]:
    out = [f"**{label}**", ""]
    for name, minimum in (("all supplies", 0.0), ("supplies of 3.3 V and above", NOMINAL_SUPPLY_V)):
        low, high = worst(rows, minimum), best(rows, minimum)
        for what, r in (("lowest top frequency", low), ("highest top frequency", high)):
            at = (f"{r['mos']} transistors, {r['res']} resistors, {r['temp']:g} C, {r['supply']:.2f} V")
            out.append(
                f"- {name}, {what}: **{ghz(r['freq'])} GHz** ({pct(r['freq'])} against the "
                f"{TARGET_HZ / 1e9:.7f} GHz target) at {r['mos']}/{r['res']}/{r['temp']:g} C/"
                f"{r['supply']:.2f} V -- {at}; tail current set {ua(r['set'])} uA, delivered "
                f"{ua(r['delivered'])} uA, differential amplitude {r['amp']:.3f} V"
                + ("; the top is at the top of the sweep, so this is a lower bound" if r["at_top_of_sweep"] else "")
                + "."
            )
    out.append("")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--fingers", action="append", default=[], metavar="RECORD",
                        help="record id of the pfet-fingers bench; repeat to read several as one")
    parser.add_argument("--supply", action="append", default=[], metavar="RECORD",
                        help="record id of the supply-load bench; repeat to read several as one")
    parser.add_argument("--step-fingers", action="append", default=[], metavar="RECORD",
                        help="record id of a half-step run, pfet fingers; repeatable")
    parser.add_argument("--step-supply", action="append", default=[], metavar="RECORD",
                        help="record id of a half-step run, supply load; repeatable")
    args = parser.parse_args(argv)
    try:
        records = {
            key: load_records(slug, ids)
            for slug, key, ids in (
                (FINGERS, "fingers", args.fingers), (SUPPLY, "supply", args.supply))
        }
        steps = {
            key: merge_records([load_record(slug, record_id) for record_id in ids]) if ids else None
            for slug, key, ids in (
                (FINGERS, "fingers", args.step_fingers),
                (SUPPLY, "supply", args.step_supply))
        }
    except RecordError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for key, (slug, _) in (("fingers", VARIANTS[0]), ("supply", VARIANTS[1])):
        record, step = records[key], steps[key]
        rows = top_frequency(record)
        print(f"## {slug}: record {record['id']} ({record['status']}, started {record['started']}, "
              f"wall {record['wall']}, {len(record['points'])} points)")
        print()
        print("\n".join(summary(rows, slug)))
        print("Top frequency (GHz) at every corner:")
        print()
        print(frequency_grid(rows, lambda r: ghz(r["freq"]) if r["freq"] else "none"))
        print()
        print("Tail current set (uA) at the top of every corner:")
        print()
        print(frequency_grid(rows, lambda r: ua(r["set"]) if r["freq"] else "none"))
        print()
        print("Top frequency against the target, corner by corner:")
        print()
        print(corner_rows_table(rows))
        print()
        costs = one_factor_costs(rows)
        if costs:
            print("One factor at a time from the typical corner (tt, typical resistors, 25 C, 3.3 V):")
            print()
            print("| Factor | Typical corner (GHz) | Slowest level | At that level (GHz) | Cost of that level | Fastest level | At that level (GHz) | Gain of that level |")
            print("|---|---|---|---|---|---|---|---|")
            for c in costs:
                key = {"transistor speed": "mos", "resistor value": "res", "temperature": "temp"}[c["factor"]]
                print(
                    f"| {c['factor']} | {ghz(c['nominal']['freq'])} | {level_name(c['lowest'], key)} | "
                    f"{ghz(c['lowest']['freq'])} | -{c['cost_pct']:.1f} % | {level_name(c['highest'], key)} | "
                    f"{ghz(c['highest']['freq'])} | +{c['gain_pct']:.1f} % |")
            print()
        if step is not None:
            moved = step_movement(record, step)
            biggest = max(moved, key=lambda m: abs(m["delta"]), default=None)
            print(f"Time-step check: record {step['id']} at half the maximum time step, "
                  f"{len(moved)} points that oscillate in both records.")
            if biggest is not None:
                over = sum(1 for m in moved if abs(m["delta"]) >= STEP_LIMIT_HZ)
                print(f"- Largest movement {biggest['delta'] / 1e6:+.4f} MHz "
                      f"({biggest['delta_ppm']:+.1f} ppm) at {biggest['id']}; "
                      f"{over} of {len(moved)} points move by {STEP_LIMIT_HZ / 1e3:.0f} kHz or more.")
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
