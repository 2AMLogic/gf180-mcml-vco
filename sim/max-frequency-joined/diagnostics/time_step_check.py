#!/usr/bin/env python3
"""The DR-004 time-step check of the joined extracted netlist (issue #61).

    python3 sim/max-frequency-joined/diagnostics/time_step_check.py \
        <coarse record> <fine record>

Reads two finished records of ``max-frequency-joined`` that hold the same
points at two maximum time steps and prints, for every supply and temperature
of their corners: the top frequency at each step with the tail current set
there, and how far the *same point* -- the coarser record's top -- moves, in
kHz; then the largest movement of any point that counts in both records
(sustained and inside the PDK ratings). A movement meets DR-004 item 4 only when it is below 129 kHz.

A top is read as ``top_frequency.py`` reads it (sustained and inside the PDK
ratings). Frequencies are the records' ``clk_freq`` values at the full
precision of their ``points.txt``; nothing is rounded before it is compared
with the limit. It writes nothing.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR))
sys.path.insert(0, str(SIM_DIR / "max-frequency-pfet-fingers" / "diagnostics"))

import top_frequency as tf  # noqa: E402
from harness.runner import parse_compact  # noqa: E402

JOINED = "max-frequency-joined"
_STEP_RE = re.compile(r"^- \*\*Maximum time step\*\*: (.+?) \(tran tmax\)", re.MULTILINE)


def load(record_id: str) -> dict:
    """A record with its step, and every point's ``clk_freq`` at full precision."""
    record = tf.load_record(JOINED, record_id)
    step = _STEP_RE.search(record["path"].read_text())
    if step is None:
        raise tf.RecordError(f"{record['path']}: states no maximum time step")
    record["step"] = step.group(1)
    evidence = parse_compact((SIM_DIR / JOINED / "corners" / record_id / "points.txt").read_text())
    for point in record["points"]:
        values = evidence.get(point["corner-id"], {})
        if "clk_freq" not in values:
            raise tf.RecordError(f"record {record_id}: no clk_freq for {point['corner-id']}")
        point["clk_freq"] = repr(values["clk_freq"])
    return record


def movement(coarse: dict, fine: dict) -> tuple[list[dict], dict[str, float], list[str]]:
    """The tops of both records per corner; the movement in Hz of every point
    that counts in both (``top_frequency.step_movement``: sustained and inside
    the PDK ratings); and the points that count in one record only."""
    a = {p["corner-id"]: p for p in coarse["points"]}
    b = {p["corner-id"]: p for p in fine["points"]}
    if a.keys() != b.keys():
        raise tf.RecordError(f"records {coarse['id']} and {fine['id']} do not hold the same points")
    moved = {m["id"]: m["delta"] for m in tf.step_movement(coarse, fine)}
    flipped = [i for i in a if tf.valid(a[i]) != tf.valid(b[i])]
    fine_tops = {(r["mos"], r["res"], r["temp"], r["supply"]): r for r in tf.top_frequency(fine)}
    rows = []
    for row in tf.top_frequency(coarse):
        other = fine_tops[(row["mos"], row["res"], row["temp"], row["supply"])]
        if row["freq"] is None or other["freq"] is None:
            raise tf.RecordError("a corner has no valid point in one of the records")
        rows.append({"coarse": row, "fine": other, "moved": moved.get(row["point"]["corner-id"])})
    return rows, moved, flipped


def verdict(hz: float) -> str:
    return "below" if abs(hz) < tf.STEP_LIMIT_HZ else "**not below**"


def report(coarse: dict, fine: dict) -> str:
    rows, moved, flipped = movement(coarse, fine)
    lines = [
        f"Records `{coarse['id']}` ({coarse['step']}) against `{fine['id']}` ({fine['step']}):",
        "",
        "| Corner | Temp (C) | Supply (V) | Top, coarser step (GHz) | Tail (uA) | Top, finer step (GHz) "
        "| Tail (uA) | Same point moved (kHz) | Against 129 kHz |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        c, f, hz = r["coarse"], r["fine"], r["moved"]
        cells = ("--", "**does not count at the finer step**") if hz is None else (f"{hz / 1e3:+.3f}", verdict(hz))
        lines.append(
            f"| {c['mos']}, {c['res']} R | {c['temp']:g} | {c['supply']:.2f} | {c['freq'] / 1e9:.6f} | "
            f"{tf.ua(c['set'])} | {f['freq'] / 1e9:.6f} | {tf.ua(f['set'])} | {cells[0]} | {cells[1]} |")
    largest = max(moved, key=lambda i: abs(moved[i]))
    over = sum(1 for hz in moved.values() if abs(hz) >= tf.STEP_LIMIT_HZ)
    tops_over = sum(1 for r in rows if r["moved"] is None or abs(r["moved"]) >= tf.STEP_LIMIT_HZ)
    lines += [
        "",
        f"Tops moved by 129 kHz or more: {tops_over} of {len(rows)}. Largest movement of any point "
        f"that counts at both steps: {moved[largest] / 1e3:+.3f} kHz at `{largest}`; "
        f"{over} of {len(moved)} such points moved 129 kHz or more. "
        f"Points that count at one step only: {', '.join(f'`{i}`' for i in flipped) or 'none'}.",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("coarse", help="record id at the coarser step")
    parser.add_argument("fine", help="record id at the finer step")
    args = parser.parse_args(argv)
    try:
        print(report(load(args.coarse), load(args.fine)))
    except (tf.RecordError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
