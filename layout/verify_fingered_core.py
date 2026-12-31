#!/usr/bin/env python3
"""DRC, extraction and LVS of the drawn fingered ring at the pinned ``klt`` (issue #120).

Writes, under ``layout/fingered-core/``: the GDS (``draw_fingered_core.py``),
the LVS reference read from the re-centred netlist's cards, the
``klt drc`` / ``extract`` / ``extract --parasitics`` / ``lvs`` reports, the
extracted netlist renamed for ngspice (the bench DUT) with its name map, the
DUT's stress device table and a manifest of sha256s.

    KLT=.venv/bin/klt .venv/bin/python layout/verify_fingered_core.py
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract_upstream as eu  # noqa: E402
import draw_fingered_core as dc  # noqa: E402
from export_netlist import evaluate  # noqa: E402
from recentre_netlist import NETLIST, SIZES, TOP  # noqa: E402

OUT = HERE / "fingered-core"
REL = Path("layout/fingered-core")
DUT = "vco_core_fingered.extracted.spice"
REF_TOP = TOP + "_ref"


BITS = 5
MOS_KEYS = {"L", "W", "nf", "ad", "as", "pd", "ps", "nrd", "nrs", "sa", "sb", "sd", "m"}
RES_KEYS = {"r_width", "r_length", "m"}


def _assignments(tokens: list[str], card: str) -> dict[str, str]:
    """``key=value`` tokens as a dict; anything else, or a repeated key, is rejected."""
    keys: dict[str, str] = {}
    for token in tokens:
        name, sep, value = token.partition("=")
        if not sep or name in keys:
            raise ValueError(f"cannot represent {token!r} on card: {card}")
        keys[name] = value
    return keys


def _bit_nets(tokens: list[str], card: str) -> list[int]:
    """The top-level bit each segment bit parameter of an instance card is bound to."""
    keys = _assignments(tokens, card)
    bound = []
    for k in range(BITS):
        value = keys.pop(f"vco_load_pfet_bit_{k}", "")
        match = re.fullmatch(r"\{vco_load_pfet_bit_([0-4])\}", value)
        if not match:
            raise ValueError(f"bit {k} is not bound to a top-level bit on card: {card}")
        bound.append(int(match[1]))
    if keys:
        raise ValueError(f"cannot represent parameters {sorted(keys)} on card: {card}")
    return bound


def reference(text: str | None = None) -> str:
    """The flat LVS reference, read from the re-centred netlist's own cards.

    Each ring instance of the segment subcircuit is flattened; its E sources are
    replaced by the block's bit pins (``b<k>``), following the instance's bit
    bindings.  MOS W/L and resistor r_width/r_length are the cards' expressions
    evaluated over the netlist's ``.param`` cards.  A card the flat reference
    cannot represent (a multiplicity other than 1, an unknown parameter or
    element) raises ``ValueError`` rather than being skipped.
    """
    text = NETLIST.read_text() if text is None else text
    params: dict[str, float] = {}
    subckts: dict[str, tuple[list[str], list[str]]] = {}
    current = None
    for card in re.sub(r"\n\+", " ", text).splitlines():
        tokens = card.split()
        if not tokens or tokens[0].startswith("*"):
            continue
        head = tokens[0].lower()
        if head == ".param" and current is None:
            name, expr = card.split(None, 1)[1].split("=", 1)
            params[name.strip()] = evaluate(expr, params)
        elif head == ".subckt":
            end = next((i for i, t in enumerate(tokens) if t.lower() == "params:"), len(tokens))
            current = tokens[1]
            subckts[current] = (tokens[2:end], [])
        elif head == ".ends":
            current = None
        elif current is not None:
            subckts[current][1].append(card)
        else:
            raise ValueError(f"cannot represent top-level card: {card}")

    segment = TOP.replace("_ring_", "_segment_")
    ports, body = subckts[segment]
    out = []
    for tag, card in zip("ab", subckts[TOP][1], strict=True):
        instance = card.split()
        at = 1 + len(ports)
        if not instance[0].lower().startswith("x") or instance[at:at + 1] != [segment]:
            raise ValueError(f"unexpected instance card: {card}")
        nets = dict(zip(ports, instance[1:at]))
        bound = _bit_nets(instance[at + 1:], card)
        sources = {}
        for element in body:
            if element[0].upper() == "E":
                match = re.fullmatch(r"E\S*\s+(\S+)\s+VSS\s+VDD\s+VSS\s+'vco_load_pfet_bit_([0-4])'",
                                     element.strip(), re.IGNORECASE)
                if not match or match[1] in sources:
                    raise ValueError(f"cannot represent source card: {element}")
                sources[match[1]] = f"b{bound[int(match[2])]}"
        nets.update(sources)
        for element in body:
            if element[0].upper() == "E":
                continue
            tokens = re.findall(r"[^\s=]+='[^']*'|\S+", element)
            at = next((i for i, t in enumerate(tokens) if t in eu.DEVICE_MODELS), None)
            if element[0].upper() != "X" or at is None:
                raise ValueError(f"cannot represent card: {element}")
            model = tokens[at]
            resistor = model == "ppolyf_u_1k"
            keys = _assignments(tokens[at + 1:], element)
            unknown = set(keys) - (RES_KEYS if resistor else MOS_KEYS)
            if unknown:
                raise ValueError(f"cannot represent parameters {sorted(unknown)} on card: {element}")
            if evaluate(keys.get("m", "1"), params) != 1:
                raise ValueError(f"cannot represent a multiplicity other than 1 on card: {element}")
            terminals = [nets.get(n, f"{n.replace('net', 'n')}{tag}") for n in tokens[1:at]]
            um = lambda key: evaluate(keys[key], params) * 1e6
            if resistor:
                sizes = f"r_length={um('r_length'):.6g}U r_width={um('r_width'):.6g}U"
            else:
                sizes = f"L={um('L'):.6g}U W={um('W'):.6g}U nf=1"
            out.append(f"{tokens[0]}{tag} {' '.join(terminals)} {model} {sizes}")
    pins = " ".join(dc.label(p) for p in dc.PINS)
    return "\n".join([
        f"* LVS reference for {TOP}. Generated by layout/verify_fingered_core.py -- do not edit by hand.",
        f".SUBCKT {REF_TOP} {pins}", *out, f".ENDS {REF_TOP}", ""])


def stress_devices(dut: str) -> list[dict]:
    """One stress entry per device of the DUT as the bench instantiates it (XVCO), plus the bias mirrors.

    A port of the DUT takes the bench's node name: VSS is ground, VDD the rail,
    every other port the node of the same name, and a bit pin its own source.
    """
    devices: list[dict] = []
    ports: dict[str, str] = {}
    for card in eu.read_cards(dut):
        tokens = card.tokens
        if tokens[0].upper() == ".SUBCKT":
            ports = {p.lower(): {"vss": "0", "vdd": "vdd"}.get(p.lower(), p.lower()) for p in tokens[2:]}
        if not tokens[0].upper().startswith("X"):
            continue
        at = next(i for i, t in enumerate(tokens) if t in eu.DEVICE_MODELS)
        name = tokens[0].lower()
        entry = {
            "name": name,
            "model": tokens[at],
            "role": f"{tokens[at]} of the extracted fingered ring",
            "terminals": [ports.get(t.lower(), f"xvco.{t.lower()}") for t in tokens[1:at]],
        }
        if tokens[at] == "ppolyf_u_1k":
            params = dict(t.split("=", 1) for t in tokens[at + 1:])
            entry["width_um"] = float(params["r_width"].rstrip("Uu"))
            entry["current_vector"] = f"@r.xvco.{name}.rt1[i]"
        devices.append(entry)
    table = json.loads((eu.REPO_ROOT / "design/netlist/vco_core_pfet_fingers.devices.json").read_text())
    return devices + [e for e in table if e["name"].startswith("xm_")]


def run_files(out: Path, tag: str) -> list[Path]:
    """The artifacts of one run: its tagged klt reports and the files it wrote under fixed names.

    A report of another run left in the directory is not an artifact of this one.
    """
    fixed = [f"{TOP}.gds", "lvs-reference.spice", "lvs-request.json", DUT,
             "vco_core_fingered.extracted.names.json", "vco_core_fingered.devices.json"]
    reports = [f"{tag}.{TOP}.{kind}" for kind in
               ("drc.json", "extract.json", "extract.spice", "lvs.json", "pex.json", "pex.spice")]
    return sorted(out / name for name in fixed + reports)


def manifest_problems(out: Path = OUT) -> list[str]:
    """Manifest entries that do not resolve beside it or do not match their digest."""
    recorded = json.loads((out / "manifest.json").read_text())["sha256"]
    problems = []
    for name, digest in recorded.items():
        if not (out / name).is_file():
            problems.append(f"{name}: listed in manifest.json but absent")
        elif eu.sha256_file(out / name) != digest:
            problems.append(f"{name}: sha256 differs from manifest.json")
    return problems


def request() -> dict:
    return {
        "schema": "klt.lvs.request/1",
        "engine": "klayout",
        "layout": {"file": f"{TOP}.gds", "deck": eu.DECK, "top": TOP,
                   "declared_pins": [dc.label(p) for p in dc.PINS], "rename_declared_pins": True},
        "reference": {"netlist": "lvs-reference.spice", "top": REF_TOP, "form": "subckt-call", "deck": eu.DECK},
        "options": {"combine_devices": True, "flatten_reference": True, "anchor_top_level_pins": True,
                    "compare_parameters": {"ppolyf_u_1k": ["L", "W"]}},
    }


def main() -> int:
    klt = eu.klt_command()
    pin = eu.load_pin()
    provenance = eu.check_build(eu.read_build(klt), eu.read_commands(klt), pin)
    pdk_root = eu.resolve_pdk(klt)
    OUT.mkdir(parents=True, exist_ok=True)
    sys.argv = [sys.argv[0], "--out", str(OUT)]
    dc.main()
    (OUT / "lvs-reference.spice").write_text(reference())
    (OUT / "lvs-request.json").write_text(json.dumps(request(), indent=2) + "\n")
    tag = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{provenance['klt_git_commit'][:7]}"
    rel = lambda kind: (REL / f"{tag}.{TOP}.{kind}").as_posix()
    gds = (REL / f"{TOP}.gds").as_posix()
    extract = [klt, "extract", "--deck", eu.DECK, "--pdk", eu.PDK_VARIANT, "--pdk-root", str(pdk_root)]
    codes = {
        "drc": eu._run([klt, "drc", "--deck", eu.DECK, "--format", "json", "-o", rel("drc.json"), gds]),
        "extract": eu._run(extract + ["--format", "json", "-o", rel("extract.spice"), gds],
                           eu.REPO_ROOT / rel("extract.json")),
        "pex": eu._run(extract + ["--parasitics", "--format", "json", "-o", rel("pex.spice"), gds],
                       eu.REPO_ROOT / rel("pex.json")),
        "lvs": eu._run([klt, "lvs", (REL / "lvs-request.json").as_posix(), "--format", "json",
                        "-o", rel("lvs.json")]),
    }
    pex_path = eu.REPO_ROOT / rel("pex.spice")
    lines, nets, instances = eu.rename_netlist(pex_path.read_text())
    header = [
        "* Parasitic-annotated netlist of the drawn fingered ring, renamed for ngspice.",
        f"* Source: {rel('pex.spice')}",
        f"* Generated by layout/verify_fingered_core.py -- do not edit by hand.",
        "* The design parameters of the netlist this layout implements, which the bias mirrors read.",
        *[card for card in NETLIST.read_text().splitlines() if card.startswith(".param ")],
    ]
    (OUT / DUT).write_text("\n".join(header + lines) + "\n")
    (OUT / "vco_core_fingered.extracted.names.json").write_text(
        json.dumps({"nets": nets, "instances": instances}, indent=2) + "\n")
    (OUT / "vco_core_fingered.devices.json").write_text(
        json.dumps(stress_devices("\n".join(lines) + "\n"), indent=1) + "\n")
    files = run_files(OUT, tag)
    manifest = {"tag": tag, "exit_codes": codes, "provenance": provenance, "sizes_um": SIZES,
                "sha256": {p.name: eu.sha256_file(p) for p in files}}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(tag, codes)
    return 0 if not any(codes.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
