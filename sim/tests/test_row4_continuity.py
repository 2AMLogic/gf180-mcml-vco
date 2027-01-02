"""Row 4 merges the row 5 lock-interval spans and compares adjacent codes, with every endpoint's guard."""
import csv
import sys
import unittest
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SIM / "tuning-continuity-row4"), str(SIM / "tuning-slope-row5")]
import continuity
import intervals as row5

GUARD = 129_000 + 0.3 + 0.05  # one reading, as the row 5 difference guard reserves it twice
HERE = ("3.30", "typical", "res_typical", "25")
NOMINAL = continuity.NOMINAL_HZ


def interval(code, low, high, sign="falling", currents=(64.0, 128.0)):
    """One row of the row 5 interval table."""
    ends = (high, low) if sign == "falling" else (low, high)
    return dict(zip(continuity.KEY, HERE), code=code, sign=sign, samples=3, window_ns="16-40",
                set_low_uA=currents[0], set_high_uA=currents[1], loop_low_uA=currents[0], loop_high_uA=currents[1],
                f_at_low_Hz=ends[0], f_at_high_Hz=ends[1], span_low_Hz=low, span_high_Hz=high, coarse_ps=0.78125,
                fine_ps=0.390625, largest_step_change_Hz=1e4, smallest_difference_Hz=1e6,
                difference_guard_Hz=2 * GUARD, smallest_late_half_pp_V=0.2)


def sample(code, hz, ua=32.0, state="eligible"):
    return dict(zip(continuity.KEY, HERE), code=code, state=state, fine_Hz=hz, reference_bias_Hz=0.3,
                loop_set_uA=ua, window_ns="16-40")


def report(intervals, extra_samples=(), results=None, top=None):
    """Reduce one PVT point. Codes without an interval are quiet unless ``results`` says otherwise."""
    results = results or {}
    rated = {row["code"] for row in intervals}
    codes = [dict(zip(continuity.KEY, HERE), code=code,
                  result=results.get(code, continuity.RATED if code in rated else continuity.QUIET))
             for code in range(32)]
    samples = [sample(row["code"], hz, ua) for row in intervals
               for hz, ua in ((row["f_at_low_Hz"], row["set_low_uA"]), (row["f_at_high_Hz"], row["set_high_uA"]))]
    highest = max((row["span_high_Hz"] for row in intervals), default=3e9)
    row3 = dict(zip(continuity.KEY, HERE), code=0, loop_set_uA=5160.637, result="qualified",
                fine_Hz=highest if top is None else top, uncertainty_Hz=GUARD)
    components, pairs, _, corner = continuity.corner_report(HERE, codes, intervals, samples + list(extra_samples),
                                                            row3)
    return components, {row["code"]: row for row in pairs}, corner


# Three codes stepping down through the nominal frequency, each sharing 100 MHz with the next.
LADDER = [interval(0, 2.9e9, 3.3e9), interval(1, 2.5e9, 3.0e9), interval(2, 2.0e9, 2.6e9)]


class EndpointTests(unittest.TestCase):
    def test_two_endpoints_are_resolved_only_beyond_both_guards(self):
        at = lambda hz: (hz, 100.0)  # exactly representable, so the boundary itself is tested
        self.assertEqual(continuity.compare(at(1e9 + 201), at(1e9)), (201.0, 200.0, "shared"))
        self.assertEqual(continuity.compare(at(1e9 + 200), at(1e9))[2], "unresolved")
        self.assertEqual(continuity.compare(at(1e9 - 200), at(1e9))[2], "unresolved")
        self.assertEqual(continuity.compare(at(1e9 - 201), at(1e9)), (-201.0, 200.0, "apart"))

    def test_a_target_within_an_endpoint_guard_is_not_decided(self):
        low, high = (2.0e9, GUARD), (3.0e9, GUARD)
        self.assertEqual(continuity.contains(low, high, 2.5e9), "yes")
        self.assertEqual(continuity.contains(low, high, 2.0e9 + GUARD / 2), "unresolved")
        self.assertEqual(continuity.contains(low, high, 2.0e9 - GUARD / 2), "unresolved")
        self.assertEqual(continuity.contains(low, high, 2.0e9 - GUARD - 1), "no")
        self.assertEqual(continuity.contains(low, high, 3.0e9 + GUARD + 1), "no")

    def test_an_interval_keeps_the_current_at_each_end_of_its_span(self):
        falling = continuity.span_of(interval(3, 1.0e9, 1.2e9, "falling", (64.0, 128.0)))
        rising = continuity.span_of(interval(3, 1.0e9, 1.2e9, "rising", (64.0, 128.0)))
        self.assertEqual((falling["lo_uA"], falling["hi_uA"]), (128.0, 64.0))
        self.assertEqual((rising["lo_uA"], rising["hi_uA"]), (64.0, 128.0))
        self.assertEqual(falling["lo"], (1.0e9, GUARD))


