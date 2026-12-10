#!/usr/bin/env python3
"""Tests for layout/join_loop_nodes.py and the pair it wrote.

Run from the repository root with

    python3 -m unittest discover -s layout/tests -v

The record-stream parts need no KLayout module: the committed GDS is read as
GDSII records and held to what the script derives from ``vias.json`` -- the
upstream stream plus two via-1 squares -- and the committed record to the
hashes of the files it names. The tests that read the layout's geometry, the
islands before and after joining, need the KLayout module of the pinned
install and are skipped without it.
"""

from __future__ import annotations

import json
import shutil
import struct
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "layout"))
sys.path.insert(0, str(REPO_ROOT / "sim"))

import join_loop_nodes as j  # noqa: E402

OUT = REPO_ROOT / j.OUT_DIR
GDS = OUT / j.GDS_NAME
SOURCE = REPO_ROOT / j.SOURCE
RECORD = json.loads((OUT / j.VIAS_NAME).read_text())
#: The upstream author's own checksum of the GDS (upstream/SHA256SUMS).
SOURCE_SHA256 = "073861376a3c61a1ee79bf2a9ca1a03a4e814f5d651ff1147825d01cec08b52d"
#: The eight vias as the four instances place them (um), in the top cell's
#: frame: two per instance, at the x of the stage's half and the y of its label.
PLACED_X = {165.885, 165.885 + 0.26, 220.355, 220.355 + 0.26}
PLACED_Y = (23.645, 24.535, 31.935, 32.825)

HAS_KLAYOUT = j.db is not None


