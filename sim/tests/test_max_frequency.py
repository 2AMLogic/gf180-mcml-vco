#!/usr/bin/env python3
"""The benches that find the maximum oscillation frequency at every corner
(issue #6): what each sweeps, what its fragment contains, how a point is
judged, and a point of each real bench through the real harness. No PDK and
no ngspice is required, except the integration tests, which are skipped when
either is missing.

    python3 -m unittest sim/tests/test_max_frequency.py -v
"""

from __future__ import annotations

import itertools
import json
import math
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
from harness import cli, corners, oscillator, runner, stress

# Bench slugs resolve against the caller's directory: the tests name the directory.
FINGERS = str(SIM_DIR / "max-frequency-pfet-fingers")
SUPPLY = str(SIM_DIR / "max-frequency-supply-load")
UPSTREAM_BENCH = str(SIM_DIR / "upstream-typical-point")
DUT_FINGERS = REPO_ROOT / "design/netlist/vco_core_pfet_fingers.spice"
DUT_SUPPLY = REPO_ROOT / "design/netlist/vco_core_supply_load.spice"
FRAGMENT_FINGERS = SIM_DIR / FINGERS / "testbench/tb_max_frequency_pfet_fingers.spice"
FRAGMENT_SUPPLY = SIM_DIR / SUPPLY / "testbench/tb_max_frequency_supply_load.spice"
UPSTREAM_FRAGMENT = SIM_DIR / UPSTREAM_BENCH / "testbench/tb_vco_core_pfet_fingers.spice"

BENCHES = (FINGERS, SUPPLY)
# The upstream's octave step (.STEP OCT vco_tail_current 4u 1024u 3): its lowest
# point, 322.5 uA, and every point from 512 uA, continued past its end. The
# fingered netlist is swept to 2048 uA; the supply-load netlist, which keeps pace
# with the programmed current past 2 mA, to 8192 uA.
FINGER_TAILS = (
    "64u", "322.5398u", "512u", "645.0796u", "812.7493u", "1024u",
    "1290.159u", "1625.499u", "2048u",
)
SUPPLY_TAILS = FINGER_TAILS + (
    "2580.318u", "3250.997u", "4096u", "5160.637u", "6501.995u", "8192u",
)
TAILS = {FINGERS: FINGER_TAILS, SUPPLY: SUPPLY_TAILS}
#: The maximum time step of each bench and the frequency it gives 80 steps a cycle at.
TMAX_PS = {FINGERS: 3.125, SUPPLY: 2.403846153}
FASTEST_HZ = {FINGERS: 3.659e9, SUPPLY: 4.88e9}


def toolchain_ready() -> bool:
    from harness import toolchain as toolchain_mod
    from harness.pdk import PdkConfigError, PdkNotFound, find_pdk
    from harness.runner import NgspiceMissing, ngspice_version

    try:
        ngspice = ngspice_version()
        pdk = find_pdk(SIM_DIR)
    except (NgspiceMissing, PdkNotFound, PdkConfigError):
        return False
    return not toolchain_mod.check(
        pdk.version, ngspice, sys.version.split()[0], toolchain_mod.load_pins(SIM_DIR)
    )


REQUIRES_TOOLS = unittest.skipUnless(
    toolchain_ready(), "ngspice and the pinned gf180mcu PDK are required"
)


def si(label: str) -> float:
    """An ngspice scale-suffixed current in ampères (``"64u"`` -> ``64e-6``)."""
    return oscillator.parse_scaled_number(label, "tail", Path("tb.json"), "a current")


def cards(text: str, pattern: str) -> list[str]:
    return re.findall(r"(?m)^(?:" + pattern + r")\s+\S.*$", text)


