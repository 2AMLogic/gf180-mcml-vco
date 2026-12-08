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
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR))

from harness import cli, corners, runner  # noqa: E402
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


def with_wiring_capacitance(dut: Path, factor: float) -> str:
    """The extracted netlist with every parasitic capacitor scaled by ``factor``;
    its series resistances and the substrate tie are as they are."""
    out = []
    for line in dut.read_text(encoding="utf-8").splitlines():
        token = line.split()
        if token and re.fullmatch(r"C\w+", token[0]) and len(token) == 4:
            token[3] = f"{float(token[3]) * factor:.9e}"
            line = " ".join(token)
        out.append(line)
    return "\n".join(out)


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
    args = parser.parse_args(argv)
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
