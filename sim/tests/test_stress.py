#!/usr/bin/env python3
"""Unit tests for the device-stress bench: PDK ratings and sources, generated
per-device transient measurements (including start-up), spec checks, evidence
rendering, and portable batch-deck composition. No PDK and no ngspice required.

    python3 -m unittest sim/tests/test_stress.py -v
"""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import ExperimentFixture, fake_pdk
from harness import corners, evidence, report, runner, stress

RECORD_ID = "20260101-000000-abcdef0"


def stress_manifest(**overrides) -> dict:
    base = {
        "netlist": "x.spice",
        "claim": "every device stays within its PDK voltage and current ratings",
        "nominal_supply_v": 3.63,
        "supply_tolerance": 0.0,
        "temperatures_c": [-40, 25, 125],
        "corners": ["ff_res_min"],
        "options": ["savecurrents"],
        "analyses": ["tran 2.5p 30n 0 2.5p"],
        "stress": {
            "devices": [
                {
                    "name": "x1_xm1",
                    "model": "nfet_03v3",
                    "role": "stage 1 forward pair (in_p)",
                    "terminals": ["xvco.stage1_out_n", "xvco.stage2_out_n", "xvco.x1.net1", "0"],
                },
                {
                    "name": "xm_tail",
                    "model": "nfet_03v3",
                    "role": "loop tail bias mirror (diode)",
                    "terminals": ["tail_bias", "tail_bias", "0", "0"],
                },
                {
                    "name": "x1_xm9",
                    "model": "pfet_03v3",
                    "role": "stage 1 switched finger bit 0",
                    "terminals": ["xvco.x1.net3", "xvco.x1.net8", "vdd", "vdd"],
                },
                {
                    "name": "x1_xr1",
                    "model": "ppolyf_u_1k",
                    "role": "stage 1 loop load (out_n)",
                    "terminals": ["xvco.stage1_out_n", "xvco.x1.net3", "0"],
                    "width_um": 1.0,
                    "current_vector": "@r.xvco.x1.xr1.rt1[i]",
                },
            ]
        },
    }
    base.update(copy.deepcopy(overrides))
    return base


class RatingsTableTests(unittest.TestCase):
    def test_all_three_block_devices_have_documented_ratings_and_sources(self):
        for model in ("nfet_03v3", "pfet_03v3", "ppolyf_u_1k"):
            self.assertIn(model, stress.PDK_RATINGS)
            rating = stress.PDK_RATINGS[model]
            self.assertEqual(rating.voltage_max_v, 3.63)
            self.assertTrue(rating.sources, f"{model} must record PDK documentation sources")
            for src in rating.sources:
                self.assertTrue(src.document.strip())
                self.assertTrue(src.section.strip())
                self.assertTrue(src.url.startswith("https://"))
        self.assertEqual(stress.PDK_RATINGS["ppolyf_u_1k"].current_max_ma_per_um, 1.0)
        self.assertEqual(stress.PDK_RATINGS["nfet_03v3"].vdb_fwd_max_v, 0.0)
        self.assertEqual(stress.PDK_RATINGS["pfet_03v3"].vdb_fwd_max_v, 0.0)


