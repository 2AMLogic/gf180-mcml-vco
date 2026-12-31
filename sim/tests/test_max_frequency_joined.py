#!/usr/bin/env python3
"""The bench that runs the upstream layout with its eight open loop nodes
joined, as extracted with parasitics, over the corners of the maximum-frequency
benches (issue #43): what the joined DUT is, what the bench sweeps, what its
fragment contains, how it differs from the schematic bench it is read against
and from the as-drawn bench it repeats, and the reader that tabulates schematic
against joined. No PDK and no ngspice is required, except the integration
tests, which are skipped when either is missing.

    python3 -m unittest sim/tests/test_max_frequency_joined.py -v
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
import sys
import tempfile
import types
import unittest
from collections import defaultdict
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SIM_DIR.parent
sys.path.insert(0, str(SIM_DIR))
sys.path.insert(0, str(REPO_ROOT / "design"))
sys.path.insert(0, str(REPO_ROOT / "layout"))

import export_netlist as en  # noqa: E402
import extract_upstream  # noqa: E402
from _fixtures import REQUIRES_TOOLS, cards, fake_pdk  # noqa: E402
from harness import cli, corners, oscillator, runner, stress  # noqa: E402

JOINED = str(SIM_DIR / "max-frequency-joined")
EXTRACTED = str(SIM_DIR / "max-frequency-extracted")
SUPPLY = str(SIM_DIR / "max-frequency-supply-load")
LAYOUT = REPO_ROOT / "layout/joined-loop-nodes"
DUT = LAYOUT / "tt_um_mcml_vco.extracted.spice"
AS_DRAWN = REPO_ROOT / "layout/upstream-extraction/tt_um_mcml_vco.extracted.spice"
FRAGMENT = Path(JOINED) / "testbench/tb_max_frequency_joined.spice"
SCHEMATIC_FRAGMENT = Path(SUPPLY) / "testbench/tb_max_frequency_supply_load.spice"
AS_DRAWN_FRAGMENT = Path(EXTRACTED) / "testbench/tb_max_frequency_extracted.spice"
DIAGNOSTICS = SIM_DIR / "max-frequency-joined/diagnostics"

#: The tile's pins the circuit lives on: its boundary, and its four loop nodes.
CIRCUIT_PINS = ("GND", "VDD", "clk_0_n", "clk_0_p", "clk_1_n", "clk_1_p",
                "takeoff_tail_bias", "tail_bias")
LOOP_NODES = ("out_n", "out_n_1", "out_p", "out_p_1")
UNUSED = ("ua_7_", "ua_6_", *(f"uio_in_{k}_" for k in range(7, -1, -1)),
          *(f"ui_in_{k}_" for k in range(7, -1, -1)), "rst_n", "clk", "ena")
#: What the schematic puts on each output node of a stage, and the joined DUT's
#: devices that take each role: the forward pair's drain, the cross-coupled
#: device's drain, the opposite cross-coupled device's gate, the loop load, the
#: take-off pair's gate and the next stage's gates (net, terminal role).
STAGE_NODES = {
    "out_n": {("XM17", 0), ("XM18", 2), ("XM24", 0), ("XM23", 1), ("XM57", 1), ("XM1", 1), ("XM35", 1), ("XM36", 1)},
    "out_p": {("XM15", 0), ("XM16", 2), ("XM23", 2), ("XM24", 1), ("XM59", 1), ("XM2", 1), ("XM37", 1), ("XM38", 1)},
    "out_n_1": {("XM35", 0), ("XM36", 2), ("XM43", 2), ("XM44", 1), ("XM63", 1), ("XM50", 1), ("XM15", 1), ("XM16", 1)},
    "out_p_1": {("XM37", 0), ("XM38", 2), ("XM44", 0), ("XM43", 1), ("XM61", 1), ("XM49", 1), ("XM17", 1), ("XM18", 1)},
}


def load_diagnostics():
    sys.path.insert(0, str(DIAGNOSTICS))
    import schematic_against_joined

    return schematic_against_joined


def load_costs():
    sys.path.insert(0, str(DIAGNOSTICS))
    import what_the_layout_costs

    return what_the_layout_costs


def tf_ghz(hertz: float) -> str:
    import top_frequency as tf

    return tf.ghz(hertz)


def devices_on_nets(dut: str) -> dict[str, set[tuple[str, int]]]:
    """``{net: {(device, terminal index)}}`` of an extracted DUT: every
    device's terminals, each leg resistor's terminal taken to its net."""
    terminal_net: dict[str, str] = {}
    devices = []
    for card in extract_upstream.read_cards(dut):
        if card.tokens[0].startswith("R") and re.fullmatch(r".+__t\d+", card.tokens[1]):
            terminal_net[card.tokens[1]] = card.tokens[2]
        elif card.tokens[0].startswith("XM"):
            model = next(i for i, t in enumerate(card.tokens) if t in extract_upstream.DEVICE_MODELS)
            devices.append((card.tokens[0], card.tokens[1:model]))
    nets: dict[str, set[tuple[str, int]]] = defaultdict(set)
    for name, terminals in devices:
        for index, terminal in enumerate(terminals):
            nets[terminal_net.get(terminal, terminal)].add((name, index))
    return nets


class DutTests(unittest.TestCase):
    """The joined DUT: the ring of the schematic, on the tile's pins."""

    @classmethod
    def setUpClass(cls):
        cls.text = DUT.read_text()
        cls.joined = devices_on_nets(cls.text)
        cls.as_drawn = devices_on_nets(AS_DRAWN.read_text())
        cls.names = json.loads((LAYOUT / "tt_um_mcml_vco.extracted.names.json").read_text())

    def test_every_loop_node_carries_what_the_schematic_puts_on_a_stage_s_output_node(self):
        for net, devices in STAGE_NODES.items():
            with self.subTest(net=net):
                self.assertEqual(self.joined[net], devices)

    def test_as_drawn_the_same_labels_held_a_load_and_a_gate_and_nothing_else(self):
        for net in ("out_n", "out_p", "out_n_2", "out_p_2"):
            with self.subTest(net=net):
                self.assertEqual(len(self.as_drawn[net]), 2)
        for net in ("out_n", "out_p"):
            self.assertEqual(len(self.as_drawn[net]), 2)
            self.assertEqual(len(self.joined[net]), 8)

    def test_the_tied_off_halves_islands_are_on_ground_once_joined(self):
        ground = self.joined["GND"]
        for device in ("XM25", "XM26", "XM45", "XM46", "XM58", "XM60", "XM62", "XM64"):
            self.assertIn(device, {name for name, _ in ground}, device)
        self.assertFalse(set(LOOP_NODES) & {"out_n_2", "out_n_3", "out_p_2", "out_p_3"})
        self.assertNotIn("out_n_2", self.names["nets"].values())

    def test_the_pins_are_the_tile_s_with_the_four_loop_nodes_among_them(self):
        header = next(c for c in extract_upstream.read_cards(self.text) if c.tokens[0] == ".SUBCKT")
        pins = list(header.tokens[2:])
        self.assertEqual(len(pins), 33)
        self.assertEqual(self.names["pin_order"], pins)
        self.assertEqual(pins[:12], ["GND", "VDD", "clk_0_n", "clk_0_p", "clk_1_n", "clk_1_p",
                                     "out_n", "out_n_1", "out_p", "out_p_1", "takeoff_tail_bias", "tail_bias"])
        self.assertEqual(pins[12:], list(UNUSED))

    def test_the_dut_declares_no_parameter_and_no_directive_the_harness_owns(self):
        directives = {line.split()[0].lower() for line in self.text.splitlines()
                      if line.startswith(".") and not line.startswith(".*")}
        self.assertEqual(directives, {".global", ".subckt", ".ends"})
        self.assertEqual(sum(1 for line in self.text.splitlines() if line.startswith("XM")), 68)
        self.assertEqual(sum(1 for line in self.text.splitlines() if line.startswith("R")), 277 + 1)
        self.assertEqual(sum(1 for line in self.text.splitlines() if line.startswith("C")), 37 + 17)
        self.assertIn(f"* {extract_upstream.TOP}, extracted from layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds",
                      self.text)

    def test_what_joining_removed_is_the_eight_island_capacitors_and_their_coupling(self):
        as_drawn = AS_DRAWN.read_text()
        count = lambda text, prefix: sum(1 for line in text.splitlines() if line.startswith(prefix))  # noqa: E731
        self.assertEqual(count(as_drawn, "C") - count(self.text, "C"), (45 - 37) + (30 - 17))
        self.assertEqual(count(as_drawn, "R"), count(self.text, "R"))
        self.assertEqual(count(as_drawn, "XM"), count(self.text, "XM"))


