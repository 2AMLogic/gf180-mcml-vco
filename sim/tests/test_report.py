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
from unittest import mock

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


def result(corner, temp, vdd, status="ok", measurements=None, message="", sweep=()):
    point = corners.PvtPoint(corners.CORNERS[corner], temp, vdd, sweep=sweep)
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


SWEEP = [
    {"name": "tail_current", "values": ["64u", "128u"]},
    {"name": "load_code", "values": [
        {"label": "0", "params": {"bit_0": "0"}}, {"label": "1", "params": {"bit_0": "1"}},
    ]},
]
CHARACTERIZED = dict(OSC_MANIFEST, sweep=SWEEP, checks={},
                     evidence={"record_kind": "characterization", "data_provenance": "simulated"})


def swept(corner, tail, code, freq):
    point = corners.PvtPoint(
        corners.CORNERS[corner], 25.0, 3.3,
        sweep=(corners.SweepValue("tail_current", tail, (("tail_current", tail),)),
               corners.SweepValue("load_code", code, (("bit_0", code),))),
    )
    return runner.PointResult(point=point, status="ok", measurements={
        "osc_freq": freq, "osc_vdiff_amp": 0.5, "osc_t_first": 1e-08, "osc_t_last": 2e-08})


class SweptRecordTests(ExperimentFixture):
    """A record of a swept grid: every level is its own point, named as such."""

    def setUp(self):
        super().setUp()
        self.pdk = fake_pdk(self.root / "pdk")
        self.results = [swept("tt", tail, code, 1e9 + 0.2e9 * i)
                        for i, (tail, code) in enumerate(
                            [("64u", "0"), ("64u", "1"), ("128u", "0"), ("128u", "1")])]

    def record_and_text(self, results=None, data=None, requested=None, **kwargs):
        tb = self.load(data or CHARACTERIZED)
        results = self.results if results is None else results
        record = report.build_record(
            tb, self.pdk, requested if requested is not None else [r.point for r in results],
            results, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0, toolchain={}, **kwargs)
        return record, report.render_markdown(record)

    def test_the_table_has_a_column_per_swept_axis(self):
        record, text = self.record_and_text()
        header = "  | corner-id | mos | resistor | temp (C) | supply (V) | tail_current | " \
                 "load_code | osc_freq | osc_vdiff_amp | osc_t_first | osc_t_last | verdict |"
        self.assertIn(header, text)
        self.assertIn("  | `tt_25c_3.30v_tail_current-128u_load_code-1` | typical | "
                      "res_typical | 25 | 3.30 | 128u | 1 | 1.600000e+09 | 0.5 | 1.000000e-08 "
                      "| 2.000000e-08 | PASS |", text)
        self.assertEqual(text.count("| PASS |"), 4)
        self.assertEqual(record["status"], "characterized")
        self.assertEqual(record["grid"]["points_ok"], 4)

    def test_the_matrix_block_lists_each_axis_and_what_its_levels_assign(self):
        _, text = self.record_and_text()
        self.assertIn("  - Swept parameter `tail_current` (2 level(s)): 64u, 128u", text)
        self.assertIn("  - Swept parameter `load_code` (2 level(s)): 0 (bit_0=0); 1 (bit_0=1)", text)
        self.assertIn("  - Requested matrix coverage: 4 points requested", text)

    def test_the_grid_states_the_sweep_and_each_point_its_level(self):
        record, _ = self.record_and_text()
        self.assertEqual([axis["name"] for axis in record["grid"]["sweep"]],
                         ["tail_current", "load_code"])
        self.assertEqual(record["grid"]["sweep"][1]["levels"],
                         [{"label": "0", "params": {"bit_0": "0"}},
                          {"label": "1", "params": {"bit_0": "1"}}])
        self.assertEqual(record["points"][3]["sweep"], {"tail_current": "128u", "load_code": "1"})
        self.assertEqual(record["points"][3]["sweep_params"], {"tail_current": "128u", "bit_0": "1"})

    def test_levels_at_one_pvt_point_are_not_duplicates(self):
        record, _ = self.record_and_text()
        self.assertTrue(record["reconciliation"]["complete"], record["reconciliation"])
        self.assertEqual(record["reconciliation"]["requested"], 4)
        record, text = self.record_and_text(
            results=self.results[:3], requested=[r.point for r in self.results])
        self.assertFalse(record["reconciliation"]["complete"])
        self.assertEqual(record["reconciliation"]["duplicate"], 0)
        self.assertEqual(record["reconciliation"]["missing_samples"], [
            {"corner": "tt", "temp_c": 25.0, "vdd": 3.3, "sweep": {"tail_current": "128u", "load_code": "1"}}
        ])
        self.assertIn("1 requested point(s) have no result", text)

    def test_an_axis_spread_is_per_level_not_diluted_by_the_sweep(self):
        """Each slice of a PVT axis holds only points that share their swept
        levels, so a swept 60 % range does not read as a process spread."""
        results = [swept(corner, tail, code, (1e9 + 0.2e9 * i) * (1.1 if corner == "ff" else 1.0))
                   for corner in ("tt", "ff")
                   for i, (tail, code) in enumerate(
                       [("64u", "0"), ("64u", "1"), ("128u", "0"), ("128u", "1")])]
        tb = self.load(CHARACTERIZED)
        sensitivity = report.axis_sensitivity(results, list(tb.measure))
        process = sensitivity["osc_freq"]["process"]
        self.assertAlmostEqual(process["min_pct"], 0.1 / 1.05 * 100, places=9)
        self.assertAlmostEqual(process["max_pct"], 0.1 / 1.05 * 100, places=9)
        self.assertEqual(process["groups"], 4)
        self.assertEqual(process["levels"], 2)
        self.assertIsNone(sensitivity["osc_freq"]["supply"]["min_pct"])  # never swept

    def test_sweep_coordinates_are_sorted_once_per_successful_point(self):
        results = self.results + [result("ss", -40, 2.97, status="failed")]
        with mock.patch.object(report, "_sweep_coords", wraps=report._sweep_coords) as coords:
            report.axis_sensitivity(results, ["osc_freq", "osc_vdiff_amp"])
        self.assertEqual(coords.call_count, len(self.results))

    def test_zero_mean_slices_hold_sweep_labels_fixed_in_any_order(self):
        sweep = self.results[0].point.sweep
        other_sweep = self.results[1].point.sweep
        temp, vdd = 25.0000001, 3.3000001
        for axis, second, fixed in (
            ("process", ("ff", temp, vdd), [("temp_c", temp), ("vdd", vdd)]),
            ("temperature", ("tt", 25.0, vdd), [("corner", "tt"), ("vdd", vdd)]),
            ("supply", ("tt", temp, 3.3), [("corner", "tt"), ("temp_c", temp)]),
        ):
            with self.subTest(axis=axis):
                results = [
                    result("tt", temp, vdd, measurements={"x": 1.0}, sweep=sweep),
                    result(*second, measurements={"x": -1.0}, sweep=sweep[::-1]),
                    result("tt", temp, vdd, measurements={"x": 3.0}, sweep=other_sweep),
                    result("ss", -40, 2.97, status="failed", measurements={"x": 4.0}),
                    result("fs", 125, 3.63, measurements={"y": 5.0}),
                ]
                sensitivity = report.axis_sensitivity(results, ["x", "y"])
                stats = sensitivity["x"][axis]
                self.assertEqual(stats["levels"], 2)
                self.assertEqual(stats["groups"], 2)
                self.assertIsNone(stats["min_pct"])
                self.assertIsNone(stats["max_pct"])
                (undefined,) = stats["undefined_slices"]
                self.assertEqual(list(undefined["fixed"].items()), fixed)
                self.assertEqual(undefined["values"], [1.0, -1.0])
                self.assertEqual(sensitivity["y"][axis]["levels"], 1)

    def test_an_unswept_record_reads_as_before(self):
        record, text = self.record_and_text(results=[result("tt", 25, 3.3)], data=OSC_MANIFEST)
        self.assertEqual(record["grid"]["sweep"], [])
        self.assertNotIn("Swept parameter", text)
        self.assertNotIn("sweep", record["points"][0])


