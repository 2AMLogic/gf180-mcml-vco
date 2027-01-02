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
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import REQUIRES_TOOLS, ExperimentFixture, fake_pdk  # noqa: E402
from harness import cli, corners  # noqa: E402


def run_cli(*argv) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


# Bench slugs resolve against the caller's directory (the README runs from
# sim/); the tests name the directories outright.
REFERENCE = str(SIM_DIR / "reference-oscillator")
PROBE = str(SIM_DIR / "corner-probe")


class PointListTests(unittest.TestCase):
    def test_selects_only_grid_members_and_rejects_ambiguous_plans(self):
        points = [corners.PvtPoint(corners.CORNERS["tt"], 25, v) for v in (2.97, 3.3, 3.63)]
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "points.txt"
            plan.write_text(f"{points[2].corner_id}\n{points[0].corner_id}\n")
            self.assertEqual(cli.select_artifact_ids(points, plan), [points[0], points[2]])
            for text in ("", "unknown\n", f"{points[0].corner_id}\n\n",
                         (points[0].corner_id + "\n") * 2):
                plan.write_text(text)
                with self.subTest(text=text), self.assertRaises(ValueError):
                    cli.select_artifact_ids(points, plan)


class ParserTests(unittest.TestCase):
    def subcommand(self, name: str) -> argparse.ArgumentParser:
        actions = cli.build_parser()._actions
        return next(a for a in actions if isinstance(a, argparse._SubParsersAction)).choices[name]

    def test_run_and_corner_share_the_execution_flags(self):
        for command in ("run", "corner"):
            with self.subTest(command=command):
                names = {opt for action in self.subcommand(command)._actions
                         for opt in action.option_strings}
                self.assertTrue({"--jobs", "--timeout-s", "--num-threads", "--workdir", "--supersedes", "--claim",
                                 "--no-write", "--allow-toolchain-drift"} <= names)

    def test_only_run_selects_corners_itself(self):
        run = {opt for action in self.subcommand("run")._actions for opt in action.option_strings}
        self.assertTrue({"--corners", "--subset-reason", "--sabotage"} <= run)
        corner = self.subcommand("corner")
        self.assertEqual([a.dest for a in corner._actions if not a.option_strings][-2:],
                         ["experiment", "corner"])
        self.assertNotIn("--corners", {opt for a in corner._actions for opt in a.option_strings})

    def test_run_and_corner_take_the_time_step_scale(self):
        """The time-step check is a second run of the same bench at a scaled
        maximum step (issue #5)."""
        for command in ("run", "corner"):
            with self.subTest(command=command):
                names = {opt for action in self.subcommand(command)._actions
                         for opt in action.option_strings}
                self.assertIn("--tmax-scale", names)
                self.assertEqual(self.subcommand(command).get_default("tmax_scale"), None)

    def test_a_scale_that_would_not_change_the_step_is_a_usage_error(self):
        for text in ("0", "-0.5", "1", "abc", "inf", "nan"):
            with self.subTest(text=text), contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit) as stopped:
                cli.main(["run", REFERENCE, "--no-write", "--tmax-scale", text])
            self.assertEqual(stopped.exception.code, 2)

    def test_compare_takes_an_experiment_and_two_record_ids(self):
        compare = self.subcommand("compare")
        self.assertEqual([a.dest for a in compare._actions if not a.option_strings][-3:],
                         ["experiment", "first", "second"])

    def test_corner_and_point_share_one_handler(self):
        """The one-corner rule is checked in one handler for both single-corner
        commands; the subcommand name selects the scope (issue #128)."""
        handlers = {name: self.subcommand(name).get_default("func") for name in ("corner", "point")}
        self.assertIs(handlers["corner"], handlers["point"])
        self.assertIs(handlers["corner"], cli.cmd_single_corner)


class GridTests(unittest.TestCase):
    def test_the_grid_crosses_the_sweep_with_the_pvt_points(self):
        levels = tuple(corners.SweepValue("tail_current", text, (("tail_current", text),))
                       for text in ("64u", "128u"))
        tb = SimpleNamespace(temperatures_c=(25.0,), nominal_supply_v=3.3, supply_tolerance=0.0,
                             sweep=(corners.SweepAxis("tail_current", levels),))
        self.assertEqual(
            [point.corner_id for point in cli._grid(tb, corners.resolve_corners(["tt", "ff"]))],
            ["tt_25c_3.30v_tail_current-64u", "tt_25c_3.30v_tail_current-128u",
             "ff_25c_3.30v_tail_current-64u", "ff_25c_3.30v_tail_current-128u"],
        )
        tb.sweep = ()
        self.assertEqual([point.corner_id for point in cli._grid(tb, corners.resolve_corners(["tt"]))],
                         ["tt_25c_3.30v"])


