#!/usr/bin/env python3
"""Unit tests for the loader's ``dut`` key and ``derive`` hook: a committed
DUT netlist composed ahead of the bench fragment, frozen and snapshotted
with it. No PDK and no ngspice required.

    python3 -m unittest sim/tests/test_testbench.py -v
"""

from __future__ import annotations

import hashlib
import re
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
            # every refusal goes through resolve_repo_file as a ValueError
            with self.subTest(case=label), self.assertRaisesRegex(ValueError, message):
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


SWEEP = [
    {"name": "tail_current", "values": ["64u", "128u"]},
    {"name": "load_code", "values": [
        {"label": "0", "params": {"bit_0": 0, "bit_1": "0"}},
        {"label": "1", "params": {"bit_0": 1, "bit_1": 0}},
    ]},
]


class SweepManifestTests(ExperimentFixture):
    """The ``sweep`` key: design-parameter axes crossed with the PVT grid."""

    def attempt(self, sweep, **overrides):
        data = manifest(**overrides)
        if sweep is not None:
            data["sweep"] = sweep
        self.write("x.spice", "XDUT a b dut\n")
        self.write_manifest(data)
        return testbench.load(self.tb_dir)

    def test_axes_load_with_their_levels_and_what_each_level_assigns(self):
        sweep = self.attempt(SWEEP).sweep
        self.assertEqual([axis.name for axis in sweep], ["tail_current", "load_code"])
        tail, code = sweep
        self.assertEqual(tail.labels, ("64u", "128u"))
        self.assertEqual(tail.values[1].params, (("tail_current", "128u"),))
        self.assertEqual(code.labels, ("0", "1"))
        self.assertEqual(code.values[1].params, (("bit_0", "1"), ("bit_1", "0")))  # numbers as text
        self.assertEqual(code.param_names, ("bit_0", "bit_1"))

    def test_absent_means_no_sweep(self):
        self.assertEqual(self.attempt(None).sweep, ())

    def test_a_number_level_is_its_own_label_and_value(self):
        (axis,) = self.attempt([{"name": "offset", "values": [-0.5, "1e-3"]}]).sweep
        self.assertEqual(axis.labels, ("-0.5", "1e-3"))
        self.assertEqual(axis.values[0].params, (("offset", "-0.5"),))

    def test_each_malformed_sweep_is_refused_with_its_place(self):
        good = SWEEP[0]["values"]
        cases = {
            "not a list": ("tail_current", "'sweep' must be a JSON array"),
            "empty": ([], "'sweep' is empty"),
            "axis not an object": (["tail_current"], "'sweep'\\[0\\] must be a JSON object"),
            "axis unknown key": ([{"name": "a", "values": good, "unit": "A"}], "unknown key\\(s\\) unit"),
            "axis name not an identifier": ([{"name": "2x", "values": good}], "'name' must be an ngspice identifier"),
            "axis twice": ([{"name": "a", "values": good}, {"name": "A", "values": good}],
                           "declares the axis 'A' twice"),
            "values missing": ([{"name": "a"}], "'values' must be a non-empty JSON array"),
            "values empty": ([{"name": "a", "values": []}], "'values' must be a non-empty JSON array"),
            "level is a list": ([{"name": "a", "values": [good, ["1u"]]}],
                                r"a swept level is a string .* got list"),
            "level is a bool": ([{"name": "a", "values": [True]}],
                                r"a swept level is a string .* got bool True"),
            "label with a space": ([{"name": "a", "values": [{"label": "1 u", "params": {"p": "1u"}}]}],
                                   "the label '1 u' must be"),
            "label is a path": ([{"name": "a", "values": [{"label": "../x", "params": {"p": "1u"}}]}],
                                r"the label '\.\./x' must be"),
            "label only dots": ([{"name": "a", "values": [{"label": "..", "params": {"p": "1u"}}]}],
                                r"the label '\.\.' must be"),
            "label twice": ([{"name": "a", "values": ["1u", "1u"]}], "level '1u' twice"),
            "params missing": ([{"name": "a", "values": [{"label": "1u"}]}], "'params' must be a non-empty JSON object"),
            "params empty": ([{"name": "a", "values": [{"label": "1u", "params": {}}]}],
                             "'params' must be a non-empty JSON object"),
            "level unknown key": ([{"name": "a", "values": [{"label": "1u", "params": {"p": "1u"}, "w": 1}]}],
                                  "unknown key\\(s\\) w"),
            "param not an identifier": ([{"name": "a", "values": [{"label": "1u", "params": {"p-q": "1u"}}]}],
                                        "parameter name 'p-q' must be an ngspice identifier"),
            "param is a PVT name": ([{"name": "a", "values": [{"label": "1u", "params": {"TEMP_C": "27"}}]}],
                                    "harness-owned PVT parameter name 'TEMP_C'"),
            "value blank": ([{"name": "a", "values": [{"label": "1u", "params": {"p": "  "}}]}],
                            "non-blank single-line string"),
            "value newline": ([{"name": "a", "values": [{"label": "1u", "params": {"p": "1u\n.param q=2"}}]}],
                              "non-blank single-line string"),
        }
        for label, (sweep, message) in cases.items():
            with self.subTest(case=label), self.assertRaisesRegex(ValueError, message):
                self.attempt(sweep)

    def test_a_parameter_has_exactly_one_source(self):
        cases = {
            "params": ([{"name": "a", "values": [{"label": "1", "params": {"load_code": "1"}}]}],
                       "'params'"),
            "another axis": ([{"name": "a", "values": ["1u"]},
                              {"name": "b", "values": [{"label": "1", "params": {"a": "1u"}}]}],
                             "by 'sweep' axis 'b' and by 'sweep' axis 'a'"),
        }
        for label, (sweep, message) in cases.items():
            with self.subTest(case=label), self.assertRaisesRegex(ValueError, message):
                self.attempt(sweep)
        # the same parameter across the levels of one axis is the ordinary case
        self.assertEqual(len(self.attempt(SWEEP).sweep), 2)

    def test_every_level_of_an_axis_sets_the_same_parameters(self):
        sweep = [{"name": "code", "values": [{"label": "0", "params": {"bit_0": 0, "bit_1": 0}},
                                             {"label": "1", "params": {"bit_0": 1}}]}]
        with self.assertRaisesRegex(ValueError, r"assigns \['bit_0'\] where the axis' first level assigns"):
            self.attempt(sweep)

    def test_provenance_states_the_whole_sweep(self):
        prov = self.attempt(SWEEP).provenance()
        self.assertEqual(prov["sweep"], [
            {"name": "tail_current", "levels": [
                {"label": "64u", "params": {"tail_current": "64u"}},
                {"label": "128u", "params": {"tail_current": "128u"}}]},
            {"name": "load_code", "levels": [
                {"label": "0", "params": {"bit_0": "0", "bit_1": "0"}},
                {"label": "1", "params": {"bit_0": "1", "bit_1": "0"}}]},
        ])
        self.assertNotIn("sweep", self.attempt(None).provenance())


