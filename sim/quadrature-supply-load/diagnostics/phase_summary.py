#!/usr/bin/env python3
"""The tables of sim/quadrature-supply-load/README.md (issue #63), read from
the committed records of the three quadrature benches. Writes nothing."""

from __future__ import annotations

import json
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
    ("worst sampled top-frequency corner: ss, max R, -40 C, 2.97 V", "ss_res_max_-40c_2.97v"),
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


def cell(values: dict[str, float], name: str, base: dict[str, float] | None = None) -> str:
    """A phase figure or its change, in degrees and ps."""
    if values["phase_valid"] != 1 or (base is not None and base["phase_valid"] != 1):
        return "-"
    deg, ps = values[name + "_deg"], values[name + "_ps"]
    if base is not None:
        deg -= base[name + "_deg"]
        ps -= base[name + "_ps"]
    return f"{deg:+.3f} ({ps:+.3f})"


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
            quad = f"{v['quad_phase_deg']:+.3f}" if v["phase_valid"] == 1 else "-"
            row(net, label, quad, *(cell(v, f) for f in FIGURES),
                f"{v['clk_vdiff_amp']:.3f} / {v['clkq_vdiff_amp']:.3f}",
                f"{v['clk_freq'] / 1e9:.4f}" if v["clk_freq"] > 0 else "-", f"`{record}`")

    print("\n## Effect of halving the time step (halved minus full)\n")
    table("Netlist", "Point", "Quadrature error, deg (ps)", "In-pair error A, deg (ps)",
          "In-pair error B, deg (ps)", "Record at the halved step")
    for net, data, tag in nets:
        for label, point in POINTS:
            _, v = data[(point + tag, False)]
            record, h = data[(point + tag, True)]
            row(net, label, *(cell(h, f, v) for f in FIGURES), f"`{record}`")

    print("\n## Negative control: 5 fF added to clk_0 (schematic)\n")
    table("Point", "Figure", "Unmodified, deg", "With 5 fF, deg", "Moved by, deg",
          "Halving the step moved the unmodified value by, deg")
    for label, point in POINTS:
        _, base = schematic[(point + "_skew_cap-0", False)]
        _, half = schematic[(point + "_skew_cap-0", True)]
        _, skew = schematic[(point + "_skew_cap-5f", False)]
        for f in FIGURES:
            k = f + "_deg"
            row(label, f, angle(base, k), angle(skew, k), angle(skew, k, base), angle(half, k, base))

    print("\n## Seeded NMOS local mismatch (schematic)\n")
    if not mismatch:
        print("No record yet.")
        return
    mismatch_tables(mismatch)


def angle(values: dict, key: str, base: dict | None = None) -> str:
    """An angle or its change, only when every operand has a phase figure."""
    if values["phase_valid"] != 1 or (base is not None and base["phase_valid"] != 1):
        return "-"
    return f"{values[key] - (base[key] if base is not None else 0):+.4f}"


def seed_of(point: str) -> int:
    return int(point.rsplit("-", 1)[1])


def verdicts(record: str) -> dict[str, str]:
    """``{point id: verdict}`` from the record's corner table (its first cell
    is the point id, its last the verdict, the stress checks included)."""
    text = (SIM_DIR / MISMATCH / "records" / f"{record}.md").read_text()
    return dict(re.findall(r"^\s*\| `([^`]+_mismatch_seed-\d+)` \|.*\| ([^|]+?) \|$", text, re.M))


def seeds_cell(seeds: list[int]) -> str:
    if not seeds:
        return "0"
    noun = "seed" if len(seeds) == 1 else "seeds"
    return f"{len(seeds)} ({noun} {', '.join(map(str, seeds))})"


def mismatch_tables(mismatch: dict) -> None:
    """One labelled set of tables per PVT point recorded: a seed names a
    sample only within its point, and points are never pooled."""
    points: dict[str, dict] = {}
    for (point, half), found in mismatch.items():
        pvt = point.rsplit("_mismatch_seed-", 1)[0]
        points.setdefault(pvt, {})[(point, half)] = found
    for pvt, samples in sorted(points.items()):
        print(f"\n### PVT point `{pvt}`\n")
        point_tables(samples)