class ManifestTests(unittest.TestCase):
    """The joined bench against the schematic bench it is read with and the
    as-drawn bench it repeats."""

    @classmethod
    def setUpClass(cls):
        cls.joined = cli.load(JOINED)
        cls.schematic = cli.load(SUPPLY)
        cls.as_drawn = cli.load(EXTRACTED)
        cls.manifests = {
            str(bench): json.loads((Path(bench) / "testbench/tb.json").read_text())
            for bench in (JOINED, SUPPLY, EXTRACTED)
        }

    def osc(self, bench):
        tb = {JOINED: self.joined, SUPPLY: self.schematic, EXTRACTED: self.as_drawn}[bench]
        return oscillator.parse_oscillator(
            {"analyses": tb.analyses[:1], "oscillator": self.manifests[bench]["oscillator"]},
            Path("tb.json"),
        )

    def test_the_sweep_the_corners_and_the_measurement_are_the_schematic_bench_s(self):
        joined, schematic = self.joined, self.schematic
        self.assertEqual(joined.sweep, schematic.sweep)
        self.assertEqual(joined.corners, schematic.corners)
        self.assertEqual(joined.temperatures_c, schematic.temperatures_c)
        self.assertEqual((joined.nominal_supply_v, joined.supply_tolerance),
                         (schematic.nominal_supply_v, schematic.supply_tolerance))
        self.assertEqual(self.manifests[JOINED]["analyses"], self.manifests[SUPPLY]["analyses"])
        here, there = self.osc(JOINED), self.osc(SUPPLY)
        for attribute in ("t_start", "t_stop", "cycles", "sustained_floor", "pad_period"):
            self.assertEqual(getattr(here, attribute), getattr(there, attribute), attribute)
        self.assertEqual(joined.options, ("savecurrents",))
        self.assertEqual(len(joined.checks), 52 * 5 + 16 * 3)
        grid = cli._grid(joined, corners.resolve_corners(joined.corners))
        self.assertEqual(len(grid), 135 * 15)
        self.assertEqual([p.corner_id for p in grid],
                         [p.corner_id for p in cli._grid(schematic, corners.resolve_corners(schematic.corners))])

    def test_the_bench_is_the_as_drawn_bench_s_sweep_and_measurement_on_another_dut(self):
        here, there = self.manifests[JOINED], self.manifests[EXTRACTED]
        for key in ("sweep", "corners", "analyses", "measure", "oscillator", "options", "temperatures_c",
                    "nominal_supply_v", "supply_tolerance"):
            self.assertEqual(here[key], there[key], key)
        self.assertEqual(here["evidence"]["record_kind"], there["evidence"]["record_kind"])
        self.assertEqual(self.joined.dut_paths[0].resolve(), DUT.resolve())
        self.assertEqual(self.as_drawn.dut_paths[0].resolve(), AS_DRAWN.resolve())

    def test_the_output_is_stage_1_s_take_off_pair_of_the_layout(self):
        osc = self.osc(JOINED)
        self.assertEqual([(o.name, o.diff_p, o.diff_n) for o in osc.outputs],
                         [("clk", "clk_0_p", "clk_0_n")])
        self.assertIn("let h_clk_sig = v(clk_0_p) - v(clk_0_n)", self.joined.analyses)

    def test_the_delivered_tail_is_the_sum_of_the_four_fingers_of_each_stage_s_tail(self):
        osc = self.osc(JOINED)
        window = {entry.name: entry.operation for entry in osc.window}
        self.assertEqual(len(window), 8)
        for stage, first in ((1, 7), (2, 27)):
            fingers = [f"loop_tail_{stage}_finger_{k}" for k in range(1, 5)]
            for k, name in enumerate(fingers):
                self.assertEqual(window[name], f"avg @m.xdut.xm{first + k}.m0[id]")
                self.assertIn(f"meas tran h_win_{name} avg @m.xdut.xm{first + k}.m0[id] from=20n to=48n",
                              self.joined.analyses)
            self.assertEqual(self.joined.measure[f"loop_tail_{stage}_current"],
                             " + ".join(f"h_win_{name}" for name in fingers))

    def test_only_the_ratings_fail_a_point_and_the_record_is_a_characterization(self):
        self.assertTrue(all(
            name.endswith(("_vds", "_vgs", "_vgd", "_vdb", "_vdb_fwd", "_vres", "_vsub", "_ires"))
            for name in self.joined.checks
        ), sorted(self.joined.checks)[:4])
        self.assertNotIn("clk_freq", self.joined.checks)
        self.assertNotIn("clk_sustained", self.joined.checks)
        self.assertTrue(self.joined.evidence.is_characterization)

    def test_the_dut_is_the_joined_tile_and_the_provenance_says_so(self):
        self.assertEqual([p.resolve() for p in self.joined.dut_paths], [DUT.resolve()])
        self.assertTrue(self.joined.netlist_provenance.startswith("extracted"))
        self.assertIn("layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds", self.joined.netlist_provenance)
        self.assertIn("layout/join_loop_nodes.py", self.joined.netlist_provenance)
        self.assertEqual(self.schematic.netlist_provenance, "schematic")

    def test_every_device_of_the_joined_tile_is_checked_for_stress(self):
        spec = stress.parse_stress(self.manifests[JOINED], Path("tb.json"))
        devices = self.manifests[JOINED]["stress"]["devices"]
        self.assertEqual(devices, extract_upstream.stress_devices(DUT.read_text()))
        self.assertEqual(len(spec.devices), 68)
        mosfets = sum(1 for d in spec.devices if d.model == "nfet_03v3")
        resistors = sum(1 for d in spec.devices if d.model == "ppolyf_u_1k")
        self.assertEqual((mosfets, resistors), (52, 16))
        self.assertEqual(sum(1 for name in self.joined.measure if name.endswith("_vds")), mosfets)
        self.assertEqual(sum(1 for name in self.joined.measure if name.endswith("_ires")), resistors)
        self.assertEqual(self.joined.evidence.as_dict()["stress_device_count"], 68)
        # the as-drawn bench's block is the same devices on the islands' old nets
        as_drawn = {d["name"]: d for d in self.manifests[EXTRACTED]["stress"]["devices"]}
        for device in devices:
            self.assertEqual(device["model"], as_drawn[device["name"]]["model"])
        self.assertEqual([d["name"] for d in devices], list(as_drawn))


