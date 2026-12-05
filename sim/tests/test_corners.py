#!/usr/bin/env python3
"""Unit tests for the corner matrix: the resistor family crossed with the
five MOS corners. No PDK and no ngspice required, except one test that reads
the real model library when the pinned PDK is installed.

    python3 -m unittest sim/tests/test_corners.py -v
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from harness import corners, report  # noqa: E402

MOS_SECTIONS = ("typical", "ff", "ss", "fs", "sf")
RESISTOR_SECTIONS = ("res_typical", "res_ff", "res_ss")


class AxisTests(unittest.TestCase):
    def test_default_temperatures_are_this_blocks_three(self):
        """Issue #3 names -40, 25 and 125 C (not the generic 27 C)."""
        self.assertEqual(corners.DEFAULT_TEMPERATURES_C, (-40.0, 25.0, 125.0))

    def test_families_are_mos_then_resistor(self):
        self.assertEqual(corners.FAMILIES, ("mos", "resistor"))


class SectionTests(unittest.TestCase):
    def test_typical_mos_section_is_spelled_typical_though_the_corner_is_tt(self):
        self.assertEqual(corners.CORNERS["tt"].section("mos"), "typical")
        self.assertEqual(corners.CORNERS["tt"].section("resistor"), "res_typical")

    def test_resistor_corners_are_named_for_the_resistance(self):
        """The library's fast corner (res_ff) is the LOW sheet resistance."""
        self.assertEqual(corners.CORNERS["res_min"].sections, ("typical", "res_ff"))
        self.assertEqual(corners.CORNERS["res_max"].sections, ("typical", "res_ss"))

    def test_mos_corners_hold_resistors_at_typical_and_keep_their_ids(self):
        for name in ("ff", "ss", "fs", "sf"):
            with self.subTest(corner=name):
                self.assertEqual(corners.CORNERS[name].sections, (name, "res_typical"))
        self.assertEqual(corners.CORNERS["ss"].name, "ss")

    def test_composites_are_named_for_both_skews(self):
        self.assertEqual(corners.CORNERS["ss_res_max"].sections, ("ss", "res_ss"))
        self.assertEqual(corners.CORNERS["sf_res_min"].sections, ("sf", "res_ff"))
        self.assertIn("resistors high", corners.CORNERS["ss_res_max"].description)


