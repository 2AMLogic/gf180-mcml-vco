"""Row 4 merges the row 5 lock-interval spans and compares adjacent codes, with every endpoint's guard."""
import csv
import math
import random
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

SIM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SIM / "tuning-continuity-row4"), str(SIM / "tuning-slope-row5"), str(SIM / "tests")]
import continuity
import intervals as row5
import test_row5_intervals as bench5

BELOW, ABOVE = 57.01751, 143.6751  # the grid currents next to ``interval``'s ends, which row 5 would compare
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
    return dict(zip(continuity.KEY, HERE), code=code, state=state, coarse_Hz=hz, fine_Hz=hz, reference_bias_Hz=0.3,
                loop_set_uA=ua, window_ns="16-40")


def sampled_inside(row):
    """The qualifying samples between an interval's ends, so that one change can go and leave an interval."""
    low, high = row["f_at_low_Hz"], row["f_at_high_Hz"]
    return [sample(row["code"], low + (high - low) * part, ua) for part, ua in ((1 / 3, 80.63495), (2 / 3, 101.5937))]


def failed_fine(code, hz, ua):
    """A failed half-step with a known coarse reading, in row 5's unpaired columns."""
    (row,) = bench5.report({ua: {bench5.COARSE: bench5.reading(hz), bench5.FINE: None}}, code)["samples"]
    return row


def beyond_turn(code, hz, ua):
    """A qualifying sample that a resolved turn separates from the next one up."""
    return dict(sample(code, hz, ua), next_sign="falling", next_withheld="turn bracket")