class FragmentTests(unittest.TestCase):
    """The fragment: the schematic bench's on the joined tile's pins."""

    @classmethod
    def setUpClass(cls):
        cls.text = FRAGMENT.read_text()
        cls.schematic = SCHEMATIC_FRAGMENT.read_text()
        cls.as_drawn = AS_DRAWN_FRAGMENT.read_text()

    def test_the_bias_sources_push_twice_the_schematic_bench_s_current(self):
        self.assertIn("I0 0 tail_bias '2 * tail_current'", self.text)
        self.assertIn("I1 0 takeoff_tail_bias '2 * tail_current * vco_takeoff_ratio * vco_takeoff_tail_adjust'", self.text)
        for card in cards(self.as_drawn, "I[01]"):
            self.assertIn(card, self.text)
        self.assertIn("XB tail_bias takeoff_tail_bias vco_bias_mirrors ibias={tail_current}", self.schematic)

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

    def test_the_kick_is_the_schematic_bench_s_pulse_across_stage_2_s_loop_nodes(self):
        pulse = re.search(r"PULSE\([^)]*\)", cards(self.schematic, "I2")[0]).group(0)
        self.assertIn(f"I2 out_n_1 out_p_1 {pulse}", self.text)
        self.assertIn(f"I2 xvco.stage2_out_n xvco.stage2_out_p {pulse}", self.schematic)
        # the as-drawn tile had no pin for stage 2's loop nodes: the kick landed on gates
        self.assertIn(f"I2 out_n_2 out_p_2 {pulse}", self.as_drawn)
        nets = devices_on_nets(DUT.read_text())
        for node, role in (("out_n_1", ("XM50", 1)), ("out_p_1", ("XM49", 1))):
            self.assertIn(role, nets[node])

    def test_the_four_one_gigohm_resistors_are_the_schematic_bench_s_on_the_loop_nodes(self):
        self.assertEqual(cards(self.text, "R[1-4]"), ["R1 out_p 0 1G", "R2 out_n 0 1G", "R3 out_p_1 0 1G", "R4 out_n_1 0 1G"])
        self.assertEqual(len(cards(self.schematic, "R[1-4]")), 4)
        self.assertEqual(cards(self.as_drawn, "R[1-4]"), [])

    def test_the_tile_is_instantiated_on_its_own_pin_order_with_the_unused_pins_at_ground(self):
        card = cards(self.text, "XDUT")[0].split()
        pins = json.loads((LAYOUT / "tt_um_mcml_vco.extracted.names.json").read_text())["pin_order"]
        self.assertEqual(card[0], "XDUT")
        self.assertEqual(card[-1], "tt_um_mcml_vco")
        self.assertEqual(len(card) - 2, 33)
        wired = dict(zip(pins, card[1:-1], strict=True))
        self.assertEqual(wired["GND"], "0")
        self.assertEqual(wired["VDD"], "vdd")
        for name, node in (("tail_bias", "tail_bias"), ("takeoff_tail_bias", "takeoff_tail_bias"),
                           ("clk_0_n", "clk_0_n"), ("clk_0_p", "clk_0_p"),
                           ("clk_1_n", "clk_1_n"), ("clk_1_p", "clk_1_p")):
            self.assertEqual(wired[name], node)
        for node in LOOP_NODES:
            self.assertEqual(wired[node], node)  # wired: the kick and the 1 G resistors are on them
        for unused in UNUSED:
            self.assertEqual(wired[unused], "0")
        self.assertEqual(len(UNUSED), 21)

    def test_what_the_schematic_bench_has_that_this_one_leaves_out(self):
        for element in ("XM1", "XM2", "XB ", "R1 xvco.", "XVCO", "vco_tail_current"):
            self.assertNotIn(element, self.text)
        self.assertEqual(cards(self.text, "vdd"), ["vdd vdd 0 dc 'vdd_val'"])
        self.assertEqual(cards(self.text, "X[A-Z]*\\S+"), cards(self.text, "XDUT"))


