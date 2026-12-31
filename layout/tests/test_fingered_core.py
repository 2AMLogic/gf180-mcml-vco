"""The fingered ring's router height and LVS reference (issue #120)."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path

LAYOUT = Path(__file__).resolve().parents[1]
HAS_KLAYOUT = importlib.util.find_spec("klayout") is not None


@unittest.skipUnless(HAS_KLAYOUT, "needs the klayout module")
class FingeredCoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(LAYOUT))
        import draw_fingered_core
        import verify_fingered_core
        cls.draw, cls.verify = draw_fingered_core, verify_fingered_core
        cls.netlist = verify_fingered_core.NETLIST.read_text()

    def test_a_long_resistor_does_not_set_the_row_height(self):
        items = [("mos", "n", 5.0, 0.28, [], []), ("res", 1.5, 24.0, "a", "b")]
        self.assertEqual(self.draw.row_height(items), 5.0)

    def test_the_committed_reference_is_read_from_the_netlist(self):
        committed = (LAYOUT / "fingered-core" / "lvs-reference.spice").read_text()
        self.assertEqual(self.verify.reference(self.netlist), committed)

    def test_a_schematic_change_reaches_the_reference(self):
        changes = [
            ("XM1 out_n in_p ", "XM1 out_n in_n "),
            (".param vco_load_r=1.6k", ".param vco_load_r=4k"),
        ]
        for old, new in changes:
            with self.subTest(change=new):
                self.assertIn(old, self.netlist)
                self.assertNotEqual(self.verify.reference(self.netlist.replace(old, new)),
                                    self.verify.reference(self.netlist))

    def test_a_rewired_bit_binding_reaches_the_reference(self):
        card = next(c for c in self.netlist.splitlines() if c.startswith("x1 "))
        rewired = card.replace("vco_load_pfet_bit_0={vco_load_pfet_bit_0}",
                               "vco_load_pfet_bit_0={vco_load_pfet_bit_4}")
        self.assertNotEqual(rewired, card)
        committed = self.verify.reference(self.netlist).splitlines()
        changed = self.verify.reference(self.netlist.replace(card, rewired)).splitlines()
        differing = [(a.split(), b.split()) for a, b in zip(committed, changed, strict=True) if a != b]
        self.assertEqual(sorted(a[0] for a, _ in differing), ["XM14a", "XM9a"])
        for old, new in differing:
            self.assertEqual((old[2], new[2]), ("b0", "b4"))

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
        }
        for name, (old, new) in changes.items():
            with self.subTest(change=name):
                self.assertIn(old, self.netlist)
                with self.assertRaises(ValueError):
                    self.verify.reference(self.netlist.replace(old, new, 1))

    def test_an_uppercase_scale_suffix_is_read(self):
        changed = self.netlist.replace("L=0.28u ", "L=0.28U ")
        self.assertNotEqual(changed, self.netlist)
        self.assertEqual(self.verify.reference(changed), self.verify.reference(self.netlist))

    def test_every_manifest_entry_resolves_and_matches(self):
        for out in (self.verify.OUT, self.verify.OUT / "rev1"):
            with self.subTest(out=out.name):
                self.assertEqual(self.verify.manifest_problems(out), [])

    def test_the_manifest_lists_the_artifacts_of_its_own_run(self):
        manifest = json.loads((self.verify.OUT / "manifest.json").read_text())
        files = self.verify.run_files(self.verify.OUT, manifest["tag"])
        self.assertEqual(sorted(manifest["sha256"]), [p.name for p in files])

    def test_lvs_compares_resistor_dimensions(self):
        self.assertEqual(self.verify.request()["options"]["compare_parameters"], {"ppolyf_u_1k": ["L", "W"]})


if __name__ == "__main__":
    unittest.main()
