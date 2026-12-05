#!/usr/bin/env python3
"""Unit tests for the rendered evidence record: the corner-reporting layout
taken from ``2AMLogic/gf180-ldo``. No PDK and no ngspice required.

    python3 -m unittest sim/tests/test_report.py -v
"""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import ExperimentFixture, fake_pdk  # noqa: E402
from harness import corners, report, runner  # noqa: E402

RECORD_ID = "20260101-000000-abcdef0"
OSC_MANIFEST = {
    "netlist": "x.spice",
    "claim": "a known source reads true",
    "analyses": ["tran 1p 40n 0 1p"],
    "oscillator": {"t_start": "10n", "t_stop": "30n", "cycles": 50,
                   "outputs": {"osc": ["out_p", "out_n"]}},
    "checks": {"osc_freq": {"min": 2577996093.75, "max": 2578253906.25},
               "osc_vdiff_amp": {"min": 0.3996, "max": 0.4004}},
}


def result(corner, temp, vdd, status="ok", measurements=None, message=""):
    point = corners.PvtPoint(corners.CORNERS[corner], temp, vdd)
    if measurements is None:
        measurements = {"osc_freq": 2578124919.4, "osc_vdiff_amp": 0.3999968,
                        "osc_t_first": 1.008485e-08, "osc_t_last": 2.947879e-08}
    return runner.PointResult(point=point, status=status, measurements=measurements, message=message)


