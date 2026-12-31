#!/usr/bin/env python3
"""Extract a GDS at the pinned ``klt`` and record what it holds.

One command runs the whole layout-side flow on a GDS -- by default the
upstream ``upstream/gds/tt_um_mcml_vco.gds``, or the one ``--gds`` names, such
as the copy with its loop nodes joined (issue #43) -- with the klayout-tools
commit ``layout/toolchain.json`` pins, and writes every report under
``--out-dir``, by default ``layout/upstream-extraction/`` (issue #8):

- ``klt drc``: the curated gf180mcu deck against the GDS.
- ``klt extract``: devices and connectivity, once as the schematic-equivalent
  netlist and once with ``--parasitics`` (a lumped series R from each device
  terminal to its net, a ground capacitor per net, and a capacitor per
  vertical overlap between two nets).
- ``klt lvs``: the layout against a reference built here from
  ``design/netlist/vco_core_supply_load.spice`` -- the exported ring with its
  loop loads tied to the supply and no PMOS fingers, at its nominal
  parameters -- plus the upstream testbench's two bias mirrors, which the
  tile implements on-chip behind pins ``ua[1]`` and ``ua[0]``.
- the bench DUT: the parasitic-annotated netlist renamed for ngspice, card for
  card the same circuit. ``klt extract`` writes anonymous nets as ``\\$13``,
  disambiguated labels as ``out_n$1`` and merged labels as
  ``clk_0_n|ua[2]``; ngspice reads such a netlist, but its control language
  cannot name a node or an instance that holds ``$`` or ``|``, so the
  harness's measurements could not reach one. Every net and instance is
  renamed here, and the mapping is committed beside the DUT
  (``tt_um_mcml_vco.extracted.names.json``).

Nothing under ``upstream/`` is written. ``--check`` verifies the committed
set under ``--out-dir``: the derived files (the DUT, its name map, the LVS
reference and request) are rebuilt from the committed inputs -- the GDS the
manifest names among them -- and compared byte for byte, and every artifact is
compared with the sha256 ``manifest.json`` records; with the tools installed
each ``klt`` report is also re-hashed against its inputs through
``klt <command> --check``.

From the repository root::

    python3 layout/extract_upstream.py                 # run the flow; never overwrites
    python3 layout/extract_upstream.py --gds layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds \
        --out-dir layout/joined-loop-nodes             # the same flow on another GDS
    python3 layout/extract_upstream.py --check         # derived files and hashes only
    python3 layout/extract_upstream.py --check --require-tools
    python3 layout/extract_upstream.py --stress-block  # the bench's stress.devices, as JSON
    .venv/bin/python layout/extract_upstream.py --islands [--gds <gds>]  # the loop nodes' islands, as JSON

``KLT`` names the ``klt`` executable (default ``klt``); ``PDK_ROOT`` the PDK
install root (default: ``klt pdk find``). ``--islands`` reads the GDS with the
KLayout module of the pinned install (:func:`islands`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO_ROOT / "design"))
sys.path.insert(0, str(REPO_ROOT / "sim"))

import export_netlist as en  # noqa: E402
from harness.strict_json import no_duplicate_keys  # noqa: E402
from toolchain_pin import PinError, check_build, load_pin, read_build, read_commands  # noqa: E402

GDS = Path("upstream/gds/tt_um_mcml_vco.gds")
TOP = "tt_um_mcml_vco"
DECK = "gf180mcu"
PDK_VARIANT = "gf180mcuD"
RING_NETLIST = Path("design/netlist/vco_core_supply_load.spice")
OUT_DIR = Path("layout/upstream-extraction")
DUT_NAME = "tt_um_mcml_vco.extracted.spice"
NAMES_NAME = "tt_um_mcml_vco.extracted.names.json"
REFERENCE_NAME = "lvs-reference.spice"
REQUEST_NAME = "lvs-request.json"
MANIFEST_NAME = "manifest.json"
#: The bench whose `stress.devices` this script derives from the DUT.
BENCH_MANIFEST = Path("sim/max-frequency-extracted/testbench/tb.json")
REFERENCE_TOP = "tt_um_mcml_vco_ref"
#: How the bench instantiates the DUT; the stress block's node names start with it.
DUT_INSTANCE = "XDUT"

#: The tile's boundary nets as the bench and the LVS reference name them. A
#: layout net carrying every label of a row is renamed to the row's name.
PREFERRED_NETS = (
    (("GND", "VGND"), "GND"),
    (("VDD", "VDPWR"), "VDD"),
    (("ua[0]", "vco_takeoff_tail_bias"), "takeoff_tail_bias"),
    (("ua[1]", "vco_tail_bias"), "tail_bias"),
    (("clk_0_n", "ua[2]"), "clk_0_n"),
    (("clk_0_p", "ua[3]"), "clk_0_p"),
    (("clk_1_n", "ua[5]"), "clk_1_n"),
    (("clk_1_p", "ua[4]"), "clk_1_p"),
)

#: The pins the tile's circuit lives on, as the LVS request declares them.
DECLARED_PINS = (
    "VDD", "GND", "vco_tail_bias", "vco_takeoff_tail_bias",
    "clk_0_n", "clk_0_p", "clk_1_n", "clk_1_p",
)

#: Device subcircuits ``klt extract --pdk`` writes, and their terminal count.
DEVICE_MODELS = {"nfet_03v3": 4, "pfet_03v3": 4, "ppolyf_u_1k": 3}

#: The ports of ``vco_core_ring_supply_load`` on the tile's pins. The
#: schematic's clk_0 and clk_2 are stage 1's take-off pair, clk_1 and clk_3
#: stage 2's; the layout's clk_0_* and clk_1_* pair with them.
RING_PIN_MAP = {
    "VDD": "VDD",
    "VSS": "GND",
    "tail_bias": "vco_tail_bias",
    "takeoff_tail_bias": "vco_takeoff_tail_bias",
    "clk_0": "clk_0_p",
    "clk_1": "clk_1_p",
    "clk_2": "clk_0_n",
    "clk_3": "clk_1_n",
}

#: Where this tile's two stages lie in the top cell's frame (um): a device's
#: role in the stress block names the stage its position falls in.
STAGE_SPLIT_Y_UM = 28.0

KINDS = ("drc.json", "extract.json", "extract.spice", "pex.json", "pex.spice", "lvs.json")

_SUFFIX = re.compile(r"^(?P<base>.+?)(?P<suffix>__t\d+|__par)$")
_SAFE = re.compile(r"[^A-Za-z0-9_]")
_KLT_POSITION = re.compile(
    r"^\* device instance (?P<name>\S+) r0 \*1 (?P<x>-?[\d.]+),(?P<y>-?[\d.]+) ?(?P<kind>\S*)"
)
_DUT_POSITION = re.compile(r"^\* (?P<name>\S+) at \((?P<x>-?[\d.]+), (?P<y>-?[\d.]+)\) um(?P<kind>.*)$")


class ExtractionError(RuntimeError):
    """The flow cannot run, or a committed artifact is not what it records."""


@dataclass(frozen=True)
class Card:
    """One SPICE card with its continuation lines joined, and the comment
    ``klt extract`` wrote ahead of it (empty when there is none)."""

    text: str
    tokens: tuple[str, ...]
    comment: str = ""


def read_cards(text: str) -> list[Card]:
    """Every card of a SPICE file in order; a comment line attaches to the card after it."""
    cards: list[Card] = []
    pending = ""
    current: list[str] | None = None

    def flush(comment: str) -> None:
        joined = " ".join(current)
        cards.append(Card(joined, tuple(joined.split()), comment))

    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("*"):
            if current is not None:
                flush(pending)
                current = None
            pending = line
            continue
        if line.startswith("+"):
            if current is None:
                raise ExtractionError(f"a continuation line with no card before it: {line!r}")
            current.append(line[1:].strip())
            continue
        if current is not None:
            flush(pending)
        current, pending = [line.strip()], pending
    if current is not None:
        flush(pending)
    return cards


def _sanitize(name: str) -> str:
    return _SAFE.sub("_", name)


def base_net_name(original: str) -> str:
    """The ngspice name of an extracted net, before any ``__t`` or ``__par`` suffix."""
    labels = original.split("|")
    for required, name in PREFERRED_NETS:
        if all(label in labels for label in required):
            return name
    first = labels[0]
    if first.startswith("\\$"):
        return "net_" + first[2:]
    return _sanitize(first)


def net_name(original: str) -> str:
    match = _SUFFIX.match(original)
    if match:
        return base_net_name(match["base"]) + match["suffix"]
    return base_net_name(original)


def instance_name(original: str) -> str:
    """The ngspice name of an extracted instance: ``X$7`` becomes ``XM7``."""
    match = re.fullmatch(r"X\$(\d+)", original)
    if match:
        return f"XM{match.group(1)}"
    return _sanitize(original)


def rename_netlist(text: str) -> tuple[list[str], dict[str, str], dict[str, str]]:
    """The extracted cards with every net and instance renamed, and the two maps.

    The circuit is unchanged card for card; only names differ. A rename that
    would merge two nets, or two instances, is an error rather than a silent one.
    """
    nets: dict[str, str] = {}
    instances: dict[str, str] = {}
    # ngspice folds identifiers to lower case when it reads the deck.
    net_sources = {"vsubs": "vsubs", "0": "0"}
    instance_sources: dict[str, str] = {}
    out: list[str] = []

    def node(token: str) -> str:
        if token in ("vsubs", "0"):
            return token
        if token not in nets:
            name = net_name(token)
            previous = net_sources.setdefault(name.lower(), token)
            if previous != token:
                raise ExtractionError(f"the rename would merge nets {previous!r} and {token!r} as {name!r}")
            nets[token] = name
        return nets[token]

    def instance(token: str) -> str:
        name = instance_name(token)
        key = name.lower()
        if key in instance_sources:
            raise ExtractionError(f"duplicate ngspice instance {name!r} from {instance_sources[key]!r} and {token!r}")
        instance_sources[key] = token
        instances[token] = name
        return name

    for card in read_cards(text):
        word = card.tokens[0].upper()
        if word == ".SUBCKT":
            instance_sources.clear()
            out.append(".SUBCKT " + card.tokens[1] + " " + " ".join(node(t) for t in card.tokens[2:]))
        elif word == ".ENDS":
            out.append(".ENDS " + card.tokens[1])
        elif word == ".GLOBAL":
            out.append(card.text)
        elif card.tokens[0].startswith(("X", "x")):
            model_index = next((i for i, t in enumerate(card.tokens) if t in DEVICE_MODELS), None)
            if model_index is None:
                raise ExtractionError(f"a device card names no known model: {card.text!r}")
            terminals = card.tokens[1:model_index]
            if len(terminals) != DEVICE_MODELS[card.tokens[model_index]]:
                raise ExtractionError(
                    f"a device card has {len(terminals)} terminals: {card.text!r}"
                )
            new = instance(card.tokens[0])
            where = _device_position(card.comment)
            if where:
                out.append(f"* {card.tokens[0]} at {where}")
            out.append(" ".join([new, *(node(t) for t in terminals), *card.tokens[model_index:]]))
        elif card.tokens[0].startswith(("R", "r", "C", "c")):
            new = instance(card.tokens[0])
            out.append(" ".join([new, node(card.tokens[1]), node(card.tokens[2]), *card.tokens[3:]]))
        else:
            raise ExtractionError(f"an unexpected card in the extracted netlist: {card.text!r}")
    return out, nets, instances


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _shown(path: Path) -> str:
    """A path as a message names it: from the repository root when it lies under it."""
    return path.relative_to(REPO_ROOT).as_posix() if path.is_relative_to(REPO_ROOT) else path.name


def dut_files(pex_spice: Path, source_report: str, gds: Path = GDS) -> tuple[str, str]:
    """The bench DUT and its name map (JSON), from the parasitic-annotated netlist."""
    body, nets, instances = rename_netlist(pex_spice.read_text(encoding="utf-8"))
    source_sha = sha256_file(pex_spice)
    pins = _subckt_pins(pex_spice)
    header = [
        f"* {TOP}, extracted from {gds.as_posix()} with parasitics and renamed for ngspice.",
        "* Generated by layout/extract_upstream.py from the parasitic-annotated netlist beside",
        f"* {source_report} -- do not edit by hand; re-run the script instead.",
        f"* Source netlist sha256={source_sha}",
        "* The circuit is the extracted one, card for card: every device, its connectivity and",
        "* every parasitic R and C are as klt extract wrote them; only names differ, because",
        "* ngspice's control language cannot name a node or an instance holding '$' or '|'. An",
        "* anonymous net ($N) is net_N, a disambiguated label (out_n$1) is out_n_1, a merged",
        "* label (clk_0_n|ua[2]) takes the core's label, and a device X$N is XMN. Every mapping",
        f"* is in {NAMES_NAME}. The pins are the layout's: the circuit's, and the tile's unused",
        "* ones, which carry nothing but parasitics.",
        "* Pin order: " + " ".join(nets[p] for p in pins),
    ]
    names = {
        "source": source_report,
        "source_sha256": source_sha,
        "rules": {
            "nets": (
                "a net carrying every label of a PREFERRED_NETS row of layout/extract_upstream.py "
                "takes that row's name; any other takes its first label with every character "
                "outside [A-Za-z0-9_] replaced by '_', an anonymous \\$N becoming net_N; the __t<k> "
                "and __par suffixes klt extract adds to a net are kept"
            ),
            "instances": (
                "a device X$N becomes XMN; a parasitic element keeps klt extract's spelling with "
                "every character outside [A-Za-z0-9_] replaced by '_'"
            ),
        },
        "preferred": [{"labels": list(labels), "name": name} for labels, name in PREFERRED_NETS],
        "pin_order": [nets[p] for p in pins],
        "nets": dict(sorted(nets.items())),
        "instances": dict(sorted(instances.items())),
    }
    return (
        "\n".join(header + body) + "\n",
        json.dumps(names, indent=2, ensure_ascii=False) + "\n",
    )


def _subckt_pins(pex_spice: Path) -> list[str]:
    for card in read_cards(pex_spice.read_text(encoding="utf-8")):
        if card.tokens[0].upper() == ".SUBCKT" and card.tokens[1] == TOP:
            return list(card.tokens[2:])
    raise ExtractionError(f"{pex_spice}: no .SUBCKT {TOP}")


def _device_position(comment: str) -> str | None:
    """``klt extract``'s device comment as the DUT's: ``(x, y) um kind``."""
    match = _KLT_POSITION.match(comment)
    if not match:
        return None
    kind = f" {match['kind']}" if match["kind"] else ""
    return f"({match['x']}, {match['y']}) um{kind}"


def _position(card: Card) -> tuple[float, float] | None:
    match = _DUT_POSITION.match(card.comment)
    if not match:
        return None
    return float(match["x"]), float(match["y"])


def stress_devices(dut: str) -> list[dict]:
    """The bench's ``stress.devices`` entries: one per device of the DUT.

    Terminals are the device's own nodes inside the bench's instance of the
    DUT, the leg nets ``klt extract`` gave them included. A role states where
    the device lies in the tile and, where the netlist shows it, that nothing
    drives it.
    """
    devices: list[dict] = []
    prefix = DUT_INSTANCE.lower()
    for card in read_cards(dut):
        if not card.tokens[0].startswith(("X", "x")):
            continue
        name = card.tokens[0].lower()
        model_index = next(i for i, t in enumerate(card.tokens) if t in DEVICE_MODELS)
        model = card.tokens[model_index]
        terminals = card.tokens[1:model_index]
        params = dict(t.split("=", 1) for t in card.tokens[model_index + 1 :])
        position = _position(card)
        where = f"at ({position[0]:.2f}, {position[1]:.2f}) um" if position else "position unrecorded"
        stage = "stage 1" if position and position[1] < STAGE_SPLIT_Y_UM else "stage 2"
        notes: list[str] = []
        if model == "ppolyf_u_1k":
            width = float(params["r_width"].rstrip("Uu"))
            if terminals[0].startswith("GND") and terminals[1].startswith("GND"):
                notes.append("both ends at ground")
            devices.append({
                "name": name,
                "model": model,
                "role": f"{stage}: {model} W={width:g} L={float(params['r_length'].rstrip('Uu')):g} um, {where}"
                + (f"; {', '.join(notes)}" if notes else ""),
                "terminals": [f"{prefix}.{t}" for t in terminals],
                "width_um": width,
                "current_vector": f"@r.{prefix}.{name}.rt1[i]",
            })
            continue
        length = float(params["L"].rstrip("Uu"))
        width = float(params["W"].rstrip("Uu"))
        gate, source = terminals[1], terminals[2]
        if gate.startswith("GND") and source.startswith("GND"):
            notes.append("gate and source at ground")
        devices.append({
            "name": name,
            "model": model,
            "role": f"{stage}: {model} W={width:g} L={length:g} um, {where}"
            + (f"; {', '.join(notes)}" if notes else ""),
            "terminals": [f"{prefix}.{t}" for t in terminals],
        })
    return devices


#: The stream's wiring, as the gf180mcu deck numbers it: Metal1 34/0, Via1 35/0,
#: Metal2 36/0, Via2 38/0, Metal3 42/0, Via3 40/0, Metal4 46/0, with Contact
#: 33/0 down to Poly2 30/0. The core's node labels are texts on Metal1 pin.
WIRING = (("met1", 34, 0), ("via1", 35, 0), ("met2", 36, 0), ("via2", 38, 0),
          ("met3", 42, 0), ("via3", 40, 0), ("met4", 46, 0))
CONTACT = (33, 0)
POLY2 = (30, 0)
LABEL_LAYER = (34, 10)
#: The labels of the loop nodes, which the layout places on both sides of the
#: open it holds.
LOOP_LABELS = ("out_n", "out_p")


def islands(gds: Path = GDS) -> list[dict]:
    """The metal-1 under each ``out_n`` / ``out_p`` label of the GDS, and what
    reaches it: the conductors and vias connected to that metal-1, the
    labels that share them, and what merely lies over it.

    Read from the GDS alone, with the KLayout module of the pinned install,
    so that the extractor's ``split_net_labels`` can be checked against the
    geometry: an island here is a metal-1 shape with the label on it that no
    via-1 lifts off, so nothing above it connects to it.
    """
    try:
        import klayout.db as db
    except ImportError as exc:
        raise ExtractionError(
            "the islands check needs the klayout module: run it with the pinned install's python"
        ) from exc
    layout = db.Layout()
    layout.read(str(REPO_ROOT / gds))
    top = layout.top_cell()
    flat = layout.dup()
    cell = flat.cell(top.name)
    cell.flatten(-1)
    um = layout.dbu

    def region(layer: tuple[int, int]) -> "db.Region":
        return db.Region(cell.shapes(flat.find_layer(*layer)))

    wiring = {name: region((number, datatype)) for name, number, datatype in WIRING}
    merged = {name: shape.merged() for name, shape in wiring.items()}
    contact, poly2 = region(CONTACT), region(POLY2).merged()
    labels = []
    for shape in cell.shapes(flat.find_layer(*LABEL_LAYER)).each():
        if shape.is_text():
            position = shape.text.position()
            labels.append((shape.text.string, position.x * um, position.y * um))

    def under(x: float, y: float) -> "db.Region":
        point = db.Point(int(round(x / um)), int(round(y / um)))
        return merged["met1"].interacting(db.Region(db.Box(point, point).enlarged(1, 1)))

    found: list[dict] = []
    for name, x, y in labels:
        if name not in LOOP_LABELS:
            continue
        below = under(x, y)
        if below.count() != 1:
            raise ExtractionError(
                f"the {name} label at ({x:g}, {y:g}) um lies on {below.count()} metal-1 shapes, not one"
            )
        island = below[0]
        reached = {key: db.Region() for key in wiring}
        reached["met1"] = db.Region(island)
        reached_contact, reached_poly2 = db.Region(), db.Region()
        while True:
            before = sum(r.count() for r in reached.values()) + reached_contact.count() + reached_poly2.count()
            reached["via1"] |= wiring["via1"] & reached["met1"]
            reached["met2"] |= merged["met2"].interacting(reached["via1"])
            reached["via1"] |= wiring["via1"] & reached["met2"]
            reached["met1"] |= merged["met1"].interacting(reached["via1"])
            reached["via2"] |= wiring["via2"] & reached["met2"]
            reached["met3"] |= merged["met3"].interacting(reached["via2"])
            reached["via2"] |= wiring["via2"] & reached["met3"]
            reached["met2"] |= merged["met2"].interacting(reached["via2"])
            reached["via3"] |= wiring["via3"] & reached["met3"]
            reached["met4"] |= merged["met4"].interacting(reached["via3"])
            reached["via3"] |= wiring["via3"] & reached["met4"]
            reached_contact |= contact & reached["met1"]
            reached_poly2 |= poly2.interacting(reached_contact)
            after = sum(r.count() for r in reached.values()) + reached_contact.count() + reached_poly2.count()
            if after == before:
                break
        box = island.bbox()
        found.append({
            "label": name,
            "at_um": [round(x, 3), round(y, 3)],
            "met1_bbox_um": [round(box.left * um, 3), round(box.bottom * um, 3),
                             round(box.right * um, 3), round(box.top * um, 3)],
            "via1_on_island": int((wiring["via1"] & db.Region(island)).count()),
            "contact_on_island": int((contact & db.Region(island)).count()),
            "via2_over_island": not (wiring["via2"] & db.Region(island)).is_empty(),
            "met2_over_island": not (wiring["met2"] & db.Region(island)).is_empty(),
            "met3_over_island": not (wiring["met3"] & db.Region(island)).is_empty(),
            "connected": {key: int(shape.count()) for key, shape in reached.items()}
            | {"contact": int(reached_contact.count()), "poly2": int(reached_poly2.count())},
            "labels_on_net": sorted(f"{other}@({ox:g}, {oy:g})" for other, ox, oy in labels
                                    if not (under(ox, oy) & reached["met1"]).is_empty()),
        })
    return found


def _um(metres: float) -> str:
    return f"{metres * 1e6:.10g}U"


def lvs_reference(ring_text: str, gds: Path = GDS) -> str:
    """The LVS reference: the supply-load ring at its nominal parameters, plus
    the upstream testbench's two bias mirrors, on the tile's pins.

    Every size is evaluated to a literal by ``design/export_netlist.py``'s
    evaluator, because a layout carries geometry, not parameter expressions.
    The mirrors are the testbench's XM1 and XM2: a diode-connected device with
    the W, L and nf of the ring's loop-tail device on ``vco_tail_bias``, and
    one with the take-off tail's on ``vco_takeoff_tail_bias``.
    """
    env = en.nominal_env(en.committed_params(ring_text))
    lines: list[str] = []
    mirrors: dict[str, str] = {}
    for block in en.subckts_of(ring_text):
        lines.append(".SUBCKT " + block.name + (" " + " ".join(block.ports) if block.ports else ""))
        for card in block.cards:
            tokens = card.tokens
            prefix = tokens[0][:2].upper()
            if prefix not in ("XM", "XR"):
                if not tokens[0][:1].upper() == "X" and card.kind != "comment":
                    raise en.ExportError(f"not a device this reference carries: {card.text}")
                lines.append(card.text)
                continue
            count = 4 if prefix == "XM" else 3
            model = tokens[count + 1]
            own = dict(env)
            en._resolve_into(en._assignments(list(tokens[count + 2 :])), own)
            if prefix == "XM":
                literal = f"L={_um(own['l'])} W={_um(own['w'])} nf={int(own['nf'])}"
                gate = tokens[2]
                for bias, port in (("tail_bias", "vco_tail_bias"), ("takeoff_tail_bias", "vco_takeoff_tail_bias")):
                    if gate == bias and tokens[3] == "VSS":
                        mirrors[port] = f"{port} {port} GND GND {model} {literal}"
            else:
                literal = f"r_length={_um(own['r_length'])} r_width={_um(own['r_width'])}"
            lines.append(" ".join([tokens[0], *tokens[1 : count + 1], model, literal]))
        lines.append(".ENDS " + block.name)
        lines.append("")
    if set(mirrors) != {"vco_tail_bias", "vco_takeoff_tail_bias"}:
        raise en.ExportError("the ring netlist does not hold the two tail devices the mirrors copy")
    ring = next(b for b in en.subckts_of(ring_text) if b.name == "vco_core_ring_supply_load")
    if set(ring.ports) != set(RING_PIN_MAP):
        raise en.ExportError(f"{ring.name} ports {ring.ports} are not the ones this script maps")
    header = [
        f"* LVS reference for {gds.as_posix()}. Generated by layout/extract_upstream.py -- do not edit by hand.",
        "* Sources, sha256:",
        f"*   {RING_NETLIST}  sha256={hashlib.sha256(ring_text.encode()).hexdigest()}",
        "* The reference is the exported supply-load ring -- the loop load resistors tied to the",
        "* supply, no PMOS fingers -- at its nominal parameters, as design/export_netlist.py",
        "* evaluates them, plus the upstream testbench's two bias mirrors: a diode-connected device",
        "* with the W, L and nf of the ring's loop-tail device on vco_tail_bias (ua[1]) and one with",
        "* the take-off tail's on vco_takeoff_tail_bias (ua[0]). The tile implements both on-chip;",
        "* the committed netlist leaves them out as testbench elements.",
        "* The ring's ports on the tile's pins: "
        + ", ".join(f"{k} -> {v}" for k, v in RING_PIN_MAP.items()) + ".",
        f".SUBCKT {REFERENCE_TOP} " + " ".join(DECLARED_PINS),
        "X1 " + " ".join(RING_PIN_MAP[p] for p in ring.ports) + f" {ring.name}",
        "XM1 " + mirrors["vco_tail_bias"],
        "XM2 " + mirrors["vco_takeoff_tail_bias"],
        f".ENDS {REFERENCE_TOP}",
        "",
    ]
    return "\n".join(header + lines).rstrip("\n") + "\n"


def lvs_request(gds: str, reference: str) -> dict:
    """The ``klt lvs`` request document; paths are relative to the request file."""
    return {
        "schema": "klt.lvs.request/1",
        "engine": "klayout",
        "layout": {
            "file": gds,
            "deck": DECK,
            "top": TOP,
            "declared_pins": list(DECLARED_PINS),
            "rename_declared_pins": True,
        },
        "reference": {"netlist": reference, "top": REFERENCE_TOP, "form": "subckt-call", "deck": DECK},
        "hints": {
            "equivalent_pins": {
                REFERENCE_TOP: [["clk_0_p", "clk_0_n"], ["clk_1_p", "clk_1_n"]],
            }
        },
        "options": {
            "combine_devices": True,
            "flatten_reference": True,
            "anchor_top_level_pins": True,
        },
    }


def klt_command() -> str:
    return os.environ.get("KLT", "klt")


def resolve_pdk(klt: str) -> Path:
    """The PDK install root: ``PDK_ROOT``, else what ``klt pdk find`` resolves."""
    if os.environ.get("PDK_ROOT"):
        root = Path(os.environ["PDK_ROOT"])
        if not (root / PDK_VARIANT / "libs.tech" / "klayout").is_dir():
            raise ExtractionError(f"PDK_ROOT={root} holds no {PDK_VARIANT}/libs.tech/klayout")
        return root
    proc = subprocess.run(
        [klt, "pdk", "find", "--pdk", PDK_VARIANT, "--format", "json"],
        capture_output=True, text=True, timeout=120, check=False,
    )
    for stream in (proc.stdout, proc.stderr):
        if stream.strip().startswith("{"):
            report = json.loads(stream)
            if proc.returncode == 0 and report.get("root"):
                return Path(report["root"])
            break
    raise ExtractionError(
        f"cannot find the {PDK_VARIANT} PDK install: {(proc.stderr or proc.stdout).strip()[:300]}"
    )


def _run(argv: list[str], stdout_path: Path | None = None) -> int:
    """Run klt from the repository root. Its stdout is the JSON report when
    ``-o`` is not the report's path (``klt extract``), and an echo of the
    report when it is; either way it never reaches this script's stdout."""
    if stdout_path is None:
        return subprocess.run(
            argv, cwd=REPO_ROOT, stdout=subprocess.DEVNULL, check=False
        ).returncode
    with stdout_path.open("w", encoding="utf-8") as handle:
        return subprocess.run(argv, cwd=REPO_ROOT, stdout=handle, check=False).returncode


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def summaries(paths: dict[str, Path]) -> dict:
    """What each klt report says, for the manifest and the console."""
    drc = _load_json(paths["drc.json"])
    extract = _load_json(paths["extract.json"])
    pex = _load_json(paths["pex.json"])
    lvs = _load_json(paths["lvs.json"])
    parasitics = pex.get("parasitics") or {}
    return {
        "drc": {"status": drc.get("status"), "violation_count": drc.get("violation_count")},
        "extract": {
            "status": extract.get("status"),
            "device_counts": extract.get("device_counts"),
            "device_count": extract.get("device_count"),
            "net_count": extract.get("net_count"),
            "pin_count": extract.get("pin_count"),
            "split_net_labels": extract.get("split_net_labels"),
        },
        "parasitics": {
            "r_count": parasitics.get("r_count"),
            "c_count": parasitics.get("c_count"),
            "cc_count": parasitics.get("cc_count"),
            "total_resistance_ohm": parasitics.get("total_resistance_ohm"),
            "total_capacitance_ff": parasitics.get("total_capacitance_ff"),
            "total_coupling_capacitance_ff": parasitics.get("total_coupling_capacitance_ff"),
        },
        "lvs": {
            "status": lvs.get("status"),
            "mismatch_count": lvs.get("mismatch_count"),
            "error_count": lvs.get("error_count"),
            "category_counts": lvs.get("category_counts"),
            "counts": lvs.get("counts"),
        },
    }