class MatrixTests(unittest.TestCase):
    """Both benches: every corner of the matrix, crossed with the tail current."""

    @classmethod
    def setUpClass(cls):
        cls.tbs = {bench: cli.load(bench) for bench in BENCHES}

    def test_each_bench_is_the_135_corners_of_the_matrix_crossed_with_its_tail_currents(self):
        for bench, tb in self.tbs.items():
            with self.subTest(bench=bench):
                self.assertEqual(tb.corners, ("mos_x_res",))
                self.assertEqual(tb.temperatures_c, (-40.0, 25.0, 125.0))
                self.assertEqual(tb.nominal_supply_v, 3.3)
                self.assertEqual(tb.supply_tolerance, 0.1)
                grid = cli._grid(tb, corners.resolve_corners(tb.corners))
                self.assertEqual(len(grid), 135 * len(TAILS[bench]))
                environment = {(p.corner.name, p.temp_c, p.vdd) for p in grid}
                self.assertEqual(len(environment), 135)
                self.assertEqual({p.temp_c for p in grid}, {-40.0, 25.0, 125.0})
                self.assertEqual({round(p.vdd, 2) for p in grid}, {2.97, 3.30, 3.63})
                one_corner = cli._grid(tb, corners.resolve_corners(["tt"]))
                self.assertEqual(len(one_corner), 9 * len(TAILS[bench]))  # a `corner` record

    def test_the_grids_start_and_end_where_the_manifests_declare(self):
        fingers, supply = self.tbs[FINGERS], self.tbs[SUPPLY]
        fingers_grid = cli._grid(fingers, corners.resolve_corners(fingers.corners))
        supply_grid = cli._grid(supply, corners.resolve_corners(supply.corners))
        self.assertEqual(fingers_grid[0].corner_id, "tt_-40c_2.97v_load_code-0_tail_current-64u")
        self.assertEqual(fingers_grid[-1].corner_id,
                         "sf_res_max_125c_3.63v_load_code-0_tail_current-2048u")
        self.assertEqual(supply_grid[0].corner_id, "tt_-40c_2.97v_tail_current-64u")
        self.assertEqual(supply_grid[-1].corner_id, "sf_res_max_125c_3.63v_tail_current-8192u")

    def tails(self, bench):
        return next(a for a in self.tbs[bench].sweep if a.name == "tail_current")

    def test_the_tail_current_runs_upward_from_64_ua_to_each_bench_s_last_point(self):
        for bench in self.tbs:
            with self.subTest(bench=bench):
                axis = self.tails(bench)
                self.assertEqual(tuple(axis.labels), TAILS[bench])
                self.assertEqual(axis.param_names, ("tail_current",))
                currents = [si(label) for label in axis.labels]
                self.assertEqual(currents, sorted(currents))  # swept upward
                self.assertEqual(currents[0], 64e-6)
        self.assertEqual(si(TAILS[FINGERS][-1]), 2048e-6)
        self.assertEqual(si(TAILS[SUPPLY][-1]), 8192e-6)

    def test_every_point_is_a_third_of_an_octave_from_64_ua_on_the_upstream_s_step(self):
        # .STEP OCT vco_tail_current 4u 1024u 3, continued past 1024 uA.
        for bench in self.tbs:
            for label in self.tails(bench).labels:
                with self.subTest(bench=bench, tail=label):
                    thirds = math.log2(si(label) / 64e-6) * 3
                    self.assertAlmostEqual(thirds, round(thirds), delta=1e-4)

    def test_from_512_ua_up_every_point_of_the_step_is_run(self):
        # Where the top of a corner lies, the sweep has the upstream's own resolution,
        # and it runs past the upstream's last point, 1024 uA.
        for bench in self.tbs:
            axis = self.tails(bench)
            dense = [si(label) for label in axis.labels if si(label) >= 512e-6]
            self.assertEqual(dense[0], 512e-6)
            for low, high in itertools.pairwise(dense):
                self.assertAlmostEqual(high / low, 2 ** (1 / 3), delta=2e-5)
            self.assertEqual(len(dense), len(TAILS[bench]) - 2)
            self.assertGreaterEqual(len(dense), 7)  # three points past 1024 uA, at least

    def test_the_points_below_1024_ua_are_the_upstream_typical_point_s_own_points(self):
        upstream = json.loads((SIM_DIR / UPSTREAM_BENCH / "testbench/tb.json").read_text())
        upstream_tails = tuple(
            next(a for a in upstream["sweep"] if a["name"] == "tail_current")["values"])
        self.assertEqual(len(upstream_tails), 13)  # the upstream's step ended at 1024 uA
        for bench in self.tbs:
            self.assertEqual(tuple(label for label in TAILS[bench] if si(label) <= 1024e-6),
                             tuple(label for label in upstream_tails if label in TAILS[bench]))
        self.assertTrue("\n.param vco_tail_current=128u\n" in DUT_FINGERS.read_text(),
                        "the schematic's default tail current, declared by the DUT")

    def test_the_pfet_fingers_bench_runs_the_fastest_load_code_only(self):
        tb = self.tbs[FINGERS]
        self.assertEqual([axis.name for axis in tb.sweep], ["load_code", "tail_current"])
        code = tb.sweep[0]
        self.assertEqual(code.labels, ("0",))
        bits = en.load_code_bits(0)
        self.assertEqual(bits, (0, 0, 0, 0, 0))  # every finger on: the least load resistance
        self.assertEqual(
            dict(code.values[0].params),
            dict(zip(en.BIT_PARAMS, (str(bit) for bit in bits), strict=True)),
        )
        self.assertEqual(tb.params, {})

    def test_the_supply_load_bench_has_no_load_code_and_sweeps_farther(self):
        tb = self.tbs[SUPPLY]
        self.assertEqual([axis.name for axis in tb.sweep], ["tail_current"])
        self.assertNotIn("vco_load_pfet_bit", DUT_SUPPLY.read_text())
        # Both benches share every point up to 2048 uA; the supply-load bench runs on.
        self.assertEqual(TAILS[SUPPLY][:len(TAILS[FINGERS])], TAILS[FINGERS])


