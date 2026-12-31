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
change of each deck against the schematic's. Both frequencies must qualify
under the bench's sustained-oscillation rule to report a change. The successive
differences isolate the junction areas and the wiring capacitance. What remains
at ``no wiring C`` is the wiring's resistance and the devices as drawn.

A diagnostic, not a record: one point, single decks, and nothing written. The
evidence of the joined netlist is the bench's records, which its README reads.

Needs the PDK and ngspice. ``OMP_NUM_THREADS=1`` and ``set num_threads=1`` are
set for every deck, so the five run one core at a time.

With ``--by-group`` it attributes the wiring capacitance to groups of nets
instead (issue #62):

    python3 sim/max-frequency-joined/diagnostics/what_the_layout_costs.py \
        --by-group [--backend batch|local] [--workdir DIR] [--dry-run] [--capacity-wait SECONDS]

Every capacitor card of the extracted netlist belongs to exactly one group
(``GROUPS``, and ``coupling`` for a card between two nets), and the run stops
if one does not. At each of the two points of ``POINTS`` it runs the joined
netlist as extracted, with every group removed, with each group removed alone,
and with ``SLOPE_STEP_FF`` taken from and added to each group alone (the step
spread over the group's cards in proportion to their size). The decks go to the
batch fleet as one ``klt sim`` deck-list job with two workers, waiting
``--capacity-wait`` for fleet capacity; ``--corner``, ``--temperature``,
``--supply`` and ``--tail`` do not apply, and a toolchain that is not the
pinned one is refused before anything is submitted (``GF180_PDK_PATH`` names
the pinned tree). ``--dry-run`` stages the decks and has ``klt sim`` check the
request without launching it. A deck that does not meet the bench's
sustained-oscillation rule is printed as such with its amplitude, and every
deck is checked against the bench's ratings.

The run keeps ``EVIDENCE_FILENAME`` under ``--workdir``: every deck's
measurements as the harness parsed them, the rating checks each deck read
outside, and what ran them. A deck that did not run to ``ok`` is kept too, with
its message, and is never dropped for the others' sake. ``--from`` prints the
tables of a kept file, so the bench README's table is read from the copy
committed under ``diagnostics/wiring-groups/``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import namedtuple
from datetime import datetime, timezone
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR))

from harness import cli, corners, report, runner, toolchain  # noqa: E402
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
#: One PVT point: the corner's name, the temperature in degrees C, the supply
#: in V and the tail current set.
Point = namedtuple("Point", "corner temperature supply tail")
#: The two points ``--by-group`` runs at: the point of the five decks above,
#: and the worst corner of the joined netlist over every supply.
POINTS = (Point("tt", -40.0, 2.97, "812.7493u"), Point("ss_res_max", -40.0, 2.97, "2580.318u"))
#: The fleet job: two workers, as the bench's records were taken; a per-deck
#: ceiling, a whole-job bound, and how long the submit waits for fleet capacity.
WORKERS = 2
DECK_TIMEOUT_S = 600
JOB_TIMEOUT_S = 3000
CAPACITY_WAIT_S = 600
#: What a ``--by-group`` run keeps under its ``--workdir``.
EVIDENCE_FILENAME = "wiring-groups.json"
#: The committed copies the bench README's table is read from (``--from``).
EVIDENCE_DIR = Path(__file__).resolve().parent / "wiring-groups"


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


def _refuse_drift(pdk) -> None:
    """Refuse a toolchain that is not the pinned one, as the harness CLI does
    before it simulates: a deck run at another PDK revision is not this
    bench's, and on the batch path that would cost a fleet job to learn."""
    drifts = toolchain.check(pdk.version, runner.ngspice_version(), sys.version.split()[0],
                             toolchain.load_pins(SIM_DIR))
    if drifts:
        raise SystemExit(toolchain.format_drifts(drifts))


