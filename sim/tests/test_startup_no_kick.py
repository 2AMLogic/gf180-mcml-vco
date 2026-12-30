#!/usr/bin/env python3
"""The bench that starts the oscillator without the kick (issue #10): what it
sweeps, what its fragment does and does not contain, how a point is judged,
and three points of the real bench through the real harness. No PDK and no
ngspice is required, except the integration tests, which are skipped when
either is missing.

    python3 -m unittest sim/tests/test_startup_no_kick.py -v
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SIM_DIR.parent
sys.path.insert(0, str(SIM_DIR))
sys.path.insert(0, str(REPO_ROOT / "design"))

import export_netlist as en
from _fixtures import REQUIRES_TOOLS
from harness import cli, corners, oscillator, runner, startup

# Bench slugs resolve against the caller's directory: the tests name the directory.
BENCH = str(SIM_DIR / "startup-no-kick")
UPSTREAM_BENCH = str(SIM_DIR / "upstream-typical-point")
DUT = REPO_ROOT / "design/netlist/vco_core_pfet_fingers.spice"
FRAGMENT = SIM_DIR / BENCH / "testbench/tb_startup_no_kick.spice"
UPSTREAM_FRAGMENT = SIM_DIR / UPSTREAM_BENCH / "testbench/tb_vco_core_pfet_fingers.spice"


def level(axis, label):
    return next(value for value in axis.values if value.label == label)


class SweepTests(unittest.TestCase):
    """Every corner of the matrix, three load codes, three tail currents and
    the five ways the ring is started."""

    @classmethod
    def setUpClass(cls):
        cls.tb = cli.load(BENCH)
        cls.axes = {axis.name: axis for axis in cls.tb.sweep}

    def test_the_full_matrix_is_135_points_of_environment_crossed_with_45_starts(self):
        self.assertEqual(self.tb.corners, ("mos_x_res",))
        self.assertEqual(self.tb.temperatures_c, (-40.0, 25.0, 125.0))
        grid = cli._grid(self.tb, corners.resolve_corners(self.tb.corners))
        self.assertEqual(len(grid), 135 * 45)
        self.assertEqual(len({(p.corner.name, p.temp_c, p.vdd) for p in grid}), 135)
        one_corner = cli._grid(self.tb, corners.resolve_corners(["tt"]))
        self.assertEqual(len(one_corner), 9 * 45)  # the `corner` command's record
        self.assertEqual(grid[0].corner_id, "tt_-40c_2.97v_load_code-0_tail_current-64u_start-ramp")
        self.assertEqual(grid[-1].corner_id,
                         "sf_res_max_125c_3.63v_load_code-30_tail_current-1024u_start-latched_np")

    def test_the_load_codes_span_the_fingers_from_all_on_to_one_on(self):
        code = self.axes["load_code"]
        self.assertEqual(code.labels, ("0", "16", "30"))
        for value in code.values:
            with self.subTest(code=value.label):
                self.assertEqual(
                    dict(value.params),
                    dict(zip(en.BIT_PARAMS, (str(bit) for bit in en.load_code_bits(int(value.label))),
                             strict=True)),
                )
        self.assertEqual(en.load_code_bits(0), (0, 0, 0, 0, 0))
        self.assertEqual(en.load_code_bits(16), (0, 0, 0, 0, 1))
        self.assertEqual(en.load_code_bits(30), (0, 1, 1, 1, 1))

    def test_the_tail_currents_are_the_ends_and_the_default_of_the_upstream_sweep(self):
        tails = self.axes["tail_current"]
        self.assertEqual(tails.labels, ("64u", "128u", "1024u"))
        self.assertEqual(tails.param_names, ("tail_current",))
        upstream = json.loads((SIM_DIR / UPSTREAM_BENCH / "testbench/tb.json").read_text())
        upstream_tails = next(a for a in upstream["sweep"] if a["name"] == "tail_current")["values"]
        for label in tails.labels:  # each is a point of the upstream's octave step
            self.assertIn(label, upstream_tails)
        self.assertIn(".param vco_tail_current=128u", DUT.read_text())  # the schematic's default

    def test_the_ramp_start_has_no_initial_condition_and_the_supply_ramps(self):
        ramp = level(self.axes["start"], "ramp")
        self.assertEqual(dict(ramp.params), {
            "supply_step": "0", "ic_s1_p": "0", "ic_s1_n": "0", "ic_s2_p": "0", "ic_s2_n": "0",
        })
        self.assertEqual(self.tb.params, {"supply_ramp": "10n", "startup_asymmetry": "1u"})

    def test_the_four_latched_starts_hold_each_stage_at_opposite_rails_on_a_standing_supply(self):
        high, low = "vdd_val", "0"
        expected = {
            "latched_pp": (high, low, high, low),
            "latched_nn": (low, high, low, high),
            "latched_pn": (high, low, low, high),
            "latched_np": (low, high, high, low),
        }
        self.assertEqual(self.axes["start"].labels, ("ramp", *expected))
        for label, (s1p, s1n, s2p, s2n) in expected.items():
            with self.subTest(level=label):
                self.assertEqual(dict(level(self.axes["start"], label).params), {
                    "supply_step": "1", "ic_s1_p": s1p, "ic_s1_n": s1n, "ic_s2_p": s2p, "ic_s2_n": s2n,
                })


class FragmentTests(unittest.TestCase):
    """The upstream-typical-point fragment minus its kick, plus the ramp, the
    asymmetry and the initial conditions -- and nothing else."""

    @classmethod
    def setUpClass(cls):
        cls.text = FRAGMENT.read_text()
        cls.upstream = UPSTREAM_FRAGMENT.read_text()

    def cards(self, pattern):
        return re.findall(r"(?m)^(?:" + pattern + r")\s+\S.*$", self.text)

    def test_there_is_no_kick_and_no_other_pulse(self):
        self.assertNotRegex(self.text, r"(?m)^I2 ")
        self.assertNotIn("PULSE", self.text)
        self.assertIn("I2 xvco.stage2_out_n xvco.stage2_out_p PULSE(0 5u 1n 20p 20p 80p 0 1)",
                      self.upstream)  # the kick this bench exists to do without

    def test_the_supply_ramps_and_stands_still_for_the_latched_starts(self):
        self.assertEqual(self.cards("vdd"), ["vdd vdd 0 PWL(0 {vdd_val*supply_step} {supply_ramp} {vdd_val})"])
        self.assertEqual(re.findall(r"(?m)^[VI]\d+ .*\bPWL\(", self.text), [])  # no second source ramps

    def test_the_asymmetry_is_proportional_to_the_supply_and_pulls_on_stage_1_out_p(self):
        self.assertEqual(self.cards("G3"),
                         ["G3 xvco.stage1_out_p 0 vdd 0 'startup_asymmetry / vdd_nom'"])
        # Beside it only the upstream's own 1 G resistor to ground pulls on that node.
        self.assertEqual(re.findall(r"(?m)^(\S+) xvco\.stage1_out_p 0 ", self.text), ["G3", "R1"])

    def test_the_initial_conditions_are_the_four_loop_nodes_and_nothing_else(self):
        self.assertEqual(self.cards(r"\.ic"), [(
            ".ic v(xvco.stage1_out_p)={ic_s1_p} v(xvco.stage1_out_n)={ic_s1_n} "
            "v(xvco.stage2_out_p)={ic_s2_p} v(xvco.stage2_out_n)={ic_s2_n}"
        )])

    def test_the_bias_mirrors_the_resistors_and_the_ring_are_the_upstream_bench_s_own(self):
        for card in re.findall(r"(?m)^(?:XB|R[1-4]|XVCO) .*$", self.upstream):
            self.assertIn(card + "\n", self.text, card[:40])
        # Every card of the fragment, in order: the ring has no device of its own here.
        self.assertEqual(re.findall(r"(?m)^(?:XM|XR|XB|XV|I|R|G|E)\S*", self.text),
                         ["XB", "G3", "R1", "R2", "R3", "R4", "XVCO"])
        self.assertNotRegex(self.text, r"(?m)^\.param")  # nothing overrides the sweep

    def test_the_dut_is_the_schematic_as_drawn_with_the_shared_bias_mirrors(self):
        tb = cli.load(BENCH)
        self.assertEqual([path.name for path in tb.dut],
                         ["vco_core_pfet_fingers.spice", "vco_bias_mirrors.spice"])
        self.assertEqual(tb.netlist_provenance, "schematic")


class JudgementTests(unittest.TestCase):
    """How a point is judged, and what the record will state."""

    @classmethod
    def setUpClass(cls):
        cls.tb = cli.load(BENCH)
        cls.manifest = json.loads((SIM_DIR / BENCH / "testbench" / "tb.json").read_text())

    def test_the_window_counts_21_crossings_and_qualifies_late_persistence(self):
        osc = oscillator.parse_oscillator(
            {"analyses": self.tb.analyses[:1], "oscillator": self.manifest["oscillator"]}, Path("tb.json")
        )
        self.assertEqual(osc.cycles, 20)
        self.assertAlmostEqual(osc.t_start, 60e-9)
        self.assertAlmostEqual(osc.t_stop, 100e-9)
        self.assertEqual(osc.sustained_floor, 1e-3)
        self.assertTrue(osc.require_late_cycle)
        self.assertIn("if (h_clk_late_window_count >= 21)*(h_clk_late_count >= 3)", self.tb.analyses)
        self.assertIn("meas tran h_clk_vhi max h_clk_sig from=90n to=100n", self.tb.analyses)
        self.assertEqual(self.tb.measure["clk_freq"], "h_clk_sustained*(1/h_clk_late_period + 1) - 1")
        self.assertEqual(self.tb.checks["clk_sustained"], {"min": 1, "description": self.tb.checks[
            "clk_sustained"]["description"]})

    def test_the_run_leaves_room_for_the_padding_after_the_window(self):
        tran = oscillator.parse_tran(self.tb.analyses[0], Path("t"))
        self.assertAlmostEqual(tran.tstep, 4.166666666e-12)
        self.assertAlmostEqual(tran.tmax, 4.166666666e-12)
        self.assertLessEqual(tran.tmax, 1 / (80 * 3e9))  # 80 steps per cycle at 3 GHz
        self.assertEqual(tran.tstart, 0.0)  # the start-up is simulated from t = 0
        self.assertAlmostEqual(tran.tstop - 100e-9, 2.4e-9)  # 24 padding periods of 100 ps

    def test_the_time_to_90_percent_is_taken_from_t_zero_and_is_minus_one_without_a_start(self):
        start = startup.parse_startup(self.manifest, Path("tb.json"))
        self.assertEqual(start.fraction, 0.9)
        self.assertEqual(self.tb.measure["clk_t90"], "h_clk_sustained*(h_clk_t90 + 1) - 1")
        self.assertEqual(self.tb.measure["clk_dc"], "h_clk_dc")
        self.assertIn("let h_clk_t90_level = h_clk_sustained*0.9*h_clk_amp + (1 - h_clk_sustained)*600",
                      self.tb.analyses)
        self.assertIn("meas tran h_clk_dc avg h_clk_sig from=60n to=100n", self.tb.analyses)

    def test_the_claim_and_pass_check_refer_to_the_generated_criterion(self):
        for text in (self.tb.claim, self.tb.checks["clk_sustained"]["description"]):
            self.assertIn("Sustained-oscillation criterion", text)
            self.assertIn("Evidence", text)
        criterion = self.tb.evidence.sustained_criterion
        self.assertIn("within one maximum time step of the last period", criterion)
        self.assertIn("no more than 1 % of the largest", criterion)
        self.assertIn("within the last period plus one maximum time step", criterion)

    def test_every_device_is_checked_for_stress_with_the_bench_s_own_ratings_check(self):
        stress_bench = json.loads(
            (SIM_DIR / "device-stress-pfet-fingers/testbench/tb.json").read_text())
        self.assertEqual(self.manifest["stress"], stress_bench["stress"])
        self.assertEqual(self.tb.evidence.as_dict()["stress_device_count"], 46)
        self.assertEqual(sum(1 for name in self.tb.measure if name.endswith("_vds")), 38)
        criterion = self.tb.evidence.sustained_criterion
        self.assertIn("at least 21 rising zero crossings", criterion)
        self.assertIn("two contiguous complete periods", criterion)
        self.assertIn("first period with differential half peak-to-peak below 1 mV", criterion)
        self.assertIn("last 20 periods from that run, or all if fewer", criterion)
        self.assertIn("final quarter of the measurement window", self.tb.evidence.t90_definition)
        self.assertTrue(self.tb.evidence.is_characterization)


class KickControlTests(unittest.TestCase):
    """The diagnostic that starts the bench the way the upstream testbench
    does: the kick in, the ramp and the asymmetry out."""

    def test_the_control_bench_has_the_kick_and_neither_the_ramp_nor_the_asymmetry(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "kick_control", SIM_DIR / BENCH / "diagnostics/kick_control.py")
        control = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(control)
        scratch = SIM_DIR / BENCH / "_build"
        scratch.mkdir(exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix="test-kick-control-", dir=scratch))
        self.addCleanup(shutil.rmtree, work, ignore_errors=True)
        tb = control.kick_bench(work)
        fragment = (work / "testbench" / "x.spice").read_text()
        self.assertIn(control.KICK + "\n", fragment)
        self.assertNotIn(control.RAMPED_SUPPLY, fragment)
        self.assertNotIn(control.ASYMMETRY, fragment)
        self.assertIn(control.STEPPED_SUPPLY, fragment)
        self.assertEqual(tb.params["startup_asymmetry"], "0")
        self.assertEqual([value.label for value in tb.sweep[2].values], ["ramp"])
        self.assertEqual(dict(tb.sweep[2].values[0].params)["supply_step"], "1")
        self.assertIn("clk_sustained", tb.measure)  # judged like the bench itself


@REQUIRES_TOOLS
class StartUpIntegrationTests(unittest.TestCase):
    """Three points of the real bench through the real harness, without
    recording: a ramp start that oscillates, one that does not, and a
    latched start that escapes."""

    def run_point(self, corner, temp, vdd, code, tail, start):
        from harness.pdk import find_pdk

        tb = cli.load(BENCH)
        axes = [axis.values for axis in tb.sweep]
        chosen = tuple(next(v for v in a if v.label == lbl)
                       for a, lbl in zip(axes, (str(code), tail, start)))
        pvt = corners.build_grid(corners.resolve_corners([corner]), [temp], [vdd])
        with tempfile.TemporaryDirectory() as work:
            point = corners.expand_sweep(pvt, [(value,) for value in chosen])[0]
            result = runner.run_point(tb, find_pdk(SIM_DIR), point, Path(work), num_threads=1)
        self.assertEqual(result.status, "ok", result.message)
        return result.measurements

    def test_the_ring_starts_from_the_ramp_at_the_typical_point(self):
        m = self.run_point("tt", 25.0, 3.3, 0, "64u", "ramp")
        self.assertEqual(m["clk_sustained"], 1.0)
        self.assertTrue(1.0e9 < m["clk_freq"] < 4.0e9, m)
        self.assertGreater(m["clk_vdiff_amp"], 0.1, m)
        self.assertTrue(0 < m["clk_t90"] < 60e-9, m)
        self.assertLess(abs(m["clk_dc"]), 1e-2, m)
        self.assertLess(abs(m["loop_tail_1_current"] / 64e-6 - 1), 0.05, m)

    def test_a_point_without_sustained_oscillation_is_recorded_not_failed(self):
        m = self.run_point("ss_res_min", 125.0, 2.97, 0, "64u", "ramp")
        self.assertEqual(m["clk_sustained"], 0.0)
        self.assertEqual(m["clk_freq"], -1.0)
        self.assertEqual(m["clk_t_first"], -1.0)
        self.assertEqual(m["clk_t90"], -1.0)
        self.assertLess(m["clk_vdiff_amp"], 1e-3, m)

    def test_the_ring_leaves_a_latched_start_at_the_typical_point(self):
        m = self.run_point("tt", 25.0, 3.3, 0, "64u", "latched_pp")
        self.assertEqual(m["clk_sustained"], 1.0)
        self.assertTrue(0 < m["clk_t90"] < 60e-9, m)
        self.assertGreater(m["clk_vdiff_amp"], 0.1, m)


if __name__ == "__main__":
    unittest.main()