class FragmentTests(unittest.TestCase):
    """The circuit of each fragment: the upstream testbench's own elements on
    the exported ring, and nothing that would override the sweep."""

    @classmethod
    def setUpClass(cls):
        cls.fingers = FRAGMENT_FINGERS.read_text()
        cls.supply = FRAGMENT_SUPPLY.read_text()
        cls.upstream = UPSTREAM_FRAGMENT.read_text()

    def test_the_pfet_fingers_fragment_is_the_upstream_typical_point_s_circuit(self):
        # Every card of that bench's fragment, byte for byte, in its order.
        pattern = r"(?m)^(?:vdd|XM|I\d|R\d|XVCO)\S* .*$"
        self.assertEqual(re.findall(pattern, self.fingers), re.findall(pattern, self.upstream))

    def test_the_supply_load_fragment_differs_in_the_ring_instance_alone(self):
        upstream_cards = re.findall(r"(?m)^(?:vdd|XM[12]|I[012]|R[1-4]) .*$", self.upstream)
        self.assertEqual(
            re.findall(r"(?m)^(?:vdd|XM[12]|I[012]|R[1-4]) .*$", self.supply), upstream_cards
        )
        self.assertEqual(
            cards(self.supply, "XVCO"),
            [("XVCO vdd 0 tail_bias takeoff_tail_bias clk_0 clk_1 clk_2 clk_3 "
              "vco_core_ring_supply_load")],
        )
        self.assertNotIn("vco_load_pfet_bit", self.supply)

    def test_each_fragment_keeps_the_upstream_s_kick_bias_mirrors_and_1g_resistors(self):
        for text in (self.fingers, self.supply):
            with self.subTest(fragment=text.splitlines()[0]):
                self.assertEqual(
                    cards(text, "I2"),
                    ["I2 xvco.stage2_out_n xvco.stage2_out_p PULSE(0 5u 1n 20p 20p 80p 0 1)"],
                )
                self.assertEqual(cards(text, "I0"), ["I0 0 tail_bias 'tail_current'"])
                self.assertEqual(cards(text, "I1"), [
                    ("I1 0 takeoff_tail_bias "
                     "'tail_current * vco_takeoff_ratio * vco_takeoff_tail_adjust'")
                ])
                self.assertEqual(cards(text, "R[1-4]"), [
                    "R1 xvco.stage1_out_p 0 1G", "R2 xvco.stage1_out_n 0 1G",
                    "R3 xvco.stage2_out_p 0 1G", "R4 xvco.stage2_out_n 0 1G",
                ])
                self.assertEqual(cards(text, "vdd"), ["vdd vdd 0 dc 'vdd_val'"])

    def test_no_fragment_declares_a_parameter_or_the_dut_s_own_tail_current(self):
        for text in (self.fingers, self.supply):
            self.assertEqual(cards(text, r"\.param"), [])  # nothing overrides the sweep
            # The DUT declares vco_tail_current at the top level, so a fragment
            # card that named it would compete with the sweep (comments may).
            live = [line for line in text.splitlines() if not line.startswith("*")]
            self.assertNotIn("vco_tail_current", "\n".join(live))

    def test_each_bench_names_its_own_netlist_variant_at_schematic_level(self):
        fingers, supply = cli.load(FINGERS), cli.load(SUPPLY)
        self.assertEqual([path.name for path in fingers.dut], ["vco_core_pfet_fingers.spice"])
        self.assertEqual([path.name for path in supply.dut], ["vco_core_supply_load.spice"])
        self.assertEqual(fingers.netlist_provenance, "schematic")
        self.assertEqual(supply.netlist_provenance, "schematic")
        self.assertIn("vco_core_ring_pfet_fingers vco_load_pfet_bit_0={vco_load_pfet_bit_0}",
                      fingers.include_path.read_text())
        self.assertTrue("\n.param vco_tail_current=128u\n" in DUT_FINGERS.read_text(),
                        "the schematic's default tail current, declared by the DUT")