class StreamTests(unittest.TestCase):
    """The committed GDS as a record stream, and the record beside it."""

    def test_the_committed_pair_passes_the_offline_check(self):
        self.assertEqual(j.verify(OUT, with_module=False), [])

    def test_upstream_is_unchanged_and_the_record_names_both_files_by_hash(self):
        self.assertEqual(j.sha256_file(SOURCE), SOURCE_SHA256)
        self.assertEqual(RECORD["source_sha256"], SOURCE_SHA256)
        self.assertEqual(RECORD["output_sha256"], j.sha256_file(GDS))
        self.assertEqual(RECORD["source"], j.SOURCE.as_posix())
        self.assertEqual(RECORD["output"], GDS.relative_to(REPO_ROOT).as_posix())
        self.assertEqual((RECORD["cell"], RECORD["instances"]), (j.SEGMENT, 4))
        self.assertEqual(RECORD["via"], {"layer": [35, 0], "size_um": 0.26, "grid_um": 0.005,
                                         "overlap_um": 0.015, "rule": j.RULE})

    def test_two_vias_in_the_segment_cell_eight_in_the_layout(self):
        vias = RECORD["vias"]
        self.assertEqual([v["label"] for v in vias], ["out_n", "out_p"])
        for via in vias:
            left, bottom, right, top = via["box_um"]
            self.assertEqual((round(right - left, 6), round(top - bottom, 6)), (0.26, 0.26))
            for value in via["box_um"] + via["label_at_um"]:
                self.assertAlmostEqual(value / 0.005, round(value / 0.005), places=6)
            self.assertEqual((via["met1_enclosure_um"], via["met2_enclosure_um"]), (0.015, 0.015))
            self.assertGreaterEqual(via["nearest_contact_um"], 0.1)
            self.assertGreaterEqual(via["nearest_via1_um"], 0.26)
        self.assertEqual(len(RECORD["placed"]), 8)
        for placed in RECORD["placed"]:
            left, bottom, right, top = placed["box_um"]
            self.assertIn(left, PLACED_X)
            self.assertIn(bottom, PLACED_Y)
            self.assertAlmostEqual(right - left, 0.26)
            self.assertAlmostEqual(top - bottom, 0.26)
            self.assertIn(placed["label"], ("out_n", "out_p"))
        self.assertEqual(Counter(p["label"] for p in RECORD["placed"]), {"out_n": 4, "out_p": 4})

    def test_the_joined_stream_is_the_upstream_one_plus_the_two_vias(self):
        library, added, removed = j.stream_difference(SOURCE, GDS)
        self.assertEqual((library, removed), ({}, Counter()))
        self.assertEqual(added, Counter((j.SEGMENT, j.via_element(via, 0.001)) for via in RECORD["vias"]))
        self.assertEqual(sum(added.values()), 2)
        for (cell, element), _count in added.items():
            self.assertEqual([record for record, _ in element], [0x08, 0x0D, 0x0E, 0x10])
            self.assertEqual((element[1][1], element[2][1]), (struct.pack(">h", 35), struct.pack(">h", 0)))
            flat = struct.unpack(">10i", element[3][1])
            corners = [(x, y) for x, y in zip(flat[0::2], flat[1::2])]
            left, bottom, right, top = (int(round(v / 0.001)) for v in next(
                via for via in RECORD["vias"] if via["box_um"][0] * 1000 == corners[0][0])["box_um"])
            self.assertEqual(corners, [(left, bottom), (left, top), (right, top), (right, bottom), (left, bottom)])

    def test_the_database_unit_is_read_from_the_units_record(self):
        self.assertEqual(j.database_unit(j.elements(SOURCE)[0]) * 1e6, 0.001)
        self.assertEqual(j._gds_real(bytes(8)), 0.0)
        self.assertEqual(j._gds_real(bytes([0x41, 0x10] + [0] * 6)), 1.0)
        self.assertEqual(j._gds_real(bytes([0xC1, 0x10] + [0] * 6)), -1.0)
        self.assertEqual(j._gds_real(bytes([0x41, 0x11, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])), 17 / 16)

    def test_a_gds_that_is_not_the_upstream_one_plus_the_vias_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp)
            shutil.copy(OUT / j.VIAS_NAME, copy / j.VIAS_NAME)
            shutil.copy(SOURCE, copy / j.GDS_NAME)
            problems = j.verify(copy, with_module=False)
            self.assertEqual(len(problems), 2, problems)
            self.assertTrue(any("does not record the sha256" in p for p in problems))
            self.assertTrue(any("as a record stream" in p and "0 element(s) added" in p for p in problems))
            shutil.copy(GDS, copy / j.GDS_NAME)
            record = dict(RECORD, vias=RECORD["vias"] + [dict(RECORD["vias"][0], label="out_p")])
            (copy / j.VIAS_NAME).write_text(json.dumps(record))
            problems = j.verify(copy, with_module=False)
            self.assertEqual(len(problems), 1, problems)
            self.assertIn("2 element(s) added", problems[0])

    def test_a_missing_pair_is_one_problem(self):
        with tempfile.TemporaryDirectory() as tmp:
            problems = j.verify(Path(tmp), with_module=False)
            self.assertEqual(len(problems), 1)
            self.assertIn("missing", problems[0])

    def test_the_extraction_set_of_the_joined_gds_is_what_extract_upstream_derives_from_it(self):
        import extract_upstream as x

        self.assertEqual(x.verify(OUT, with_tools=False), [])
        manifest = json.loads((OUT / "manifest.json").read_text())
        self.assertEqual(x.manifest_gds(manifest), GDS.relative_to(REPO_ROOT))
        self.assertIn("layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds", (OUT / x.REFERENCE_NAME).read_text())
        self.assertIn("* tt_um_mcml_vco, extracted from layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds",
                      (OUT / x.DUT_NAME).read_text())

    def test_the_extraction_manifest_names_the_joined_gds_by_the_same_hash(self):
        manifest = json.loads((OUT / "manifest.json").read_text())
        self.assertEqual(manifest["inputs"][GDS.relative_to(REPO_ROOT).as_posix()], RECORD["output_sha256"])
        self.assertEqual(manifest["exit_codes"], {"drc": 0, "extract": 0, "pex": 0, "lvs": 3})
        self.assertEqual(manifest["summary"]["drc"], {"status": "clean", "violation_count": 0})
        self.assertEqual((manifest["summary"]["lvs"]["error_count"], manifest["summary"]["lvs"]["mismatch_count"]), (8, 14))
        self.assertEqual(manifest["summary"]["extract"]["net_count"], 37)