class UnionTests(unittest.TestCase):
    def test_overlapping_spans_merge_into_one_component_from_the_top(self):
        components, pairs, corner = report(LADDER)
        (only,) = components
        self.assertEqual((only["high_Hz"], only["high_code"], only["low_Hz"], only["low_code"]), (3.3e9, 0, 2.0e9, 2))
        self.assertEqual((only["high_set_uA"], only["low_set_uA"]), (64.0, 128.0))
        self.assertEqual((corner["result"], corner["components"], corner["holds_nominal"]), ("met", 1, "yes"))
        self.assertEqual(corner["misses"], "")

    def test_a_resolved_gap_splits_the_union_and_fails_the_corner(self):
        components, _, corner = report([*LADDER, interval(3, 1.0e9, 1.9e9)])
        self.assertEqual([row["component"] for row in components], [1, 2])
        self.assertEqual((components[0]["below"], components[0]["gap_below_Hz"]), ("apart", 0.1e9))
        self.assertEqual(corner["result"], "not met")
        self.assertIn("break into 2 components", corner["misses"])
        # The top component is still the one reported against the nominal frequency and the stretch.
        self.assertEqual((corner["top_low_Hz"], corner["holds_nominal"], corner["holds_stretch"]), (2.0e9, "yes", "no"))

    def test_spans_closer_than_their_guards_are_not_joined_and_not_called_a_gap(self):
        components, pairs, corner = report([*LADDER, interval(3, 1.0e9, 2.0e9 + GUARD)])
        self.assertEqual(len(components), 2)
        self.assertEqual(components[0]["below"], "unresolved")
        self.assertEqual(pairs[2]["result"], "unresolved")
        self.assertEqual(corner["result"], "unresolved")
        self.assertEqual((corner["resolved_breaks"], corner["unresolved_breaks"]), (0, 1))

    def test_the_stretch_is_reported_from_the_top_component_alone(self):
        low = [interval(3, 1.5e9, 2.1e9), interval(4, 1.2e9, 1.6e9)]
        _, _, corner = report(LADDER + low)
        self.assertEqual((corner["result"], corner["holds_stretch"], corner["stretch"]), ("met", "yes", "met"))
        self.assertEqual((corner["top_low_Hz"], corner["top_low_code"]), (1.2e9, 4))
        _, _, corner = report(LADDER + low[:1])
        self.assertEqual((corner["result"], corner["holds_stretch"], corner["stretch"]), ("met", "no", "not met"))

    def test_a_union_that_misses_the_nominal_frequency_fails(self):
        _, _, corner = report(LADDER[:1])
        self.assertEqual((corner["holds_nominal"], corner["result"]), ("no", "not met"))
        self.assertIn("2,578,125,000 Hz", corner["misses"])

    def test_targets_below_an_unresolved_break_are_not_independent_misses(self):
        onset = sample(1, -1.0, 32.0, "unresolved persistence")
        upper = interval(0, 2.8e9, 3.3e9)
        _, _, corner = report([upper, interval(1, 1.0e9, 2.7e9)], [onset])
        self.assertEqual((corner["holds_nominal"], corner["holds_stretch"]), ("no", "no"))
        self.assertEqual((corner["result"], corner["stretch"]), ("unresolved", "unresolved"))
        # Even closing the break would leave both targets below every span.
        _, _, corner = report([upper, interval(1, 2.6e9, 2.7e9)], [onset])
        self.assertEqual((corner["result"], corner["stretch"]), ("not met", "not met"))

    def test_a_nominal_frequency_inside_the_lower_guard_is_unresolved(self):
        _, _, corner = report([interval(0, NOMINAL - GUARD / 2, 3.3e9)])
        self.assertEqual((corner["holds_nominal"], corner["result"]), ("unresolved", "unresolved"))

    def test_a_qualifying_reading_above_the_union_means_it_does_not_start_at_the_top(self):
        # A sustained, rated sample outside every interval, above the top component.
        _, _, corner = report(LADDER, extra_samples=[sample(0, 3.4e9, 16.0)])
        self.assertEqual((corner["reaches_highest_qualifying"], corner["result"]), ("no", "not met"))
        self.assertEqual(corner["highest_qualifying_at"], "row 5 sample, code 0, 16 uA")
        # So does a row 3 top the union never reaches.
        _, _, corner = report(LADDER, top=3.5e9)
        self.assertEqual((corner["row3_top_inside"], corner["result"]), ("no", "not met"))
        self.assertTrue(corner["highest_qualifying_at"].startswith("row 3 table"))

    def test_an_undecided_end_of_the_only_component_keeps_a_missed_target_unresolved(self):
        failed, quiet = "failed measurement", continuity.QUIET
        for name, target in (("result", NOMINAL), ("stretch", continuity.STRETCH_HZ)):
            for sign, outward, inward in (("falling", 256.0, 32.0), ("rising", 32.0, 256.0)):
                with self.subTest(target=name, sign=sign):
                    rows = [interval(0, target + 2e6, 3.3e9, sign)]
                    (only,), _, corner = report(rows, [sample(0, -1.0, outward, failed)])
                    self.assertEqual((corner[name], corner["components"]), ("unresolved", 1))
                    # The measured end and what it holds are reported as they stand.
                    self.assertEqual((only["low_Hz"], corner["top_low_Hz"]), (target + 2e6, target + 2e6))
                    self.assertEqual(corner["holds_nominal" if name == "result" else "holds_stretch"], "no")
                    self.assertEqual((only["low_undecided"], only["high_undecided"]),
                                     (f"code 0 at {outward:g} uA (failed measurement)", ""))
                    # A quiet neighbour there, or an undecided one at the other end, decides the miss.
                    for other in (sample(0, -1.0, outward, quiet), sample(0, -1.0, inward, failed)):
                        self.assertEqual(report(rows, [other])[2][name], "not met")
        _, _, corner = report([interval(0, NOMINAL + 2e6, 3.3e9)], [sample(0, -1.0, 256.0, failed)])
        self.assertEqual(corner["misses"], "the top component does not hold 2,578,125,000 Hz (not resolved), "
                                           "awaiting code 0 at 256 uA (failed measurement)")

    def test_an_undecided_top_end_keeps_a_higher_target_or_witness_unresolved(self):
        failed = sample(0, -1.0, 32.0, "failed measurement")
        quiet = sample(0, -1.0, 32.0, continuity.QUIET)
        below = [interval(0, 2.0e9, 2.5e9)]  # the nominal frequency lies above the whole component
        self.assertEqual(report(below, [failed])[2]["result"], "unresolved")
        self.assertEqual(report(below, [quiet])[2]["result"], "not met")
        _, _, corner = report(LADDER, [failed], top=3.5e9)
        self.assertEqual((corner["reaches_highest_qualifying"], corner["row3_top_inside"]), ("no", "no"))
        self.assertEqual((corner["top_high_Hz"], corner["result"]), (3.3e9, "unresolved"))
        self.assertIn("below the highest qualifying reading (not resolved), awaiting code 0 at 32 uA", corner["misses"])
        self.assertEqual(report(LADDER, [quiet], top=3.5e9)[2]["result"], "not met")

    def test_an_undecided_end_does_not_excuse_an_independent_miss(self):
        # The low end could still reach the nominal frequency, but adjacent codes 1 and 2 are apart.
        rows = [interval(0, 2.9e9, 3.3e9), interval(1, 2.6e9, 3.0e9), interval(2, 1.0e9, 2.0e9)]
        failed = sample(0, -1.0, 256.0, "failed measurement")
        _, pairs, corner = report(rows, [failed])
        self.assertEqual((pairs[1]["result"], corner["result"], corner["stretch"]), ("apart", "not met", "not met"))
        # Nor does one below a resolved break, which the top component cannot reach.
        rows = [interval(0, 2.6e9, 3.3e9), interval(1, 1.0e9, 2.0e9)]
        _, _, corner = report(rows, [sample(1, -1.0, 256.0, "failed measurement")])
        self.assertEqual(corner["result"], "not met")
        self.assertIn("does not hold 2,578,125,000 Hz", corner["misses"])
        self.assertNotIn("(not resolved)", corner["misses"])

    def test_an_undecided_end_could_run_past_the_next_component(self):
        # Code 2 holds the lowest component. Its high end could pass the middle one and reach the top.
        rows = [interval(0, 2.5e9, 3.3e9), interval(4, 1.8e9, 2.2e9), interval(2, 1.0e9, 1.5e9)]
        components, _, corner = report(rows, [sample(2, -1.0, 32.0, "failed measurement")])
        self.assertEqual([row.get("below") for row in components], ["unresolved", "unresolved", None])
        self.assertEqual(corner["result"], "unresolved")
        self.assertEqual(report(rows)[2]["result"], "not met")

    def test_samples_outside_the_ratings_do_not_count_as_the_top(self):
        _, _, corner = report(LADDER, extra_samples=[sample(0, 3.4e9, 16.0, state="stress excursion")])
        self.assertEqual((corner["reaches_highest_qualifying"], corner["result"]), ("yes", "met"))

    def test_a_point_without_measurements_is_not_measured(self):
        codes = [dict(zip(continuity.KEY, HERE), code=code, result="not measured") for code in range(32)]
        components, pairs, code_rows, corner = continuity.corner_report(HERE, codes, [], [], None)
        self.assertEqual((components, pairs, code_rows), ([], [], []))
        self.assertEqual((corner["result"], corner["stretch"]), ("not measured", "not measured"))