class DeckTests(unittest.TestCase):
    def test_a_composed_deck_includes_the_joined_dut_and_measures_the_layout_s_nodes(self):
        tb = cli.load(JOINED)
        from harness.pdk import PdkConfigError, PdkNotFound, find_pdk

        try:
            pdk = find_pdk(SIM_DIR)
        except (PdkNotFound, PdkConfigError):
            self.skipTest("the PDK is not installed")
        point = cli._grid(tb, corners.resolve_corners(["tt"]))[0]
        deck = runner.compose_deck(tb, pdk, point, num_threads=1)
        for line in (
            f'.include "{DUT.resolve()}"',
            "let h_clk_sig = v(clk_0_p) - v(clk_0_n)",
            "meas tran h_win_loop_tail_1_finger_1 avg @m.xdut.xm7.m0[id] from=20n to=48n",
            "let m_loop_tail_1_current = h_win_loop_tail_1_finger_1 + h_win_loop_tail_1_finger_2"
            " + h_win_loop_tail_1_finger_3 + h_win_loop_tail_1_finger_4",
            # The cross-coupled device of stage 1: its gate on the out_n node, its
            # other terminal on the out_p node -- both of them loop nodes now.
            "let m_xm23_vgs = vecmax(abs(v(xdut.out_n__t1) - v(xdut.out_p__t1)))",
            # The loop load of stage 1: between the supply and the out_n node.
            "let m_xm57_vres = vecmax(abs(v(xdut.VDD__t1) - v(xdut.out_n__t0)))",
            "let m_xm53_ires = vecmax(abs(@r.xdut.xm53.rt1[i]))",
            ".options savecurrents",
            ".param tail_current=64u",
        ):
            self.assertTrue(line in deck, line)


class ReaderTests(unittest.TestCase):
    """schematic_against_joined.py on hand-built records."""

    def setUp(self):
        self.mod = load_diagnostics()

    def point(self, **overrides):
        point = {
            "corner-id": "tt_25c_3.30v_tail_current-1024u", "mos": "typical", "resistor": "res_typical",
            "temp (C)": "25", "supply (V)": "3.30", "tail_current": "1024u",
            "loop_tail_1_current": "0", "loop_tail_2_current": "0",
            "clk_sustained": "1", "clk_freq": "2.671e9", "clk_vdiff_amp": "0.9",
            "max \\|Vds\\| (V)": "3.3", "verdict": "PASS",
        }
        point.update(overrides)
        return point

    def test_the_change_is_read_at_a_corner_that_oscillates_on_both_netlists_and_is_blank_otherwise(self):
        row = {"corner": ("tt", "typical", 25.0, 3.3), "points": [],
               "schematic": {"freq": 3.6068e9}, "joined": {"freq": 3.4e9}}
        self.assertAlmostEqual(self.mod.change(row), -206.8)
        row["joined"]["freq"] = None
        self.assertIsNone(self.mod.change(row))
        row["joined"] = None
        self.assertIsNone(self.mod.change(row))

    def test_a_corner_note_separates_a_silent_corner_from_a_loud_one_outside_the_ratings(self):
        silent = [self.point(clk_sustained="0", clk_freq="-1", clk_vdiff_amp="1e-14")]
        self.assertEqual(self.mod.corner_note(silent), "not sustained at 1024u")
        loud = [self.point(verdict="FAIL - xm57_vres max=3.63 (got 3.7)"), self.point(clk_sustained="0", clk_freq="-1")]
        self.assertEqual(self.mod.corner_note(loud), "not sustained at 1024u; 1 point(s) outside the ratings on xm57 (vres)")
        self.assertEqual(self.mod.corner_note([self.point()]), "")
        self.assertEqual(self.mod.corner_note([]), "not in the joined record")

    def test_a_named_record_that_did_not_finish_is_refused(self):
        with self.assertRaises(Exception):
            self.mod.finished_records(JOINED, ["not-a-record"])

    def test_the_schematic_records_read_are_the_four_sweep_records(self):
        record = self.mod.finished_records(SUPPLY, list(self.mod.SCHEMATIC_RECORDS))
        self.assertEqual(len(record["points"]), 2025)
        self.assertEqual(len(self.mod.points_by_corner(record)), 135)
        self.assertEqual(self.mod.summary(record)["sustained"], 1909)

    def test_a_row_with_a_joined_top_prints_the_change_in_mhz_and_percent(self):
        joined = {"freq": 2.7e9, "set": 1024e-6, "amp": 0.9, "at_top_of_sweep": True}
        rows = [{"corner": ("tt", "typical", 25.0, 3.3), "points": [self.point()], "schematic": {"freq": 3.6e9},
                 "joined": joined}]
        line = self.mod.corners_table(rows).splitlines()[2]
        self.assertTrue("| 3.6000 | 2.7000 | -900.0 | -25.00 % | 1024 | 0.900 | 1 | the top at the top of the sweep |" in line, line)

    def test_the_joined_records_read_together_hold_every_corner_and_every_one_oscillates(self):
        record = self.mod.finished_records(JOINED, list(self.mod.JOINED_RECORDS))
        self.assertEqual(len(record["points"]), 2025)
        self.assertEqual(len(self.mod.points_by_corner(record)), 135)
        summary = self.mod.summary(record)
        self.assertEqual((summary["sustained"], summary["outside_ratings"]), (1903, 45))
        self.assertEqual(len(self.mod.JOINED_RECORDS), 15)
        for record_id in self.mod.JOINED_RECORDS:
            self.assertTrue((SIM_DIR / JOINED / "records" / f"{record_id}.md").is_file(), record_id)

    def test_every_schematic_corner_is_compared_with_a_joined_top_below_it(self):
        schematic = self.mod.finished_records(SUPPLY, list(self.mod.SCHEMATIC_RECORDS))
        joined = self.mod.finished_records(JOINED, list(self.mod.JOINED_RECORDS))
        rows = self.mod.comparison_rows(schematic, joined)
        self.assertEqual(len(rows), 135)
        self.assertTrue(all(row["joined"] is not None and row["joined"]["freq"] is not None for row in rows))
        changes = [100 * self.mod.change(row) / (row["schematic"]["freq"] / 1e6) for row in rows]
        self.assertEqual((round(min(changes), 2), round(max(changes), 2)), (-26.36, -23.11))
        slowest = min(rows, key=lambda row: row["joined"]["freq"])
        self.assertEqual((slowest["joined"]["mos"], slowest["joined"]["res"], slowest["joined"]["temp"],
                          slowest["joined"]["supply"]), ("ss", "max", -40, 2.97))
        self.assertEqual(tf_ghz(slowest["joined"]["freq"]), "1.9283")
        self.assertFalse(slowest["joined"]["at_top_of_sweep"])
        table = self.mod.corners_table(rows)
        self.assertEqual(table.count("| none |"), 0)
        self.assertEqual(table.count("the top at the top of the sweep"), 78)

    def test_the_worst_corner_s_margin_is_stated_plain(self):
        joined = self.mod.finished_records(JOINED, list(self.mod.JOINED_RECORDS))
        text = self.mod.worst_table(joined)
        self.assertIn("Against the target of 2.5794 GHz the margin is **-651.1 MHz, -25.24 %**: the corner "
                      "does not meet the target.", text)
        self.assertIn("Worst corner at 3.3 V and above: ss transistors, max resistors, -40 C, 3.30 V", text)
        self.assertIn("**2.0512 GHz**", text)

    def test_the_layout_cost_reader_partitions_the_joined_netlist_at_one_point(self):
        mod = load_costs()
        dut = LAYOUT / "tt_um_mcml_vco.extracted.spice"
        sums = mod._tile_areas(dut)
        self.assertEqual(sums["XM1"], ("1.56e-12", "2.1e-12", "7.04e-06", "1.04e-05"))
        self.assertEqual(sums["XM5"], ("1.525e-11", "1.525e-11", "6.494e-05", "6.494e-05"))
        scaled = mod.with_wiring_capacitance(dut, 0.5)
        capacitors = [line.split() for line in scaled.splitlines() if line.startswith("C")]
        self.assertEqual(len(capacitors), 37 + 17)
        self.assertTrue(all(float(c[3]) < 1e-13 for c in capacitors))
        self.assertEqual(sum(1 for line in scaled.splitlines() if line.startswith("R")),
                         sum(1 for line in dut.read_text().splitlines() if line.startswith("R")))

    def test_a_row_without_a_joined_point_prints_a_placeholder(self):
        rows = [{"corner": ("tt", "typical", 25.0, 3.3), "points": [], "schematic": {"freq": 3.6e9}, "joined": None}]
        self.assertIn("| tt | typical | 25 | 3.30 | 3.6000 | -- | -- | -- | -- | -- | -- | not in the joined record |",
                      self.mod.corners_table(rows))


