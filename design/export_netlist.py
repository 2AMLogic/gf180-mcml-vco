#!/usr/bin/env python3
"""Export the ngspice netlists of the upstream MCML VCO core, reproducibly.

``upstream/xschem/vco_core_tb.sch`` is the upstream author's Xyce testbench.
It instantiates ``vco_core_segment`` twice as a two-stage ring and carries
its own simulator deck: ``.STEP``, ``.MEASURE ... FREQ``, and model includes
naming absolute PDK paths. The benches in this repo simulate the circuit and
nothing of that deck, so this script derives two netlists from the vendored
schematic and commits them under ``design/netlist/``:

* ``vco_core_pfet_fingers.spice`` -- the schematic as drawn: the switched
  PMOS fingers sit between each loop load resistor and the supply.
* ``vco_core_supply_load.spice`` -- the loop load resistors tied straight to
  the supply, no PMOS fingers and no bit drives. The upstream author says
  that is the circuit the taped-out GDS implements (``upstream/README.md``).

Each file holds the design parameters, one stage as a ``.subckt`` and the
two-stage ring as a second ``.subckt``. It carries no simulator command
(only ``.param``, ``.subckt`` and ``.ends``) and no absolute path. Every
xschem run goes through ``klt netlist`` with ``design/xschemrc``; xschem is
never invoked directly.

The load code is the one place the export departs from the schematic text.
The schematic derives five bit parameters from ``vco_load_pfet_code`` with
``%`` and ``int()`` inside ``.param`` expressions. Rather than trust a second
simulator to read those the same way Xyce did, the bits are subcircuit
parameters here and the caller computes them: ``load_code_bits(code)``.
Their defaults are the bits of the schematic's own default code.

Usage::

    python3 design/export_netlist.py                  # regenerate design/netlist/*.spice
    python3 design/export_netlist.py --check          # verify them against upstream/xschem
    python3 design/export_netlist.py --check --offline
    python3 design/export_netlist.py --check --require-tools
    python3 design/export_netlist.py --devices [VARIANT]
    python3 design/export_netlist.py --save-raw PATH

``--check`` always runs offline. Each netlist header records the sha256 of
every input (the three ``upstream/xschem`` files and this script) and of
its own body, so a change to any of them, a hand edit, or a missing file is
reported without the toolchain. When ``klt``, ``xschem`` and a gf180mcuD
install are available the check also re-exports and compares byte for byte;
``--offline`` skips that step on purpose and ``--require-tools`` fails
instead of skipping it.

``--devices`` prints the device and parameter tables ``design/README.md``
carries, read from the committed netlists. ``--save-raw`` writes the raw
xschem export with the checkout and PDK paths replaced by placeholders; that
is how the test fixture ``design/tests/data/vco_core_tb.raw.spice`` is
refreshed.

``KLT`` names the klt invocation (default ``klt``) and ``XSCHEM`` the xschem
binary; ``PDK_ROOT`` selects the PDK install root and ``PDK`` the variant
(default ``gf180mcuD``). Without ``PDK_ROOT`` the root comes from ``klt pdk
find`` and is then passed back as ``--pdk-root``, so the export never
depends on which of several installs happens to be searched first.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

GENERATOR = Path(__file__).resolve()
DESIGN_DIR = GENERATOR.parent
REPO_ROOT = DESIGN_DIR.parent
XSCHEMRC = DESIGN_DIR / "xschemrc"
NETLIST_DIR = DESIGN_DIR / "netlist"

PDK_VARIANT = os.environ.get("PDK", "gf180mcuD")

UPSTREAM_SOURCES = (
    "upstream/xschem/vco_core_tb.sch",
    "upstream/xschem/vco_core_segment.sch",
    "upstream/xschem/vco_core_segment.sym",
)
GENERATOR_INPUT = "design/export_netlist.py"
GENERATOR_INPUTS = UPSTREAM_SOURCES + (GENERATOR_INPUT,)
TESTBENCH = UPSTREAM_SOURCES[0]

SEGMENT_CELL = "vco_core_segment"
RING_PORTS = (
    "VDD",
    "VSS",
    "tail_bias",
    "takeoff_tail_bias",
    "clk_0",
    "clk_1",
    "clk_2",
    "clk_3",
)
GROUND_LABEL, GROUND_PORT, SUPPLY_PORT = "0", "VSS", "VDD"
BIT_PARAMS = tuple(f"vco_load_pfet_bit_{k}" for k in range(5))
CODE_PARAM = "vco_load_pfet_code"
ALLOWED_DIRECTIVES = frozenset({".param", ".subckt", ".ends"})


class ExportError(RuntimeError):
    """The export cannot proceed or the schematic is not shaped as described."""


@dataclass(frozen=True)
class Variant:
    """One committed netlist."""

    stem: str
    supply_load: bool
    summary: str


VARIANTS = (
    Variant(
        "vco_core_pfet_fingers",
        False,
        "the switched PMOS fingers in series with the loop load resistors, "
        "which is the upstream schematic as drawn",
    ),
    Variant(
        "vco_core_supply_load",
        True,
        "the loop load resistors tied straight to the supply with no PMOS fingers, "
        "which on the upstream author's statement is the circuit the upstream GDS implements",
    ),
)


# --------------------------------------------------------------------------
# SPICE text
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Card:
    """One netlist line, continuations joined and whitespace canonicalised.

    ``tokens`` is the whitespace-split form for devices and directives; a
    comment keeps its whole text as the single token.
    """

    kind: str
    text: str
    tokens: tuple[str, ...]


@dataclass(frozen=True)
class Subckt:
    """A ``.subckt`` header through ``.ends``."""

    name: str
    ports: tuple[str, ...]
    params: tuple[str, ...]
    cards: tuple[Card, ...]


@dataclass(frozen=True)
class Stage:
    """One ``vco_core_segment`` instance in the testbench."""

    name: str
    pins: dict[str, str]


@dataclass(frozen=True)
class Export:
    """What the raw xschem export of the testbench contains."""

    params: tuple[tuple[str, str], ...]
    deck_directives: tuple[str, ...]
    top_cards: tuple[Card, ...]
    stages: tuple[Stage, ...]
    segment: Subckt
    labels: frozenset[str]


@dataclass(frozen=True)
class DeviceRow:
    """One device of a committed netlist, for the README table."""

    schematic: str
    netlist: str
    model: str
    connections: str
    sizes: tuple[tuple[str, str], ...]
    nominal: str


def tokenize(text: str) -> list[str]:
    """Split a card on whitespace, keeping quoted and braced groups whole."""
    tokens: list[str] = []
    index, length = 0, len(text)
    while index < length:
        if text[index].isspace():
            index += 1
            continue
        start = index
        while index < length and not text[index].isspace():
            char = text[index]
            if char in "'\"":
                end = text.find(char, index + 1)
                if end < 0:
                    raise ExportError(f"unterminated {char} in {text!r}")
                index = end + 1
            elif char == "{":
                index = _after_brace(text, index)
            else:
                index += 1
        tokens.append(text[start:index])
    return tokens


def _after_brace(text: str, index: int) -> int:
    depth = 0
    while index < len(text):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return index + 1
        index += 1
    raise ExportError(f"unterminated brace in {text!r}")


def split_cards(text: str) -> list[Card]:
    """Cut a netlist into cards: comments, directives and device lines."""
    cards: list[Card] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("+"):
            if not cards or cards[-1].kind == "comment":
                raise ExportError(f"continuation line without a card: {line!r}")
            cards[-1] = _card(cards[-1].kind, f"{cards[-1].text} {line[1:].strip()}")
        elif line.startswith("*"):
            cards.append(Card("comment", line, (line,)))
        else:
            cards.append(_card("directive" if line.startswith(".") else "device", line))
    return cards


def _card(kind: str, text: str) -> Card:
    tokens = tokenize(text)
    return Card(kind, " ".join(tokens), tuple(tokens))


def split_blocks(cards: list[Card]) -> tuple[list[Card], list[Subckt]]:
    """Separate the cards outside any subcircuit from the ``.subckt`` blocks."""
    outside: list[Card] = []
    blocks: list[Subckt] = []
    open_block: Subckt | None = None
    body: list[Card] = []
    for card in cards:
        word = card.tokens[0].lower() if card.kind == "directive" else ""
        if word == ".subckt":
            if open_block is not None:
                raise ExportError("a .subckt nested inside another .subckt")
            open_block = _header(card)
            body = []
        elif word == ".ends":
            if open_block is None:
                raise ExportError("an .ends with no .subckt before it")
            blocks.append(
                Subckt(
                    open_block.name, open_block.ports, open_block.params, tuple(body)
                )
            )
            open_block = None
        elif open_block is None:
            outside.append(card)
        else:
            body.append(card)
    if open_block is not None:
        raise ExportError(f".subckt {open_block.name} is never closed")
    return outside, blocks


def _header(card: Card) -> Subckt:
    rest = list(card.tokens[2:])
    params: list[str] = []
    if "params:" in rest:
        cut = rest.index("params:")
        params, rest = rest[cut + 1 :], rest[:cut]
    return Subckt(card.tokens[1], tuple(rest), tuple(params), ())


def subckts_of(text: str) -> list[Subckt]:
    """The ``.subckt`` blocks of a netlist, in file order."""
    return split_blocks(split_cards(text))[1]


def committed_params(text: str) -> list[tuple[str, str]]:
    """Top-level ``.param`` cards of a netlist, as (name, value) in file order."""
    pairs: list[tuple[str, str]] = []
    for card in split_blocks(split_cards(text))[0]:
        if card.kind == "directive" and card.tokens[0].lower() == ".param":
            pairs.extend(_assignments(card.tokens[1:]))
    return pairs


def _assignments(tokens: list[str]) -> list[tuple[str, str]]:
    pairs = []
    for token in tokens:
        name, sep, value = token.partition("=")
        if not sep or not name:
            raise ExportError(f"not a name=value parameter: {token!r}")
        pairs.append((name, value))
    return pairs


# --------------------------------------------------------------------------
# Reading the raw export
# --------------------------------------------------------------------------

_LABEL = re.compile(r"^N\s.*\{lab=(\S+?)\}")


def labels_of(testbench_sch: str) -> frozenset[str]:
    """Net names a wire in the testbench carries as its ``lab``.

    xschem's own ``#netN`` labels are excluded: those wires are unnamed in
    the schematic and are numbered by xschem at export time.
    """
    labels = set()
    for line in testbench_sch.splitlines():
        match = _LABEL.match(line)
        if match and not match.group(1).startswith("#"):
            labels.add(match.group(1))
    return frozenset(labels)


def design_parameters(raw: str) -> tuple[tuple[tuple[str, str], ...], tuple[str, ...]]:
    """The ``.param`` cards of the testbench's code block, in schematic order.

    The block also holds the testbench's own deck (``.include``, ``.lib``,
    ``.option``, ``.TRAN``, ``.MEASURE``, ``.STEP``); the names of those
    directives are returned alongside, so the header can say what was left
    out.
    """
    lines = raw.splitlines()
    begin = [
        i
        for i, line in enumerate(lines)
        if line.strip() == "**** begin user architecture code"
    ]
    end = [
        i
        for i, line in enumerate(lines)
        if line.strip() == "**** end user architecture code"
    ]
    if len(begin) != 1 or len(end) != 1 or end[0] < begin[0]:
        raise ExportError("the raw export has no single user architecture code block")
    params: list[tuple[str, str]] = []
    directives: set[str] = set()
    for card in split_cards("\n".join(lines[begin[0] + 1 : end[0]])):
        if card.kind != "directive":
            continue
        name = card.tokens[0].lower()
        if name == ".param":
            params.extend(_assignments(card.tokens[1:]))
        else:
            directives.add(name.lstrip("."))
    names = [pair[0] for pair in params]
    if len(names) != len(set(names)):
        raise ExportError("a parameter is declared twice in the testbench's code block")
    if CODE_PARAM not in names:
        raise ExportError(f"the testbench no longer declares {CODE_PARAM}")
    return tuple(params), tuple(sorted(directives))


def parse_export(raw: str, testbench_sch: str) -> Export:
    """Read the raw xschem export of the testbench."""
    outside, blocks = split_blocks(split_cards(raw))
    if len(blocks) != 1 or blocks[0].name != SEGMENT_CELL:
        raise ExportError(
            "expected the raw export to hold exactly one subcircuit, "
            f"{SEGMENT_CELL}; found {[block.name for block in blocks]}"
        )
    segment = blocks[0]
    labels = labels_of(testbench_sch)
    stages: list[Stage] = []
    for card in outside:
        if (
            card.kind == "device"
            and card.tokens[0][:1] in "xX"
            and card.tokens[-1] == SEGMENT_CELL
        ):
            nodes = card.tokens[1:-1]
            if len(nodes) != len(segment.ports):
                raise ExportError(
                    f"{card.tokens[0]} connects {len(nodes)} nodes but {SEGMENT_CELL} has {len(segment.ports)} ports"
                )
            stages.append(
                Stage(card.tokens[0], dict(zip(segment.ports, nodes, strict=True)))
            )
    if len(stages) != 2:
        raise ExportError(
            f"expected two {SEGMENT_CELL} instances in the testbench, found {len(stages)}"
        )
    params, directives = design_parameters(raw)
    devices = tuple(card for card in outside if card.kind == "device")
    return Export(params, directives, devices, tuple(stages), segment, labels)


def load_code_bits(code: int) -> tuple[int, ...]:
    """The five bit parameters for a load code: bit k is ``code >> k & 1``."""
    if (
        isinstance(code, bool)
        or not isinstance(code, int)
        or not 0 <= code < 2 ** len(BIT_PARAMS)
    ):
        raise ExportError(
            f"load code must be an integer from 0 to {2 ** len(BIT_PARAMS) - 1}, not {code!r}"
        )
    return tuple((code >> k) & 1 for k in range(len(BIT_PARAMS)))


# --------------------------------------------------------------------------
# The shape of the circuit
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Shape:
    """What the transformation needs to know about the exported circuit."""

    drives: dict[str, str]
    fingers: tuple[Card, ...]
    bus: frozenset[str]
    loop: dict[str, str]
    ports: dict[str, str]
    twins: dict[str, str]
    default_code: int


def analyse(export: Export) -> Shape:
    """Find the bit drives, the fingers they switch and the ring's wiring."""
    drives: dict[str, str] = {}
    fingers: list[Card] = []
    for card in export.segment.cards:
        if card.kind != "device":
            continue
        name = card.tokens[0]
        if name[:1] in "eE":
            if len(card.tokens) != 6:
                raise ExportError(
                    f"{name} is not a four-node voltage-controlled source: {card.text}"
                )
            _, out_p, out_n, in_p, in_n, gain = card.tokens
            if (out_n, in_p, in_n) != (GROUND_PORT, SUPPLY_PORT, GROUND_PORT):
                raise ExportError(
                    f"{name} no longer holds its output at bit x {SUPPLY_PORT}: {card.text}"
                )
            bit = gain.strip("'\"")
            if bit not in BIT_PARAMS:
                raise ExportError(
                    f"{name} is not driven by a load-code bit: {card.text}"
                )
            drives[out_p] = bit
        elif _model(card).startswith("pfet"):
            fingers.append(card)
    if sorted(drives.values()) != sorted(BIT_PARAMS):
        raise ExportError(
            f"the bit drives cover {sorted(drives.values())}, not one each of {list(BIT_PARAMS)}"
        )
    bus: set[str] = set()
    for card in fingers:
        drain, gate, source, bulk = card.tokens[1:5]
        if gate not in drives:
            raise ExportError(
                f"{card.tokens[0]} is a pfet whose gate is not driven by a load-code bit: {card.text}"
            )
        if (source, bulk) != (SUPPLY_PORT, SUPPLY_PORT):
            raise ExportError(
                f"{card.tokens[0]} is a finger not tied to {SUPPLY_PORT}: {card.text}"
            )
        if drain != SUPPLY_PORT:
            bus.add(drain)
    values = dict(export.params)
    try:
        default_code = int(spice_number(values[CODE_PARAM].strip("'\"")))
    except (ExportError, ValueError) as exc:
        raise ExportError(
            f"{CODE_PARAM} is not an integer code: {values[CODE_PARAM]!r}"
        ) from exc
    load_code_bits(default_code)
    loop, ports = _ring_nets(export)
    return Shape(
        drives,
        tuple(fingers),
        frozenset(bus),
        loop,
        ports,
        _twins(export),
        default_code,
    )


