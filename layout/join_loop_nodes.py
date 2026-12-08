#!/usr/bin/env python3
"""Join the eight open loop nodes of the upstream layout with via-1s.

The upstream GDS draws each stage of the ring as two mirrored halves of
``vco_core_segment``, and every segment leaves its loop node open: the metal-1
under the ``out_n`` / ``out_p`` label -- a resistor's end and a gate -- lies
under the metal-2 that routes the stage's drain node, and no via-1 joins them
(``layout/upstream-extraction/README.md``, issue #8). This script draws those
via-1s and nothing else, on a copy: nothing under ``upstream/`` is written,
and the result is this repository's first layout (issue #43).

One command reads ``upstream/gds/tt_um_mcml_vco.gds`` with the KLayout module,
inserts two via-1 squares into ``vco_core_segment`` -- one under each loop-node
label of that cell, so that its four instances carry eight -- and writes
``layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds`` with the record of every
via beside it (``vias.json``).

Where each via goes. A via is the gf180mcu cut, a fixed 0.26 um square
(DRM V1.1), on the layout's own 0.005 um grid, inside the metal-1 under its
label and inside the metal-2 over it by 0.015 um on every side: one grid step
over the deck's rule for metal-2 (V1.4a, 0.01 um; metal-1's is nothing). Of
the grid positions that keep it there, the one taken is farthest from every
contact of the cell -- the deck asks nothing between a via and a contact, but
a cut beside a cut is poor practice, and the overlap leaves a passage 0.29 um
wide below the gate contacts, clear of them -- then farthest from the edge of
the overlap, then nearest its centre. It also keeps the deck's via-1 spacing
from every via-1 the cell holds.

``--check`` verifies the committed pair without writing: the GDS is rebuilt
from the committed upstream GDS and compared byte for byte (it is written
without timestamps, so the pinned KLayout's writer gives the same bytes every
time), ``vias.json`` likewise, and, flat, the joined layout differs from the
upstream one in nothing but eight via-1 squares. ``--check --offline`` needs
no KLayout module: it reads both GDS files as record streams and checks that
the joined one is the upstream one with nothing but the two via-1 squares of
``vias.json`` added, and that the record's hashes are the files'.
Without ``--check`` the flow runs once and never overwrites.

From the repository root, with the pinned install's interpreter (the KLayout
module is needed)::

    .venv/bin/python layout/join_loop_nodes.py             # write; never overwrites
    .venv/bin/python layout/join_loop_nodes.py --check     # verify the committed pair
    .venv/bin/python layout/join_loop_nodes.py --check --offline   # the record streams only; no KLayout module
    .venv/bin/python layout/join_loop_nodes.py --vias      # the vias the rule places, as JSON
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import tempfile
from collections import Counter
from pathlib import Path

try:
    import klayout
    import klayout.db as db
except ImportError:  # the pure parts and --check's error path run without it
    klayout = db = None

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent

SOURCE = Path("upstream/gds/tt_um_mcml_vco.gds")
OUT_DIR = Path("layout/joined-loop-nodes")
GDS_NAME = "tt_um_mcml_vco_joined.gds"
VIAS_NAME = "vias.json"
TOP = "tt_um_mcml_vco"
CORE = "vco_core"
SEGMENT = "vco_core_segment"
MET1 = (34, 0)
VIA1 = (35, 0)
MET2 = (36, 0)
CONTACT = (33, 0)
LABEL = (34, 10)
LOOP_LABELS = ("out_n", "out_p")
#: The gf180mcu via-1: a fixed 0.26 um square (DRM V1.1) and its spacing (V1.2a).
VIA_UM = 0.26
VIA_SPACE_UM = 0.26
#: What each conductor keeps around a via. The deck asks 0.01 um of metal-2
#: (V1.4a) and nothing of metal-1 (V1.3a); this is one grid step more.
OVERLAP_UM = 0.015
#: The upstream layout's grid.
GRID_UM = 0.005
INSTANCES = 4
RULE = (
    "a fixed square on the grid, inside the metal-1 under the loop-node label and inside the "
    f"metal-2 over it by at least {OVERLAP_UM} um on every side; of those positions the one "
    "farthest from every contact of the cell, then farthest from the edge of that overlap, then "
    f"nearest its centre; at least the deck's {VIA_SPACE_UM} um from every via-1 the cell "
    "already holds"
)


class JoinError(RuntimeError):
    """The layout cannot be joined as this script finds it, or a committed file is not what it records."""


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _shown(path: Path) -> str:
    """A path as a message names it: from the repository root when it lies under it."""
    return path.relative_to(REPO_ROOT).as_posix() if path.is_relative_to(REPO_ROOT) else path.name


def _engine() -> str:
    """The KLayout version in use; the pinned install's is the one that wrote the committed GDS."""
    if db is None:
        raise JoinError(
            "joining needs the klayout module: run it with the pinned install's python"
        )
    return klayout.__version__