class WiringGroupTests(unittest.TestCase):
    """what_the_layout_costs.py's attribution of the wiring capacitance to net groups (issue #62)."""

    def setUp(self):
        self.mod = load_costs()

    def test_five_decks_use_qualified_frequency_on_both_sides_of_the_comparison(self):
        def run_decks(decks, *args, **kwargs):
            outputs = {}
            for label, path in decks.items():
                values = {name: 0.0 for name in re.findall(r"^  print m_(\w+)", path.read_text(), re.M)}
                values.update(clk_sustained=1, clk_freq=2.5e9, clk_vdiff_amp=0.9,
                              loop_tail_1_current=68e-6, loop_tail_2_current=69e-6)
                if label == "schematic":
                    values["clk_freq"] = 3e9
                if label == rejected:
                    values.update(clk_sustained=0, clk_freq=-1, clk_vdiff_amp=83.54e-6)
                # The early span implies 2 GHz even for the rejected deck.
                text = "h_clk_span = 5e-9\nh_clk_vhi = 0.1\nh_clk_vlo = -0.1\n"
                text += "".join(f"m_{key} = {value}\n" for key, value in values.items())
                outputs[label] = (text, 0, 1.0, None)
            return outputs, "local ngspice", {}

        with tempfile.TemporaryDirectory() as tmp:
            pdk = fake_pdk(Path(tmp) / "gf180mcuD")
            for rejected in ("joined", "schematic"):
                out = io.StringIO()
                with self.subTest(rejected=rejected), contextlib.redirect_stdout(out), \
                        mock.patch.object(self.mod, "find_pdk", return_value=pdk), \
                        mock.patch.object(self.mod, "_run_decks", side_effect=run_decks):
                    self.assertEqual(self.mod.main([]), 0)
                table = out.getvalue()
                self.assertIn(f"| {rejected} | not sustained (8.35e-05 V) | -- |", table)
                self.assertNotIn("2.0000", table)
                if rejected == "schematic":
                    self.assertIn("| joined | 2.5000 | -- |", table)
                    self.assertNotIn("%", table)
                else:
                    self.assertIn("| schematic | 3.0000 | +0.0 % | 0.900 | 68.5 |", table)
                    self.assertIn("| joined, no wiring C | 2.5000 | -16.7 % |", table)

    def netlist(self, *lines: str) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "fixture.spice"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    @staticmethod
    def capacitances(text: str) -> dict[str, float]:
        return {t[0]: float(t[3]) for t in (line.split() for line in text.splitlines()) if t and t[0][0] == "C"}

    def test_every_capacitor_of_the_extracted_netlist_is_in_exactly_one_group(self):
        groups = self.mod.capacitor_groups(DUT)
        names = [name for held in groups.values() for name in held]
        self.assertEqual(sorted(names), sorted(self.capacitances(DUT.read_text())))
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual({group: len(held) for group, held in groups.items()},
                         {"loop nodes": 4, "loop common sources": 2, "take-off pins": 4, "take-off common sources": 2,
                          "bias lines": 2, "supplies": 2, "unused pins": 21, "coupling": 17})

    def test_scaling_a_group_leaves_every_other_card_as_extracted(self):
        groups = self.mod.capacitor_groups(DUT)
        before = self.capacitances(DUT.read_text())
        after = self.capacitances(self.mod.with_wiring_capacitance(DUT, 0.5, "loop nodes"))
        for name, value in before.items():
            factor = 0.5 if name in groups["loop nodes"] else 1.0
            self.assertAlmostEqual(after[name], factor * value, delta=1e-24, msg=name)

    def test_the_slope_variants_move_one_group_by_the_stated_step(self):
        groups = self.mod.capacitor_groups(DUT)
        variants = dict(self.mod.group_variants(DUT))
        self.assertEqual(len(variants), 2 + 3 * len(groups))
        total = sum(self.capacitances(DUT.read_text()).values())
        for name in groups:
            for kind, sign in (("less", -1), ("more", 1)):
                moved = sum(self.capacitances(variants[f"{name}: {kind}"]).values()) - total
                self.assertAlmostEqual(moved * 1e15, sign * self.mod.SLOPE_STEP_FF, places=6, msg=name)

    def test_a_group_with_no_capacitor_is_refused(self):
        dut = self.netlist("C1 out_n vsubs 1e-15")
        with self.assertRaisesRegex(SystemExit, "holds no capacitor"):
            self.mod.with_wiring_capacitance(dut, 0.5, "bias lines")
        with self.assertRaisesRegex(SystemExit, "holds no capacitor"):
            self.mod.with_wiring_capacitance(dut, 0.5, "no such group")
        with self.assertRaisesRegex(SystemExit, "no capacitor"):
            self.mod.group_variants(dut)

    def test_an_unassigned_or_twice_counted_capacitor_fails_the_coverage_check(self):
        with self.assertRaisesRegex(SystemExit, "Cx .* is in 0 groups"):
            self.mod.capacitor_groups(self.netlist("C1 out_n vsubs 1e-15", "Cx net_99 vsubs 1e-15"))
        with self.assertRaisesRegex(SystemExit, "counted twice"):
            self.mod.capacitor_groups(self.netlist("C1 out_n vsubs 1e-15", "C1 out_p vsubs 1e-15"))
        with self.assertRaisesRegex(SystemExit, "not of the form"):
            self.mod.capacitor_groups(self.netlist("C1 out_n vsubs 1e-15 m=2"))
        with mock.patch.dict(self.mod.GROUPS, {"again": ("out_n",)}):
            with self.assertRaisesRegex(SystemExit, "is in 2 groups"):
                self.mod.capacitor_groups(self.netlist("C1 out_n vsubs 1e-15"))