class JudgementTests(unittest.TestCase):
    """How a point is judged, and what each record states."""

    @classmethod
    def setUpClass(cls):
        cls.tbs = {bench: cli.load(bench) for bench in BENCHES}
        cls.manifests = {
            bench: json.loads((SIM_DIR / bench / "testbench/tb.json").read_text()) for bench in BENCHES
        }

    def osc(self, bench):
        manifest = self.manifests[bench]
        return oscillator.parse_oscillator(
            {"analyses": self.tbs[bench].analyses[:1], "oscillator": manifest["oscillator"]},
            Path("tb.json"),
        )

    def test_a_point_is_sustained_by_11_crossings_of_at_least_a_millivolt_between_20_and_40_ns(self):
        for bench, tb in self.tbs.items():
            with self.subTest(bench=bench):
                osc = self.osc(bench)
                self.assertEqual(osc.cycles, 10)
                self.assertAlmostEqual(osc.t_start, 20e-9)
                self.assertAlmostEqual(osc.t_stop, 40e-9)
                self.assertEqual(osc.sustained_floor, 1e-3)
                self.assertIn("meas tran h_clk_span trig h_clk_diff val=0 rise=1 td=20n "
                              "targ h_clk_diff val=0 rise=11 td=20n", tb.analyses)
                self.assertIn("let h_clk_sustained = (h_clk_last <= 4e-08)*(h_clk_amp >= 0.001)",
                              tb.analyses)
                self.assertEqual(tb.measure["clk_freq"], "h_clk_sustained*(10/h_clk_span + 1) - 1")
                self.assertEqual(tb.evidence.sustained_criterion, (
                    "sustained oscillation = at least 11 rising zero crossings of the "
                    "differential output inside the measurement window and a differential "
                    "amplitude there of at least 1 mV; where it does not hold, "
                    "<output>_sustained reads 0 and <output>_freq, <output>_t_first and "
                    "<output>_t_last read -1"
                ))

    def test_the_measured_output_is_the_upstream_s_and_the_delivered_tail_is_averaged(self):
        for bench, tb in self.tbs.items():
            with self.subTest(bench=bench):
                osc = self.osc(bench)
                self.assertEqual([(o.name, o.diff_p, o.diff_n) for o in osc.outputs],
                                 [("clk", "clk_0", "clk_2")])
                self.assertIn("let h_clk_sig = v(clk_0) - v(clk_2)", tb.analyses)
                self.assertEqual(tb.measure["loop_tail_1_current"], "h_win_loop_tail_1_current")
                self.assertEqual(tb.measure["loop_tail_2_current"], "h_win_loop_tail_2_current")
                self.assertIn("meas tran h_win_loop_tail_1_current avg "
                              "@m.xvco.x1.xm5.m0[id] from=20n to=40n", tb.analyses)
                self.assertIn("meas tran h_win_loop_tail_2_current avg "
                              "@m.xvco.x2.xm5.m0[id] from=20n to=40n", tb.analyses)

    def test_ten_periods_fill_the_window_down_to_half_a_gigahertz(self):
        for bench in self.tbs:
            osc = self.osc(bench)
            self.assertAlmostEqual(osc.cycles / 0.5e9, osc.t_stop - osc.t_start)

    def test_the_time_step_gives_80_steps_per_cycle_at_the_bench_s_fastest_point(self):
        # 4 GHz on the fingered netlist, 5.2 GHz on the supply-load netlist.
        for bench, tb in self.tbs.items():
            with self.subTest(bench=bench):
                tran = oscillator.parse_tran(tb.analyses[0], Path("t"))
                self.assertAlmostEqual(tran.tstep, TMAX_PS[bench] * 1e-12)
                self.assertAlmostEqual(tran.tmax, 1 / (80 * {FINGERS: 4e9, SUPPLY: 5.2e9}[bench]))
                self.assertLessEqual(tran.tmax, 1 / (80 * FASTEST_HZ[bench]))  # the fastest measured
                self.assertEqual(tran.tstart, 0.0)  # the start-up is simulated from t = 0

    def test_the_deck_leaves_room_for_the_padding_after_the_window(self):
        for bench, tb in self.tbs.items():
            with self.subTest(bench=bench):
                tran = oscillator.parse_tran(tb.analyses[0], Path("t"))
                osc = self.osc(bench)
                self.assertAlmostEqual(tran.tstop, 41e-9)
                self.assertAlmostEqual(tran.tstop - osc.t_stop, 1e-9)
                self.assertAlmostEqual(osc.pad_period, {FINGERS: 75e-12, SUPPLY: 57.7e-12}[bench])
                self.assertGreaterEqual(tran.tstop - osc.t_stop, (osc.cycles + 1) * osc.pad_period)
                self.assertIn(f"sin(2*PI*(time - 4e-08)/{oscillator.format_time(osc.pad_period)} + PI)",
                              tb.analyses[2])

    def test_a_missing_oscillation_is_an_outcome_and_only_the_ratings_fail_a_point(self):
        # The sweep runs upward until the oscillation stops: such a point is
        # recorded, and no check of the bench reads the frequency or the verdict.
        for bench, tb in self.tbs.items():
            with self.subTest(bench=bench):
                self.assertTrue(all(
                    name.endswith(("_vds", "_vgs", "_vgd", "_vdb", "_vdb_fwd", "_vres", "_vsub", "_ires"))
                    for name in tb.checks
                ), sorted(tb.checks)[:4])
                self.assertNotIn("clk_freq", tb.checks)
                self.assertNotIn("clk_sustained", tb.checks)
                self.assertTrue(tb.evidence.is_characterization)

    def test_every_device_is_checked_for_stress_with_the_landed_benches_own_blocks(self):
        landed = {
            FINGERS: json.loads((SIM_DIR / "upstream-typical-point/testbench/tb.json").read_text()),
            SUPPLY: json.loads(
                (SIM_DIR / "device-stress-supply-load/testbench/tb.json").read_text()),
        }
        counts = {FINGERS: (46, 38, 8, 20), SUPPLY: (26, 18, 8, 0)}
        for bench, tb in self.tbs.items():
            with self.subTest(bench=bench):
                self.assertEqual(self.manifests[bench]["stress"], landed[bench]["stress"])
                devices, mosfets, resistors, fingers = counts[bench]
                spec = stress.parse_stress(self.manifests[bench], Path("tb.json"))
                self.assertEqual(len(spec.devices), devices)
                self.assertEqual(sum(1 for name in tb.measure if name.endswith("_vds")), mosfets)
                self.assertEqual(sum(1 for name in tb.measure if name.endswith("_ires")), resistors)
                self.assertEqual(
                    sum(1 for d in spec.devices if d.model == "pfet_03v3"), fingers)
                self.assertEqual(tb.evidence.as_dict()["stress_device_count"], devices)
                self.assertIn("savecurrents", tb.options)