def stage_decks(tb, pdk, variants: list[tuple[str, str]], workdir: Path, portable: bool) -> tuple[dict, dict]:
    """Under ``workdir``: the bench's fragment, one netlist per variant and, at
    each of ``POINTS``, one deck per variant -- the harness's composed deck with
    its DUT include pointing at that variant's netlist. ``({deck id: path},
    {deck id: (point, variant key)})``. ``portable`` names the PDK's files
    through ``$PDK_ROOT``, for the fleet."""
    workdir.mkdir(parents=True, exist_ok=True)
    shutil.copy(tb.include_path, workdir / tb.include_path.name)
    dut = Path(tb.dut_paths[0])
    netlists = {}
    for index, (key, text) in enumerate(variants):
        netlists[key] = f"{index:02d}-{_slug(key)}.spice"
        (workdir / netlists[key]).write_text(text + "\n", encoding="utf-8")
    decks, points = {}, {}
    for args in POINTS:
        point = _point(tb, args)
        composed = runner.compose_deck(tb, pdk, point, num_threads=1, portable_pdk=portable, staged_inputs=True)
        include = f'.include "{dut.name}"'
        if composed.count(include) != 1:
            raise SystemExit(f"the composed deck does not include {dut.name} exactly once")
        for key, _text in variants:
            deck_id = f"{_slug(args.corner)}-{netlists[key].removesuffix('.spice')}"
            path = workdir / f"{deck_id}.deck.spice"
            path.write_text(composed.replace(include, f'.include "{netlists[key]}"'), encoding="utf-8")
            decks[deck_id] = path
            points[deck_id] = (args, key)
    return decks, points


def _unit_text(out: Path, unit: dict) -> str:
    return "\n".join((out / unit[k]).read_text(errors="replace")
                     for k in ("stdout", "stderr") if unit.get(k) and (out / unit[k]).exists())


def _run_decks(decks: dict, pdk, workdir: Path, backend: str, dry_run: bool = False,
               capacity_wait_s: int = CAPACITY_WAIT_S) -> tuple[dict, str, dict]:
    """``({deck id: (output, exit code, seconds, note)}, where they ran, the
    report's environment)``. The exit code is ``None`` for a deck the run did
    not complete and ``note`` then says why; no deck is dropped, so one bad
    deck does not cost the run the others."""
    if backend == "local":
        outputs = {}
        for deck_id, path in decks.items():
            started = time.monotonic()
            proc = subprocess.run(["ngspice", "-b", str(path)], capture_output=True, text=True, timeout=900,
                                  cwd=path.parent, env={**os.environ, "OMP_NUM_THREADS": "1"}, check=False)
            outputs[deck_id] = (proc.stdout + "\n" + proc.stderr, proc.returncode, time.monotonic() - started, None)
        return outputs, "local ngspice", {"backend": "local", "engine_version": runner.ngspice_version()}
    entries = [{"id": deck_id, "deck": str(path), "timeout_s": DECK_TIMEOUT_S} for deck_id, path in decks.items()]
    request = runner._batch_request(entries, pdk, DECK_TIMEOUT_S, WORKERS, capacity_wait_s, "warn")
    request["batch"]["job_timeout_s"] = JOB_TIMEOUT_S
    request_path, out, report_path = workdir / "request.json", workdir / "out", workdir / "report.json"
    request_path.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
    proc = subprocess.run(
        ["klt", "sim", str(request_path), "--backend", "batch", "--wait-for-capacity", str(capacity_wait_s),
         *(["--dry-run"] if dry_run else []),
         "-o", str(out), "--report-out", str(report_path), "--format", "json"],
        capture_output=True, text=True, check=False)
    if proc.stderr.strip():
        print(proc.stderr.strip(), file=sys.stderr)
    if not report_path.exists():
        tail = [line for line in (proc.stdout + proc.stderr).strip().splitlines() if line.strip()][-1]
        raise SystemExit(f"klt sim wrote no report (exit {proc.returncode}); its output ends: {tail[:400]}")
    rep = json.loads(report_path.read_text(encoding="utf-8"))
    environment = rep.get("environment") or {}
    if dry_run:
        return {}, f"klt sim --dry-run, report status {rep.get('status')!r}", environment
    runner._check_worker_pdk(rep, pdk)
    units = {unit["id"]: unit for unit in rep.get("units", [])}
    outputs = {}
    for deck_id in decks:
        unit = units.get(deck_id)
        if unit is None:
            outputs[deck_id] = ("", None, 0.0, "absent from the klt sim report")
        elif unit.get("timed_out"):
            outputs[deck_id] = (_unit_text(out, unit), None, float(unit.get("duration_s") or 0.0),
                                f"ngspice timed out after {DECK_TIMEOUT_S} s")
        else:
            outputs[deck_id] = (_unit_text(out, unit), unit.get("exit_code"),
                                float(unit.get("duration_s") or 0.0), None)
    remote = environment.get("remote") or {}
    return outputs, f"klt sim batch job {remote.get('job_id', 'unknown')}", environment