class PairTests(unittest.TestCase):
    def test_a_pair_reports_the_endpoints_of_its_shared_frequencies(self):
        _, pairs, _ = report(LADDER)
        self.assertEqual((pairs[0]["result"], pairs[0]["shared_low_Hz"], pairs[0]["shared_high_Hz"]),
                         ("shared", 2.9e9, 3.0e9))
        self.assertEqual(pairs[0]["margin_Hz"], 0.1e9)
        self.assertEqual(pairs[0]["guard_Hz"], 2 * GUARD)

    def test_a_pair_with_several_intervals_reports_its_widest_shared_stretch(self):
        first = [interval(0, 3.0e9, 3.1e9), interval(0, 2.5e9, 2.9e9, "rising", (256.0, 512.0))]
        second = [interval(1, 2.4e9, 2.55e9), interval(1, 2.7e9, 3.02e9, "rising", (256.0, 512.0))]
        _, pairs, _ = report(first + second)
        self.assertEqual((pairs[0]["shared_low_Hz"], pairs[0]["shared_high_Hz"]), (2.7e9, 2.9e9))
        self.assertEqual((pairs[0]["code_interval"], pairs[0]["next_code_interval"]),
                         ("256-512 uA rising", "256-512 uA rising"))

    def test_a_bridged_pair_still_fails_and_names_the_code_that_bridges_it(self):
        # Codes 1 and 2 leave 2.40 to 2.45 GHz between them; code 3 holds all of it.
        rows = [interval(0, 2.9e9, 3.3e9), interval(1, 2.45e9, 3.0e9), interval(2, 2.0e9, 2.40e9),
                interval(3, 1.9e9, 2.5e9)]
        components, pairs, corner = report(rows)
        self.assertEqual(len(components), 1)
        pair = pairs[1]
        self.assertEqual((pair["result"], pair["gap_low_Hz"], pair["gap_high_Hz"]), ("apart", 2.40e9, 2.45e9))
        self.assertEqual((pair["gap_low_code"], pair["gap_high_code"]), (2, 1))
        self.assertEqual((pair["bridged"], pair["bridging_codes"]), ("yes", "3"))
        self.assertEqual((corner["result"], corner["pairs_apart_list"]), ("not met", "1-2"))
        self.assertIn("adjacent codes share no frequency: 1-2", corner["misses"])

    def test_an_unbridged_pair_says_whether_withheld_readings_of_the_two_codes_meet(self):
        rows = [*LADDER, interval(3, 1.0e9, 1.9e9)]
        _, pairs, _ = report(rows)
        self.assertEqual((pairs[2]["bridged"], pairs[2]["qualifying_readings"]), ("no", "apart"))
        self.assertEqual(pairs[2]["qualifying_readings_gap_Hz"], 0.1e9)
        # Code 3 has a sustained, rated sample at 2.05 GHz that no interval holds.
        _, pairs, corner = report(rows, extra_samples=[sample(3, 2.05e9, 16.0)])
        self.assertEqual(pairs[2]["result"], "apart")
        self.assertEqual(pairs[2]["qualifying_readings"], "overlap outside the lock intervals")
        self.assertEqual((pairs[2]["lower_code_highest_qualifying_Hz"], pairs[2]["lower_code_highest_set_uA"]),
                         (2.05e9, 16.0))
        self.assertEqual(corner["result"], "not met")

    def test_a_quiet_code_is_not_a_gap(self):
        _, pairs, corner = report(LADDER)
        self.assertEqual((pairs[2]["result"], pairs[2]["reason"]), ("no span", "code 3: no observed oscillation"))
        self.assertEqual((corner["pairs_shared"], corner["pairs_without_span"], corner["pairs_open"]), (2, 29, 0))
        self.assertEqual(corner["result"], "met")

    def test_an_undecided_onset_leaves_the_pair_and_break_unresolved_without_extending_the_span(self):
        rows = [*LADDER, interval(3, 1.0e9, 1.9e9)]
        onset = sample(3, -1.0, 32.0, "unresolved persistence")
        components, pairs, corner = report(rows, [onset])
        self.assertEqual((pairs[2]["result"], pairs[2]["margin_Hz"]), ("unresolved", -0.1e9))
        self.assertIn("unresolved persistence", pairs[2]["reason"])
        self.assertEqual((components[0]["below"], components[1]["high_Hz"]), ("unresolved", 1.9e9))
        self.assertEqual((corner["resolved_breaks"], corner["unresolved_breaks"]), (0, 1))
        self.assertEqual((corner["result"], corner["pairs_apart_list"], corner["pairs_unresolved"]),
                         ("unresolved", "", 1))
        self.assertNotIn("within the guard", corner["misses"])

        # This onset could raise code 3's high end, not lower its low end towards code 4.
        components, pairs, corner = report([*rows, interval(4, 0.5e9, 0.9e9)], [onset])
        self.assertEqual([row.get("below") for row in components], ["unresolved", "apart", None])
        self.assertEqual((pairs[3]["result"], corner["pairs_apart_list"], corner["result"]),
                         ("apart", "3-4", "not met"))

    def test_an_undecided_neighbour_at_the_upper_spans_low_end_respects_the_slope(self):
        for sign, ua in (("rising", 32.0), ("falling", 256.0)):
            with self.subTest(sign=sign):
                rows = [interval(0, 2.5e9, 3.3e9, sign), interval(1, 1.8e9, 2.4e9)]
                failed = sample(0, -1.0, ua, "failed measurement")
                components, pairs, corner = report(rows, [failed])
                self.assertEqual((components[0]["below"], pairs[0]["result"], corner["result"]),
                                 ("unresolved", "unresolved", "unresolved"))
                # An actual overlap still decides the pair.
                _, pairs, corner = report([rows[0], interval(1, 1.8e9, 2.6e9)], [failed])
                self.assertEqual((pairs[0]["result"], corner["result"]), ("shared", "met"))

    def test_quiet_and_unrated_samples_block_an_undecided_current_farther_out(self):
        rows = [*LADDER, interval(3, 1.0e9, 1.9e9)]
        for state in (continuity.QUIET, "stress excursion"):
            with self.subTest(state=state):
                samples = [sample(3, 2.1e9, 32.0, state), sample(3, -1.0, 16.0, "unresolved persistence")]
                components, pairs, corner = report(rows, samples)
                self.assertEqual((components[0]["below"], pairs[2]["result"], corner["result"]),
                                 ("apart", "apart", "not met"))

    def test_a_superseded_onset_does_not_reopen_a_decided_gap(self):
        rows = [*LADDER, interval(3, 1.0e9, 1.9e9)]
        samples = [dict(sample(3, -1.0, 32.0, continuity.QUIET), window_ns="16-640"),
                   sample(3, -1.0, 32.0, "superseded by the longer window")]
        components, pairs, _ = report(rows, samples)
        self.assertEqual((components[0]["below"], pairs[2]["result"]), ("apart", "apart"))

    def test_a_code_that_oscillates_without_an_interval_leaves_its_pairs_and_the_corner_open(self):
        waiting = "sustained oscillation, NO rated interval"
        _, pairs, corner = report(LADDER, results={3: waiting})
        self.assertEqual((pairs[2]["result"], pairs[2]["reason"]), ("open", f"code 3: {waiting}"))
        self.assertEqual((pairs[3]["result"], corner["pairs_open"]), ("open", 2))
        self.assertEqual((corner["result"], corner["codes_open"]), ("unresolved", "3"))

    def test_a_break_is_not_a_resolved_failure_while_a_code_that_could_bridge_it_is_open(self):
        rows = [*LADDER, interval(4, 1.0e9, 1.9e9)]
        _, _, corner = report(rows, results={3: "not measured"})
        self.assertEqual((corner["components"], corner["result"]), (2, "unresolved"))
        self.assertIn("(not resolved)", corner["misses"])
        # Adjacent codes that are both measured and apart fail whatever else is open.
        _, _, corner = report([*rows, interval(5, 0.5e9, 0.9e9)], results={3: "not measured"})
        self.assertEqual((corner["result"], corner["pairs_apart_list"]), ("not met", "4-5"))