class CompareCommandTests(ExperimentFixture):
    RECORDS = (("20260101-000000-aaaaaa", "1.000000000e+09"),
               ("20260101-000001-bbbbbb", "1.001000000e+09"))

    def test_compare_prints_the_table_of_two_finished_records(self):
        experiment = self.root / "sim" / self.slug
        for record_id, freq in self.RECORDS:
            bundle = experiment / "corners" / record_id
            bundle.mkdir(parents=True)
            (bundle / "tt_25c_3.30v.log").write_text(f"m_osc_freq = {freq}\n")
            (experiment / "records").mkdir(exist_ok=True)
            (experiment / "records" / f"{record_id}.md").write_text("# a record\n")
        first, second = (record_id for record_id, _ in self.RECORDS)
        code, out, err = run_cli("compare", str(experiment / "testbench"), f" {first} ", second)
        self.assertEqual(code, 0, err)
        self.assertTrue(out.startswith(f"# Records `{first}` and `{second}` compared"), out)
        self.assertIn("| `osc_freq` | 1 | 0.1 % | `tt_25c_3.30v` |", out)
        self.assertIn("| `tt_25c_3.30v` | 1.000000e+09 | 1.001000e+09 | +0.1 % |", out)

    def test_a_record_that_is_not_finished_is_refused_before_any_comparison(self):
        code, out, err = run_cli(
            "compare", str(self.root / "sim" / self.slug), "20260101-000000-aaaaaa", "..")
        self.assertEqual(code, 2)
        self.assertIn("does not name a finished record", err)
        self.assertEqual(out, "")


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
        self.assertIn("the corner command runs one corner", err)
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
                self.assertIn("the corner command runs one corner", err)
                self.assertNotIn("'point'", err)

    def test_an_unknown_corner_is_reported_by_the_run_path(self):
        code, out, err = run_cli("corner", "no-such-experiment", "no_such_corner")
        self.assertEqual(code, 1)
        self.assertIn("no tb.json", err)


class PointCommandTests(unittest.TestCase):
    """``point`` runs one process corner of a testbench at one temperature and
    one supply of its manifest (issue #7: a record per PVT corner)."""

    def test_point_is_run_with_the_corner_the_temperature_and_the_supply_fixed(self):
        seen = {}

        def fake_run(args):
            seen.update(vars(args))
            return 7

        with mock.patch.object(cli, "cmd_run", fake_run):
            code = cli.main(["point", "reference-oscillator", "ss_res_max", "125", "2.97", "--no-write"])
        self.assertEqual(code, 7)
        self.assertEqual((seen["corners"], seen["temperature"], seen["supply"]),
                         ("ss_res_max", 125.0, 2.97))
        self.assertEqual(seen["sabotage"], False)
        self.assertIn("'ss_res_max'", seen["subset_reason"])
        self.assertIn("125 C", seen["subset_reason"])
        self.assertIn("2.97 V", seen["subset_reason"])
        self.assertIn("one temperature and one supply", seen["subset_reason"])

    def test_the_point_is_the_manifest_s_own_point_with_its_sweep(self):
        tb = cli.load(REFERENCE)
        selected = corners.resolve_corners(["ss_res_max"])
        points = cli._grid(tb, selected, pvt=cli._point_pvt(tb, selected, "125", "2.97"))
        self.assertEqual([point.corner_id for point in points], ["ss_res_max_125c_2.97v"])
        every = cli._grid(tb, selected)
        self.assertEqual(points, [point for point in every if point.corner_id == "ss_res_max_125c_2.97v"])
        with self.assertRaises(cli.PointSelectionError):
            cli._point_pvt(tb, selected, "125", "5")

    def test_a_temperature_or_supply_the_manifest_does_not_run_is_refused_before_anything_runs(self):
        for temp, supply, named in (("27", "3.3", "-40 C, 25 C, 125 C"),
                                    ("25", "3.0", "2.97 V, 3.3 V, 3.63 V")):
            with self.subTest(temp=temp, supply=supply), \
                    mock.patch.object(cli, "run_grid") as local, \
                    mock.patch.object(cli, "run_grid_batch") as batch:
                code, out, err = run_cli("point", REFERENCE, "tt", temp, supply, "--no-write")
            self.assertEqual(code, 2)
            self.assertIn("is not one of the manifest's", err)
            self.assertIn(named, err)  # what the manifest does hold
            local.assert_not_called()
            batch.assert_not_called()

    def test_a_malformed_temperature_or_supply_is_a_usage_error(self):
        for temp, supply in (("hot", "3.3"), ("25", "3.v")):
            with self.subTest(temp=temp, supply=supply), mock.patch.object(cli, "cmd_run") as run, \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stopped:
                cli.main(["point", REFERENCE, "tt", temp, supply])
            self.assertEqual(stopped.exception.code, 2)
            run.assert_not_called()

    def test_a_corner_set_or_a_comma_list_is_refused_before_anything_runs(self):
        for text, complaint in (("mos", "is a corner set"), ("ff,ss", "is a list of corners")):
            with self.subTest(text=text), mock.patch.object(cli, "cmd_run") as run:
                code, out, err = run_cli("point", "reference-oscillator", text, "25", "3.3")
            self.assertEqual(code, 2)
            run.assert_not_called()
            self.assertIn(complaint, err)
            self.assertIn("the 'point' command runs one corner", err)
            self.assertIn(f"'run --corners {text}'", err)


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