def report(intervals, extra_samples=(), results=None, top=None):
    """Reduce one PVT point. Codes without an interval are quiet unless ``results`` says otherwise.

    Row 3's witness is the sample at the highest interval end, or a reading of its own at ``top``.
    """
    results = results or {}
    rated = {row["code"] for row in intervals}
    codes = [dict(zip(continuity.KEY, HERE), code=code,
                  result=results.get(code, continuity.RATED if code in rated else continuity.QUIET))
             for code in range(32)]
    samples = [sample(row["code"], hz, ua) for row in intervals
               for hz, ua in ((row["f_at_low_Hz"], row["set_low_uA"]), (row["f_at_high_Hz"], row["set_high_uA"]))]
    highest = max((row for row in samples), key=lambda row: row["fine_Hz"])
    witness = (highest["code"], highest["loop_set_uA"], highest["fine_Hz"]) if top is None else (0, 5160.637, top)
    row3 = dict(zip(continuity.KEY, HERE), result="qualified", uncertainty_Hz=GUARD,
                **dict(zip(("code", "loop_set_uA", "fine_Hz"), witness)))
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
        holds = lambda target: continuity.within((target, 0.0), (2.0e9, GUARD), (3.0e9, GUARD))
        self.assertEqual(holds(2.5e9), "yes")
        self.assertEqual(holds(2.0e9 + GUARD / 2), "unresolved")
        self.assertEqual(holds(2.0e9 - GUARD / 2), "unresolved")
        self.assertEqual(holds(2.0e9 - GUARD - 1), "no")
        self.assertEqual(holds(3.0e9 + GUARD + 1), "no")

    def test_overlaps_joins_and_breaks_follow_the_guards_whatever_mix_of_windows_sets_them(self):
        rng = random.Random(141)
        seen = {}
        for _ in range(3000):
            # Exactly representable ends and guards, with many ends within half a unit of a decision.
            spans = []
            for code in range(rng.choice((2, 3, 4, 6))):
                guard, low = rng.choice((100.0, 100.5)), 1000.0 * rng.randrange(4) + rng.randrange(-3, 4) / 4
                width = rng.choice((2 * guard, 2 * guard, 1000, 1000 - 2 * guard, 1000 + 2 * guard))
                spans.append(dict(code=code, lo=(low, guard), hi=(low + width + rng.randrange(1, 4) / 4, guard)))
            sure = lambda s: (s["lo"][0] + s["lo"][1], s["hi"][0] - s["hi"][1])
            most = lambda s: (s["lo"][0] - s["lo"][1], s["hi"][0] + s["hi"][1])

            def joined(meets):
                """Codes grouped by chains of spans that meet."""
                groups = []
                for span in spans:
                    touching = [g for g in groups if any(meets(span, other) for other in g)]
                    groups = [g for g in groups if g not in touching] + [[span, *(s for g in touching for s in g)]]
                return {frozenset(s["code"] for s in g) for g in groups}

            def surely(a, b):
                return max(sure(a)[0], sure(b)[0]) < min(sure(a)[1], sure(b)[1])

            def possibly(a, b):
                return max(most(a)[0], most(b)[0]) <= min(most(a)[1], most(b)[1])

            for a in spans:
                for b in spans:
                    verdict = continuity.overlap(a, b)[2]
                    self.assertEqual(verdict, "shared" if surely(a, b) else "unresolved" if possibly(a, b) else "apart")
                    seen[verdict] = seen.get(verdict, 0) + 1
            components = continuity.merge(spans)
            codes = [frozenset(s["code"] for s in c["members"]) for c in components]
            self.assertEqual(set(codes), joined(surely))
            reachable = joined(possibly)
            for upper, lower, component in zip(codes, codes[1:], components):
                together = any(upper | lower <= group for group in reachable)
                self.assertEqual(component["below"]["verdict"], "unresolved" if together else "apart")
                seen[component["below"]["verdict"], "break"] = seen.get((component["below"]["verdict"], "break"), 0) + 1
        self.assertGreater(min(seen.values()), 300)
        self.assertEqual(len(seen), 5)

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
        onset = sample(1, -1.0, BELOW, "unresolved persistence")
        upper = interval(0, 2.8e9, 3.3e9)
        _, _, corner = report([upper, interval(1, 1.0e9, 2.7e9)], [onset])
        self.assertEqual((corner["holds_nominal"], corner["holds_stretch"]), ("no", "no"))
        self.assertEqual((corner["result"], corner["stretch"]), ("unresolved", "unresolved"))
        # Even closing the break would leave both targets below every span.
        lower = interval(1, 2.6e9, 2.7e9)
        _, _, corner = report([upper, lower], [onset, *sampled_inside(lower)])
        self.assertEqual((corner["result"], corner["stretch"]), ("not met", "not met"))

    def test_a_nominal_frequency_inside_the_lower_guard_is_unresolved(self):
        _, _, corner = report([interval(0, NOMINAL - GUARD / 2, 3.3e9)])
        self.assertEqual((corner["holds_nominal"], corner["result"]), ("unresolved", "unresolved"))

    def test_a_qualifying_reading_above_the_union_means_it_does_not_start_at_the_top(self):
        # A sustained, rated sample outside every interval, above the top component.
        _, _, corner = report(LADDER, extra_samples=[beyond_turn(0, 3.4e9, 16.0)])
        self.assertEqual((corner["reaches_highest_qualifying"], corner["result"]), ("no", "not met"))
        self.assertEqual(corner["highest_qualifying_at"], "row 5 sample, code 0, 16 uA")
        # So does a row 3 top the union never reaches.
        _, _, corner = report(LADDER, top=3.5e9)
        self.assertEqual((corner["row3_top_inside"], corner["result"]), ("no", "not met"))
        self.assertTrue(corner["highest_qualifying_at"].startswith("row 3 table"))

    def test_an_undecided_end_of_the_only_component_keeps_a_missed_target_unresolved(self):
        failed, quiet = "failed measurement", continuity.QUIET
        for name, target in (("result", NOMINAL), ("stretch", continuity.STRETCH_HZ)):
            for sign, outward, inward in (("falling", ABOVE, BELOW), ("rising", BELOW, ABOVE)):
                with self.subTest(target=name, sign=sign):
                    rows = [interval(0, target + 2e6, 3.3e9, sign)]
                    (only,), _, corner = report(rows, [sample(0, -1.0, outward, failed), *sampled_inside(rows[0])])
                    self.assertEqual((corner[name], corner["components"]), ("unresolved", 1))
                    # The measured end and what it holds are reported as they stand.
                    self.assertEqual((only["low_Hz"], corner["top_low_Hz"]), (target + 2e6, target + 2e6))
                    self.assertEqual(corner["holds_nominal" if name == "result" else "holds_stretch"], "no")
                    self.assertEqual((only["low_undecided"], only["high_undecided"]),
                                     (f"code 0 at {outward:.7g} uA (failed measurement)", ""))
                    # A quiet neighbour there, or an undecided one at the other end, decides the miss.
                    for other in (sample(0, -1.0, outward, quiet), sample(0, -1.0, inward, failed)):
                        self.assertEqual(report(rows, [other, *sampled_inside(rows[0])])[2][name], "not met")
        _, _, corner = report([interval(0, NOMINAL + 2e6, 3.3e9)], [failed_fine(0, NOMINAL - 2e6, 256.0)])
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
        _, _, corner = report(rows, [failed_fine(1, 0.9e9, 256.0)])
        self.assertEqual(corner["result"], "not met")
        self.assertIn("does not hold 2,578,125,000 Hz", corner["misses"])
        self.assertNotIn("(not resolved)", corner["misses"])

    def test_a_higher_reading_with_a_wider_guard_cannot_hide_a_resolved_miss(self):
        # The 16-80 ns reading is 0.1 Hz higher than the witness but its
        # guard is 0.3 Hz wider. Only the witness rules out the extension.
        possible = sample(0, 3.4e9, 32.0)
        witness = 3.4e9 + 2 * GUARD + 0.1
        higher = dict(sample(0, witness + 0.1, 256.0), window_ns="16-80", reference_bias_Hz=0.6)
        extra = [possible, sample(0, -1.0, 192.0, continuity.QUIET), higher]
        _, _, corner = report([interval(0, 2e9, 3.3e9)], extra, top=witness)
        self.assertEqual(corner["highest_qualifying_Hz"], higher["fine_Hz"])
        self.assertEqual(corner["result"], "not met")

    def test_possible_extensions_keep_the_outermost_guarded_end(self):
        # The slightly shorter extension has the larger upper bound.
        spans = [interval(0, 2e9, 3.3e9)]
        short_window = sample(0, 3.4e9, 32.0)
        long_window = dict(sample(0, 3.4e9 - 0.1, 256.0), window_ns="16-80", reference_bias_Hz=0.6)
        witness = 3.4e9 + 2 * GUARD + 0.1
        self.assertEqual(report(spans, [short_window], top=witness)[2]["result"], "not met")
        # Both possible ends can come from separate changes or the same one.
        for samples in ([long_window], [short_window, long_window], [short_window, dict(long_window, loop_set_uA=16.0)]):
            self.assertEqual(report(spans, samples, top=witness)[2]["result"], "unresolved")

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
        _, pairs, corner = report(rows, extra_samples=[beyond_turn(3, 2.05e9, 16.0)])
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
        onset = sample(3, -1.0, BELOW, "unresolved persistence")
        inside = sampled_inside(rows[3])
        components, pairs, corner = report(rows, [onset, *inside])
        self.assertEqual((pairs[2]["result"], pairs[2]["margin_Hz"]), ("unresolved", -0.1e9))
        self.assertIn("unresolved persistence", pairs[2]["reason"])
        self.assertEqual((components[0]["below"], components[1]["high_Hz"]), ("unresolved", 1.9e9))
        self.assertEqual((corner["resolved_breaks"], corner["unresolved_breaks"]), (0, 1))
        self.assertEqual((corner["result"], corner["pairs_apart_list"], corner["pairs_unresolved"]),
                         ("unresolved", "", 1))
        self.assertNotIn("within the guard", corner["misses"])

        # This onset could raise code 3's high end, not lower its low end towards code 4.
        components, pairs, corner = report([*rows, interval(4, 0.5e9, 0.9e9)], [onset, *inside])
        self.assertEqual([row.get("below") for row in components], ["unresolved", "apart", None])
        self.assertEqual((pairs[3]["result"], corner["pairs_apart_list"], corner["result"]),
                         ("apart", "3-4", "not met"))

    def test_an_undecided_neighbour_at_the_upper_spans_low_end_respects_the_slope(self):
        for sign, ua in (("rising", 32.0), ("falling", 256.0)):
            with self.subTest(sign=sign):
                rows = [interval(0, 2.5e9, 3.3e9, sign), interval(1, 1.8e9, 2.4e9)]
                failed = failed_fine(0, 2.3e9, ua)
                components, pairs, corner = report(rows, [failed])
                self.assertEqual((components[0]["below"], pairs[0]["result"], corner["result"]),
                                 ("unresolved", "unresolved", "unresolved"))
                # An actual overlap still decides the pair.
                _, pairs, corner = report([rows[0], interval(1, 1.8e9, 2.6e9)], [failed])
                self.assertEqual((pairs[0]["result"], corner["result"]), ("shared", "met"))

    def test_a_reading_over_another_window_leaves_open_only_what_it_reaches(self):
        rows = [*LADDER, interval(3, 1.0e9, 1.9e9)]
        for hz, verdict, result in ((2.05e9, "unresolved", "unresolved"), (1.95e9, "apart", "not met")):
            with self.subTest(hz=hz):
                components, pairs, corner = report(rows, [dict(sample(3, hz, 32.0), window_ns="16-80")])
                self.assertEqual((components[0]["below"], pairs[2]["result"], corner["result"]),
                                 (verdict, verdict, result))
                self.assertEqual(components[1]["high_undecided"], "code 3 at 32-64 uA (different windows)")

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
        components, _, corner = report(rows, results={3: "not measured"})
        self.assertEqual((corner["components"], corner["result"]), (2, "unresolved"))
        self.assertEqual((corner["resolved_breaks"], corner["unresolved_breaks"]), (0, 1))
        self.assertEqual((components[0]["below"], components[0]["gap_below_Hz"], components[0]["below_reason"]),
                         ("unresolved", 0.1e9, "code 3 (not measured)"))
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
        samples = [sample(row["code"], row[f"f_at_{end}_Hz"], row[f"set_{end}_uA"])
                   for row in intervals for end in ("low", "high")]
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
        self.assertIn("3.30 V: 1/45 combinations measured at every code, 0 at some codes; target met 1", summary[1])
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

    def test_partial_coverage_is_separate_from_full_and_unmeasured_corners(self):
        codes = [dict(zip(continuity.KEY, HERE), code=code,
                      result=continuity.RATED if code == 30 else continuity.UNMEASURED) for code in range(32)]
        lock = dict(codes=codes, intervals=[interval(30, 0.3e9, 0.5e9)], samples=[])
        tables = continuity.reduce(lock, [])
        self.assertEqual(continuity.coverage(tables, "2.97"), (0, 0))
        self.assertEqual(continuity.coverage(tables, "3.30"), (0, 1))
        self.assertIn("3.30 V: 0/45 combinations measured at every code, 1 at some codes", continuity.summary(tables)[1])
        blocks = continuity.blocks(tables, tables)
        self.assertIn("| 3.30 V | 0 / 45 | 1 |", blocks["summary"])
        self.assertIn("| 0 / 0 / 0 / 31 |", blocks["corners"])
        self.assertNotIn("| open |", blocks["misses"])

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
        tables = continuity.reduce(lock, [], LADDER, refinement_records=[("tuning-slope-row5", "refined")])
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


TOP_HZ = 3_835_918_786.641233  # the published row 3 witness at 3.30 V: code 0, 5160.637 uA
FALL_UA = (512.0, 574.7006, 645.0796, 724.0773, 812.7493)