class SweptParamOwnershipTests(ExperimentFixture):
    """A swept parameter the fragment or a DUT also assigns at its top level
    would win over the harness's line: every level would simulate the same
    value while the record claimed a sweep."""

    def test_the_exported_vco_netlist_declares_the_tail_current_the_bench_sweeps(self):
        """The shape of the real hazard (design/netlist/*.spice declare
        ``.param vco_tail_current=128u`` and size no device with it)."""
        self.write_dut("design/netlist/d.spice",
                       ".param vco_tail_current=128u\n.subckt dut a b\nR1 a b 1k\n.ends dut\n")
        self.write("x.spice", "XDUT a b dut\n")
        self.write_manifest(manifest(sweep=[{"name": "vco_tail_current", "values": ["64u"]}],
                                     dut=["design/netlist/d.spice"]))
        with self.assertRaisesRegex(ValueError, "a swept parameter is also assigned") as caught:
            testbench.load(self.tb_dir)
        self.assertIn("dut 'd.spice': line 1: assigns 'vco_tail_current'", str(caught.exception))
        self.assertIn("silently simulate the assigned value", str(caught.exception))

    def test_a_fragment_assignment_is_caught_too(self):
        self.write("x.spice", "XDUT a b dut\n.param tail_current=128u\n")
        self.write_manifest(manifest(sweep=[{"name": "tail_current", "values": ["64u"]}]))
        with self.assertRaisesRegex(
            ValueError, r"netlist fragment 'x\.spice': line 2: assigns 'tail_current'"
        ):
            testbench.load(self.tb_dir)

    def test_subcircuit_local_and_unswept_assignments_are_fine(self):
        self.write_dut("design/netlist/d.spice",
                       ".param vco_tail_current=128u\n"
                       ".subckt dut a b tail_current=1u\n.param ratio='tail_current*2'\n"
                       "R1 a b 'tail_current'\n.ends dut\n")
        tb = self.attempt([{"name": "tail_current", "values": ["64u"]}])
        self.assertEqual(tb.sweep[0].labels, ("64u",))
        self.assertEqual(self.attempt(None, dut=["design/netlist/d.spice"]).sweep, ())

    def attempt(self, sweep, **overrides):
        data = manifest(**overrides)
        if sweep is not None:
            data["sweep"] = sweep
        self.write("x.spice", "XDUT a b dut\n")
        self.write_manifest(data)
        return testbench.load(self.tb_dir)