def _um(box, um: float) -> list[float]:
    return [round(box.left * um, 3), round(box.bottom * um, 3), round(box.right * um, 3), round(box.top * um, 3)]


def _edges(box) -> list:
    return list(db.Polygon(box).each_edge())


def _box_distance(a, b) -> int:
    """The Euclidean distance between two boxes that do not overlap."""
    dx = max(a.left - b.right, b.left - a.right, 0)
    dy = max(a.bottom - b.top, b.bottom - a.top, 0)
    return int(round((dx * dx + dy * dy) ** 0.5))


def _edges_distance(a, b) -> float:
    """The distance between two segments that do not cross."""
    return min(a.euclidian_distance(b.p1), a.euclidian_distance(b.p2),
               b.euclidian_distance(a.p1), b.euclidian_distance(a.p2))


def _box_edges_distance(box, edges) -> float:
    """The smallest distance from the boundary of ``box`` to any of ``edges``."""
    return min(_edges_distance(edge, other) for edge in _edges(box) for other in edges)


def _min_enclosure(box, region, um: float) -> float:
    """How far the via could grow on every side and still lie inside ``region``."""
    grid = int(round(GRID_UM / um))
    step = 0
    while (db.Region(box).sized((step + 1) * grid).inside(region)).count():
        step += 1
        if step > 1000:
            raise JoinError("the enclosure of a via does not close")
    return round(step * grid * um, 3)