def _model(card: Card) -> str:
    """The model name of a fet or resistor card."""
    nodes = {"xm": 4, "xr": 3}.get(card.tokens[0][:2].lower())
    if nodes is None:
        raise ExportError(f"not a fet or resistor card: {card.text}")
    if len(card.tokens) <= nodes + 1:
        raise ExportError(f"device card without a model: {card.text}")
    return card.tokens[nodes + 1]


def _ring_nets(export: Export) -> tuple[dict[str, str], dict[str, str]]:
    """Name the loop nodes after the stage that drives them and collect the ports.

    ``loop`` maps a testbench net to its ring node name and ``ports`` maps a
    testbench net to the ring port it connects to.
    """
    loop: dict[str, str] = {}
    for index, stage in enumerate(export.stages, start=1):
        for side in ("out_p", "out_n"):
            net = stage.pins[side]
            if net in export.labels:
                raise ExportError(
                    f"{stage.name} output {side} sits on the labelled net {net}; expected a loop node"
                )
            if net in loop:
                raise ExportError(f"two stages drive one loop node: {loop[net]}")
            loop[net] = f"stage{index}_{side}"
    ports: dict[str, str] = {}
    for stage in export.stages:
        for pin, net in stage.pins.items():
            if net in loop:
                continue
            if net not in export.labels:
                raise ExportError(
                    f"{stage.name} pin {pin} sits on {net}, which is neither labelled nor a stage output"
                )
            name = GROUND_PORT if net == GROUND_LABEL else net
            if ports.setdefault(net, name) != name:
                raise ExportError(f"two ring ports meet on the testbench net {net}")
    if set(ports.values()) != set(RING_PORTS):
        raise ExportError(
            f"the ring's ports are {sorted(ports.values())}; design/export_netlist.py declares {list(RING_PORTS)}"
        )
    return loop, ports


