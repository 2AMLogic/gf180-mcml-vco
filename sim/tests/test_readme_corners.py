#!/usr/bin/env python3
"""``diagnostics/readme_corners.py`` of the coarse-code bench: the per-corner
section it prints for a record is the diagnostic's own bullets and code table
around a paragraph that states the corner's facts, its one-line table is the
diagnostic's, and its coverage table holds a completed record per PVT
combination, no record twice and no time-step check. No PDK and no ngspice is
required.

    python3 -m unittest sim/tests/test_readme_corners.py -v
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
BENCH = str(SIM_DIR / "coarse-code-continuity")
sys.path.insert(0, str(SIM_DIR))

from harness.corners import resolve_corners  # noqa: E402
from test_coarse_code_continuity import (  # noqa: E402
    FAST_RECORD, curve, half_step_text, load_tuning, record_text, replay_fast_corner, retain_compact_points, row,
)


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

    def test_a_third_code_can_bridge_a_gap_between_numerical_neighbours(self):
        rows = codes([("10u", 1.1), ("20u", 1.2)], [("10u", 1.3), ("20u", 1.4)],
                     [("10u", 1.2), ("20u", 1.3)], [("10u", None), ("20u", None)])
        record = self.record(rows)
        section = self.readme.section(record)
        self.assertIn("- Gaps: none.", section)
        pairs = [line for line in section.splitlines() if line.startswith(("| 0 |", "| 1 |", "| 2 |", "| 3 |"))]
        self.assertEqual([line.strip("| ").split(" | ")[-2:] for line in pairs], [
            ["none", "1.200000 to 1.300000"],
            ["1.300000 (touch)", "none"],
            ["no range for 3", "--"],
            ["--", "--"],
        ])
        (_, document, _), = self.tuning.corner_documents(record)
        for line in pairs:
            self.assertIn(line, document)

    def test_pair_columns_preserve_holes_in_the_rated_lock_ranges(self):
        rows = curve(0, [("10u", 1.0), ("20u", 1.2), ("30u", 1.3), ("40u", 1.4), ("50u", 1.5)])
        rows[2] = row(0, "30u", 1.3e9, verdict="FAIL - vdb max=3.63 (got 3.638)")
        rows += curve(1, [("10u", 1.1), ("20u", 1.15), ("30u", None), ("40u", 1.45), ("50u", 1.6)])
        text = self.readme.section(self.record(rows))
        self.assertIn("| 1.100000 to 1.150000, 1.450000 to 1.500000 | 1.200000 to 1.400000 |", text)

    def test_the_facts_state_the_codes_the_top_the_extremes_and_the_run_down_to_the_lowest(self):
        text = self.readme.facts(self.summary(OVERLAPPING))
        self.assertIn("Codes 0 to 2 have a lock range; code 3 does not have one. 9 points pass the "
                      "provisional crossing and amplitude rule. The top is 2.3000 GHz at code 0 and 20 µA. No code has a minimum "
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

    def test_the_prose_the_code_table_and_the_facts_table_place_a_minimum_at_the_selector_s_sample(self):
        summary = self.summary(curve(0, [("10u", 2.0), ("20u", 1.80002), ("30u", 2.0), ("40u", 1.80001), ("50u", 2.0)]))
        minima = [change for change in summary.codes[0].changes if change.kind == "minimum"]
        self.assertEqual([self.tuning.ghz(c.before.freq) for c in minima], ["1.8000", "1.8000"])
        self.assertIs(summary.codes[0].extremum("minimum"), minima[1].before)
        self.assertIn("The minima lie at 40 µA (code 0), the maxima lie at 30 µA (code 0).",
                      self.readme.facts(summary))
        self.assertIn("| 0 | 10 | 40 | 1.8000 | 30 | 2.0000 |", self.tuning.code_table(summary))
        self.assertEqual(self.readme.facts_table([summary]).split("\n")[2].split(" | ")[4:6], ["10 µA", "40 µA"])

    def test_a_gap_is_stated_with_how_many_spans_break_and_the_lowest_frequency_reached_without_one(self):
        text = self.readme.facts(self.summary(GAPPED))
        self.assertIn("The spans break once, so the lowest frequency reached without a gap from the "
                      "top is 1.8000 GHz, at code 1 and 10 µA; ", text)
        self.assertNotIn("There is no gap", text)

    def test_disconnected_ranges_locate_the_reported_frequency_at_its_own_current(self):
        rows = curve(7, [("10u", 2.0), ("20u", 2.1), ("30u", None), ("40u", 2.3), ("50u", 2.4)])
        text = self.readme.facts(self.summary(rows))
        self.assertIn("2.3000 GHz, at code 7 and 40 µA", text)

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


class FactsTableTests(unittest.TestCase):
    """``--facts``: one row per covered corner with what the README's summary
    sentences state across corners."""

    @classmethod
    def setUpClass(cls):
        cls.tuning = load_tuning()
        cls.readme = load_readme()
        scratch = SIM_DIR / BENCH / "_build"
        scratch.mkdir(exist_ok=True)
        cls.work = Path(tempfile.mkdtemp(prefix="test-readme-facts-", dir=scratch))
        (cls.work / "records").mkdir()
        cls.addClassCleanup(shutil.rmtree, cls.work, ignore_errors=True)

    def summary_of(self, rows):
        path = self.work / "records" / "20261207-000000-abcdef0.md"
        path.write_text(record_text(rows))
        return self.tuning.summarise(self.tuning.read_corner(self.tuning.parse_record(path)))

    def facts_row(self, summary):
        """The facts table's header cells and its one row's cells."""
        lines = self.readme.facts_table([summary]).split("\n")
        return lines[0].split(" | "), lines[2].split(" | ")

    def row_of(self, rows):
        return self.facts_row(self.summary_of(rows))

    def pair_cells(self, rows):
        """The facts cell for codes 29 and 30, and those codes' pair columns of the code table."""
        summary = self.summary_of(rows)
        row29 = next(line for line in self.tuning.code_table(summary).split("\n") if line.startswith("| 29 |"))
        return self.facts_row(summary)[1][7], tuple(row29.strip("| ").split(" | ")[-2:])

    def test_a_row_places_code_0_names_the_codes_that_start_low_and_how_29_and_30_meet(self):
        low = (("8u", 1.0), ("12.69921u", 0.8), ("16u", 0.9))
        sweeps = [low for _ in range(31)]
        sweeps[0] = (("14.25438u", 2.0), ("20u", 1.8), ("30u", 2.2))
        sweeps[1] = (("8u", 1.9), ("12.69921u", 1.7), ("16u", 1.8))
        sweeps[8] = (("8u", 2.1), ("12.69921u", 1.9), ("16u", 2.0))
        sweeps[29] = (("8u", 1.5), ("12.69921u", 1.3), ("16u", 1.4))
        sweeps[30] = (("8u", 1.2), ("12.69921u", 1.0), ("16u", 1.1))
        header, cells = self.row_of(codes(*sweeps))
        self.assertEqual(header[4:9], [
            "Code 0's first rule pass", "Code 0's minimum at", "Codes with a first rule pass below 14.25438 µA",
            "Codes 29 and 30", "Codes 8, 16 and 24 over 7, 15 and 23"])
        self.assertEqual(cells[:7], ["| tt", "typical", "25", "3.30", "14.3 µA", "20 µA", "codes 1 to 30"])
        self.assertEqual(cells[7:9], ["do not share; miss by 100.0000 MHz", "yes, no, no"])
        self.assertEqual(cells[9:11], ["--", "--"])

    def test_a_code_that_does_not_oscillate_leaves_its_cells_empty(self):
        header, cells = self.row_of(codes(THREE_POINTS, THREE_POINTS, THREE_POINTS))
        self.assertEqual(len(cells), len(header))
        self.assertEqual(cells[4:6], ["10 µA", "--"])
        self.assertEqual(cells[7], "--")

    def test_a_corner_with_no_early_first_pass_says_none(self):
        late = (("16u", 1.0), ("20u", 0.8), ("30u", 0.9))
        header, cells = self.row_of(codes(*[late for _ in range(32)]))
        self.assertEqual(len(cells), len(header))
        self.assertEqual(cells[6], "none")

    def test_a_miss_s_width_is_taken_before_the_endpoints_are_rounded(self):
        # Rounded to six decimals in GHz the ends are 0.249016 and 0.264120.
        sweeps = [(("10u", 1.0), ("20u", 0.9)) for _ in range(29)]
        sweeps.append((("10u", 0.2641198), ("20u", 0.27)))
        sweeps.append((("10u", 0.24), ("20u", 0.2490162)))
        summary = self.summary_of(codes(*sweeps))
        self.assertEqual(self.facts_row(summary)[1][7], "do not share; miss by 15.1036 MHz")
        # The code table's own gap edges round the same bounds the width is taken from.
        self.assertEqual(self.tuning.adjacent_code_pair(summary.codes[29], summary.codes[30]).gaps,
                         ((0.2490162e9, 0.2641198e9),))

    def test_a_point_contact_is_a_share_with_no_miss(self):
        rows = curve(29, [("10u", 1.2), ("20u", 1.3)]) + curve(30, [("10u", 1.3), ("20u", 1.4)])
        self.assertEqual(self.pair_cells(rows), ("share", ("1.300000 (touch)", "none")))

    def test_a_pair_can_share_one_band_and_miss_in_another(self):
        rows = (curve(29, [("10u", 1.0), ("20u", 1.1), ("30u", 1.2), ("40u", 1.5), ("50u", 1.6)])
                + curve(30, [("10u", 1.05), ("20u", 1.2), ("30u", None), ("40u", 1.55), ("50u", 1.65)]))
        rows[2] = row(29, "30u", 1.2e9, verdict="FAIL - vdb max=3.63 (got 3.638)")
        self.assertEqual(self.pair_cells(rows),
                         ("share; miss by 300.0000 MHz",
                          ("1.050000 to 1.100000, 1.550000 to 1.600000", "1.200000 to 1.500000")))

    def test_a_pair_with_a_code_without_a_range_names_it_and_states_nothing_else(self):
        with_range = curve(29, [("10u", 1.2), ("20u", 1.3)])
        dead = curve(30, [("10u", None), ("20u", None)])
        self.assertEqual(self.pair_cells(with_range + dead), ("no range for 30", ("no range for 30", "--")))
        self.assertEqual(self.pair_cells(curve(29, [("10u", None), ("20u", None)]) + dead),
                         ("no range for 29 and 30", ("no range for 29 and 30", "--")))

    def test_the_last_two_cells_are_how_far_the_points_outside_the_ratings_went(self):
        outside = "FAIL - x1_xm6_vdb max=3.63 (got 3.6383); x1_xm5_vdb_fwd max=0 (got 0.000396)"
        _header, cells = self.row_of([row(0, "10u", 2.0e9, verdict=outside), row(0, "20u", 2.1e9),
                                      row(0, "30u", 2.2e9)])
        self.assertEqual(cells[9:11], ["3.6383 V", "0.396 mV"])

    def test_a_falling_stretch_that_tops_the_rising_one_is_named_with_its_excess(self):
        rows = (curve(0, [("10u", 2.0), ("20u", 1.5), ("30u", 1.9)])
                + curve(1, [("10u", 1.8), ("20u", 1.5), ("30u", 1.9)]))
        header, cells = self.row_of(rows)
        self.assertEqual(header[-1], "Falling stretch reaching above the rest |")
        self.assertEqual(cells[-1], "code 0, up to 100.0000 MHz |")