def finish(
    out_dir: Path, paths: dict[str, Path], codes: dict[str, int], commands: dict[str, list[str]],
    provenance: dict, pdk: dict, gds: Path = GDS,
) -> dict:
    """Write the derived files and the manifest beside a report set klt has
    written; returns the manifest. The DUT, its name map, the LVS reference
    and the request are rebuilt here from the report set and the committed
    inputs, so they are whatever ``--check`` rebuilds."""
    relative = {kind: p.relative_to(REPO_ROOT).as_posix() for kind, p in paths.items()}
    ring_text = (REPO_ROOT / RING_NETLIST).read_text(encoding="utf-8")
    (out_dir / REFERENCE_NAME).write_text(lvs_reference(ring_text, gds), encoding="utf-8")
    request = lvs_request(os.path.relpath(REPO_ROOT / gds, out_dir), REFERENCE_NAME)
    (out_dir / REQUEST_NAME).write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
    dut, names = dut_files(paths["pex.spice"], relative["pex.spice"], gds)
    (out_dir / DUT_NAME).write_text(dut, encoding="utf-8")
    (out_dir / NAMES_NAME).write_text(names, encoding="utf-8")
    manifest = {
        "schema": "gf180-mcml-vco.layout-extraction/1",
        "generated_by": "layout/extract_upstream.py",
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "klt": provenance,
        "pdk": pdk,
        "inputs": {p.as_posix(): sha256_file(REPO_ROOT / p) for p in (gds, RING_NETLIST)},
        "reports": relative,
        "exit_codes": codes,
        "commands": {
            key: [c if not c.startswith("/") or i == 0 else "<pdk-root>" for i, c in enumerate(argv)]
            for key, argv in commands.items()
        },
        "derived": {
            REFERENCE_NAME: {"from": [RING_NETLIST.as_posix()]},
            REQUEST_NAME: {"from": [gds.as_posix(), REFERENCE_NAME]},
            DUT_NAME: {"from": [relative["pex.spice"]]},
            NAMES_NAME: {"from": [relative["pex.spice"]]},
        },
        "artifacts": {
            p.relative_to(REPO_ROOT).as_posix(): sha256_file(p)
            for p in (out_dir / REFERENCE_NAME, out_dir / REQUEST_NAME, out_dir / DUT_NAME,
                      out_dir / NAMES_NAME, *paths.values())
        },
        "summary": summaries(paths),
    }
    (out_dir / MANIFEST_NAME).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def run(klt: str, out_dir: Path, gds: Path = GDS) -> int:
    """Run the flow once: the four klt steps, then :func:`finish`."""
    pin = load_pin()
    provenance = check_build(read_build(klt), read_commands(klt), pin)
    pdk_root = resolve_pdk(klt)
    out_dir.mkdir(parents=True, exist_ok=True)
    tag = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{provenance['klt_git_commit'][:7]}"
    paths = {kind: out_dir / f"{tag}.{TOP}.{kind}" for kind in KINDS}
    if any(p.exists() for p in paths.values()):
        raise ExtractionError(f"a report of {tag} already exists; the flow never overwrites")
    relative = {kind: p.relative_to(REPO_ROOT).as_posix() for kind, p in paths.items()}
    commands = {
        "drc": [klt, "drc", "--deck", DECK, "--format", "json", "-o", relative["drc.json"], gds.as_posix()],
        "extract": [klt, "extract", "--deck", DECK, "--pdk", PDK_VARIANT, "--pdk-root", str(pdk_root),
                    "--format", "json", "-o", relative["extract.spice"], gds.as_posix()],
        "pex": [klt, "extract", "--deck", DECK, "--pdk", PDK_VARIANT, "--pdk-root", str(pdk_root),
                "--parasitics", "--format", "json", "-o", relative["pex.spice"], gds.as_posix()],
    }
    codes = {
        "drc": _run(commands["drc"]),
        "extract": _run(commands["extract"], paths["extract.json"]),
        "pex": _run(commands["pex"], paths["pex.json"]),
    }
    for kind in ("drc.json", "extract.json", "pex.json", "extract.spice", "pex.spice"):
        if not paths[kind].is_file():
            raise ExtractionError(f"klt wrote no {relative[kind]} (exit codes {codes})")
    for kind in ("extract", "pex"):
        report = _load_json(paths[f"{kind}.json"])
        if report.get("status") != "extracted":
            raise ExtractionError(f"klt extract did not extract {gds}: {report.get('error')}")
        if report.get("provenance", {}).get("klt_git_commit") != pin.last_verified_commit:
            raise ExtractionError("klt extract ran a build that is not the pin")

    (out_dir / REFERENCE_NAME).write_text(
        lvs_reference((REPO_ROOT / RING_NETLIST).read_text(encoding="utf-8"), gds), encoding="utf-8"
    )
    (out_dir / REQUEST_NAME).write_text(
        json.dumps(lvs_request(os.path.relpath(REPO_ROOT / gds, out_dir), REFERENCE_NAME), indent=2) + "\n",
        encoding="utf-8",
    )
    commands["lvs"] = [klt, "lvs", (out_dir / REQUEST_NAME).relative_to(REPO_ROOT).as_posix(),
                       "--format", "json", "-o", relative["lvs.json"]]
    codes["lvs"] = _run(commands["lvs"])
    if not paths["lvs.json"].is_file():
        raise ExtractionError(f"klt lvs wrote no report (exit {codes['lvs']})")
    lvs = _load_json(paths["lvs.json"])
    if "error" in lvs and lvs.get("status") is None:
        raise ExtractionError(f"klt lvs refused the request: {lvs['error']}")

    manifest = finish(
        out_dir, paths, codes, commands, provenance,
        {"variant": PDK_VARIANT, "root_scope": "external",
         "resolved_via": "PDK_ROOT" if os.environ.get("PDK_ROOT") else "klt pdk find"},
        gds,
    )
    print(json.dumps(manifest["summary"], indent=2))
    for kind, path in paths.items():
        print(f"{path.relative_to(REPO_ROOT).as_posix()}")
    print(f"{(out_dir / DUT_NAME).relative_to(REPO_ROOT).as_posix()}")
    return 0 if all(code == 0 for code in codes.values()) or codes["lvs"] == 3 else 1