def _geometry(card: Card) -> tuple[str, ...]:
    params = {
        name.lower(): value for name, value in _assignments(list(card.tokens[6:]))
    }
    return (card.tokens[5],) + tuple(params.get(key, "") for key in ("l", "w", "nf"))


def _twins(export: Export) -> dict[str, str]:
    """Testbench fets that repeat a segment fet's model, W, L and nf, diode-connected.

    The upstream testbench biases the ring through such devices: an ideal
    current source into a diode-connected copy of a tail device.
    """
    twins: dict[str, str] = {}
    segment = [
        (card.tokens[0], _geometry(card))
        for card in export.segment.cards
        if card.kind == "device" and card.tokens[0][:2].lower() == "xm"
    ]
    for card in export.top_cards:
        if card.tokens[-1] == SEGMENT_CELL or card.tokens[0][:2].lower() != "xm":
            continue
        if card.tokens[1] != card.tokens[2]:
            continue
        geometry = _geometry(card)
        matches = [name for name, other in segment if other == geometry]
        if len(matches) == 1:
            twins[card.tokens[0]] = matches[0]
    return twins


def mirror_inputs(export: Export) -> dict[str, str]:
    """The testbench's diode-connected bias inputs and the segment fets they copy."""
    return dict(_twins(export))


# --------------------------------------------------------------------------
# Building the netlists
# --------------------------------------------------------------------------


