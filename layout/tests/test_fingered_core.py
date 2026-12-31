"""The fingered ring's router height and LVS reference (issue #120)."""

import importlib.util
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

    def test_lvs_compares_resistor_dimensions(self):
        self.assertEqual(self.verify.request()["options"]["compare_parameters"], {"ppolyf_u_1k": ["L", "W"]})


if __name__ == "__main__":
    unittest.main()
