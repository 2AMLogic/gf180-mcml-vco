#!/usr/bin/env python3
"""The tables of sim/quadrature-supply-load/README.md (issue #63), read from
the committed records of the three quadrature benches. Writes nothing."""

from __future__ import annotations

import re
import statistics
import sys
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR))

from harness.report import _bundle_measurements  # noqa: E402

SCHEMATIC = "quadrature-supply-load"
JOINED = "quadrature-joined"
MISMATCH = "quadrature-mismatch-supply-load"
FULL_STEP = 2.403846153
FIGURES = ("quad_err", "in_a_err", "in_b_err")
POINTS = (
    ("typical: tt, typical R, 25 C, 3.30 V", "tt_25c_3.30v"),
    ("worst corner: ss, max R, -40 C, 2.97 V", "ss_res_max_-40c_2.97v"),
)


def load(bench: str) -> dict[tuple[str, bool], tuple[str, dict[str, float]]]:
    """``{(point id, halved step): (record id, measurements)}``; a later
    record of the same point supersedes an earlier one."""
    found = {}
    for record in sorted((SIM_DIR / bench / "records").glob("*.md")):
        step = float(re.search(r"\*\*Maximum time step\*\*: ([\d.]+) ps", record.read_text())[1])
        bundle = SIM_DIR / bench / "corners" / record.stem
        for point, values in _bundle_measurements(bundle).items():
            found[(point, step < 0.75 * FULL_STEP)] = (record.stem, values)
    return found


def cell(values: dict[str, float], name: str) -> str:
    return f"{values[name + '_deg']:+.3f} ({values[name + '_ps']:+.3f})"


def table(*header: str) -> None:
    print("| " + " | ".join(header) + " |")
    print("|" + "---|" * len(header))


def row(*cells: str) -> None:
    print("| " + " | ".join(cells) + " |")


def main() -> None:
    schematic, joined, mismatch = load(SCHEMATIC), load(JOINED), load(MISMATCH)
    nets = (("schematic", schematic, "_skew_cap-0"), ("joined, extracted", joined, ""))

    print("## Errors at the manifest's time step\n")
    table("Netlist", "Point", "B - A (deg)", "Quadrature error, deg (ps)",
          "In-pair error A, deg (ps)", "In-pair error B, deg (ps)",
          "Amplitude A / B (V)", "Frequency (GHz)", "Record")
    for net, data, tag in nets:
        for label, point in POINTS:
            record, v = data[(point + tag, False)]
            row(net, label, f"{v['quad_phase_deg']:+.3f}", *(cell(v, f) for f in FIGURES),
                f"{v['clk_vdiff_amp']:.3f} / {v['clkq_vdiff_amp']:.3f}",
                f"{v['clk_freq'] / 1e9:.4f}", f"`{record}`")

    print("\n## Effect of halving the time step (halved minus full)\n")
    table("Netlist", "Point", "Quadrature error, deg (ps)", "In-pair error A, deg (ps)",
          "In-pair error B, deg (ps)", "Record at the halved step")
    for net, data, tag in nets:
        for label, point in POINTS:
            _, v = data[(point + tag, False)]
            record, h = data[(point + tag, True)]
            diff = {k: h[k] - v[k] for f in FIGURES for k in (f + "_deg", f + "_ps")}
            row(net, label, *(cell(diff, f) for f in FIGURES), f"`{record}`")

    print("\n## Negative control: 5 fF added to clk_0 (schematic)\n")
    table("Point", "Figure", "Unmodified, deg", "With 5 fF, deg", "Moved by, deg",
          "Halving the step moved the unmodified value by, deg")
    for label, point in POINTS:
        _, base = schematic[(point + "_skew_cap-0", False)]
        _, half = schematic[(point + "_skew_cap-0", True)]
        _, skew = schematic[(point + "_skew_cap-5f", False)]
        for f in FIGURES:
            k = f + "_deg"
            row(label, f, f"{base[k]:+.4f}", f"{skew[k]:+.4f}", f"{skew[k] - base[k]:+.4f}",
                f"{half[k] - base[k]:+.4f}")

    print("\n## Seeded NMOS local mismatch (schematic, typical point)\n")
    if not mismatch:
        print("No record yet.")
        return
    table("Figure", "Unit", "Samples", "Mean", "Standard deviation", "Minimum", "Maximum",
          "Mean at halved step", "Standard deviation at halved step",
          "Largest per-seed change on halving")
    full = {p: v for (p, half), (_, v) in mismatch.items() if not half}
    halved = {p: v for (p, half), (_, v) in mismatch.items() if half}
    assert full.keys() == halved.keys()
    assert all(v["phase_valid"] == 1 for v in (*full.values(), *halved.values()))
    for f in FIGURES:
        for unit in ("deg", "ps"):
            k = f"{f}_{unit}"
            a = [full[p][k] for p in sorted(full)]
            b = [halved[p][k] for p in sorted(full)]
            row(f, unit, str(len(a)), f"{statistics.mean(a):+.3f}", f"{statistics.stdev(a):.3f}",
                f"{min(a):+.3f}", f"{max(a):+.3f}", f"{statistics.mean(b):+.3f}",
                f"{statistics.stdev(b):.3f}", f"{max(abs(x - y) for x, y in zip(a, b)):.4f}")
    seeds = sorted(int(p.rsplit("-", 1)[1]) for p in full)
    records = sorted({r for r, _ in mismatch.values()})
    print(f"\nSeeds: {seeds[0]} to {seeds[-1]}, {len(set(seeds))} distinct values"
          f" ({'contiguous' if seeds == list(range(seeds[0], seeds[-1] + 1)) else seeds})."
          f" Records: {', '.join(f'`{r}`' for r in records)}.")


if __name__ == "__main__":
    main()