@REQUIRES_TOOLS
class MaxFrequencyIntegrationTests(unittest.TestCase):
    """A point of each real bench through the real harness, without recording."""

    def run_point(self, bench, corner, temp, vdd, levels):
        from harness.pdk import find_pdk

        tb = cli.load(bench)
        axes = [axis.values for axis in tb.sweep]
        chosen = tuple(next(v for v in a if v.label == lbl) for a, lbl in zip(axes, levels))
        pvt = corners.build_grid(corners.resolve_corners([corner]), [temp], [vdd])
        with tempfile.TemporaryDirectory() as work:
            point = corners.expand_sweep(pvt, [(value,) for value in chosen])[0]
            result = runner.run_point(tb, find_pdk(SIM_DIR), point, Path(work), num_threads=1)
        self.assertEqual(result.status, "ok", result.message)
        return result.measurements

    def test_each_typical_corner_repeats_the_upstream_typical_point_at_1024_ua(self):
        # sim/upstream-typical-point, record 20261205-120106-a62e0e9: load code 0
        # 2.310930 GHz; the supply-load variant has no record of its own there.
        fingers = self.run_point(FINGERS, "tt", 25.0, 3.3, ("0", "1024u"))
        self.assertEqual(fingers["clk_sustained"], 1.0)
        self.assertAlmostEqual(fingers["clk_freq"] / 2.310930e9, 1.0, delta=2e-3)
        self.assertAlmostEqual(fingers["loop_tail_1_current"] / 613.19e-6, 1.0, delta=2e-3)
        supply = self.run_point(SUPPLY, "tt", 25.0, 3.3, ("1024u",))
        self.assertEqual(supply["clk_sustained"], 1.0)
        self.assertGreater(supply["clk_freq"], fingers["clk_freq"])  # no fingers: the lighter load
        self.assertGreater(supply["clk_vdiff_amp"], 0.1)

    def test_the_fast_corner_oscillates_inside_the_time_step_rule(self):
        m = self.run_point(FINGERS, "ff_res_min", -40.0, 3.63, ("0", "1024u"))
        self.assertEqual(m["clk_sustained"], 1.0)
        self.assertTrue(3.0e9 < m["clk_freq"] < 4.0e9, m)  # 80 steps per cycle at 3.125 ps
        self.assertGreater(m["loop_tail_1_current"], 800e-6)  # the mirror keeps up here

    def test_the_slow_corner_is_measured_and_not_mistaken_for_a_stopped_oscillation(self):
        m = self.run_point(FINGERS, "ss_res_max", 125.0, 2.97, ("0", "1024u"))
        self.assertEqual(m["clk_sustained"], 1.0)
        self.assertTrue(1.0e9 < m["clk_freq"] < 2.0e9, m)