def point_tables(mismatch: dict) -> None:
    """The tables of one PVT point's samples. A sample with no record, without a phase figure or with a
    verdict other than PASS is counted and named. Only a sample without a
    phase figure in either step is left out of the phase statistics, which
    need two samples; a figure that one step lacks prints as a dash. Raises
    if a record gives no verdict for a sample of its bundle, which presumes
    the bench's ``stress`` block: without it the last cell is not a verdict."""
    manifest = json.loads((SIM_DIR / MISMATCH / "testbench" / "tb.json").read_text())
    seeds = next(s for s in manifest["sweep"] if s["name"] == "mismatch_seed")
    requested = [int(s) for s in seeds["values"]]
    steps = {
        label: {seed_of(p): (r, p, v) for (p, half), (r, v) in mismatch.items() if half is flag}
        for label, flag in (("full", False), ("halved", True))
    }

    table("Time step", "Samples requested", "Measured", "Not measured",
          "Without a phase figure", "Verdict not PASS (stress check)", "Record")
    for label, samples in steps.items():
        records = sorted({r for r, _, _ in samples.values()})
        verdict = {r: verdicts(r) for r in records}
        unparsed = sorted(f"{r}: {p}" for r, p, _ in samples.values()
                          if not verdict[r].get(p, "").startswith(("PASS", "FAIL", "ERROR")))
        if unparsed:
            raise ValueError(f"no verdict parsed for {', '.join(unparsed)}")
        row(label, str(len(requested)), str(len(samples)),
            seeds_cell(sorted(set(requested) - set(samples))),
            seeds_cell(sorted(s for s, (_, _, v) in samples.items() if v.get("phase_valid") != 1)),
            seeds_cell(sorted(s for s, (r, p, _) in samples.items() if verdict[r][p] != "PASS")),
            ", ".join(f"`{r}`" for r in records) or "-")

    full, halved = steps["full"], steps["halved"]
    phased = {label: {s for s, (_, _, v) in samples.items() if v.get("phase_valid") == 1}
              for label, samples in steps.items()}
    used = sorted(phased["full"] & phased["halved"])
    if len(used) < 2:
        print(f"\nNo phase statistics: they need two samples with a phase figure at both steps. "
              f"With a phase figure: {len(phased['full'])} at the full step, "
              f"{len(phased['halved'])} at the halved step, {len(used)} at both.")
    else:
        statistics_table(full, halved, used)
    stress_table(full, halved)
    print(f"\nSeeds: {requested[0]} to {requested[-1]}; {len(used)} carry a phase figure at both steps.")


def statistics_table(full: dict, halved: dict, used: list[int]) -> None:
    print()
    table("Figure", "Unit", "Samples", "Mean", "Standard deviation", "Minimum", "Maximum",
          "Mean at halved step", "Standard deviation at halved step",
          "Largest per-seed change on halving")
    for f in FIGURES:
        for unit in ("deg", "ps"):
            k = f"{f}_{unit}"
            a = [full[s][2][k] for s in used]
            b = [halved[s][2][k] for s in used]
            row(f, unit, str(len(a)), f"{statistics.mean(a):+.3f}", f"{statistics.stdev(a):.3f}",
                f"{min(a):+.3f}", f"{max(a):+.3f}", f"{statistics.mean(b):+.3f}",
                f"{statistics.stdev(b):.3f}", f"{max(abs(x - y) for x, y in zip(a, b)):.4f}")


def stress_table(full: dict, halved: dict) -> None:
    names = sorted({k for samples in (full, halved) for _, _, v in samples.values()
                    for k in v if k.startswith("s_")})
    if not names:
        return
    print("\nLargest stress figure over the samples (V; ires in A), with the seed that printed it:\n")
    table("Device model and figure", "Full step", "Halved step")
    for name in names:
        cells = []
        for samples in (full, halved):
            found = [(v[name], s) for s, (_, _, v) in samples.items() if name in v]
            cells.append("{:.6g} (seed {})".format(*max(found)) if found else "-")
        row(f"`{name[2:]}`", *cells)


if __name__ == "__main__":
    main()