class BothReducersTests(unittest.TestCase):
    """Synthetic step pairs taken through the row 5 reducer and then this one."""
    @classmethod
    def setUpClass(cls):
        cls.bench = types.SimpleNamespace(**dict(vars(bench5.BENCH), sweep=row5.cli.load(row5.BENCH).sweep))

    def reduced(self, codes, witness=None, windows={}):
        """One point from ``{code: {uA: step pair, or the finer reading in Hz}}``. Other codes are quiet.

        ``windows`` names the codes not measured over the short window, or ``{code: {uA: window}}``.
        """
        quiet = {512.0: {step: bench5.reading(None, amp=0.0) for step in (bench5.COARSE, bench5.FINE)}}
        as_pair = lambda hz: hz if isinstance(hz, dict) else bench5.pair(hz - 10_000)
        by_window = {}
        for code in range(32):
            over = windows.get(code, bench5.SHORT)
            for ua, hz in codes.get(code, quiet).items():
                window = over.get(ua, bench5.SHORT) if isinstance(over, dict) else over
                by_window.setdefault((code, window), {})[ua] = as_pair(hz)
        runs = [run for (code, window), found in by_window.items() for run in bench5.runs_of(found, code, window)]
        ua, hz = witness or next(iter(codes[0].items()))
        row3 = dict(zip(continuity.KEY, HERE), code=0, loop_set_uA=ua, result="qualified", fine_Hz=hz,
                    uncertainty_Hz=GUARD)
        tables = continuity.reduce(row5.reduce(self.bench, bench5.REFERENCES, runs), [row3])
        (corner,) = [row for row in tables["corners"] if row["result"] != "not measured"]
        return tables["components"], {row["code"]: row for row in tables["pairs"]}, corner

    def test_an_independent_witness_inside_the_top_guard_is_unresolved_on_either_side(self):
        def corner(margin, witness_ua=5160.637):
            falling = dict(zip(FALL_UA, (TOP_HZ + margin, 3.30001e9, 3.00001e9, 2.57001e9)))
            return self.reduced({0: falling}, (witness_ua, TOP_HZ))[2]
        for margin, inside, result in ((20_000, "unresolved", "unresolved"), (-20_000, "unresolved", "unresolved"),
                                       (2 * GUARD + 1, "yes", "met"), (-2 * GUARD - 1, "no", "not met")):
            with self.subTest(margin=margin):
                row = corner(margin)
                self.assertEqual((row["row3_top_inside"], row["reaches_highest_qualifying"], row["result"]),
                                 (inside, inside, result))
        self.assertIn("within the guard of row 3 table, code 0, 5160.637 uA", corner(20_000)["misses"])
        # The steps can reverse the order of two such readings, as here.
        reversed_steps = {bench5.COARSE: bench5.reading(3_835_838_786.64), bench5.FINE: bench5.reading(TOP_HZ + 20_000)}
        _, _, row = self.reduced({0: {512.0: reversed_steps, 574.7006: 3.30001e9, 645.0796: 3.00001e9,
                                      724.0773: 2.57001e9}}, (5160.637, TOP_HZ))
        self.assertEqual((row["row3_top_inside"], row["result"]), ("unresolved", "unresolved"))
        # A witness at the interval's own end sample is that end.
        row = corner(0, witness_ua=512.0)
        self.assertEqual((row["row3_top_inside"], row["reaches_highest_qualifying"], row["result"]),
                         ("yes", "yes", "met"))

    def test_spans_that_miss_by_less_than_the_difference_of_their_guards_are_not_joined(self):
        # Code 1's own ends clear their guard. Its high end against code 0's low end does not.
        def point(shift):
            return self.reduced({0: dict(zip(FALL_UA, (3.9e9, 3.0e9, 2.57e9))),
                                 1: dict(zip(FALL_UA, (2_570_258_000.9 + shift, 2_570_000_000.1 + shift)))},
                                (5160.637, TOP_HZ), {0: bench5.LONG})
        components, pairs, corner = point(0)
        self.assertEqual((pairs[0]["result"], corner["result"]), ("unresolved", "unresolved"))
        self.assertAlmostEqual(pairs[0]["margin_Hz"], 258_000.9, places=3)
        self.assertAlmostEqual(pairs[0]["guard_Hz"], 258_001.0, places=3)
        self.assertEqual((corner["components"], corner["resolved_breaks"], corner["unresolved_breaks"]), (2, 0, 1))
        # The measured ends are reported, with the component that reaches highest on top.
        self.assertEqual([(c["high_Hz"], c["low_Hz"], c.get("below")) for c in components],
                         [(3.9e9, 2.57e9, "unresolved"), (2_570_258_000.9, 2_570_000_000.1, None)])
        components, pairs, corner = point(0.4)
        self.assertEqual((pairs[0]["result"], len(components), corner["result"]), ("shared", 1, "met"))
        # Code 1's own ends are now the closer comparison.
        self.assertAlmostEqual(pairs[0]["margin_Hz"], 258_000.8, places=3)
        self.assertAlmostEqual(pairs[0]["guard_Hz"], 258_000.7, places=3)

    def test_a_possible_extension_keeps_the_witness_guard_before_and_after_grid_refinement(self):
        for shortfall, result in ((200_000, "unresolved"), (350_000, "not met")):
            for refined in (False, True):
                with self.subTest(shortfall=shortfall, refined=refined):
                    falling = {512.0: TOP_HZ - shortfall, 724.0773: 3.30001e9,
                               812.7493: 3.00001e9, 912.2803: 2.57001e9}
                    if refined:
                        falling[645.0796] = 3.60001e9
                    (only,), _, row = self.reduced({0: falling}, (5160.637, TOP_HZ))
                    self.assertEqual(only["high_Hz"], falling[512.0 if refined else 724.0773])
                    self.assertEqual(row["result"], result)
                    if not refined and result == "unresolved":
                        self.assertIn("awaiting code 0 at 512-724.0773 uA", row["misses"])

    def test_a_possible_extension_compares_exact_targets_with_just_the_endpoint_guard(self):
        for name, target in (("result", NOMINAL), ("stretch", continuity.STRETCH_HZ)):
            for shortfall, expected in ((100_000, "unresolved"), (200_000, "not met")):
                with self.subTest(name=name, shortfall=shortfall):
                    falling = {512.0: 3.3e9, 574.7006: 3.0e9, 645.0796: target + 2e6,
                               912.2803: target + shortfall}
                    self.assertEqual(self.reduced({0: falling})[2][name], expected)

    def test_a_qualifying_sample_outside_the_intervals_just_under_the_top_is_unresolved(self):
        rising = {2048.0: 2.57e9, 2580.318: 2.9e9, 3250.997: 3.3e9, 4096.0: 3.6e9, 5160.637: TOP_HZ}
        for below, expected in ((20_000, "unresolved"), (1_000_000, "yes")):
            with self.subTest(below=below):
                # The frequency falls from this sample to a turn at 1625.499 uA, so no interval holds it.
                withheld = {1024.0: TOP_HZ - below, 1290.159: 3.0e9, 1625.499: 2.5e9}
                _, _, row = self.reduced({0: {**withheld, **rising}}, (5160.637, TOP_HZ))
                self.assertEqual((row["intervals"], row["top_high_set_uA"]), (1, 5160.637))
                self.assertEqual((row["highest_qualifying_Hz"], row["row3_top_inside"]), (TOP_HZ, "yes"))
                self.assertEqual((row["reaches_highest_qualifying"], row["result"]),
                                 (expected, "met" if expected == "yes" else "unresolved"))
        _, _, row = self.reduced({0: {**withheld, 1024.0: TOP_HZ - 20_000, **rising}}, (5160.637, TOP_HZ))
        self.assertIn("within the guard of row 5 sample, code 0, 1024 uA", row["misses"])

    def falling(self, last, code1=(2.57501e9, 2.30001e9, 2.20001e9), **more):
        code0 = dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.58001e9, 2.57001e9, last)))
        codes = {0: code0, **{int(name[4:]): dict(zip(FALL_UA, hz)) for name, hz in more.items()}}
        if code1:
            codes[1] = dict(zip(FALL_UA, code1))
        return self.reduced(codes)

    def test_an_unresolved_slope_leaves_the_pair_break_and_target_it_could_close_unresolved(self):
        components, pairs, corner = self.falling(2.56981e9)
        why = "code 0 at 645.0796-724.0773 uA (beside unresolved difference)"
        self.assertEqual((pairs[0]["result"], pairs[0]["margin_Hz"]), ("unresolved", -5e6))
        self.assertIn(why, pairs[0]["reason"])
        self.assertIn("code 0 at 724.0773-812.7493 uA (unresolved difference)", pairs[0]["reason"])
        self.assertEqual((components[0]["below"], components[0]["below_reason"]), ("unresolved", why))
        self.assertEqual((components[0]["low_undecided"], corner["top_low_Hz"]), (why, 2.58001e9))
        self.assertEqual((corner["holds_nominal"], corner["result"], corner["resolved_breaks"]), ("no", "unresolved", 0))
        # Resolving the slope closes all three, and a resolved turn there leaves all three missed.
        _, pairs, corner = self.falling(2.56971e9)
        self.assertEqual((pairs[0]["result"], pairs[0]["margin_Hz"], corner["result"]), ("shared", 5.3e6, "met"))
        components, pairs, corner = self.falling(2.57101e9)
        self.assertEqual((components[0]["below"], pairs[0]["result"], corner["result"]), ("apart", "apart", "not met"))
        self.assertNotIn("(not resolved)", corner["misses"])

    def test_an_unresolved_slope_does_not_excuse_an_independent_miss(self):
        _, pairs, corner = self.falling(2.56981e9, code2=(2.25e9, 2.1e9, 2.0e9), code3=(1.5e9, 1.4e9, 1.3e9))
        self.assertEqual((pairs[0]["result"], pairs[2]["result"]), ("unresolved", "apart"))
        self.assertEqual((corner["result"], corner["pairs_apart_list"]), ("not met", "2-3"))

    def test_an_unresolved_slope_of_the_only_component_reaches_no_further_than_its_readings(self):
        for last, result in ((2.56981e9, "unresolved"), (2.56971e9, "met"), (2.57101e9, "not met")):
            with self.subTest(last=last):
                self.assertEqual(self.falling(last, code1=None)[2]["result"], result)
        self.assertIn("awaiting code 0 at 645.0796-724.0773 uA (beside unresolved difference)",
                      self.falling(2.56981e9, code1=None)[2]["misses"])
        # The withheld readings stop above 2.578125 GHz, so no slope there could bring it in.
        short = dict(zip(FALL_UA, (3.3e9, 3.0e9, 2.6e9, 2.59e9, 2.5898e9)))
        self.assertEqual(self.reduced({0: short})[2]["result"], "not met")

    def pending(self, coarse, fine, **kwargs):
        return self.falling({bench5.COARSE: bench5.reading(coarse), bench5.FINE: fine and bench5.reading(fine)}, **kwargs)

    def test_a_pending_reading_can_set_the_top_even_when_a_turn_keeps_it_out_of_the_intervals(self):
        independent = (2.59001e9, 2.30001e9, 2.20001e9)
        for coarse, reached, result in ((3_301_000_000, "no", "not met"), (3_300_020_000, "unresolved", "unresolved")):
            with self.subTest(coarse=coarse):
                (only,), pairs, corner = self.pending(coarse, None, code1=independent)
                self.assertEqual((pairs[0]["result"], corner["holds_nominal"]), ("shared", "yes"))
                self.assertEqual((only["high_Hz"], corner["highest_qualifying_Hz"]), (3.30001e9, 3.30001e9))
                self.assertEqual((corner["reaches_highest_qualifying"], corner["result"]), ("unresolved", "unresolved"))
                self.assertIn("code 0 at 812.7493 uA (failed measurement)", corner["misses"])
                (only,), pairs, corner = self.pending(coarse, coarse + 10_000, code1=independent)
                self.assertEqual((pairs[0]["result"], only["high_Hz"]), ("shared", 3.30001e9))
                self.assertEqual(corner["highest_qualifying_Hz"], coarse + 10_000)
                self.assertEqual((corner["reaches_highest_qualifying"], corner["result"]), (reached, result))

    def test_the_pending_top_reserves_the_step_change_and_both_reading_guards(self):
        # The 3.125 ps screen is unrelated to the two finest steps.
        limit = 3.30001e9 - 2 * GUARD - continuity.LIMIT_HZ
        for coarse, screen, result in ((limit + 1, 2e9, "unresolved"), (limit - 1, 4e9, "met")):
            with self.subTest(coarse=coarse):
                last = {bench5.SCREEN: bench5.reading(screen), bench5.COARSE: bench5.reading(coarse), bench5.FINE: None}
                _, pairs, corner = self.falling(last, code1=(2.59001e9, 2.30001e9, 2.20001e9))
                self.assertEqual((pairs[0]["result"], corner["result"]), ("shared", result))

    def test_only_a_qualifying_retry_can_challenge_the_top(self):
        # With the coarse step missing, a surviving fine reading cannot move.
        limit = 3.30001e9 - 2 * GUARD
        for fine, result in ((bench5.reading(limit + 1), "unresolved"), (bench5.reading(limit - 1), "met"),
                             (bench5.reading(3.4e9, vds=9.0), "met"), (bench5.reading(None, amp=0.0), "met")):
            with self.subTest(fine=fine["clk_freq"]):
                last = {bench5.COARSE: None, bench5.FINE: fine}
                _, _, corner = self.falling(last, code1=(2.59001e9, 2.30001e9, 2.20001e9))
                self.assertEqual(corner["result"], result)

    def test_an_unbounded_isolated_reading_can_challenge_the_top_without_changing_a_pair(self):
        # No neighbour can form a lock interval with this sample.
        quiet = {step: bench5.reading(None, amp=0.0) for step in (bench5.COARSE, bench5.FINE)}
        code0 = dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.50001e9, quiet, {bench5.FINE: None})))
        (only,), _, corner = self.reduced({0: code0})
        self.assertEqual((only["high_undecided"], only["low_undecided"]), ("", ""))
        self.assertEqual((corner["reaches_highest_qualifying"], corner["result"]), ("unresolved", "unresolved"))
        # A separate, definite pair gap still fails the corner.
        _, pairs, corner = self.reduced({0: code0, 1: dict(zip(FALL_UA, (2.4e9, 2.2e9, 2.1e9)))})
        self.assertEqual((pairs[0]["result"], corner["result"]), ("apart", "not met"))

    def test_a_pass_that_a_failed_finer_step_could_undo_is_unresolved(self):
        why = "code 0 at 812.7493 uA (failed measurement)"
        for coarse, pair, result in ((2.5698e9, "unresolved", "unresolved"), (2.571e9, "apart", "not met")):
            with self.subTest(coarse=coarse):
                components, pairs, corner = self.pending(coarse, None)
                self.assertEqual((pairs[0]["result"], pairs[0]["reason"]), ("unresolved", why))
                # The measured comparison and ends are kept.
                self.assertEqual([pairs[0][name] for name in ("margin_Hz", "shared_low_Hz", "shared_high_Hz")],
                                 [5e6, 2.57001e9, 2.57501e9])
                self.assertEqual((len(components), corner["top_low_Hz"], corner["holds_nominal"]), (1, 2.20001e9, "yes"))
                self.assertEqual((corner["result"], corner["pairs_unresolved"]), ("unresolved", 1))
                self.assertIn(f"one component (not resolved), could come apart on completing {why}", corner["misses"])
                _, pairs, corner = self.pending(coarse, coarse + 1e4)
                self.assertEqual((pairs[0]["result"], corner["result"]), (pair, result))
                # The same change alone holds the nominal frequency.
                components, _, corner = self.pending(coarse, None, code1=None)
                self.assertEqual((len(components), corner["holds_nominal"], corner["result"]), (1, "yes", "unresolved"))
                self.assertIn(f"2,578,125,000 Hz (not resolved), could be lost on completing {why}", corner["misses"])
                self.assertEqual(self.pending(coarse, coarse + 1e4, code1=None)[2]["result"], result)

    def test_an_overlap_that_does_not_need_the_change_beside_a_failed_step_stands(self):
        independent = (2.59001e9, 2.30001e9, 2.20001e9)
        for coarse in (2.5698e9, 2.571e9):
            for fine, shared_mhz in ((None, 20), (coarse + 1e4, 10)):  # 10 MHz without the change to 724.0773 uA
                with self.subTest(coarse=coarse, fine=fine):
                    _, pairs, corner = self.pending(coarse, fine, code1=independent)
                    self.assertEqual((pairs[0]["result"], corner["result"]), ("shared", "met"))
                    self.assertAlmostEqual(pairs[0]["margin_Hz"] / 1e6, shared_mhz, places=3)

    def test_a_code_that_could_lose_its_only_interval_leaves_the_corner_unresolved(self):
        # Code 2 lies inside code 0's span, and no neighbour has an interval to compare it with.
        code2 = {512.0: 2.90001e9, 574.7006: 2.80001e9, 645.0796: {bench5.COARSE: bench5.reading(2.7e9), bench5.FINE: None}}
        code0 = dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.50001e9)))
        _, pairs, corner = self.reduced({0: code0, 2: code2})
        self.assertEqual((corner["components"], corner["pairs_without_span"], corner["result"]), (1, 31, "unresolved"))
        self.assertEqual(corner["misses"], "codes that could lose every interval: code 2 at 645.0796 uA (failed measurement)")
        turned = {**code2, 645.0796: 2.85001e9}
        self.assertEqual(self.reduced({0: code0, 2: turned})[2]["result"], "unresolved")
        self.assertEqual(self.reduced({0: code0, 2: {**code2, 645.0796: 2.70001e9}})[2]["result"], "met")

    def test_an_overlap_left_unresolved_by_a_failed_step_is_rendered_as_measured(self):
        code0 = dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.58001e9, 2.57001e9,
                                   {bench5.COARSE: bench5.reading(2.5698e9), bench5.FINE: None})))
        _, pairs, corner = self.reduced({0: code0, 1: dict(zip(FALL_UA, (2.57501e9, 2.30001e9, 2.20001e9)))})
        tables = dict({name: [] for name in continuity.TABLES}, pairs=[pairs[0]], corners=[corner])
        blocks = continuity.blocks(tables, tables)
        self.assertIn("none: 5.000 shared as measured | 2.570010 to 2.575010 shared", blocks["misses"])
        self.assertIn("**unresolved**: 2.570010 to 2.575010 (5.000 MHz) as measured", blocks["pairs-typical-25c"])

    def undecided(self, code1, filled=()):
        """Codes 0 to 2 falling, with code 1's finer readings failed unless ``filled``. None is a quiet sample."""
        quiet = {step: bench5.reading(None, amp=0.0) for step in (bench5.COARSE, bench5.FINE)}
        tail = {724.0773: 2.30001e9, 812.7493: 1.50001e9, 912.2803: 1.70001e9, 1024.0: 2.00001e9}
        readings = {}
        for ua, hz in {**tail, **code1}.items():
            if isinstance(hz, tuple):  # undecided
                (hz,) = hz
                readings[ua] = bench5.pair(hz - 10_000) if ua in filled else {
                    bench5.COARSE: bench5.reading(hz - 10_000), bench5.FINE: None}
            else:
                readings[ua] = quiet if hz is None else hz
        return self.reduced({0: dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.57001e9))), 1: readings,
                             2: dict(zip(FALL_UA, (2.60001e9, 2.10001e9, 1.60001e9)))})

    def test_undecided_samples_leave_open_every_interval_they_could_form(self):
        cases = {
            # A turn on either of two neighbours carries the interval past both qualifying readings.
            "two between qualifying readings": ({512.0: 2.50001e9, 574.7006: (2.60001e9,), 645.0796: (2.65001e9,)}, 30),
            # The turn is at the far end of the change beside the sample.
            "one beside a turn bracket": ({574.7006: None, 645.0796: (2.65001e9,)}, 80),
            # Nothing on the reading's other side gives a slope.
            "one beside an isolated reading": ({512.0: None, 574.7006: (2.65001e9,), 645.0796: 2.50001e9,
                                                724.0773: None}, 80),
        }
        for name, (code1, shared_mhz) in cases.items():
            waiting = [ua for ua, hz in code1.items() if isinstance(hz, tuple)]
            with self.subTest(name):
                components, pairs, corner = self.undecided(code1)
                self.assertEqual((pairs[0]["result"], corner["result"], corner["pairs_apart"]),
                                 ("unresolved", "unresolved", 0))
                self.assertLess(pairs[0]["margin_Hz"], -pairs[0]["guard_Hz"])  # the measured gap is kept
                for ua in waiting:
                    self.assertIn(f"code 1 at {ua:.7g} uA (failed measurement)", pairs[0]["reason"])
                _, pairs, corner = self.undecided(code1, filled=waiting)
                self.assertEqual((pairs[0]["result"], corner["result"]), ("shared", "met"))
                self.assertAlmostEqual(pairs[0]["margin_Hz"] / 1e6, shared_mhz, places=3)

    def test_a_failed_step_over_another_window_leaves_its_change_open_until_the_neighbour_is_repeated(self):
        code0 = dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.57001e9)))
        onset = {512.0: 2.60001e9, 574.7006: 2.54001e9, 645.0796: 2.54501e9, 724.0773: 2.55001e9, 812.7493: 2.56001e9}
        interior = dict(zip(FALL_UA, (2.56001e9, 2.55001e9, 2.54001e9, 2.60001e9, 2.54501e9)))
        lost = {"fine": {bench5.COARSE: bench5.reading(2.6e9), bench5.FINE: None},
                "coarse": {bench5.COARSE: None, bench5.FINE: bench5.reading(2.60001e9)},
                "single step": {bench5.COARSE: bench5.reading(2.6e9)},
                "both": {bench5.COARSE: None, bench5.FINE: None}}
        for name, code1, pending, repeated in (("onset", onset, 512.0, 574.7006), ("interior", interior, 724.0773, 812.7493)):
            def verdicts(readings, *long):
                components, pairs, corner = self.reduced({0: code0, 1: readings}, windows={1: dict.fromkeys(long, bench5.LONG)})
                return (pairs[0]["result"], components[0].get("below"), corner["result"]), pairs[0]
            reason = f"code 1 at {pending:.7g} uA"
            for missing, steps in lost.items():
                with self.subTest(name, missing=missing):
                    found, pair = verdicts({**code1, pending: steps}, pending)
                    self.assertEqual((found, pair["margin_Hz"]), (("unresolved",) * 3, -1e7))  # the gap is kept
                    self.assertIn(reason, pair["reason"])
            with self.subTest(name):
                found, pair = verdicts(code1, pending)
                self.assertEqual((found, pair["margin_Hz"]), (("unresolved",) * 3, -1e7))
                found, pair = verdicts(code1, pending, repeated)
                self.assertEqual((found, round(pair["margin_Hz"])), (("shared", None, "met"), 30_000_000))
                # Over one window row 5 would find the turn, and a lower retry could not reach code 0.
                self.assertEqual(verdicts({**code1, pending: lost["fine"]})[0], ("apart", "apart", "not met"))
                low = {bench5.COARSE: bench5.reading(2.5395e9), bench5.FINE: None}
                self.assertEqual(verdicts({**code1, pending: low}, pending)[0], ("apart", "apart", "not met"))

    def test_a_retry_over_another_window_reserves_the_step_change_and_both_guards(self):
        code1 = {574.7006: 2.54001e9, 645.0796: 2.54501e9, 724.0773: 2.55001e9, 812.7493: 2.56001e9}
        limit = 2.57001e9 - 2 * GUARD - 0.3 - continuity.LIMIT_HZ  # the longer window's reference bias is 0.3 Hz larger
        for coarse, result in ((limit + 1, "unresolved"), (limit - 1, "apart")):
            with self.subTest(coarse=coarse):
                codes = {0: dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.57001e9))),
                         1: {512.0: {bench5.COARSE: bench5.reading(coarse), bench5.FINE: None}, **code1},
                         # Another code supplies the longer window's guard for this step pair.
                         2: {512.0: 2.50001e9}}
                _, pairs, _ = self.reduced(codes, windows={1: {512.0: bench5.LONG}, 2: bench5.LONG})
                self.assertEqual(pairs[0]["result"], result)

    def test_a_failed_step_could_leave_a_difference_unresolved_on_the_far_side_of_its_neighbour(self):
        # Row 5 withholds a change inside the difference guard whatever its sign, so it is no turn.
        rest = {456.1401: 2.53001e9, 574.7006: 2.54001e9, 645.0796: 2.50001e9, 724.0773: 2.48001e9}
        code0 = dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.54041e9)))  # 400 kHz above code 1, beyond both guards
        for hz, result in ((2.54021e9, "unresolved"), (2.535e9, "apart")):
            failed = {bench5.COARSE: bench5.reading(hz - 10_000), bench5.FINE: None}
            for reading in (failed, hz):
                with self.subTest(hz=hz, completed=reading is hz):
                    _, pairs, _ = self.reduced({0: code0, 1: {**rest, 512.0: reading}})
                    self.assertEqual(pairs[0]["result"], result)
                    self.assertLess(pairs[0]["margin_Hz"], -pairs[0]["guard_Hz"])  # the measured gap is kept

    def coarse_guard_case(self, steps, gap=600_000):
        """Code 1 has a turn near 512 uA and a separate interval that keeps the measured gap fixed."""
        code0 = dict(zip(FALL_UA, (3.30001e9, 3.00001e9, 2.54001e9 + gap)))
        code1 = {362.0387: 2.54001e9, 406.3747: 2.52001e9, 456.1401: 2.51001e9, 512.0: steps,
                 574.7006: 2.54001e9, 645.0796: 2.52901e9, 724.0773: 2.48001e9}
        return self.reduced({0: code0, 1: code1})

    def test_a_coarse_difference_inside_the_guard_keeps_a_gap_open_with_either_step_missing(self):
        # Against 574.7006 uA the coarse change is 250 kHz, the fine change 360 kHz.
        # Row 5 withholds that change even though the fine difference clears the guard.
        complete = bench5.pair(2_540_250_000, change=120_000)
        for gap, expected in ((600_000, ("unresolved",) * 3), (700_000, ("apart", "apart", "not met"))):
            for missing in (bench5.FINE, bench5.COARSE, None):
                with self.subTest(gap=gap, missing=missing):
                    steps = {step: None if step == missing else value for step, value in complete.items()}
                    components, pairs, corner = self.coarse_guard_case(steps, gap)
                    self.assertEqual((pairs[0]["margin_Hz"], components[0]["gap_below_Hz"]), (-gap, gap))
                    self.assertEqual((pairs[0]["result"], components[0]["below"], corner["result"]), expected)
                    self.assertIn("code 1 at 512", components[1]["high_undecided"])

    def test_a_retry_cannot_extend_the_coarse_guard_past_the_surviving_step(self):
        # A fixed coarse reading must be within the difference guard itself.
        # A fixed fine reading must be within one step allowance of that range.
        centre = 2_540_000_000
        for surviving, allowance in ((bench5.COARSE, 0), (bench5.FINE, continuity.LIMIT_HZ)):
            for offset, result in ((-1, "unresolved"), (1, "apart")):
                with self.subTest(surviving=surviving, offset=offset):
                    steps = {bench5.COARSE: None, bench5.FINE: None}
                    steps[surviving] = bench5.reading(centre + 2 * GUARD + allowance + offset)
                    _, pairs, _ = self.coarse_guard_case(steps)
                    self.assertEqual(pairs[0]["result"], result)

    def test_an_undecided_sample_adds_nothing_where_it_cannot_reach(self):
        # Between two qualifying readings: no further than either. Alone between quiet samples: nowhere.
        for name, code1 in {"bounded": {512.0: None, 574.7006: 2.50001e9, 645.0796: (2.65001e9,), 724.0773: 2.30001e9},
                            "isolated": {512.0: None, 574.7006: (2.65001e9,), 645.0796: None}}.items():
            with self.subTest(name):
                _, pairs, corner = self.undecided(code1)
                self.assertEqual((pairs[0]["result"], corner["result"]), ("apart", "not met"))

    def test_a_run_of_undecided_samples_is_named_at_both_ends_of_a_component(self):
        code1 = {512.0: 2.50001e9, 574.7006: (2.60001e9,), 645.0796: (2.65001e9,)}
        for component in self.undecided(code1)[0]:
            for end in ("high_undecided", "low_undecided"):
                self.assertIn("code 1 at 574.7006 uA (failed measurement); code 1 at 645.0796 uA", component[end])