def _segment_cards(cards: list[Card], shape: Shape) -> tuple[list[Card], list[str]]:
    """The stage without its fingers, each loop load resistor moved to the supply.

    Returns the cards and the names of the resistors that were moved.
    """
    drive_names = {
        card.tokens[0]
        for card in cards
        if card.kind == "device" and card.tokens[1] in shape.drives
    }
    finger_names = {card.tokens[0] for card in shape.fingers}
    kept: list[Card] = []
    rewired: set[str] = set()
    rewired_names: list[str] = []
    for card in cards:
        if card.kind != "device":
            kept.append(card)
            continue
        name = card.tokens[0]
        if name in drive_names or name in finger_names:
            continue
        if name[:2].lower() == "xr" and shape.bus & set(card.tokens[1:4]):
            nodes = [
                SUPPLY_PORT if node in shape.bus else node for node in card.tokens[1:4]
            ]
            rewired |= set(card.tokens[1:4]) & shape.bus
            rewired_names.append(name)
            card = _card("device", " ".join([name, *nodes, *card.tokens[4:]]))
        kept.append(card)
    if len(drive_names) != len(shape.drives):
        raise ExportError("a bit drive is not among the segment's devices")
    if not shape.bus <= rewired:
        raise ExportError(
            f"no loop load resistor connects to the finger node(s) {sorted(shape.bus - rewired)}"
        )
    removed = set(shape.bus) | set(shape.drives)
    for card in kept:
        if card.kind == "device" and any(
            re.search(rf"\b{re.escape(net)}\b", card.text) for net in removed
        ):
            raise ExportError(
                f"{card.tokens[0]} still references a node the fingers occupied: {card.text}"
            )
    return kept, sorted(rewired_names, key=lambda name: (len(name), name))


def _live(params: list[tuple[str, str]], cards: list[Card]) -> set[str]:
    """Parameters a device card uses, directly or through another parameter."""
    names = set(
        re.findall(
            r"[A-Za-z_][A-Za-z0-9_]*",
            " ".join(card.text for card in cards if card.kind == "device"),
        )
    )
    live: set[str] = set()
    grown = True
    while grown:
        grown = False
        for name, expression in params:
            if name in names and name not in live:
                live.add(name)
                names |= set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", expression))
                grown = True
    return live


def _variant_params(
    variant: Variant, export: Export, cards: list[Card]
) -> list[tuple[str, str]]:
    """The design parameters, without the load code and, for the supply load, the fingers' own."""
    replaced = {CODE_PARAM, *BIT_PARAMS}
    params = [pair for pair in export.params if pair[0] not in replaced]
    if not variant.supply_load:
        return params
    dead = _live(params, list(export.segment.cards)) - _live(params, cards)
    return [pair for pair in params if pair[0] not in dead]


def _defaults(shape: Shape) -> str:
    return " ".join(
        f"{name}={bit}"
        for name, bit in zip(
            BIT_PARAMS, load_code_bits(shape.default_code), strict=True
        )
    )


def render(variant: Variant, export: Export, digests: dict[str, str]) -> str:
    """The complete text of one netlist, from a parsed export and its input digests."""
    if set(digests) != set(GENERATOR_INPUTS):
        raise ExportError(f"digests must cover exactly {list(GENERATOR_INPUTS)}")
    shape = analyse(export)
    if variant.supply_load:
        cards, moved = _segment_cards(list(export.segment.cards), shape)
    else:
        cards, moved = list(export.segment.cards), []
    params = _variant_params(variant, export, cards)
    suffix = variant.stem.removeprefix("vco_core_")
    cell, ring_cell = f"{SEGMENT_CELL}_{suffix}", f"vco_core_ring_{suffix}"
    ports = " ".join(export.segment.ports)

    body: list[str] = [
        "",
        "* Design parameters, as the upstream testbench declares them in its .param block.",
    ]
    body += [f".param {name}={value}" for name, value in params]
    body.append("")
    if variant.supply_load:
        body.append(
            f"* One oscillator stage. Each loop load resistor ({', '.join(moved)}) goes straight to {SUPPLY_PORT};"
        )
        body.append(
            "* the schematic's switched PMOS fingers and their bit drives are absent."
        )
        body.append(f".subckt {cell} {ports}")
    else:
        code = shape.default_code
        body.append(
            "* One oscillator stage. Each vco_load_pfet_bit_k is bit k of the upstream"
        )
        body.append(
            "* vco_load_pfet_code (bit k = code >> k & 1). The caller computes the bits -- see"
        )
        body.append(
            "* load_code_bits() in design/export_netlist.py. A bit holds the gates of its PMOS fingers"
        )
        body.append(
            f"* at {GROUND_PORT} when 0, the fingers are on, and at {SUPPLY_PORT} when 1, they are off."
        )
        body.append(
            f"* The defaults are the bits of code {code}, the schematic's default."
        )
        body.append(f".subckt {cell} {ports} params: {_defaults(shape)}")
    body += [card.text for card in cards]
    body.append(".ends")
    body.append("")
    body.append(
        "* Two stages in a ring. The stage<N>_out_* nodes are the loop nodes, internal to the ring."
    )
    for index, stage in enumerate(export.stages, start=1):
        inputs = ", ".join(
            f"{pin} <- {shape.loop[stage.pins[pin]]}" for pin in ("in_p", "in_n")
        )
        outputs = ", ".join(
            f"{stage.pins[pin]} ({pin})" for pin in ("takeoff_out_p", "takeoff_out_n")
        )
        body.append(
            f"* {stage.name} (stage {index}): {inputs}; take-off outputs {outputs}."
        )
    body.append(
        f".subckt {ring_cell} {' '.join(RING_PORTS)}"
        + ("" if variant.supply_load else f" params: {_defaults(shape)}")
    )
    for stage in export.stages:
        nodes = [
            shape.loop.get(stage.pins[port]) or shape.ports[stage.pins[port]]
            for port in export.segment.ports
        ]
        line = f"{stage.name} {' '.join(nodes)} {cell}"
        if not variant.supply_load:
            line += " " + " ".join(f"{name}={{{name}}}" for name in BIT_PARAMS)
        body.append(line)
    body.append(".ends")
    body_text = "\n".join(body) + "\n"

    header = [
        f"* {variant.summary}.",
        "* Generated by design/export_netlist.py from upstream/xschem -- do not edit by hand;",
        "* re-export with:  python3 design/export_netlist.py",
        "*",
        "* Sources, sha256:",
    ]
    header += [f"*   {path}  sha256={digests[path]}" for path in UPSTREAM_SOURCES]
    header += [
        "* Generator, sha256:",
        f"*   {GENERATOR_INPUT}  sha256={digests[GENERATOR_INPUT]}",
    ]
    header.append(
        "* Left out, as testbench elements rather than circuit: "
        + ", ".join(_left_out(export, shape))
        + "."
    )
    if export.deck_directives:
        header.append(
            "* Left out as well: the testbench's simulator deck ("
            + ", ".join(f".{name}" for name in export.deck_directives)
            + ")."
        )
    header.append(f"* Body sha256={hashlib.sha256(body_text.encode()).hexdigest()}")
    return "\n".join(header) + "\n" + body_text