def _frequency(result) -> float | None:
    """GHz of a sustained deck, else ``None``."""
    m = result.measurements
    return m["clk_freq"] / 1e9 if m["clk_sustained"] == 1 and m["clk_freq"] > 0 else None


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


def _evidence(dut: Path, groups: dict, points: dict, outputs: dict, where: str, environment: dict, pdk, tb) -> dict:
    """What a ``--by-group`` run keeps: per point and variant, the deck's
    status, message, measurements as the harness parsed them and the rating
    checks it read outside; and what ran them."""
    ratings = {name: spec for name, spec in tb.checks.items()
               if spec.get("min") is not None or spec.get("max") is not None}
    entries = []
    for args in POINTS:
        point = _point(tb, args)
        decks = {}
        for deck_id, (held, key) in points.items():
            if held != args:
                continue
            text, code, seconds, note = outputs.get(deck_id, ("", None, 0.0, "not run"))
            if code is None:
                deck = {"status": "error", "exit_code": None, "seconds": round(seconds, 3), "message": note,
                        "measurements": {}, "outside": {}}
            else:
                result = runner._evaluate_output(tb, point, text, code, seconds, {})
                deck = {
                    "status": result.status, "exit_code": code, "seconds": round(seconds, 3),
                    "message": result.message,
                    "measurements": {n: v for n, v in result.measurements.items() if math.isfinite(v)},
                    "outside": {f["measurement"]: f["value"] for f in report.evaluate_checks(ratings, [result], {})},
                }
            decks[key] = deck
        entries.append({"corner": args.corner, "temperature": args.temperature, "supply": args.supply,
                        "tail": args.tail, "corner_id": point.corner_id, "decks": decks})
    return {
        "_comment": [
            "What the layout costs by net group (issue #62): every deck that",
            "what_the_layout_costs.py --by-group ran, with its measurements as the harness",
            "parsed them from ngspice and the rating checks it read outside. A diagnostic,",
            "not a record: cited for no specification row. Do not edit; print its tables",
            "with --from <this file>.",
        ],
        "taken_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "netlist": {"file": dut.name, "sha256": hashlib.sha256(dut.read_bytes()).hexdigest()},
        "pdk": {"name": pdk.name, "variant": pdk.variant, "version": pdk.version},
        "slope_step_ff": SLOPE_STEP_FF,
        "ratings": len(ratings),
        "groups": groups,
        "where": where,
        "environment": environment,
        "points": entries,
    }


def _point_line(entry: dict) -> str:
    return f"{entry['corner']}, {entry['temperature']:g} C, {entry['supply']:g} V, tail current set {entry['tail']}"