class StressDeriveTests(ExperimentFixture):
    def test_generates_per_device_measurements_checks_and_evidence(self):
        tb = self.load(stress_manifest())

        # NMOS (ordinary)
        self.assertEqual(tb.measure["x1_xm1_vds"], "vecmax(abs(v(xvco.stage1_out_n) - v(xvco.x1.net1)))")
        self.assertEqual(tb.measure["x1_xm1_vgs"], "vecmax(abs(v(xvco.stage2_out_n) - v(xvco.x1.net1)))")
        self.assertEqual(tb.measure["x1_xm1_vgd"], "vecmax(abs(v(xvco.stage2_out_n) - v(xvco.stage1_out_n)))")
        self.assertEqual(tb.measure["x1_xm1_vdb"], "vecmax(abs(v(xvco.stage1_out_n)))")
        self.assertEqual(tb.measure["x1_xm1_vdb_fwd"], "vecmax(-v(xvco.stage1_out_n))")

        # NMOS (diode-connected: G == D, S == B == 0)
        self.assertEqual(tb.measure["xm_tail_vds"], "vecmax(abs(v(tail_bias)))")
        self.assertEqual(tb.measure["xm_tail_vgs"], "vecmax(abs(v(tail_bias)))")
        self.assertEqual(tb.measure["xm_tail_vgd"], "0")
        self.assertEqual(tb.measure["xm_tail_vdb"], "vecmax(abs(v(tail_bias)))")
        self.assertEqual(tb.measure["xm_tail_vdb_fwd"], "vecmax(-v(tail_bias))")

        # PMOS (forward bias is v(d) - v(b))
        self.assertEqual(tb.measure["x1_xm9_vds"], "vecmax(abs(v(xvco.x1.net3) - v(vdd)))")
        self.assertEqual(tb.measure["x1_xm9_vgs"], "vecmax(abs(v(xvco.x1.net8) - v(vdd)))")
        self.assertEqual(tb.measure["x1_xm9_vgd"], "vecmax(abs(v(xvco.x1.net8) - v(xvco.x1.net3)))")
        self.assertEqual(tb.measure["x1_xm9_vdb"], "vecmax(abs(v(xvco.x1.net3) - v(vdd)))")
        self.assertEqual(tb.measure["x1_xm9_vdb_fwd"], "vecmax(v(xvco.x1.net3) - v(vdd))")

        # Resistor (voltage across, terminal-to-substrate, and current density)
        self.assertEqual(tb.measure["x1_xr1_vres"], "vecmax(abs(v(xvco.stage1_out_n) - v(xvco.x1.net3)))")
        self.assertEqual(
            tb.measure["x1_xr1_vsub"],
            "max(vecmax(abs(v(xvco.stage1_out_n))), vecmax(abs(v(xvco.x1.net3))))",
        )
        self.assertEqual(tb.measure["x1_xr1_ires"], "vecmax(abs(@r.xvco.x1.xr1.rt1[i]))")

        # Rating checks populated automatically
        self.assertEqual(tb.checks["x1_xm1_vds"]["max"], 3.63)
        self.assertEqual(tb.checks["x1_xm1_vdb_fwd"]["max"], 1e-6)  # rating 0 + what a check resolves
        self.assertIn("forward bias <= 0.0 V", tb.checks["x1_xm1_vdb_fwd"]["description"])
        self.assertEqual(tb.checks["x1_xm9_vgs"]["max"], 3.63)
        self.assertEqual(tb.checks["x1_xm9_vdb_fwd"]["max"], stress.FORWARD_BIAS_TOLERANCE_V)
        self.assertEqual(tb.checks["x1_xr1_vres"]["max"], 3.63)
        self.assertEqual(tb.checks["x1_xr1_vsub"]["max"], 3.63)
        self.assertAlmostEqual(tb.checks["x1_xr1_ires"]["max"], 1e-3)

        # Evidence metadata populated
        self.assertTrue(tb.evidence.has_stress())
        self.assertIn("0 to 30 ns", tb.evidence.stress_window)
        self.assertIn("2.5 ps", tb.evidence.stress_max_timestep)
        self.assertEqual(tb.evidence.stress_device_count, 4)
        self.assertEqual(len(tb.evidence.stress_devices), 4)

    def test_composes_cleanly_with_oscillator_block_in_same_manifest(self):
        data = stress_manifest(
            oscillator={
                "t_start": "10n",
                "t_stop": "30n",
                "cycles": 30,
                "outputs": {"clk02": ["clk_0", "clk_2"]},
            }
        )
        tb = self.load(data)
        self.assertIn("clk02_freq", tb.measure)
        self.assertIn("x1_xm1_vds", tb.measure)
        self.assertTrue(tb.evidence.has_oscillator())
        self.assertTrue(tb.evidence.has_stress())

    def test_refuses_tran_that_skips_startup(self):
        data = stress_manifest(analyses=["tran 2.5p 30n 5n 2.5p"])
        with self.assertRaisesRegex(stress.StressManifestError, "tstart"):
            self.load(data)

    def test_refuses_unknown_device_model(self):
        data = stress_manifest()
        data["stress"]["devices"][0]["model"] = "nfet_06v0"
        with self.assertRaisesRegex(stress.StressManifestError, "nfet_06v0"):
            self.load(data)

    def test_refuses_wrong_terminal_count(self):
        data = stress_manifest()
        data["stress"]["devices"][0]["terminals"] = ["d", "g", "s"]
        with self.assertRaisesRegex(stress.StressManifestError, "4"):
            self.load(data)

    def test_refuses_duplicate_device_name(self):
        data = stress_manifest()
        data["stress"]["devices"].append(copy.deepcopy(data["stress"]["devices"][0]))
        with self.assertRaisesRegex(stress.StressManifestError, "duplicate|twice"):
            self.load(data)

    def test_refuses_redefining_generated_check_or_measurement(self):
        data = stress_manifest(checks={"x1_xm1_vds": {"max": 5.0}})
        with self.assertRaisesRegex(stress.StressManifestError, "x1_xm1_vds"):
            self.load(data)

        data2 = stress_manifest(measure={"x1_xm1_vds": "0"})
        with self.assertRaisesRegex(stress.StressManifestError, "x1_xm1_vds"):
            self.load(data2)

    def test_refuses_restating_a_generated_evidence_field_in_its_words(self):
        data = stress_manifest(evidence={"stress_window": "0 to 1 ns"})
        with self.assertRaisesRegex(
            stress.StressManifestError,
            r": 'evidence' restates generated stress field\(s\) stress_window$",
        ):
            self.load(data)
        data2 = stress_manifest(evidence={"stress_window": "0 to 1 ns", "stress_device_count": 1})
        with self.assertRaisesRegex(
            stress.StressManifestError, r"field\(s\) stress_device_count, stress_window$"
        ):
            self.load(data2)

    def test_refuses_current_vector_without_savecurrents_or_width(self):
        data = stress_manifest(options=[])
        with self.assertRaisesRegex(stress.StressManifestError, "savecurrents"):
            self.load(data)

        data2 = stress_manifest()
        del data2["stress"]["devices"][3]["width_um"]
        with self.assertRaisesRegex(stress.StressManifestError, "width_um"):
            self.load(data2)


