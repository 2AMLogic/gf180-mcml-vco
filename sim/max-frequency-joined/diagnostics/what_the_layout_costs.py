#!/usr/bin/env python3
"""What the layout costs at one point, and where it is spent (issue #43).

    python3 sim/max-frequency-joined/diagnostics/what_the_layout_costs.py \
        [--corner tt] [--temperature -40] [--supply 2.97] [--tail 812.7493u]

Five single decks at one PVT point and one tail current, each run locally by
ngspice with one thread, all composed by the harness:

- ``schematic``: the schematic bench's own deck (``max-frequency-supply-load``);
- ``schematic, tile areas``: the same with every device's junction areas set to
  the tile's, summed over the extracted devices that take its place -- the
  tile draws the fingers as separate devices, each with its own diffusion,
  where the schematic shares them;
- ``joined``: the joined bench's own deck;
- ``joined, no wiring C``: the same with every parasitic capacitor of the
  extracted netlist scaled by 10^-6, the series resistances kept;
- ``joined, half wiring C``: the same scaled by one half.

For each it prints the frequency at the take-off pair, the differential
amplitude there and the loop tail current delivered to each stage, and the
change of each deck against the schematic's. The difference from one deck to
the next is what that difference alone costs at the point: the junction areas,
then the wiring's capacitance; what remains at ``no wiring C`` is the wiring's
resistance and the devices as drawn.

A diagnostic, not a record: one point, single decks, and nothing written. The
evidence of the joined netlist is the bench's records, which its README reads.

Needs the PDK and ngspice. ``OMP_NUM_THREADS=1`` and ``set num_threads=1`` are
set for every deck, so the five run one core at a time.

With ``--by-group`` it attributes the wiring capacitance to groups of nets
instead (issue #62):

    python3 sim/max-frequency-joined/diagnostics/what_the_layout_costs.py \
        --by-group [--backend batch|local]

Every capacitor card of the extracted netlist belongs to exactly one group
(``GROUPS``, and ``coupling`` for a card between two nets), and the run stops
if one does not. At each of the two points of ``POINTS`` it runs the joined
netlist as extracted, with every group removed, with each group removed alone,
and with ``SLOPE_STEP_FF`` taken from and added to each group alone (the step
spread over the group's cards in proportion to their size). The decks go to the
batch fleet as one ``klt sim`` deck-list job; ``--corner``, ``--temperature``,
``--supply`` and ``--tail`` do not apply. A deck that does not meet the bench's
sustained-oscillation rule is printed as such with its amplitude, and every
deck is checked against the bench's ratings.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR))

from harness import cli, corners, report, runner  # noqa: E402
from harness.pdk import find_pdk  # noqa: E402

JOINED = "max-frequency-joined"
SCHEMATIC = "max-frequency-supply-load"
#: The extracted devices that take each schematic device's place in a stage.
EQUIVALENTS = {
    "XM1": ("XM15", "XM16"), "XM2": ("XM17", "XM18"), "XM3": ("XM23",), "XM4": ("XM24",),
    "XM5": ("XM7", "XM8", "XM9", "XM10"), "XM6": ("XM1",), "XM7": ("XM2",), "XM8": ("XM5",),
}
#: The same devices of the other stage; their areas must be the first stage's.
OTHER_STAGE = {
    "XM15": "XM35", "XM16": "XM36", "XM17": "XM37", "XM18": "XM38", "XM23": "XM43", "XM24": "XM44",
    "XM7": "XM27", "XM8": "XM28", "XM9": "XM29", "XM10": "XM30", "XM1": "XM49", "XM2": "XM50", "XM5": "XM47",
}
_CARD = re.compile(r"(?m)^XM(\d) ([^\n]*?) ad='[^']*' as='[^']*' pd='[^']*' ps='[^']*'")


def _tile_areas(dut: Path) -> dict[str, tuple[str, str, str, str]]:
    """Per schematic device, the junction areas and perimeters of the
    extracted devices in its place, summed: ``ad as pd ps`` in metres. The
    same device of the other stage must carry the same values."""
    cards: dict[str, dict[str, str]] = {}
    for line in dut.read_text(encoding="utf-8").splitlines():
        token = line.split()
        if token and re.fullmatch(r"XM\d+", token[0]):
            cards[token[0]] = dict(t.split("=", 1) for t in token[6:] if "=" in t)
    scale = {"P": 1e-12, "U": 1e-6}

    def sides(card: dict[str, str]) -> list[float]:
        return [float(card[k][:-1]) * scale[card[k][-1]] for k in ("AS", "AD", "PS", "PD")]

    sums = {}
    for name, devices in EQUIVALENTS.items():
        total = [0.0, 0.0, 0.0, 0.0]
        for device in devices:
            here, there = sides(cards[device]), sides(cards[OTHER_STAGE[device]])
            if any(abs(a - b) > 1e-12 for a, b in zip(here, there, strict=True)):
                raise SystemExit(f"{device} and {OTHER_STAGE[device]} differ in their junction areas")
            total = [a + b for a, b in zip(total, here, strict=True)]
        sums[name] = tuple(f"{v:.6g}" for v in (total[1], total[0], total[3], total[2]))
    return sums


def schematic_with_tile_areas(ring: Path, dut: Path) -> str:
    """The schematic ring netlist with every device's junction areas and
    perimeters replaced by the tile's for that device."""
    sums = _tile_areas(dut)
    rewritten, count = [], 0
    for line in ring.read_text(encoding="utf-8").split("\n"):
        match = re.match(r"^XM(\d) ", line)
        if match and " ad='" in line:
            ad, as_, pd, ps = sums["XM" + match.group(1)]
            line, n = _CARD.subn(f"XM\\1 \\2 ad={ad} as={as_} pd={pd} ps={ps}", line)
            count += n
        rewritten.append(line)
    if count != len(EQUIVALENTS):
        raise SystemExit(f"rewrote {count} schematic devices, not {len(EQUIVALENTS)}")
    return "\n".join(rewritten)