def _left_out(export: Export, shape: Shape) -> list[str]:
    items = []
    for card in export.top_cards:
        if card.tokens[-1] == SEGMENT_CELL:
            continue
        name = card.tokens[0]
        twin = shape.twins.get(name)
        items.append(f"{name} (same W/L/nf as {twin})" if twin else name)
    return items


_INPUT_LINE = re.compile(r"^\*   (?P<path>\S+)\s+sha256=(?P<sha>[0-9a-f]{64})$")
_BODY_LINE = re.compile(r"^\* Body sha256=(?P<sha>[0-9a-f]{64})$")
_LEFT_OUT_LINE = re.compile(
    r"^\* Left out, as testbench elements rather than circuit: (?P<items>.*)\.$"
)


def _body_start(lines: list[str]) -> int | None:
    """Index of the first line after the header, which the Body sha256 line closes."""
    for index, line in enumerate(lines):
        if _BODY_LINE.match(line):
            return index + 1
    return None


def parse_header(text: str) -> dict | None:
    """The generated header of a netlist, or None when it does not carry one."""
    lines = text.splitlines()
    if _body_start(lines) is None:
        return None
    inputs: dict[str, str] = {}
    dropped: list[str] = []
    for line in lines:
        match = _INPUT_LINE.match(line)
        if match:
            inputs[match.group("path")] = match.group("sha")
        match = _LEFT_OUT_LINE.match(line)
        if match:
            dropped = [item.strip() for item in match.group("items").split(",")]
    return {
        "inputs": inputs,
        "body": _BODY_LINE.match(lines[_body_start(lines) - 1]).group("sha"),
        "dropped": dropped,
    }


def body_digest(text: str) -> str:
    """sha256 of everything after the generated header."""
    lines = text.splitlines(keepends=True)
    start = _body_start(lines)
    if start is None:
        raise ExportError("no generated header: the file carries no 'Body sha256' line")
    return hashlib.sha256("".join(lines[start:]).encode()).hexdigest()


_HOST_PATH = re.compile(r"(?<![\w>])/(?:home|Users|tmp|opt|usr|mnt|var|root)/")
# A quoted or braced group may hold a division ("0.18u / W"), so a slash
# inside one is a path only when it opens a host or install root.
_GROUP = re.compile(r"'[^']*'|\"[^\"]*\"|\{[^{}]*\}")
_PATH_START = re.compile(
    r"(?:^|[\s=('\"{])/(?:home|Users|tmp|opt|usr|mnt|var|root|pdk|share|lib)/"
)
_ABSOLUTE = re.compile(r"(?:^|[\s=(])/")


def contract_violations(text: str) -> list[str]:
    """Ways a netlist breaks the export's contract: circuit only, no host paths."""
    problems = []
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("*"):
            if _HOST_PATH.search(stripped):
                problems.append(f"line {number}: an absolute host path in a comment")
            continue
        if stripped.startswith("."):
            match = re.match(r"\.[A-Za-z]+", stripped)
            directive = match.group(0).lower() if match else stripped.split()[0].lower()
            if directive not in ALLOWED_DIRECTIVES:
                problems.append(f"line {number}: simulator directive {directive}")
        if _ABSOLUTE.search(_GROUP.sub(" ", stripped)) or _PATH_START.search(stripped):
            problems.append(f"line {number}: an absolute path")
        if "$::" in stripped or "PDK_ROOT" in stripped:
            problems.append(f"line {number}: a PDK path reference")
    return problems


# --------------------------------------------------------------------------
# Nominal values, for the README
# --------------------------------------------------------------------------

_SCALE_PREFIXES = (
    ("t", 1e12),
    ("g", 1e9),
    ("k", 1e3),
    ("m", 1e-3),
    ("u", 1e-6),
    ("n", 1e-9),
    ("p", 1e-12),
    ("f", 1e-15),
)
_NUMBER_SUFFIXES = {"meg": 1e6, "mil": 25.4e-6, **dict(_SCALE_PREFIXES)}
_NUMBER = re.compile(r"^((?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)([a-zA-Z]*)$")
_LEXEME = re.compile(
    r"\s*(?:(?P<number>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?[a-zA-Z]*)|(?P<name>[A-Za-z_][A-Za-z0-9_]*)|(?P<op>\*\*|[+\-*/%()]))"
)


def spice_number(token: str) -> float:
    """A SPICE number with its scale suffix (``6u``, ``4k``, ``3meg``)."""
    match = _NUMBER.match(token)
    if not match:
        raise ExportError(f"not a SPICE number: {token!r}")
    value = float(match.group(1))
    letters = match.group(2).lower()
    if letters:
        for prefix, scale in _NUMBER_SUFFIXES.items():
            if letters.startswith(prefix):
                return value * scale
        raise ExportError(f"unknown scale suffix in {token!r}")
    return value