class SweptDeckTests(ExperimentFixture):
    def test_the_levels_parameters_are_composed_next_to_the_manifest_params(self):
        tb = self.load(manifest(sweep=SWEEP, dut=["design/netlist/d.spice"]), fragment="XDUT a b dut\n")
        pvt = corners.build_grid(corners.resolve_corners(["tt"]), [25.0], [3.3])
        point = corners.expand_sweep(pvt, [axis.values for axis in tb.sweep])[-1]
        deck = runner.compose_deck(tb, fake_pdk(self.root / "pdk"), point)
        self.assertIn("* swept: tail_current=128u bit_0=1 bit_1=0", deck.splitlines()[3])
        lines = deck.splitlines()
        self.assertLess(
            lines.index(".param load_code=30"),
            lines.index(".param tail_current=128u"),
        )
        self.assertLess(
            lines.index(".param bit_1=0"),
            lines.index(f'.include "{tb.dut[0]}"'),
        )
        self.assertLess(lines.index(f'.include "{tb.dut[0]}"'), lines.index(f'.include "{tb.netlist}"'))

    def test_an_unswept_deck_has_no_swept_lines(self):
        tb = self.load(manifest(dut=["design/netlist/d.spice"]), fragment="XDUT a b dut\n")
        deck = runner.compose_deck(tb, fake_pdk(self.root / "pdk"), POINT)
        self.assertNotIn("* swept:", deck)
        self.assertIn(".param load_code=30", deck)

    def test_a_hand_built_point_cannot_sweep_a_pvt_name(self):
        tb = self.load(manifest(), fragment="XDUT a b dut\n")
        point = corners.PvtPoint(POINT.corner, 25.0, 3.3,
                                 sweep=(corners.SweepValue("x", "1", (("vdd_val", "5"),)),))
        with self.assertRaisesRegex(ValueError, "sweep.vdd_val uses the harness-owned PVT parameter"):
            runner.compose_deck(tb, fake_pdk(self.root / "pdk"), point)