class StressEvidenceAndRenderingTests(ExperimentFixture):
    def setUp(self):
        super().setUp()
        self.pdk = fake_pdk(self.root / "pdk")

    def _sample_measurements(self, *, vgs_pfet=3.63, vds_nmos=2.1, ires=0.8e-3) -> dict[str, float]:
        return {
            "x1_xm1_vds": vds_nmos,
            "x1_xm1_vgs": 1.9,
            "x1_xm1_vgd": 1.6,
            "x1_xm1_vdb": 2.9,
            "x1_xm1_vdb_fwd": -0.4,
            "xm_tail_vds": 1.1,
            "xm_tail_vgs": 1.1,
            "xm_tail_vgd": 0.0,
            "xm_tail_vdb": 1.1,
            "xm_tail_vdb_fwd": -1.0,
            "x1_xm9_vds": 0.5,
            "x1_xm9_vgs": vgs_pfet,
            "x1_xm9_vgd": 3.2,
            "x1_xm9_vdb": 0.5,
            "x1_xm9_vdb_fwd": -0.3,
            "x1_xr1_vres": 2.4,
            "x1_xr1_vsub": 3.2,
            "x1_xr1_ires": ires,
        }

    def test_renders_ratings_sources_and_per_device_table_pass(self):
        tb = self.load(stress_manifest())
        pts = [
            corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63),
            corners.PvtPoint(corners.CORNERS["ff_res_min"], 125.0, 3.63),
        ]
        res = [
            runner.PointResult(point=pts[0], status="ok", measurements=self._sample_measurements(vds_nmos=2.1)),
            runner.PointResult(point=pts[1], status="ok", measurements=self._sample_measurements(vds_nmos=2.3)),
        ]
        rec = report.build_record(
            tb, self.pdk, pts, res, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
            subset_reason="single corner stress check",
        )
        self.assertEqual(rec["status"], "pass")
        md = report.render_markdown(rec)
        self.assertIn("## Device ratings and PDK sources", md)
        self.assertIn("14.1.4.2", md)
        self.assertIn("HRES.11", md)
        self.assertIn("## Per-device worst-case stress", md)
        self.assertIn("`x1_xm1`", md)
        self.assertIn("`x1_xm9`", md)
        self.assertIn("`x1_xr1`", md)
        self.assertIn("2.3", md)
        self.assertIn("3.63", md)
        self.assertIn("| PASS |", md)
        # No unescaped pipes breaking Markdown table cells in Device ratings table
        for line in md.splitlines():
            if line.startswith("| `nfet_03v3` |"):
                self.assertIn("\\|Vds\\|", line)
                self.assertNotIn(" |Vds|", line)

    def test_corner_table_pins_its_header_and_worst_across_devices_rows(self):
        tb = self.load(stress_manifest())
        pts = [
            corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63),
            corners.PvtPoint(corners.CORNERS["ff_res_min"], 125.0, 3.63),
        ]
        res = [
            runner.PointResult(point=pts[0], status="ok", measurements=self._sample_measurements(vds_nmos=2.1)),
            runner.PointResult(point=pts[1], status="ok", measurements=self._sample_measurements(vds_nmos=2.3)),
        ]
        rec = report.build_record(
            tb, self.pdk, pts, res, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
            subset_reason="single corner stress check",
        )
        md = report.render_markdown(rec)
        header = "  | corner-id | mos | resistor | temp (C) | supply (V) | max \\|Vds\\| (V) | " \
                 "max \\|Vgs\\| (V) | max \\|Vgd\\| (V) | max \\|Vdb\\| (V) | max Vdb_fwd (V) | " \
                 "max \\|Vres\\| (V) | max \\|Ires\\| (mA) | verdict |"
        self.assertIn(header, md)
        self.assertIn("  | `ff_res_min_-40c_3.63v` | ff | res_ff | -40 | 3.63 | 2.1 | 3.63 | 3.2 | "
                      "2.9 | -0.3 | 2.4 | 0.8 | PASS |", md)
        self.assertIn("  | `ff_res_min_125c_3.63v` | ff | res_ff | 125 | 3.63 | 2.3 | 3.63 | 3.2 | "
                      "2.9 | -0.3 | 2.4 | 0.8 | PASS |", md)

    def test_renders_failing_device_when_rating_exceeded(self):
        tb = self.load(stress_manifest())
        pt = corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63)
        res = [
            runner.PointResult(
                point=pt,
                status="ok",
                measurements=self._sample_measurements(vgs_pfet=3.75, ires=1.15e-3),
            )
        ]
        rec = report.build_record(
            tb, self.pdk, [pt], res, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
            subset_reason="single corner stress check",
        )
        self.assertEqual(rec["status"], "fail")
        md = report.render_markdown(rec)
        self.assertIn("**FAIL**", md)
        self.assertIn("3.75", md)
        self.assertIn("FAIL", md)

    def test_stress_record_citation_renders_on_evidence(self):
        ext = evidence.OscillatorExtensions(
            stress_record="sim/device-stress-pfet-fingers/records/20260101-000000-abcdef0.md",
        )
        ext.validate()
        self.assertIn(
            "- **Stress record**: `sim/device-stress-pfet-fingers/records/20260101-000000-abcdef0.md`",
            ext.render_lines(),
        )