def unquote(value: str) -> str:
    """Drop the quotes or braces around a parameter value."""
    value = value.strip()
    closing = {"'": "'", '"': '"', "{": "}"}
    if len(value) >= 2 and closing.get(value[0]) == value[-1]:
        return value[1:-1]
    return value


def evaluate(expression: str, names: dict[str, float]) -> float:
    """Evaluate a SPICE parameter expression: + - * / ** %, parentheses and int().

    Nothing else is accepted, so an expression the schematic writes some
    other way fails here instead of being read differently by this script
    and by the simulator.
    """
    return _Parser(unquote(expression), names).parse()


class _Parser:
    """Recursive-descent evaluator over the lexemes of one expression."""

    def __init__(self, text: str, names: dict[str, float]):
        self.text = text
        self.names = names
        self.tokens: list[tuple[str, str]] = []
        position = 0
        for match in _LEXEME.finditer(text):
            if text[position : match.start()].strip():
                raise ExportError(f"cannot read the expression {text!r}")
            kind = match.lastgroup
            self.tokens.append((kind, match.group(kind)))
            position = match.end()
        if text[position:].strip() or not self.tokens:
            raise ExportError(f"cannot read the expression {text!r}")
        self.index = 0

    def peek(self) -> str | None:
        return self.tokens[self.index][1] if self.index < len(self.tokens) else None

    def take(self, expected: str | None = None) -> tuple[str, str]:
        if self.index >= len(self.tokens):
            raise ExportError(f"unexpected end of the expression {self.text!r}")
        kind, value = self.tokens[self.index]
        self.index += 1
        if expected is not None and value != expected:
            raise ExportError(
                f"expected {expected!r} in {self.text!r}, found {value!r}"
            )
        return kind, value

    def parse(self) -> float:
        value = self.expression()
        if self.index != len(self.tokens):
            raise ExportError(
                f"trailing {self.peek()!r} in the expression {self.text!r}"
            )
        return value

    def expression(self) -> float:
        value = self.term()
        while self.peek() in ("+", "-"):
            operator = self.take()[1]
            other = self.term()
            value = value + other if operator == "+" else value - other
        return value

    def term(self) -> float:
        value = self.unary()
        while self.peek() in ("*", "/", "%"):
            operator = self.take()[1]
            other = self.unary()
            if operator == "*":
                value *= other
            else:
                if other == 0:
                    raise ExportError(f"division by zero in {self.text!r}")
                value = value / other if operator == "/" else math.fmod(value, other)
        return value

    def unary(self) -> float:
        if self.peek() in ("+", "-"):
            operator = self.take()[1]
            value = self.unary()
            return -value if operator == "-" else value
        return self.power()

    def power(self) -> float:
        base = self.primary()
        if self.peek() == "**":
            self.take()
            return base ** self.unary()
        return base

    def primary(self) -> float:
        kind, value = self.take()
        if kind == "number":
            return spice_number(value)
        if kind == "name":
            if value in self.names:
                return self.names[value]
            if value == "int" and self.peek() == "(":
                self.take("(")
                argument = self.expression()
                self.take(")")
                return float(math.trunc(argument))
            raise ExportError(
                f"{value!r} is neither a known parameter nor int() in {self.text!r}"
            )
        if value == "(":
            inner = self.expression()
            self.take(")")
            return inner
        raise ExportError(f"unexpected {value!r} in the expression {self.text!r}")


def nominal_env(params: list[tuple[str, str]]) -> dict[str, float]:
    """Every parameter's value at the schematic's own defaults, resolved in order."""
    env: dict[str, float] = {}
    for name, expression in params:
        env[name] = evaluate(expression, env)
    return env


def format_spice(value: float) -> str:
    """A value as SPICE notation: ``6u``, ``4k``, ``0.6667``."""
    magnitude = abs(value)
    if magnitude == 0 or 0.1 <= magnitude < 1000:
        return f"{value:.4g}"
    for prefix, scale in _SCALE_PREFIXES:
        if magnitude >= scale:
            return f"{value / scale:.4g}{prefix}"
    return f"{value:.4g}"


def format_length(metres: float) -> str:
    return f"{metres * 1e6:.4g} µm"


def format_count(value: float) -> str:
    return str(int(value)) if value == int(value) else f"{value:.4g}"


def _resolve_into(assignments: list[tuple[str, str]], env: dict[str, float]) -> None:
    """Evaluate a card's own parameters into ``env`` in an order that satisfies them.

    Each is stored twice, as written on the card and in lower case: the
    schematic spells a fet's width ``W=`` and refers to it as ``W`` in the
    same card's area expressions, the way ngspice resolves it.
    """
    pending = list(assignments)
    while pending:
        progressed = False
        for assignment in list(pending):
            try:
                value = evaluate(assignment[1], env)
            except ExportError:
                continue
            env[assignment[0]] = value
            env[assignment[0].lower()] = value
            pending.remove(assignment)
            progressed = True
        if not progressed:
            raise ExportError(f"cannot evaluate the parameters {pending}")


def _device_row(card: Card, env: dict[str, float]) -> DeviceRow:
    name = card.tokens[0]
    schematic = name[1:] if name[:1] in "xX" else name
    prefix = name[:2].lower()
    if prefix in ("xm", "xr"):
        nodes = 4 if prefix == "xm" else 3
        model = card.tokens[nodes + 1]
        assignments = _assignments(list(card.tokens[nodes + 2 :]))
        own = dict(env)
        _resolve_into(assignments, own)
        if prefix == "xm":
            drain, gate, source, bulk = card.tokens[1:5]
            sizes = [
                (key, value)
                for wanted in ("W", "L", "nf")
                for key, value in assignments
                if key == wanted
            ]
            nominal = ", ".join(
                f"{key} = {format_count(own['nf']) if key == 'nf' else format_length(own[key.lower()])}"
                for key, _ in sizes
            )
            return DeviceRow(
                schematic,
                name,
                model,
                f"D `{drain}` · G `{gate}` · S `{source}` · B `{bulk}`",
                tuple(sizes),
                nominal,
            )
        plus, minus, well = card.tokens[1:4]
        sizes = [
            (key, value)
            for wanted in ("r_length", "r_width")
            for key, value in assignments
            if key == wanted
        ]
        nominal = ", ".join(
            f"{'L' if key == 'r_length' else 'W'} = {format_length(own[key])}"
            for key, _ in sizes
        )
        return DeviceRow(
            schematic,
            name,
            model,
            f"`{plus}` — `{minus}` (well `{well}`)",
            tuple(sizes),
            nominal,
        )
    if name[:1] in "eE" and len(card.tokens) == 6:
        _, out_p, _, in_p, in_n, gain = card.tokens
        return DeviceRow(
            schematic,
            name,
            "vcvs",
            f"`{out_p}` = `{unquote(gain)}` × (`{in_p}` − `{in_n}`)",
            (),
            "—",
        )
    raise ExportError(f"not a device this script documents: {card.text}")