class HookError(ValueError):
    """A block's own manifest error, standing in for OscillatorManifestError & co."""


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
        def derive(manifest, path):
            manifest["measure"] = {"vout": "v(a)"}

        self.write("x.spice", "V1 a 0 1\n")
        path = self.write_manifest({"netlist": "x.spice", "checks": {"vout": {"min": 0}}})
        tb = testbench.load(self.tb_dir, derive=derive)
        self.assertEqual(tb.manifest_sha256, hashlib.sha256(path.read_bytes()).hexdigest())

    def test_a_manifest_that_restates_what_the_hook_generates_is_refused_at_load(self):
        def derive(manifest, path):
            testbench.merge_generated(
                manifest, "measure", {"vout": "v(a)"}, path, HookError,
                "redefines the hook's measurement(s) {clash}; remove them from 'measure'",
            )

        self.write("x.spice", "V1 a 0 1\n")
        path = self.write_manifest(
            {"netlist": "x.spice", "measure": {"vout": "0"}, "checks": {"vout": {"min": 0}}}
        )
        message = (
            f"{path}: 'measure' redefines the hook's measurement(s) vout; remove them from 'measure'"
        )
        with self.assertRaisesRegex(HookError, re.escape(message)):
            testbench.load(self.tb_dir, derive=derive)

    def test_a_hook_may_return_the_committed_files_it_read(self):
        """They land on ``tb.inputs``: frozen beside the fragment, named with
        their sha256 in the provenance, and never composed into a deck."""
        one = self.write("design/tables/one.json", '{"a": 1}', under_testbench=False)
        two = self.write("design/tables/two.json", '{"b": 2}', under_testbench=False)

        def derive(manifest, path):
            manifest["measure"] = {"vout": "v(a)"}
            return [testbench.InputFile(p, p.read_bytes()) for p in (one, two)]

        self.write("x.spice", "V1 a 0 1\n")
        self.write_manifest({"netlist": "x.spice", "checks": {"vout": {"min": 0}}})
        tb = testbench.load(self.tb_dir, derive=derive)
        self.assertEqual(tb.inputs, tuple(testbench.InputFile(p, p.read_bytes()) for p in (one, two)))
        self.assertEqual(tb.provenance()["inputs"], [
            {"path": "design/tables/one.json", "sha256": hashlib.sha256(one.read_bytes()).hexdigest()},
            {"path": "design/tables/two.json", "sha256": hashlib.sha256(two.read_bytes()).hexdigest()},
        ])
        self.assertNotIn("frozen_inputs", tb.provenance())
        frozen = testbench.freeze(tb, tb.experiment_dir / "frozen")
        self.assertEqual(sorted(p.name for p in frozen.iterdir()),
                         ["one.json", "tb.json", "two.json", "x.spice"])
        self.assertEqual((frozen / "two.json").read_bytes(), two.read_bytes())
        self.assertEqual(tb.provenance()["frozen_inputs"], ["frozen/one.json", "frozen/two.json"])
        deck = runner.compose_deck(tb, fake_pdk(self.root / "pdk"), POINT)
        self.assertNotIn("one.json", deck)
        self.assertNotIn("two.json", deck)

    def test_a_hook_that_reads_nothing_adds_no_inputs(self):
        self.write("x.spice", "V1 a 0 1\n")
        self.write_manifest({"netlist": "x.spice", "measure": {"vout": "v(a)"}, "checks": {"vout": {"min": 0}}})
        for hook in (None, lambda m, p: None, lambda m, p: ()):
            with self.subTest(hook=hook):
                tb = testbench.load(self.tb_dir, derive=hook)
                self.assertEqual(tb.inputs, ())
                self.assertNotIn("inputs", tb.provenance())
                self.assertNotIn("frozen_inputs", tb.provenance())

    def test_hook_inputs_may_not_share_a_name_with_what_is_frozen_beside_them(self):
        """One directory holds the manifest, the fragment, the DUT files and
        the hook's inputs: a repeated base name is refused at load."""
        self.write_dut("design/netlist/a.spice")
        twin = {
            "the fragment": self.write("design/other/x.spice", "* a twin\n", under_testbench=False),
            "a dut file": self.write_dut("design/other/a.spice"),
            "the manifest": self.write("design/other/tb.json", "{}", under_testbench=False),
        }
        self.write("x.spice", "V1 a 0 1\n")
        self.write_manifest(manifest(dut=["design/netlist/a.spice"]))
        for label, path in twin.items():
            with self.subTest(case=label), self.assertRaisesRegex(ValueError, "share a file name"):
                testbench.load(
                    self.tb_dir, derive=lambda m, p, path=path: [testbench.InputFile(path, path.read_bytes())]
                )
        first = self.write("design/one/twin.json", "1", under_testbench=False)
        second = self.write("design/two/twin.json", "2", under_testbench=False)
        with self.assertRaisesRegex(ValueError, r"twin\.json.*names must differ"):
            testbench.load(
                self.tb_dir,
                derive=lambda m, p: [testbench.InputFile(f, f.read_bytes()) for f in (first, second)],
            )

    def test_freeze_refuses_an_input_named_like_the_fragment_for_a_hand_built_bench(self):
        fragment = self.write("x.spice", "V1 a 0 1\n")
        twin = self.write("design/other/x.spice", "* a twin\n", under_testbench=False)
        tb = testbench.Testbench(
            directory=self.tb_dir, name="x", netlist=fragment,
            inputs=(testbench.InputFile(twin, twin.read_bytes()),),
        )
        with self.assertRaisesRegex(OSError, r"share a file\s+name"):
            testbench.freeze(tb, self.root / "frozen")