def print_report(evidence: dict) -> int:
    """Print what ``--by-group`` prints of a run, from its evidence: at each
    point the group table, the ratings and the tail currents. A point with a
    deck that did not run to ``ok`` gets no table; each such deck is named
    with its message, and the return is 1."""
    groups = evidence["groups"]
    decks = [(entry, key, deck) for entry in evidence["points"] for key, deck in entry["decks"].items()]
    print(f"netlist {evidence['netlist']['file']} (extracted), sha256 {evidence['netlist']['sha256'][:16]}; "
          f"{len(decks)} decks, {evidence['where']}")
    for entry in evidence["points"]:
        print(f"\n#### {_point_line(entry)}\n")
        held = entry["decks"]
        if any(deck["status"] != "ok" for deck in held.values()):
            print(f"{sum(deck['status'] != 'ok' for deck in held.values())} of {len(held)} decks did not run "
                  "to ok: no table here.")
            continue
        results = {key: runner.PointResult(point=None, status=deck["status"], measurements=deck["measurements"])
                   for key, deck in held.items()}
        print(group_table(groups, results))
        outside: dict[tuple[str, str], list[str]] = {}
        for key, deck in held.items():
            for measurement, value in deck["outside"].items():
                outside.setdefault((measurement, f"{value:.6g}"), []).append(key)
        print(f"\nRatings: {evidence['ratings']} checks on each of {len(held)} decks, "
              f"{'all inside' if not outside else 'outside:'}")
        for (measurement, value), keys in sorted(outside.items()):
            print(f"- {measurement} = {value} on {len(keys)} deck(s)")
        tails = [deck["measurements"][f"loop_tail_{n}_current"] * 1e6 for deck in held.values() for n in (1, 2)]
        print(f"Tail delivered to a stage: {min(tails):.1f} to {max(tails):.1f} uA.")
    bad = [(f"{entry['corner']}, {key}", deck["message"]) for entry, key, deck in decks if deck["status"] != "ok"]
    for name, message in bad:
        print(f"deck {name}: {message}")
    return 1 if bad else 0