#: The node every capacitance to ground goes to.
SUBSTRATE = "vsubs"
#: The nets whose capacitance to the substrate each group holds. A card between
#: two nets, neither of them the substrate, is ``COUPLING`` -- those that touch
#: GND or VDD included.
GROUPS = {
    "loop nodes": ("out_n", "out_p", "out_n_1", "out_p_1"),
    "loop common sources": ("net_11", "net_15"),
    "take-off pins": ("clk_0_n", "clk_0_p", "clk_1_n", "clk_1_p"),
    "take-off common sources": ("net_7", "net_18"),
    "bias lines": ("tail_bias", "takeoff_tail_bias"),
    "supplies": ("GND", "VDD"),
    "unused pins": tuple(f"{pin}__par" for pin in (
        "ua_6_", "ua_7_", "rst_n", "clk", "ena",
        *(f"ui_in_{k}_" for k in range(8)), *(f"uio_in_{k}_" for k in range(8)))),
}
COUPLING = "coupling"
ALL_GROUPS = (*GROUPS, COUPLING)
#: The factor that removes a capacitor and keeps its card.
REMOVED = 1e-6
#: The capacitance taken from, and added to, one group for its slope.
SLOPE_STEP_FF = 1.0
#: The two points: corner, temperature, supply, tail current set.
POINTS = (("tt", -40.0, 2.97, "812.7493u"), ("ss_res_max", -40.0, 2.97, "2580.318u"))


def capacitor_groups(dut: Path) -> dict[str, dict[str, float]]:
    """``{group: {card name: farads}}`` over every capacitor card of ``dut``.
    Stops if a card is in no group or in more than one, or a name repeats."""
    groups: dict[str, dict[str, float]] = {name: {} for name in ALL_GROUPS}
    seen: set[str] = set()
    for line in dut.read_text(encoding="utf-8").splitlines():
        token = line.split()
        if not token or token[0][0] not in "cC":
            continue
        if len(token) != 4:
            raise SystemExit(f"capacitor card not of the form name, node, node, farads: {line}")
        name, a, b, value = token
        if name in seen:
            raise SystemExit(f"capacitor {name} is counted twice: two cards carry its name")
        seen.add(name)
        if SUBSTRATE in (a, b):
            net = b if a == SUBSTRATE else a
            found = [group for group, nets in GROUPS.items() if net in nets]
        else:
            found = [COUPLING]
        if len(found) != 1:
            raise SystemExit(f"capacitor {name} ({a} to {b}) is in {len(found)} groups {found}, not exactly one")
        groups[found[0]][name] = float(value)
    return groups


def with_wiring_capacitance(dut: Path, factor: float, group: str | None = None) -> str:
    """The extracted netlist with every parasitic capacitor, or those of one
    ``group``, scaled by ``factor``; its series resistances, the substrate tie
    and every other capacitor are as they are."""
    names = None
    if group is not None:
        groups = capacitor_groups(dut)
        if not groups.get(group):
            raise SystemExit(f"group {group!r} holds no capacitor; nothing to scale")
        names = set(groups[group])
    out = []
    for line in dut.read_text(encoding="utf-8").splitlines():
        token = line.split()
        if token and re.fullmatch(r"C\w+", token[0]) and len(token) == 4 and (names is None or token[0] in names):
            token[3] = f"{float(token[3]) * factor:.9e}"
            line = " ".join(token)
        out.append(line)
    return "\n".join(out)