def device_rows(text: str) -> list[DeviceRow]:
    """One row per device of the segment subcircuit in a committed netlist."""
    env = nominal_env(committed_params(text))
    blocks = subckts_of(text)
    if not blocks:
        raise ExportError("the netlist has no subcircuit")
    return [_device_row(card, env) for card in blocks[0].cards if card.kind == "device"]


def parameter_rows(text: str) -> list[tuple[str, str, str]]:
    """(name, declared value, nominal value) for every design parameter."""
    params = committed_params(text)
    env = nominal_env(params)
    return [(name, value, format_spice(env[name])) for name, value in params]


def devices_markdown(text: str) -> str:
    """The device and parameter tables for one netlist, as Markdown."""
    lines = [
        "| Schematic | Netlist | Device | Connections | Size expressions | At the nominal parameters |",
        "|---|---|---|---|---|---|",
    ]
    for row in device_rows(text):
        sizes = (
            ", ".join(f"`{name}={expression}`" for name, expression in row.sizes) or "—"
        )
        lines.append(
            f"| {row.schematic} | {row.netlist} | `{row.model}` | {row.connections} | {sizes} | {row.nominal} |"
        )
    lines += ["", "| Parameter | As declared | Nominal |", "|---|---|---|"]
    lines += [
        f"| `{name}` | `{value}` | {nominal} |"
        for name, value, nominal in parameter_rows(text)
    ]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Files and tools
# --------------------------------------------------------------------------


def netlist_path(repo_root: Path, variant: Variant) -> Path:
    return repo_root / "design" / "netlist" / f"{variant.stem}.spice"


NETLIST_FILES = tuple(netlist_path(REPO_ROOT, variant) for variant in VARIANTS)


def input_digests(repo_root: Path) -> dict[str, str]:
    """sha256 of every file the committed netlists are derived from."""
    return {
        path: hashlib.sha256((repo_root / path).read_bytes()).hexdigest()
        for path in GENERATOR_INPUTS
    }


def verify_offline(repo_root: Path) -> list[str]:
    """Ways the committed netlists are stale or break contract, judged without any tool."""
    problems: list[str] = []
    digests = input_digests(repo_root)
    for variant in VARIANTS:
        name = f"design/netlist/{variant.stem}.spice"
        path = netlist_path(repo_root, variant)
        if not path.is_file():
            problems.append(
                f"{name}: missing; run python3 design/export_netlist.py and commit it"
            )
            continue
        text = path.read_text()
        header = parse_header(text)
        if header is None:
            problems.append(
                f"{name}: not a generated file (no 'Body sha256' header); regenerate it"
            )
            continue
        for source, digest in digests.items():
            recorded = header["inputs"].get(source, "none")
            if recorded != digest:
                problems.append(
                    f"{name}: stale against {source} (header says {recorded[:12]}, the file is {digest[:12]}); "
                    "run python3 design/export_netlist.py and commit the result"
                )
        if body_digest(text) != header["body"]:
            problems.append(
                f"{name}: edited by hand (its body no longer matches the header's sha256); regenerate it"
            )
        problems += [f"{name}: {problem}" for problem in contract_violations(text)]
    return problems


def klt_command() -> list[str]:
    return shlex.split(os.environ.get("KLT", "klt"))


