"""The row 3 decision must survive re-reading the archived evidence."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM / "top-frequency-row3"))
import qualify


class WitnessTests(unittest.TestCase):
    def test_published_table_rebuilds_with_one_qualified_setting_per_corner(self):
        subprocess.run([sys.executable, str(qualify.BENCH / "qualify.py"), "--check"], check=True)

    def test_uncertainty_and_convergence_use_unrounded_frequencies(self):
        bound = qualify.TARGET_HZ
        u = qualify.LIMIT_HZ
        self.assertEqual(qualify.frequency_state(bound + u, bound + u - 0.01, u), "unresolved at bound")
        self.assertEqual(qualify.frequency_state(bound + u, bound + u, u), "qualified")
        self.assertEqual(qualify.frequency_state(bound, bound + u, u), "unresolved convergence")
        self.assertEqual(qualify.frequency_state(bound - 2 * u, bound - 2 * u, u), "sampled shortfall")

    def test_final_setting_in_hot_corner_requires_persistence_and_all_ratings(self):
        tb = qualify.cli.load(qualify.BENCH)
        point = next(p for p in qualify.planned_points(tb) if p.corner.name == "sf_res_min"
                     and p.temp_c == 125 and p.vdd == 2.97)
        _, raw = qualify.read_run(tb, "20270101-001322-50f463b")
        # Mutate copies of one completed raw output; this is a decision-rule test.
        data = raw[point.corner_id]
        self.assertEqual(data["clk_sustained"], 1)
        pair = [(2.0, "a", data), (1.0, "b", data.copy())]
        refs = {1.0: 0.0, 2.0: 0.0}
        self.assertEqual(qualify.compare(tb, point, pair[:1], refs)["result"], "unresolved missing step")
        for metric in ("xm1_vgb", "xm1_vsb", "xm1_vsb_fwd", "xm103_ires"):
            with self.subTest(metric=metric):
                altered = dict(data, **{metric: tb.checks[metric]["max"] + 1e-6})
                self.assertIn(metric, qualify.compare(tb, point, [pair[0], (1.0, "b", altered)], refs)["result"])
        pair[1][2]["clk_sustained"] = 0
        self.assertEqual(qualify.compare(tb, point, pair, refs)["result"], "unresolved persistence")
        with self.assertRaisesRegex(ValueError, "reference bias"):
            qualify.compare(tb, point, pair, {1.0: 0.0, 2.0: qualify.LIMIT_HZ})
        with self.assertRaisesRegex(ValueError, "halving"):
            qualify.compare(tb, point, [pair[0], (0.9, "b", data)], refs)

    def test_current_sums_cover_every_extracted_tail_finger_once(self):
        # Read the unbiased terminals from the extraction. Adjacent fingers
        # alternate D/S orientation but share a stage tail, bias gate and VSS.
        tb = qualify.cli.load(qualify.BENCH)
        groups = {}
        for line in tb.dut[0].read_text().lower().splitlines():
            if not line.startswith("xm"):
                continue
            name, d, g, s, _, model, *_ = line.split()
            gate = g.split("__")[0]
            if gate not in ("tail_bias", "takeoff_tail_bias"):
                continue
            self.assertEqual(model, "nfet_03v3")
            nodes = {d.split("__")[0], s.split("__")[0]}
            nodes.remove("vss")
            tail, = nodes
            groups.setdefault((gate, tail), []).append(name)
        window = json.loads(tb.manifest_bytes)["oscillator"]["window"]
        for role, gate, count in (("loop", "tail_bias", 16), ("takeoff", "takeoff_tail_bias", 2)):
            stages = [ids for (bias, tail), ids in groups.items() if bias == gate]
            self.assertEqual([len(stage) for stage in stages], [count, count])
            for stage, devices in enumerate(stages, 1):
                for finger, device in enumerate(devices, 1):
                    self.assertEqual(window[f"{role}_tail_{stage}_finger_{finger}"], f"avg @m.xvco.{device}.m0[id]")