class CompletionTests(unittest.TestCase):
    """Whatever undecided samples turn out to read, row 5 gains no interval this reducer has not allowed for."""
    GRID = [512 * 2 ** (i / 6) for i in range(12)]
    PVT = ("tt", "25", "3.30")
    PENDING = {"failed": lambda hz: {bench5.COARSE: bench5.reading(hz), bench5.FINE: None},
               "unsettled": lambda hz: {step: bench5.reading(None) for step in (bench5.COARSE, bench5.FINE)},
               "single step": lambda hz: {bench5.COARSE: bench5.reading(hz)}}

    def tables(self, points):
        """Row 5's interval and sample rows for one code, from ``{grid index: (window, step pair)}``."""
        samples = []
        for index, (window, readings) in sorted(points.items()):
            steps = {step: ("bench/corners/run", values) for step, values in readings.items()}
            found = row5.build_sample(bench5.BENCH, bench5.REFERENCES[window], self.GRID[index], steps, window, 10)
            samples.append(dict(found, grid_index=index))
        report = row5.code_report(samples)
        return ([continuity.span_of(row5.interval_row(self.PVT, 5, *pair)) for pair in report["intervals"]],
                [row5.sample_row(self.PVT, 5, found) for found in samples])

    def decided(self, rng, hz):
        kind = rng.random()
        if kind < 0.1:
            return {step: bench5.reading(None, amp=0.0) for step in (bench5.COARSE, bench5.FINE)}
        return bench5.pair(hz, rng.uniform(-1e5, 1e5), vds=9.0 if kind < 0.15 else 1.0)

    def case(self, rng, windows):
        """One code's samples and the grid indices of the undecided ones."""
        points, waiting, hz = {}, [], 2.0e9
        trend = rng.choice((-1, 1))
        indices = [i for i in range(len(self.GRID)) if rng.random() < 0.8]
        for index in indices:
            trend = -trend if rng.random() < 0.25 else trend
            hz += trend * rng.choice((5e4, 2.5e5, 4e5, 1e6, 2e7, 6e7))
            window = rng.choice(windows)
            if rng.random() < 0.3:
                waiting.append(index)
                points[index] = window, rng.choice(list(self.PENDING.values()))(hz)
            else:
                points[index] = window, self.decided(rng, hz)
        return points, waiting

    def uncovered(self, rng, windows):
        """Completed intervals of one random code that leave the measured spans and possible stretches."""
        points, waiting = self.case(rng, windows)
        spans, samples = self.tables(points)
        allowed = []
        for low, high in sorted((s["lo"][0], s["hi"][0]) for s in
                                [*spans, *continuity.possible_stretches(spans, samples)]):
            if allowed and low <= allowed[-1][1]:
                allowed[-1][1] = max(allowed[-1][1], high)
            else:
                allowed.append([low, high])
        completed = dict(points)
        for index in waiting:
            if rng.random() < 0.9:  # the rest stay undecided
                near = [values[bench5.FINE]["clk_freq"] for _, values in points.values()
                        if values.get(bench5.FINE) and values[bench5.FINE]["clk_freq"] > 0] or [2.0e9]
                hz = rng.choice(near) + rng.choice((-1, 1)) * rng.choice((3e5, 1e6, 3e7, 1e8, 1e9))
                completed[index] = rng.choice(windows), self.decided(rng, hz)
        return [span for span in self.tables(completed)[0]
                if not any(low <= span["lo"][0] and span["hi"][0] <= high for low, high in allowed)], len(waiting)

    def test_every_interval_a_completion_can_form_was_possible(self):
        for name, windows in (("one window", [bench5.SHORT]), ("two windows", [bench5.SHORT, bench5.LONG])):
            rng = random.Random(121)
            sizes = []
            for case in range(2000):
                found, waiting = self.uncovered(rng, windows)
                sizes.append(waiting)
                self.assertEqual(found, [], f"{name}, case {case}")
            self.assertGreater(sum(size == 1 for size in sizes), 200)
            self.assertGreater(sum(size > 1 for size in sizes), 1000)

    def verdicts(self, codes):
        """Pair, break and corner verdicts of ``{code: points}``, every other code quiet."""
        rows, spans, samples = [], [], []
        for code in range(32):
            found = []
            for index, (window, readings) in sorted(codes.get(code, {}).items()):
                steps = {step: ("bench/corners/run", values) for step, values in readings.items()}
                found.append(dict(row5.build_sample(bench5.BENCH, bench5.REFERENCES[window], self.GRID[index], steps,
                                                    window, 10), grid_index=index))
            result = row5.code_report(found)
            rows.append(dict(zip(continuity.KEY, HERE), code=code,
                             result=result["kind"] if code in codes else continuity.QUIET))
            spans += [row5.interval_row(self.PVT, code, *pair) for pair in result["intervals"]]
            samples += [row5.sample_row(self.PVT, code, sample) for sample in found]
        row3 = dict(zip(continuity.KEY, HERE), code=0, loop_set_uA=self.GRID[0], result="qualified", fine_Hz=3.3e9,
                    uncertainty_Hz=GUARD)
        components, pairs, _, corner = continuity.corner_report(HERE, rows, spans, samples, row3)
        return components, pairs, corner

    def point(self, rng, windows):
        """Three neighbouring codes, each falling with some turns and a few undecided currents."""
        codes, waiting = {}, []
        for code, top in enumerate((3.3e9, 2.85e9, 2.5e9)):
            points, hz, turn = {}, top, rng.randrange(3, 14)
            for index in range(rng.randrange(0, 3) if code else 0, 9, rng.choice((1, 1, 2))):
                window = rng.choice(windows) if rng.random() < 0.2 else bench5.SHORT
                points[index] = window, bench5.pair(hz - 1e4)
                if (code or index) and rng.random() < 0.12:
                    waiting.append((code, index))
                    points[index] = window, rng.choice(list(self.PENDING.values()))(hz)
                hz += (1 if index > turn else -1) * rng.choice((2e5, 3e6, 8e7, 2e8, 3e8))
            codes[code] = points
        return codes, waiting

    def test_no_completion_undoes_a_definite_verdict(self):
        opposite = {"shared": "apart", "apart": "shared", "met": "not met", "not met": "met"}
        counts = dict.fromkeys(opposite, 0)
        for windows in ([bench5.SHORT], [bench5.SHORT, bench5.LONG]):
            rng = random.Random(141)
            for case in range(1500):
                codes, waiting = self.point(rng, windows)
                if not waiting:
                    continue
                _, pairs, corner = self.verdicts(codes)
                definite = [(row["code"], row["result"]) for row in pairs if row["result"] in opposite]
                for result in [*(result for _, result in definite), corner["result"]]:
                    if result in counts:
                        counts[result] += 1
                for _ in range(6):
                    done = {code: dict(points) for code, points in codes.items()}
                    moved = False
                    for code, index in waiting:
                        original, readings = codes[code][index]
                        coarse = readings[bench5.COARSE]
                        if coarse["clk_sustained"]:
                            # Retry the missing half-step without replacing the coarse reading.
                            fine = bench5.reading(coarse["clk_freq"] + rng.uniform(-1e5, 1e5))
                            done[code][index] = original, {bench5.COARSE: coarse, bench5.FINE: fine}
                            continue
                        window = rng.choice([w for w in windows if w[1] >= original[1]])
                        near = [values[bench5.FINE]["clk_freq"] for _, values in codes[code].values()
                                if values.get(bench5.FINE) and values[bench5.FINE]["clk_freq"] > 0] or [2.5e9]
                        hz = rng.choice(near) + rng.choice((-1, 1)) * rng.choice((1e5, 4e5, 5e6, 1e8, 6e8))
                        done[code][index] = window, self.decided(rng, hz)
                        moved |= window != original
                    _, after, later = self.verdicts(done)
                    found = [(result, after[code]["result"]) for code, result in definite]
                    if corner["result"] in opposite:
                        found.append((corner["result"], later["result"]))
                    for result, then in found:
                        # A sample completed over a longer window leaves new changes to settle beside it.
                        allowed = (result, "unresolved") if moved else (result,)
                        self.assertIn(then, allowed, (windows, case, later["misses"]))
        self.assertGreater(min(counts.values()), 5, counts)

    def test_grid_steps_count_the_row_5_benchs_own_current_axis(self):
        (axis,) = [axis for axis in row5.cli.load(row5.BENCH).sweep if axis.name == "tail_current"]
        currents = [{"loop_set_uA": float(label.removesuffix("u"))} for label in axis.labels]
        for apart in (1, 2, 3):
            self.assertEqual({continuity.grid_steps(*ends) for ends in zip(currents, currents[apart:])}, {apart})

    def test_a_sample_row_5_compares_on_one_side_only_is_not_bounded_by_the_other(self):
        pending = self.PENDING["failed"](2.1e9)
        for name, last, window in (("another window", 4, bench5.LONG), ("grid gap", 7, bench5.SHORT)):
            points = {2: (bench5.SHORT, bench5.pair(2.0e9)), 3: (bench5.SHORT, pending),
                      last: (window, bench5.pair(2.05e9))}
            with self.subTest(name):
                _, samples = self.tables(points)
                self.assertEqual([(s["lo"][0], s["hi"][0]) for s in continuity.possible_stretches([], samples)],
                                 [(-math.inf, math.inf)] * 2)
                (span,), _ = self.tables({**points, 3: (bench5.SHORT, bench5.pair(2.4e9))})
                self.assertGreater(span["hi"][0], 2.3e9)
        points[4] = bench5.SHORT, bench5.pair(2.05e9)
        del points[7]
        (bounded,) = continuity.possible_stretches([], self.tables(points)[1])
        self.assertEqual((bounded["lo"][0], bounded["hi"][0]), (2.00001e9, 2.05001e9))