def via_positions(layout) -> list[dict]:
    """One via-1 per loop-node label of ``SEGMENT``, in that cell's frame.

    The metal-1 island under the label and the metal-2 over it are both the
    cell's own shapes, so the via joins two shapes of one cell and every
    instance of the cell carries it.
    """
    um = layout.dbu
    cell = layout.cell(SEGMENT)
    if cell is None or layout.cell(TOP) is None:
        raise JoinError(f"the layout holds no {TOP} or no {SEGMENT}")

    def region(layer: tuple[int, int]):
        index = layout.find_layer(*layer)
        return db.Region(cell.shapes(index)) if index is not None else db.Region()

    met1, met2 = region(MET1).merged(), region(MET2).merged()
    contacts, vias = region(CONTACT), region(VIA1).merged()
    grid = int(round(GRID_UM / um))
    side = int(round(VIA_UM / um))
    if abs(side * um - VIA_UM) > 1e-9 or grid <= 0:
        raise JoinError(f"the database unit {um:g} m cannot carry a {VIA_UM} um via on a {GRID_UM} um grid")
    labels = []
    for shape in cell.shapes(layout.find_layer(*LABEL)).each():
        if shape.is_text() and shape.text.string in LOOP_LABELS:
            point = shape.text.position()
            labels.append((shape.text.string, point.x * um, point.y * um))
    found: list[dict] = []
    for name, x, y in sorted(labels):
        point = db.Point(int(round(x / um)), int(round(y / um)))
        under = met1.interacting(db.Region(db.Box(point, point).enlarged(1, 1)))
        if under.count() != 1:
            raise JoinError(
                f"the {name} label at ({x:g}, {y:g}) um lies on {under.count()} metal-1 shapes, not one"
            )
        window = under & met2.interacting(under)
        if window.count() != 1:
            raise JoinError(
                f"the {name} island at ({x:g}, {y:g}) um meets the metal-2 in {window.count()} pieces, not one"
            )
        bounds = window.bbox()
        edges = list(window[0].each_edge())
        inner = window.sized(-int(round(OVERLAP_UM / um)))
        cut_boxes = [cut.bbox() for cut in contacts.each()]
        via_boxes = [cut.bbox() for cut in vias.each()] if vias.count() else []
        best = None
        for left in range(-(-bounds.left // grid) * grid, bounds.right - side + 1, grid):
            for bottom in range(-(-bounds.bottom // grid) * grid, bounds.top - side + 1, grid):
                box = db.Box(left, bottom, left + side, bottom + side)
                if not db.Region(box).inside(inner).count():
                    continue
                to_contact = min(_box_distance(box, cut) for cut in cut_boxes)
                if via_boxes and min(_box_distance(box, cut) for cut in via_boxes) < VIA_SPACE_UM / um - 1e-9:
                    continue
                to_edge = round(_box_edges_distance(box, edges), 6)
                centre = box.center()
                key = (
                    to_contact,
                    to_edge,
                    -(abs(centre.x - bounds.center().x) + abs(centre.y - bounds.center().y)),
                )
                if best is None or key > best[0]:
                    best = (key, box, to_contact)
        if best is None:
            raise JoinError(f"the {name} island at ({x:g}, {y:g}) um has no room for a {VIA_UM} um via-1")
        box, to_contact = best[1], best[2]
        found.append({
            "label": name,
            "label_at_um": [round(x, 3), round(y, 3)],
            "met1_bbox_um": _um(under.bbox(), um),
            "window_bbox_um": _um(bounds, um),
            "box_um": _um(box, um),
            "nearest_contact_um": round(to_contact * um, 4),
            "nearest_via1_um": round(min(_box_distance(box, cut) for cut in via_boxes) * um, 4)
            if via_boxes else None,
            "met1_enclosure_um": _min_enclosure(box, met1.interacting(db.Region(box)), um),
            "met2_enclosure_um": _min_enclosure(box, met2.interacting(db.Region(box)), um),
        })
    if sorted(f["label"] for f in found) != sorted(LOOP_LABELS):
        raise JoinError(
            f"{SEGMENT} carries the loop-node labels {[f['label'] for f in found]}, not {list(LOOP_LABELS)}"
        )
    return found


def segment_transforms(layout) -> list:
    """Each instance path's transformation from the segment cell's frame to the top cell's."""
    top = layout.cell(TOP)
    found = []
    for instance in top.each_inst():
        if instance.cell.name != CORE:
            continue
        for inner in instance.cell.each_inst():
            if inner.cell.name == SEGMENT:
                found.append(db.Trans(instance.trans) * db.Trans(inner.trans))
    if len(found) != INSTANCES:
        raise JoinError(f"{TOP} holds {len(found)} instances of {SEGMENT}, not {INSTANCES}")
    return found


def placed(vias: list[dict], transforms: list, um: float) -> list[dict]:
    """Each via as every instance places it, in the top cell's frame."""
    out = []
    for via in vias:
        left, bottom, right, top = via["box_um"]
        box = db.Box(int(round(left / um)), int(round(bottom / um)), int(round(right / um)), int(round(top / um)))
        for trans in transforms:
            out.append({"label": via["label"], "box_um": _um(box.transformed(trans), um)})
    return sorted(out, key=lambda p: (p["box_um"][1], p["box_um"][0]))


def joined(source: Path) -> tuple:
    """The upstream layout with the via-1s drawn, the record of each via in the
    segment cell's frame, and the placed record in the top cell's frame."""
    engine = _engine()
    layout = db.Layout()
    layout.read(str(source))
    vias = via_positions(layout)
    shapes = layout.cell(SEGMENT).shapes(layout.find_layer(*VIA1) or layout.layer(*VIA1))
    for via in vias:
        left, bottom, right, top = via["box_um"]
        shapes.insert(db.Box(int(round(left / layout.dbu)), int(round(bottom / layout.dbu)),
                             int(round(right / layout.dbu)), int(round(top / layout.dbu))))
    return layout, vias, placed(vias, segment_transforms(layout), layout.dbu), engine


def _flat(layout, info) -> "db.Region":
    copy = layout.dup()
    copy.cell(TOP).flatten(-1)
    index = copy.find_layer(info.layer, info.datatype)
    return db.Region(copy.cell(TOP).shapes(index)) if index is not None else db.Region()


def _gds_real(raw: bytes) -> float:
    """A GDSII 8-byte real: a sign, a 7-bit exponent of 16 in excess of 64,
    and a 56-bit mantissa that is a fraction."""
    sign = -1.0 if raw[0] & 0x80 else 1.0
    exponent = (raw[0] & 0x7F) - 64
    return sign * int.from_bytes(raw[1:], "big") / 2 ** 56 * 16.0 ** exponent


def database_unit(library: dict) -> float:
    """The metres one database unit of a stream stands for, from its UNITS record."""
    units = library.get(hex(0x03))
    if units is None or len(units) != 16:
        raise JoinError("the stream holds no UNITS record")
    return _gds_real(units[8:])


def elements(path: Path) -> tuple[dict, Counter]:
    """The GDSII record stream of ``path``: its library records (header,
    name, units) and, per cell, every element as the very records it is
    written with. A pure reading of the file, KLayout or not, so that what
    the joined file adds to the upstream one can be counted without the
    module that wrote it. The records' timestamps are not kept."""
    library: dict[str, bytes] = {}
    cells: Counter = Counter()
    cell, element = None, None
    data = path.read_bytes()
    position = 0
    while position < len(data):
        length, kind = struct.unpack_from(">HB", data, position)
        record, body = kind & 0x7F, data[position + 4:position + length]
        position += length
        if record in (0x00, 0x02, 0x03):  # HEADER, LIBNAME, UNITS
            library[hex(record)] = body
        elif record == 0x06:  # STRNAME
            cell = body.rstrip(b"\x00").decode("ascii")
        elif record == 0x11:  # ENDEL
            cells[(cell, tuple(element))] += 1
            element = None
        elif element is not None:
            element.append((record, body))
        elif record not in (0x01, 0x04, 0x05, 0x07):  # not BGNLIB, ENDLIB, BGNSTR, ENDSTR
            element = [(record, body)]
    return library, cells


def via_element(via: dict, um: float) -> tuple:
    """The GDSII records that write one via as a closed square."""
    left, bottom, right, top = (int(round(v / um)) for v in via["box_um"])
    return (
        (0x08, b""), (0x0D, struct.pack(">h", VIA1[0])), (0x0E, struct.pack(">h", VIA1[1])),
        (0x10, struct.pack(">10i", left, bottom, left, top, right, top, right, bottom, left, bottom)),
    )


def stream_difference(source: Path, gds: Path) -> tuple[dict, Counter, Counter]:
    """What the joined stream holds that the upstream one does not, and the
    reverse: its library records if they differ (else empty), then the added
    and the removed elements."""
    before, after = elements(source), elements(gds)
    library = {} if before[0] == after[0] else {"upstream": before[0], "joined": after[0]}
    return library, after[1] - before[1], before[1] - after[1]


def flat_difference(before, after) -> dict[str, dict[str, int]]:
    """Per layer, the flat shapes the joined layout holds that the upstream one
    does not, and the reverse."""
    difference: dict[str, dict[str, int]] = {}
    layers = {(before.get_info(i).layer, before.get_info(i).datatype) for i in before.layer_indexes()}
    layers |= {(after.get_info(i).layer, after.get_info(i).datatype) for i in after.layer_indexes()}
    for layer, datatype in sorted(layers):
        info = db.LayerInfo(layer, datatype)
        a, b = _flat(before, info), _flat(after, info)
        added, removed = (b - a).count(), (a - b).count()
        if added or removed:
            difference[f"{layer}/{datatype}"] = {"added": added, "removed": removed}
    return difference


def record(source: Path, out_gds: Path, vias: list[dict], where: list[dict], engine: str) -> dict:
    return {
        "schema": "gf180-mcml-vco.joined-loop-nodes/1",
        "generated_by": "layout/join_loop_nodes.py",
        "source": source.relative_to(REPO_ROOT).as_posix(),
        "source_sha256": sha256_file(source),
        "output": _shown(out_gds),
        "output_sha256": sha256_file(out_gds),
        "engine": {"klayout_version": engine},
        "cell": SEGMENT,
        "instances": INSTANCES,
        "via": {"layer": list(VIA1), "size_um": VIA_UM, "grid_um": GRID_UM, "overlap_um": OVERLAP_UM,
                "rule": RULE},
        "vias": vias,
        "placed": where,
    }


def _write(layout, path: Path) -> None:
    """Write GDS2 without timestamps, so that the same layout gives the same bytes."""
    options = db.SaveLayoutOptions()
    options.gds2_write_timestamps = False
    layout.write(str(path), options)


def run(source: Path, out_dir: Path) -> dict:
    out_gds, out_json = out_dir / GDS_NAME, out_dir / VIAS_NAME
    if out_gds.exists() or out_json.exists():
        raise JoinError(f"{out_gds.relative_to(REPO_ROOT)} already exists; the flow never overwrites")
    layout, vias, where, engine = joined(source)
    out_dir.mkdir(parents=True, exist_ok=True)
    _write(layout, out_gds)
    written = record(source, out_gds, vias, where, engine)
    out_json.write_text(json.dumps(written, indent=2) + "\n", encoding="utf-8")
    return written


def verify(out_dir: Path, with_module: bool = True) -> list[str]:
    """Problems with the committed pair under ``out_dir``; empty when it is
    what this script derives. Without ``with_module`` only what the record
    streams say is checked."""
    gds, vias_json = out_dir / GDS_NAME, out_dir / VIAS_NAME
    for path in (gds, vias_json):
        if not path.is_file():
            return [f"{_shown(path)}: missing; run layout/join_loop_nodes.py"]
    shown = _shown(gds)
    problems: list[str] = []
    source = REPO_ROOT / SOURCE
    have = json.loads(vias_json.read_text(encoding="utf-8"))
    if have.get("source_sha256") != sha256_file(source):
        problems.append(f"{VIAS_NAME}: does not record the sha256 of {SOURCE.as_posix()}")
    if have.get("output_sha256") != sha256_file(gds):
        problems.append(f"{VIAS_NAME}: does not record the sha256 of {shown}")
    library, added, removed = stream_difference(source, gds)
    um = database_unit(elements(source)[0]) * 1e6
    expected = Counter((SEGMENT, via_element(via, um)) for via in have.get("vias", []))
    if library or removed or added != expected:
        problems.append(
            f"{shown}: as a record stream it is not {SOURCE.as_posix()} with the vias of {VIAS_NAME} added: "
            f"library {library or 'unchanged'}, {sum(added.values())} element(s) added, "
            f"{sum(removed.values())} removed"
        )
    if not with_module:
        return problems
    layout, vias, where, engine = joined(source)
    with tempfile.TemporaryDirectory() as tmp:
        rebuilt = Path(tmp) / GDS_NAME
        _write(layout, rebuilt)
        if sha256_file(rebuilt) != sha256_file(gds):
            return [f"{gds.relative_to(REPO_ROOT).as_posix()}: not what {SOURCE.as_posix()} builds"]
    problems = []
    want = record(source, gds, vias, where, engine)
    have = json.loads(vias_json.read_text(encoding="utf-8"))
    if have != want:
        problems.append(f"{vias_json.relative_to(REPO_ROOT).as_posix()}: not the record the script derives")
    before = db.Layout()
    before.read(str(source))
    after = db.Layout()
    after.read(str(gds))
    difference = flat_difference(before, after)
    expected = {f"{VIA1[0]}/{VIA1[1]}": {"added": INSTANCES * len(vias), "removed": 0}}
    if difference != expected:
        problems.append(
            f"{gds.relative_to(REPO_ROOT).as_posix()}: differs from the upstream layout by {difference}"
        )
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Join the eight open loop nodes of the upstream layout with via-1s (issue #43)."
    )
    parser.add_argument("--check", action="store_true", help="do not write; verify the committed pair")
    parser.add_argument("--offline", action="store_true",
                        help="with --check: read the record streams only; needs no KLayout module")
    parser.add_argument("--vias", action="store_true",
                        help="print the via-1s the rule places, in the segment cell's frame, as JSON and exit")
    parser.add_argument("--out-dir", default=str(OUT_DIR),
                        help="where the GDS and its record live (default: layout/joined-loop-nodes)")
    args = parser.parse_args(argv)
    if args.offline and not args.check:
        parser.error("--offline goes with --check")
    out_dir = (REPO_ROOT / args.out_dir).resolve()
    try:
        if args.vias:
            _engine()
            layout = db.Layout()
            layout.read(str(REPO_ROOT / SOURCE))
            print(json.dumps(via_positions(layout), indent=2))
            return 0
        if args.check:
            problems = verify(out_dir, with_module=not args.offline)
            for problem in problems:
                print(f"layout/join_loop_nodes.py: {problem}", file=sys.stderr)
            return 0 if not problems else 1
        written = run(REPO_ROOT / SOURCE, out_dir)
        for via in written["vias"]:
            print(f"{via['label']}: via-1 at {via['box_um']} um in {SEGMENT}, "
                  f"{via['nearest_contact_um']} um from the nearest contact")
        print(f"{(out_dir / GDS_NAME).relative_to(REPO_ROOT).as_posix()}")
        return 0
    except (JoinError, OSError, ValueError) as exc:
        print(f"layout/join_loop_nodes.py: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
