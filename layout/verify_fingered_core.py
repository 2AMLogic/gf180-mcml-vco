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
import export_netlist as en  # noqa: E402
from recentre_netlist import NETLIST, SIZES, TOP  # noqa: E402
from toolchain_pin import check as check_toolchain  # noqa: E402

OUT = HERE / "fingered-core"
DUT = "vco_core_fingered.extracted.spice"
REF_TOP = TOP + "_ref"


BIT_PINS = tuple(f"b{k}" for k in range(len(en.BIT_PARAMS)))
# Positional interface of XVCO in the extracted frequency benches. VSS binds to node 0.
DUT_PINS = (
    "VDD", "VSS", *BIT_PINS, "clk_0", "clk_1", "clk_2", "clk_3",
    "stage1_out_n", "stage1_out_p", "stage2_out_n", "stage2_out_p", "tail_bias", "takeoff_tail_bias",
)
MOS_KEYS = {"l", "w", "nf", "ad", "as", "pd", "ps", "nrd", "nrs", "sa", "sb", "sd", "m"}
RES_KEYS = {"r_width", "r_length", "m"}


def _assignments(tokens: tuple[str, ...], card: str) -> dict[str, str]:
    """Read unique SPICE name=value pairs, including quoted expressions."""
    keys: dict[str, str] = {}
    for token in tokens:
        name, sep, value = token.lower().partition("=")
        if not sep or not name or not value or name in keys:
            raise ValueError(f"cannot represent {token!r} on card: {card}")
        keys[name] = value
    return keys


def _device_reference(card: en.Card, params: dict[str, float]) -> str:
    tokens = card.tokens
    first_param = next((i for i, token in enumerate(tokens) if "=" in token), len(tokens))
    model = tokens[first_param - 1].lower()
    terminals = tokens[1:first_param - 1]
    if not tokens[0].lower().startswith("x") or len(terminals) != eu.DEVICE_MODELS.get(model):
        raise ValueError(f"cannot represent device card: {card.text}")

    resistor = model == "ppolyf_u_1k"
    keys = _assignments(tokens[first_param:], card.text)
    unknown = set(keys) - (RES_KEYS if resistor else MOS_KEYS)
    if unknown:
        raise ValueError(f"cannot represent parameters {sorted(unknown)} on card: {card.text}")
    if en.evaluate(keys.get("m", "1"), params) != 1:
        raise ValueError(f"cannot represent a multiplicity other than 1 on card: {card.text}")

    def um(key: str) -> str:
        return f"{en.evaluate(keys[key], params) * 1e6:.12g}U"

    if resistor:
        sizes = f"r_length={um('r_length')} r_width={um('r_width')}"
    else:
        # W is the total channel width in the gf180mcu subcircuit.
        sizes = f"L={um('l')} W={um('w')} nf=1"
    return " ".join((tokens[0], *terminals, model, sizes))


def _stage_reference(stage: en.Subckt, params: dict[str, float]) -> list[str]:
    """Expose each E source's output node as a formal pin in bit order."""
    devices = []
    outputs: dict[str, str] = {}
    used = {p.lower() for p in stage.ports} | {"0", "gnd"}
    for card in stage.cards:
        if card.kind == "comment":
            continue
        if card.tokens[0][0].lower() != "e":
            devices.append(_device_reference(card, params))
            continue
        match = re.fullmatch(r"E\S* (\S+) VSS VDD VSS '(vco_load_pfet_bit_[0-4])'", card.text, re.I)
        if not match:
            raise ValueError(f"cannot represent source card: {card.text}")
        node, bit = match[1].lower(), match[2].lower()
        if node in used or bit in outputs:
            raise ValueError(f"expected a distinct local bit-source output on card: {card.text}")
        outputs[bit] = node
        used.add(node)
    if set(outputs) != set(en.BIT_PARAMS):
        raise ValueError(f"{stage.name}: expected a source for each bit")
    pins = (*stage.ports, *(outputs[bit] for bit in en.BIT_PARAMS))
    return [f".SUBCKT {stage.name} {' '.join(pins)}", *devices, f".ENDS {stage.name}"]


