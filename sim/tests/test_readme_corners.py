#!/usr/bin/env python3
"""``diagnostics/readme_corners.py`` of the coarse-code bench: the per-corner
section it prints for a record is the diagnostic's own bullets and code table
around a paragraph that states the corner's facts, and its one-line table is
the diagnostic's. No PDK and no ngspice is required.

    python3 -m unittest sim/tests/test_readme_corners.py -v
"""

from __future__ import annotations

import importlib.util
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
BENCH = str(SIM_DIR / "coarse-code-continuity")
sys.path.insert(0, str(SIM_DIR))

from test_coarse_code_continuity import curve, load_tuning, record_text, row  # noqa: E402


def load_readme():
    spec = importlib.util.spec_from_file_location(
        "readme_corners", SIM_DIR / BENCH / "diagnostics/readme_corners.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def codes(*sweeps):
    """Rows for codes 0, 1, 2, ... from one ``(current label, GHz)`` list each,
    ``None`` where a code does not oscillate."""
    return [point for code, points in enumerate(sweeps) for point in curve(code, points)]


THREE_POINTS = (("10u", 2.0), ("20u", 2.3), ("30u", 2.2))
OVERLAPPING = codes(THREE_POINTS, [("10u", 1.8), ("20u", 2.1), ("30u", 2.0)],
                    [("10u", 1.5), ("20u", 1.9), ("30u", 1.8)],
                    [("10u", None), ("20u", None), ("30u", None)])
GAPPED = codes([("10u", 2.0), ("20u", 2.3), ("30u", 2.2)],
               [("10u", 1.8), ("20u", 2.1), ("30u", 2.0)],
               [("10u", 1.5), ("20u", 1.75), ("30u", 1.7)],
               [("10u", None), ("20u", None), ("30u", None)])


class SectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tuning = load_tuning()
        cls.readme = load_readme()
        scratch = SIM_DIR / BENCH / "_build"
        scratch.mkdir(exist_ok=True)
        cls.work = Path(tempfile.mkdtemp(prefix="test-readme-", dir=scratch))
        cls.addClassCleanup(shutil.rmtree, cls.work, ignore_errors=True)
        cls.counter = 0

    def record(self, rows):
        cls = type(self)
        cls.counter += 1
        path = self.work / f"20261207-{cls.counter:06d}-abcdef0.md"
        path.write_text(record_text(rows))
        return self.tuning.parse_record(path)

    def summary(self, rows):
        record = self.record(rows)
        return self.tuning.summarise(self.tuning.read_corner(record))

    def test_the_section_is_the_heading_the_record_line_the_bullets_the_facts_and_the_code_table(self):
        record = self.record(OVERLAPPING)
        text = self.readme.section(record)
        heading, record_line, bullets = text.split("\n\n", 3)[:3]
        self.assertEqual(heading, "### tt transistors, typical resistors, 25 °C, 3.30 V")
        self.assertEqual(record_line, f"Record [`{record['id']}`](records/{record['id']}.md), "
                         "12 points, 1 s on the fleet.")
        summary = self.tuning.summarise(self.tuning.read_corner(record))
        self.assertEqual(bullets, "\n".join(self.tuning.summary_lines(summary)))
        facts, table = text.split("\n\n", 4)[3:5]
        self.assertEqual(facts, self.readme.facts(summary))
        self.assertEqual(table, self.tuning.code_table(summary) + "\n")

    def test_the_bullets_are_the_diagnostic_s_own_without_its_unrated_line(self):
        rows = [row(0, "10u", 2.0e9), row(0, "20u", 2.1e9, verdict="FAIL - x1_xm5_vdb_fwd max=1e-06 (got 0.0002)"),
                row(0, "30u", 2.2e9)]
        text = self.readme.section(self.record(rows))
        summary = self.summary(rows)
        bullets = [line for line in self.tuning.summary_lines(summary) if not line.startswith("- 1 point")]
        self.assertEqual(text.split("\n\n", 2)[2].split("\n\n", 1)[0], "\n".join(bullets))
        self.assertIn(self.tuning.code_table(summary), text)

    def test_the_facts_state_the_codes_the_top_the_extremes_and_the_run_down_to_the_lowest(self):
        text = self.readme.facts(self.summary(OVERLAPPING))
        self.assertIn("Codes 0 to 2 have a lock range; code 3 does not have one. 9 points sustain the "
                      "oscillation. The top is 2.3000 GHz at code 0 and 20 µA. No code has a minimum "
                      "inside the grid; the maxima lie at 20 µA (codes 0 to 2). There is no gap: the "
                      "codes' spans meet down to 1.5000 GHz, at code 2 and 10 µA; the stretch's 1.25 GHz "
                      "is not reached, and the nominal 2.578125 GHz is not inside the interval, the top "
                      "being 10.79 % under it. No oscillating point is outside the ratings.", text)

    def test_a_code_with_two_maxima_is_placed_at_its_highest_one_as_the_code_table_places_it(self):
        two_maxima = codes([("10u", 1.0), ("20u", 2.0), ("30u", 1.2), ("40u", 1.6), ("50u", 1.0)])
        summary = self.summary(two_maxima)
        text = self.readme.facts(summary)
        self.assertIn("the maxima lie at 20 µA (code 0)", text)
        self.assertNotIn("40 µA", text)

    def test_a_gap_is_stated_with_how_many_spans_break_and_the_lowest_frequency_reached_without_one(self):
        text = self.readme.facts(self.summary(GAPPED))
        self.assertIn("The spans break once, so the lowest frequency reached without a gap from the "
                      "top is 1.8000 GHz, at code 1 and 10 µA; ", text)
        self.assertNotIn("There is no gap", text)

    def test_the_top_frequency_bench_s_reading_is_named_beside_this_bench_s_top(self):
        summary = self.summary(OVERLAPPING)
        self.assertNotIn("top-frequency bench", self.readme.facts(summary))
        self.assertIn("The top is 2.3000 GHz at code 0 and 20 µA (the top-frequency bench: 2.2980 GHz "
                      "at 25 µA).", self.readme.facts(summary, top={"freq": 2.298e9, "set": 25e-6}))

    def test_a_top_at_the_grid_s_last_current_says_the_frequency_had_not_stopped_rising(self):
        rows = codes([("10u", 2.0), ("2048u", 2.3)], [("10u", 1.8), ("2048u", 1.9)],
                     [("10u", 1.5), ("2048u", 1.6)], [("10u", None), ("2048u", None)])
        self.assertIn("The top is 2.3000 GHz at code 0 and 2048 µA, the grid's last current, where the "
                      "frequency had not stopped rising.", self.readme.facts(self.summary(rows)))

    def test_the_points_outside_the_ratings_are_placed_and_counting_them_is_said_to_change_nothing(self):
        rows = [row(0, "10u", 2.0e9), row(0, "20u", 2.3e9), row(0, "30u", 2.2e9),
                row(0, "40u", 2.1e9, verdict="FAIL - x1_xm5_vdb_fwd max=1e-06 (got 0.0002)"),
                row(1, "10u", 1.8e9), row(1, "20u", 1.7e9),
                row(1, "30u", 1.72e9, verdict="FAIL - x2_xm5_vdb_fwd max=1e-06 (got 0.0001)"),
                row(1, "40u", 1.78e9, verdict="FAIL - x2_xm5_vdb_fwd max=1e-06 (got 0.0001)")]
        self.assertIn("The 3 points outside the ratings are codes 0 and 1, from 30 to 40 µA, where the "
                      "tail devices' junctions are forward-biased by up to 0.2 mV; counting them "
                      "changes nothing.", self.readme.facts(self.summary(rows)))

    def test_counting_a_point_outside_the_ratings_that_moves_the_reading_is_said_to(self):
        rows = [row(0, "10u", 2.0e9), row(0, "20u", 2.3e9, verdict="FAIL - x1_xm6_vdb max=3.63 (got 3.635)"),
                row(0, "30u", 2.2e9), row(1, "10u", 1.5e9), row(1, "20u", 1.9e9), row(1, "30u", 1.8e9)]
        self.assertIn("The 1 point outside the ratings is code 0, at 20 µA, where the take-off pair's "
                      "drains, the `clk` outputs, reach 3.6350 V, 5 mV above the 3.63 V supply; counting "
                      "it, the lowest frequency reached without a gap from the top is 2.0000 GHz, at "
                      "code 0 and 10 µA.", self.readme.facts(self.summary(rows)))

    def test_a_corner_where_nothing_has_a_lock_range_has_facts_that_say_so(self):
        text = self.readme.facts(self.summary(curve(0, [("10u", None), ("20u", None)])))
        self.assertIn("No code has a lock range at this corner.", text)
        self.assertNotIn("The top is", text)

    def test_the_heading_spells_a_negative_temperature_and_the_supply_the_readme_s_way(self):
        text = self.readme.section(self.record([row(0, "10u", 2.0e9, temp=-40, supply=3.63)]))
        self.assertTrue(text.startswith("### tt transistors, typical resistors, −40 °C, 3.63 V\n"))


class TableTests(unittest.TestCase):
    def test_the_one_line_table_is_the_diagnostic_s(self):
        tuning, readme = load_tuning(), load_readme()
        scratch = SIM_DIR / BENCH / "_build"
        scratch.mkdir(exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix="test-readme-table-", dir=scratch))
        self.addCleanup(shutil.rmtree, work, ignore_errors=True)
        path = work / "20261207-000000-abcdef0.md"
        path.write_text(record_text(GAPPED))
        record = tuning.parse_record(path)
        summary = tuning.summarise(tuning.read_corner(record))
        self.assertEqual(readme.table([record]), tuning.summary_table([summary]))


if __name__ == "__main__":
    unittest.main()