class StrictManifestDecodeTests(ExperimentFixture):
    """``strict_json.load_strict``: the one decode ``tb.json`` and a hook's
    input file go through. A repeated key or a non-finite constant is refused
    when the manifest is parsed, naming the file -- before any validation,
    freezing or launch."""

    def attempt(self, text: str):
        self.write("x.spice", "V1 a 0 1\n")
        (self.tb_dir / "tb.json").write_text(text)
        return testbench.load(self.tb_dir)

    def test_a_repeated_key_or_non_finite_constant_is_refused_when_parsed(self):
        cases = (
            ("duplicate key",
             '{"netlist": "x.spice", "measure": {"v": "1"}, "measure": {"v": "2"}}',
             "duplicate JSON object key 'measure'"),
            ("nested duplicate",
             '{"netlist": "x.spice", "measure": {"v": "1"}, "checks": {"v": {"max": 1, "max": 2}}}',
             "duplicate JSON object key 'max'"),
            ("nan",
             '{"netlist": "x.spice", "measure": {"v": "1"}, "checks": {"v": {"max": NaN}}}',
             "non-finite JSON constant NaN"),
            ("infinity",
             '{"netlist": "x.spice", "measure": {"v": "1"}, "checks": {"v": {"max": Infinity}}}',
             "non-finite JSON constant Infinity"),
        )
        for label, text, message in cases:
            with self.subTest(case=label), self.assertRaisesRegex(
                ValueError, re.escape(f"{self.tb_dir / 'tb.json'}: {message}")
            ):
                self.attempt(text)
        self.assertEqual(
            self.attempt('{"netlist": "x.spice", "measure": {"v": "1"}, "checks": {"v": {"max": 1}}}').name,
            "an-experiment",
        )


class MergeGeneratedTests(unittest.TestCase):
    """``merge_generated``: the one merge every hook's generated ``measure``,
    ``checks`` and ``evidence`` entries go through."""

    PATH = Path("sim/x/testbench/tb.json")
    MESSAGE = "redefines the hook's measurement(s) {clash}; they are generated from '{key}'"

    def merge(self, manifest: dict, generated: dict, key: str = "measure"):
        return testbench.merge_generated(
            manifest, key, generated, self.PATH, HookError, self.MESSAGE
        )

    def test_the_declared_entries_keep_their_place_ahead_of_the_generated_ones(self):
        manifest = {"measure": {"i_supply": "i(vdd)"}}
        merged = self.merge(manifest, {"osc_freq": "1/h_span", "osc_vdiff_amp": "0"})
        self.assertEqual(list(merged), ["i_supply", "osc_freq", "osc_vdiff_amp"])
        self.assertIs(merged, manifest["measure"])

    def test_an_absent_or_null_map_starts_empty(self):
        for manifest in ({}, {"measure": None}):
            with self.subTest(manifest=manifest):
                merged = self.merge(manifest, {"osc_freq": "1/h_span"})
                self.assertEqual(merged, {"osc_freq": "1/h_span"})
                self.assertEqual(manifest, {"measure": {"osc_freq": "1/h_span"}})

    def test_a_name_in_both_is_refused_in_the_hooks_class_and_words_nothing_written(self):
        declared = {"osc_vdiff_amp": "0", "osc_freq": "0"}
        manifest = {"measure": dict(declared)}
        generated = {"osc_t_first": "t", "osc_vdiff_amp": "2", "osc_freq": "1"}
        message = (
            f"{self.PATH}: 'measure' redefines the hook's measurement(s) osc_freq, osc_vdiff_amp; "
            "they are generated from 'measure'"
        )
        with self.assertRaises(HookError) as caught:
            self.merge(manifest, generated)
        self.assertIs(type(caught.exception), HookError)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(manifest["measure"], declared)

    def test_the_core_names_the_key_and_the_message_may_name_it_too(self):
        with self.assertRaisesRegex(
            HookError, re.escape(f"{self.PATH}: 'checks' redefines the hook's measurement(s) vds; "
                                 "they are generated from 'checks'")
        ):
            self.merge({"checks": {"vds": "0"}}, {"vds": "1"}, key="checks")

    def test_a_map_that_is_not_an_object_is_left_for_the_core_to_report(self):
        for bad in (["osc_freq"], "osc_freq", 3, True):
            with self.subTest(bad=bad):
                manifest = {"measure": bad}
                self.assertIsNone(self.merge(manifest, {"osc_freq": "1/h_span"}))
                self.assertEqual(manifest, {"measure": bad})


if __name__ == "__main__":
    unittest.main()