def _stage_instance(card: en.Card, stage: en.Subckt) -> str:
    at = 1 + len(stage.ports)
    tokens = card.tokens
    if tokens[0][0].lower() != "x" or tokens[at:at + 1] != (stage.name,):
        raise ValueError(f"unexpected stage instance: {card.text}")
    nets = {port.lower(): net.lower() for port, net in zip(stage.ports, tokens[1:at], strict=True)}
    if nets.get("vdd") != "vdd" or nets.get("vss") != "vss":
        raise ValueError(f"bit sources must use the ring supply rails: {card.text}")
    if set(BIT_PINS).intersection(nets.values()):
        raise ValueError(f"a ring net collides with a physical bit pin: {card.text}")
    bindings = _assignments(tokens[at + 1:], card.text)
    if set(bindings) != set(en.BIT_PARAMS):
        raise ValueError(f"expected exactly the five bit bindings: {card.text}")
    physical_bits = dict(zip(("{" + bit + "}" for bit in en.BIT_PARAMS), BIT_PINS, strict=True))
    try:
        bits = [physical_bits[bindings[bit]] for bit in en.BIT_PARAMS]
    except KeyError as exc:
        raise ValueError(f"expected a direct top-level bit binding: {card.text}") from exc
    return " ".join((*tokens[:at], *bits, stage.name))


def reference(text: str | None = None) -> str:
    """Build a hierarchical LVS reference from the two schematic subcircuits.

    Let KLayout flatten the segment instances so SPICE local nodes keep their
    identity and scope. Only the five bit sources and their instance bindings
    are translated to extra ports. Device geometry uses global parameters.
    """
    text = NETLIST.read_text() if text is None else text
    outside, blocks = en.split_blocks(en.split_cards(text))
    params: dict[str, float] = {}
    for card in outside:
        if card.kind == "comment":
            continue
        if card.tokens[0].lower() != ".param":
            raise ValueError(f"cannot represent top-level card: {card.text}")
        for name, expr in _assignments(card.tokens[1:], card.text).items():
            if name in params or name in en.BIT_PARAMS:
                raise ValueError(f"ambiguous global parameter: {name}")
            params[name] = en.evaluate(expr, params)

    segment = TOP.replace("_ring_", "_segment_")
    by_name = {block.name: block for block in blocks}
    if len(blocks) != 2 or set(by_name) != {TOP, segment}:
        raise ValueError(f"expected the {TOP} and {segment} subcircuits")
    stage, ring = by_name[segment], by_name[TOP]
    for block in blocks:
        defaults = _assignments(block.params, block.name)
        if set(defaults) != set(en.BIT_PARAMS) or any(v not in ("0", "1") for v in defaults.values()):
            raise ValueError(f"{block.name}: expected only the five literal bit defaults, got {block.params}")
        if len({p.lower() for p in block.ports}) != len(block.ports) or any("=" in p for p in block.ports):
            raise ValueError(f"{block.name}: invalid formal ports {block.ports}")
    if tuple(p.lower() for p in ring.ports) != tuple(p.lower() for p in en.RING_PORTS):
        raise ValueError(f"{ring.name}: expected ports {en.RING_PORTS} in order, got {ring.ports}")

    stages = [card for card in ring.cards if card.kind != "comment"]
    if len(stages) != 2:
        raise ValueError(f"{ring.name}: expected two segment instances")
    return "\n".join([
        f"* LVS reference for {TOP}. Generated by layout/verify_fingered_core.py -- do not edit by hand.",
        *_stage_reference(stage, params),
        "",
        f".SUBCKT {REF_TOP} {' '.join(DUT_PINS)}",
        *(_stage_instance(card, stage) for card in stages),
        f".ENDS {REF_TOP}",
        "",
    ])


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
    reports = [f"{tag}.{TOP}.{kind}" for kind in eu.KINDS]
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
                   "declared_pins": list(DUT_PINS), "rename_declared_pins": True},
        "reference": {"netlist": "lvs-reference.spice", "top": REF_TOP, "form": "subckt-call", "deck": eu.DECK},
        "options": {"combine_devices": True, "flatten_reference": True, "anchor_top_level_pins": True,
                    "strict_top_level_pin_count": True, "compare_mos_flavour": True,
                    "compare_parameters": {"ppolyf_u_1k": ["L", "W"]}},
    }


def check_interface(text: str, source: Path) -> None:
    """Require the flat DUT's single subcircuit to match the bench call pin for pin."""
    headers = [card.tokens[1:] for card in eu.read_cards(text) if card.tokens[0].upper() == ".SUBCKT"]
    expected = (TOP, *DUT_PINS)
    if headers != [expected]:
        raise eu.ExtractionError(f"{source}: expected .SUBCKT {' '.join(expected)}, got {headers}")


