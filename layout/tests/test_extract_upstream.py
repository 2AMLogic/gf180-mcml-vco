#!/usr/bin/env python3
"""Tests for layout/extract_upstream.py.

Run from the repository root with

    python3 -m unittest discover -s layout/tests -v

Nothing here needs klt, the PDK or ngspice. The pure parts -- reading a
``klt extract`` netlist, renaming it for ngspice, building the LVS reference
and request, deriving the bench's stress block, verifying a committed set --
run against the files committed under ``layout/upstream-extraction/``, so a
change to any of them that the script would not reproduce fails here.
The one test that reads the GDS itself, the loop nodes' islands, needs the
KLayout module of the pinned install and is skipped without it.
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "layout"))
sys.path.insert(0, str(REPO_ROOT / "sim"))

import extract_upstream as x  # noqa: E402
from harness import stress as stress_mod  # noqa: E402

OUT = REPO_ROOT / x.OUT_DIR
MANIFEST = json.loads((OUT / x.MANIFEST_NAME).read_text())
PEX = REPO_ROOT / MANIFEST["reports"]["pex.spice"]
DUT = (OUT / x.DUT_NAME).read_text()
NAMES = json.loads((OUT / x.NAMES_NAME).read_text())


class ReadCardsTests(unittest.TestCase):
    def test_continuation_lines_join_and_a_comment_attaches_to_the_card_after_it(self):
        cards = x.read_cards(
            "* a header\n.SUBCKT top a\n+ b\n* device instance $1 r0 *1 1.5,2 nfet\nX$1 a b c d nfet\n\n"
        )
        self.assertEqual([c.text for c in cards], [".SUBCKT top a b", "X$1 a b c d nfet"])
        self.assertEqual(cards[0].comment, "* a header")
        self.assertEqual(cards[1].comment, "* device instance $1 r0 *1 1.5,2 nfet")

    def test_a_continuation_with_no_card_before_it_is_refused(self):
        with self.assertRaises(x.ExtractionError):
            x.read_cards("+ b\n")


class NetNameTests(unittest.TestCase):
    def test_the_rules(self):
        cases = {
            r"\$13": "net_13",
            r"\$13__t0": "net_13__t0",
            "out_n$1": "out_n_1",
            "out_n__t02": "out_n__t02",
            "clk__par": "clk__par",
            "ua[6]": "ua_6_",
            "ua[6]__par": "ua_6___par",
            "GND|VGND|uo_out[0]": "GND",
            "VDD|VDPWR__t1": "VDD__t1",
            "ua[1]|vco_tail_bias": "tail_bias",
            "clk_0_n|ua[2]__t0": "clk_0_n__t0",
        }
        for original, renamed in cases.items():
            with self.subTest(original):
                self.assertEqual(x.net_name(original), renamed)

    def test_a_device_instance_is_xmn_and_anything_else_is_sanitised(self):
        self.assertEqual(x.instance_name("X$7"), "XM7")
        self.assertEqual(x.instance_name("Rout_n_t0"), "Rout_n_t0")
        self.assertEqual(x.instance_name("R$a|b"), "R_a_b")


class RenameTests(unittest.TestCase):
    def test_the_committed_dut_and_name_map_are_what_the_script_derives(self):
        dut, names = x.dut_files(PEX, MANIFEST["reports"]["pex.spice"])
        self.assertEqual(dut, DUT)
        self.assertEqual(names, (OUT / x.NAMES_NAME).read_text())

    def test_the_dut_is_the_extracted_circuit_card_for_card(self):
        source = x.read_cards(PEX.read_text())
        renamed = x.read_cards(DUT)
        devices = [c for c in source if c.tokens[0].startswith("X")]
        parasitics = [c for c in source if c.tokens[0].startswith(("R", "C"))]
        self.assertEqual((len(devices), len(parasitics)), (68, 353))
        self.assertEqual(sum(1 for c in renamed if c.tokens[0].startswith("XM")), 68)
        self.assertEqual(sum(1 for c in renamed if c.tokens[0].startswith(("R", "C"))), 353)
        self.assertEqual(sum(1 for c in renamed if c.tokens[0].startswith("Ccc")), 30)
        self.assertEqual(sum(1 for c in renamed if c.tokens[0].startswith("R")), 278)
        # every card keeps its model and its parameters; only the names differ
        for before, after in zip(devices, (c for c in renamed if c.tokens[0].startswith("XM")), strict=True):
            model = next(t for t in before.tokens if t in x.DEVICE_MODELS)
            self.assertEqual(
                before.tokens[before.tokens.index(model):],
                after.tokens[after.tokens.index(model):],
            )
        names = [t for c in renamed if c.tokens[0].startswith(("R", "C")) for t in c.tokens[:3]]
        names += [t for c in renamed if c.tokens[0].startswith("XM") for t in c.tokens[:5]]
        self.assertTrue(all(re.fullmatch(r"[A-Za-z0-9_]+", t) for t in names), [t for t in names if not re.fullmatch(r"[A-Za-z0-9_]+", t)])
        body = "\n".join(line for line in DUT.splitlines() if not line.startswith("*"))
        self.assertNotIn("$", body)
        self.assertNotIn("|", body)

    def test_the_dut_has_no_directive_the_harness_forbids_and_no_parameters(self):
        forbidden = {".control", ".endc", ".end", ".lib", ".temp", ".include", ".param"}
        words = {c.tokens[0].lower() for c in x.read_cards(DUT)}
        self.assertFalse(words & forbidden)

    def test_the_pin_order_in_the_header_is_the_subckt_s(self):
        header = next(c for c in x.read_cards(DUT) if c.tokens[0] == ".SUBCKT")
        self.assertEqual(header.tokens[1], x.TOP)
        self.assertEqual(len(header.tokens) - 2, 37)
        self.assertEqual(NAMES["pin_order"], list(header.tokens[2:]))
        for name in ("GND", "VDD", "clk_0_n", "clk_0_p", "clk_1_n", "clk_1_p", "takeoff_tail_bias", "tail_bias"):
            self.assertIn(name, header.tokens)

    def test_a_rename_that_would_merge_two_nets_is_refused(self):
        text = ".SUBCKT t a\nX$1 \\$1 a b 0 nfet_03v3 L=1U W=1U\nX$2 net_1 a b 0 nfet_03v3 L=1U W=1U\nR1 \\$1 0 1\nC2 net_1 0 1f\n.ENDS t\n"
        with self.assertRaises(x.ExtractionError) as caught:
            x.rename_netlist(text)
        self.assertIn("merge nets", str(caught.exception))

    def test_names_are_unique_under_ngspice_case_folding(self):
        with self.assertRaisesRegex(x.ExtractionError, "merge nets"):
            x.rename_netlist(".SUBCKT t clk_3 CLK-3\n.ENDS t\n")
        for other in ("RCLK_3_t0", "Rclk_3_t0"):
            with self.subTest(other=other), self.assertRaisesRegex(x.ExtractionError, "duplicate ngspice instance"):
                x.rename_netlist(f".SUBCKT t a b\nRclk_3_t0 a b 1\n{other} a b 2\n.ENDS t\n")

    def test_a_device_card_naming_no_known_model_is_refused(self):
        with self.assertRaises(x.ExtractionError):
            x.rename_netlist(".SUBCKT t a\nX$1 a b c d some_model L=1U\n.ENDS t\n")


class LvsReferenceTests(unittest.TestCase):
    def setUp(self):
        self.ring = (REPO_ROOT / x.RING_NETLIST).read_text()
        self.reference = (OUT / x.REFERENCE_NAME).read_text()

    def test_the_committed_reference_is_what_the_committed_ring_netlist_builds(self):
        self.assertEqual(x.lvs_reference(self.ring), self.reference)

    def test_every_size_is_a_literal_and_nothing_is_a_parameter(self):
        cards = x.read_cards(self.reference)
        self.assertFalse(any(c.tokens[0].lower() == ".param" for c in cards))
        self.assertNotIn("'", "\n".join(c.text for c in cards))
        for literal in ("L=0.28U W=6U nf=2", "L=0.28U W=4U nf=1", "L=1U W=50U nf=6",
                        "L=0.28U W=0.6U nf=1", "L=1U W=5U nf=1",
                        "r_length=4U r_width=1U", "r_length=40U r_width=1U"):
            self.assertIn(literal, self.reference)

    def test_the_mirrors_are_the_ring_s_own_tail_devices_diode_connected(self):
        self.assertIn("XM1 vco_tail_bias vco_tail_bias GND GND nfet_03v3 L=1U W=50U nf=6", self.reference)
        self.assertIn("XM2 vco_takeoff_tail_bias vco_takeoff_tail_bias GND GND nfet_03v3 L=1U W=5U nf=1", self.reference)

    def test_the_top_circuit_has_the_tile_s_eight_pins_and_the_ring_on_them(self):
        top = next(c for c in x.read_cards(self.reference) if c.tokens[1] == x.REFERENCE_TOP)
        self.assertEqual(list(top.tokens[2:]), list(x.DECLARED_PINS))
        self.assertIn(
            "X1 VDD GND vco_tail_bias vco_takeoff_tail_bias clk_0_p clk_1_p clk_0_n clk_1_n vco_core_ring_supply_load",
            self.reference.splitlines(),
        )

    def test_a_ring_netlist_without_the_tail_devices_is_refused(self):
        broken = self.ring.replace("XM5 net1 tail_bias VSS VSS", "XM5 net1 other VSS VSS")
        with self.assertRaises(x.en.ExportError):
            x.lvs_reference(broken)

    def test_the_request_declares_the_pins_anchors_them_and_combines_devices(self):
        request = x.lvs_request("../../upstream/gds/tt_um_mcml_vco.gds", x.REFERENCE_NAME)
        self.assertEqual(request, json.loads((OUT / x.REQUEST_NAME).read_text()))
        self.assertEqual(request["layout"]["declared_pins"], list(x.DECLARED_PINS))
        self.assertEqual(request["reference"]["form"], "subckt-call")
        self.assertTrue(request["options"]["combine_devices"])
        self.assertTrue(request["options"]["flatten_reference"])
        self.assertNotIn("keep_extracted", request["options"])


class StressBlockTests(unittest.TestCase):
    def test_the_bench_manifest_s_stress_block_is_what_the_dut_derives(self):
        manifest = json.loads((REPO_ROOT / x.BENCH_MANIFEST).read_text())
        self.assertEqual(x.stress_devices(DUT), manifest["stress"]["devices"])

    def test_every_device_is_monitored_once_with_names_the_harness_accepts(self):
        devices = x.stress_devices(DUT)
        self.assertEqual(len(devices), 68)
        self.assertEqual(len({d["name"] for d in devices}), 68)
        self.assertEqual(sorted(d["model"] for d in devices).count("nfet_03v3"), 52)
        self.assertEqual(sum(1 for d in devices if d["model"] == "ppolyf_u_1k"), 16)
        parsed = stress_mod.parse_stress({"stress": {"devices": devices}, "analyses": ["tran 1p 41n 0 1p"],
                                           "options": ["savecurrents"]}, Path("tb.json"))
        self.assertEqual(len(parsed.devices), 68)
        for device in devices:
            self.assertTrue(stress_mod._OUTPUT_RE.match(device["name"]))
            self.assertTrue(all(stress_mod._NODE_RE.match(t) for t in device["terminals"]))
            self.assertTrue(all(t.startswith(f"{x.DUT_INSTANCE.lower()}.") for t in device["terminals"]))
            if device["model"] == "ppolyf_u_1k":
                self.assertEqual(device["width_um"], 1.0)
                self.assertEqual(device["current_vector"], f"@r.{x.DUT_INSTANCE.lower()}.{device['name']}.rt1[i]")

    def test_the_tied_off_devices_say_so_and_the_two_stages_are_found(self):
        devices = x.stress_devices(DUT)
        roles = [d["role"] for d in devices]
        self.assertEqual(sum("gate and source at ground" in r for r in roles), 6)
        self.assertEqual(sum("both ends at ground" in r for r in roles), 4)
        self.assertEqual(sum(r.startswith("stage 1") for r in roles), 34)
        self.assertEqual(sum(r.startswith("stage 2") for r in roles), 34)


class VerifyTests(unittest.TestCase):
    def test_the_committed_set_is_consistent(self):
        self.assertEqual(x.verify(OUT, with_tools=False), [])

    def test_a_tampered_artifact_or_a_stale_derived_file_is_reported(self):
        # a copy of the manifest beside copies of the derived files, under
        # layout/ so that the request's relative paths resolve the same way
        with tempfile.TemporaryDirectory(dir=REPO_ROOT / "layout") as tmp:
            out = Path(tmp)
            shutil.copy(OUT / x.MANIFEST_NAME, out / x.MANIFEST_NAME)
            for name in (x.DUT_NAME, x.NAMES_NAME, x.REFERENCE_NAME, x.REQUEST_NAME):
                shutil.copy(OUT / name, out / name)
            self.assertEqual(x.verify(out, with_tools=False), [])
            (out / x.DUT_NAME).write_text(DUT + "Rextra 0 0 1\n")
            problems = x.verify(out, with_tools=False)
            self.assertEqual(len(problems), 1)
            self.assertIn(x.DUT_NAME, problems[0])
            shutil.copy(OUT / x.DUT_NAME, out / x.DUT_NAME)
            manifest = json.loads((out / x.MANIFEST_NAME).read_text())
            manifest["artifacts"][MANIFEST["reports"]["lvs.json"]] = "0" * 64
            (out / x.MANIFEST_NAME).write_text(json.dumps(manifest))
            problems = x.verify(out, with_tools=False)
            self.assertEqual(len(problems), 1)
            self.assertIn("sha256 differs", problems[0])

    def test_a_changed_input_is_reported(self):
        with tempfile.TemporaryDirectory(dir=REPO_ROOT / "layout") as tmp:
            copied = Path(tmp)
            shutil.copytree(OUT, copied, dirs_exist_ok=True)
            manifest = json.loads((copied / x.MANIFEST_NAME).read_text())
            manifest["inputs"][x.GDS.as_posix()] = "f" * 64
            (copied / x.MANIFEST_NAME).write_text(json.dumps(manifest))
            problems = x.verify(copied, with_tools=False)
            self.assertTrue(any("changed since the reports were written" in p for p in problems))

    def test_a_pin_that_moved_since_the_reports_is_reported(self):
        with tempfile.TemporaryDirectory(dir=REPO_ROOT / "layout") as tmp:
            # a copy directly under layout/, so the request's relative paths
            # resolve as they do from layout/upstream-extraction/
            copied = Path(tmp)
            shutil.copytree(OUT, copied, dirs_exist_ok=True)
            manifest = json.loads((copied / x.MANIFEST_NAME).read_text())
            manifest["klt"]["klt_git_commit"] = "0" * 40
            (copied / x.MANIFEST_NAME).write_text(json.dumps(manifest))
            problems = x.verify(copied, with_tools=False)
            self.assertEqual(len(problems), 1)
            self.assertIn("re-run the flow at the pin", problems[0])

    def test_a_missing_manifest_is_one_problem(self):
        with tempfile.TemporaryDirectory(dir=REPO_ROOT / "layout") as tmp:
            problems = x.verify(Path(tmp), with_tools=False)
            self.assertEqual(len(problems), 1)
            self.assertIn("no manifest", problems[0])

    def test_a_derived_file_problem_names_the_directory_checked_not_the_default(self):
        # a copy directly under layout/, so the request's relative paths
        # resolve as they do from layout/upstream-extraction/
        corruptions = {
            x.REFERENCE_NAME: lambda text: text + "* corrupted\n",
            x.REQUEST_NAME: lambda text: json.dumps({**json.loads(text), "corrupted": True}),
            x.DUT_NAME: lambda text: text + "Rextra 0 0 1\n",
        }
        with tempfile.TemporaryDirectory(dir=REPO_ROOT / "layout") as tmp:
            copied = Path(tmp)
            shutil.copytree(OUT, copied, dirs_exist_ok=True)
            shown = copied.relative_to(REPO_ROOT).as_posix()
            for name, corrupt in corruptions.items():
                with self.subTest(name):
                    (copied / name).write_text(corrupt((OUT / name).read_text()))
                    stderr = io.StringIO()
                    with contextlib.redirect_stderr(stderr):
                        code = x.main(["--check", "--offline", "--out-dir", str(copied)])
                    shutil.copy(OUT / name, copied / name)
                    self.assertEqual(code, 1)
                    lines = stderr.getvalue().splitlines()
                    self.assertEqual(len(lines), 1, lines)
                    self.assertTrue(lines[0].startswith(f"layout/extract_upstream.py: {shown}/{name}: "), lines[0])
                    self.assertNotIn(f"{x.OUT_DIR.as_posix()}/{name}: ", lines[0])

    def test_a_directory_outside_the_repository_is_named_by_its_file_only(self):
        # the system temporary directory: outside the repository, so the
        # request's relative path to the GDS differs as well
        with tempfile.TemporaryDirectory() as tmp:
            copied = Path(tmp)
            shutil.copytree(OUT, copied, dirs_exist_ok=True)
            (copied / x.REFERENCE_NAME).write_text((OUT / x.REFERENCE_NAME).read_text() + "* corrupted\n")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = x.main(["--check", "--offline", "--out-dir", str(copied)])
            self.assertEqual(code, 1)
            self.assertEqual(stderr.getvalue().splitlines(), [
                f"layout/extract_upstream.py: {x.REFERENCE_NAME}: not what {x.RING_NETLIST.as_posix()} builds",
                f"layout/extract_upstream.py: {x.REQUEST_NAME}: not the request the script builds",
            ])


class ManifestTests(unittest.TestCase):
    def test_the_manifest_records_the_pin_the_inputs_and_every_artifact_with_its_hash(self):
        self.assertEqual(MANIFEST["klt"]["klt_git_commit"], "046ba74652fc096bd97071fc3237f7159dd40183")
        self.assertEqual(MANIFEST["klt"]["required_commands"], ["drc", "extract", "lvs"])
        self.assertEqual(set(MANIFEST["inputs"]), {x.GDS.as_posix(), x.RING_NETLIST.as_posix()})
        self.assertEqual(set(MANIFEST["reports"]), set(x.KINDS))
        self.assertEqual(MANIFEST["exit_codes"], {"drc": 0, "extract": 0, "pex": 0, "lvs": 3})
        self.assertEqual(len(MANIFEST["artifacts"]), 10)
        self.assertEqual(MANIFEST["summary"]["drc"], {"status": "clean", "violation_count": 0})
        self.assertEqual(MANIFEST["summary"]["lvs"]["status"], "mismatch")
        self.assertEqual(MANIFEST["summary"]["parasitics"]["cc_count"], 30)
        self.assertNotIn("/home/", json.dumps(MANIFEST))

    def test_no_report_carries_an_absolute_host_path(self):
        for kind in ("drc.json", "extract.json", "pex.json", "lvs.json"):
            text = (REPO_ROOT / MANIFEST["reports"][kind]).read_text()
            self.assertNotRegex(text, r'"[^"]*/(home|Users|tmp)/', kind)


try:
    import klayout  # noqa: F401

    HAS_KLAYOUT = True
except ImportError:
    HAS_KLAYOUT = False

#: The README's table of the eight islands: label, position, metal-1 bbox,
#: and whether a via-2 and a metal-3 lie over the island.
ISLANDS = [
    ("out_n", 165.66, 23.42, [165.365, 22.93, 168.36, 24.01], True, True),
    ("out_p", 165.66, 25.02, [165.365, 24.43, 168.36, 25.51], True, True),
    ("out_p", 165.66, 31.71, [165.365, 31.22, 168.36, 32.3], True, True),
    ("out_n", 165.66, 33.31, [165.365, 32.72, 168.36, 33.8], True, True),
    ("out_n", 220.84, 23.42, [218.14, 22.93, 221.135, 24.01], False, False),
    ("out_p", 220.84, 25.02, [218.14, 24.43, 221.135, 25.51], False, False),
    ("out_p", 220.84, 31.71, [218.14, 31.22, 221.135, 32.3], False, False),
    ("out_n", 220.84, 33.31, [218.14, 32.72, 221.135, 33.8], False, False),
]


@unittest.skipUnless(HAS_KLAYOUT, "the klayout module of the pinned install is required")
class IslandTests(unittest.TestCase):
    """The loop nodes' islands, read from the GDS by layout/extract_upstream.py --islands."""

    def test_the_eight_loop_node_labels_sit_on_metal_1_that_no_via_lifts_off(self):
        found = x.islands()
        rows = sorted((i["label"], *i["at_um"], i["met1_bbox_um"],
                       i["via2_over_island"], i["met3_over_island"]) for i in found)
        self.assertEqual(rows, sorted(ISLANDS))
        for island in found:
            self.assertEqual(island["via1_on_island"], 0)
            self.assertEqual(island["contact_on_island"], 3)
            self.assertTrue(island["met2_over_island"])
            self.assertEqual(island["connected"]["via1"], 0)
            self.assertEqual(island["connected"]["met2"], 0)
            self.assertEqual(len(island["labels_on_net"]), 1)
            self.assertEqual(island["labels_on_net"][0].split("@")[0], island["label"])


if __name__ == "__main__":
    unittest.main()