def group_variants(dut: Path) -> list[tuple[str, str]]:
    """``(key, netlist text)`` of every variant ``--by-group`` runs at a point."""
    groups = capacitor_groups(dut)
    empty = [name for name, held in groups.items() if not held]
    if empty:
        raise SystemExit(f"group(s) with no capacitor: {', '.join(empty)}")
    variants = [("as extracted", dut.read_text(encoding="utf-8")),
                ("all removed", with_wiring_capacitance(dut, REMOVED))]
    for name, held in groups.items():
        total_ff = sum(held.values()) * 1e15
        if total_ff <= SLOPE_STEP_FF:
            raise SystemExit(f"group {name!r} holds {total_ff:.3f} fF, not more than the slope step")
        for kind, factor in (("removed", REMOVED), ("less", 1 - SLOPE_STEP_FF / total_ff),
                             ("more", 1 + SLOPE_STEP_FF / total_ff)):
            variants.append((f"{name}: {kind}", with_wiring_capacitance(dut, factor, name)))
    return variants


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-")


def _run_decks(decks: list[tuple[str, Path]], pdk, workdir: Path, backend: str) -> tuple[dict, str]:
    """``({deck id: (output, exit code)}, where they ran)``."""
    if backend == "local":
        outputs = {}
        for deck_id, path in decks:
            proc = subprocess.run(["ngspice", "-b", str(path)], capture_output=True, text=True, timeout=900,
                                  cwd=path.parent, env={**os.environ, "OMP_NUM_THREADS": "1"}, check=False)
            outputs[deck_id] = (proc.stdout + "\n" + proc.stderr, proc.returncode)
        return outputs, "local ngspice"
    entries = [{"id": deck_id, "deck": str(path), "timeout_s": 600} for deck_id, path in decks]
    request = runner._batch_request(entries, pdk, 600, 2, 600, "warn")
    request["batch"]["job_timeout_s"] = 3000
    request_path, out, report_path = workdir / "request.json", workdir / "out", workdir / "report.json"
    request_path.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
    proc = subprocess.run(["klt", "sim", str(request_path), "--backend", "batch", "--wait-for-capacity", "600",
                           "-o", str(out), "--report-out", str(report_path), "--format", "json"],
                          capture_output=True, text=True, check=False)
    if not report_path.exists():
        raise SystemExit(f"klt sim wrote no report (exit {proc.returncode}): {(proc.stderr or proc.stdout).strip()}")
    rep = json.loads(report_path.read_text(encoding="utf-8"))
    runner._check_worker_pdk(rep, pdk)
    units = {unit["id"]: unit for unit in rep.get("units", [])}
    outputs = {}
    for deck_id, _path in decks:
        unit = units.get(deck_id)
        if unit is None or unit.get("timed_out"):
            raise SystemExit(f"deck {deck_id} is absent from the report or timed out")
        text = "\n".join((out / unit[k]).read_text(errors="replace")
                         for k in ("stdout", "stderr") if unit.get(k) and (out / unit[k]).exists())
        outputs[deck_id] = (text, unit.get("exit_code"))
    remote = (rep.get("environment") or {}).get("remote") or {}
    return outputs, f"klt sim batch job {remote.get('job_id', 'unknown')}"


def _frequency(result) -> float | None:
    """GHz of a sustained deck, else ``None``."""
    m = result.measurements
    return m["clk_freq"] / 1e9 if m["clk_sustained"] == 1 else None


def _cell(result) -> str:
    ghz = _frequency(result)
    return f"{ghz:.4f}" if ghz is not None else f"not sustained ({result.measurements['clk_vdiff_amp']:.3g} V)"