def write_bench_files(out: Path, reports: dict[str, Path], netlist: Path = NETLIST) -> None:
    """Validate the two extracts and the converted DUT before writing the bench inputs."""
    # Ground and the PEX substrate are global in the simulator. A label on a
    # physical net must not give it one of those names in the bench DUT.
    connectivity = json.loads((eu.REPO_ROOT / reports["extract.json"]).read_text())
    for net in connectivity["nets"]:
        if eu.net_name(net["name"]).lower() in {"0", "gnd", "vsubs"}:
            raise eu.ExtractionError(f"physical net {net['name']!r} would bind to a global node in ngspice")

    raw = (eu.REPO_ROOT / reports["extract.spice"]).read_text()
    pex = (eu.REPO_ROOT / reports["pex.spice"]).read_text()
    check_interface(raw, reports["extract.spice"])
    check_interface(pex, reports["pex.spice"])
    lines, nets, instances = eu.rename_netlist(pex)
    header = [
        "* Parasitic-annotated netlist of the drawn fingered ring, renamed for ngspice.",
        f"* Source: {reports['pex.spice']}",
        "* Generated by layout/verify_fingered_core.py -- do not edit by hand.",
        "* The design parameters of the netlist this layout implements, which the bias mirrors read.",
        *[card for card in netlist.read_text().splitlines() if card.startswith(".param ")],
    ]
    dut = "\n".join(header + lines) + "\n"
    check_interface(dut, out / DUT)
    devices = stress_devices(dut)
    (out / DUT).write_text(dut)
    (out / "vco_core_fingered.extracted.names.json").write_text(
        json.dumps({"nets": nets, "instances": instances}, indent=2) + "\n")
    (out / "vco_core_fingered.devices.json").write_text(json.dumps(devices, indent=1) + "\n")


def verify_gds(out: Path, klt: str, pdk_root: Path, provenance: dict,
               netlist: Path = NETLIST, sizes: dict = SIZES) -> int:
    """Verify the GDS in out and publish the extracted DUT only after its checks pass."""
    out = out.resolve()
    (out / "lvs-reference.spice").write_text(reference(netlist.read_text()))
    (out / "lvs-request.json").write_text(json.dumps(request(), indent=2) + "\n")
    tag = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{provenance['klt_git_commit'][:7]}"
    # klt runs from the repository root. Keep the evidence paths relocatable.
    run_dir = out.relative_to(eu.REPO_ROOT) if out.is_relative_to(eu.REPO_ROOT) else out
    reports = {kind: run_dir / f"{tag}.{TOP}.{kind}" for kind in eu.KINDS}
    gds = (run_dir / f"{TOP}.gds").as_posix()
    extract = [klt, "extract", "--deck", eu.DECK, "--pdk", eu.PDK_VARIANT, "--pdk-root", str(pdk_root),
               "--pins", ",".join(DUT_PINS), "--rename-declared-pins", "--format", "json"]
    codes = {
        "drc": eu._run([klt, "drc", "--deck", eu.DECK, "--format", "json", "-o", str(reports["drc.json"]), gds]),
        "extract": eu._run(extract + ["-o", str(reports["extract.spice"]), gds],
                           eu.REPO_ROOT / reports["extract.json"]),
        "pex": eu._run(extract + ["--parasitics", "-o", str(reports["pex.spice"]), gds],
                       eu.REPO_ROOT / reports["pex.json"]),
        "lvs": eu._run([klt, "lvs", str(run_dir / "lvs-request.json"), "--format", "json",
                        "-o", str(reports["lvs.json"])]),
    }
    print(tag, codes)
    if any(codes.values()):
        return 1

    body = json.loads((eu.REPO_ROOT / reports["lvs.json"]).read_text())["body_verification"]
    if body["status"] != "verified":
        print(f"LVS body verification: {body}")
        return 1

    write_bench_files(out, reports, netlist)
    files = run_files(out, tag)
    manifest = {"tag": tag, "exit_codes": codes, "provenance": provenance, "sizes_um": sizes,
                "sha256": {p.name: eu.sha256_file(p) for p in files}}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return 0


def main() -> int:
    import draw_fingered_core as dc

    klt = eu.klt_command()
    provenance = check_toolchain(klt)
    pdk_root = eu.resolve_pdk(klt)
    dc.main(["--out", str(OUT)])
    return verify_gds(OUT, klt, pdk_root, provenance)


if __name__ == "__main__":
    raise SystemExit(main())