#: Two frequencies of an ideal source, in GHz spelled for ngspice: the levels
#: the swept-bench integration test sweeps.
SWEPT_LEVELS = {"2g": 2.0e9, "2.5g": 2.5e9}


@REQUIRES_TOOLS
class SweptBenchIntegrationTests(unittest.TestCase):
    """A swept bench end to end (issue #5): two levels of a design parameter,
    each read at its own value; the same bench at half the maximum step; and
    the two records compared point by point."""

    def test_each_level_reads_its_own_value_and_the_step_does_not_move_it(self):
        hold = Path(tempfile.mkdtemp(prefix="_test-", dir=SIM_DIR))
        try:
            tb_dir = hold / "swept" / "testbench"
            tb_dir.mkdir(parents=True)
            # An ideal source whose one global parameter the sweep sets. The
            # DUT uses f_sweep and never assigns it: the harness's line is
            # the only definition.
            (hold / "source.spice").write_text(
                ".subckt swept out_p out_n\n"
                "Bp out_p 0 V = {0.2*sin(6.283185307179586*f_sweep*time)}\n"
                "Bn out_n 0 V = {-0.2*sin(6.283185307179586*f_sweep*time)}\n"
                ".ends swept\n")
            (tb_dir / "x.spice").write_text("XDUT out_p out_n swept\n")
            (tb_dir / "tb.json").write_text(json.dumps({
                "netlist": "x.spice",
                "dut": [f"sim/{hold.name}/source.spice"],
                "nominal_supply_v": 3.3, "supply_tolerance": 0, "temperatures_c": [25],
                "corners": ["tt"],
                "analyses": ["tran 5p 40n 0 5p"],
                "oscillator": {"t_start": "10n", "t_stop": "30n", "cycles": 50,
                               "outputs": {"osc": ["out_p", "out_n"]}},
                "sweep": [{"name": "f_sweep", "values": list(SWEPT_LEVELS)}],
                "checks": {"osc_freq": {"min": 1.9e9, "max": 2.6e9}},
            }))
            with tempfile.TemporaryDirectory() as work:
                code, out, err = run_cli("run", str(tb_dir), "--subset-reason", "unit test",
                                         "--workdir", work)
                self.assertEqual(code, 0, err)
                self.assertIn("2/2 points ok", out)
                first = re.search(r"wrote (\S+)", out).group(1)
                code, out, err = run_cli("run", str(tb_dir), "--subset-reason", "unit test",
                                         "--tmax-scale", "0.5", "--workdir", work)
                self.assertEqual(code, 0, err)
                self.assertIn("2/2 points ok", out)
                self.assertIn("time-step check: maximum time step scaled by 0.5", out)
                second = re.search(r"wrote (\S+)", out).group(1)
                self.assertNotEqual(first, second)
                self.assertNotIn("2.5p", Path(first).read_text())
                self.assertIn("- **Maximum time step**: 2.5 ps (tran tmax)", Path(second).read_text())
                self.assertIn("scaled by 0.5", Path(second).read_text())
                for label, expected in SWEPT_LEVELS.items():
                    self.assertFrequency(first, label, expected)
                    self.assertFrequency(second, label, expected)
                code, out, err = run_cli("compare", str(tb_dir), Path(first).stem, Path(second).stem)
                self.assertEqual(code, 0, err)
                self.assertIn("2 point(s) matched by artifact id; 0 only in", out)
                largest = float(re.search(r"\| `osc_freq` \| 2 \| ([0-9.e+-]+) % \|", out).group(1))
                self.assertLess(largest, 0.001)  # the frequency does not move with the step
        finally:
            shutil.rmtree(hold)

    def assertFrequency(self, record, label, expected):
        from harness.runner import parse_measurements

        log = (Path(record).parent.parent / "corners" / Path(record).stem
               / f"tt_25c_3.30v_f_sweep-{label}.log")
        measured = parse_measurements(log.read_text())["osc_freq"]
        self.assertLess(abs(measured / expected - 1.0), 100e-6, f"{label} in {log.name}")


if __name__ == "__main__":
    unittest.main()