class PortableBatchDeckTests(ExperimentFixture):
    def test_compose_deck_portable_pdk_and_staged_inputs(self):
        pdk = fake_pdk(self.root / "gf180mcuD")
        data = stress_manifest(dut=["design/netlist/fake_dut.spice"])
        tb = self.load(data)
        pt = corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63)
        deck = runner.compose_deck(tb, pdk, pt, portable_pdk=True, staged_inputs=True)
        self.assertIn('.include "$PDK_ROOT/gf180mcuD/libs.tech/ngspice/design.ngspice"', deck)
        self.assertIn('.lib "$PDK_ROOT/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" ff', deck)
        self.assertIn('.lib "$PDK_ROOT/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" res_ff', deck)
        self.assertIn('.include "fake_dut.spice"', deck)
        self.assertIn('.include "x.spice"', deck)
        self.assertNotIn(str(self.root), deck)


class CommittedBenchCoverageTests(unittest.TestCase):
    """Every PDK device in both committed VCO netlists (x1 and x2 stages) plus
    the two bias mirrors must be monitored by its committed stress bench."""

    @staticmethod
    def _stage_devices(netlist_path: Path) -> dict[str, str]:
        devices: dict[str, str] = {}
        in_stage = False
        for raw in netlist_path.read_text().splitlines():
            line = raw.strip()
            if line.lower().startswith(".subckt vco_core_segment_"):
                in_stage = True
                continue
            if in_stage and line.lower().startswith(".ends"):
                break
            if not in_stage or not line or line.startswith("*"):
                continue
            tokens = line.split()
            inst = tokens[0].lower()
            if inst.startswith("xm"):
                devices[inst] = tokens[5]
            elif inst.startswith("xr"):
                devices[inst] = tokens[4]
        return devices

    def test_both_committed_stress_benches_cover_every_netlist_device(self):
        from harness import cli

        repo_root = SIM_DIR.parent
        cases = (
            ("device-stress-pfet-fingers", "design/netlist/vco_core_pfet_fingers.spice", 46),
            ("device-stress-supply-load", "design/netlist/vco_core_supply_load.spice", 26),
        )
        for slug, dut_rel, expected_count in cases:
            tb = cli.load(SIM_DIR / slug)
            self.assertEqual(tb.evidence.stress_device_count, expected_count)
            monitored = {d["name"]: d["model"] for d in tb.evidence.stress_devices}
            stage_devs = self._stage_devices(repo_root / dut_rel)
            expected = {
                f"{stage}_{inst}": model
                for stage in ("x1", "x2")
                for inst, model in stage_devs.items()
            }
            expected["xm_tail"] = "nfet_03v3"
            expected["xm_takeoff_tail"] = "nfet_03v3"
            self.assertEqual(monitored, expected, f"device coverage mismatch in {slug}")


if __name__ == "__main__":
    unittest.main()
