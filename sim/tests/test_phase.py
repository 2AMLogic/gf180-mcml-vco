#!/usr/bin/env python3
"""The four-phase measurement (issue #63): the ``phase`` block, the mismatch
seed, and the benches that use them."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from _fixtures import ExperimentFixture, REQUIRES_NGSPICE, REQUIRES_TOOLS, SIM_DIR, fake_pdk

import tempfile

from harness import cli, corners, phase, runner

BENCHES = (
    "quadrature-supply-load",
    "quadrature-joined",
    "quadrature-mismatch-supply-load",
)


def manifest(slug: str) -> dict:
    return json.loads((SIM_DIR / slug / "testbench" / "tb.json").read_text())


class BlockTests(unittest.TestCase):
    def parse(self, **changes):
        data = manifest("reference-four-phase")
        data.update(changes)
        return phase.parse_phase(data, Path("tb.json"))

    def test_the_two_pairs_are_the_named_oscillator_outputs(self):
        spec = self.parse()
        self.assertEqual((spec.reference.diff_p, spec.reference.diff_n), ("out_a_p", "out_a_n"))
        self.assertEqual((spec.quadrature.diff_p, spec.quadrature.diff_n), ("out_b_p", "out_b_n"))

    def test_a_malformed_block_is_refused(self):
        oscillator = dict(manifest("reference-four-phase")["oscillator"])
        del oscillator["sustained"]
        for changes in (
            {"phase": []},
            {"phase": {"reference": "clk"}},
            {"phase": {"reference": "clk", "quadrature": "nope"}},
            {"phase": {"reference": "clk", "quadrature": "clk"}},
            {"oscillator": oscillator},
        ):
            with self.subTest(changes=changes), self.assertRaises(phase.PhaseManifestError):
                self.parse(**changes)

    def test_every_phase_figure_is_gated_on_both_pairs_sustaining(self):
        spec = self.parse()
        found = spec.measurements()
        for name, expr in found.items():
            if name.endswith(("_deg", "_ps")):
                self.assertTrue(expr.startswith("h_phase_ok*("), (name, expr))
                self.assertTrue(expr.endswith(f"- {-phase.NO_PHASE}"), (name, expr))
        ok = next(line for line in spec.analyses() if line.startswith("let h_phase_ok ="))
        self.assertIn("h_clk_sustained*h_clkq_sustained", ok)
        for edge in ("a_d", "b_d", "a_p", "a_n", "b_p", "b_n"):
            self.assertIn(f"h_phase_{edge}_11 <= ", ok)


@REQUIRES_NGSPICE
class PhaseWindowTests(ExperimentFixture):
    def test_sustained_pairs_need_in_window_differential_edges_for_phase(self):
        # The common mode drives the leg crossings throughout. Before 40 ns
        # the differential sine crosses zero but stays below the 1 nV offset.
        data = manifest("quadrature-joined")
        del data["oscillator"]["window"]  # The ideal source has no tail devices.
        source = """
            .param w=6.283185307179586g
            .param onset=40n
            Bcm cm 0 V = 1.5 + 0.01*sin(w*time + 0.3)
            Ba a 0 V = (time < onset ? 0.25n : 0.2)*sin(w*time)
            Bb b 0 V = (time < onset ? 0.25n : 0.2)*sin(w*time - pi/2)
            Bap clk_0_p 0 V = v(cm) + v(a)/2
            Ban clk_0_n 0 V = v(cm) - v(a)/2
            Bbp clk_1_p 0 V = v(cm) + v(b)/2
            Bbn clk_1_n 0 V = v(cm) - v(b)/2
        """
        self.write_manifest({
            "netlist": "x.spice", "analyses": data["analyses"],
            "oscillator": data["oscillator"], "phase": data["phase"],
            "checks": {"clk_sustained": {"min": 1}, "clkq_sustained": {"min": 1}},
            "measure": {f"last_{edge}": f"h_phase_{edge}_11"
                        for edge in ("a_d", "b_d", "a_p", "a_n", "b_p", "b_n")},
        })
        pdk = fake_pdk(self.root / "pdk")
        pdk.model_lib.write_text(".lib typical\n.endl typical\n.lib res_typical\n.endl res_typical\n")
        point = corners.build_grid(corners.resolve_corners(["tt"]), [25.0], [3.3])[0]
        for scale in (None, 0.5):
            for onset in ("40n", "0"):
                with self.subTest(scale=scale, onset=onset):
                    self.write("x.spice", source.replace("onset=40n", f"onset={onset}"))
                    tb = cli.load(self.tb_dir, tmax_scale=scale)
                    result = runner.run_point(tb, pdk, point, self.root / "work", num_threads=1)
                    self.assertEqual(result.status, "ok", result.message)
                    m = result.measurements
                    self.assertEqual((m["clk_sustained"], m["clkq_sustained"]), (1, 1))
                    for leg in ("a_p", "a_n", "b_p", "b_n"):
                        self.assertLessEqual(m[f"last_{leg}"], 48e-9)
                    if onset == "0":
                        self.assertEqual(m["phase_valid"], 1)
                        self.assertAlmostEqual(m["quad_phase_deg"], 90, places=3)
                    else:
                        self.assertGreater(m["last_a_d"], 48e-9)
                        self.assertGreater(m["last_b_d"], 48e-9)
                        self.assertEqual(m["phase_valid"], 0)
                        for name in tb.measure:
                            if name.endswith(("_deg", "_ps")):
                                self.assertEqual(m[name], phase.NO_PHASE, name)


class SeedTests(unittest.TestCase):
    def test_each_seed_point_writes_its_own_seed_option_and_the_others_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdk = fake_pdk(Path(tmp) / "gf180mcuD")
            for slug in ("quadrature-mismatch-supply-load", "quadrature-supply-load"):
                tb = cli.load(SIM_DIR / slug)
                points = cli._grid(tb, corners.resolve_corners(["tt"]))
                for point in points[:3]:
                    deck = runner.compose_deck(tb, pdk, point)
                    params = dict(point.sweep_params())
                    seeds = [line for line in deck.splitlines() if line.startswith(".option seed")]
                    expected = (
                        [f".option seed={params['mismatch_seed']}"]
                        if "mismatch_seed" in params else []
                    )
                    self.assertEqual(seeds, expected, slug)


class BenchTests(unittest.TestCase):
    def test_the_dut_benches_measure_over_the_frequency_bench_s_window_and_step(self):
        for slug in BENCHES:
            frequency = manifest(
                "max-frequency-joined" if slug == "quadrature-joined" else "max-frequency-supply-load"
            )
            data = manifest(slug)
            with self.subTest(bench=slug):
                for key in ("t_start", "t_stop", "cycles", "sustained"):
                    self.assertEqual(data["oscillator"][key], frequency["oscillator"][key])
                self.assertEqual(data["analyses"], frequency["analyses"])
                self.assertEqual(data["dut"], frequency["dut"])
                self.assertEqual(data["stress"], frequency["stress"])
                self.assertNotIn("checks", data, "a characterization sets no bound")

    def test_mismatch_is_switched_on_in_the_mismatch_bench_alone(self):
        for slug in BENCHES:
            tb = cli.load(SIM_DIR / slug)
            on = ".param sw_stat_mismatch=1" in tb.captured_netlist().decode()
            self.assertEqual(on, slug == "quadrature-mismatch-supply-load", slug)


class RecordTests(unittest.TestCase):
    def test_the_readme_holds_the_tables_the_records_give(self):
        folder = SIM_DIR / "quadrature-supply-load"
        script = folder / "diagnostics" / "phase_summary.py"
        out = subprocess.run(
            [sys.executable, str(script)], capture_output=True, text=True, check=True
        ).stdout
        readme = (folder / "README.md").read_text()
        rows = [line for line in out.splitlines() if line.startswith("|")]
        self.assertTrue(rows)
        for row in rows:
            self.assertIn(row, readme)


@REQUIRES_TOOLS
class IdealSourceIntegrationTests(unittest.TestCase):
    def test_the_known_offsets_are_recovered_within_the_bench_s_tolerance(self):
        # The manifest's own checks hold the expected values and tolerance;
        # the run fails if any point misses one.
        with tempfile.TemporaryDirectory() as tmp:
            rc = cli.main([
                "point", str(SIM_DIR / "reference-four-phase"), "tt", "25", "3.3", "--no-write",
                "--workdir", tmp,
            ])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
