#!/usr/bin/env python3
"""Unit tests for the loader's ``dut`` key and ``derive`` hook: a committed
DUT netlist composed ahead of the bench fragment, frozen and snapshotted
with it. No PDK and no ngspice required.

    python3 -m unittest sim/tests/test_testbench.py -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import ExperimentFixture, fake_pdk  # noqa: E402
from harness import corners, report, runner, testbench  # noqa: E402

POINT = corners.PvtPoint(corners.CORNERS["ss_res_max"], 25.0, 3.3)


def manifest(**overrides) -> dict:
    base = {
        "netlist": "x.spice",
        "analyses": ["op"],
        "measure": {"vout": "v(a)"},
        "checks": {"vout": {"min": 0}},
        "params": {"i_tail": "128u", "load_code": 30},
    }
    base.update(overrides)
    return base


class DutCompositionTests(ExperimentFixture):
    def deck(self, tb):
        return runner.compose_deck(tb, fake_pdk(self.root / "pdk"), POINT)

    def test_dut_files_are_composed_after_the_models_ahead_of_the_fragment(self):
        tb = self.load(manifest(dut=["design/netlist/a.spice", "design/netlist/b.spice"]),
                       fragment="XDUT a b dut\n")
        deck = self.deck(tb)
        models = deck.index(".lib ")
        first = deck.index(f'.include "{tb.dut[0]}"')
        second = deck.index(f'.include "{tb.dut[1]}"')
        fragment = deck.index(f'.include "{tb.netlist}"')
        self.assertLess(models, first)
        self.assertLess(first, second)
        self.assertLess(second, fragment)

    def test_no_dut_means_no_extra_include(self):
        tb = self.load(manifest())
        self.assertEqual(tb.dut, ())
        self.assertEqual(self.deck(tb).count(".include"), 2)  # design include + fragment

    def test_freeze_copies_the_dut_beside_the_fragment_and_decks_use_the_copies(self):
        tb = self.load(manifest(dut=["design/netlist/a.spice"]))
        frozen = testbench.freeze(tb, self.root / "frozen")
        self.assertEqual(sorted(p.name for p in frozen.iterdir()),
                         ["a.spice", "tb.json", "x.spice"])
        self.assertEqual([p.parent for p in tb.dut_paths], [frozen])
        self.assertEqual(tb.include_path.parent, frozen)
        self.assertIn(f'.include "{frozen / "a.spice"}"', self.deck(tb))
        self.assertNotIn(f'.include "{self.root / "design" / "netlist" / "a.spice"}"', self.deck(tb))

    def test_freeze_refuses_a_dut_named_like_the_fragment(self):
        """The loader refuses this pair at load; freeze guards it again for a
        hand-built Testbench, because both copies land in one directory."""
        fragment = self.write("x.spice", "XDUT a b dut\n")
        twin = self.write_dut("design/netlist/x.spice")
        tb = testbench.Testbench(directory=self.tb_dir, name="x", netlist=fragment, dut=(twin,))
        with self.assertRaisesRegex(OSError, r"share a file\s+name"):
            testbench.freeze(tb, self.root / "frozen")

    def test_snapshot_holds_every_file_behind_its_sha256(self):
        tb = self.load(manifest(dut=["design/netlist/a.spice"]), fragment="XDUT a b dut\n")
        path = report.write_netlist_snapshot(tb, tb.experiment_dir, "20260101-000000-abcdef0")
        text = path.read_text()
        dut_sha = tb.dut_sha256()[0]
        self.assertLess(text.index("DUT netlist          : design/netlist/a.spice"),
                        text.index("testbench fragment   : sim/an-experiment/testbench/x.spice"))
        self.assertIn(f"sha256               : {dut_sha}", text)
        self.assertIn(f"sha256               : {tb.netlist_sha256}", text)
        self.assertIn(".subckt dut a b", text)
        self.assertIn("XDUT a b dut", text)
        with self.assertRaises(report.RecordExists):
            report.write_netlist_snapshot(tb, tb.experiment_dir, "20260101-000000-abcdef0")

    def test_provenance_names_the_dut_its_hash_the_parameters_and_the_analysis(self):
        tb = self.load(manifest(dut=["design/netlist/a.spice"]))
        prov = tb.provenance()
        self.assertEqual(prov["dut"], [{"path": "design/netlist/a.spice", "sha256": tb.dut_sha256()[0]}])
        self.assertEqual(prov["params"], {"i_tail": "128u", "load_code": 30})
        self.assertEqual(prov["analyses"], ["op"])
        testbench.freeze(tb, tb.experiment_dir / "frozen")
        self.assertEqual(tb.provenance()["frozen_dut"], ["frozen/a.spice"])


class DutRefusalTests(ExperimentFixture):
    def attempt(self, dut):
        """Load a bench naming ``dut``; files are never created on its behalf."""
        self.write("x.spice", "XDUT a b dut\n")
        self.write_manifest(manifest(dut=dut))
        return testbench.load(self.tb_dir)

    def test_each_malformed_dut_is_refused_with_its_reason(self):
        self.write_dut("design/netlist/a.spice")
        self.write_dut("design/other/a.spice")
        self.write_dut("design/netlist/x.spice")
        cases = {
            "absolute": (["/etc/passwd"], "repository-relative"),
            "escapes": (["../outside.spice"], "escapes the repository"),
            "missing file": (["design/netlist/none.spice"], "does not name a file"),
            "directory": (["design/netlist"], "does not name a file"),
            "not a list": ("design/netlist/a.spice", "JSON array"),
            "empty": ([], "'dut' is empty"),
            "blank entry": (["  "], "non-blank string"),
            "number entry": ([1], "non-blank string"),
            "same basename": (["design/netlist/a.spice", "design/other/a.spice"], "share the file name"),
            "fragment's basename": (["design/netlist/x.spice"], r"share a\s+file name"),
        }
        for label, (dut, message) in cases.items():
            # a bad path raises FileNotFoundError, a bad shape ValueError
            with self.subTest(case=label), self.assertRaisesRegex((ValueError, OSError), message):
                self.attempt(dut)

    def test_dut_holds_the_fragment_discipline(self):
        body = ".subckt dut a b\n{}\n.ends dut\n"
        top_level = "{}\n.subckt dut a b\nR1 a b 1k\n.ends dut\n"
        cases = {
            "relative include": (body.format(".include 'cells.spice'"), "self-contained"),
            "library": (body.format(".lib 'models' typical"), "self-contained"),
            "temperature": (body.format(".temp 27"), "self-contained"),
            "control block": (body.format(".control\nquit\n.endc"), "self-contained"),
            "end": (body.format(".end"), "self-contained"),
            "reserved PVT param": (top_level.format(".param vdd_val=3.0"),
                                   "harness-owned PVT parameters"),
        }
        for label, (text, message) in cases.items():
            with self.subTest(case=label):
                self.write_dut("design/netlist/d.spice", text)
                with self.assertRaisesRegex(ValueError, f"dut 'd\\.spice'.*{message}"):
                    self.attempt(["design/netlist/d.spice"])

    def test_subcircuit_local_parameters_are_fine_in_a_dut(self):
        self.write_dut("design/netlist/d.spice",
                       ".subckt dut a b vdd_val=3.0\n.param ratio='vdd_val/2'\nR1 a b 1k\n.ends dut\n")
        self.assertEqual(len(self.attempt(["design/netlist/d.spice"]).dut), 1)


class DeriveHookTests(ExperimentFixture):
    def test_the_hook_may_fill_an_empty_measure(self):
        def derive(manifest, path):
            manifest["measure"] = {"vout": "v(a)", "extra": "1"}

        self.write("x.spice", "V1 a 0 1\n")
        self.write_manifest({"netlist": "x.spice", "measure": {}, "checks": {"vout": {"min": 0}}})
        tb = testbench.load(self.tb_dir, derive=derive)
        self.assertEqual(tb.measure, {"vout": "v(a)", "extra": "1"})

    def test_without_the_hook_an_empty_measure_is_still_refused(self):
        self.write("x.spice", "V1 a 0 1\n")
        self.write_manifest({"netlist": "x.spice", "measure": {}})
        with self.assertRaisesRegex(ValueError, "at least one measurement"):
            testbench.load(self.tb_dir)

    def test_a_hook_cannot_smuggle_a_bad_measurement_name_past_validation(self):
        self.write("x.spice", "V1 a 0 1\n")
        self.write_manifest({"netlist": "x.spice", "checks": {"vout": {"min": 0}}})
        with self.assertRaisesRegex(ValueError, "must be lower case"):
            testbench.load(self.tb_dir, derive=lambda m, p: m.update(measure={"Vout": "v(a)"}))

    def test_the_manifest_hash_is_of_the_file_as_written(self):
        import hashlib

        def derive(manifest, path):
            manifest["measure"] = {"vout": "v(a)"}

        self.write("x.spice", "V1 a 0 1\n")
        path = self.write_manifest({"netlist": "x.spice", "checks": {"vout": {"min": 0}}})
        tb = testbench.load(self.tb_dir, derive=derive)
        self.assertEqual(tb.manifest_sha256, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
