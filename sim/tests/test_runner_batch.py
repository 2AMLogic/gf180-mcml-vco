#!/usr/bin/env python3
"""``runner.run_grid_batch``: the ``klt sim`` batch path, as one job and --
with ``units_per_job`` -- as a set of jobs that each fit the fleet's whole-job
ceiling, submitted and collected by one ``klt sim --batch-set`` invocation
(issue #7). ``klt`` is replaced by a fake that reads the requests it is given
and writes the reports the real client writes. No PDK and no ngspice required.

    python3 -m unittest sim/tests/test_runner_batch.py -v
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import ExperimentFixture, fake_pdk  # noqa: E402
from harness import corners, runner  # noqa: E402

STAMP = "open_pdks deadbeef"
KLT = "/fake/bin/klt"
LEVELS = ("64u", "128u", "256u")


class FakeKlt:
    """Writes what ``klt sim`` writes for the request(s) in ``argv``: one
    report per member (``<outdir>/<stem>/report.json``), each unit's streams,
    and, for a set, the aggregate envelope at ``--report-out``.

    ``members`` maps a request stem to what its fleet job did: ``None`` for a
    job that ran (the default), ``{"refused": "<error code>"}`` for one the
    fleet never admitted, ``{"stamp": "<text>"}`` for a worker at another PDK
    revision, ``{"missing": "vout"}`` for a unit whose deck printed no such
    measurement."""

    def __init__(self, value: str = "1.0000000000e+00"):
        self.value = value
        self.members: dict[str, dict] = {}
        self.calls: list[list[str]] = []
        self.dry_run = mock.Mock(returncode=1, stdout="", stderr=(
            "klt sim: request.batch.launch_timeout_s must be a positive number of seconds, "
            "at most 86400 (got 0)\n"))

    def __call__(self, argv, **_):
        self.calls.append(list(argv))
        assert argv[:2] == [KLT, "sim"], argv
        if "--dry-run" in argv:
            assert argv[argv.index("--backend") + 1] == "batch"
            assert json.loads(Path(argv[2]).read_text())["batch"]["launch_timeout_s"] == 0
            return self.dry_run
        outdir = Path(argv[argv.index("-o") + 1])
        envelope_path = Path(argv[argv.index("--report-out") + 1])
        if "--batch-set" in argv:
            start = argv.index("--batch-set") + 1
            requests = []
            for text in argv[start:]:
                if text.startswith("--"):
                    break
                requests.append(Path(text))
        else:
            requests = [Path(argv[2])]
        entries = []
        for request in requests:
            stem = request.name[: -len(".request.json")] if request.name.endswith(".request.json") \
                else request.stem
            # A set writes each member under <outdir>/<stem>/; a single request writes into <outdir>/.
            home = outdir / stem if "--batch-set" in argv else outdir
            fate = self.members.get(stem)
            report = None
            if fate is None or "stamp" in fate or "missing" in fate:
                report = self.report(request, home, fate or {})
            report_path = home / "report.json" if report is not None else None
            if report is not None and "--batch-set" not in argv:
                envelope_path.parent.mkdir(parents=True, exist_ok=True)
                envelope_path.write_text(json.dumps(report))
            entries.append({
                "request": str(request), "dir": str(home),
                "status": "error" if fate and "refused" in fate else "pass",
                "exit_code": 4 if fate and "refused" in fate else 0,
                "report": str(report_path) if report_path is not None else None,
                "error": {"message": "batch backend failed", "code": fate["refused"]}
                if fate and "refused" in fate else None,
            })
        if "--batch-set" in argv:
            envelope_path.parent.mkdir(parents=True, exist_ok=True)
            envelope_path.write_text(json.dumps({
                "schema_version": 1,
                "status": "pass" if all(e["status"] == "pass" for e in entries) else "error",
                "request_count": len(entries), "requests": entries}))
        elif not envelope_path.exists():
            envelope_path.parent.mkdir(parents=True, exist_ok=True)
            envelope_path.write_text(json.dumps({
                "status": "error",
                "error": {"message": "batch backend failed", "code": "batch_no_capacity"}}))
        return mock.Mock(returncode=4 if any(e["status"] == "error" for e in entries) else 0,
                         stdout="", stderr="")

    def report(self, request: Path, member_dir: Path, fate: dict) -> dict:
        document = json.loads(request.read_text())
        units = []
        for deck in document["decks"]:
            unit_dir = member_dir / deck["id"]
            unit_dir.mkdir(parents=True, exist_ok=True)
            lines = [f"m_{name} = {self.value}" for name in MEASURES if name != fate.get("missing")]
            (unit_dir / "stdout.bin").write_text("\n".join(lines) + "\n")
            (unit_dir / "stderr.bin").write_text("")
            units.append({
                "id": deck["id"], "status": "pass", "exit_code": 0, "timed_out": False,
                "duration_s": 1.5, "stdout": f"{deck['id']}/stdout.bin", "stderr": f"{deck['id']}/stderr.bin",
            })
        report = {
            "status": "pass", "units": units,
            "environment": {"remote": {"job_id": f"klt-sim-{member_dir.name}",
                                       "worker_environment": {"pdk": {"stamp_text": fate.get("stamp", STAMP)}}}},
        }
        (member_dir / "report.json").write_text(json.dumps(report))
        return report


MEASURES = ("vout",)


def grid(count: int) -> list[corners.PvtPoint]:
    levels = tuple(corners.SweepValue("tail_current", text, (("tail_current", text),)) for text in LEVELS)
    pvt = corners.build_grid(corners.resolve_corners(["tt", "ff"]), [25.0], [3.3])
    return corners.expand_sweep(pvt, [levels])[:count]


class BatchSetTests(ExperimentFixture):
    def setUp(self):
        super().setUp()
        self.tb = self.load({
            "netlist": "x.spice", "analyses": ["op"], "measure": {"vout": "v(a)"},
            "checks": {"vout": {"min": 0}},
            "nominal_supply_v": 3.3, "supply_tolerance": 0, "temperatures_c": [25],
        }, fragment="V1 a 0 1\n")
        self.pdk = fake_pdk(self.root / "pdk")
        self.fake = FakeKlt()
        patches = [mock.patch.object(runner.shutil, "which", return_value=KLT),
                   mock.patch.object(runner.subprocess, "run", self.fake)]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)
        self.work = self.root / "work"

    def run_batch(self, points, **options):
        return runner.run_grid_batch(self.tb, self.pdk, points, self.work, **options)

    def test_a_grid_that_fits_one_job_is_submitted_as_one_request(self):
        results = self.run_batch(grid(4))
        self.assertEqual([r.status for r in results], ["ok"] * 4)
        self.assertEqual([r.measurements["vout"] for r in results], [1.0] * 4)
        (argv,) = self.fake.calls
        self.assertNotIn("--batch-set", argv)
        self.assertEqual(argv[2], str(self.work / "klt_batch_request.json"))
        self.assertEqual(argv[argv.index("--backend") + 1], "batch")
        self.assertEqual(argv[argv.index("--wait-for-capacity") + 1], "600")
        self.assertEqual(results[0].log_path.read_text(), "m_vout = 1.0000000000e+00\n")

    def test_the_request_asks_the_job_for_as_many_workers_as_the_run_names(self):
        results = self.run_batch(grid(4), max_workers=2)
        self.assertEqual([r.status for r in results], ["ok"] * 4)
        request = json.loads((self.work / "klt_batch_request.json").read_text())
        self.assertEqual(request["options"], {"max_workers": 2, "timeout_s": runner.DEFAULT_TIMEOUT_S})

    def test_the_client_s_own_output_is_kept_beside_the_request_as_it_is_written(self):
        """``klt sim`` names its job on stderr first of all, then each refusal
        of a launch while it waits: the run keeps that stream in a file, so a
        job left pending is known by id before the client has exited."""
        def klt(argv, **options):
            options["stderr"].write("klt: batch job klt-sim-9eadc66cf083 submitting to "
                                    "s3://bucket/jobs/klt-sim-9eadc66cf083\n")
            return self.fake(argv)

        with mock.patch.object(runner.subprocess, "run", klt):
            self.run_batch(grid(4))
        self.assertEqual(
            (self.work / "klt_batch_client.log").read_text(),
            "klt: batch job klt-sim-9eadc66cf083 submitting to s3://bucket/jobs/klt-sim-9eadc66cf083\n")

    def test_a_submission_that_wrote_no_report_fails_naming_its_job(self):
        def klt(_argv, **options):
            options["stderr"].write(
                "klt sim: waiting for capacity: job klt-sim-515825857887: launch refused "
                "[batch_no_capacity] -- batch-fleet-provision.sh launch failed (exit 75)\n")
            return mock.Mock(returncode=1, stdout="", stderr="")

        with mock.patch.object(runner.subprocess, "run", klt):
            with self.assertRaisesRegex(runner.BatchRunError, "klt-sim-515825857887.*batch_no_capacity"):
                self.run_batch(grid(4))

    def test_a_grid_past_units_per_job_becomes_one_request_per_slice_of_the_grid(self):
        points = grid(6)
        results = self.run_batch(points, units_per_job=4, max_in_flight=3)
        self.assertEqual([r.status for r in results], ["ok"] * 6)  # grid order, not job order
        self.assertEqual([r.point.corner_id for r in results], [p.corner_id for p in points])
        (argv,) = self.fake.calls
        self.assertEqual(argv[:2], [KLT, "sim"])
        self.assertEqual(argv[argv.index("--batch-set") + 1: argv.index("--backend")], [
            str(self.work / "job-000.request.json"), str(self.work / "job-001.request.json")])
        self.assertEqual(argv[argv.index("--max-in-flight") + 1], "3")
        self.assertEqual(argv[argv.index("--wait-for-capacity") + 1], "600")
        self.assertNotIn("--capacity-retries", argv)
        self.assertEqual(argv[argv.index("-o") + 1], str(self.work / "klt_batch_out"))
        self.assertEqual(argv[argv.index("--report-out") + 1], str(self.work / "klt_batch_set.json"))
        self.assertEqual(argv[argv.index("--format") + 1], "json")
        first = json.loads((self.work / "job-000.request.json").read_text())
        second = json.loads((self.work / "job-001.request.json").read_text())
        self.assertEqual([d["id"] for d in first["decks"]], [p.corner_id for p in points[:4]])
        self.assertEqual([d["id"] for d in second["decks"]], [p.corner_id for p in points[4:]])
        for request in (first, second):
            self.assertEqual(request["backend"], "batch")
            self.assertEqual(request["batch"]["capacity_wait_s"], 600)
            self.assertEqual(request["options"]["max_workers"], 4)
            self.assertTrue(all(Path(d["deck"]).is_file() for d in request["decks"]))
        self.assertEqual(json.loads((self.work / "klt_batch_set.json").read_text())["request_count"], 2)
        # Every slice's logs and retained decks sit beside the run's, as for one job.
        self.assertEqual(results[5].log_path.read_text(), "m_vout = 1.0000000000e+00\n")
        self.assertTrue(all(r.deck_path.parent == self.work / "batch_decks" for r in results))

    def test_read_only_frozen_inputs_are_copied_once_for_every_slice(self):
        """A recorded run freezes the DUT and the fragment read-only; copy2 keeps
        that mode, so a second slice must not try to overwrite the copy."""
        for path in (*self.tb.dut_paths, self.tb.include_path):
            path.chmod(0o444)
            self.addCleanup(path.chmod, 0o644)
        results = self.run_batch(grid(4), units_per_job=2)
        self.assertEqual([r.status for r in results], ["ok"] * 4)

    def test_the_slices_are_balanced_when_the_grid_does_not_divide_evenly(self):
        self.run_batch(grid(5), units_per_job=2)
        sizes = [len(json.loads(Path(text).read_text())["decks"])
                 for text in self.fake.calls[0][3:6]]
        self.assertEqual(sizes, [2, 2, 1])

    def test_the_results_come_back_in_grid_order_however_the_envelope_lists_its_members(self):
        """Each report is collected with the points its own request staged, so
        a set whose envelope lists its members in another order than they were
        submitted -- as one whose jobs finished out of order does -- still
        yields every point of the grid, in grid order, from its own unit."""
        def klt(argv, **options):
            done = self.fake(argv, **options)
            envelope_path = Path(argv[argv.index("--report-out") + 1])
            envelope = json.loads(envelope_path.read_text())
            envelope["requests"].reverse()
            envelope_path.write_text(json.dumps(envelope))
            return done

        points = grid(5)
        with mock.patch.object(runner.subprocess, "run", klt):
            results = self.run_batch(points, units_per_job=2)
        self.assertEqual([r.status for r in results], ["ok"] * 5)
        self.assertEqual([r.point.corner_id for r in results], [p.corner_id for p in points])
        self.assertEqual([r.log_path.name for r in results], [f"{p.corner_id}.log" for p in points])

    def test_capacity_retries_are_asked_for_only_when_set(self):
        self.run_batch(grid(2))
        self.assertNotIn("--capacity-retries", self.fake.calls[0])
        self.run_batch(grid(4), units_per_job=1, capacity_retries=3)
        self.assertEqual(self.fake.calls[1][self.fake.calls[1].index("--capacity-retries") + 1], "3")

    def test_a_launch_timeout_enters_every_request_only_when_set(self):
        self.run_batch(grid(2))
        request = json.loads((self.work / "klt_batch_request.json").read_text())
        self.assertNotIn("launch_timeout_s", request["batch"])
        self.assertEqual(len(self.fake.calls), 1)
        self.run_batch(grid(2), launch_timeout_s=3000)
        request = json.loads((self.work / "klt_batch_request.json").read_text())
        self.assertEqual(request["batch"]["launch_timeout_s"], 3000)
        self.run_batch(grid(4), units_per_job=2, launch_timeout_s=3000)
        for index in range(2):
            request = json.loads((self.work / f"job-{index:03d}.request.json").read_text())
            self.assertEqual(request["batch"]["launch_timeout_s"], 3000)
        self.assertEqual(["--dry-run" in call for call in self.fake.calls], [False, True, False, True, False])

    def test_a_client_that_ignores_the_launch_timeout_never_submits(self):
        self.fake.dry_run = mock.Mock(returncode=0, stdout="klt sim --dry-run: valid", stderr="")
        for units in (None, 1):
            with self.subTest(units=units), self.assertRaisesRegex(runner.BatchRunError, "--launch-timeout.*klt"):
                self.run_batch(grid(2), units_per_job=units, launch_timeout_s=3600)
        self.assertEqual(len(self.fake.calls), 2)
        self.assertTrue(all("--dry-run" in call for call in self.fake.calls))

    def test_an_unrelated_dry_run_error_does_not_prove_timeout_support(self):
        self.fake.dry_run = mock.Mock(returncode=1, stdout="", stderr="unknown field: request.batch.launch_timeout_s")
        with self.assertRaisesRegex(runner.BatchRunError, "unknown field"):
            self.run_batch(grid(2), launch_timeout_s=10)
        self.assertEqual(len(self.fake.calls), 1)
        self.assertIn("--dry-run", self.fake.calls[0])

    def test_launch_timeout_outside_the_client_range_is_refused(self):
        for value in (0, 86401):
            with self.subTest(value=value), self.assertRaisesRegex(runner.BatchRunError, "--launch-timeout"):
                self.run_batch(grid(2), launch_timeout_s=value)
        self.assertEqual(self.fake.calls, [])

    def test_interrupted_retries_are_asked_for_only_when_set(self):
        self.run_batch(grid(2))
        self.assertNotIn("--retry-interrupted", self.fake.calls[0])
        self.run_batch(grid(4), units_per_job=1, retry_interrupted=2)
        self.assertEqual(self.fake.calls[1][self.fake.calls[1].index("--retry-interrupted") + 1], "2")

    def test_a_slice_the_fleet_never_admitted_fails_the_run_naming_it(self):
        self.fake.members["job-001"] = {"refused": "batch_no_capacity"}
        with self.assertRaisesRegex(runner.BatchRunError, "job-001.*batch_no_capacity"):
            self.run_batch(grid(4), units_per_job=2, capacity_retries=2)

    def test_every_slice_s_worker_must_be_at_the_pinned_revision(self):
        self.fake.members["job-001"] = {"stamp": "open_pdks feedface"}
        with self.assertRaisesRegex(runner.BatchRunError, "job-001.*feedface.*deadbeef"):
            self.run_batch(grid(4), units_per_job=2)

    def test_a_unit_without_a_measurement_is_a_failed_point_of_its_slice(self):
        self.fake.members["job-001"] = {"missing": "vout"}
        results = self.run_batch(grid(4), units_per_job=2)
        self.assertEqual([r.status for r in results], ["ok", "ok", "failed", "failed"])
        self.assertIn("measurements missing: vout", results[2].message)

    def test_a_grid_without_a_klt_on_path_cannot_run_on_the_batch_backend(self):
        with mock.patch.object(runner.shutil, "which", return_value=None):
            with self.assertRaisesRegex(runner.BatchRunError, "klt not found"):
                self.run_batch(grid(2), units_per_job=1)


class FlagTests(unittest.TestCase):
    def test_run_corner_and_point_take_the_batch_job_flags(self):
        import argparse

        from harness import cli

        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        for command in ("run", "corner", "point"):
            options = {opt: action for action in sub.choices[command]._actions for opt in action.option_strings}
            with self.subTest(command=command):
                self.assertEqual(options["--units-per-job"].default, None)
                self.assertEqual(options["--max-in-flight"].default, 4)
                self.assertIsNone(options["--launch-timeout"].default)
                self.assertEqual(options["--capacity-retries"].default, 0)
                self.assertEqual(options["--retry-interrupted"].default, 0)
        for text in ("0", "-1", "abc", "2.5"):
            with self.subTest(text=text), mock.patch("sys.stderr"):
                with self.assertRaises(SystemExit) as stopped:
                    cli.build_parser().parse_args(["run", "x", "--units-per-job", text])
                self.assertEqual(stopped.exception.code, 2)


def ok_results(tb, pdk, points, workdir, **_):
    """What ``run_grid_batch`` returns for points that all succeeded."""
    return [runner.PointResult(point=point, status="ok", measurements={"vout": 1.0}) for point in points]


class PassThroughTests(ExperimentFixture):
    def test_the_run_hands_its_batch_job_flags_to_the_batch_runner(self):
        from harness import cli

        self.load({
            "netlist": "x.spice", "analyses": ["op"], "measure": {"vout": "v(a)"},
            "checks": {"vout": {"min": 0}}, "nominal_supply_v": 3.3, "supply_tolerance": 0,
            "temperatures_c": [25], "corners": ["tt"],
        }, fragment="V1 a 0 1\n")
        with mock.patch.object(cli, "_resolve_pdk", return_value=fake_pdk(self.root / "pdk")), \
                mock.patch.object(cli, "_sections_ok", return_value=True), \
                mock.patch.object(cli, "_toolchain_preflight", return_value=("ngspice-47", {})), \
                mock.patch.object(cli, "run_grid_batch", side_effect=ok_results) as batch:
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                code = cli.main([
                    "run", str(self.tb_dir), "--corners", "tt", "--no-write", "--backend", "batch",
                    "--units-per-job", "800", "--max-in-flight", "3", "--capacity-retries", "2",
                    "--timeout-s", "900", "--launch-timeout", "3600",
                    "--retry-interrupted", "1",
                    "--workdir", str(self.root / "scratch"),
                ])
        self.assertEqual(code, 0)
        self.assertEqual(batch.call_args.kwargs["timeout_s"], 900)
        self.assertEqual(batch.call_args.kwargs["launch_timeout_s"], 3600)
        self.assertEqual(batch.call_args.kwargs["units_per_job"], 800)
        self.assertEqual(batch.call_args.kwargs["max_in_flight"], 3)
        self.assertEqual(batch.call_args.kwargs["capacity_retries"], 2)
        self.assertEqual(batch.call_args.kwargs["retry_interrupted"], 1)

    def test_a_batch_run_names_where_the_client_s_output_is_kept_before_it_submits(self):
        """The line comes before the grid runs, so the job's id is readable
        from that file while the client waits for capacity."""
        import contextlib
        import io
        import re

        from harness import cli

        self.load({
            "netlist": "x.spice", "analyses": ["op"], "measure": {"vout": "v(a)"},
            "checks": {"vout": {"min": 0}}, "nominal_supply_v": 3.3, "supply_tolerance": 0,
            "temperatures_c": [25], "corners": ["tt"],
        }, fragment="V1 a 0 1\n")
        with mock.patch.object(cli, "_resolve_pdk", return_value=fake_pdk(self.root / "pdk")), \
                mock.patch.object(cli, "_sections_ok", return_value=True), \
                mock.patch.object(cli, "_toolchain_preflight", return_value=("ngspice-47", {})), \
                mock.patch.object(cli, "run_grid_batch", side_effect=ok_results) as batch:
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                code = cli.main(["run", str(self.tb_dir), "--corners", "tt", "--no-write",
                                 "--backend", "batch", "--workdir", str(self.root / "scratch")])
        self.assertEqual(code, 0)
        text = out.getvalue()
        workspace = re.search(r"^scratch workspace: (\S+)$", text, re.MULTILINE)[1]
        self.assertIn(f"klt sim client log: {workspace}/klt_batch_client.log\n", text)
        self.assertLess(text.index("klt sim client log:"), text.index("points ok"))
        self.assertEqual(Path(batch.call_args.args[3]), Path(workspace))


if __name__ == "__main__":
    unittest.main()
