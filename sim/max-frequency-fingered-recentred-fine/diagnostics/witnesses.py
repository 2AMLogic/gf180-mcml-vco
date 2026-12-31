#!/usr/bin/env python3
"""The witness of every PVT corner from the fine-step record pair (issue #120, DR-004).

    python3 witnesses.py <0.78125 ps record id> <0.390625 ps record id> [--markdown]

A point counts when both records hold it with verdict PASS (sustained, inside
every checked rating) and the two frequencies differ by less than 129 kHz.  A
corner's witness is its counting point with the highest finer-step frequency;
it is a "candidate" (not an attainment: the records' stress check is not the
whole of DR-008) only if that frequency less 129 kHz is still at or above
2.5794140625 GHz, and is "at bound" (unresolved) if the bound lies inside the
129 kHz.  A corner with no counting point at or above the bound is reported
with its best sample, which says nothing about settings that were not run.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent
BOUND = 2.5794140625e9
TOLERANCE = 129e3


def cells(line: str) -> list[str]:
    """A markdown row's cells; ``\\|`` inside a cell is not a separator."""
    return [c.strip().strip("`") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def table(record: str) -> dict[tuple, dict]:
    """``(bundle, temp, supply, code, set current) -> row`` of a record's per-point table."""
    lines = (BENCH / "records" / f"{record}.md").read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip().startswith("|") and "verdict" in l.lower())
    header = cells(lines[start])
    rows = {}
    for line in lines[start + 2:]:
        if not line.strip().startswith("|"):
            break
        row = dict(zip(header, cells(line), strict=True))
        point = row[header[0]]
        match = re.match(r"(.+?)_(-?\d+)c_([\d.]+)v_tail_current-([\d.]+)u-code(\d+)", point)
        bundle, temp, supply, current, code = match.groups()
        row["id"] = point
        rows[bundle, int(temp), float(supply), int(code), float(current)] = row
    return rows


def provenance(record: str) -> tuple[float, list[tuple[str, ...]]]:
    """A record's maximum time step (s) and the sha256s of its DUT, bench and input files."""
    text = (BENCH / "records" / f"{record}.md").read_text()
    steps = re.findall(r"^\s*- `tran \S+ \S+ \S+ ([\d.]+)([pf])`", text, re.M)
    if len(set(steps)) != 1:
        raise SystemExit(f"{record}: no single maximum time step recorded")
    value, unit = steps[0]
    hashes = re.findall(
        r"^- \*\*(DUT netlist|Bench fragment|Manifest sha256|Input file)\*\*:? *(.*?)`([a-f0-9]{64})`", text, re.M)
    if {h[0] for h in hashes} != {"DUT netlist", "Bench fragment", "Manifest sha256", "Input file"}:
        raise SystemExit(f"{record}: input provenance is incomplete")
    return float(value) * {"p": 1e-12, "f": 1e-15}[unit], hashes


def check_pair(full_id: str, fine_id: str) -> None:
    """Refuse anything but a 0.78125 / 0.390625 ps pair over the same DUT and bench."""
    (full_step, full_inputs), (fine_step, fine_inputs) = provenance(full_id), provenance(fine_id)
    if abs(full_step - 781.25e-15) > 1e-18 or abs(fine_step - 390.625e-15) > 1e-18:
        raise SystemExit(f"not a full-step/half-step pair: {full_step * 1e12:g} ps and {fine_step * 1e12:g} ps")
    if full_inputs != fine_inputs:
        raise SystemExit("the two records did not simulate the same DUT, bench and inputs")


def blocks(record: str) -> dict[str, dict[str, float]]:
    """``point id -> {measurement: value}`` of a record's compact evidence."""
    out: dict[str, dict[str, float]] = {}
    for block in (BENCH / "corners" / record / "points.txt").read_text().split("\n## ")[1:]:
        lines = block.splitlines()
        values = {}
        for line in lines[1:]:
            match = re.match(r"m_(\S+)\s*=\s*(\S+)", line)
            if match:
                values[match.group(1)] = float(match.group(2))
        out[lines[0].strip()] = values
    return out


def main() -> int:
    full_id, fine_id = sys.argv[1], sys.argv[2]
    check_pair(full_id, fine_id)
    full, fine = table(full_id), table(fine_id)
    a, b = blocks(full_id), blocks(fine_id)
    corners: dict[tuple, list] = {}
    for key, row in fine.items():
        corner = key[:3]
        corners.setdefault(corner, [])
        other = full.get(key)
        va, vb = a.get(row["id"], {}), b.get(row["id"], {})
        if not other or other["verdict"] != "PASS":
            continue
        if row["verdict"] != "PASS":
            continue
        fa, fb = va.get("clk_freq", -1), vb.get("clk_freq", -1)
        if fa <= 0 or fb <= 0:
            continue
        currents = [sum(v for k, v in vb.items() if k.startswith(f"loop_tail_{s}_finger_")) for s in (1, 2)]
        corners[corner].append({
            "code": key[3], "set_uA": key[4], "coarse": fa, "fine": fb, "diff": abs(fa - fb),
            "amp": vb["clk_vdiff_amp"], "i1": currents[0] * 1e6, "i2": currents[1] * 1e6,
        })
    counts = {"candidate": 0, "at bound": 0, "short": 0, "unresolved": 0}
    rows = []
    for corner in sorted(corners):
        points = corners[corner]
        converged = [p for p in points if p["diff"] < TOLERANCE]
        best = max(converged or points, key=lambda p: p["fine"], default=None)
        if not converged:
            state = "unresolved"
        elif best["fine"] - TOLERANCE >= BOUND:
            state = "candidate"
        elif best["fine"] + TOLERANCE >= BOUND:
            state = "at bound"
        else:
            state = "short"
        counts[state] += 1
        rows.append((corner, state, best))
    if "--markdown" in sys.argv:
        print("| Bundle | T (C) | VDD (V) | State | Code | Set (uA) | Delivered 1 / 2 (uA) | Full step (GHz) "
              "| Finer step (GHz) | Difference (kHz) | Amplitude (V) |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for (bundle, temp, supply), state, p in rows:
            cells = ["-"] * 7 if p is None else [
                str(p["code"]), f"{p['set_uA']:g}", f"{p['i1']:.0f} / {p['i2']:.0f}", f"{p['coarse'] / 1e9:.9f}",
                f"{p['fine'] / 1e9:.9f}", f"{p['diff'] / 1e3:.1f}", f"{p['amp']:.3f}"]
            print(f"| {bundle} | {temp} | {supply:.2f} | {state} | " + " | ".join(cells) + " |")
    print("\ncorners:", len(rows), counts)
    for supply in (2.97, 3.3, 3.63):
        states = [s for c, s, _ in rows if c[2] == supply]
        values = [p["fine"] for c, s, p in rows if c[2] == supply and p]
        diffs = [p["diff"] for c, s, p in rows if c[2] == supply and p]
        print(f"{supply:.2f} V: {states.count('candidate')}/{len(states)} candidates; lowest witness "
              f"{min(values) / 1e9 if values else 0:.6f} GHz; largest witness difference "
              f"{max(diffs) / 1e3 if diffs else 0:.1f} kHz")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
