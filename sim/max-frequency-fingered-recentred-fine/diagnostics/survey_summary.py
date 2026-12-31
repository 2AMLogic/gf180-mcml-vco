#!/usr/bin/env python3
"""Best sustained PASS sample of every corner in the three survey records (issue #120).

    python3 survey_summary.py

Only rows with a sustained oscillation *and* verdict PASS count; a corner with
none at a supply is named, not filled from a failing row.  The survey steps are
too coarse to qualify a point.  Also prints the hot low/typical-resistor corners
that sustain an oscillation at codes 0 to 16, whatever their stress verdict.
"""

from __future__ import annotations

import re
from pathlib import Path

SIM = Path(__file__).resolve().parents[2]
BROAD = ("max-frequency-fingered-recentred", "20261231-165744-e4806b0")
RECORDS = (
    BROAD,
    ("max-frequency-fingered-recentred-high-codes", "20261231-172507-b87a120"),
    ("max-frequency-fingered-recentred-high-codes", "20261231-172508-b87a120"),
)


def rows(bench: str, record: str):
    header = None
    for line in (SIM / bench / "records" / f"{record}.md").read_text().splitlines():
        line = line.strip()
        if not line.startswith("|"):
            if header:
                return
            continue
        cells = [c.strip().strip("`") for c in re.split(r"(?<!\\)\|", line.strip("|"))]
        if header is None:
            if "verdict" in cells:
                header = cells
        elif not set(cells[0]) <= set("-: "):
            yield dict(zip(header, cells, strict=True))


def corner(row: dict) -> tuple[str, str, int, float]:
    return row["mos"], row["resistor"], int(row["temp (C)"]), float(row["supply (V)"])


def main() -> int:
    best: dict[tuple, float | None] = {}
    for bench, record in RECORDS:
        for row in rows(bench, record):
            best.setdefault(corner(row), None)
            if row["clk_sustained"] == "1" and row["verdict"] == "PASS":
                best[corner(row)] = max(best[corner(row)] or 0.0, float(row["clk_freq"]))
    for supply in (2.97, 3.3, 3.63):
        here = {c: f for c, f in best.items() if c[3] == supply}
        found = {c: f for c, f in here.items() if f is not None}
        low = min(found, key=found.get)
        missing = sorted(f"{m}/{r}/{t}C" for (m, r, t, _), f in here.items() if f is None)
        print(f"{supply:.2f} V: {len(found)}/{len(here)} corners have a sustained PASS sample; lowest of them "
              f"{found[low] / 1e9:.6f} GHz ({low[0]}/{low[1]}/{low[2]}C); none: {', '.join(missing) or '-'}")
    hot = {corner(r): False for r in rows(*BROAD) if int(r["temp (C)"]) == 125 and r["resistor"] != "res_ss"}
    for row in rows(*BROAD):
        if corner(row) in hot and int(row["load_code"]) <= 16 and row["clk_sustained"] == "1":
            hot[corner(row)] = True
    print(f"hot low/typical-resistor corners sustaining at a sampled code 0..16: {sum(hot.values())}/{len(hot)}")
    print("typical/res_typical/3.30 V at code 0:", any(
        corner(r) == ("typical", "res_typical", 125, 3.3) and r["load_code"] == "0" and r["clk_sustained"] == "1"
        for r in rows(*BROAD)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