def group_table(groups: dict[str, dict[str, float]], results: dict) -> str:
    """The table of one point from ``{variant key: PointResult}``, then the
    sum of the separate removals against the removal of all."""
    base = _frequency(results["as extracted"])
    total = _frequency(results["all removed"])

    def change(ghz):
        return "--" if ghz is None or base is None else f"{1e3 * (ghz - base):+.1f}"

    def row(label, cards, farads, result, slope="--"):
        return (f"| {label} | {cards} | {farads * 1e15:.3f} | {_cell(result)} | {change(_frequency(result))} | "
                f"{result.measurements['clk_vdiff_amp']:.3f} | {slope} |")

    lines = [f"| Group removed | Cards | Capacitance (fF) | Frequency (GHz) | Against joined (MHz) | "
             f"Amplitude (V) | Slope (MHz gained per fF removed, +-{SLOPE_STEP_FF:g} fF) |",
             "|---|---|---|---|---|---|---|",
             row("none (as extracted)", 0, 0.0, results["as extracted"])]
    gains = []
    for name, held in groups.items():
        less, more = _frequency(results[f"{name}: less"]), _frequency(results[f"{name}: more"])
        slope = "--" if less is None or more is None else f"{1e3 * (less - more) / (2 * SLOPE_STEP_FF):+.2f}"
        removed = results[f"{name}: removed"]
        lines.append(row(name, len(held), sum(held.values()), removed, slope))
        gains.append(None if _frequency(removed) is None or base is None else _frequency(removed) - base)
    lines.append(row("all", sum(map(len, groups.values())), sum(sum(h.values()) for h in groups.values()),
                     results["all removed"]))
    if total is not None and base is not None and None not in gains:
        alone, together = 1e3 * sum(gains), 1e3 * (total - base)
        lines.append(f"\nThe separate removals add to {alone:+.1f} MHz; removing all gives {together:+.1f} MHz; "
                     f"all minus the sum is {together - alone:+.1f} MHz.")
    else:
        lines.append("\nThe separate removals are not summed: a deck did not sustain.")
    return "\n".join(lines)


def by_group(backend: str, workdir: Path) -> int:
    pdk = find_pdk(SIM_DIR)
    tb = cli.load(JOINED)
    dut = Path(tb.dut_paths[0])
    groups = capacitor_groups(dut)
    variants = group_variants(dut)
    workdir.mkdir(parents=True, exist_ok=True)
    shutil.copy(tb.include_path, workdir / tb.include_path.name)
    netlists = {}
    for index, (key, text) in enumerate(variants):
        netlists[key] = f"{index:02d}-{_slug(key)}.spice"
        (workdir / netlists[key]).write_text(text + "\n", encoding="utf-8")
    decks, points = [], {}
    for args in POINTS:
        point = _point(tb, argparse.Namespace(corner=args[0], temperature=args[1], supply=args[2], tail=args[3]))
        composed = runner.compose_deck(tb, pdk, point, num_threads=1, portable_pdk=backend == "batch", staged_inputs=True)
        include = f'.include "{dut.name}"'
        if composed.count(include) != 1:
            raise SystemExit(f"the composed deck does not include {dut.name} exactly once")
        for key, _text in variants:
            deck_id = f"{_slug(args[0])}-{netlists[key].removesuffix('.spice')}"
            path = workdir / f"{deck_id}.deck.spice"
            path.write_text(composed.replace(include, f'.include "{netlists[key]}"'), encoding="utf-8")
            decks.append((deck_id, path))
            points[deck_id] = (args, key, point)
    outputs, where = _run_decks(decks, pdk, workdir, backend)
    results: dict[tuple, dict] = {}
    for deck_id, (output, code) in outputs.items():
        args, key, point = points[deck_id]
        result = runner._evaluate_output(tb, point, output, code, 0.0, {})
        if result.status != "ok":
            raise SystemExit(f"deck {deck_id}: {result.message}")
        results.setdefault(args, {})[key] = result
    print(f"netlist {dut.name} (extracted), sha256 {hashlib.sha256(dut.read_bytes()).hexdigest()[:16]}; "
          f"{len(decks)} decks, {where}")
    for args in POINTS:
        held = results[args]
        print(f"\n#### {args[0]}, {args[1]:g} C, {args[2]:g} V, tail current set {args[3]}\n")
        print(group_table(groups, held))
        outside: dict[tuple[str, str], list[str]] = {}
        for key, result in held.items():
            for failure in report.evaluate_checks(tb.checks, [result], {}, allow_unswept_axes=True):
                outside.setdefault((failure["measurement"], f"{failure['value']:.6g}"), []).append(key)
        print(f"\nRatings: {len(tb.checks)} checks on each of {len(held)} decks, "
              f"{'all inside' if not outside else 'outside:'}")
        for (measurement, value), keys in sorted(outside.items()):
            print(f"- {measurement} = {value} on {len(keys)} deck(s)")
        tails = [r.measurements[f"loop_tail_{n}_current"] * 1e6 for r in held.values() for n in (1, 2)]
        print(f"Tail delivered to a stage: {min(tails):.1f} to {max(tails):.1f} uA.")
    return 0