class TableTests(unittest.TestCase):
    def tables(self, intervals, published):
        rated = {row["code"] for row in intervals}
        codes = [dict(zip(continuity.KEY, HERE), code=code,
                      result=continuity.RATED if code in rated else continuity.QUIET) for code in range(32)]
        codes += [dict(zip(continuity.KEY, ("2.97", *HERE[1:])), code=code, result="not measured")
                  for code in range(32)]
        samples = [sample(row["code"], hz) for row in intervals for hz in (row["span_low_Hz"], row["span_high_Hz"])]
        row3 = [dict(zip(continuity.KEY, HERE), code=0, loop_set_uA=64.0, result="qualified", fine_Hz=3.3e9,
                     uncertainty_Hz=GUARD)]
        return continuity.reduce(dict(codes=codes, intervals=intervals, samples=samples), row3, published)

    def test_an_interval_is_traced_to_the_row_5_table_or_to_a_refinement(self):
        tables = self.tables(LADDER, published=LADDER[:2])
        self.assertEqual([row["source"] for row in tables["intervals"]],
                         ["row 5 interval table", "row 5 interval table", "row 4 refinement"])

    def test_each_code_of_a_measured_point_states_its_spans_and_why_it_has_none(self):
        tables = self.tables([*LADDER, interval(2, 1.8e9, 1.9e9, "rising", (256.0, 512.0))], published=LADDER)
        rows = {row["code"]: row for row in tables["codes"]}
        self.assertEqual(len(rows), 32)
        self.assertEqual((rows[2]["intervals"], rows[2]["load_fingers_on"], rows[2]["components"]), (2, 29, "1 2"))
        self.assertEqual(rows[2]["spans"], "64-128 uA falling 2000000000.0-2600000000.0 Hz; "
                                           "256-512 uA rising 1800000000.0-1900000000.0 Hz")
        self.assertEqual((rows[2]["lowest_qualifying_Hz"], rows[2]["highest_qualifying_Hz"]), (1.8e9, 2.6e9))
        self.assertEqual((rows[31]["row5_result"], rows[31]["intervals"], rows[31]["spans"]),
                         ("no observed oscillation", 0, ""))
        self.assertNotIn("lowest_qualifying_Hz", rows[31])

    def test_every_point_has_a_corner_row_and_only_measured_points_have_pair_rows(self):
        tables = self.tables(LADDER, published=LADDER)
        self.assertEqual([(row["rail_V"], row["result"]) for row in tables["corners"]],
                         [("2.97", "not measured"), ("3.30", "met")])
        self.assertEqual(len(tables["pairs"]), 31)
        self.assertEqual({row["rail_V"] for row in tables["pairs"]}, {"3.30"})
        summary = continuity.summary(tables)
        self.assertIn("3.30 V: 1/45 combinations measured; target met 1", summary[1])
        self.assertTrue(all(line.endswith("qualification OPEN") for line in summary))

    def test_the_report_tables_are_replaced_between_their_markers(self):
        tables = self.tables(LADDER, published=LADDER)
        names = list(continuity.blocks(tables, tables))
        text = "intro\n" + "".join(f"<!-- row4:{name} -->\nstale\n<!-- /row4:{name} -->\nprose\n" for name in names)
        filled = continuity.fill(text, tables, tables)
        self.assertNotIn("stale", filled)
        self.assertEqual(filled.count("prose"), len(names))
        self.assertEqual(continuity.fill(filled, tables, tables), filled)
        with self.assertRaises(ValueError):
            continuity.fill("no markers", tables, tables)

    def test_the_report_shows_what_the_refinement_runs_changed(self):
        before = self.tables([*LADDER, interval(3, 1.0e9, 1.9e9)], published=LADDER)
        after = self.tables([*LADDER, interval(3, 1.0e9, 2.1e9)], published=LADDER)
        line = continuity.blocks(after, before)["refinement"].splitlines()[-1]
        self.assertIn("| 2 → 1 | 2.000000 → 1.000000 | no → yes | 1 → 0 | 2–3 → — |", line)
        same = continuity.blocks(after, after)["refinement"].splitlines()[-1]
        self.assertIn("| 1 | 1.000000 | yes | 0 | — |", same)

    def test_a_sample_logged_by_a_refinement_run_is_listed_whole(self):
        rated = {row["code"] for row in LADDER}
        codes = [dict(zip(continuity.KEY, HERE), code=code,
                      result=continuity.RATED if code in rated else continuity.QUIET) for code in range(32)]
        samples = [dict(sample(row["code"], hz), fine_log="tuning-slope-row5/corners/earlier/point.log")
                   for row in LADDER for hz in (row["span_low_Hz"], row["span_high_Hz"])]
        samples.append(dict(sample(3, -1.0, 90.5, state="unresolved persistence"), late_half_pp_V=0.028,
                            fine_log="tuning-slope-row5/corners/refined/point.log"))
        lock = dict(codes=codes, intervals=LADDER, samples=samples)
        tables = continuity.reduce(lock, [], LADDER, refinement_records=["refined"])
        (listed,) = tables["refinements"]
        self.assertEqual((listed["code"], listed["state"], listed["late_half_pp_V"]), (3, "unresolved persistence", 0.028))
        self.assertEqual(continuity.reduce(lock, [], LADDER)["refinements"], [])

    def test_the_refinement_table_shows_a_point_without_a_top_component_as_absent(self):
        none, some = self.tables([], published=[]), self.tables(LADDER, published=LADDER)
        line = lambda after, before: continuity.blocks(after, before)["refinement"].splitlines()[-1]
        self.assertIn("| 0 | — | — | 0 | — | 0 |", line(none, none))
        self.assertIn("| 0 → 1 | — → 2.000000 | — → no |", line(some, none))
        self.assertIn("| 1 → 0 | 2.000000 → — | no → — |", line(none, some))
        unmeasured = dict(some, corners=[dict(row, result="not measured") if row["rail_V"] == "2.97" else
                                         dict(zip(continuity.KEY, HERE), result="not measured", stretch="not measured")
                                         for row in some["corners"]])
        self.assertIn("| — → 1 | — → 2.000000 | — → no | — → 0 | — | — → 0 |", line(some, unmeasured))