CURRENTS = [
    value["label"] if isinstance(value, dict) else value
    for axis in json.loads((SIM_DIR / BENCH / "testbench/tb.json").read_text())["sweep"]
    for value in axis["values"] if axis["name"] == "tail_current"
]


def corner_rows(mos="typical", res="res_typical", *, temp=25, supply=3.3, codes=range(32)):
    """Every code at every tail current of one PVT point: the 1472 rows of a
    completed corner."""
    rows = []
    process = next(c.name for c in resolve_corners(["mos_x_res"]) if c.sections == (mos, res))
    for code in codes:
        for tail in CURRENTS:
            cells = list(row(code, tail, 2.0e9, temp=temp, supply=supply))
            cells[0] = f"`{process}_{temp}c_{supply:.2f}v_load_code-{code}_tail_current-{tail}`"
            cells[1], cells[2] = mos, res
            rows.append(cells)
    return rows


class CoverageTests(unittest.TestCase):
    """``--coverage``: the matrix's coverage table."""

    @classmethod
    def setUpClass(cls):
        cls.tuning = load_tuning()
        cls.readme = load_readme()
        scratch = SIM_DIR / BENCH / "_build"
        scratch.mkdir(exist_ok=True)
        cls.work = Path(tempfile.mkdtemp(prefix="test-readme-coverage-", dir=scratch))
        (cls.work / "records").mkdir()
        cls.addClassCleanup(shutil.rmtree, cls.work, ignore_errors=True)
        cls.counter = 0

    def record(self, rows, step=None, status="characterized"):
        cls = type(self)
        cls.counter += 1
        path = self.work / "records" / f"20261207-{cls.counter:06d}-abcdef0.md"
        text = record_text(rows, status)
        if step is not None:
            text = text.replace("3.125 ps (tran tmax)", f"{step} ps (tran tmax)")
        path.write_text(text)
        record = self.tuning.parse_record(path)
        retain_compact_points(record)
        return record

    def cells(self, text):
        """``{(transistor, resistor, column): cell}`` of a printed table."""
        lines = text.split("\n")
        columns = [cell.strip() for cell in lines[0].strip("|").split("|")][2:]
        table = {}
        for line in lines[2:]:
            if not line.startswith("|"):
                break
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            for column, cell in zip(columns, cells[2:]):
                table[(cells[0], cells[1], column)] = cell
        return table

    def test_a_completed_record_fills_its_own_cell_from_a_scratch_directory(self):
        record = self.record(corner_rows())
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.work)
        text = load_readme().coverage([record])
        cells = self.cells(text)
        self.assertEqual(len(cells), 15 * 9)
        self.assertEqual(cells[("tt", "typical", "25 °C, 3.30 V")],
                         f"[`{record['id']}`](records/{record['id']}.md)")
        self.assertEqual(cells[("tt", "typical", "25 °C, 3.63 V")], "--")
        self.assertEqual(cells[("ff", "min", "125 °C, 2.97 V")], "--")
        self.assertEqual(sum(cell != "--" for cell in cells.values()), 1)
        self.assertIn("**1 of 135 corners recorded**", text)

    def test_the_cells_are_the_matrix_in_order(self):
        text = self.readme.coverage([self.record(corner_rows("ff", "res_ff", temp=-40, supply=3.63))])
        lines = text.split("\n")
        self.assertEqual(lines[0], "| Transistor | Resistor | " + " | ".join(
            f"{temp} °C, {supply:.2f} V"
            for temp in ("−40", "25", "125") for supply in (2.97, 3.30, 3.63)) + " |")
        self.assertEqual([(line.split("|")[1].strip(), line.split("|")[2].strip()) for line in lines[2:17]],
                         [(mos, res) for mos in ("tt", "ff", "ss", "fs", "sf")
                          for res in ("typical", "min", "max")])
        self.assertIn("| ff | min | -- | -- | [`", text)

    def test_a_later_completed_record_of_a_corner_held_is_a_duplicate_and_is_named(self):
        first = self.record(corner_rows())
        second = self.record(corner_rows())
        text = self.readme.coverage([second, first])
        self.assertIn(f"**1 of 135 corners recorded**", text)
        self.assertIn(f"[`{first['id']}`](records/{first['id']}.md)", self.cells(text)[
            ("tt", "typical", "25 °C, 3.30 V")])
        self.assertIn("Later completed records of corners already held are duplicates and are not "
                      f"counted: [`{second['id']}`](records/{second['id']}.md).", text)

    def test_a_record_short_of_the_grid_does_not_cover_its_corner(self):
        short = self.record(corner_rows(codes=range(31)))
        text = self.readme.coverage([short])
        self.assertEqual(sum(cell != "--" for cell in self.cells(text).values()), 0)
        self.assertIn("**0 of 135 corners recorded**", text)

    def test_a_record_with_a_failed_point_does_not_cover_its_corner(self):
        failed = self.record(corner_rows(), status="error")
        text = self.readme.coverage([failed])
        self.assertIn("**0 of 135 corners recorded**", text)

    def test_a_full_step_label_cannot_cover_a_corner_with_half_step_decks(self):
        full = (Path(BENCH) / "records/20261207-010915-d87033f.md").read_text()
        for name, old, new in (
            ("deck", "tran 3.125p 91n 0 3.125p", "tran 3.125p 91n 0 1.5625p"),
            ("stress", "**Stress maximum time step**: 3.125 ps", "**Stress maximum time step**: 1.5625 ps"),
            ("duplicate-tran", "tran 3.125p 91n 0 3.125p`", "tran 3.125p 91n 0 3.125p`\n  - `tran 3.125p 91n`"),
        ):
            with self.subTest(mismatch=name):
                path = self.work / f"mislabeled-{name}.md"
                path.write_text(full.replace(old, new))
                text = self.readme.coverage([self.tuning.parse_record(path)])
                self.assertIn("**0 of 135 corners recorded**", text)
                self.assertTrue(all(cell == "--" for cell in self.cells(text).values()))

    def test_wrong_grid_and_out_of_matrix_rows_never_increase_the_count(self):
        def wrong_current():
            rows = corner_rows()
            rows[0][0] = rows[0][0].replace("current-8u", "current-9u")
            rows[0][6] = "9u"
            return rows

        def mixed_temperature():
            rows = corner_rows()
            rows[-1][3] = "-40"
            return rows

        for rows in (wrong_current(), corner_rows(temp=26), mixed_temperature()):
            with self.subTest(first=rows[0][0], last_temperature=rows[-1][3]):
                text = self.readme.coverage([self.record(rows)])
                self.assertTrue(all(cell == "--" for cell in self.cells(text).values()))
                self.assertIn("**0 of 135 corners recorded**", text)

    def test_coverage_and_comparison_require_both_records_compact_evidence(self):
        names = ("full-bundle", "half-bundle")
        records = []
        for name, text in zip(names, replay_fast_corner(self.work, names), strict=True):
            path = self.work / "records" / f"{name}.md"
            path.write_text(text)
            records.append(self.tuning.parse_record(path))
        full, half = records

        def check(count, comparison):
            text = self.readme.coverage(records)
            self.assertIn(f"**{count} of 135 corners recorded**", text)
            self.assertEqual("Time-step check, not counted" in text, comparison)

        check(0, False)
        logs = Path(BENCH) / "corners" / FAST_RECORD
        half_path = retain_compact_points(half, logs)
        check(0, False)
        retain_compact_points(full, logs)
        check(1, True)
        original = half_path.read_text()
        first = "## " + half["points"][0]["corner-id"] + "\n"
        header, rest = original.split(first, 1)
        for label, text in (("missing", header + rest),
                            ("duplicate", original + first),
                            ("wrong id", header + "## different-id\n" + rest),
                            ("other record", original.replace("record half-bundle,", "record full-bundle,")),
                            ("empty block", header + first + rest[rest.index("## "):])):
            with self.subTest(bundle=label):
                half_path.write_text(text)
                check(1, False)
        half_path.write_text(original)
        (half_path.parent / "INCOMPLETE").touch()
        check(1, False)
        (half_path.parent / "INCOMPLETE").unlink()
        half_path.unlink()
        check(1, False)

    def test_coverage_links_the_matching_half_step_and_excludes_it_from_the_count(self):
        full = self.tuning.parse_record(Path(BENCH) / "records/20261207-010915-d87033f.md")
        half_path = self.work / "records/half.md"
        half_path.write_text(half_step_text(full["path"].read_text()))
        half = self.tuning.parse_record(half_path)
        retain_compact_points(half, Path(BENCH) / "corners" / FAST_RECORD)
        text = self.readme.coverage([full, half, self.record(corner_rows(), step=1.5625, status="error")])
        self.assertIn("**1 of 135 corners recorded**", text)
        self.assertIn("Time-step check, not counted: [`half`](records/half.md)", text)
        self.assertIn(f"(tuning/{full['id']}__vs__half.md)", text)
        self.assertIn("**0 of 135 corners recorded**", self.readme.coverage([half]))
        base, checks = self.tuning.split_records([full, half])
        self.assertEqual(text, self.readme.coverage(base, checks))

    def test_a_full_step_record_is_validated_once_for_its_cell_and_its_comparison(self):
        full = self.tuning.parse_record(Path(BENCH) / "records/20261207-010915-d87033f.md")
        half_path = self.work / "records/half.md"
        half_path.write_text(half_step_text(full["path"].read_text()))
        half = self.tuning.parse_record(half_path)
        retain_compact_points(half, Path(BENCH) / "corners" / FAST_RECORD)
        diag = self.readme.tuning()
        calls = []
        complete = diag.complete

        def counted(record):
            calls.append(record["id"])
            return complete(record)

        diag.complete = counted
        text = self.readme.coverage([full, half])
        self.assertIn(f"[`{full['id']}`](records/{full['id']}.md)",
                      self.cells(text)[("ff", "min", "−40 °C, 3.63 V")])
        self.assertIn(f"Time-step check, not counted: [`half`](records/half.md)", text)
        self.assertCountEqual(calls, [full["id"], half["id"]])

    def test_a_later_record_of_a_corner_already_held_is_still_offered_to_the_matcher(self):
        full_text, half_text = replay_fast_corner(self.work)
        latest = "20261226-000002-bbbbbbb"
        paths = {
            "20261226-000001-aaaaaaa": full_text.replace("open_pdks deadbeef", "open_pdks feedface"),
            latest: full_text,
            "20261226-000003-ccccccc": half_text,
        }
        for record_id, text in paths.items():
            path = self.work / "records" / f"{record_id}.md"
            path.write_text(text)
            retain_compact_points(self.tuning.parse_record(path), Path(BENCH) / "corners" / FAST_RECORD)
        records = [self.tuning.parse_record(self.work / "records" / f"{record_id}.md") for record_id in paths]
        text = self.readme.coverage(records)
        self.assertEqual(sum(cell != "--" for cell in self.cells(text).values()), 1)
        self.assertIn("[`20261226-000001-aaaaaaa`](records/20261226-000001-aaaaaaa.md)",
                      self.cells(text)[("ff", "min", "−40 °C, 3.63 V")])
        self.assertIn("duplicates and are not counted: "
                      f"[`{latest}`](records/{latest}.md).", text)
        self.assertIn("Time-step check, not counted: [`20261226-000003-ccccccc`](records/20261226-000003-ccccccc.md)",
                      text)
        self.assertIn(f"[Comparison with `{latest}`](tuning/{latest}__vs__20261226-000003-ccccccc.md)", text)