def by_group(backend: str, workdir: Path, dry_run: bool = False, capacity_wait_s: int = CAPACITY_WAIT_S) -> int:
    tb = cli.load(SIM_DIR / JOINED)
    pdk = find_pdk(SIM_DIR)
    _refuse_drift(pdk)
    dut = Path(tb.dut_paths[0])
    groups = capacitor_groups(dut)
    variants = group_variants(dut)
    decks, points = stage_decks(tb, pdk, variants, workdir, portable=backend == "batch")
    outputs, where, environment = _run_decks(decks, pdk, workdir, backend, dry_run, capacity_wait_s)
    if dry_run:
        print(f"{len(decks)} decks under {workdir}: {where}")
        return 0
    evidence = _evidence(dut, groups, points, outputs, where, environment, pdk, tb)
    path = workdir / EVIDENCE_FILENAME
    path.write_text(json.dumps(evidence, indent=1) + "\n", encoding="utf-8")
    code = print_report(evidence)
    print(f"\nevidence: {path}")
    return code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corner", default="tt")
    parser.add_argument("--temperature", type=float, default=-40.0)
    parser.add_argument("--supply", type=float, default=2.97)
    parser.add_argument("--tail", default="812.7493u")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--by-group", action="store_true", help="attribute the wiring capacitance to net groups")
    mode.add_argument("--from", dest="evidence", type=Path, metavar="EVIDENCE",
                      help="print the tables of a kept wiring-groups.json instead of running")
    parser.add_argument("--backend", choices=("batch", "local"), default="batch", help="for --by-group")
    parser.add_argument("--workdir", type=Path, help="for --by-group: keep the decks, the report and the evidence here")
    parser.add_argument("--dry-run", action="store_true",
                        help="for --by-group on batch: stage the decks and have klt sim check the request; launch nothing")
    parser.add_argument("--capacity-wait", type=int, default=CAPACITY_WAIT_S, metavar="SECONDS",
                        help="for --by-group on batch: how long to wait for fleet capacity (default %(default)s)")
    args = parser.parse_args(argv)
    if args.evidence is not None:
        return print_report(json.loads(args.evidence.read_text(encoding="utf-8")))
    if args.dry_run and (not args.by_group or args.backend != "batch"):
        parser.error("--dry-run is for --by-group on the batch backend")
    if args.by_group:
        if args.workdir:
            return by_group(args.backend, args.workdir.resolve(), args.dry_run, args.capacity_wait)
        print("no --workdir: the decks, the report and the evidence are not kept", file=sys.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            return by_group(args.backend, Path(tmp), args.dry_run, args.capacity_wait)
    pdk = find_pdk(SIM_DIR)
    joined, schematic = cli.load(SIM_DIR / JOINED), cli.load(SIM_DIR / SCHEMATIC)
    dut = Path(joined.dut_paths[0])
    schematic_point, joined_point = _point(schematic, args), _point(joined, args)
    schematic_deck = runner.compose_deck(schematic, pdk, schematic_point, num_threads=1)
    joined_deck = runner.compose_deck(joined, pdk, joined_point, num_threads=1)
    ring = next(p for p in re.findall(r'^\.include "([^"]+)"$', schematic_deck, re.M)
                if p.endswith("vco_core_supply_load.spice"))
    tile = next(p for p in re.findall(r'^\.include "([^"]+)"$', joined_deck, re.M)
                if p.endswith(dut.name))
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
            ("schematic", schematic, schematic_point, schematic_deck),
            ("schematic, tile areas", schematic, schematic_point,
             swap(schematic_deck, ring, schematic_with_tile_areas(Path(ring), dut))),
            ("joined", joined, joined_point, joined_deck),
            ("joined, no wiring C", joined, joined_point,
             swap(joined_deck, tile, with_wiring_capacitance(dut, REMOVED))),
            ("joined, half wiring C", joined, joined_point,
             swap(joined_deck, tile, with_wiring_capacitance(dut, 0.5))),
        ]
        decks = {}
        for index, (label, _, _, deck) in enumerate(variants):
            path = scratch / f"{index}.spice"
            path.write_text(deck, encoding="utf-8")
            decks[label] = path
        outputs, _, _ = _run_decks(decks, pdk, scratch, "local")
        results = {}
        for label, tb, point, _ in variants:
            text, code, seconds, _ = outputs[label]
            result = runner._evaluate_output(tb, point, text, code, seconds, {})
            if result.status != "ok":
                raise SystemExit(f"{label}: {result.message}")
            results[label] = result
    base = _frequency(results["schematic"])
    print(f"{args.corner}, {args.temperature:g} C, {args.supply:g} V, tail current set {args.tail}: one deck "
          "each, local ngspice, qualified frequency at the take-off pair")
    print("| Deck | Frequency (GHz) | Against the schematic | Amplitude at the take-off pair (V) | "
          "Tail delivered to a stage (uA) |")
    print("|---|---|---|---|---|")
    for label, result in results.items():
        ghz = _frequency(result)
        change = "--" if ghz is None or base is None else f"{100 * (ghz - base) / base:+.1f} %"
        m = result.measurements
        tail_ua = (m["loop_tail_1_current"] + m["loop_tail_2_current"]) / 2 * 1e6
        print(f"| {label} | {_cell(result)} | {change} | {m['clk_vdiff_amp']:.3f} | {tail_ua:.1f} |")
    return 0


def _point(tb, args):
    """The grid point of a bench at the corner, temperature, supply and tail level named."""
    return next(p for p in cli._grid(tb, corners.resolve_corners([args.corner]))
                if p.temp_c == args.temperature and p.vdd == args.supply
                and p.corner_id.endswith(f"tail_current-{args.tail}"))


if __name__ == "__main__":
    sys.exit(main())