class PartialEvidenceTests(unittest.TestCase):
    """Archived row 5 runs that on their own leave samples or whole points incomplete."""
    SETTLE = "tuning-slope-row5-settle"
    COARSE_RUN, FINE_RUN = "20270101-181157-eebb564", "20270101-181132-eebb564"

    def reduced(self, bench, records, listed=()):
        references = {window[0].name: window[3] for window in row5.WINDOWS}[bench]
        lock = row5.build_tables(records, references, bench)
        return continuity.reduce(lock, continuity.read_row3(), refinement_records=listed)

    def rendered(self, tables, baseline):
        """The whole report through ``fill``, and its refinement sample rows by rail and code."""
        text = continuity.fill((continuity.HERE / "README.md").read_text(), tables, baseline)
        body = text.split("<!-- row4:refinement-samples -->")[1].split("<!-- /row4:refinement-samples -->")[0]
        cells = [[cell.strip() for cell in line.strip("|").split("|")] for line in body.strip().splitlines()[2:]]
        return text, {(row[0], row[1]): row[2:] for row in cells}

    def test_a_screen_without_any_interval_renders_on_either_side(self):
        screen = self.reduced("tuning-slope-row5", ["20270101-090646-3ad5937"])
        (corner,) = [row for row in screen["corners"] if row["result"] != "not measured"]
        self.assertEqual((corner["result"], screen["intervals"]), ("unresolved", []))
        published = continuity.published_lock_tables()
        full = continuity.reduce(published, continuity.read_row3(), published["intervals"])
        for tables, baseline in ((screen, screen), (full, screen), (screen, full)):
            self.assertIn("<!-- row4:refinement -->", self.rendered(tables, baseline)[0])

    def test_every_step_log_lists_a_sample_even_outside_a_deciding_pair(self):
        tables = self.reduced(self.SETTLE, [self.COARSE_RUN, self.FINE_RUN], [self.FINE_RUN])
        listed = {(row["rail_V"], row["code"]): row for row in tables["refinements"]}
        for code in (13, 28):
            row = listed["3.63", code]
            self.assertEqual(row["state"], "failed measurement")
            self.assertIn(self.FINE_RUN, row["unpaired_1_log"])

    def test_an_incomplete_pair_renders_its_missing_step_as_unavailable(self):
        both = [self.COARSE_RUN, self.FINE_RUN]
        tables = self.reduced(self.SETTLE, both, both)
        _, rows = self.rendered(tables, tables)
        self.assertEqual(len(rows), 7)
        self.assertEqual(rows["3.63 V", "28"], ["161.2699", "165.59", "failed measurement", "1,585,481,199.8",
                                                "unavailable", "—", "34.148", "0 and unavailable", "—"])
        # The finer run alone: one failed transient and one that completed.
        tables = self.reduced(self.SETTLE, [self.FINE_RUN], [self.FINE_RUN])
        _, rows = self.rendered(tables, tables)
        self.assertEqual(rows["3.63 V", "28"], ["161.2699", "unavailable", "failed measurement", "unavailable",
                                                "unavailable", "—", "unavailable", "unavailable and unavailable", "—"])
        self.assertEqual(rows["3.30 V", "12"][3:5], ["unavailable", "3,470,785,497.3"])
        self.assertEqual(rows["3.30 V", "12"][7], "unavailable and 0")


class PublishedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(name):
            with open(continuity.HERE / f"{name}.csv", newline="") as handle:
                return list(csv.DictReader(handle))
        cls.corners, cls.pairs, cls.intervals = read("corners"), read("pairs"), read("intervals")
        cls.refinements, cls.components = read("refinements"), read("components")
        sampled = lambda row: (row["MOS"], row["resistor"], row["temp_C"]) == ("typical", "res_typical", "25")
        cls.sampled = {name: [row for row in rows if sampled(row)]
                       for name, rows in (("corners", cls.corners), ("pairs", cls.pairs),
                                          ("intervals", cls.intervals), ("components", cls.components))}

    def test_the_published_tables_and_report_rebuild_from_the_recorded_runs(self):
        continuity.main(["--check"])

    def test_every_dr003_point_has_one_corner_row_at_each_rail(self):
        self.assertEqual(len(self.corners), 135)
        self.assertEqual(len({tuple(row[name] for name in continuity.KEY) for row in self.corners}), 135)
        for rail in continuity.RAILS:
            self.assertEqual(sum(row["rail_V"] == rail for row in self.corners), 45)

    def test_no_corner_is_reported_met_while_a_pair_is_apart_or_the_union_is_broken(self):
        for row in self.corners:
            if row["result"] == "met":
                self.assertEqual((row["components"], row["pairs_apart"], row["pairs_unresolved"], row["pairs_open"]),
                                 ("1", "0", "0", "0"))
                self.assertEqual((row["holds_nominal"], row["reaches_highest_qualifying"]), ("yes", "yes"))

    def test_the_sampled_combination_holds_the_nominal_frequency_and_is_not_met_at_any_rail(self):
        rows = self.sampled["corners"]
        self.assertEqual([(row["rail_V"], row["result"], row["stretch"]) for row in rows],
                         [(rail, "not met", "not met") for rail in continuity.RAILS])
        self.assertEqual([(row["components"], row["holds_nominal"], row["holds_stretch"]) for row in rows],
                         [("3", "yes", "yes"), ("3", "yes", "yes"), ("4", "yes", "no")])
        self.assertEqual({row["reaches_highest_qualifying"] for row in rows}, {"yes"})
        self.assertEqual({row["row3_top_inside"] for row in rows}, {"yes"})
        self.assertEqual([row["pairs_apart_list"] for row in rows], ["29-30", "28-29 29-30", "28-29 29-30"])
        self.assertEqual([f"{float(row['top_low_Hz']) / 1e9:.6f}" for row in rows], ["0.951813", "1.103672", "1.566643"])

    def test_only_the_two_undecided_onsets_leave_a_pair_and_its_break_unresolved(self):
        expected = {("2.97", "28"): "90.50967", ("3.63", "27"): "161.2699"}
        pairs = {(r["rail_V"], r["code"]): r for r in self.sampled["pairs"] if r["result"] == "unresolved"}
        breaks = {(r["rail_V"], r["low_code"]): r for r in self.sampled["components"] if r["below"] == "unresolved"}
        self.assertEqual(pairs.keys(), expected.keys())
        self.assertEqual(breaks.keys(), expected.keys())
        for key, ua in expected.items():
            self.assertIn(ua, pairs[key]["reason"])
            self.assertEqual(breaks[key]["below_reason"], pairs[key]["reason"])
            self.assertEqual(float(breaks[key]["gap_below_Hz"]), -float(pairs[key]["margin_Hz"]))
        for row, counts in zip(self.sampled["corners"], [("1", "1"), ("2", "0"), ("2", "1")]):
            self.assertEqual((row["pairs_apart"], row["pairs_unresolved"]), counts)
            self.assertEqual((row["resolved_breaks"], row["unresolved_breaks"]), counts)

    def test_every_miss_at_the_sampled_combination_is_among_the_highest_codes_and_unbridged(self):
        for row in self.sampled["pairs"]:
            with self.subTest(rail=row["rail_V"], code=row["code"]):
                if int(row["code"]) < 27:
                    self.assertEqual(row["result"], "shared")
                    self.assertGreater(float(row["margin_Hz"]), float(row["guard_Hz"]))
                if row["result"] == "apart":
                    self.assertEqual((row["bridged"], row["qualifying_readings"]), ("no", "apart"))
                    self.assertGreater(float(row["qualifying_readings_gap_Hz"]), 38e6)
        self.assertEqual({row["reason"] for row in self.sampled["pairs"] if row["result"] == "no span"},
                         {"code 31: no observed oscillation"})

    def test_the_refinement_samples_are_listed_with_both_steps_and_extend_four_intervals(self):
        states = sorted(row["state"] for row in self.refinements)
        self.assertEqual(states, ["eligible"] * 5 + ["no observed oscillation", "unresolved persistence"])
        for row in self.refinements:
            self.assertEqual((float(row["coarse_ps"]), float(row["fine_ps"])), (0.78125, 0.390625))
            self.assertEqual((row["coarse_excursions"], row["fine_excursions"]), ("0", "0"))
            if row["state"] == "eligible":
                self.assertLess(float(row["change_Hz"]), 129_000)
        spans = {(row["rail_V"], row["code"], row["set_low_uA"], row["set_high_uA"]) for row in self.sampled["intervals"]}
        self.assertLessEqual({("2.97", "28", "161.2699", "362.0387"), ("2.97", "28", "724.0773", "5160.637"),
                              ("3.30", "27", "203.1873", "574.7006"), ("3.63", "27", "228.0701", "574.7006")}, spans)
        listed = (continuity.HERE / "refine-tt-25c.txt").read_text().split()
        self.assertEqual(len(listed), len(self.refinements))

    def test_every_measured_point_has_its_thirty_one_adjacent_pairs(self):
        measured = [row for row in self.corners if row["result"] != "not measured"]
        self.assertEqual(len(self.pairs), 31 * len(measured))

    def test_every_interval_merged_here_is_in_the_row_5_table_or_marked_as_a_refinement(self):
        sources = {row["source"] for row in self.intervals}
        self.assertLessEqual(sources, {"row 5 interval table", "row 4 refinement"})
        if not continuity.refinement_records():
            self.assertEqual(sources, {"row 5 interval table"})
            self.assertEqual(len(self.intervals), len(continuity.published_lock_tables()["intervals"]))


if __name__ == "__main__":
    unittest.main()
