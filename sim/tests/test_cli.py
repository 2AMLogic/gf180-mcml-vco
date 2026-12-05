#!/usr/bin/env python3
"""Unit and integration tests for ``sim/harness/cli.py``.

Unit tests need no PDK and no ngspice. The integration tests run the real
benches through the real simulator against the pinned PDK, and are skipped
when either is missing or the toolchain does not match ``sim/toolchain.json``:

- ``reference-oscillator``: the averaged zero-crossing measurement on a
  source of known frequency and amplitude (the self-test of issue #3), over
  the full MOS x resistor x temperature x supply matrix;
- its two negative controls: a window inside the start-up reads the wrong
  amplitude, and a source that never crosses yields no frequency;
- ``corner-probe``: the corner-switching negative control, on the resistor
  axis alone and on the matrix.

    python3 -m unittest sim/tests/test_cli.py -v
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import fake_pdk  # noqa: E402
from harness import cli, corners  # noqa: E402


def run_cli(*argv) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def toolchain_ready() -> bool:
    """ngspice on PATH, the PDK resolvable, and ``sim/toolchain.json`` met."""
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


# Bench slugs resolve against the caller's directory (the README runs from
# sim/); the tests name the directories outright.
REFERENCE = str(SIM_DIR / "reference-oscillator")
PROBE = str(SIM_DIR / "corner-probe")

READY = toolchain_ready()
REQUIRES_TOOLS = unittest.skipUnless(
    READY, "ngspice and the pinned gf180mcu PDK are required for the integration tests"
)


class ParserTests(unittest.TestCase):
    def subcommand(self, name: str) -> argparse.ArgumentParser:
        actions = cli.build_parser()._actions
        return next(a for a in actions if isinstance(a, argparse._SubParsersAction)).choices[name]

    def test_run_and_corner_share_the_execution_flags(self):
        for command in ("run", "corner"):
            with self.subTest(command=command):
                names = {opt for action in self.subcommand(command)._actions
                         for opt in action.option_strings}
                self.assertTrue({"--jobs", "--num-threads", "--workdir", "--supersedes", "--claim",
                                 "--no-write", "--allow-toolchain-drift"} <= names)

    def test_only_run_selects_corners_itself(self):
        run = {opt for action in self.subcommand("run")._actions for opt in action.option_strings}
        self.assertTrue({"--corners", "--subset-reason", "--sabotage"} <= run)
        corner = self.subcommand("corner")
        self.assertEqual([a.dest for a in corner._actions if not a.option_strings][-2:],
                         ["experiment", "corner"])
        self.assertNotIn("--corners", {opt for a in corner._actions for opt in a.option_strings})

class CornerCommandTests(unittest.TestCase):
    def test_corner_is_run_with_the_corner_fixed_and_its_justification_written(self):
        seen = {}

        def fake_run(args):
            seen.update(vars(args))
            return 7

        with mock.patch.object(cli, "cmd_run", fake_run):
            code = cli.main(["corner", "reference-oscillator", "ss_res_max", "--no-write"])
        self.assertEqual(code, 7)
        self.assertEqual(seen["corners"], "ss_res_max")
        self.assertEqual(seen["sabotage"], False)
        self.assertIn("'ss_res_max'", seen["subset_reason"])
        self.assertIn("not a process-corner matrix", seen["subset_reason"])

    def test_a_corner_set_is_refused_before_anything_runs(self):
        with mock.patch.object(cli, "cmd_run") as run:
            code, out, err = run_cli("corner", "reference-oscillator", "mos")
        self.assertEqual(code, 2)
        run.assert_not_called()
        self.assertIn("is a corner set", err)
        self.assertIn("'run --corners mos'", err)

    def test_tt_is_a_single_corner_and_is_accepted(self):
        with mock.patch.object(cli, "cmd_run", return_value=0) as run:
            code = cli.main(["corner", "reference-oscillator", "tt", "--no-write"])
        self.assertEqual(code, 0)
        self.assertEqual(run.call_args[0][0].corners, "tt")

    def test_a_comma_list_is_refused_before_anything_runs(self):
        for text in ("ff,ss", "ss,mos"):
            with self.subTest(text=text), mock.patch.object(cli, "cmd_run") as run:
                code, out, err = run_cli("corner", "reference-oscillator", text)
                self.assertEqual(code, 2)
                run.assert_not_called()
                self.assertIn("list of corners", err)

    def test_an_unknown_corner_is_reported_by_the_run_path(self):
        code, out, err = run_cli("corner", "no-such-experiment", "no_such_corner")
        self.assertEqual(code, 1)
        self.assertIn("no tb.json", err)


class SectionPreflightTests(unittest.TestCase):
    def test_a_section_the_library_lacks_is_named_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdk = fake_pdk(Path(tmp))
            pdk.model_lib.write_text(".lib typical\n.lib res_typical\n")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                ok = cli._sections_ok(pdk, corners.resolve_corners(["res"]))
            self.assertFalse(ok)
            self.assertIn("res_ss (corner res_max)", err.getvalue())
            self.assertIn("res_ff (corner res_min)", err.getvalue())
            self.assertIn("nothing was simulated", err.getvalue())
            pdk.model_lib.write_text(
                "".join(f".lib {section}\n" for section in
                        ("typical", "ff", "ss", "fs", "sf", "res_typical", "res_ff", "res_ss"))
            )
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertTrue(cli._sections_ok(pdk, corners.resolve_corners(["mos_x_res"])))


@REQUIRES_TOOLS
class ReferenceOscillatorIntegrationTests(unittest.TestCase):
    """The frequency measurement on a known-frequency source."""

    def test_one_corner_reads_the_known_frequency_and_amplitude(self):
        with tempfile.TemporaryDirectory() as work:
            code, out, err = run_cli("run", REFERENCE, "--corners", "tt",
                                     "--no-write", "--workdir", work)
        self.assertEqual(code, 0, err)
        self.assertIn("9/9 points ok", out)
        self.assertNotIn("FAIL", err)

    def test_the_full_mos_x_resistor_matrix_reads_true_at_every_point(self):
        with tempfile.TemporaryDirectory() as work:
            code, out, err = run_cli("run", REFERENCE, "--no-write", "--workdir", work)
        self.assertEqual(code, 0, err)
        self.assertIn("135/135 points ok", out)

    def test_a_window_inside_the_start_up_reads_the_wrong_amplitude(self):
        """The measurement is defined after start-up; a bench that measures
        the growing envelope fails its amplitude check rather than passing."""
        code, out, err = self.run_variant({"t_start": "0.2n", "t_stop": "1n", "cycles": 50,
                                           "outputs": {"osc": ["out_p", "out_n"]}})
        self.assertEqual(code, 1, err)
        self.assertIn("9/9 points ok", out)
        self.assertEqual(err.count("FAIL: osc_vdiff_amp min=0.3996"), 9)
        self.assertNotIn("FAIL: osc_freq", err)  # the frequency is right throughout

    def test_a_source_that_never_crosses_yields_no_frequency(self):
        code, out, err = self.run_variant(
            None, dut_text=".subckt reference_oscillator out_p out_n\nVp out_p 0 1.6\n"
                            "Vn out_n 0 1.5\n.ends reference_oscillator\n")
        self.assertEqual(code, 1, err)
        self.assertIn("0/9 points ok", out)
        self.assertNotIn("FAIL", err)  # a failed point is not a check failure

    def test_a_recorded_subset_without_a_reason_is_refused_before_writing(self):
        experiment = SIM_DIR / "reference-oscillator"
        before = sorted(p.name for p in experiment.iterdir())
        with tempfile.TemporaryDirectory() as work:
            code, out, err = run_cli("run", REFERENCE, "--corners", "tt", "--workdir", work)
        self.assertEqual(code, 2)
        self.assertIn("subset of the mandated PVT matrix", err)
        self.assertIn("--subset-reason", err)
        self.assertEqual(sorted(p.name for p in experiment.iterdir()), before)

    @staticmethod
    def run_variant(oscillator: dict | None, dut_text: str | None = None) -> tuple[int, str, str]:
        """Run a copy of ``reference-oscillator`` with an edited ``oscillator``
        block and / or DUT. The copy lives under ``sim/`` because a ``dut``
        path is repository-relative; it is removed afterwards."""
        source = SIM_DIR / "reference-oscillator" / "testbench"
        hold = Path(tempfile.mkdtemp(prefix="_test-", dir=SIM_DIR))
        try:
            tb_dir = hold / "variant" / "testbench"
            tb_dir.mkdir(parents=True)
            manifest = json.loads((source / "tb.json").read_text())
            shutil.copy(source / manifest["netlist"], tb_dir / manifest["netlist"])
            if dut_text is None:
                shutil.copy(SIM_DIR.parent / manifest["dut"][0], hold / "dut.spice")
            else:
                (hold / "dut.spice").write_text(dut_text)
            manifest["dut"] = [f"sim/{hold.name}/dut.spice"]
            manifest["corners"] = ["tt"]
            if oscillator is not None:
                manifest["oscillator"] = oscillator
            (tb_dir / "tb.json").write_text(json.dumps(manifest))
            with tempfile.TemporaryDirectory() as work:
                return run_cli("run", str(tb_dir), "--no-write", "--workdir", work)
        finally:
            shutil.rmtree(hold)


@REQUIRES_TOOLS
class CornerProbeIntegrationTests(unittest.TestCase):
    """The negative control: corner switching must change what is simulated."""

    def test_resistor_axis_switching_is_demonstrated(self):
        with tempfile.TemporaryDirectory() as work:
            code, out, err = run_cli("selftest", PROBE, "--corners", "res", "--workdir", work)
        self.assertEqual(code, 0, err)
        self.assertIn("ok: corner switching demonstrably changes the simulated result", out)

    def test_mos_axis_switching_is_demonstrated(self):
        with tempfile.TemporaryDirectory() as work:
            code, out, err = run_cli("selftest", PROBE, "--corners", "mos", "--workdir", work)
        self.assertEqual(code, 0, err)

    def test_the_ideal_source_cannot_show_corner_switching(self):
        """An ideal source reads the same at every corner, so the negative
        control must refuse to pass on it -- which is why corner-probe exists."""
        with tempfile.TemporaryDirectory() as work:
            code, out, err = run_cli("selftest", REFERENCE, "--corners", "res",
                                     "--workdir", work)
        self.assertEqual(code, 1)
        self.assertIn("process corner had no measurable effect", err)

    def test_a_mos_only_run_does_not_move_the_resistor_voltage(self):
        with tempfile.TemporaryDirectory() as work:
            code, out, err = run_cli("run", PROBE, "--corners", "mos",
                                     "--no-write", "--workdir", work)
        self.assertEqual(code, 1)
        self.assertIn("45/45 points ok", out)
        self.assertIn("v_poly_res min_spread_pct_by_axis on the process axis", err)


if __name__ == "__main__":
    unittest.main()