def resolve_pdk() -> tuple[Path, str, str | None]:
    """The PDK install root, the variant and its recorded revision, if any."""
    if os.environ.get("PDK_ROOT"):
        root = Path(os.environ["PDK_ROOT"])
        if not (root / PDK_VARIANT / "libs.tech" / "xschem").is_dir():
            raise ExportError(
                f"PDK_ROOT={root} holds no {PDK_VARIANT}/libs.tech/xschem"
            )
        sources = root / PDK_VARIANT / "SOURCES"
        return (
            root,
            PDK_VARIANT,
            sources.read_text().splitlines()[0].strip() if sources.is_file() else None,
        )
    result = subprocess.run(
        klt_command() + ["pdk", "find", "--pdk", PDK_VARIANT, "--format", "json"],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    report = _report(result)
    root = report.get("root")
    if result.returncode != 0 or not root:
        raise ExportError(
            f"cannot find the {PDK_VARIANT} PDK install: {_message(report) or result.stderr.strip()}"
        )
    return Path(root), PDK_VARIANT, report.get("version")


def tools_status() -> str | None:
    """None when klt, xschem and the PDK are all available; otherwise what is missing."""
    if shutil.which(klt_command()[0]) is None:
        return f"klt ({klt_command()[0]}) is not on PATH"
    if shutil.which(os.environ.get("XSCHEM", "xschem")) is None:
        return "xschem is not on PATH"
    try:
        resolve_pdk()
    except (ExportError, OSError, subprocess.SubprocessError) as exc:
        return str(exc)
    return None


def _report(result: subprocess.CompletedProcess) -> dict:
    for stream in (result.stdout, result.stderr):
        stripped = stream.strip()
        if stripped.startswith("{"):
            try:
                return json.loads(stripped)
            except json.JSONDecodeError:
                continue
    return {}


def _message(report: dict) -> str:
    error = report.get("error")
    return str(error.get("message", "")) if isinstance(error, dict) else ""


def run_export() -> tuple[str, dict]:
    """Netlist the vendored testbench through ``klt netlist`` and return the raw text."""
    root, variant, _ = resolve_pdk()
    with tempfile.TemporaryDirectory(prefix="export-netlist-") as scratch:
        output = Path(scratch) / "raw.spice"
        command = klt_command() + [
            "netlist",
            str(REPO_ROOT / TESTBENCH),
            "-o",
            str(output),
            "--rcfile",
            str(XSCHEMRC),
            "--pdk",
            variant,
            "--pdk-root",
            str(root),
            "--timeout-s",
            "120",
            "--erc",
            "--format",
            "json",
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=300, check=False
            )
        except subprocess.TimeoutExpired as exc:
            raise ExportError(
                f"klt netlist did not return within 300 s: {exc}"
            ) from exc
        report = _report(result)
        if (
            result.returncode != 0
            or report.get("status") != "generated"
            or not output.is_file()
        ):
            raise ExportError(
                f"klt netlist failed on {TESTBENCH}: {_message(report) or result.stderr.strip()[-800:]}"
            )
        return output.read_text(), report


def scrub_paths(raw: str, pdk_root: Path) -> str:
    """Replace the checkout and PDK roots in a raw export with placeholders."""
    return raw.replace(str(REPO_ROOT), "<checkout>").replace(str(pdk_root), "<pdk>")


def _load(raw: str, repo_root: Path) -> Export:
    return parse_export(raw, (repo_root / TESTBENCH).read_text())


def verify_reexport(repo_root: Path) -> list[str]:
    """Re-export from upstream/xschem and report every committed netlist that differs."""
    export = _load(run_export()[0], repo_root)
    digests = input_digests(repo_root)
    problems: list[str] = []
    for variant in VARIANTS:
        path = netlist_path(repo_root, variant)
        committed = path.read_text() if path.is_file() else ""
        fresh = render(variant, export, digests)
        if committed == fresh:
            continue
        diff = list(
            difflib.unified_diff(
                committed.splitlines(),
                fresh.splitlines(),
                lineterm="",
                n=1,
                fromfile=f"committed/{variant.stem}.spice",
                tofile=f"re-exported/{variant.stem}.spice",
            )
        )
        problems.append(
            f"design/netlist/{variant.stem}.spice: does not reproduce from upstream/xschem"
            + (" (the committed file is missing)" if not committed else "")
            + "; first differing lines:\n"
            + "\n".join(diff[:40])
        )
    return problems


def _version(command: list[str]) -> str:
    result = subprocess.run(
        command, capture_output=True, text=True, timeout=120, check=False
    )
    text = (result.stdout or result.stderr).strip()
    return text.splitlines()[0] if text else "?"


def generate() -> int:
    problem = tools_status()
    if problem:
        print(f"design/export_netlist.py: cannot export: {problem}", file=sys.stderr)
        return 2
    raw, report = run_export()
    export = _load(raw, REPO_ROOT)
    digests = input_digests(REPO_ROOT)
    NETLIST_DIR.mkdir(exist_ok=True)
    for variant in VARIANTS:
        target = netlist_path(REPO_ROOT, variant)
        text = render(variant, export, digests)
        violations = contract_violations(text)
        if violations:
            print(
                f"design/export_netlist.py: {target.name} breaks its own contract: {violations}",
                file=sys.stderr,
            )
            return 1
        if target.is_file() and target.read_text() == text:
            print(f"unchanged  design/netlist/{target.name}")
        else:
            target.write_text(text)
            print(f"wrote      design/netlist/{target.name}")
    root, variant, revision = resolve_pdk()
    print(
        f"exported with {_version(klt_command() + ['--version'])}, "
        f"xschem {report.get('xschem', {}).get('version', '?')}, "
        f"{variant} at {root} ({revision or 'revision unknown'})"
    )
    return 0


def check(offline: bool, require_tools: bool) -> int:
    problems = verify_offline(REPO_ROOT)
    reexported = False
    if not offline:
        missing = tools_status()
        if missing:
            if require_tools:
                print(
                    f"design/export_netlist.py: the re-export is required but cannot run: {missing}",
                    file=sys.stderr,
                )
                return 2
            print(
                f"re-export skipped: {missing} (pass --offline to make the skip explicit)"
            )
        else:
            problems += verify_reexport(REPO_ROOT)
            reexported = True
    for problem in problems:
        print(f"problem: {problem}")
    if problems:
        print(f"netlist check: FAIL ({len(problems)} problem(s))")
        return 1
    print(
        "netlist check: OK -- "
        + (
            "both netlists reproduce byte for byte from upstream/xschem, and "
            if reexported
            else "offline only; "
        )
        + "each matches its recorded inputs, is unedited and holds the circuit alone"
    )
    return 0


def _save_raw(path: str) -> int:
    problem = tools_status()
    if problem:
        print(f"design/export_netlist.py: cannot export: {problem}", file=sys.stderr)
        return 2
    Path(path).write_text(scrub_paths(run_export()[0], resolve_pdk()[0]))
    print(f"wrote the scrubbed raw export to {path}")
    return 0


def _print_devices(stem: str) -> int:
    wanted = [variant for variant in VARIANTS if stem in ("all", variant.stem)]
    if not wanted:
        print(
            f"design/export_netlist.py: unknown variant {stem!r}; choose from {[v.stem for v in VARIANTS]}",
            file=sys.stderr,
        )
        return 2
    for variant in wanted:
        print(f"#### design/netlist/{variant.stem}.spice\n")
        print(devices_markdown(netlist_path(REPO_ROOT, variant).read_text()))
        print()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export the ngspice netlists of the upstream VCO core from upstream/xschem.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="do not write; verify the committed netlists against upstream/xschem",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--offline",
        action="store_true",
        help="with --check: skip the re-export even where the tools are installed",
    )
    mode.add_argument(
        "--require-tools",
        action="store_true",
        help="with --check: fail when klt, xschem or the PDK is missing instead of skipping the re-export",
    )
    parser.add_argument(
        "--devices",
        nargs="?",
        const="all",
        metavar="VARIANT",
        help="print the README device tables for a netlist stem (default: both) and exit",
    )
    parser.add_argument(
        "--save-raw",
        metavar="PATH",
        help="write the raw xschem export with checkout and PDK paths scrubbed, and exit",
    )
    args = parser.parse_args(argv)
    if (args.offline or args.require_tools) and not args.check:
        parser.error("--offline and --require-tools go with --check")
    try:
        if args.save_raw:
            return _save_raw(args.save_raw)
        if args.devices:
            return _print_devices(args.devices)
        if args.check:
            return check(args.offline, args.require_tools)
        return generate()
    except ExportError as exc:
        print(f"design/export_netlist.py: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
