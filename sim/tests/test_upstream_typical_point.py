#!/usr/bin/env python3
"""The bench that reproduces the upstream typical-corner point (issue #5):
what it sweeps, what its netlists say about the load code, and the two
pure functions of its simulator-gap diagnostic. No PDK and no ngspice is
required, except one integration test that runs two points of the real
bench and is skipped when either is missing.

    python3 -m unittest sim/tests/test_upstream_typical_point.py -v
"""

from __future__ import annotations

import importlib.util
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

import export_netlist as en  # noqa: E402
from harness import cli, corners, oscillator, runner  # noqa: E402

# Bench slugs resolve against the caller's directory: the tests name the directory.
BENCH = str(SIM_DIR / "upstream-typical-point")
DUT = REPO_ROOT / "design/netlist/vco_core_pfet_fingers.spice"
FRAGMENT = SIM_DIR / BENCH / "testbench/tb_vco_core_pfet_fingers.spice"
UPSTREAM_TB = REPO_ROOT / "upstream/xschem/vco_core_tb.sch"
DIAGNOSTIC = SIM_DIR / BENCH / "diagnostics/simulator_gap.py"


def diagnostic():
    spec = importlib.util.spec_from_file_location("simulator_gap", DIAGNOSTIC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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


class SweepTests(unittest.TestCase):
    """The sweep is the upstream author's, cut to the range the issue names."""

    @classmethod
    def setUpClass(cls):
        cls.tb = cli.load(BENCH)
        cls.axes = {axis.name: axis for axis in cls.tb.sweep}

    def test_tail_currents_are_the_upstream_octave_points_from_64_ua_to_its_last_point(self):
        tails = self.axes["tail_current"]
        self.assertEqual(tails.param_names, ("tail_current",))
        self.assertEqual(len(tails.values), 13)
        for k, value in enumerate(tails.values):
            with self.subTest(k=k):
                self.assertEqual(value.label, f"{64 * 2 ** (k / 3):.7g}u")
                exact = 64e-6 * 2 ** (k / 3)
                self.assertLess(abs(oscillator.parse_time(value.params[0][1], "tail", Path("t")) / exact - 1), 1e-6)
        self.assertEqual(tails.labels[0], "64u")
        self.assertEqual(tails.labels[-1], "1024u")  # about the 1 mA the issue names
        self.assertIn("101.5937u", tails.labels)  # the upstream's "about 0.1 mA"
        self.assertIn("812.7493u", tails.labels)  # and "about 0.8 mA"

    def test_the_upstream_steps_its_current_in_octaves_of_three_points(self):
        self.assertIn(".STEP OCT vco_tail_current 4u 1024u 3", UPSTREAM_TB.read_text())

    def test_each_load_code_is_applied_as_the_bits_the_export_computes(self):
        code = self.axes["load_code"]
        self.assertEqual(code.labels, ("0", "1"))
        for value in code.values:
            with self.subTest(code=value.label):
                bits = en.load_code_bits(int(value.label))
                self.assertEqual(
                    dict(value.params),
                    dict(zip(en.BIT_PARAMS, (str(bit) for bit in bits), strict=True)),
                )
        self.assertEqual(en.load_code_bits(0), (0, 0, 0, 0, 0))
        self.assertEqual(en.load_code_bits(1), (1, 0, 0, 0, 0))

    def test_the_grid_is_one_pvt_point_crossed_with_the_sweep(self):
        grid = cli._grid(self.tb, corners.resolve_corners(self.tb.corners))
        self.assertEqual(len(grid), 26)
        self.assertEqual({(point.corner.name, point.temp_c, point.vdd) for point in grid},
                         {("tt", 25.0, 3.3)})
        self.assertEqual(corners.CORNERS["tt"].sections, ("typical", "res_typical"))
        self.assertEqual(grid[0].corner_id, "tt_25c_3.30v_load_code-0_tail_current-64u")
        self.assertEqual(grid[-1].corner_id, "tt_25c_3.30v_load_code-1_tail_current-1024u")


class LoadCodeTests(unittest.TestCase):
    """Which load code is the upstream plot's fastest curve, and whether
    code 0 turns every finger on, read from the schematic and its export."""

    def test_the_upstream_sweep_started_at_code_1_so_that_is_its_fastest_curve(self):
        self.assertIn(".STEP vco_load_pfet_code 1 31 1", UPSTREAM_TB.read_text())
        sch = UPSTREAM_TB.read_text()
        # bit k of the code drives the fingers of weight 2^k: the more bits
        # set, the more fingers off, the more resistance in series with the
        # loop load. The lowest code stepped has the fewest fingers off.
        self.assertIn(".param vco_load_pfet_bit_0='vco_load_pfet_code % 2'", sch)
        for k in range(1, 5):
            self.assertIn(f".param vco_load_pfet_bit_{k}='int(vco_load_pfet_code / {2 ** k}) % 2'", sch)

    def test_a_bit_holds_its_fingers_on_at_0_and_off_at_1(self):
        dut = DUT.read_text()
        drives = re.findall(r"^(E\d) (\S+) VSS VDD VSS 'vco_load_pfet_bit_(\d)'$", dut, re.MULTILINE)
        self.assertEqual(len(drives), 5)
        gates = {gate: (name, int(bit)) for name, gate, bit in drives}
        fingers = re.findall(r"^(XM\d+) \S+ (\S+) VDD VDD pfet_03v3 L='vco_load_pfet_l' "
                             r"W='vco_load_pfet_w \* \(vco_load_pfet_scale_base\*\*(\d)\)'", dut, re.MULTILINE)
        self.assertEqual(len(fingers), 10)
        for name, gate, exponent in fingers:
            with self.subTest(device=name):
                # gate = bit x (VDD - VSS) on a source at VDD: Vsg = VDD x (1 - bit)
                self.assertIn(gate, gates)
                self.assertEqual(gates[gate][1], int(exponent))  # weight 2^k hangs on bit k
        self.assertEqual(sorted(int(e) for _, _, e in fingers), [0, 0, 1, 1, 2, 2, 3, 3, 4, 4])
        self.assertEqual(len({gate for _, gate, _ in drives}), 5)

    def test_the_kick_and_the_resistors_sit_on_the_upstream_s_nodes(self):
        """The upstream's I2 is between its two top-level loop wires, net1 and
        net2 -- stage 2's outputs -- not inside a stage. The export renamed
        them stage2_out_n and stage2_out_p; the fragment's kick must follow."""
        raw = (REPO_ROOT / "design/tests/data/vco_core_tb.raw.spice").read_text()
        self.assertRegex(raw, r"(?m)^x2 0 VDD net1 net2 \S+ \S+ ")  # x2: out_n = net1, out_p = net2
        self.assertRegex(raw, r"(?m)^x1 0 VDD net4 net3 net1 net2 ")  # x1: out_n = net4, out_p = net3
        self.assertIn("I2 net1 net2 PULSE(0 5u 1n 20p 20p 80p 0 1)", raw)
        for resistor, node in (("R1", "net3"), ("R2", "net4"), ("R3", "net2"), ("R4", "net1")):
            self.assertIn(f"{resistor} {node} 0 1G", raw)
        fragment = FRAGMENT.read_text()
        self.assertIn("I2 xvco.stage2_out_n xvco.stage2_out_p PULSE(0 5u 1n 20p 20p 80p 0 1)", fragment)
        self.assertEqual(re.findall(r"(?m)^(R[1-4]) (\S+) 0 1G$", fragment), [
            ("R1", "xvco.stage1_out_p"), ("R2", "xvco.stage1_out_n"),
            ("R3", "xvco.stage2_out_p"), ("R4", "xvco.stage2_out_n")])
        self.assertIn("V1 VDD 0 3.3", raw)
        self.assertIn("vdd vdd 0 dc 'vdd_val'", fragment)

    def test_every_device_of_the_ring_and_the_bias_mirrors_is_checked_for_stress(self):
        """DR-008: every simulation checks every node. The stress block names
        the same device table file as the device-stress bench, so the two
        benches cannot drift."""
        stress_bench = json.loads((SIM_DIR / "device-stress-pfet-fingers/testbench/tb.json").read_text())
        manifest = json.loads((SIM_DIR / BENCH / "testbench/tb.json").read_text())
        self.assertEqual(manifest["stress"], stress_bench["stress"])
        tb = cli.load(BENCH)
        self.assertEqual(tb.evidence.as_dict()["stress_device_count"], 46)
        # 18 nfet_03v3 and 20 pfet_03v3 in the ring, plus the two bias mirrors
        self.assertEqual(sum(1 for name in tb.measure if name.endswith("_vds")), 38)
        self.assertTrue(all(spec for spec in tb.checks.values()))  # ratings are executable limits
        self.assertEqual(oscillator.parse_tran(tb.analyses[0], Path("t")).tstart, 0)  # start-up kept

    def test_the_fragment_passes_every_bit_and_names_its_own_tail_current(self):
        fragment = FRAGMENT.read_text()
        instance = re.search(r"^XVCO (\S+ )+vco_core_ring_pfet_fingers(.*)$", fragment, re.MULTILINE)
        self.assertEqual(instance.group(2).split(),
                         [f"vco_load_pfet_bit_{k}={{vco_load_pfet_bit_{k}}}" for k in range(5)])
        # The shared bias block takes the swept tail_current, not the DUT's own name.
        self.assertIn("XB tail_bias takeoff_tail_bias vco_bias_mirrors ibias={tail_current}\n",
                      fragment)
        self.assertNotRegex(fragment, r"(?m)^\.param vco_tail_current")


class MeasurementTests(unittest.TestCase):
    def test_the_window_is_the_upstream_s_extended_to_hold_fifty_cycles(self):
        tb = cli.load(BENCH)
        manifest = json.loads((SIM_DIR / BENCH / "testbench" / "tb.json").read_text())
        osc = oscillator.parse_oscillator(
            {"analyses": tb.analyses[:1], "oscillator": manifest["oscillator"]}, Path("tb.json"))
        self.assertEqual(osc.cycles, 50)
        self.assertAlmostEqual(osc.t_start, 20e-9)  # the upstream's TD=20n
        self.assertAlmostEqual(osc.t_stop, 60e-9)
        self.assertAlmostEqual(osc.tran.tstop, 60e-9)
        self.assertAlmostEqual(osc.tran.tmax, 4.166666666e-12)
        self.assertLessEqual(osc.tran.tmax, 1 / (80 * 3e9))  # 80 steps per cycle at 3 GHz
        self.assertEqual(tb.measure["loop_tail_1_current"], "h_win_loop_tail_1_current")
        self.assertIn("meas tran h_win_loop_tail_1_current avg @m.xvco.x1.xm5.m0[id] from=20n to=60n",
                      tb.analyses)
        self.assertIn("savecurrents", tb.options)  # without it @dev[id] is not a waveform
        self.assertTrue(tb.evidence.is_characterization)

    def test_the_dut_is_the_schematic_as_drawn_not_the_layout_variant(self):
        tb = cli.load(BENCH)
        self.assertEqual([path.name for path in tb.dut],
                         ["vco_core_pfet_fingers.spice", "vco_bias_mirrors.spice"])
        self.assertEqual(tb.netlist_provenance, "schematic")


@REQUIRES_TOOLS
class OscillationIntegrationTests(unittest.TestCase):
    """Two points of the real bench through the real harness, at the two tail
    currents the issue names, run without recording."""

    def test_the_ring_oscillates_at_the_two_currents_the_issue_names(self):
        tb = cli.load(BENCH)
        axes = {axis.name: axis for axis in tb.sweep}
        code = next(value for value in axes["load_code"].values if value.label == "1")
        tails = [value for value in axes["tail_current"].values
                 if value.label in ("101.5937u", "812.7493u")]
        pvt = corners.build_grid(corners.resolve_corners(["tt"]), [25.0], [3.3])
        from harness.pdk import find_pdk
        with tempfile.TemporaryDirectory() as work:
            results = runner.run_grid(tb, find_pdk(SIM_DIR), corners.expand_sweep(pvt, [(code,), tails]),
                                      Path(work), jobs=2, num_threads=1)
        self.assertEqual([r.status for r in results], ["ok", "ok"], [r.message for r in results])
        low, high = (r.measurements for r in results)
        for measurements, set_current in ((low, 101.5937e-6), (high, 812.7493e-6)):
            self.assertTrue(1.0e9 < measurements["clk_freq"] < 4.0e9, measurements)
            self.assertGreater(measurements["clk_vdiff_amp"], 0.2, measurements)
            self.assertLess(abs(measurements["loop_tail_1_current"] / set_current - 1), 0.35)
        self.assertLess(abs(low["loop_tail_1_current"] / 101.5937e-6 - 1), 0.05)  # not yet in compression
        self.assertLess(high["loop_tail_1_current"], 812.7493e-6 * 0.9)  # the tail device has run out of headroom
        self.assertGreater(high["clk_freq"], low["clk_freq"])


class DiagnosticTests(unittest.TestCase):
    def test_single_finger_variant_rewrites_exactly_the_ten_fingers(self):
        gap = diagnostic()
        text = DUT.read_text()
        variant = gap.single_finger_variant(text)
        before = text.splitlines()
        after = variant.splitlines()
        changed = [(b, a) for b, a in zip(before, after, strict=True) if a != b]
        self.assertEqual(len(changed), 10)
        self.assertEqual(len(before), len(after))
        for was, now in changed:
            self.assertRegex(now, r"^(XM\d+ \S+ \S+ VDD VDD) pfet_03v3 L='vco_load_pfet_l' "
                                    r"W='vco_load_pfet_w \* \(vco_load_pfet_scale_base\*\*(\d)\)' nf=1 "
                                    r"ad='int\(\(2\*\*\2\+1\)/2\) \* W/2\*\*\2 \* 0\.18u'")
            self.assertIn("nf='int(vco_load_pfet_scale_base**", was)
        with self.assertRaisesRegex(ValueError, "found 9"):
            gap.single_finger_variant(text.replace("XM18 ", "XM18x ", 1))
        self.assertIn("vco_tail_current=128u", variant)  # nothing else was touched

    def test_xyce_deck_replaces_the_steps_and_the_tran_and_opens_with_a_title(self):
        gap = diagnostic()
        deck = gap.xyce_deck("1p 50n 0 1p", ("101.5937u", "812.7493u"), (1,), Path("/pdk"),
                             temp_c=25, crossings=True)
        lines = deck.splitlines()
        self.assertTrue(lines[0].startswith("* "))  # Xyce reads the first line as a title
        self.assertIn(".STEP vco_tail_current LIST 101.5937u 812.7493u", lines)
        self.assertIn(".STEP vco_load_pfet_code LIST 1", lines)
        self.assertIn(".TRAN 1p 50n 0 1p", lines)
        self.assertIn(".options temp=25", lines)
        self.assertIn(".MEASURE TRAN tc_RISE_51 WHEN V(clk_0, clk_2)=0 RISE=51 TD=20n", lines)
        self.assertIn(".include /pdk/gf180mcuD/libs.tech/xyce/design.xyce", lines)
        self.assertLess(lines.index(".options temp=25"), lines.index(".end"))
        plain = gap.xyce_deck("100p 50n", ("64u",), (1, 2), Path("/pdk"))
        self.assertNotIn(".options temp=25", plain)
        self.assertNotIn(".MEASURE TRAN tc_", plain)
        self.assertNotRegex(plain, r"(?m)^\.STEP OCT")  # only the commented one remains

    def test_startup_probes_extend_a_composed_deck_and_keep_its_own_measurements(self):
        gap = diagnostic()
        differencing = "  let h_clk_diff = v(clk_0) - v(clk_2)\n"
        deck = ("x\n.control\n  tran 4.166666666p 100n 0 4.166666666p\n" + differencing
                + "  meas tran h_clk_span\n  print m_clk_freq\n.endc\n")
        probed = gap.startup_probes(deck)
        lines = probed.splitlines()
        first = lines.index("  let h_clk_diff = v(clk_0) - v(clk_2)") + 1
        self.assertEqual(lines[first], "  meas tran p_amp0_hi max h_clk_diff from=0n to=10n")
        self.assertIn("  meas tran p_amp9_lo min h_clk_diff from=90n to=100n", lines[first:first + 30])
        self.assertIn("  meas tran p_span10 trig h_clk_diff val=0 rise=1 td=10n "
                      "targ h_clk_diff val=0 rise=51 td=10n", lines[first:first + 40])
        self.assertIn("  meas tran p_span20 trig h_clk_diff val=0 rise=1 td=20n "
                      "targ h_clk_diff val=0 rise=51 td=20n", lines[first:first + 40])
        self.assertNotIn("  let m_freq50 = 50/p_span50", probed)
        # the harness's own lines follow the probes, and the block still closes
        self.assertLess(lines.index("  let m_amp9 = (p_amp9_hi - p_amp9_lo)/2"), lines.index("  meas tran h_clk_span"))
        self.assertEqual(lines[-3:], ["  meas tran h_clk_span", "  print m_clk_freq", ".endc"])
        # the windows follow the deck's own run length
        short = gap.startup_probes(deck.replace("tran 4.166666666p 100n 0", "tran 4.166666666p 60n 0"))
        self.assertIn("  meas tran p_amp5_lo min h_clk_diff from=50n to=60n", short.splitlines())
        self.assertNotIn("p_amp6", short)
        with self.assertRaisesRegex(ValueError, "not a composed deck of this bench"):
            gap.startup_probes(".control\ntran 4.166666666p 100n 0 4.166666666p\n.endc\n")


if __name__ == "__main__":
    unittest.main()
