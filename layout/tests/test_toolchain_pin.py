#!/usr/bin/env python3
"""Tests for layout/toolchain_pin.py.

Run from the repository root with

    python3 -m unittest discover -s layout/tests -v

Nothing here needs klt or the PDK: the check is exercised on hand-built
``klt version`` documents and ``--help`` texts, and against the committed pin.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

LAYOUT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAYOUT_DIR))

import toolchain_pin as tp

COMMIT = "046ba74652fc096bd97071fc3237f7159dd40183"
HELP = """usage: klt [-h] [--version] <command> ...

Tools for AI agents to work with IC layout.

positional arguments:
  <command>
    drc                 run a headless DRC deck against a GDSII/OASIS stream
    extract             extract a schematic-equivalent netlist from a
                        GDSII/OASIS stream
    lvs                 compare an extracted/netlist pair and report
                        mismatches
    pdk                 discover and resolve an installed PDK

options:
  -h, --help            show this help message and exit
"""


def build(commit: str = COMMIT, engine: str = "0.30.12", expected: str = "0.30.12") -> dict:
    return {
        "version": "0.9.2",
        "git_commit": commit,
        "klayout_version": engine,
        "klayout_version_expected": expected,
    }


class PinFileTests(unittest.TestCase):
    def test_the_committed_pin_names_the_three_layout_commands_and_the_verified_commit(self):
        pin = tp.load_pin()
        self.assertEqual(pin.required_commands, ("drc", "extract", "lvs"))
        self.assertEqual(pin.last_verified_commit, COMMIT)
        self.assertIn(pin.last_verified_commit, pin.klt_install)

    def test_a_duplicate_key_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "toolchain.json"
            path.write_text(
                '{"klt_install": "a", "klt_required_commands": ["drc"], '
                '"klt_required_commands": ["drc", "extract"], '
                '"klt_last_verified_commit": "c", "klayout_package_min": "0.30"}'
            )
            with self.assertRaises(tp.PinError):
                tp.load_pin(path)

    def test_a_missing_or_blank_field_is_refused(self):
        good = {
            "klt_install": "a",
            "klt_required_commands": ["drc"],
            "klt_last_verified_commit": "c",
            "klayout_package_min": "0.30",
        }
        for broken in (
            {k: v for k, v in good.items() if k != "klt_install"},
            {**good, "klt_install": "  "},
            {**good, "klt_required_commands": "drc"},
            {**good, "klt_required_commands": []},
            {**good, "klt_required_commands": ["drc", "drc"]},
        ):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "toolchain.json"
                path.write_text(json.dumps(broken))
                with self.assertRaises(tp.PinError):
                    tp.load_pin(path)


class HelpParsingTests(unittest.TestCase):
    def test_every_subcommand_line_is_one_command_and_a_wrapped_summary_is_none(self):
        self.assertEqual(tp.commands_of(HELP), {"drc", "extract", "lvs", "pdk"})

    def test_an_empty_help_lists_nothing(self):
        self.assertEqual(tp.commands_of("usage: klt\n"), set())


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.pin = tp.ToolchainPin("a", ("drc", "extract", "lvs"), COMMIT, "0.30", Path("p"))

    def test_the_pinned_build_passes_and_reports_its_provenance(self):
        provenance = tp.check_build(build(), {"drc", "extract", "lvs", "pdk"}, self.pin)
        self.assertEqual(provenance["klt_git_commit"], COMMIT)
        self.assertEqual(provenance["klt_version"], "0.9.2")
        self.assertEqual(provenance["klayout_version"], "0.30.12")
        self.assertEqual(provenance["required_commands"], ["drc", "extract", "lvs"])

    def test_a_build_without_a_required_command_is_drift_naming_it(self):
        with self.assertRaises(tp.PinDrift) as caught:
            tp.check_build(build(), {"drc", "extract"}, self.pin)
        self.assertIn("lvs", str(caught.exception))
        self.assertIn("uv tool install", str(caught.exception))

    def test_another_commit_is_drift(self):
        with self.assertRaises(tp.PinDrift) as caught:
            tp.check_build(build(commit="0" * 40), {"drc", "extract", "lvs"}, self.pin)
        self.assertIn("0" * 40, str(caught.exception))
        self.assertIn(COMMIT, str(caught.exception))

    def test_an_engine_the_build_does_not_expect_is_drift(self):
        with self.assertRaises(tp.PinDrift) as caught:
            tp.check_build(build(engine="0.30.14"), {"drc", "extract", "lvs"}, self.pin)
        self.assertIn("0.30.14", str(caught.exception))

    def test_a_document_that_is_not_an_object_or_an_empty_command_list_is_drift(self):
        with self.assertRaises(tp.PinDrift):
            tp.check_build([], {"drc"}, self.pin)
        with self.assertRaises(tp.PinDrift):
            tp.check_build(build(), set(), self.pin)


class CommandLineTests(unittest.TestCase):
    def test_a_missing_executable_exits_3_without_a_traceback(self):
        self.assertEqual(tp.main(["--klt", "/nonexistent/klt"]), 3)


if __name__ == "__main__":
    unittest.main()
