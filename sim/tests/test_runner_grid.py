#!/usr/bin/env python3
"""``runner.run_grid``: the local grid, serial and threaded. ``run_point`` is
replaced by a fake whose workers finish in a controlled order. No PDK and no
ngspice required.

    python3 -m unittest sim/tests/test_runner_grid.py -v
"""

from __future__ import annotations

import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from harness import corners, runner  # noqa: E402

WAIT_S = 30  # a lost worker fails the test instead of hanging it


class RunGridTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name) / "work"
        self.logs = Path(scratch.name) / "logs"
        self.points = corners.build_grid(corners.resolve_corners(["tt", "ff", "ss"]), [25.0], [3.3])
        self.ids = [point.corner_id for point in self.points]
        self.tb, self.pdk = object(), object()  # only ever handed on to run_point

    def run_grid(self, run_point, points=None, **options):
        with mock.patch.object(runner, "run_point", side_effect=run_point) as fake:
            results = runner.run_grid(self.tb, self.pdk, self.points if points is None else points,
                                      self.work, **options)
        return results, fake

    def simulate(self, _tb, _pdk, point, _workdir, **_):
        """The middle point's simulation fails; the others succeed."""
        if point.corner_id == self.ids[1]:
            return runner.PointResult(point=point, status="error", message="ngspice timed out")
        return runner.PointResult(point=point, status="ok",
                                  measurements={"vout": float(self.ids.index(point.corner_id))})

    def test_results_are_in_grid_order_whatever_order_the_workers_finish_in(self):
        done = {corner_id: threading.Event() for corner_id in self.ids}
        finished: list[str] = []

        def last_point_first(tb, pdk, point, workdir, **options):
            after = self.ids[self.ids.index(point.corner_id) + 1:][:1]
            if after and not done[after[0]].wait(WAIT_S):
                raise AssertionError(f"{after[0]} never finished")
            finished.append(point.corner_id)
            done[point.corner_id].set()
            return self.simulate(tb, pdk, point, workdir, **options)

        serial, _ = self.run_grid(self.simulate, jobs=1)
        threaded, _ = self.run_grid(last_point_first, jobs=len(self.points))

        self.assertEqual(finished, self.ids[::-1])
        self.assertEqual([r.point.corner_id for r in serial], self.ids)
        self.assertEqual([r.status for r in serial], ["ok", "error", "ok"])  # the failed point stays
        self.assertEqual(threaded, serial)

    def test_every_point_gets_the_grid_s_options(self):
        for jobs in (1, 2):
            with self.subTest(jobs=jobs):
                _, fake = self.run_grid(self.simulate, jobs=jobs, timeout_s=7,
                                        log_dir=self.logs, num_threads=3)
                self.assertCountEqual(fake.call_args_list, [
                    mock.call(self.tb, self.pdk, point, self.work, timeout_s=7,
                              log_dir=self.logs, num_threads=3)
                    for point in self.points])

    def test_an_empty_grid_returns_no_results(self):
        for jobs in (1, 2):
            with self.subTest(jobs=jobs):
                results, fake = self.run_grid(self.simulate, points=[], jobs=jobs)
                self.assertEqual(results, [])
                fake.assert_not_called()

    def test_a_worker_s_exception_reaches_the_caller(self):
        def missing(_tb, _pdk, point, _workdir, **_):
            raise runner.NgspiceMissing(point.corner_id)

        for jobs in (1, 2):
            with self.subTest(jobs=jobs), self.assertRaisesRegex(runner.NgspiceMissing, self.ids[0]):
                self.run_grid(missing, jobs=jobs)

    def test_duplicate_artifact_ids_are_refused_before_any_point_runs(self):
        for jobs in (1, 2):
            with self.subTest(jobs=jobs), mock.patch.object(runner, "run_point") as fake:
                with self.assertRaises(corners.DuplicateArtifactError):
                    runner.run_grid(self.tb, self.pdk, [*self.points, self.points[0]],
                                    self.work, jobs=jobs)
                fake.assert_not_called()


if __name__ == "__main__":
    unittest.main()