class CrossMatrixTests(unittest.TestCase):
    def test_cross_is_every_mos_section_with_every_resistor_section(self):
        bundles = {corner.sections for corner in corners.resolve_corners(["mos_x_res"])}
        self.assertEqual(
            bundles,
            {(mos, resistor) for mos in MOS_SECTIONS for resistor in RESISTOR_SECTIONS},
        )

    def test_cross_has_fifteen_distinct_names_and_bundles(self):
        cross = corners.resolve_corners(["mos_x_res"])
        self.assertEqual(len(cross), 15)
        self.assertEqual(len({corner.name for corner in cross}), 15)
        self.assertEqual(len({corner.sections for corner in cross}), 15)

    def test_every_registered_corner_is_a_distinct_bundle(self):
        corners_all = list(corners.CORNERS.values())
        self.assertEqual(len({c.sections for c in corners_all}), len(corners_all))

    def test_single_axis_sets_isolate_one_family(self):
        res = corners.resolve_corners(["res"])
        self.assertEqual([c.name for c in res], ["tt", "res_min", "res_max"])
        self.assertEqual({c.section("mos") for c in res}, {"typical"})
        mos = corners.resolve_corners(["mos"])
        self.assertEqual([c.name for c in mos], ["tt", "ff", "ss", "fs", "sf"])
        self.assertEqual({c.section("resistor") for c in mos}, {"res_typical"})

    def test_full_cross_grid_is_135_unique_points(self):
        grid = corners.build_grid(
            corners.resolve_corners(["mos_x_res"]),
            corners.DEFAULT_TEMPERATURES_C,
            corners.supply_points(),
        )
        self.assertEqual(len(grid), 15 * 3 * 3)
        self.assertEqual(len({point.corner_id for point in grid}), 135)
        self.assertEqual(grid[0].corner_id, "tt_-40c_2.97v")
        self.assertEqual(grid[-1].corner_id, "sf_res_max_125c_3.63v")

    def test_only_the_cross_is_a_full_matrix(self):
        """Five MOS corners at every temperature and supply is NOT the full
        matrix here: the resistors are still at typical."""
        tb = SimpleNamespace(nominal_supply_v=3.3)
        supplies = corners.supply_points()

        def conformance(selection):
            return report.matrix_conformance(
                tb, corners.build_grid(corners.resolve_corners([selection]), (-40, 25, 125), supplies)
            )

        full = conformance("mos_x_res")
        self.assertTrue(full["full"], full["missing"])
        mos = conformance("mos")
        self.assertFalse(mos["full"])
        self.assertEqual(len(mos["missing"]), 1)
        self.assertIn("process: missing", mos["missing"][0])
        self.assertIn("typical/res_ff", mos["missing"][0])
        self.assertIn("every MOS section with every resistor section", mos["missing"][0])
        self.assertFalse(conformance("res")["full"])

    def test_full_matrix_needs_25_c_not_27_c(self):
        tb = SimpleNamespace(nominal_supply_v=3.3)
        grid = corners.build_grid(corners.resolve_corners(["mos_x_res"]), (-40, 27, 125), [3.3])
        conformance = report.matrix_conformance(tb, grid)
        self.assertFalse(conformance["full"])
        self.assertTrue(any("25 C" in gap for gap in conformance["missing"]))

    def test_sabotage_collapses_both_families_to_typical(self):
        sabotaged = corners.sabotage(corners.resolve_corners(["mos_x_res"]))
        self.assertEqual({corner.sections for corner in sabotaged}, {("typical", "res_typical")})
        self.assertEqual(
            [corner.name for corner in sabotaged],
            [corner.name for corner in corners.resolve_corners(["mos_x_res"])],
        )

    def test_unknown_corner_is_rejected(self):
        with self.assertRaises(corners.CornerSelectionError):
            corners.resolve_corners(["res_typical"])


class LibrarySectionTests(unittest.TestCase):
    def test_top_level_sections_are_listed_and_nested_includes_are_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "sm141064.ngspice"
            lib.write_text(
                "* header\n"
                ".LIB typical\n"
                ".lib 'sm141064.spice' nfet_03v3_t\n"
                ".endl typical\n"
                ".lib res_ss\n"
                ".lib res_typical\n"
                ".endl res_typical\n"
                ".lib \"quoted.spice\" ff\n"
            )
            self.assertEqual(corners.library_sections(lib), {"typical", "res_ss", "res_typical"})

    def test_missing_sections_names_the_corner_and_the_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "lib.ngspice"
            lib.write_text(".lib typical\n.lib res_typical\n")
            bad = corners.missing_sections(
                [corners.CORNERS["tt"], corners.CORNERS["res_max"]], lib
            )
            self.assertEqual(bad, {"res_max": ["res_ss"]})
            self.assertEqual(corners.missing_sections([corners.CORNERS["tt"]], lib), {})

    def test_every_corner_section_exists_in_the_pinned_library(self):
        """Skipped unless the pinned PDK is installed: the whole matrix is
        real only if the library defines every section it selects."""
        from harness.pdk import PdkConfigError, PdkNotFound, find_pdk

        try:
            pdk = find_pdk(SIM_DIR)
        except (PdkNotFound, PdkConfigError):
            self.skipTest("gf180mcu PDK not installed")
        self.assertEqual(corners.missing_sections(list(corners.CORNERS.values()), pdk.model_lib), {})
        # The spelling the issue quotes, `res_min` / `res_max`, is not the
        # library's: this is the fact that forces the mapping above.
        self.assertTrue({"res_min", "res_max"}.isdisjoint(corners.library_sections(pdk.model_lib)))


def level(axis: str, label: str, **params) -> corners.SweepValue:
    return corners.SweepValue(axis, label, tuple(params.items()))


