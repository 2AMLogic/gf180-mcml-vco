#!/usr/bin/env python3
"""Draw this repository's own fingered two-stage MCML ring (issue #120).

The layout is generated, not hand-edited: one row holds every device of both
stages, source/drain and resistor terminals rise on metal 1 to metal-2 tracks
in a channel above the row, gates drop on metal 1 to metal-2 tracks in a
channel below it, and a net that lives in both channels crosses the row on a
metal-1 jumper in an empty slot.  Sizes come from
``design/recentre_netlist.py``'s ``SIZES``, so the drawn devices and the
schematic netlist cannot drift apart.

The five load-code bits are pins of the block (``b0`` .. ``b4``): a bit at VSS
turns its fingers on, at VDD off, exactly as the netlist's E sources drive the
finger gates.  The two bias gates are pins too; the bias mirrors stay in the
testbench (``design/netlist/vco_bias_mirrors.spice``).

Usage (with the KLayout module of the pinned install)::

    .venv/bin/python layout/draw_fingered_core.py --out layout/fingered-core
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import klayout.db as db

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "design"))
from recentre_netlist import SIZES, TOP  # noqa: E402

LAYERS = {
    "nwell": (21, 0), "comp": (22, 0), "poly": (30, 0), "pplus": (31, 0), "nplus": (32, 0),
    "contact": (33, 0), "m1": (34, 0), "m1lbl": (34, 10), "via1": (35, 0), "m2": (36, 0),
    "m2lbl": (36, 10), "sab": (49, 0), "resistor": (62, 0), "res_mk": (110, 5),
}

GATE_GAP = 0.52      # poly to poly across a contacted source/drain
END_DIFF = 0.44      # COMP past the outer gate
STRAP = 0.38         # metal-1 vertical width, the via pad width so no notch forms
SPACE = 1.3          # between neighbouring devices
TRACK = 0.38         # signal metal-2 track width
TRACK_GAP = 0.34
POWER_TRACK = 2.0

# Bottom-channel and top-channel tracks, listed from the row outwards.  The
# loop nodes are nearest the row, so their vertical stubs are the shortest.
TOP_TRACKS = ["s1p", "s1n", "s2p", "s2n", "n1a", "n1b", "n3a", "n4a", "n3b", "n4b",
              "n2a", "n2b", "clk_0", "clk_2", "clk_1", "clk_3", "VDD", "VSS"]
BOT_TRACKS = ["s1p", "s1n", "s2p", "s2n", "tail_bias", "takeoff_tail_bias",
              "b0", "b1", "b2", "b3", "b4", "VSS"]
PINS = ["VDD", "VSS", "tail_bias", "takeoff_tail_bias", "clk_0", "clk_1", "clk_2", "clk_3",
        "s1p", "s1n", "s2p", "s2n", "b0", "b1", "b2", "b3", "b4"]
# the netlist's names for the loop nodes
LABEL = {"s1p": "stage1_out_p", "s1n": "stage1_out_n", "s2p": "stage2_out_p", "s2n": "stage2_out_n"}


def label(net: str) -> str:
    return LABEL.get(net, net)


class Drawing:
    def __init__(self) -> None:
        self.layout = db.Layout()
        self.layout.dbu = 0.001
        self.cell = self.layout.create_cell(TOP)
        self.index = {name: self.layout.layer(*ld) for name, ld in LAYERS.items()}
        self.top_pins: list[tuple[str, float, float]] = []   # net, x, y the stub starts at
        self.bot_pins: list[tuple[str, float, float]] = []

    def box(self, layer: str, x0: float, y0: float, x1: float, y1: float) -> None:
        def snap(v: float) -> int:
            return int(round(v / 0.005)) * 5
        self.cell.shapes(self.index[layer]).insert(db.Box(snap(x0), snap(y0), snap(x1), snap(y1)))

    def square(self, layer: str, x: float, y: float, side: float) -> None:
        self.box(layer, x - side / 2, y - side / 2, x + side / 2, y + side / 2)

    def text(self, layer: str, name: str, x: float, y: float) -> None:
        self.cell.shapes(self.index[layer]).insert(
            db.Text(name, db.Trans(int(round(x * 1000)), int(round(y * 1000)))))

    def contacts(self, x: float, y0: float, y1: float) -> None:
        """A column of 0.22 um contacts centred on x inside y0..y1."""
        count = max(1, int((y1 - y0 - 0.14 - 0.22 + 1e-9) // 0.5) + 1)
        span = (count - 1) * 0.5
        first = (y0 + y1) / 2 - span / 2
        for i in range(count):
            self.square("contact", x, first + i * 0.5, 0.22)

    def mos(self, x0: float, kind: str, width: float, length: float, sd: list[str], gates: list[str]) -> float:
        """A multi-finger device at x0; returns its COMP width.  sd has one more entry than gates."""
        nf = len(gates)
        total = 2 * END_DIFF + nf * length + (nf - 1) * GATE_GAP
        self.box("comp", x0, 0, x0 + total, width)
        self.box("nplus" if kind == "n" else "pplus", x0 - 0.16, -0.23, x0 + total + 0.16, width + 0.23)
        for i, net in enumerate(sd):
            if i == 0:
                x = x0 + 0.18
            elif i == nf:
                x = x0 + total - 0.18
            else:
                x = x0 + END_DIFF + i * length + (i - 1) * GATE_GAP + GATE_GAP / 2
            self.contacts(x, 0, width)
            self.box("m1", x - STRAP / 2, 0.02, x + STRAP / 2, width - 0.02)
            self.top_pins.append((net, x, 0.02))
        for i, net in enumerate(gates):
            gx = x0 + END_DIFF + i * (length + GATE_GAP)
            cx = gx + length / 2
            self.box("poly", gx, -0.40, gx + length, width + 0.22)
            pad = max(length, 0.38)
            self.box("poly", cx - pad / 2, -0.72, cx + pad / 2, -0.34)
            self.square("contact", cx, -0.53, 0.22)
            self.box("m1", cx - STRAP / 2, -0.72, cx + STRAP / 2, -0.34)
            self.bot_pins.append((net, cx, -0.34))
        return total

    def resistor(self, x0: float, width: float, length: float, a: str, b: str, y: float = 0.0) -> float:
        """ppolyf_u_1k lying along x; x0 is its leftmost mark.  Returns the occupied width."""
        o = x0 + 1.04  # start of the resistive body
        top = y + width
        self.box("poly", o - 0.64, y, o + length + 0.64, top)
        self.box("res_mk", o, y, o + length, top)
        self.box("sab", o - 0.1, y - 0.28, o + length + 0.1, top + 0.28)
        self.box("resistor", o - 1.04, y - 0.4, o + length + 1.04, top + 0.4)
        self.box("pplus", o - 0.82, y - 0.18, o, top + 0.18)
        self.box("pplus", o + length, y - 0.18, o + length + 0.82, top + 0.18)
        for net, x in ((a, o - 0.46), (b, o + length + 0.46)):
            self.contacts(x, y, top)
            self.box("m1", x - STRAP / 2, y + 0.01, x + STRAP / 2, top - 0.01)
            self.top_pins.append((net, x, y + 0.01))
        return length + 2.08

    def ntap(self, x0: float, height: float, net: str) -> float:
        self.box("comp", x0, 0, x0 + 0.5, height)
        self.box("nplus", x0 - 0.16, -0.16, x0 + 0.66, height + 0.16)
        self.contacts(x0 + 0.25, 0, height)
        self.box("m1", x0 + 0.25 - STRAP / 2, 0.02, x0 + 0.25 + STRAP / 2, height - 0.02)
        self.top_pins.append((net, x0 + 0.25, 0.02))
        return 0.5


def fingers(total: float, unit_max: float) -> tuple[int, float]:
    count = max(1, int(-(-total // unit_max)))
    width = total / count
    if abs(round(width / 0.005) * 0.005 - width) > 1e-6:
        raise ValueError(f"{total} um does not split into {count} fingers on the 5 nm grid")
    return count, width


def mos_item(kind, total, length, drain, gate, source, unit_max=5.0):
    nf, width = fingers(total, unit_max)
    sd = [source if i % 2 == 0 else drain for i in range(nf + 1)]
    return ("mos", kind, width, length, sd, [gate] * nf)


def pfet_array(drain: str):
    """The 31 switched unit fingers of one side; bit k owns 2**k of them."""
    order = [4, 3, 4, 2, 4, 3, 4, 1, 4, 3, 4, 2, 4, 3, 4, 0, 4, 3, 4, 2, 4, 3, 4, 1, 4, 3, 4, 2, 4, 3, 4]
    assert [order.count(k) for k in range(5)] == [1, 2, 4, 8, 16]
    sd = ["VDD" if i % 2 == 0 else drain for i in range(len(order) + 1)]
    return ("mos", "p", SIZES["pfet_w"], SIZES["pfet_l"], sd, [f"b{k}" for k in order])


def stage_devices(tag: str, out_p: str, out_n: str, in_p: str, in_n: str, clk_p: str, clk_n: str, sizes=SIZES):
    fwd = sizes["fwd_w"]
    pf = sizes.get("feedback_w", fwd * 2 / 3)
    tail = (fwd + pf) * 5
    n1, n2, n3, n4 = (f"n{i}{tag}" for i in (1, 2, 3, 4))
    l = 0.28
    core = [
        mos_item("n", fwd, l, out_n, in_p, n1),
        mos_item("n", pf, l, out_n, out_p, n1),
        ("jump", out_n),
        ("jump", out_p),
        mos_item("n", pf, l, out_p, out_n, n1),
        mos_item("n", fwd, l, out_p, in_n, n1),
    ]
    parts = {
        "core": core,
        "load_n": ("res", sizes["load_w"], sizes["load_l"], out_n, n3),
        "load_p": ("res", sizes["load_w"], sizes["load_l"], n4, out_p),
        "takeoff_n": mos_item("n", fwd * 0.1, l, clk_n, out_p, n2),
        "takeoff_p": mos_item("n", fwd * 0.1, l, clk_p, out_n, n2),
        "tail": mos_item("n", tail, 1.0, n1, "tail_bias", "VSS"),
        "takeoff_tail": mos_item("n", tail * 0.1, 1.0, n2, "takeoff_tail_bias", "VSS"),
        "r3": ("res", sizes["takeoff_load_w"], sizes["takeoff_load_l"], clk_n, "VDD"),
        "r4": ("res", sizes["takeoff_load_w"], sizes["takeoff_load_l"], clk_p, "VDD"),
        "pfet_n": pfet_array(n3),
        "pfet_p": pfet_array(n4),
    }
    return parts


def row_items():
    a = stage_devices("a", "s1p", "s1n", "s2n", "s2p", "clk_0", "clk_2")
    b = stage_devices("b", "s2p", "s2n", "s1p", "s1n", "clk_1", "clk_3")
    items = [("pwell", [a["pfet_n"], a["pfet_p"]]),
             a["r3"], a["r4"], a["takeoff_tail"], a["tail"], a["takeoff_n"], a["takeoff_p"],
             a["load_n"], *a["core"], a["load_p"],
             ("jump", "VSS"),
             b["load_n"], *b["core"], b["load_p"],
             b["takeoff_n"], b["takeoff_p"], b["tail"], b["takeoff_tail"], b["r3"], b["r4"],
             ("pwell", [b["pfet_n"], b["pfet_p"]])]
    return items


def row_height(items) -> float:
    """The tallest device of the row (um); the upper routing channel starts above it.

    Both lie along x, so the vertical extent is the width: index 2 of a
    ``("mos", kind, width, ...)`` item and index 1 of a ``("res", width, length, ...)`` one.
    """
    widths = [i[2] for i in items if i[0] == "mos"]
    widths.extend(i[1] + (i[5] if len(i) > 5 else 0) for i in items if i[0] == "res")
    widths.extend(array[2] for i in items if i[0] == "pwell" for array in i[1])
    return max(*widths, SIZES["pfet_w"])


def draw(items=None, top_tracks=None, internal_labels=()) -> Drawing:
    items = row_items() if items is None else items
    d = Drawing()
    x = 0.0
    jumps: list[tuple[str, float]] = []
    previous = None
    for item in items:
        kind = item[0]
        if previous is not None:
            x += SPACE if not (kind == "jump" and previous == "jump") else 0.0
        if kind == "mos":
            x += d.mos(x, *item[1:])
        elif kind == "res":
            x += d.resistor(x, *item[1:])
        elif kind == "jump":
            x += 0.4
            jumps.append((item[1], x))
            x += 0.4
        else:  # a PMOS group in one n-well, with an n-tap at both ends
            x += 0.6
            start = x
            height = max(array[2] for array in item[1])
            well_net = item[2] if len(item) > 2 else "VDD"
            x += d.ntap(x, max(height, 0.5), well_net) + 0.9
            for array in item[1]:
                x += d.mos(x, *array[1:]) + 0.9
            x += d.ntap(x, max(height, 0.5), well_net)
            d.box("nwell", start - 0.6, -0.9, x + 0.6, max(height, 0.5) + 0.9)
            x += 0.9
        previous = kind
    row_right = x

    height = row_height(items)

    def tracks(names, start, direction):
        out = {}
        y = start
        for name in names:
            width = POWER_TRACK if name in ("VDD", "VSS") else TRACK
            out[name] = (y + direction * width / 2, width)
            y += direction * (width + TRACK_GAP)
        return out, y

    top, _ = tracks(TOP_TRACKS if top_tracks is None else top_tracks, height + 0.8, 1)
    bot, bot_end = tracks(BOT_TRACKS, -1.4, -1)

    spans: dict[tuple[str, str], list[float]] = {}

    def via(side, table, net, px, start_y):
        y, width = table[net]
        d.box("m1", px - STRAP / 2, min(start_y, y - 0.19), px + STRAP / 2, max(start_y, y + 0.19))
        d.box("m1", px - 0.19, y - 0.19, px + 0.19, y + 0.19)
        offsets = [0.0] if width < 1 else [-0.6, -0.08, 0.44]
        for off in offsets:
            if off:
                d.box("m1", px - 0.19, y + off - 0.19, px + 0.19, y + off + 0.19)
            d.square("via1", px, y + off, 0.26)
        if width >= 1:
            d.box("m1", px - STRAP / 2, y - 0.79, px + STRAP / 2, y + 0.63)
        spans.setdefault((side, net), []).append(px)

    for net, px, py in d.top_pins:
        via("top", top, net, px, py)
    for net, px, py in d.bot_pins:
        via("bot", bot, net, px, py)
    for net, px in jumps:
        via("top", top, net, px, bot[net][0])
        via("bot", bot, net, px, bot[net][0])

    # substrate tap bar under the bottom channel, tied to the bottom VSS track
    tap_y = bot_end - 1.2
    d.box("comp", 0, tap_y, row_right, tap_y + 0.5)
    d.box("pplus", -0.16, tap_y - 0.16, row_right + 0.16, tap_y + 0.66)
    d.box("m1", 0, tap_y + 0.06, row_right, tap_y + 0.44)
    n = int((row_right - 0.4) // 0.6)
    for i in range(n):
        d.square("contact", 0.25 + i * 0.6, tap_y + 0.25, 0.22)
    for px in [0.19 + k * 8.0 for k in range(int(row_right // 8) + 1)]:
        # only where no other metal-1 stub of the bottom channel stands
        if all(abs(px - other) > 0.7 for _, other, _ in d.bot_pins) and all(abs(px - o) > 0.7 for _, o in jumps):
            via("bot", bot, "VSS", px, tap_y + 0.25)

    for (side, net), xs in spans.items():
        table = top if side == "top" else bot
        y, width = table[net]
        x0, x1 = min(xs) - 0.19, max(xs) + 0.19
        if net in ("VDD", "VSS"):
            x0, x1 = 0.0, row_right
        x1 = max(x1, x0 + 0.5)
        d.box("m2", x0, y - width / 2, x1, y + width / 2)
        if net in PINS or net in internal_labels:
            d.text("m2lbl", label(net), x0 + 0.19, y)
    return d


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "layout" / "fingered-core")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    d = draw()
    options = db.SaveLayoutOptions()
    options.gds2_write_timestamps = False
    path = args.out / f"{TOP}.gds"
    d.layout.write(str(path), options)
    box = d.cell.bbox()
    print(f"{path}: {box.width() / 1000:.3f} x {box.height() / 1000:.3f} um")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