def _measure(text: str) -> dict:
    def value(key: str) -> float:
        found = re.search(rf"^{key}\s*=\s*([-+0-9.e]+)", text, re.M)
        if not found:
            raise SystemExit(f"ngspice printed no {key}; its output ends:\n{text[-800:]}")
        return float(found.group(1))

    span = value("h_clk_span")
    return {
        "ghz": 10 / span / 1e9,
        "amp": (value("h_clk_vhi") - value("h_clk_vlo")) / 2,
        "tail_ua": (value("m_loop_tail_1_current") + value("m_loop_tail_2_current")) / 2 * 1e6,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corner", default="tt")
    parser.add_argument("--temperature", type=float, default=-40.0)
    parser.add_argument("--supply", type=float, default=2.97)
    parser.add_argument("--tail", default="812.7493u")
    parser.add_argument("--by-group", action="store_true", help="attribute the wiring capacitance to net groups")
    parser.add_argument("--backend", choices=("batch", "local"), default="batch", help="for --by-group")
    parser.add_argument("--workdir", type=Path, help="for --by-group: keep the decks and report here")
    args = parser.parse_args(argv)
    if args.by_group:
        if args.workdir:
            return by_group(args.backend, args.workdir.resolve())
        with tempfile.TemporaryDirectory() as tmp:
            return by_group(args.backend, Path(tmp))
    pdk = find_pdk(SIM_DIR)
    joined, schematic = cli.load(JOINED), cli.load(SCHEMATIC)
    dut = Path(joined.dut_paths[0])
    decks = {}
    for label, tb in (("joined", joined), ("schematic", schematic)):
        decks[label] = runner.compose_deck(tb, pdk, _point(tb, args), num_threads=1)
    ring = next(p for p in re.findall(r'^\.include "([^"]+)"$', decks["schematic"], re.M)
                if p.endswith("vco_core_supply_load.spice"))
    tile = next(p for p in re.findall(r'^\.include "([^"]+)"$', decks["joined"], re.M)
                if p.endswith(dut.name))
    env = {**os.environ, "OMP_NUM_THREADS": "1"}
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)

        copies = 0

        def swap(deck: str, include: str, text: str) -> str:
            """``deck`` with a scratch copy of ``include`` holding ``text``, one copy per deck."""
            nonlocal copies
            copies += 1
            copy = scratch / f"{copies}-{Path(include).name}"
            copy.write_text(text, encoding="utf-8")
            return deck.replace(include, str(copy))

        variants = [
            ("schematic", decks["schematic"]),
            ("schematic, tile areas", swap(decks["schematic"], ring, schematic_with_tile_areas(Path(ring), dut))),
            ("joined", decks["joined"]),
            ("joined, no wiring C", swap(decks["joined"], tile, with_wiring_capacitance(dut, 1e-6))),
            ("joined, half wiring C", swap(decks["joined"], tile, with_wiring_capacitance(dut, 0.5))),
        ]
        results = {}
        for index, (label, deck) in enumerate(variants):
            path, out = scratch / f"{index}.spice", scratch / f"{index}.out"
            path.write_text(deck, encoding="utf-8")
            subprocess.run(["ngspice", "-b", "-o", str(out), str(path)],
                           capture_output=True, text=True, timeout=900, env=env, check=False)
            results[label] = _measure(out.read_text(encoding="utf-8"))
    base = results["schematic"]["ghz"]
    print(f"{args.corner}, {args.temperature:g} C, {args.supply:g} V, tail current set {args.tail}: one deck "
          "each, local ngspice, 10 averaged periods at the take-off pair")
    print("| Deck | Frequency (GHz) | Against the schematic | Amplitude at the take-off pair (V) | "
          "Tail delivered to a stage (uA) |")
    print("|---|---|---|---|---|")
    for label, _deck in variants:
        r = results[label]
        print(f"| {label} | {r['ghz']:.4f} | {100 * (r['ghz'] - base) / base:+.1f} % | {r['amp']:.3f} | "
              f"{r['tail_ua']:.1f} |")
    return 0


def _point(tb, args):
    """The grid point of a bench at the corner, temperature, supply and tail level named."""
    return next(p for p in cli._grid(tb, corners.resolve_corners([args.corner]))
                if p.temp_c == args.temperature and p.vdd == args.supply
                and p.corner_id.endswith(f"tail_current-{args.tail}"))


if __name__ == "__main__":
    sys.exit(main())