class WiringGroupReportTests(unittest.TestCase):
    """What ``what_the_layout_costs.py --by-group`` keeps of a run and prints
    from it (issue #62): on decks made up here, and on the evidence the bench
    README's table is read from. No PDK and no ngspice is required."""

    #: The rise in GHz when each group alone is removed, for the made-up ring.
    GAINS = {"loop nodes": 0.400, "loop common sources": 0.100, "take-off pins": 0.000,
             "take-off common sources": 0.000, "bias lines": 0.000, "supplies": 0.000,
             "unused pins": 0.000, "coupling": 0.011}
    LOOP_ROW = "| loop nodes | 4 | 22.410 | 2.9000 | +400.0 | 0.900 | +17.85 |"
    #: A stand-in for the resolved PDK the evidence names.
    PDK = types.SimpleNamespace(name="gf180", variant="gf180mcuD", version="open_pdks deadbeef")

    @classmethod
    def setUpClass(cls):
        cls.mod = load_costs()
        cls.tb = cli.load(SIM_DIR / JOINED)
        cls.groups = cls.mod.capacitor_groups(DUT)

    def output(self, ghz, sustained=1, amp=0.9, tail_ua=750.0, **extra):
        """ngspice's output for a deck: every measurement the bench reads, the
        five of the table set here."""
        values = {name: 1e-12 for name in self.tb.measure}
        values.update(clk_sustained=float(sustained), clk_freq=ghz * 1e9, clk_vdiff_amp=amp,
                      loop_tail_1_current=tail_ua * 1e-6, loop_tail_2_current=(tail_ua + 2) * 1e-6, **extra)
        return "".join(f"m_{name} = {value:.10e}\n" for name, value in values.items())

    def linear(self, args, key):
        """A deck of a ring whose frequency rises with ``GAINS`` in proportion to
        the capacitance taken from the group."""
        if key == "as extracted":
            return 2.5, {}
        if key == "all removed":
            return 3.0, {}
        name, kind = key.split(": ")
        total_ff = sum(self.groups[name].values()) * 1e15
        step = {"removed": total_ff, "less": self.mod.SLOPE_STEP_FF, "more": -self.mod.SLOPE_STEP_FF}[kind]
        return 2.5 + self.GAINS[name] * step / total_ff, {}

    def evidence(self, frequency, drop=(), fail=()):
        """The evidence of a run whose decks' ``(GHz, extra measurements)``
        ``frequency(point, key)`` gives; ``drop`` were never run, ``fail``
        exited 1 on an error."""
        points, outputs = {}, {}
        for args in self.mod.POINTS:
            for key, _text in self.mod.group_variants(DUT):
                deck_id = f"{args.corner}-{key}"
                points[deck_id] = (args, key)
                ghz, extra = frequency(args, key)
                outputs[deck_id] = (self.output(ghz, **extra), 0, 1.0, None)
        for deck_id in drop:
            del outputs[deck_id]
        for deck_id in fail:
            outputs[deck_id] = ("Error: no such device\n", 1, 1.0, None)
        return self.mod._evidence(DUT, self.groups, points, outputs, "klt sim batch job test", {}, self.PDK, self.tb)

    def report(self, evidence):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.mod.print_report(evidence)
        return code, out.getvalue()

    def test_the_table_gives_each_group_s_capacitance_gain_and_slope_at_both_points(self):
        code, text = self.report(self.evidence(self.linear))
        self.assertEqual(code, 0)
        self.assertIn("netlist tt_um_mcml_vco.extracted.spice (extracted), sha256 270aa447ea16b129; "
                      "52 decks, klt sim batch job test", text)
        self.assertIn("| none (as extracted) | 0 | 0.000 | 2.5000 | +0.0 | 0.900 | -- |", text)
        self.assertIn(self.LOOP_ROW, text)
        self.assertIn("| coupling | 17 | 7.533 | 2.5110 | +11.0 | 0.900 | +1.46 |", text)
        self.assertIn("| all | 54 | 339.950 | 3.0000 | +500.0 | 0.900 | -- |", text)
        self.assertEqual(text.count(self.LOOP_ROW), 2)
        self.assertIn("#### tt, -40 C, 2.97 V, tail current set 812.7493u", text)
        self.assertIn("#### ss_res_max, -40 C, 2.97 V, tail current set 2580.318u", text)
        self.assertIn("Ratings: 308 checks on each of 26 decks, all inside", text)
        self.assertIn("Tail delivered to a stage: 750.0 to 752.0 uA.", text)

    def test_whether_the_separate_removals_add_up_is_stated_with_the_difference(self):
        _code, text = self.report(self.evidence(self.linear))
        self.assertEqual(text.count("\nThe separate removals add to +511.0 MHz; removing all gives +500.0 MHz; "
                                    "all minus the sum is -11.0 MHz."), 2)

    def test_a_deck_reading_outside_the_ratings_is_counted_per_check(self):
        def reading(args, key):
            ghz, extra = self.linear(args, key)
            return ghz, {"xm1_vds": 3.7} if key == "loop nodes: less" else extra

        _code, text = self.report(self.evidence(reading))
        self.assertEqual(text.count("Ratings: 308 checks on each of 26 decks, outside:\n- xm1_vds = 3.7 on 1 deck(s)"), 2)
        self.assertNotIn("all inside", text)

    def test_a_deck_that_does_not_sustain_is_reported_with_its_amplitude_not_a_frequency(self):
        def silent(args, key):
            ghz, extra = self.linear(args, key)
            return (-1.0, {"sustained": 0, "amp": 1e-14}) if (args.corner, key) == ("tt", "loop nodes: removed") \
                else (ghz, extra)

        _code, text = self.report(self.evidence(silent))
        self.assertIn("| loop nodes | 4 | 22.410 | not sustained (1e-14 V) | -- | 0.000 | +17.85 |", text)
        self.assertNotIn("| 2.9000 | +400.0 |", text.split("#### ss_res_max")[0])
        self.assertIn("The separate removals are not summed: a deck did not sustain.", text)
        self.assertEqual(text.count("The separate removals add to +511.0 MHz"), 1)

    def test_the_kept_evidence_prints_the_same_report_when_read_back(self):
        evidence = self.evidence(self.linear)
        _code, live = self.report(evidence)
        kept = json.loads(json.dumps(evidence, allow_nan=False))
        self.assertEqual(self.report(kept), (0, live))
        self.assertEqual(kept["netlist"], {"file": DUT.name, "sha256": hashlib.sha256(DUT.read_bytes()).hexdigest()})
        self.assertEqual(kept["groups"], {name: dict(held) for name, held in self.groups.items()})
        self.assertEqual(kept["ratings"], 308)
        self.assertEqual(kept["slope_step_ff"], 1.0)
        self.assertEqual([p["corner_id"] for p in kept["points"]],
                         ["tt_-40c_2.97v_tail_current-812.7493u", "ss_res_max_-40c_2.97v_tail_current-2580.318u"])
        self.assertEqual([len(p["decks"]) for p in kept["points"]], [26, 26])
        self.assertEqual(kept["points"][0]["decks"]["all removed"]["measurements"]["clk_freq"], 3.0e9)

    def test_a_deck_that_did_not_run_is_kept_with_its_message_and_costs_its_point_the_table(self):
        evidence = self.evidence(self.linear, drop=("tt-loop nodes: removed",),
                                 fail=("tt-supplies: more", "ss_res_max-all removed"))
        self.assertEqual(evidence["points"][0]["decks"]["loop nodes: removed"],
                         {"status": "error", "exit_code": None, "seconds": 0.0, "message": "not run",
                          "measurements": {}, "outside": {}})
        code, text = self.report(evidence)
        self.assertEqual(code, 1)
        self.assertEqual(text.count("2 of 26 decks did not run to ok: no table here."), 1)
        self.assertEqual(text.count("1 of 26 decks did not run to ok: no table here."), 1)
        self.assertIn("deck tt, loop nodes: removed: not run", text)
        self.assertIn("deck tt, supplies: more: ngspice exit 1: Error: no such device", text)
        self.assertIn("deck ss_res_max, all removed: ngspice exit 1: Error: no such device", text)
        self.assertNotIn("| Group removed |", text)

    def test_from_prints_a_kept_file_without_running_anything(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / self.mod.EVIDENCE_FILENAME
        path.write_text(json.dumps(self.evidence(self.linear)), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), \
                mock.patch.object(self.mod.subprocess, "run", side_effect=AssertionError("ran something")):
            self.assertEqual(self.mod.main(["--from", str(path)]), 0)
        self.assertIn(self.LOOP_ROW, out.getvalue())
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as refused:
            self.mod.main(["--by-group", "--from", str(path)])
        self.assertEqual(refused.exception.code, 2)

    def test_a_toolchain_that_is_not_the_pinned_one_is_refused_before_anything_is_submitted(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        pdk = fake_pdk(Path(tmp.name))
        with mock.patch.object(runner, "ngspice_version", return_value="ngspice-47 : Circuit level simulation program"):
            with self.assertRaisesRegex(SystemExit, "different PDK revision"):
                self.mod._refuse_drift(pdk)
            (pdk.path / "SOURCES").write_text("open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7\n", encoding="utf-8")
            self.assertIsNone(self.mod._refuse_drift(pdk))

    def test_the_committed_evidence_is_the_joined_netlist_and_reproduces_the_committed_figures(self):
        readme = (SIM_DIR / JOINED / "README.md").read_text(encoding="utf-8")
        named = re.findall(r"wiring-groups/([0-9A-Za-z-]+\.json)", readme)
        self.assertTrue(named, "the README names the evidence its table is read from")
        evidence = self.committed()
        self.assertIn(evidence["netlist"]["file"], readme)
        self.assertIn(evidence["netlist"]["sha256"][:16], readme)
        self.assertIn("diagnostic decks, not records", readme)
        self.assertEqual(evidence["netlist"]["sha256"], hashlib.sha256(DUT.read_bytes()).hexdigest())
        self.assertEqual({name: dict(held) for name, held in evidence["groups"].items()},
                         {name: dict(held) for name, held in self.groups.items()})
        self.assertEqual(evidence["pdk"]["version"], "open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7")
        self.assertTrue(evidence["where"].startswith("klt sim batch job "), evidence["where"])
        self.assertEqual(evidence["ratings"], 308)
        self.assertEqual([(p["corner"], p["temperature"], p["supply"], p["tail"]) for p in evidence["points"]],
                         [("tt", -40.0, 2.97, "812.7493u"), ("ss_res_max", -40.0, 2.97, "2580.318u")])
        decks = [deck for p in evidence["points"] for deck in p["decks"].values()]
        self.assertEqual(len(decks), 52)
        self.assertTrue(all(deck["status"] == "ok" and not deck["outside"] for deck in decks))
        self.assertTrue(all(deck["measurements"]["clk_sustained"] == 1 for deck in decks), "every deck sustained")
        tt, worst = (p["decks"] for p in evidence["points"])
        self.assertEqual(self.ghz(tt["as extracted"]), "2.4685")
        self.assertEqual(self.ghz(tt["all removed"]), "3.0796")
        self.assertEqual(self.ghz(worst["as extracted"]), "1.9283")
        self.assertEqual(self.ghz(worst["all removed"]), "2.3915")
        remote = evidence["environment"]["remote"]
        self.assertIn(remote["job_id"], evidence["where"])
        self.assertIn(remote["job_id"], readme)
        self.assertEqual((remote["state"], evidence["environment"]["max_workers"]), ("done", 2))
        self.assertEqual(remote["worker_environment"]["pdk"]["stamp_text"], evidence["pdk"]["version"])
        self.assertEqual(self.report(evidence)[0], 0)

    def test_the_readme_table_is_the_committed_evidence_printed(self):
        readme = (SIM_DIR / JOINED / "README.md").read_text(encoding="utf-8")
        _code, text = self.report(self.committed())
        tables = re.findall(r"(?m)^\| Group removed \|.*?(?=\n\n)", text, re.S)
        self.assertEqual(len(tables), 2)
        for table in tables:
            self.assertIn(table, readme)
        sums = re.findall(r"(?m)^The separate removals add to .*MHz\.$", text)
        self.assertEqual(sums, ["The separate removals add to +592.4 MHz; removing all gives +611.1 MHz; all minus the sum is +18.6 MHz.",
                                "The separate removals add to +449.6 MHz; removing all gives +463.2 MHz; all minus the sum is +13.6 MHz."])
        for line in sums:
            self.assertIn(line, readme)
        self.assertIn("Ratings: 308 checks on each of 26 decks, all inside", text)

    @staticmethod
    def ghz(deck):
        return f"{deck['measurements']['clk_freq'] / 1e9:.4f}"

    def committed(self):
        """The evidence the README names, read from the committed copy."""
        readme = (SIM_DIR / JOINED / "README.md").read_text(encoding="utf-8")
        return json.loads((self.mod.EVIDENCE_DIR / re.findall(
            r"wiring-groups/([0-9A-Za-z-]+\.json)", readme)[0]).read_text(encoding="utf-8"))


class TimeStepCheckTests(unittest.TestCase):
    """``diagnostics/time_step_check.py`` (issue #61), on the committed ss_res_max record."""

    RECORD = "20261208-221428-2376173"

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(DIAGNOSTICS))
        import time_step_check

        cls.mod = time_step_check

    def test_a_record_against_itself_moves_nothing(self):
        record = self.mod.load(self.RECORD)
        rows, moved, flipped = self.mod.movement(record, record)
        self.assertEqual(len(rows), 9)
        self.assertEqual(set(moved.values()), {0.0})
        self.assertEqual(flipped, [])

    def test_the_limit_is_not_rounded_into_a_pass(self):
        self.assertEqual(self.mod.verdict(128999.0), "below")
        for hz in (129000.0, -129000.0, 129000.4):
            self.assertEqual(self.mod.verdict(hz), "**not below**")

    def test_a_shift_over_the_limit_is_reported_at_the_point_that_moved(self):
        record = self.mod.load(self.RECORD)
        shifted = self.mod.load(self.RECORD)
        top = self.mod.movement(record, record)[0][0]["coarse"]["point"]["corner-id"]
        point = next(p for p in shifted["points"] if p["corner-id"] == top)
        point["clk_freq"] = repr(float(point["clk_freq"]) + 200e3)
        text = self.mod.report(record, shifted)
        self.assertIn("| +200.000 | **not below** |", text)
        self.assertIn(f"+200.000 kHz at `{top}`", text)

    def test_a_sustained_point_outside_the_ratings_is_not_a_movement(self):
        record = self.mod.load(self.RECORD)
        shifted = self.mod.load(self.RECORD)
        top = self.mod.movement(record, record)[0][0]["coarse"]["point"]["corner-id"]
        other = next(p["corner-id"] for p in record["points"]
                     if p["corner-id"] != top and self.mod.tf.valid(p))
        for side in (record, shifted):
            point = next(p for p in side["points"] if p["corner-id"] == other)
            self.assertEqual(point["clk_sustained"], "1")
            point["verdict"] = "FAIL - xm1_vds"
        point["clk_freq"] = repr(float(point["clk_freq"]) + 5e6)
        _, moved, flipped = self.mod.movement(record, shifted)
        self.assertNotIn(other, moved)
        self.assertEqual(max(map(abs, moved.values())), 0.0)
        self.assertEqual(flipped, [])


class TimeStepCheckFfResMinTests(unittest.TestCase):
    """DR-004 comparisons on the committed ff_res_min records (issue #61)."""

    HALF = "20261225-023752-54d872f"
    QUARTER = "20261229-185709-876e8dc"
    EIGHTH = "20261229-135133-d1f8acb"
    LIMIT = None

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(DIAGNOSTICS))
        import time_step_check

        cls.mod = time_step_check
        cls.LIMIT = time_step_check.tf.STEP_LIMIT_HZ

    def test_the_finer_steps_hold_the_same_135_operating_points(self):
        half = self.mod.load(self.HALF)
        point_ids = {point["corner-id"] for point in half["points"]}
        self.assertEqual(len(point_ids), 135)
        for record_id, step in ((self.QUARTER, "600.9615382 fs"), (self.EIGHTH, "300.4807691 fs")):
            with self.subTest(record=record_id):
                record = self.mod.load(record_id)
                self.assertEqual(record["step"], step)
                self.assertCountEqual((point["corner-id"] for point in record["points"]), point_ids)

    def test_the_half_to_eighth_comparison_has_the_reported_movements(self):
        rows, moved, flipped = self.mod.movement(self.mod.load(self.HALF), self.mod.load(self.EIGHTH))
        self.assertEqual((len(rows), len(moved), flipped), (9, 125, []))
        self.assertEqual(sum(1 for r in rows if abs(r["moved"]) >= self.LIMIT), 6)
        self.assertEqual(sum(1 for hz in moved.values() if abs(hz) >= self.LIMIT), 82)
        largest = max(moved, key=lambda i: abs(moved[i]))
        self.assertEqual(largest, "ff_res_min_125c_3.63v_tail_current-8192u")
        self.assertAlmostEqual(moved[largest] / 1e3, 206.407, places=3)

    def test_the_readme_reports_each_step_comparison_under_its_heading(self):
        readme = (Path(JOINED) / "README.md").read_text(encoding="utf-8")
        for heading, coarser, finer in (
            ("half step against quarter", self.HALF, self.QUARTER),
            ("quarter step against eighth", self.QUARTER, self.EIGHTH),
            ("half step against eighth (two halvings)", self.HALF, self.EIGHTH),
        ):
            with self.subTest(comparison=heading):
                section = readme.partition(f"\n### `ff_res_min`: {heading}\n")[2].partition("\n### ")[0]
                report = self.mod.report(self.mod.load(coarser), self.mod.load(finer))
                self.assertIn(report, section)


class PointThroughTheHarnessTests(unittest.TestCase):
    @REQUIRES_TOOLS
    def test_the_schematic_s_slowest_corner_oscillates_as_joined_below_the_target(self):
        tb = cli.load(JOINED)
        from harness.pdk import find_pdk

        pdk = find_pdk(SIM_DIR)
        grid = cli._grid(tb, corners.resolve_corners(["ss_res_max"]))
        point = next(p for p in grid if p.corner_id == "ss_res_max_-40c_2.97v_tail_current-2580.318u")
        with tempfile.TemporaryDirectory() as tmp:
            result = runner.run_point(tb, pdk, point, Path(tmp), num_threads=1)
        self.assertEqual(result.status, "ok", result.message)
        self.assertEqual(result.measurements["clk_sustained"], 1.0)
        self.assertAlmostEqual(result.measurements["clk_freq"], 1.9283e9, delta=2e6)
        self.assertGreater(result.measurements["clk_vdiff_amp"], 1.0)
        self.assertAlmostEqual(result.measurements["loop_tail_1_current"], 693e-6, delta=3e-6)


if __name__ == "__main__":
    unittest.main()