@unittest.skipUnless(HAS_KLAYOUT, "the klayout module of the pinned install is required")
class LayoutTests(unittest.TestCase):
    """The joined layout's geometry, read with the KLayout module."""

    @classmethod
    def setUpClass(cls):
        import klayout.db as db

        cls.db = db
        cls.upstream = db.Layout()
        cls.upstream.read(str(SOURCE))
        cls.joined_layout = db.Layout()
        cls.joined_layout.read(str(GDS))

    def test_the_committed_pair_passes_the_full_check(self):
        self.assertEqual(j.verify(OUT), [])

    def test_flat_the_joined_layout_differs_from_upstream_by_eight_via1_squares_and_nothing_else(self):
        self.assertEqual(j.flat_difference(self.upstream, self.joined_layout),
                         {"35/0": {"added": 8, "removed": 0}})

    def test_every_island_carries_one_via_and_reaches_the_metal2_above_it(self):
        import extract_upstream as x

        before = x.islands()
        after = x.islands(Path(GDS.relative_to(REPO_ROOT)))
        self.assertEqual(len(after), 8)
        for island in after:
            self.assertEqual(island["via1_on_island"], 1)
            self.assertGreaterEqual(island["connected"]["met2"], 1)
            self.assertGreaterEqual(island["connected"]["via1"], 1)
        self.assertTrue(all(island["via1_on_island"] == 0 for island in before))

    def test_the_four_load_islands_join_a_drain_node_and_the_four_tied_off_islands_join_ground(self):
        import extract_upstream as x

        after = x.islands(Path(GDS.relative_to(REPO_ROOT)))
        loads = [i for i in after if abs(i["at_um"][0] - 165.66) < 1]
        tied = [i for i in after if abs(i["at_um"][0] - 220.84) < 1]
        self.assertEqual((len(loads), len(tied)), (4, 4))
        for island in loads:
            self.assertEqual(len(island["labels_on_net"]), 1)
            self.assertEqual(island["labels_on_net"][0].split("@")[0], island["label"])
            self.assertEqual((island["connected"]["contact"], island["connected"]["poly2"]), (20, 4))
        for island in tied:
            self.assertEqual(len(island["labels_on_net"]), 6)  # two GND labels and the four out_* of these islands
            self.assertTrue(any(label.startswith("GND@") for label in island["labels_on_net"]))
            self.assertGreaterEqual(island["connected"]["contact"], 800)

    def test_the_rule_is_deterministic_and_keeps_its_margins(self):
        first = j.via_positions(self.upstream)
        second = j.via_positions(self.upstream)
        self.assertEqual(first, second)
        self.assertEqual(first, RECORD["vias"])
        um = self.upstream.dbu
        cell = self.upstream.cell(j.SEGMENT)
        met1 = self.db.Region(cell.shapes(self.upstream.find_layer(*j.MET1))).merged()
        met2 = self.db.Region(cell.shapes(self.upstream.find_layer(*j.MET2))).merged()
        contacts = self.db.Region(cell.shapes(self.upstream.find_layer(*j.CONTACT)))
        for via in first:
            left, bottom, right, top = (int(round(v / um)) for v in via["box_um"])
            box = self.db.Box(left, bottom, right, top)
            probe = self.db.Region(box)
            self.assertTrue(probe.inside(met1.sized(-int(round(j.OVERLAP_UM / um)))).count())
            self.assertTrue(probe.inside(met2.sized(-int(round(j.OVERLAP_UM / um)))).count())
            self.assertTrue((probe & contacts).is_empty())
            self.assertTrue(probe.separation_check(contacts, int(round(0.1 / um))).is_empty())
            self.assertFalse(probe.separation_check(contacts, int(round(0.25 / um))).is_empty())

    def test_a_layout_without_the_segment_cell_or_its_labels_is_refused(self):
        broken = self.upstream.dup()
        broken.cell(j.SEGMENT).shapes(broken.find_layer(*j.LABEL)).clear()
        with self.assertRaises(j.JoinError):
            j.via_positions(broken)
        lone = self.db.Layout()
        lone.cell("elsewhere")
        with self.assertRaises(j.JoinError):
            j.via_positions(lone)


if __name__ == "__main__":
    unittest.main()