def manifest_gds(manifest: dict) -> Path | None:
    """The GDS a manifest names among its inputs: the one that is not the ring netlist."""
    inputs = [Path(p) for p in manifest.get("inputs", {}) if Path(p) != RING_NETLIST]
    return inputs[0] if len(inputs) == 1 else None


def verify(out_dir: Path, with_tools: bool) -> list[str]:
    """Problems with the committed set under ``out_dir``; empty when it is consistent."""
    problems: list[str] = []
    manifest_path = out_dir / MANIFEST_NAME
    if not manifest_path.is_file():
        return [f"{manifest_path.relative_to(REPO_ROOT)}: no manifest; run layout/extract_upstream.py"]
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)
    except ValueError as exc:
        return [f"{manifest_path.relative_to(REPO_ROOT)}: {exc}"]
    for path, digest in sorted(manifest["inputs"].items()):
        file = REPO_ROOT / path
        if not file.is_file():
            problems.append(f"{path}: missing")
        elif sha256_file(file) != digest:
            problems.append(f"{path}: changed since the reports were written; re-run the flow")
    for path, digest in sorted(manifest["artifacts"].items()):
        file = REPO_ROOT / path
        if not file.is_file():
            problems.append(f"{path}: missing")
        elif sha256_file(file) != digest:
            problems.append(f"{path}: sha256 differs from manifest.json")
    try:
        pin = load_pin()
    except PinError as exc:
        problems.append(str(exc))
    else:
        written_by = (manifest.get("klt") or {}).get("klt_git_commit")
        if written_by != pin.last_verified_commit:
            problems.append(
                f"the reports were written by klt {str(written_by)[:7]} and the pin now names "
                f"{pin.last_verified_commit[:7]}; re-run the flow at the pin"
            )
    reports = manifest["reports"]
    gds = manifest_gds(manifest)
    if gds is None:
        problems.append(f"{manifest_path.relative_to(REPO_ROOT)}: names no GDS among its inputs")
    ring_file = REPO_ROOT / RING_NETLIST
    if ring_file.is_file() and gds is not None:
        want = lvs_reference(ring_file.read_text(encoding="utf-8"), gds)
        have = (out_dir / REFERENCE_NAME).read_text(encoding="utf-8") if (out_dir / REFERENCE_NAME).is_file() else None
        if have != want:
            problems.append(f"{_shown(out_dir / REFERENCE_NAME)}: not what {RING_NETLIST} builds")
        if (out_dir / REQUEST_NAME).is_file():
            want_request = lvs_request(os.path.relpath(REPO_ROOT / gds, out_dir), REFERENCE_NAME)
            if _load_json(out_dir / REQUEST_NAME) != want_request:
                problems.append(f"{_shown(out_dir / REQUEST_NAME)}: not the request the script builds")
    pex_spice = REPO_ROOT / reports.get("pex.spice", "")
    if pex_spice.is_file() and gds is not None:
        dut, names = dut_files(pex_spice, reports["pex.spice"], gds)
        for name, want in ((DUT_NAME, dut), (NAMES_NAME, names)):
            have = (out_dir / name).read_text(encoding="utf-8") if (out_dir / name).is_file() else None
            if have != want:
                problems.append(f"{_shown(out_dir / name)}: not what {reports['pex.spice']} builds")
    if with_tools:
        klt = klt_command()
        for command, kind in (("drc", "drc.json"), ("extract", "extract.json"), ("extract", "pex.json"), ("lvs", "lvs.json")):
            report = REPO_ROOT / reports[kind]
            if not report.is_file():
                continue
            proc = subprocess.run([klt, command, "--check", str(report)], cwd=REPO_ROOT, capture_output=True, text=True, check=False)
            if proc.returncode != 0:
                problems.append(
                    f"{reports[kind]}: klt {command} --check exited {proc.returncode}: "
                    f"{(proc.stderr or proc.stdout).strip()[:300]}"
                )
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract a GDS at the pinned klt: DRC, devices, parasitics, LVS and the bench DUT."
    )
    parser.add_argument("--gds", default=str(GDS),
                        help=f"the GDS to extract, by default {GDS.as_posix()}")
    parser.add_argument("--check", action="store_true", help="do not write; verify the committed set")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--offline", action="store_true", help="with --check: never run klt")
    mode.add_argument("--require-tools", action="store_true", help="with --check: also run each klt --check")
    parser.add_argument("--stress-block", action="store_true", help="print the bench's stress.devices as JSON and exit")
    parser.add_argument("--islands", action="store_true",
                        help="print the metal-1 under each loop-node label of the GDS, and what reaches it, as JSON; needs the klayout module")
    parser.add_argument("--out-dir", default=str(OUT_DIR), help="where the reports live (default: layout/upstream-extraction)")
    args = parser.parse_args(argv)
    if (args.offline or args.require_tools) and not args.check:
        parser.error("--offline and --require-tools go with --check")
    out_dir = (REPO_ROOT / args.out_dir).resolve()
    gds = (REPO_ROOT / args.gds).resolve()
    try:
        if args.stress_block:
            print(json.dumps({"devices": stress_devices((out_dir / DUT_NAME).read_text(encoding="utf-8"))}, indent=2))
            return 0
        if args.islands:
            print(json.dumps(islands(Path(os.path.relpath(gds, REPO_ROOT))), indent=2))
            return 0
        if args.check:
            problems = verify(out_dir, with_tools=args.require_tools and not args.offline)
            for problem in problems:
                print(f"layout/extract_upstream.py: {problem}", file=sys.stderr)
            return 0 if not problems else 1
        return run(klt_command(), out_dir, Path(os.path.relpath(gds, REPO_ROOT)))
    except (ExtractionError, en.ExportError, OSError, ValueError) as exc:
        print(f"layout/extract_upstream.py: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