COLUMNS = (
    "corner-id", "mos", "resistor", "temp (C)", "supply (V)", "load_code", "tail_current",
    "clk_sustained", "clk_freq", "clk_vdiff_amp", "clk_t_first", "clk_t_last",
    "loop_tail_1_current", "loop_tail_2_current", "max \\|Vds\\| (V)", "max \\|Vgs\\| (V)",
    "max \\|Vgd\\| (V)", "max \\|Vdb\\| (V)", "max Vdb_fwd (V)", "max \\|Vres\\| (V)",
    "max \\|Ires\\| (mA)", "verdict",
)


def record_text(rows, status="characterized") -> str:
    """A record of the point table shape the harness writes, around ``rows``."""
    lines = [
        "# 20261206-000000-abcdef0", "", f"**Status**: {status}", "",
        "**Started (UTC)**: 2026-12-06T00:00:00+00:00", "**Wall time**: 1.00s", "",
        "## Result", "", "  | " + " | ".join(COLUMNS) + " |",
        "  |" + "---|" * len(COLUMNS),
    ]
    lines += ["  | " + " | ".join(row) + " |" for row in rows]
    lines += ["", "## Per-device worst-case stress", ""]
    return "\n".join(lines) + "\n"


def point(mos, res, temp, supply, tail, freq, *, sustained=1, verdict="PASS",
          tail_1=500e-6, tail_2=500e-6, amp=1.5, code="0"):
    return (
        f"`ff_res_min_{temp}c_{supply}v_load_code-{code}_tail_current-{tail}`", mos, res,
        f"{temp:g}", f"{supply:.2f}", code, tail, str(sustained),
        f"{freq:.6e}", f"{amp:.6f}", "2e-08", "4e-08", f"{tail_1:.6e}", f"{tail_2:.6e}",
        "2", "3", "3", "3", "-0.1", "1", "0.5", verdict,
    )


