#!/usr/bin/env python3
"""The bench that runs the upstream layout as extracted, with parasitics,
over the corners of the maximum-frequency benches (issue #8): what it sweeps,
what its fragment contains, how it differs from the schematic bench it is
compared with, and the reader that tabulates one against the other. No PDK
and no ngspice is required, except the integration tests, which are skipped
when either is missing.

    python3 -m unittest sim/tests/test_max_frequency_extracted.py -v
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SIM_DIR.parent
sys.path.insert(0, str(SIM_DIR))
sys.path.insert(0, str(REPO_ROOT / "design"))
sys.path.insert(0, str(REPO_ROOT / "layout"))

import export_netlist as en  # noqa: E402
import extract_upstream  # noqa: E402
from _fixtures import REQUIRES_TOOLS  # noqa: E402
from harness import cli, corners, oscillator, runner, stress  # noqa: E402

EXTRACTED = str(SIM_DIR / "max-frequency-extracted")
SUPPLY = str(SIM_DIR / "max-frequency-supply-load")
DUT = REPO_ROOT / "layout/upstream-extraction/tt_um_mcml_vco.extracted.spice"
FRAGMENT = Path(EXTRACTED) / "testbench/tb_max_frequency_extracted.spice"
SCHEMATIC_FRAGMENT = Path(SUPPLY) / "testbench/tb_max_frequency_supply_load.spice"
DIAGNOSTICS = SIM_DIR / "max-frequency-extracted/diagnostics"

#: The tile's pins the circuit lives on, and the ones that carry nothing.
CIRCUIT_PINS = ("GND", "VDD", "clk_0_n", "clk_0_p", "clk_1_n", "clk_1_p",
                "takeoff_tail_bias", "tail_bias")
ISLANDS = ("out_n", "out_n_1", "out_n_2", "out_n_3", "out_p", "out_p_1", "out_p_2", "out_p_3")
UNUSED = ("ua_7_", "ua_6_", *(f"uio_in_{k}_" for k in range(7, -1, -1)),
          *(f"ui_in_{k}_" for k in range(7, -1, -1)), "rst_n", "clk", "ena")


def cards(text: str, pattern: str) -> list[str]:
    return re.findall(r"(?m)^(?:" + pattern + r")\s+\S.*$", text)


def load_diagnostics():
    sys.path.insert(0, str(DIAGNOSTICS))
    import schematic_against_extracted

    return schematic_against_extracted


class ManifestTests(unittest.TestCase):
    """The extracted bench against the schematic bench it is compared with."""

    @classmethod
    def setUpClass(cls):
        cls.extracted = cli.load(EXTRACTED)
        cls.schematic = cli.load(SUPPLY)
        cls.manifests = {
            str(bench): json.loads((Path(bench) / "testbench/tb.json").read_text())
            for bench in (EXTRACTED, SUPPLY)
        }

    def osc(self, bench):
        tb = self.extracted if bench == EXTRACTED else self.schematic
        return oscillator.parse_oscillator(
            {"analyses": tb.analyses[:1], "oscillator": self.manifests[bench]["oscillator"]},
            Path("tb.json"),
        )

    def test_the_sweep_the_corners_and_the_measurement_are_the_schematic_bench_s(self):
        extracted, schematic = self.extracted, self.schematic
        self.assertEqual(extracted.sweep, schematic.sweep)
        self.assertEqual(extracted.corners, schematic.corners)
        self.assertEqual(extracted.temperatures_c, schematic.temperatures_c)
        self.assertEqual((extracted.nominal_supply_v, extracted.supply_tolerance),
                         (schematic.nominal_supply_v, schematic.supply_tolerance))
        self.assertEqual(self.manifests[EXTRACTED]["analyses"], self.manifests[SUPPLY]["analyses"])
        here, there = self.osc(EXTRACTED), self.osc(SUPPLY)
        for attribute in ("t_start", "t_stop", "cycles", "sustained_floor", "pad_period"):
            self.assertEqual(getattr(here, attribute), getattr(there, attribute), attribute)
        self.assertEqual(extracted.options, ("savecurrents",))
        self.assertEqual(len(extracted.checks), 52 * 5 + 16 * 3)
        self.assertEqual(len(schematic.checks), 18 * 5 + 8 * 3)
        grid = cli._grid(extracted, corners.resolve_corners(extracted.corners))
        self.assertEqual(len(grid), 135 * 15)
        self.assertEqual([p.corner_id for p in grid],
                         [p.corner_id for p in cli._grid(schematic, corners.resolve_corners(schematic.corners))])

    def test_the_output_is_stage_1_s_take_off_pair_of_the_layout(self):
        osc = self.osc(EXTRACTED)
        self.assertEqual([(o.name, o.diff_p, o.diff_n) for o in osc.outputs],
                         [("clk", "clk_0_p", "clk_0_n")])
        self.assertIn("let h_clk_sig = v(clk_0_p) - v(clk_0_n)", self.extracted.analyses)

    def test_the_delivered_tail_is_the_sum_of_the_four_fingers_of_each_stage_s_tail(self):
        osc = self.osc(EXTRACTED)
        window = {entry.name: entry.operation for entry in osc.window}
        self.assertEqual(len(window), 8)
        for stage, first in ((1, 7), (2, 27)):
            fingers = [f"loop_tail_{stage}_finger_{k}" for k in range(1, 5)]
            for k, name in enumerate(fingers):
                self.assertEqual(window[name], f"avg @m.xdut.xm{first + k}.m0[id]")
                self.assertIn(f"meas tran h_win_{name} avg @m.xdut.xm{first + k}.m0[id] from=20n to=40n",
                              self.extracted.analyses)
            self.assertEqual(self.extracted.measure[f"loop_tail_{stage}_current"],
                             " + ".join(f"h_win_{name}" for name in fingers))
        for name in (*window, "clk_sustained", "clk_freq", "clk_vdiff_amp", "clk_t_first", "clk_t_last",
                     "loop_tail_1_current", "loop_tail_2_current"):
            self.assertIn(name, self.extracted.measure)

    def test_only_the_ratings_fail_a_point_and_the_record_is_a_characterization(self):
        self.assertTrue(all(
            name.endswith(("_vds", "_vgs", "_vgd", "_vdb", "_vdb_fwd", "_vres", "_vsub", "_ires"))
            for name in self.extracted.checks
        ), sorted(self.extracted.checks)[:4])
        self.assertNotIn("clk_freq", self.extracted.checks)
        self.assertNotIn("clk_sustained", self.extracted.checks)
        self.assertTrue(self.extracted.evidence.is_characterization)

    def test_the_dut_is_the_extracted_tile_and_the_provenance_says_so(self):
        self.assertEqual([p.resolve() for p in self.extracted.dut_paths], [DUT.resolve()])
        self.assertTrue(self.extracted.netlist_provenance.startswith("extracted"))
        self.assertIn("upstream/gds/tt_um_mcml_vco.gds", self.extracted.netlist_provenance)
        self.assertEqual(self.schematic.netlist_provenance, "schematic")

    def test_every_device_of_the_extracted_tile_is_checked_for_stress(self):
        spec = stress.parse_stress(self.manifests[EXTRACTED], Path("tb.json"))
        devices = json.loads((Path(EXTRACTED) / "testbench/tb.json").read_text())["stress"]["devices"]
        self.assertEqual(devices, extract_upstream.stress_devices(DUT.read_text()))
        self.assertEqual(len(spec.devices), 68)
        self.assertEqual(len(devices), 68)
        mosfets = sum(1 for d in spec.devices if d.model == "nfet_03v3")
        resistors = sum(1 for d in spec.devices if d.model == "ppolyf_u_1k")
        self.assertEqual((mosfets, resistors), (52, 16))
        self.assertEqual(sum(1 for name in self.extracted.measure if name.endswith("_vds")), mosfets)
        self.assertEqual(sum(1 for name in self.extracted.measure if name.endswith("_ires")), resistors)
        self.assertEqual(self.extracted.evidence.as_dict()["stress_device_count"], 68)

    def test_the_dut_declares_no_parameter_and_no_directive_the_harness_owns(self):
        text = DUT.read_text()
        directives = {line.split()[0].lower() for line in text.splitlines()
                      if line.startswith(".") and not line.startswith(".*")}
        self.assertEqual(directives, {".global", ".subckt", ".ends"})
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith("XM")), 68)
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith("R")), 277 + 1)
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith("C")), 45 + 30)


class FragmentTests(unittest.TestCase):
    """The fragment: the schematic bench's rebuilt on the tile's pins."""

    @classmethod
    def setUpClass(cls):
        cls.text = FRAGMENT.read_text()
        cls.schematic = SCHEMATIC_FRAGMENT.read_text()

    def test_the_bias_sources_push_twice_the_schematic_bench_s_current(self):
        self.assertIn("I0 0 tail_bias '2 * tail_current'", self.text)
        self.assertIn("I1 0 takeoff_tail_bias '2 * tail_current * vco_takeoff_ratio * vco_takeoff_tail_adjust'", self.text)
        # The schematic bench feeds `tail_current` into the shared block's ibias.
        self.assertIn("XB tail_bias takeoff_tail_bias vco_bias_mirrors ibias={tail_current}", self.schematic)
        shared = (REPO_ROOT / "design/netlist/vco_bias_mirrors.spice").read_text()
        self.assertIn("I0 0 tail_bias 'ibias'", shared)
        self.assertIn("I1 0 takeoff_tail_bias 'ibias * vco_takeoff_ratio * vco_takeoff_tail_adjust'", shared)

    def test_the_take_off_ratio_is_the_upstream_testbench_s_own(self):
        env = en.nominal_env(en.committed_params((REPO_ROOT / "design/netlist/vco_core_supply_load.spice").read_text()))
        self.assertIn(".param vco_takeoff_ratio=0.1", self.text)
        self.assertIn(".param vco_takeoff_tail_adjust=1", self.text)
        self.assertEqual(env["vco_takeoff_ratio"], 0.1)
        self.assertEqual(env["vco_takeoff_tail_adjust"], 1.0)
        self.assertEqual(cards(self.text, r"\.param"), [
            ".param vco_takeoff_ratio=0.1",
            ".param vco_takeoff_tail_adjust=1",
        ])

    def test_the_kick_is_the_schematic_bench_s_pulse_across_stage_2_s_cross_coupled_gates(self):
        pulse = re.search(r"PULSE\([^)]*\)", cards(self.schematic, "I2")[0]).group(0)
        self.assertIn(f"I2 out_n_2 out_p_2 {pulse}", self.text)

    def test_the_tile_is_instantiated_on_its_own_pin_order_with_the_unused_pins_at_ground(self):
        card = cards(self.text, "XDUT")[0].split()
        pins = json.loads((DUT.parent / "tt_um_mcml_vco.extracted.names.json").read_text())["pin_order"]
        self.assertEqual(card[0], "XDUT")
        self.assertEqual(card[-1], "tt_um_mcml_vco")
        self.assertEqual(len(card) - 2, 37)
        wired = dict(zip(pins, card[1:-1], strict=True))
        self.assertEqual(wired["GND"], "0")
        self.assertEqual(wired["VDD"], "vdd")
        for name, node in (("tail_bias", "tail_bias"), ("takeoff_tail_bias", "takeoff_tail_bias"),
                           ("clk_0_n", "clk_0_n"), ("clk_0_p", "clk_0_p"),
                           ("clk_1_n", "clk_1_n"), ("clk_1_p", "clk_1_p")):
            self.assertEqual(wired[name], node)
        for island in ISLANDS:
            self.assertEqual(wired[island], island)  # left to the tile
        for unused in UNUSED:
            self.assertEqual(wired[unused], "0")
        self.assertEqual(len(UNUSED), 21)

    def test_what_the_schematic_bench_has_that_this_one_leaves_out(self):
        for element in ("XM1", "XM2", "R1 xvco.", "R2 xvco.", "R3 xvco.", "R4 xvco.", "XVCO", "vco_tail_current"):
            self.assertNotIn(element, self.text)
        self.assertEqual(cards(self.text, "vdd"), ["vdd vdd 0 dc 'vdd_val'"])


class DeckTests(unittest.TestCase):
    def test_a_composed_deck_includes_the_extracted_dut_and_measures_the_layout_s_nodes(self):
        tb = cli.load(EXTRACTED)
        from harness.pdk import PdkConfigError, PdkNotFound, find_pdk

        try:
            pdk = find_pdk(SIM_DIR)
        except (PdkNotFound, PdkConfigError):
            self.skipTest("the PDK is not installed")
        point = cli._grid(tb, corners.resolve_corners(["tt"]))[0]
        deck = runner.compose_deck(tb, pdk, point, num_threads=1)
        self.assertIn(f'.include "{DUT.resolve()}"', deck)
        self.assertIn("let h_clk_sig = v(clk_0_p) - v(clk_0_n)", deck)
        self.assertIn("meas tran h_win_loop_tail_1_finger_1 avg @m.xdut.xm7.m0[id] from=20n to=40n", deck)
        self.assertIn("let m_loop_tail_1_current = h_win_loop_tail_1_finger_1 + h_win_loop_tail_1_finger_2"
                      " + h_win_loop_tail_1_finger_3 + h_win_loop_tail_1_finger_4", deck)
        # The cross-coupled device of stage 1: its gate on the out_n island, its source on the tail node.
        self.assertIn("let m_xm23_vgs = vecmax(abs(v(xdut.out_n__t1) - v(xdut.net_13__t1)))", deck)
        self.assertIn("let m_xm53_ires = vecmax(abs(@r.xdut.xm53.rt1[i]))", deck)
        self.assertIn(".options savecurrents", deck)
        self.assertIn(".param tail_current=64u", deck)


class ReaderTests(unittest.TestCase):
    """schematic_against_extracted.py on hand-built points."""

    def setUp(self):
        self.mod = load_diagnostics()

    def point(self, **overrides):
        point = {
            "corner-id": "tt_25c_3.30v_tail_current-64u", "mos": "typical", "resistor": "res_typical",
            "temp (C)": "25", "supply (V)": "3.30", "tail_current": "64u",
            "loop_tail_1_current": "0", "loop_tail_2_current": "0",
            "clk_sustained": "0", "clk_freq": "-1", "clk_vdiff_amp": "1e-14",
            "max \\|Vds\\| (V)": "3.3", "verdict": "PASS",
        }
        point.update(overrides)
        return point

    def test_a_check_s_name_splits_into_its_device_and_its_check(self):
        self.assertEqual(self.mod.split_check("xm27_vdb_fwd"), ("xm27", "vdb_fwd"))
        self.assertEqual(self.mod.split_check("xm43_vgd"), ("xm43", "vgd"))

    def test_failures_are_read_from_the_verdict(self):
        point = self.point(verdict="FAIL - xm27_vdb_fwd max=1.000000e-06 (got 3.280046e-06); xm43_vgd max=3.63 (got 3.65229)")
        self.assertEqual(self.mod.failures(point), [("xm27_vdb_fwd", 1e-6, 3.280046e-06), ("xm43_vgd", 3.63, 3.65229)])

    def test_a_corner_note_separates_the_forward_bias_check_from_the_ratings(self):
        only_forward = self.point(verdict="FAIL - xm27_vdb_fwd max=1.000000e-06 (got 3.280046e-06)")
        rated = self.point(verdict="FAIL - xm27_vdb_fwd max=1.000000e-06 (got 3.280046e-06); xm43_vgd max=3.63 (got 3.65229)")
        self.assertEqual(self.mod.corner_note([self.point()]), "no sustained point of 1; every point inside the ratings")
        self.assertEqual(self.mod.corner_note([only_forward]),
                         "no sustained point of 1; 1 fail the drain-bulk forward-bias check alone, by at most 3.28e-06 V")
        self.assertEqual(self.mod.corner_note([rated]),
                         "no sustained point of 1; 1 outside the ratings (vdb_fwd, vgd; largest 3.652 V on xm43_vgd)")

    def test_a_named_record_that_did_not_finish_is_refused(self):
        with self.assertRaises(Exception):
            self.mod.finished_records(EXTRACTED, ["not-a-record"])

    def test_the_schematic_records_read_are_the_four_sweep_records(self):
        record = self.mod.finished_records(SUPPLY, ["20261206-191854-c3731c8", "20261206-191856-c3731c8",
                                                    "20261206-194013-ccb53ff", "20261206-194825-cc1270e"])
        self.assertEqual(len(record["points"]), 2025)
        self.assertEqual(len(self.mod.points_by_corner(record)), 135)
        self.assertEqual(self.mod.summary(record)["sustained"], 1909)

    def test_the_extracted_records_read_together_hold_every_point_and_none_is_sustained(self):
        record = self.mod.finished_records(EXTRACTED, list(self.mod.EXTRACTED_RECORDS))
        self.assertEqual(len(record["points"]), 2025)
        self.assertEqual(len(self.mod.points_by_corner(record)), 135)
        summary = self.mod.summary(record)
        self.assertEqual((summary["sustained"], summary["outside_ratings"]), (0, 2025))
        self.assertLess(summary["largest_amplitude"], 1.1e-12)
        self.assertLess(summary["largest_delivered"], 1e-16)

    def test_every_schematic_corner_is_compared_with_no_extracted_oscillation(self):
        schematic = self.mod.finished_records(SUPPLY, list(self.mod.SCHEMATIC_RECORDS))
        extracted = self.mod.finished_records(EXTRACTED, list(self.mod.EXTRACTED_RECORDS))
        rows = self.mod.comparison_rows(schematic, extracted)
        self.assertEqual(len(rows), 135)
        self.assertTrue(all(row["schematic"]["freq"] is not None for row in rows))
        self.assertTrue(all(row["extracted"]["freq"] is None and len(row["points"]) == 15 for row in rows))
        table = self.mod.corners_table(rows)
        self.assertEqual(table.count("| none | no oscillation |"), 135)
        slowest = min(rows, key=lambda row: row["schematic"]["freq"])
        self.assertEqual((slowest["schematic"]["mos"], slowest["schematic"]["res"]), ("ss", "max"))


class PointThroughTheHarnessTests(unittest.TestCase):
    @REQUIRES_TOOLS
    def test_the_slowest_schematic_corner_does_not_oscillate_as_extracted(self):
        tb = cli.load(EXTRACTED)
        from harness.pdk import find_pdk

        pdk = find_pdk(SIM_DIR)
        grid = cli._grid(tb, corners.resolve_corners(["ss_res_max"]))
        point = next(p for p in grid if p.corner_id == "ss_res_max_-40c_2.97v_tail_current-2580.318u")
        with tempfile.TemporaryDirectory() as tmp:
            result = runner.run_point(tb, pdk, point, Path(tmp), num_threads=1)
        self.assertEqual(result.status, "ok", result.message)
        self.assertEqual(result.measurements["clk_sustained"], 0.0)
        self.assertEqual(result.measurements["clk_freq"], -1.0)
        self.assertLess(result.measurements["clk_vdiff_amp"], 1e-6)
        self.assertLess(abs(result.measurements["loop_tail_1_current"]), 1e-12)
        self.assertLess(abs(result.measurements["loop_tail_2_current"]), 1e-12)


if __name__ == "__main__":
    unittest.main()
