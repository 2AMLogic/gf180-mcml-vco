"""The fingered ring's router height and LVS reference (issue #120)."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAYOUT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAYOUT))
import verify_fingered_core as verify

HAS_KLAYOUT = importlib.util.find_spec("klayout") is not None


class FingeredCoreTests(unittest.TestCase):
    netlist = verify.NETLIST.read_text()

    @unittest.skipUnless(HAS_KLAYOUT, "drawing needs the klayout module")
    def test_a_long_resistor_does_not_set_the_row_height(self):
        import draw_fingered_core

        items = [("mos", "n", 5.0, 0.28, [], []), ("res", 1.5, 24.0, "a", "b")]
        self.assertEqual(draw_fingered_core.row_height(items), 5.0)

    def test_the_committed_reference_is_read_from_the_netlist(self):
        committed = (LAYOUT / "fingered-core" / "lvs-reference.spice").read_text()
        self.assertEqual(verify.reference(self.netlist), committed)

    def test_a_schematic_change_reaches_the_reference(self):
        changes = [
            ("XM1 out_n in_p ", "XM1 out_n in_n "),
            (".param vco_load_r=1.6k", ".param vco_load_r=4k"),
        ]
        for old, new in changes:
            with self.subTest(change=new):
                self.assertIn(old, self.netlist)
                self.assertNotEqual(verify.reference(self.netlist.replace(old, new)),
                                    verify.reference(self.netlist))

    def test_a_rewired_bit_binding_reaches_the_reference(self):
        card = next(c for c in self.netlist.splitlines() if c.startswith("x1 "))
        rewired = card.replace("vco_load_pfet_bit_0={vco_load_pfet_bit_0}",
                               "vco_load_pfet_bit_0={vco_load_pfet_bit_4}")
        self.assertNotEqual(rewired, card)
        committed = verify.reference(self.netlist).splitlines()
        changed = verify.reference(self.netlist.replace(card, rewired)).splitlines()
        differing = [(a.split(), b.split()) for a, b in zip(committed, changed, strict=True) if a != b]
        self.assertEqual(len(differing), 1)
        old, new = differing[0]
        self.assertEqual(old[0], "x1")
        self.assertEqual(old[-6:-1], ["b0", "b1", "b2", "b3", "b4"])
        self.assertEqual(new, [*old[:-6], "b4", *old[-5:]])

    def test_distinct_local_nodes_survive_translation(self):
        changed = self.netlist.replace("XM1 out_n in_p net1", "XM1 out_n in_p n1")
        lines = verify.reference(changed).splitlines()
        self.assertIn("XM1 out_n in_p n1 VSS nfet_03v3 L=0.28U W=6U nf=1", lines)
        self.assertIn("XM3 out_n out_p net1 VSS nfet_03v3 L=0.28U W=4U nf=1", lines)

    def test_ring_formals_must_match_the_fixed_positional_interface(self):
        for ports in ("clk_2 pad_3", "clk_3 clk_2", "clk_2 clk_2", "clk_2"):
            with self.subTest(ports=ports):
                changed = self.netlist.replace("clk_2 clk_3 params:", ports + " params:")
                with self.assertRaisesRegex(ValueError, "port"):
                    verify.reference(changed)

    def test_scoped_sizing_parameters_are_rejected_in_either_subcircuit(self):
        for header in (line for line in self.netlist.splitlines() if line.startswith(".subckt ")):
            with self.subTest(block=header.split()[1]):
                changed = self.netlist.replace(header, header + " vco_load_l=6u")
                with self.assertRaisesRegex(ValueError, "bit defaults"):
                    verify.reference(changed)

    def test_what_the_reference_cannot_represent_is_rejected(self):
        first = "vco_load_pfet_bit_0={vco_load_pfet_bit_0}"
        xm1 = next(c for c in self.netlist.splitlines() if c.startswith("XM1 "))
        changes = {
            "multiplicity": (xm1, xm1.replace(" m=1", " m=2")),
            "unknown device parameter": (xm1, xm1 + " par=2"),
            "constant bit": (first, "vco_load_pfet_bit_0=1"),
            "missing bit": (first, ""),
            "other element": (xm1, xm1 + "\nR9 out_n out_p 100"),
            "other source": ("E1 net8 VSS VDD VSS", "E1 net8 VSS VSS VDD"),
            "source on formal": ("E1 net8 ", "E1 out_n "),
            "swapped stage rails": ("x1 VSS VDD ", "x1 VDD VSS "),
            "ring net named like a promoted bit": ("x1 VSS VDD stage1_out_n", "x1 VSS VDD b0"),
        }
        for name, (old, new) in changes.items():
            with self.subTest(change=name):
                self.assertIn(old, self.netlist)
                with self.assertRaises(ValueError):
                    verify.reference(self.netlist.replace(old, new, 1))

    def test_an_uppercase_scale_suffix_is_read(self):
        changed = self.netlist.replace("L=0.28u ", "L=0.28U ")
        self.assertNotEqual(changed, self.netlist)
        self.assertEqual(verify.reference(changed), verify.reference(self.netlist))

    def test_every_manifest_entry_resolves_and_matches(self):
        for out in (verify.OUT, verify.OUT / "rev1", verify.OUT / "rev2-initial"):
            with self.subTest(out=out.name):
                manifest = json.loads((out / "manifest.json").read_text())
                files = verify.run_files(out, manifest["tag"])
                self.assertEqual(sorted(manifest["sha256"]), [p.name for p in files])
                self.assertEqual(verify.manifest_problems(out), [])

    def test_committed_request_checks_fixed_pins_and_resistor_dimensions(self):
        committed = json.loads((verify.OUT / "lvs-request.json").read_text())
        self.assertEqual(verify.request(), committed)
        options = committed["options"]
        self.assertIs(options["anchor_top_level_pins"], True)
        self.assertIs(options["strict_top_level_pin_count"], True)
        self.assertEqual(options["compare_parameters"], {"ppolyf_u_1k": ["L", "W"]})


@unittest.skipUnless(HAS_KLAYOUT and shutil.which(verify.eu.klt_command()), "needs klayout and klt lvs")
class FingeredCoreLVSTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        request = verify.request()
        self.gds = self.work / request["layout"]["file"]
        shutil.copyfile(verify.OUT / self.gds.name, self.gds)
        (self.work / "lvs-request.json").write_text(json.dumps(request))

    def run_lvs(self, netlist, expected_exit):
        (self.work / "lvs-reference.spice").write_text(verify.reference(netlist))
        klt = Path(shutil.which(verify.eu.klt_command())).resolve()
        run = subprocess.run([str(klt), "lvs", "lvs-request.json", "--format", "json"],
                             cwd=self.work, capture_output=True, text=True, timeout=60)
        self.assertEqual(run.returncode, expected_exit, run.stderr + run.stdout)
        return json.loads(run.stdout)

    def test_removing_only_the_clock_label_fails_pin_count(self):
        import klayout.db as db

        baseline = self.run_lvs(verify.NETLIST.read_text(), 0)
        self.assertEqual(baseline["counts"]["pins"], {"layout": 17, "reference": 17, "matched": 17})

        layout = db.Layout()
        layout.read(str(self.gds))
        labels = layout.top_cell().shapes(layout.layer(36, 10))
        clock = [s for s in labels.each() if s.is_text() and s.text.string == "clk_3"]
        self.assertEqual(len(clock), 1)
        clock[0].delete()
        layout.write(str(self.gds))

        report = self.run_lvs(verify.NETLIST.read_text(), 3)
        self.assertEqual(report["counts"]["pins"]["layout"], 16)
        self.assertIn("pin.count", [m["category"] for m in report["mismatches"]])

    def test_resizing_the_global_loop_load_fails_lvs(self):
        netlist = verify.NETLIST.read_text()
        changed = netlist.replace(".param vco_load_l='vco_load_r/1000 * vco_load_w'",
                                  ".param vco_load_l=6u")
        self.assertIn("XR1 out_n net3 VSS ppolyf_u_1k r_length=6U", verify.reference(changed))
        self.assertEqual(self.run_lvs(changed, 3)["status"], "mismatch")

    def test_rebinding_one_stage_bit_fails_lvs(self):
        netlist = verify.NETLIST.read_text()
        changed = netlist.replace("vco_load_pfet_bit_0={vco_load_pfet_bit_0}",
                                  "vco_load_pfet_bit_0={vco_load_pfet_bit_4}", 1)
        self.assertEqual(self.run_lvs(changed, 3)["status"], "mismatch")

    def test_severing_one_tail_connection_fails_lvs(self):
        changed = verify.NETLIST.read_text().replace("XM1 out_n in_p net1", "XM1 out_n in_p n1")
        report = self.run_lvs(changed, 3)
        self.assertEqual(report["status"], "mismatch")
        self.assertGreater(report["counts"]["nets"]["reference"], report["counts"]["nets"]["layout"])


if __name__ == "__main__":
    unittest.main()