class TopFrequencyReaderTests(unittest.TestCase):
    """``diagnostics/top_frequency.py``: how the records are read."""

    @classmethod
    def setUpClass(cls):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "top_frequency", SIM_DIR / FINGERS / "diagnostics/top_frequency.py")
        cls.top = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.top)
        cls.scratch = SIM_DIR / FINGERS / "_build"
        cls.scratch.mkdir(exist_ok=True)
        cls.work = Path(tempfile.mkdtemp(prefix="test-top-frequency-", dir=cls.scratch))
        cls.addClassCleanup(shutil.rmtree, cls.work, ignore_errors=True)

    def write(self, name, rows, status="characterized"):
        path = self.work / f"{name}.md"
        path.write_text(record_text(rows, status))
        return self.top.parse_record(path)

    def test_a_record_is_read_by_its_columns(self):
        record = self.write("read", [point("typical", "res_typical", 25, 3.3, "64u", 1.5e9)])
        self.assertEqual((record["status"], record["started"], record["wall"]),
                         ("characterized", "2026-12-06T00:00:00+00:00", "1.00s"))
        self.assertEqual(len(record["points"]), 1)
        self.assertEqual(record["points"][0]["tail_current"], "64u")
        self.assertEqual(self.top.corner_of(record["points"][0]), ("tt", "typical", 25.0, 3.3))

    def test_an_unfinished_record_is_refused(self):
        path = self.work / "unfinished.md"
        path.write_text("<!-- INCOMPLETE: run aborted -->\n")
        with self.assertRaises(self.top.RecordError):
            self.top.parse_record(path)

    def test_the_top_is_the_fastest_point_that_oscillates_inside_the_ratings(self):
        rows = [
            point("ss", "res_ss", 125, 2.97, "512u", 1.3e9, tail_1=501e-6, tail_2=503e-6),
            point("ss", "res_ss", 125, 2.97, "1024u", 1.4e9, tail_1=371e-6, tail_2=372e-6),
            point("ss", "res_ss", 125, 2.97, "2048u", 1.5e9, verdict="FAIL - x1_xr1_ires max=1e-03 (got 1.1e-03)"),
            point("ss", "res_ss", 125, 2.97, "64u", -1.0, sustained=0),  # reads no frequency
        ]
        (top,) = self.top.top_frequency(self.write("top", rows))
        self.assertEqual(top["freq"], 1.4e9)  # 1.5 GHz is outside the ratings, 1.4 GHz is the top
        self.assertEqual(top["set"], 1024e-6)
        self.assertAlmostEqual(top["delivered"], 371.5e-6)  # the mean of the two stages
        self.assertFalse(top["at_top_of_sweep"])
        self.assertEqual(top["not_sustained"], ["64u"])
        self.assertEqual(top["outside_ratings"], ["2048u"])
        self.assertEqual(top["failed_checks"], ["x1_xr1_ires"])
        self.assertEqual(top["amp"], 1.5)

    def test_a_top_at_the_last_tail_current_is_flagged_as_still_rising(self):
        (top,) = self.top.top_frequency(self.write("rising", [
            point("ff", "res_ff", -40, 3.63, "1024u", 3.6e9),
            point("ff", "res_ff", -40, 3.63, "2048u", 3.7e9),
        ]))
        self.assertTrue(top["at_top_of_sweep"])
        self.assertEqual(top["freq"], 3.7e9)

    def test_the_corners_come_in_matrix_order(self):
        rows = [point("sf", "res_ss", 125, 3.63, "64u", 1e9), point("typical", "res_typical", -40, 2.97, "64u", 2e9)]
        tops = self.top.top_frequency(self.write("order", rows))
        self.assertEqual([(r["mos"], r["res"], r["temp"], r["supply"]) for r in tops],
                         [("tt", "typical", -40.0, 2.97), ("sf", "max", 125.0, 3.63)])

    def test_the_worst_corner_is_the_lowest_top_under_a_supply_restriction(self):
        rows = [
            point("typical", "res_typical", 25, 3.3, "1024u", 2.3e9),
            point("typical", "res_typical", 25, 2.97, "1024u", 2.2e9),
            point("ff", "res_ff", -40, 3.63, "1024u", 3.6e9),
        ]
        tops = self.top.top_frequency(self.write("worst", rows))
        self.assertEqual(self.top.worst(tops)["supply"], 2.97)
        self.assertEqual(self.top.worst(tops)["freq"], 2.2e9)
        self.assertEqual(self.top.worst(tops, 3.3)["freq"], 2.3e9)  # 3.3 V and above
        self.assertEqual(self.top.best(tops)["freq"], 3.6e9)
        self.assertEqual(self.top.pct(2.5794140625e9), "+0.00 %")
        self.assertEqual(self.top.pct(1.28970703125e9), "\u221250.00 %")  # a true minus sign

    def test_each_factor_s_cost_is_taken_one_at_a_time_from_the_typical_corner(self):
        base = {"tail_1": 500e-6, "tail_2": 500e-6}
        rows = [
            point("typical", "res_typical", 25, 3.3, "1024u", 2.0e9, **base),
            point("ss", "res_typical", 25, 3.3, "1024u", 1.5e9, **base),
            point("ff", "res_typical", 25, 3.3, "1024u", 2.4e9, **base),
            point("typical", "res_ss", 25, 3.3, "1024u", 1.9e9, **base),
            point("typical", "res_ff", 25, 3.3, "1024u", 2.1e9, **base),
            point("typical", "res_typical", 125, 3.3, "1024u", 1.7e9, **base),
            point("typical", "res_typical", -40, 3.3, "1024u", 2.3e9, **base),
        ]
        costs = {c["factor"]: c for c in self.top.one_factor_costs(self.top.top_frequency(self.write("costs", rows)))}
        self.assertEqual(sorted(costs), ["resistor value", "temperature", "transistor speed"])
        self.assertAlmostEqual(costs["transistor speed"]["cost_pct"], 25.0)
        self.assertAlmostEqual(costs["temperature"]["cost_pct"], 15.0)
        self.assertAlmostEqual(costs["resistor value"]["cost_pct"], 5.0)
        self.assertAlmostEqual(costs["temperature"]["gain_pct"], 15.0)
        self.assertEqual(costs["resistor value"]["lowest"]["res"], "max")

    def test_the_grids_hold_the_corners_the_record_holds_and_mark_the_rest_absent(self):
        tops = self.top.top_frequency(self.write("grid", [
            point("ff", "res_ff", -40, 3.3, "1024u", 3.3e9),
            point("ff", "res_ff", 25, 3.3, "1024u", 3.1e9),
        ]))
        grid = self.top.frequency_grid(tops, lambda r: self.top.ghz(r["freq"]))
        self.assertEqual(grid.splitlines()[0].count("|"), 7)  # six columns
        self.assertEqual([line.split(" | ")[0:3] for line in grid.splitlines()[2:]],
                         [["| ff", "min", "-40"], ["| ff", "min", "25"]])
        self.assertEqual(grid.splitlines()[2], "| ff | min | -40 | -- | 3.3000 | -- |")
        self.assertNotIn("| tt |", grid)

    def test_several_records_of_one_bench_are_read_as_one(self):
        # A matrix run as more than one batch job: every corner once, in the order given.
        first = self.write("first", [point("ff", "res_ff", -40, 3.63, "1024u", 3.6e9)])
        second = self.write("second", [point("ss", "res_ss", 125, 2.97, "1024u", 1.3e9)])
        merged = self.top.merge_records([first, second])
        self.assertEqual(merged["id"], "first, second")
        self.assertEqual([self.top.corner_of(p) for p in merged["points"]],
                         [("ff", "min", -40.0, 3.63), ("ss", "max", 125.0, 2.97)])
        self.assertEqual(merged["status"], "characterized")
        again = self.write("again", [point("ff", "res_ff", -40, 3.63, "1024u", 3.6e9)])
        with self.assertRaises(self.top.RecordError):
            self.top.merge_records([first, again])  # a point held by both records

    def test_the_time_step_movement_skips_points_missing_from_either_record(self):
        full = self.write("full", [point("ff", "res_ff", -40, 3.63, "1024u", 3.6596e9),
                                   point("ff", "res_ff", -40, 3.63, "64u", 2.25e9)])
        half = self.write("half", [point("ff", "res_ff", -40, 3.63, "1024u", 3.6597e9),
                                   point("ff", "res_ff", -40, 3.63, "64u", -1.0, sustained=0)])
        moved = self.top.step_movement(full, half)
        self.assertEqual(len(moved), 1)  # the point that oscillates in both records
        self.assertAlmostEqual(moved[0]["delta"], 1e5)
        self.assertAlmostEqual(moved[0]["delta_ppm"], 1e5 / 3.6596e9 * 1e6)

    def test_the_tables_state_a_corner_without_a_valid_point(self):
        (top,) = self.top.top_frequency(self.write("none", [
            point("ss", "res_ss", 125, 2.97, "64u", -1.0, sustained=0,
                  verdict="FAIL - x1_xm1_vds max=3.63 (got 3.7)")]))
        self.assertIsNone(top["freq"])
        table = self.top.corner_rows_table([top])
        self.assertIn("| ss | max | 125 | 2.97 | none | -- |", table)
        self.assertIn("outside the ratings at 64 uA", table)
        self.assertNotIn("64u uA", table)
        self.assertEqual(self.top.worst([top]), None)

    def test_the_corner_table_formats_note_currents_without_doubling_micro_unit(self):
        (top,) = self.top.top_frequency(self.write("note_units", [
            point("ss", "res_ss", 125, 2.97, "64u", -1.0, sustained=0),
            point("ss", "res_ss", 125, 2.97, "1024u", 1.4e9),
            point("ss", "res_ss", 125, 2.97, "2048u", 1.5e9,
                  verdict="FAIL - x1_xr1_ires max=1e-03 (got 1.1e-03)"),
        ]))
        table = self.top.corner_rows_table([top])
        self.assertIn("not sustained at 64 uA", table)
        self.assertIn("outside the ratings at 2048 uA", table)
        self.assertNotIn("u uA", table)


if __name__ == "__main__":
    unittest.main()