class SweepTests(unittest.TestCase):
    """A design-parameter sweep crossed with the PVT grid (issue #5)."""

    def setUp(self):
        self.pvt = corners.build_grid(corners.resolve_corners(["tt", "ff"]), [25.0], [3.3, 3.63])
        self.tail = (level("tail_current", "64u", tail_current="64u"),
                     level("tail_current", "128u", tail_current="128u"))
        self.code = (level("load_code", "0", bit_0="0", bit_1="0"),
                     level("load_code", "1", bit_0="1", bit_1="0"))

    def test_a_swept_point_keeps_its_pvt_id_and_appends_one_tag_per_axis(self):
        point = corners.expand_sweep(self.pvt[:1], [self.tail, self.code])[-1]
        self.assertEqual(point.corner_id, "tt_25c_3.30v_tail_current-128u_load_code-1")
        self.assertEqual(point.corner.name, "tt")
        self.assertEqual(point.temp_c, 25.0)
        self.assertEqual(point.vdd, 3.3)
        unswept = self.pvt[0]
        self.assertEqual(unswept.corner_id, "tt_25c_3.30v")
        self.assertEqual(unswept.sweep, ())
        self.assertEqual(unswept.sweep_params(), ())

    def test_the_grid_is_pvt_major_with_the_first_axis_slowest(self):
        grid = corners.expand_sweep(self.pvt, [self.tail, self.code])
        self.assertEqual(
            [point.corner_id for point in grid],
            [
                "tt_25c_3.30v_tail_current-64u_load_code-0",
                "tt_25c_3.30v_tail_current-64u_load_code-1",
                "tt_25c_3.30v_tail_current-128u_load_code-0",
                "tt_25c_3.30v_tail_current-128u_load_code-1",
                "tt_25c_3.63v_tail_current-64u_load_code-0",
                "tt_25c_3.63v_tail_current-64u_load_code-1",
                "tt_25c_3.63v_tail_current-128u_load_code-0",
                "tt_25c_3.63v_tail_current-128u_load_code-1",
                "ff_25c_3.30v_tail_current-64u_load_code-0",
                "ff_25c_3.30v_tail_current-64u_load_code-1",
                "ff_25c_3.30v_tail_current-128u_load_code-0",
                "ff_25c_3.30v_tail_current-128u_load_code-1",
                "ff_25c_3.63v_tail_current-64u_load_code-0",
                "ff_25c_3.63v_tail_current-64u_load_code-1",
                "ff_25c_3.63v_tail_current-128u_load_code-0",
                "ff_25c_3.63v_tail_current-128u_load_code-1",
            ],
        )
        corners.check_unique_artifact_ids(grid)  # every level has its own artifacts

    def test_without_an_axis_the_grid_is_returned_unswept(self):
        for axes in ((), ([],), ((), ())):
            with self.subTest(axes=axes):
                grid = corners.expand_sweep(self.pvt, axes)
                self.assertEqual([point.corner_id for point in grid],
                                 [point.corner_id for point in self.pvt])
                self.assertTrue(all(point.sweep == () for point in grid))
        grid = corners.expand_sweep(self.pvt, [self.tail])
        self.assertEqual(len(grid), 2 * len(self.pvt))
        self.assertTrue(all(len(point.sweep) == 1 for point in grid))

    def test_a_point_records_its_levels_and_the_parameters_they_assign(self):
        point = corners.expand_sweep(self.pvt[:1], [self.tail, self.code])[1]
        self.assertEqual(
            point.sweep_params(),
            (("tail_current", "64u"), ("bit_0", "1"), ("bit_1", "0")),
        )
        self.assertEqual(point.as_dict()["sweep"], {"tail_current": "64u", "load_code": "1"})
        self.assertEqual(
            point.as_dict()["sweep_params"],
            {"tail_current": "64u", "bit_0": "1", "bit_1": "0"},
        )
        self.assertNotIn("sweep", self.pvt[0].as_dict())  # an unswept record reads as before

    def test_an_axis_lists_its_labels_and_its_parameters(self):
        axis = corners.SweepAxis("load_code", self.code)
        self.assertEqual(axis.labels, ("0", "1"))
        self.assertEqual(axis.param_names, ("bit_0", "bit_1"))
        self.assertEqual(self.tail[0].tag, "tail_current-64u")


if __name__ == "__main__":
    unittest.main()
