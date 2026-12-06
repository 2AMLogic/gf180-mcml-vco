#!/usr/bin/env python3
"""Tests for design/export_netlist.py.

Run from the repository root with

    python3 -m unittest discover -s design/tests -v

Nothing here needs the PDK, xschem, klt or ngspice: the raw xschem export
is a committed fixture (``data/vco_core_tb.raw.spice``), so the whole
transformation from that export to the committed netlists is exercised
offline. The re-export that proves the fixture's input is still what
xschem produces is ``design/export_netlist.py --check --require-tools``,
which runs in the PDK-backed CI job.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DESIGN_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = DESIGN_DIR.parent
sys.path.insert(0, str(DESIGN_DIR))

import export_netlist as en

HERE = Path(__file__).resolve().parent
RAW_FIXTURE = (HERE / "data" / "vco_core_tb.raw.spice").read_text()
TB_SCH = (REPO_ROOT / "upstream" / "xschem" / "vco_core_tb.sch").read_text()

PFET, SUPPLY = en.VARIANTS

# The digest block a render is given. Values are arbitrary; what matters is
# that they reach the header verbatim.
DIGESTS = {name: str(index) * 64 for index, name in enumerate(en.GENERATOR_INPUTS)}


def segment_devices(text: str) -> list[str]:
    """Device cards (no comments) inside the first .subckt of a netlist."""
    return [card.text for card in en.subckts_of(text)[0].cards if card.kind == "device"]


def count_model(text: str, model: str) -> int:
    return sum(1 for line in segment_devices(text) if f" {model} " in f"{line} ")


class TokenizeTests(unittest.TestCase):
    def test_quoted_expression_stays_one_token(self):
        self.assertEqual(
            en.tokenize("XM1 d g s b nfet_03v3 W='a * (b + c)' L=0.28u"),
            ["XM1", "d", "g", "s", "b", "nfet_03v3", "W='a * (b + c)'", "L=0.28u"],
        )

    def test_braced_value_with_spaces_stays_one_token(self):
        self.assertEqual(
            en.tokenize("V4 n 0 {w * (base^3)}"),
            ["V4", "n", "0", "{w * (base^3)}"],
        )

    def test_nested_braces_stay_one_token(self):
        self.assertEqual(
            en.tokenize("X1 a b {2 * {3 + 4}} sub"),
            ["X1", "a", "b", "{2 * {3 + 4}}", "sub"],
        )

    def test_unterminated_quote_is_an_error(self):
        with self.assertRaises(en.ExportError):
            en.tokenize("X1 a b sub W='oops")

    def test_unterminated_brace_is_an_error(self):
        with self.assertRaises(en.ExportError):
            en.tokenize("V1 a 0 {1 + 2")


class SplitCardsTests(unittest.TestCase):
    def test_joins_continuations_and_drops_blank_lines(self):
        cards = en.split_cards("*.ipin VSS\nXM1 d g s b m W=1\n+ L=2 nf=3\n\n.ends\n")
        self.assertEqual(
            [card.kind for card in cards], ["comment", "device", "directive"]
        )
        self.assertEqual(cards[1].text, "XM1 d g s b m W=1 L=2 nf=3")
        self.assertEqual(cards[2].text, ".ends")

    def test_whitespace_is_canonical_outside_quotes(self):
        cards = en.split_cards("XM1  d   g s b m   W='a  *  b'  nf=1\n")
        self.assertEqual(cards[0].text, "XM1 d g s b m W='a  *  b' nf=1")

    def test_continuation_after_a_comment_is_refused(self):
        with self.assertRaises(en.ExportError):
            en.split_cards("* note\n+ L=2\n")


class LoadCodeBitsTests(unittest.TestCase):
    def test_bit_k_is_code_shifted_right_k(self):
        self.assertEqual(en.load_code_bits(0), (0, 0, 0, 0, 0))
        self.assertEqual(en.load_code_bits(30), (0, 1, 1, 1, 1))
        self.assertEqual(en.load_code_bits(31), (1, 1, 1, 1, 1))
        self.assertEqual(en.load_code_bits(21), (1, 0, 1, 0, 1))

    def test_only_five_bit_codes_are_accepted(self):
        for bad in (32, -1, 1.5, "30", None):
            with self.assertRaises(en.ExportError, msg=repr(bad)):
                en.load_code_bits(bad)


class ParseExportTests(unittest.TestCase):
    def setUp(self):
        self.export = en.parse_export(RAW_FIXTURE, TB_SCH)

    def test_design_parameters_keep_the_schematic_order(self):
        names = [name for name, _ in self.export.params]
        self.assertEqual(
            names[:6],
            [
                "vco_fwd_w",
                "vco_pf_S",
                "vco_pf_ratio",
                "vco_fwd_fingers",
                "vco_pf_fingers",
                "vco_tail_fingers",
            ],
        )
        self.assertEqual(len(names), 31)

    def test_parameter_values_keep_their_quotes(self):
        values = dict(self.export.params)
        self.assertEqual(values["vco_fwd_w"], "6u")
        self.assertEqual(values["vco_pf_ratio"], "'1/vco_pf_S'")
        self.assertEqual(values["vco_load_pfet_code"], "'30'")

    def test_segment_ports_follow_the_symbol(self):
        self.assertEqual(
            self.export.segment.ports,
            (
                "VSS",
                "VDD",
                "out_n",
                "out_p",
                "in_p",
                "in_n",
                "takeoff_out_n",
                "takeoff_out_p",
                "tail_bias",
                "takeoff_tail_bias",
            ),
        )

    def test_segment_holds_the_schematic_devices(self):
        devices = [card for card in self.export.segment.cards if card.kind == "device"]
        self.assertEqual(len(devices), 27)
        self.assertEqual(sum(1 for card in devices if " nfet_03v3 " in card.text), 8)
        self.assertEqual(sum(1 for card in devices if " pfet_03v3 " in card.text), 10)
        self.assertEqual(sum(1 for card in devices if " ppolyf_u_1k " in card.text), 4)
        self.assertEqual(
            sum(1 for card in devices if card.tokens[0].startswith("E")), 5
        )

    def test_ring_stages_map_pins_to_nets(self):
        stages = self.export.stages
        self.assertEqual([stage.name for stage in stages], ["x1", "x2"])
        self.assertEqual(
            stages[0].pins,
            {
                "VSS": "0",
                "VDD": "VDD",
                "out_n": "net4",
                "out_p": "net3",
                "in_p": "net1",
                "in_n": "net2",
                "takeoff_out_n": "clk_2",
                "takeoff_out_p": "clk_0",
                "tail_bias": "tail_bias",
                "takeoff_tail_bias": "takeoff_tail_bias",
            },
        )
        self.assertEqual(stages[1].pins["out_n"], "net1")
        self.assertEqual(stages[1].pins["takeoff_out_p"], "clk_1")

    def test_labels_come_from_the_testbench_wires(self):
        labels = self.export.labels
        self.assertTrue(
            {"VDD", "0", "clk_0", "clk_1", "clk_2", "clk_3", "tail_bias"} <= labels
        )
        self.assertFalse({"#net1", "net1"} & labels)

    def test_testbench_only_cards_are_kept_apart(self):
        names = [card.tokens[0] for card in self.export.top_cards]
        self.assertEqual(names[:5], ["x1", "XM1", "x2", "XM2", "V1"])
        self.assertIn("I2", names)

    def test_missing_code_block_is_an_error(self):
        with self.assertRaises(en.ExportError):
            en.parse_export(
                RAW_FIXTURE.replace("**** begin user architecture code", "oops"), TB_SCH
            )


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.export = en.parse_export(RAW_FIXTURE, TB_SCH)

    def render(self, variant: en.Variant) -> str:
        return en.render(variant, self.export, DIGESTS)

    def test_pfet_variant_keeps_every_schematic_device(self):
        text = self.render(PFET)
        devices = segment_devices(text)
        self.assertEqual(len(devices), 27)
        self.assertEqual(count_model(text, "nfet_03v3"), 8)
        self.assertEqual(count_model(text, "pfet_03v3"), 10)
        self.assertEqual(count_model(text, "ppolyf_u_1k"), 4)
        self.assertEqual(sum(1 for line in devices if line.startswith("E")), 5)

    def test_device_cards_are_token_for_token_the_schematic_cards(self):
        raw = [
            card.text
            for card in en.parse_export(RAW_FIXTURE, TB_SCH).segment.cards
            if card.kind == "device"
        ]
        self.assertEqual(segment_devices(self.render(PFET)), raw)

    def test_pfet_segment_declares_the_bits_with_the_schematic_default(self):
        header = next(
            line
            for line in self.render(PFET).splitlines()
            if line.startswith(".subckt vco_core_segment_pfet_fingers ")
        )
        self.assertEqual(
            header,
            ".subckt vco_core_segment_pfet_fingers VSS VDD out_n out_p in_p in_n takeoff_out_n "
            "takeoff_out_p tail_bias takeoff_tail_bias params: "
            "vco_load_pfet_bit_0=0 vco_load_pfet_bit_1=1 vco_load_pfet_bit_2=1 "
            "vco_load_pfet_bit_3=1 vco_load_pfet_bit_4=1",
        )

    def test_pfet_params_carry_no_bit_arithmetic(self):
        params = dict(en.committed_params(self.render(PFET)))
        self.assertNotIn("vco_load_pfet_code", params)
        self.assertFalse(any(name.startswith("vco_load_pfet_bit_") for name in params))
        self.assertFalse(
            any("%" in value or "int(" in value for value in params.values())
        )
        self.assertEqual(len(params), 25)
        self.assertIn("vco_tail_current", params)

    def test_pfet_ring_passes_the_bits_down_and_names_the_loop_nodes(self):
        lines = self.render(PFET).splitlines()
        pass_down = " ".join(f"{name}={{{name}}}" for name in en.BIT_PARAMS)
        self.assertIn(
            "x1 VSS VDD stage1_out_n stage1_out_p stage2_out_n stage2_out_p clk_2 clk_0 "
            f"tail_bias takeoff_tail_bias vco_core_segment_pfet_fingers {pass_down}",
            lines,
        )
        self.assertIn(
            "x2 VSS VDD stage2_out_n stage2_out_p stage1_out_p stage1_out_n clk_3 clk_1 "
            f"tail_bias takeoff_tail_bias vco_core_segment_pfet_fingers {pass_down}",
            lines,
        )
        ring_lines = [line for line in lines if line.startswith(("x1 ", "x2 "))]
        self.assertEqual(len(ring_lines), 2)
        self.assertFalse(
            any(re.search(r"\bnet\d+\b", line) for line in ring_lines), ring_lines
        )

    def test_pfet_ring_header(self):
        defaults = " ".join(
            f"{name}={bit}"
            for name, bit in zip(en.BIT_PARAMS, en.load_code_bits(30), strict=True)
        )
        self.assertIn(
            f".subckt vco_core_ring_pfet_fingers VDD VSS tail_bias takeoff_tail_bias clk_0 clk_1 clk_2 clk_3 params: {defaults}",
            self.render(PFET).splitlines(),
        )

    def test_supply_variant_drops_fingers_and_bit_drives(self):
        text = self.render(SUPPLY)
        devices = segment_devices(text)
        self.assertEqual(len(devices), 12)
        self.assertEqual(count_model(text, "nfet_03v3"), 8)
        self.assertEqual(count_model(text, "pfet_03v3"), 0)
        self.assertFalse(any(line.startswith("E") for line in devices))

    def test_supply_variant_wires_the_loop_loads_to_the_supply(self):
        devices = segment_devices(self.render(SUPPLY))
        self.assertIn(
            "XR1 out_n VDD VSS ppolyf_u_1k r_width='vco_load_w' r_length='vco_load_l' m=1",
            devices,
        )
        self.assertIn(
            "XR2 out_p VDD VSS ppolyf_u_1k r_width='vco_load_w' r_length='vco_load_l' m=1",
            devices,
        )
        self.assertFalse(any(re.search(r"\bnet[3-9]\b", line) for line in devices))

    def test_supply_variant_leaves_every_other_device_untouched(self):
        kept = [
            line
            for line in segment_devices(self.render(PFET))
            if " pfet_03v3 " not in line and not line.startswith("E")
        ]
        rewired = [
            line.replace(" net3 VSS ", " VDD VSS ").replace(" net4 VSS ", " VDD VSS ")
            for line in kept
        ]
        self.assertEqual(segment_devices(self.render(SUPPLY)), rewired)

    def test_supply_variant_drops_only_the_params_the_fingers_used(self):
        params = dict(en.committed_params(self.render(SUPPLY)))
        for gone in ("vco_load_pfet_w", "vco_load_pfet_l", "vco_load_pfet_scale_base"):
            self.assertNotIn(gone, params)
        for kept in (
            "vco_load_w",
            "vco_load_l",
            "vco_load_r",
            "vco_tail_current",
            "vco_pf_S",
        ):
            self.assertIn(kept, params)
        self.assertEqual(len(params), 22)

    def test_supply_variant_has_no_subcircuit_parameters(self):
        lines = self.render(SUPPLY).splitlines()
        self.assertIn(
            ".subckt vco_core_segment_supply_load VSS VDD out_n out_p in_p in_n "
            "takeoff_out_n takeoff_out_p tail_bias takeoff_tail_bias",
            lines,
        )
        self.assertIn(
            "x1 VSS VDD stage1_out_n stage1_out_p stage2_out_n stage2_out_p clk_2 clk_0 "
            "tail_bias takeoff_tail_bias vco_core_segment_supply_load",
            lines,
        )
        self.assertFalse(any("params:" in line for line in lines))

    def test_no_simulator_commands_and_no_absolute_paths(self):
        for variant in en.VARIANTS:
            self.assertEqual(en.contract_violations(self.render(variant)), [])

    def test_only_a_final_newline_ends_the_file(self):
        for variant in en.VARIANTS:
            text = self.render(variant)
            self.assertTrue(text.endswith("\n"))
            self.assertFalse(text.endswith("\n\n"))

    def test_header_records_every_input_and_the_body_digest(self):
        text = self.render(PFET)
        header = en.parse_header(text)
        self.assertEqual(header["inputs"], DIGESTS)
        self.assertEqual(header["body"], en.body_digest(text))

    def test_render_does_not_depend_on_checkout_or_pdk_paths(self):
        elsewhere = RAW_FIXTURE.replace("<checkout>", "/elsewhere/a/b").replace(
            "<pdk>", "/pdks/x"
        )
        other = en.render(PFET, en.parse_export(elsewhere, TB_SCH), DIGESTS)
        self.assertEqual(other, self.render(PFET))

    def test_header_lists_the_testbench_elements_it_dropped(self):
        header = en.parse_header(self.render(PFET))["dropped"]
        self.assertEqual(
            header,
            [
                "XM1 (same W/L/nf as XM5)",
                "XM2 (same W/L/nf as XM8)",
                "V1",
                "I0",
                "I1",
                "I2",
                "R1",
                "R2",
                "R3",
                "R4",
                "V4",
                "R5",
            ],
        )


class StructuralGuardTests(unittest.TestCase):
    """The transformation refuses a schematic that no longer has the shape it describes."""

    def setUp(self):
        self.export = en.parse_export(RAW_FIXTURE, TB_SCH)

    def test_finger_not_tied_to_the_supply_is_refused(self):
        raw = RAW_FIXTURE.replace(
            "XM9 net3 net8 VDD VDD pfet_03v3", "XM9 net3 net8 net7 VDD pfet_03v3"
        )
        with self.assertRaises(en.ExportError):
            en.render(SUPPLY, en.parse_export(raw, TB_SCH), DIGESTS)

    def test_finger_gate_not_driven_by_a_bit_source_is_refused(self):
        raw = RAW_FIXTURE.replace("XM11 net3 net5 VDD VDD", "XM11 net3 out_n VDD VDD")
        with self.assertRaises(en.ExportError):
            en.render(SUPPLY, en.parse_export(raw, TB_SCH), DIGESTS)

    def test_bit_drive_not_sensing_the_supply_is_refused(self):
        raw = RAW_FIXTURE.replace("E4 net6 VSS VDD VSS", "E4 net6 VSS VSS VSS")
        with self.assertRaises(en.ExportError):
            en.render(PFET, en.parse_export(raw, TB_SCH), DIGESTS)

    def test_bit_drive_not_naming_a_bit_parameter_is_refused(self):
        raw = RAW_FIXTURE.replace(
            "E3 net5 VSS VDD VSS 'vco_load_pfet_bit_2'", "E3 net5 VSS VDD VSS '2'"
        )
        with self.assertRaises(en.ExportError):
            en.render(PFET, en.parse_export(raw, TB_SCH), DIGESTS)

    def test_a_third_stage_is_refused(self):
        raw = RAW_FIXTURE.replace(
            "V1 VDD 0 3.3",
            "x3 0 VDD net1 net2 net3 net4 clk_3 clk_1 tail_bias takeoff_tail_bias vco_core_segment\nV1 VDD 0 3.3",
        )
        with self.assertRaises(en.ExportError):
            en.parse_export(raw, TB_SCH)

    def test_a_stage_that_is_not_the_segment_is_refused(self):
        raw = RAW_FIXTURE.replace(
            "x2 0 VDD net1 net2 net3 net4 clk_3 clk_1 tail_bias takeoff_tail_bias vco_core_segment",
            "x2 0 VDD net1 net2 net3 net4 clk_3 clk_1 tail_bias takeoff_tail_bias other_cell",
        )
        with self.assertRaises(en.ExportError):
            en.parse_export(raw, TB_SCH)

    def test_a_renamed_ring_label_is_refused(self):
        with self.assertRaises(en.ExportError):
            en.render(
                PFET,
                en.parse_export(RAW_FIXTURE, TB_SCH.replace("lab=clk_0", "lab=clk_9")),
                DIGESTS,
            )

    def test_a_default_code_out_of_range_is_refused(self):
        raw = RAW_FIXTURE.replace(
            ".param vco_load_pfet_code='30'", ".param vco_load_pfet_code='32'"
        )
        with self.assertRaises(en.ExportError):
            en.render(PFET, en.parse_export(raw, TB_SCH), DIGESTS)

    def test_a_load_resistor_without_a_finger_bus_is_refused(self):
        raw = RAW_FIXTURE.replace("XR1 out_n net3 VSS", "XR1 out_n VDD VSS")
        with self.assertRaises(en.ExportError):
            en.render(SUPPLY, en.parse_export(raw, TB_SCH), DIGESTS)


class ContractTests(unittest.TestCase):
    def test_simulator_directives_are_flagged(self):
        for line in (
            ".include /pdk/models",
            ".lib x typical",
            ".option savecurrents",
            ".TRAN 100p 50n",
            ".MEASURE TRAN f FREQ V(clk_0)",
            ".STEP OCT i 4u 1024u 3",
            ".control",
            ".end",
            ".print v(1)",
        ):
            self.assertTrue(en.contract_violations(f"* c\n.param a=1\n{line}\n"), line)

    def test_param_subckt_ends_and_comments_pass(self):
        self.assertEqual(
            en.contract_violations(
                "* note\n.param a=1\n.subckt s a\n*.ipin a\nX1 a b m\n.ends\n"
            ),
            [],
        )

    def test_absolute_paths_are_flagged_outside_the_header(self):
        self.assertTrue(en.contract_violations("X1 /abs/node 0 sub\n"))
        self.assertTrue(en.contract_violations("V1 a 0 '/home/me/v.txt'\n"))
        self.assertTrue(en.contract_violations("X1 a 0 sub w='$::PDK_ROOT/x'\n"))
        self.assertFalse(
            en.contract_violations(".param r='vco_load_r/1000 * vco_load_w'\n")
        )

    def test_no_netlist_may_carry_a_testbench_directive(self):
        for path in en.NETLIST_FILES:
            self.assertEqual(en.contract_violations(path.read_text()), [], path.name)


class EvaluateTests(unittest.TestCase):
    def test_spice_scale_suffixes(self):
        for token, value in (
            ("6u", 6e-6),
            ("4k", 4e3),
            ("0.28u", 0.28e-6),
            ("2.0", 2.0),
            ("1000", 1000.0),
            ("1.5", 1.5),
            ("2.5e-9", 2.5e-9),
            ("3meg", 3e6),
            ("5mil", 5 * 25.4e-6),
        ):
            self.assertEqual(en.spice_number(token), value, token)

    def test_a_number_is_required(self):
        for bad in ("6x", "", "u", "1..2"):
            with self.assertRaises(en.ExportError, msg=repr(bad)):
                en.spice_number(bad)

    def test_area_expressions_evaluate_as_written(self):
        self.assertAlmostEqual(
            en.evaluate("int((nf+1)/2) * W/nf * 0.18u", {"nf": 2, "W": 6e-6}), 0.54e-12
        )
        self.assertAlmostEqual(
            en.evaluate("int((nf+2)/2) * W/nf * 0.18u", {"nf": 2, "W": 6e-6}), 1.08e-12
        )
        self.assertAlmostEqual(
            en.evaluate("2*int((nf+1)/2) * (W/nf + 0.18u)", {"nf": 6, "W": 5e-5}),
            5.108e-5,
        )

    def test_int_truncates_toward_zero(self):
        self.assertEqual(en.evaluate("int(2.7)", {}), 2.0)
        self.assertEqual(en.evaluate("int(-2.7)", {}), -2.0)

    def test_power_and_modulo(self):
        self.assertEqual(en.evaluate("2.0**3", {}), 8.0)
        self.assertEqual(en.evaluate("30 % 2", {}), 0.0)
        self.assertEqual(en.evaluate("int(30 / 16) % 2", {}), 1.0)
        self.assertEqual(en.evaluate("1/vco_pf_S", {"vco_pf_S": 1.5}), 2 / 3)

    def test_names_are_case_sensitive_and_functions_are_closed(self):
        with self.assertRaises(en.ExportError):
            en.evaluate("w", {"W": 1.0})
        for bad in ("sqrt(4)", "2^3", "bar", "1/(2-2)", "int(1,2)", "1 +"):
            with self.assertRaises(en.ExportError, msg=bad):
                en.evaluate(bad, {"foo": 1.0})

    def test_nominal_parameters_resolve_through_each_other(self):
        env = en.nominal_env(en.committed_params(self_netlist(PFET)))
        self.assertAlmostEqual(env["vco_pf_ratio"], 2 / 3)
        self.assertAlmostEqual(env["vco_load_l"], 4e-6)
        self.assertAlmostEqual(env["vco_takeoff_load_l"], 40e-6)
        self.assertAlmostEqual(env["vco_tail_current"], 128e-6)


def self_netlist(variant: en.Variant) -> str:
    """The committed netlist for a variant."""
    return (en.NETLIST_DIR / f"{variant.stem}.spice").read_text()


class CommittedNetlistTests(unittest.TestCase):
    def test_both_variants_exist(self):
        for path in en.NETLIST_FILES:
            self.assertTrue(path.is_file(), path)

    def test_pfet_variant_counts(self):
        text = self_netlist(PFET)
        self.assertEqual(count_model(text, "nfet_03v3"), 8)
        self.assertEqual(count_model(text, "pfet_03v3"), 10)
        self.assertEqual(count_model(text, "ppolyf_u_1k"), 4)
        self.assertEqual(
            sum(1 for line in segment_devices(text) if line.startswith("E")), 5
        )
        self.assertEqual(len(en.subckts_of(text)), 2)

    def test_supply_variant_counts(self):
        text = self_netlist(SUPPLY)
        self.assertEqual(count_model(text, "nfet_03v3"), 8)
        self.assertEqual(count_model(text, "pfet_03v3"), 0)
        self.assertEqual(count_model(text, "ppolyf_u_1k"), 4)
        self.assertEqual(len(segment_devices(text)), 12)

    def test_rings_have_two_stages_and_the_declared_ports(self):
        for variant in en.VARIANTS:
            ring = en.subckts_of(self_netlist(variant))[1]
            self.assertEqual(
                ring.name, f"vco_core_ring_{variant.stem.removeprefix('vco_core_')}"
            )
            self.assertEqual(ring.ports, en.RING_PORTS)
            stages = [card for card in ring.cards if card.kind == "device"]
            self.assertEqual([card.tokens[0] for card in stages], ["x1", "x2"])

    def test_offline_verification_passes_on_a_clean_tree(self):
        self.assertEqual(en.verify_offline(REPO_ROOT), [])

    def test_netlist_check_mode_passes_offline_on_a_clean_tree(self):
        self.assertEqual(en.main(["--check", "--offline"]), 0)


class StaleTreeTests(unittest.TestCase):
    """verify_offline() must notice every way a committed netlist can go stale."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="export-netlist-test-")
        self.root = Path(self.tmp.name)
        for relative in en.GENERATOR_INPUTS:
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO_ROOT / relative, target)
        shutil.copytree(en.NETLIST_DIR, self.root / "design" / "netlist")
        self.addCleanup(self.tmp.cleanup)

    def write(self, relative: str, text: str) -> None:
        (self.root / relative).write_text(text)

    def test_clean_copy_passes(self):
        self.assertEqual(en.verify_offline(self.root), [])

    def test_a_changed_upstream_source_is_stale(self):
        self.write(
            "upstream/xschem/vco_core_segment.sch",
            (REPO_ROOT / "upstream/xschem/vco_core_segment.sch").read_text() + "\n",
        )
        problems = en.verify_offline(self.root)
        self.assertEqual(len(problems), 2, problems)
        self.assertTrue(
            all(
                "upstream/xschem/vco_core_segment.sch" in problem
                for problem in problems
            ),
            problems,
        )

    def test_an_edited_body_is_stale(self):
        path = "design/netlist/vco_core_pfet_fingers.spice"
        self.write(path, self_netlist(PFET).replace("L=0.28u", "L=0.30u", 1))
        problems = en.verify_offline(self.root)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("edited", problems[0])

    def test_a_changed_generator_is_stale(self):
        self.write("design/export_netlist.py", en.GENERATOR.read_text() + "\n# tweak\n")
        problems = en.verify_offline(self.root)
        self.assertEqual(len(problems), 2, problems)
        self.assertTrue(
            all("design/export_netlist.py" in problem for problem in problems), problems
        )

    def test_a_missing_netlist_is_stale(self):
        (self.root / "design/netlist/vco_core_supply_load.spice").unlink()
        problems = en.verify_offline(self.root)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("vco_core_supply_load.spice", problems[0])

    def test_a_headerless_netlist_is_stale(self):
        self.write(
            "design/netlist/vco_core_supply_load.spice",
            "* hand written\n.subckt x a\n.ends\n",
        )
        problems = en.verify_offline(self.root)
        self.assertEqual(len(problems), 1, problems)

    def test_check_mode_fails_offline_on_a_stale_tree(self):
        self.write("upstream/xschem/vco_core_tb.sch", TB_SCH + "\n")
        result = subprocess.run(
            [
                sys.executable,
                str(self.root / "design" / "export_netlist.py"),
                "--check",
                "--offline",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("stale", result.stdout)


class CliTests(unittest.TestCase):
    def test_offline_and_require_tools_are_exclusive(self):
        with self.assertRaises(SystemExit) as raised:
            en.main(["--check", "--offline", "--require-tools"])
        self.assertEqual(raised.exception.code, 2)

    def test_check_without_a_mode_is_a_usage_error(self):
        with self.assertRaises(SystemExit) as raised:
            en.main(["--offline"])
        self.assertEqual(raised.exception.code, 2)

    def test_require_tools_fails_when_the_tools_are_missing(self):
        saved = os.environ.get("PATH")
        os.environ["PATH"] = ""
        try:
            self.assertEqual(en.main(["--check", "--require-tools"]), 2)
        finally:
            if saved is None:
                os.environ.pop("PATH", None)
            else:
                os.environ["PATH"] = saved


class DeviceTableTests(unittest.TestCase):
    def test_every_schematic_device_becomes_a_row(self):
        rows = en.device_rows(self_netlist(PFET))
        self.assertEqual(len(rows), 27)
        self.assertEqual(
            [row.schematic for row in rows][:9],
            ["M1", "M3", "M4", "M5", "M2", "R1", "R2", "M6", "M7"],
        )

    def test_mos_row(self):
        row = next(r for r in en.device_rows(self_netlist(PFET)) if r.schematic == "M1")
        self.assertEqual(row.netlist, "XM1")
        self.assertEqual(row.model, "nfet_03v3")
        self.assertEqual(row.connections, "D `out_n` · G `in_p` · S `net1` · B `VSS`")
        self.assertEqual(
            row.sizes,
            (("W", "'vco_fwd_w'"), ("L", "0.28u"), ("nf", "'vco_fwd_fingers'")),
        )
        self.assertEqual(row.nominal, "W = 6 µm, L = 0.28 µm, nf = 2")

    def test_tail_row_resolves_parameters_of_parameters(self):
        rows = {r.schematic: r for r in en.device_rows(self_netlist(PFET))}
        self.assertEqual(rows["M5"].nominal, "W = 50 µm, L = 1 µm, nf = 6")
        self.assertEqual(rows["M3"].nominal, "W = 4 µm, L = 0.28 µm, nf = 1")
        self.assertEqual(rows["M8"].nominal, "W = 5 µm, L = 1 µm, nf = 1")
        self.assertEqual(rows["M6"].nominal, "W = 0.6 µm, L = 0.28 µm, nf = 1")
        self.assertEqual(rows["M13"].nominal, "W = 3.52 µm, L = 0.7 µm, nf = 16")

    def test_resistor_and_bit_drive_rows(self):
        rows = {r.schematic: r for r in en.device_rows(self_netlist(PFET))}
        self.assertEqual(rows["R1"].connections, "`out_n` — `net3` (well `VSS`)")
        self.assertEqual(
            rows["R1"].sizes,
            (("r_length", "'vco_load_l'"), ("r_width", "'vco_load_w'")),
        )
        self.assertEqual(rows["R1"].nominal, "L = 4 µm, W = 1 µm")
        self.assertEqual(rows["R3"].nominal, "L = 40 µm, W = 1 µm")
        self.assertEqual(
            rows["E1"].connections, "`net8` = `vco_load_pfet_bit_0` × (`VDD` − `VSS`)"
        )
        self.assertEqual(rows["E1"].sizes, ())
        self.assertEqual(rows["E1"].nominal, "—")

    def test_supply_variant_rows(self):
        rows = {r.schematic: r for r in en.device_rows(self_netlist(SUPPLY))}
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows["R1"].connections, "`out_n` — `VDD` (well `VSS`)")
        self.assertEqual(rows["M1"].nominal, "W = 6 µm, L = 0.28 µm, nf = 2")


class ReadmeTests(unittest.TestCase):
    """design/README.md is hand-written; these pin the parts that must track the netlists."""

    @classmethod
    def setUpClass(cls):
        cls.readme = (DESIGN_DIR / "README.md").read_text()
        cls.lines = cls.readme.splitlines()

    def row_lines(self, row: en.DeviceRow) -> list[str]:
        return [
            line
            for line in self.lines
            if line.startswith(f"| {row.schematic} | {row.netlist} |")
        ]

    def assert_row_documents(self, row: en.DeviceRow) -> None:
        expected = [f"`{name}={expr}`" for name, expr in row.sizes]
        expected += (
            [part.strip() for part in row.nominal.split(",")]
            if row.nominal != "—"
            else []
        )
        expected.append(row.connections)
        expected.append(f"`{row.model}`")
        candidates = self.row_lines(row)
        self.assertTrue(
            candidates,
            f"{row.schematic}: no README row '| {row.schematic} | {row.netlist} |'",
        )
        self.assertTrue(
            any(all(item in line for item in expected) for line in candidates),
            f"{row.schematic}: no README row carries {expected}; got {candidates}",
        )

    def test_readme_lists_every_device_of_both_variants(self):
        for variant in en.VARIANTS:
            for row in en.device_rows(self_netlist(variant)):
                self.assert_row_documents(row)

    def test_readme_lists_every_design_parameter(self):
        for variant in en.VARIANTS:
            params = en.committed_params(self_netlist(variant))
            env = en.nominal_env(params)
            for name, expr in params:
                rows = [line for line in self.lines if line.startswith(f"| `{name}` |")]
                self.assertTrue(rows, f"{name}: no README parameter row")
                self.assertTrue(
                    any(
                        f"`{expr}`" in line and en.format_spice(env[name]) in line
                        for line in rows
                    ),
                    f"{name}: README row lacks `{expr}` / {en.format_spice(env[name])}: {rows}",
                )

    def test_readme_names_both_netlist_files_and_the_generator(self):
        for path in en.NETLIST_FILES:
            self.assertIn(path.name, self.readme)
        self.assertIn("design/export_netlist.py", self.readme)

    def test_readme_says_which_variant_matches_the_layout(self):
        paragraphs = re.split(r"\n\s*\n", self.readme)
        self.assertTrue(
            any(
                "vco_core_supply_load.spice" in p and re.search(r"\b(GDS|layout)\b", p)
                for p in paragraphs
            )
        )
        self.assertTrue(
            any(
                "vco_core_pfet_fingers.spice" in p and re.search(r"\b(GDS|layout)\b", p)
                for p in paragraphs
            )
        )

    def test_upstream_bias_mirror_claim_holds(self):
        """The README says the testbench's mirror inputs share M5's and M8's sizing."""
        export = en.parse_export(RAW_FIXTURE, TB_SCH)
        self.assertEqual(en.mirror_inputs(export), {"XM1": "XM5", "XM2": "XM8"})


if __name__ == "__main__":
    unittest.main()