FIRST, SECOND = "20260101-000000-aaaaaa", "20260101-000001-bbbbbb"


class CompareRecordsTests(ExperimentFixture):
    """Two finished records of one experiment, compared from their raw logs."""

    def bundle(self, record_id, logs):
        experiment = self.root / "sim" / self.slug
        (experiment / "records").mkdir(parents=True, exist_ok=True)
        (experiment / "records" / f"{record_id}.md").write_text("# a finished record\n")
        bundle = experiment / "corners" / record_id
        bundle.mkdir(parents=True)
        for stem, text in logs.items():
            (bundle / f"{stem}.log").write_text(text)

    def compare(self, first, second, **bundles):
        for record_id, logs in bundles.items():
            self.bundle(record_id, logs)
        return report.compare_records(self.root / "sim" / self.slug, first, second)

    def test_points_are_matched_by_artifact_id_and_each_change_computed(self):
        comparison = self.compare(
            FIRST, SECOND,
            **{FIRST: {"tt_25c_3.30v_tail_current-64u_load_code-0": "m_freq = 2.000000000e+09\nm_amp = 0.5000000000\n",
                       "only_first": "m_freq = 1.0\n"},
               SECOND: {"tt_25c_3.30v_tail_current-64u_load_code-0": "junk\nm_freq = 2.002000000e+09\nm_amp = 0.5010000000\n",
                        "only_second": "m_freq = 3.0\n"}},
        )
        self.assertEqual(comparison["matched"], 1)
        self.assertEqual(comparison["only_first"], ["only_first"])
        self.assertEqual(comparison["only_second"], ["only_second"])
        (row,) = comparison["rows"]
        self.assertEqual(row["point"], "tt_25c_3.30v_tail_current-64u_load_code-0")
        self.assertAlmostEqual(row["measurements"]["freq"]["delta_pct"], 0.1)
        self.assertAlmostEqual(row["measurements"]["amp"]["delta_pct"], 0.2)
        self.assertEqual(comparison["summary"]["freq"], {
            "points": 1, "max_abs_delta_pct": 0.1,
            "max_at": "tt_25c_3.30v_tail_current-64u_load_code-0"})

    def test_a_zero_or_nonfinite_first_value_has_no_ratio(self):
        comparison = self.compare(
            FIRST, SECOND,
            **{FIRST: {"a": "m_zero = 0\nm_big = 1e999\n"},
               SECOND: {"a": "m_zero = 1\nm_big = 1\n"}},
        )
        cells = comparison["rows"][0]["measurements"]
        self.assertIsNone(cells["zero"]["delta_pct"])
        self.assertIsNone(cells["big"]["delta_pct"])
        self.assertEqual(comparison["summary"]["zero"]["max_abs_delta_pct"], None)
        text = report.render_comparison(comparison)
        self.assertIn("| n/a |", text)
        self.assertIn("| 0 | 1 | n/a |", text)

    def test_a_log_without_measurements_is_not_a_point(self):
        """A deck that never reached its control block left a log with nothing
        to compare: it makes the bundles disjoint rather than a 0 % match."""
        self.bundle(FIRST, {"a": "Error: boom\n"})
        self.bundle(SECOND, {"a": "Error: boom\n"})
        with self.assertRaisesRegex(report.RecordMismatch, "share no point: 0 and 0"):
            report.compare_records(self.root / "sim" / self.slug, FIRST, SECOND)

    def test_an_unknown_record_id_is_not_compared(self):
        with self.assertRaisesRegex(report.RecordMismatch, "does not name a finished record"):
            report.compare_records(self.root / "sim" / self.slug, "20260101-000000-zzzzzz", FIRST)
        with self.assertRaisesRegex(report.RecordMismatch, "does not name a finished record"):
            report.compare_records(self.root / "sim" / self.slug, "../elsewhere", FIRST)
        self.bundle(FIRST, {"a": "m_freq = 1.0\n"})
        self.bundle(SECOND, {"b": "m_freq = 1.0\n"})
        with self.assertRaisesRegex(report.RecordMismatch, "share no point"):
            report.compare_records(self.root / "sim" / self.slug, FIRST, SECOND)

    def test_render_names_both_records_and_tables_every_point(self):
        comparison = self.compare(
            FIRST, SECOND,
            **{FIRST: {"a": "m_freq = 2.0e+09\n", "b": "m_freq = 1.0e+09\n"},
               SECOND: {"a": "m_freq = 2.0e+09\n"}},
        )
        text = report.render_comparison(comparison)
        self.assertIn(f"# Records `{FIRST}` and `{SECOND}` compared", text)
        self.assertIn("1 point(s) matched by artifact id; 1 only in `" + FIRST + "`, 0 only in", text)
        self.assertIn("| `freq` | 1 | 0 % | `a` |", text)
        self.assertIn("| `a` | 2.000000e+09 | 2.000000e+09 | +0 % |", text)
        self.assertIn("| point | freq first | freq second | change |", text)
        self.assertTrue(text.endswith("\n"))


if __name__ == "__main__":
    unittest.main()