def separation(first, second):
    """The distance between the nearest frequencies of two codes that share
    none. A hole with the same code on both sides of it is not one."""
    return min(max(lo1, lo2) - min(hi1, hi2)
               for lo1, hi1 in first.intervals for lo2, hi2 in second.intervals)


class CommittedCoverageTests(unittest.TestCase):
    def test_the_separation_of_two_codes_skips_a_hole_within_one_of_them(self):
        first = SimpleNamespace(intervals=[(600e6, 650e6), (660e6, 700e6)])
        second = SimpleNamespace(intervals=[(300e6, 350e6)])
        self.assertEqual(separation(first, second), 250e6)
        self.assertEqual(separation(second, first), 250e6)

    def test_the_project_readme_counts_the_rated_gaps_between_codes_29_and_30(self):
        project_readme = (SIM_DIR.parent / "README.md").read_text()
        documented = re.search(
            r"At (\d+) of the (\d+) corners the two slowest codes do not meet on\s+"
            r"their rated ranges: at (\d+) of them they leave a gap of ([\d.]+) to ([\d.]+) MHz,\s+"
            r"at (\d+) by (\d+) MHz and more, and at (\d+) of them,[^\n]*\n"
            r"slowest code has no rated range",
            project_readme,
        )
        self.assertIsNotNone(documented, "Missing rated tuning gap breakdown in the project README")
        missed, covered, small, small_min, small_max, large, large_min, no_range = documented.groups()
        readme = load_readme()
        diag = readme.tuning()
        complete, _ = readme.complete_records(diag.load_records([]))
        held, _ = readme.completed_corners(complete)
        small_gaps = large_gaps = missing_ranges = 0
        for record in held.values():
            codes = diag.summarise(diag.read_corner(record)).codes
            pair = diag.adjacent_code_pair(codes[29], codes[30])
            if pair.no_range:
                self.assertEqual(pair.no_range, (30,), record["id"])
                missing_ranges += 1
            elif not pair.overlaps:
                gap_mhz = separation(codes[29], codes[30]) / 1e6
                if float(small_min) <= round(gap_mhz, 1) <= float(small_max):
                    small_gaps += 1
                else:
                    self.assertGreaterEqual(round(gap_mhz), int(large_min), record["id"])
                    large_gaps += 1

        self.assertEqual(len(held), int(covered), "covered corners")
        self.assertEqual(small_gaps + large_gaps + missing_ranges, int(missed), "corners where codes do not meet")
        self.assertEqual(small_gaps, int(small), "corners with a small gap")
        self.assertEqual(large_gaps, int(large), "corners with a large gap")
        self.assertEqual(missing_ranges, int(no_range), "corners with no rated range for code 30")

    def test_readme_and_decision_records_match_each_rows_status(self):
        repo = SIM_DIR.parent
        spec = (repo / "spec/target-spec.md").read_text()
        readme = (repo / "README.md").read_text().split("## Target specification\n", 1)[1]
        summary = [line.strip("| ").split(" | ") for line in readme.strip().split("\n\n", 1)[0].splitlines()[2:]]
        rows = [line.strip("| ").split(" | ") for line in spec.splitlines() if re.match(r"^\| \d+ \|", line)]
        self.assertEqual(len(rows), 9)
        self.assertEqual(summary, [[*row[1:4], row[-1]] for row in rows])
        for row in rows:
            record, status = row[-2:]
            with self.subTest(row=row[0]):
                self.assertIn(status, {"RATIFIED", "proposed"})
                path, = (repo / "spec/decision-records").glob(f"{record}-*.md")
                self.assertIn(f"- **Status: {status}**", path.read_text().splitlines())

    def test_row3_condition_applies_at_every_corner(self):
        spec = (SIM_DIR.parent / "spec/target-spec.md").read_text()
        row = next(line for line in spec.splitlines() if line.startswith("| 3 |"))
        condition = row.strip("| ").split(" | ")[4]
        self.assertTrue(condition.startswith("At every corner "))
        self.assertIn("2.5794140625 GHz", condition)

    def test_temperature_row_narrows_to_the_documented_device_range(self):
        repo = SIM_DIR.parent
        spec = (repo / "spec/target-spec.md").read_text()
        row = next(line for line in spec.splitlines() if line.startswith("| 2 |"))
        condition = row.strip("| ").split(" | ")[4]
        with self.subTest(document="target-spec.md"):
            self.assertIn("the row narrows through a superseding record", condition)

        path = repo / "spec/decision-records/DR-003-temperature-envelope-and-corner-set.md"
        decision = path.read_text().split("6. Compare", 1)[1].split("## Evidence", 1)[0]
        with self.subTest(document="DR-003"):
            self.assertIn(
                "documented operating range is narrower than this row, the row narrows "
                "through a superseding record",
                " ".join(decision.split()),
            )

    def test_spec_keeps_adjacent_code_overlap_and_sample_coverage_distinct(self):
        readme = load_readme()
        tuning = readme.tuning()
        complete, _ = readme.complete_records(tuning.load_records([]))
        held, _ = readme.completed_corners(complete)
        union_with_nominal = 0
        disjoint_pair_in_union = 0
        no_code_30_range = Counter()
        stretch_coverage = 0
        for record in held.values():
            summary = tuning.summarise(tuning.read_corner(record))
            stretch_coverage += summary.reaches_stretch
            codes = summary.codes
            if not codes[30].ranges:
                self.assertEqual(summary.corner[-1], 3.63, record["id"])
                rated_currents = tuple(sample.label for sample in codes[30].samples if sample.valid)
                no_code_30_range[rated_currents] += 1
            if summary.gaps or not summary.contains_nominal:
                continue
            union_with_nominal += 1
            for code in range(31):
                pair = tuning.adjacent_code_pair(codes[code], codes[code + 1])
                if not pair.no_range and not pair.overlaps:
                    disjoint_pair_in_union += 1
                    break

        spec = (SIM_DIR.parent / "spec/target-spec.md").read_text()
        tuning_row = next(line for line in spec.splitlines() if line.startswith("| 4 |"))
        slope_row = next(line for line in spec.splitlines() if line.startswith("| 5 |"))
        self.assertEqual(stretch_coverage, len(held))
        self.assertIn(f"contains 1.25 GHz in all {stretch_coverage} sampled readings", tuning_row)
        matches = union_with_nominal - disjoint_pair_in_union
        self.assertIn(
            f"Of the {union_with_nominal} corners with an ungapped union containing nominal, "
            f"{disjoint_pair_in_union} have an adjacent pair with no shared frequency",
            tuning_row,
        )
        self.assertIn(
            f"Across the {len(held)} corners, {matches} meet both sampled checks and "
            f"{len(held) - matches} miss at least one",
            tuning_row,
        )
        self.assertEqual(set(no_code_30_range), {(), ("8u",)})
        self.assertIn(
            f"Of those {no_code_30_range.total()} corners, {no_code_30_range[()]} have zero samples "
            f"passing the counting and stress checks and {no_code_30_range[('8u',)]} have one at 8 µA",
            slope_row,
        )

    def test_dr012_identifies_the_three_at_rest_points_on_provisional_lock_ranges(self):
        tuning = load_tuning()
        decision = (SIM_DIR.parent / "spec/decision-records/DR-012-start-up-row-owed.md").read_text()
        cases = re.findall(r"startup-no-kick/records/([^/]+)\.md\).*?"
                           r"coarse-code-continuity/records/([^/]+)\.md\).*?([\d.]+) mV", decision)
        self.assertEqual(len(cases), 3)
        for startup_id, tuning_id, amplitude in cases:
            with self.subTest(tuning_id=tuning_id):
                record, = tuning.load_records([tuning_id])
                reading = tuning.read_corner(record)
                starts = tuning.parse_record(SIM_DIR / "startup-no-kick/records" / f"{startup_id}.md")
                points = [p for p in starts["points"] if tuning.corner_of(p) == reading.corner
                          and p["load_code"] == "0" and p["tail_current"] == "64u"]
                self.assertEqual(len(points), 5)
                self.assertTrue(all(float(p["clk_vdiff_amp"]) < 0.00025 for p in points))
                lock = reading.codes[0].ranges[0]
                self.assertEqual((lock.samples[0].label, lock.samples[-1].label, lock.sign),
                                 ("64u", "71.83757u", 1))
                self.assertAlmostEqual(lock.samples[0].amp * 1000, float(amplitude), places=4)

    def test_record_notes_with_dates_match_their_record_ids(self):
        readme = (Path(BENCH) / "README.md").read_text()
        notes = re.findall(r"^\| \[`(\d{8}-[^`]+)`\].*?taken on (\S+)", readme, re.MULTILINE)
        self.assertTrue(notes, "Missing dated record notes in the bench README")
        for record_id, noted_date in notes:
            with self.subTest(record=record_id):
                record_date = datetime.strptime(record_id.split("-")[0], "%Y%m%d").date()
                self.assertEqual(noted_date, record_date.isoformat())

    def test_the_default_result_table_has_one_row_per_corner_in_the_readme(self):
        readme = (Path(BENCH) / "README.md").read_text()
        result = readme.split("## Result: one line per corner\n")[1].split("\n##", 1)[0]
        expected = [line for line in result.splitlines() if line.startswith("|")]
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(load_readme().main(["--table"]), 0)
        self.assertCountEqual(output.getvalue().splitlines(), expected)

    def test_the_readme_s_coverage_table_is_what_coverage_prints_of_the_committed_records(self):
        tuning, readme = load_tuning(), load_readme()
        text = readme.coverage(tuning.load_records([]))
        self.assertIn(text, (SIM_DIR / BENCH / "README.md").read_text())

    def test_the_readme_s_first_pass_grid_and_cross_corner_bounds_match_the_records(self):
        tuning, readme = load_tuning(), load_readme()
        complete, _ = readme.complete_records(tuning.load_records([]))
        held, _ = readme.completed_corners(complete)
        summaries = [tuning.summarise(tuning.read_corner(record)) for record in held.values()]
        text = (SIM_DIR / BENCH / "README.md").read_text()
        self.assertIn(readme.first_pass_table(summaries), text)
        falling = [excess for summary in summaries for excess in readme.falling_above(summary.codes).values()]
        self.assertIn(f"at {len(falling)} code and corner pairs", text)
        self.assertIn(f"by up to {max(falling) / 1e6:.1f} MHz", text)
        junction = max(value for summary in summaries for check, value in summary.worst.items()
                       if check.endswith("xm5_vdb_fwd"))
        self.assertIn(f"0.07 to {junction * 1e3:.2f} mV", text)

    def test_the_coverage_and_table_modes_validate_each_kept_record_once(self):
        readme = load_readme()
        diag = readme.tuning()
        base, halves = diag.partition_steps(diag.load_records([]))
        kept = sorted(record["id"] for record in base + halves)
        calls = []
        complete = diag.complete

        def counted(record):
            calls.append(record["id"])
            return complete(record)

        diag.complete = counted
        for mode in (["--coverage"], ["--table"], ["--facts"]):
            with self.subTest(mode=mode), redirect_stdout(io.StringIO()):
                self.assertEqual(readme.main(mode), 0)
            self.assertEqual(sorted(calls), kept)
            calls.clear()


if __name__ == "__main__":
    unittest.main()