class PartialEvidenceTests(unittest.TestCase):
    """Archived row 5 runs that on their own leave samples or whole points incomplete."""
    SETTLE = "tuning-slope-row5-settle"
    COARSE_RUN, FINE_RUN = "20270101-181157-eebb564", "20270101-181132-eebb564"

    def reduced(self, bench, records, listed=()):
        references = {window[0].name: window[3] for window in row5.WINDOWS}[bench]
        lock = row5.build_tables(records, references, bench)
        return continuity.reduce(lock, continuity.read_row3(), refinement_records=[(bench, run) for run in listed])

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

    def test_a_refinement_run_is_told_apart_from_another_benchs_run_of_the_same_id(self):
        shared_id = "20270101-115337-2b14725"  # 19 points on the short bench, 3 of code 30 on the long one
        windows = [(bench, ref, [shared_id], refs) for bench, ref, records, refs in row5.WINDOWS if shared_id in records]
        for bench, count in (("tuning-slope-row5", 19), ("tuning-slope-row5-long", 3)):
            with self.subTest(bench=bench), mock.patch.object(row5, "WINDOWS", windows), \
                    mock.patch.object(continuity, "REFINEMENTS", {bench: [shared_id]}):
                listed = continuity.build()[0]["refinements"]
                self.assertEqual(len(listed), count)
                for row in listed:
                    self.assertTrue(any(str(log).startswith(f"{bench}/corners/{shared_id}/")
                                        for name, log in row.items() if name.endswith("_log")))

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
        # Share the parsed archive across failure scenarios. Each scenario edits a copy.
        cls.archive = {}
        cls.addClassCleanup(cls.archive.clear)

    def test_the_published_tables_and_report_rebuild_from_the_recorded_runs(self):
        continuity.main(["--check"])

    def without(self, rail, code, currents):
        """Reduce only the affected typical corner, failing fine steps in raw or compact runs."""
        read = row5.qualify.read_run
        missing = {f"tt_25c_{rail}v_load_code-{code}_tail_current-{ua}u" for ua in currents}

        def missing_fine(tb, record, *args, **kwargs):
            key = tb.experiment_dir, record
            if key not in self.archive:
                self.archive[key] = read(tb, record, *args, **kwargs)
            step, readings = self.archive[key]
            if tb.experiment_dir == row5.BENCH and math.isclose(step, bench5.FINE):
                readings = readings.copy()
                for point in missing.intersection(readings):
                    self.assertIsNotNone(readings[point])
                    readings[point] = None
                    missing.remove(point)
            return step, readings
        with mock.patch.object(row5.qualify, "read_run", missing_fine), \
                mock.patch.object(row5, "all_pvt", return_value=[("tt", "25", rail)]):
            lock = continuity.lock_tables()
        self.assertFalse(missing)
        return continuity.reduce(lock, continuity.read_row3())

    def test_a_code_that_loses_every_interval_keeps_the_break_it_could_bridge_unresolved(self):
        # Remove alternate readings, including the new compact midpoints. Two
        # consecutive failures could hide an interval anywhere in frequency.
        rising = ("1448.155", "1824.561", "2580.318", "4096")
        for failed, intervals, broken in ((("645.0796", *rising), 0, (2, 1)), (rising, 1, (2, 0))):
            with self.subTest(failed=failed):
                tables = self.without("3.30", 17, failed)
                (corner,), pairs = tables["corners"], {r["code"]: r for r in tables["pairs"]}
                self.assertEqual({r["code"]: r["intervals"] for r in tables["codes"]}[17], intervals)
                self.assertEqual((corner["resolved_breaks"], corner["unresolved_breaks"]), broken)
                self.assertEqual((corner["result"], corner["pairs_apart_list"]), ("not met", "28-29 29-30"))
                unresolved = [r for r in tables["components"] if r.get("below") == "unresolved"]
                if intervals:
                    self.assertEqual((pairs[16]["result"], pairs[17]["result"], unresolved), ("shared", "shared", []))
                    continue
                self.assertEqual((pairs[16]["result"], pairs[17]["result"]), ("open", "open"))
                (gap,) = unresolved
                self.assertEqual((gap["low_code"], f"{gap['gap_below_Hz'] / 1e6:.3f}"), (16, "10.021"))
                self.assertIn("code 17 at 645.0796 uA (failed measurement)", gap["below_reason"])

    def test_failed_interior_readings_can_hide_a_whole_lock_interval(self):
        # Compare with the unmodified archive, rebuilt by the report check.
        for failed, expected, margin in ((("645.0796",), "unresolved", -66.283),
                                         (("512", "645.0796"), "unresolved", -66.283), ((), "shared", 74.903)):
            with self.subTest(failed=failed):
                tables = self.without("2.97", 16, failed) if failed else self.sampled
                pairs = {int(r["code"]): r for r in tables["pairs"] if r["rail_V"] == "2.97"}
                (corner,) = [r for r in tables["corners"] if r["rail_V"] == "2.97" and r["result"] != "not measured"]
                self.assertEqual(pairs[15]["result"], expected)
                self.assertAlmostEqual(float(pairs[15]["margin_Hz"]) / 1e6, margin, places=3)
                self.assertEqual((pairs[29]["result"], corner["result"]), ("apart", "not met"))
                self.assertEqual(corner["pairs_apart_list"], "29-30")
                if failed:
                    self.assertEqual(pairs[15]["reason"], "; ".join(
                        f"code 16 at {ua} uA (failed measurement)" for ua in failed))
                    self.assertEqual(pairs[15]["next_code_interval"], "2048-3250.997 uA rising")
                else:
                    self.assertEqual(pairs[15]["next_code_interval"], "512-812.7493 uA falling")

    def test_an_archive_overlap_that_a_failed_reading_could_remove_is_unresolved(self):
        for failed, expected, margin in ((("1290.159", "2048"), "unresolved", 105.518), ((), "shared", 36.289)):
            with self.subTest(failed=failed):
                tables = self.without("3.30", 7, failed) if failed else self.sampled
                (pair,) = [r for r in tables["pairs"] if (r["rail_V"], str(r["code"])) == ("3.30", "7")
                           and r["result"] != "not measured"]
                self.assertEqual(pair["result"], expected)
                self.assertAlmostEqual(float(pair["margin_Hz"]) / 1e6, margin, places=3)
                if failed:
                    self.assertIn("code 7 at 1290.159 uA (failed measurement)", pair["reason"])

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
        self.assertEqual([row["reaches_highest_qualifying"] for row in rows], ["unresolved", "yes", "yes"])
        self.assertIn("code 29 at 90.50967 uA (unresolved persistence)", rows[0]["misses"])
        self.assertEqual([row["highest_qualifying_Hz"] for row in rows], [row["top_high_Hz"] for row in rows])
        self.assertEqual({row["row3_top_inside"] for row in rows}, {"yes"})
        self.assertEqual([row["pairs_apart_list"] for row in rows], ["29-30", "28-29 29-30", "28-29 29-30"])
        self.assertEqual([f"{float(row['top_low_Hz']) / 1e9:.6f}" for row in rows], ["0.951813", "1.103672", "1.566643"])

    def test_unsettled_and_different_window_onsets_leave_their_pairs_and_breaks_unresolved(self):
        expected = {("2.97", "28"): "code 29 at 90.50967 uA (unresolved persistence)",
                    ("3.63", "27"): "code 28 at 161.2699-203.1873 uA (different windows)"}
        pairs = {(r["rail_V"], r["code"]): r for r in self.sampled["pairs"] if r["result"] == "unresolved"}
        breaks = {(r["rail_V"], r["low_code"]): r for r in self.sampled["components"] if r["below"] == "unresolved"}
        self.assertEqual(pairs.keys(), expected.keys())
        self.assertEqual(breaks.keys(), expected.keys())
        self.assertEqual(pairs["3.63", "27"]["qualifying_readings"], "overlap outside the lock intervals")
        for key, reason in expected.items():
            self.assertEqual(pairs[key]["reason"], reason)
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
                    self.assertGreater(float(row["qualifying_readings_gap_Hz"]), float(row["guard_Hz"]))
        closest = min((r for r in self.sampled["pairs"] if r["result"] == "apart"),
                      key=lambda r: float(r["qualifying_readings_gap_Hz"]))
        self.assertEqual((closest["rail_V"], closest["code"], closest["upper_code_lowest_set_uA"]),
                         ("3.30", "28", "456.1401"))
        self.assertAlmostEqual(float(closest["qualifying_readings_gap_Hz"]) / 1e6, 29.734, places=3)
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

    def test_slow_cold_unmeasured_codes_and_unsettled_onset_keep_row_4_open(self):
        slow = lambda r: (r["MOS"], r["resistor"], r["temp_C"]) == ("ss", "res_ss", "-40")
        corners = {r["rail_V"]: r for r in self.corners if slow(r)}
        for rail in ("2.97", "3.30"):
            row = corners[rail]
            self.assertEqual((row["result"], row["codes_with_intervals"], row["pairs_open"]),
                             ("unresolved", "1", "31"))
            self.assertEqual({int(c) for c in row["codes_open"].split()}, set(range(32)) - {30})
        row = corners["3.63"]
        self.assertEqual((row["result"], row["codes_with_intervals"], row["pairs_shared"], row["pairs_unresolved"]),
                         ("unresolved", "31", "26", "4"))
        pairs = {r["code"]: r for r in self.pairs if slow(r) and r["rail_V"] == "3.63" and r["result"] == "unresolved"}
        self.assertEqual(set(pairs), {"26", "27", "28", "29"})
        self.assertEqual(pairs["29"]["qualifying_readings"], "apart")
        self.assertIn("code 30 at 40.31747 uA (unresolved persistence)", pairs["29"]["reason"])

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