class RecordRenderingTests(ExperimentFixture):
    def setUp(self):
        super().setUp()
        self.pdk = fake_pdk(self.root / "pdk")

    def build(self, tb, results, toolchain=None, **kwargs):
        return report.build_record(
            tb, self.pdk, [r.point for r in results], results, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0, toolchain=toolchain or {}, **kwargs
        )

    def render(self, data, results, fragment="XDUT a b dut\n", **kwargs):
        tb = self.load(data, fragment=fragment)
        return report.render_markdown(self.build(tb, results, **kwargs))

    def test_corner_table_has_one_row_per_point_with_each_family_section(self):
        text = self.render(OSC_MANIFEST, [result("ss_res_max", 25, 3.3), result("tt", -40, 2.97)])
        header = "  | corner-id | mos | resistor | temp (C) | supply (V) | osc_freq | " \
                 "osc_vdiff_amp | osc_t_first | osc_t_last | verdict |"
        self.assertIn(header, text)
        self.assertIn("  | `ss_res_max_25c_3.30v` | ss | res_ss | 25 | 3.30 | 2.578125e+09 "
                      "| 0.399997 | 1.008485e-08 | 2.947879e-08 | PASS |", text)
        self.assertIn("  | `tt_-40c_2.97v` | typical | res_typical | -40 | 2.97 |", text)
        self.assertEqual(text.count("| PASS |"), 2)

    def test_verdict_column_separates_fail_from_error(self):
        low = result("tt", 25, 3.3, measurements={"osc_freq": 2.5e9, "osc_vdiff_amp": 0.3})
        dead = result("ff", 25, 3.3, status="failed", measurements={}, message="ngspice exit 1")
        text = self.render(OSC_MANIFEST, [low, dead])
        self.assertIn("| FAIL - osc_freq min=2.577996e+09 (got 2.500000e+09); "
                      "osc_vdiff_amp min=0.3996 (got 0.3) |", text)
        self.assertIn("| ERROR - ngspice exit 1 |", text)
        self.assertNotIn("| PASS |", text)

    def test_the_record_states_the_measurement_window_and_the_time_step(self):
        text = self.render(OSC_MANIFEST, [result("tt", 25, 3.3)])
        for line in (
            "- **Measurement window**: 10 ns to 30 ns after t = 0",
            "- **Averaged cycles**: 50 rising zero-crossing periods",
            "- **Maximum time step**: 1 ps (tran tmax)",
            "- **Differential outputs**: osc: v(out_p) - v(out_n)",
        ):
            self.assertIn(line, text)
        self.assertIn("  - `tran 1p 40n 0 1p`", text)
        self.assertIn("  - `meas tran h_osc_span trig h_osc_diff val=0 rise=1 td=10n "
                      "targ h_osc_diff val=0 rise=51 td=10n`", text)
        self.assertIn("  - `osc_freq = 50/h_osc_span`", text)

    def test_input_provenance_names_the_dut_and_the_operating_conditions(self):
        data = copy.deepcopy(OSC_MANIFEST)
        data["dut"] = ["design/netlist/vco.spice"]
        data["params"] = {"i_tail": "128u", "load_code": 30}
        tb = self.load(data)
        text = report.render_markdown(self.build(tb, [result("tt", 25, 3.3)]))
        self.assertIn("- **DUT netlist**: `design/netlist/vco.spice` "
                      f"(sha256 `{tb.dut_sha256()[0]}`)", text)
        self.assertIn("- **Operating conditions** (deck parameters): `i_tail = 128u`, "
                      "`load_code = 30`", text)
        self.assertNotIn("Operating conditions", self.render(OSC_MANIFEST, [result("tt", 25, 3.3)]))

    def test_corner_matrix_block_lists_families_and_the_matrix_verdict(self):
        full = self.render(OSC_MANIFEST, [
            result(corner.name, temp, vdd)
            for corner in corners.resolve_corners(["mos_x_res"])
            for temp in (-40, 25, 125) for vdd in (2.97, 3.3, 3.63)
        ])
        self.assertIn("- Process (15 corner(s)): tt, res_min, res_max, ff, ff_res_min,", full)
        self.assertIn("- mos sections: typical, ff, ss, fs, sf", full)
        self.assertIn("- resistor sections: res_typical, res_ff, res_ss", full)
        self.assertIn("- Temperature: -40 C, 25 C, 125 C", full)
        self.assertIn("- Supply: 2.97 V, 3.30 V, 3.63 V", full)
        self.assertIn("  - Full PVT matrix.", full)
        self.assertIn("- `ss_res_max`: ss res_ss", full)

        subset = self.render(OSC_MANIFEST, [result("ss_res_max", 25, 3.3)],
                             subset_reason="single named process corner")
        self.assertIn("**Subset of the mandated PVT matrix.**", subset)
        self.assertIn("process: missing", subset)
        self.assertIn("- Justification: single named process corner", subset)

    def test_summary_table_sets_the_limits_beside_the_spread(self):
        text = self.render(OSC_MANIFEST, [result("tt", 25, 3.3)])
        self.assertIn("| measurement | min | max | mean | spread % | limits |", text)
        self.assertIn("| `osc_freq` | 2.578125e+09 (`tt_25c_3.30v`) | 2.578125e+09 "
                      "(`tt_25c_3.30v`) | 2.578125e+09 | 0 | min=2.577996e+09, max=2.578254e+09 |",
                      text)
        self.assertIn("| `osc_t_first` |", text)

    def test_status_line_and_verdict_agree(self):
        ok = self.render(OSC_MANIFEST, [result("tt", 25, 3.3)])
        self.assertIn("**Status**: pass", ok)
        self.assertIn("**PASS** - all spec checks satisfied.", ok)
        broken = self.render(OSC_MANIFEST, [result("tt", 25, 3.3, status="failed", measurements={})])
        self.assertIn("**Status**: error", broken)
        self.assertIn("**ERROR** - 1 of 1 simulation points did not complete successfully", broken)
        self.assertNotIn("**PASS**", broken)

    def test_environment_names_the_tools_and_the_pin_state(self):
        text = self.render(OSC_MANIFEST, [result("tt", 25, 3.3)])
        self.assertIn("- ngspice: ngspice-47 : test", text)
        self.assertIn("(open_pdks deadbeef, via test)", text)
        pinned = self.render(OSC_MANIFEST, [result("tt", 25, 3.3)],
                             toolchain={"pins": {"pdk_version": "x"}, "pinned": True,
                                        "conforms": False, "drift_allowed": False, "drift": []})
        self.assertIn("- Toolchain pins: **DRIFTED**", pinned)

    def test_write_record_is_append_only(self):
        tb = self.load(OSC_MANIFEST)
        record = self.build(tb, [result("tt", 25, 3.3)])
        path = report.write_record(record, tb.experiment_dir)
        self.assertEqual(path.name, f"{RECORD_ID}.md")
        with self.assertRaises(report.RecordExists):
            report.write_record(record, tb.experiment_dir)


if __name__ == "__main__":
    unittest.main()
