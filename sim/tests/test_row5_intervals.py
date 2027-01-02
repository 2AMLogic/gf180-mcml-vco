"""Row 5 lock intervals need connected, converged samples with one resolved sign."""
import csv
import json
import shutil
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM / "tuning-slope-row5"))
import intervals

SCREEN, COARSE, FINE = 3.125e-12, 0.78125e-12, 0.390625e-12
SHORT, LONG = (16e-9, 40e-9), (16e-9, 80e-9)
REFERENCES = {SHORT: {COARSE: 0.3, FINE: 0.0}, LONG: {COARSE: 0.6, FINE: 0.2}}
GUARD = 2 * (129_000 + 0.3 + 0.05)
MOS = ("vds", "vgs", "vgd", "vgb", "vdb", "vsb", "vdb_fwd", "vsb_fwd")
BENCH = types.SimpleNamespace(
    sweep=[types.SimpleNamespace(name="tail_current", labels=["32u", "64u", "128u", "256u", "512u", "1024u", "2048u"])],
    checks={"xm1_vds": {"max": 3.63}},
    evidence=types.SimpleNamespace(stress_devices=[
        {"kind": "mos", "name": "xm1", "voltage_max_v": 3.63, "vdb_fwd_max_v": 1e-6}]))


def reading(freq, amp=0.2, vds=1.0):
    """One transient's measurements. ``freq`` None is a run without persistent late periods."""
    values = {f"xm1_{metric}": 0.0 for metric in MOS}
    values.update(xm1_vds=vds, clk_sustained=0 if freq is None else 1, clk_freq=-1 if freq is None else freq,
                  clk_vdiff_amp=amp, clk_t_first=3.7e-8, clk_t_last=3.99e-8)
    for role, count in (("loop", 16), ("takeoff", 2)):
        values.update({f"{role}_tail_{stage}_finger_{i}": 1e-5 for stage in (1, 2) for i in range(1, count + 1)})
    return values


def pair(freq, change=10_000.0, **kwargs):
    return {COARSE: reading(freq, **kwargs), FINE: reading(freq + change, **kwargs)}


def runs_of(samples, code=5, window=SHORT):
    """Harness runs holding ``{set uA: {step: values}}`` at tt, 25 C, 3.30 V."""
    points = {}
    for ua, steps in samples.items():
        for step, values in steps.items():
            points.setdefault(step, {})[f"tt_25c_3.30v_load_code-{code}_tail_current-{ua:.7g}u"] = values
    return [dict(folder=f"bench/corners/run-{window[1]:g}-{step:g}", window=window, cycles=10, step=step, points=found)
            for step, found in points.items()]


def report(samples, code=5, extra=()):
    """Reduce the samples, with any further runs, and return that code's tables."""
    tables = intervals.reduce(BENCH, REFERENCES, runs_of(samples, code) + list(extra))
    here = ("3.30", "typical", "res_typical", "25", code)
    mine = lambda row: (row["rail_V"], row["MOS"], row["resistor"], row["temp_C"], row["code"]) == here
    return {name: [row for row in rows if mine(row)] for name, rows in tables.items()}



class IntervalTests(unittest.TestCase):
    def test_two_converged_samples_with_a_resolved_difference_make_an_interval(self):
        out = report({64.0: pair(1.000e9), 128.0: pair(1.010e9)})
        (interval,), (code,) = out["intervals"], out["codes"]
        self.assertEqual(code["result"], "sustained oscillation, rated interval")
        self.assertEqual((interval["sign"], interval["set_low_uA"], interval["set_high_uA"]), ("rising", 64.0, 128.0))
        self.assertEqual((interval["span_low_Hz"], interval["span_high_Hz"]), (1.000e9 + 10_000, 1.010e9 + 10_000))
        self.assertEqual(interval["difference_guard_Hz"], GUARD)
        self.assertAlmostEqual(interval["vds_margin_V"], 2.63)

    def test_a_falling_slope_is_reported_with_its_sign(self):
        (interval,) = report({64.0: pair(1.010e9), 128.0: pair(1.000e9)})["intervals"]
        self.assertEqual(interval["sign"], "falling")

    def test_a_single_sample_cannot_establish_an_interval(self):
        out = report({64.0: pair(1.0e9)})
        self.assertEqual(out["intervals"], [])
        self.assertEqual(out["codes"][0]["result"], "sustained oscillation, NO rated interval")

    def test_a_difference_inside_the_guard_is_unresolved(self):
        out = report({64.0: pair(1.0e9), 128.0: pair(1.0e9 + GUARD - 1)})
        self.assertEqual(out["intervals"], [])
        self.assertEqual(out["codes"][0]["brackets_between_intervals"], "64-128 uA (unresolved difference)")
        self.assertEqual(out["samples"][0]["next_sign"], "unresolved difference")

    def test_a_difference_just_outside_the_guard_at_both_steps_is_resolved(self):
        self.assertEqual(len(report({64.0: pair(1.0e9), 128.0: pair(1.0e9 + GUARD + 1)})["intervals"]), 1)

    def test_the_sign_must_hold_at_both_steps(self):
        high = {COARSE: reading(1.0e9 + 300_000), FINE: reading(1.0e9 + 300_000 + 100_000)}
        low = {COARSE: reading(1.0e9), FINE: reading(1.0e9 + 100_000)}
        self.assertEqual(len(report({64.0: low, 128.0: high})["intervals"]), 1)
        # The finer step alone resolves the rise: the coarser difference is inside the guard.
        high[COARSE] = reading(1.0e9 + 200_000)
        self.assertEqual(report({64.0: low, 128.0: high})["intervals"], [])

    def test_a_reading_that_moves_with_the_step_supports_nothing(self):
        out = report({64.0: pair(1.0e9), 128.0: pair(1.1e9, change=129_000.0)})
        self.assertEqual(out["intervals"], [])
        self.assertEqual(out["samples"][1]["state"], "unresolved convergence")

    def test_a_stress_excursion_at_either_step_breaks_the_interval(self):
        over = pair(1.1e9)
        over[COARSE] = reading(1.1e9, vds=3.64)
        out = report({64.0: pair(1.0e9), 128.0: over, 256.0: pair(1.2e9)})
        self.assertEqual(out["intervals"], [])
        self.assertEqual([row["state"] for row in out["samples"]], ["eligible", "stress excursion", "eligible"])
        self.assertEqual(out["codes"][0]["result"], "sustained oscillation, NO rated interval")

    def test_a_decaying_or_unsettled_late_run_is_unresolved_not_absent(self):
        unsettled = {COARSE: reading(None, amp=0.05), FINE: reading(None, amp=0.05)}
        out = report({64.0: unsettled})
        self.assertEqual(out["samples"][0]["state"], "unresolved persistence")
        self.assertEqual(out["codes"][0]["result"], "unresolved, no sample sustained at both steps")

    def test_a_quiet_final_quarter_at_every_reading_is_no_observed_oscillation(self):
        quiet = {COARSE: reading(None, amp=1e-7), FINE: reading(None, amp=1e-7)}
        out = report({64.0: quiet, 128.0: {SCREEN: reading(None, amp=0.0)}}, code=31)
        self.assertEqual(out["codes"][0]["result"], "no observed oscillation")

    def test_a_screen_reading_alone_classifies_nothing_as_oscillating(self):
        out = report({64.0: {SCREEN: reading(1.0e9)}, 128.0: {SCREEN: reading(1.1e9)}})
        self.assertEqual(out["intervals"], [])
        self.assertEqual(out["codes"][0]["result"], "unresolved, single step only")
        self.assertEqual(out["samples"][0]["screen_Hz"], 1.0e9)

    def test_a_turn_bracket_is_excluded_from_both_intervals(self):
        out = report({32.0: pair(1.00e9), 64.0: pair(1.02e9), 128.0: pair(1.04e9),
                      256.0: pair(1.02e9), 512.0: pair(1.00e9)})
        self.assertEqual([(i["sign"], i["set_low_uA"], i["set_high_uA"]) for i in out["intervals"]],
                         [("rising", 32.0, 64.0), ("falling", 256.0, 512.0)])
        self.assertEqual(out["codes"][0]["brackets_between_intervals"], "64-256 uA (sign change)")

    def test_an_ineligible_sample_is_a_gap_and_a_lone_sample_beyond_it_is_not_an_interval(self):
        quiet = {COARSE: reading(None, amp=0.0), FINE: reading(None, amp=0.0)}
        out = report({32.0: pair(1.00e9), 64.0: pair(1.02e9), 128.0: quiet, 256.0: pair(1.06e9)})
        self.assertEqual([(i["set_low_uA"], i["set_high_uA"]) for i in out["intervals"]], [(32.0, 64.0)])

    def test_no_incomplete_or_failed_point_can_bridge_a_gap(self):
        # With no middle reading, the other four settings would form one
        # rising interval. Even an ordered, stress-clean screen breaks it.
        samples = {ua: {**pair(hz), SCREEN: reading(hz)} for ua, hz in
                   [(32, 1e9), (64, 1.01e9), (256, 1.03e9), (512, 1.04e9)]}
        self.assertEqual(len(report(samples)["intervals"]), 1)
        middle = reading(1.02e9)
        for steps, state in [
            ({SCREEN: middle}, "sustained"),
            ({COARSE: middle}, "incomplete step pair"),
            ({FINE: middle}, "incomplete step pair"),
            ({SCREEN: middle, COARSE: middle}, "incomplete step pair"),
            ({SCREEN: middle, FINE: reading(1.02e9, vds=3.64)}, "stress excursion"),
            ({SCREEN: middle, COARSE: None}, "failed measurement"),
            ({COARSE: middle, FINE: None}, "failed measurement"),
            ({FINE: None}, "failed measurement"),
        ]:
            with self.subTest(steps=list(steps), state=state):
                out = report({**samples, 128: steps})
                self.assertEqual([(r["set_low_uA"], r["set_high_uA"]) for r in out["intervals"]],
                                 [(32, 64), (256, 512)])
                self.assertNotIn("next_sign", out["samples"][1])
                self.assertEqual(out["samples"][2]["state"], state)
                if state == "stress excursion":
                    self.assertLess(out["samples"][2]["vds_margin_V"], 0)
                    self.assertEqual(out["samples"][2]["unpaired_1_excursions"], 1)

    def test_failed_run_keeps_every_attempted_setting_without_reading_partial_logs(self):
        bench, _, records, _ = intervals.WINDOWS[1]
        record = (bench / "records" / f"{records[0]}.md").read_text()
        failed = record.replace("` ok: log", "` error: log")
        with mock.patch.object(intervals.qualify, "read_evidence", return_value=(failed, False)):
            tables = intervals.build_tables([records[0]], [], bench.name)
        self.assertGreater(len(tables["samples"]), 0)
        self.assertEqual(len(tables["samples"]), failed.count("` error: log"))
        for row in tables["samples"]:
            self.assertEqual(row["state"], "failed measurement")
            self.assertTrue(row["screen_log"].endswith(".log"))
            self.assertNotIn("late_half_pp_V", row)
        self.assertEqual({r["result"] for r in tables["codes"] if r["samples"]}, {"unresolved, failed measurement"})

    def test_the_measurement_window_accepts_every_time_spelling_the_harness_accepts(self):
        with tempfile.TemporaryDirectory() as tmp:
            bench = Path(tmp) / intervals.BENCH.name
            shutil.copytree(intervals.BENCH / "testbench", bench / "testbench")
            manifest_path = bench / "testbench" / "tb.json"
            manifest = json.loads(manifest_path.read_text())
            self.assertEqual((manifest["oscillator"]["t_start"], manifest["oscillator"]["t_stop"]), ("16n", "40n"))
            manifest["oscillator"].update(t_start="16ns", t_stop="40N")
            manifest_path.write_text(json.dumps(manifest))
            reference, stress_tstop = intervals.WINDOWS[0][1], []
            published = intervals.cli.load(intervals.BENCH)
            axis, = (axis for axis in published.sweep if axis.name == "tail_current")
            at = axis.labels.index("64u")
            low, high = (float(label.removesuffix("u")) for label in axis.labels[at:at + 2])
            samples = {low: pair(1.0e9), high: pair(1.01e9)}
            quiet = dict.fromkeys(published.checks, 0.0)

            def read_run(tb, record, tstop, **_):
                stress_tstop.append(tstop)
                step = {"coarse": COARSE, "fine": FINE}[record]
                if tb.directory.parent == reference:
                    return step, {"tt_25c_3.30v": {"osc_sustained": 1, "osc_freq": intervals.REFERENCE_HZ}}
                return step, {f"tt_25c_3.30v_load_code-5_tail_current-{ua:.7g}u": {**quiet, **values[step]}
                              for ua, values in samples.items()}

            with mock.patch.object(intervals.qualify, "read_run", side_effect=read_run):
                tables = intervals.build_tables(windows=[(bench, reference, ["coarse", "fine"], ["coarse", "fine"])])
            self.assertEqual(stress_tstop, [41e-9] * 4)
            self.assertEqual([(r["code"], float(r["loop_set_uA"]), r["window_ns"], r["state"]) for r in tables["samples"]],
                             [(5, low, "16-40", "eligible"), (5, high, "16-40", "eligible")])
            (interval,) = tables["intervals"]
            self.assertEqual((interval["sign"], interval["set_low_uA"], interval["set_high_uA"]), ("rising", low, high))

    def test_unmeasured_grid_gap_cannot_join_two_runs(self):
        out = report({32: pair(1e9), 64: pair(1.01e9), 512: pair(1.02e9), 1024: pair(1.03e9)})
        self.assertEqual(len(out["intervals"]), 2)
        self.assertIn("gap in current grid", out["codes"][0]["brackets_between_intervals"])

    def test_refining_a_two_sample_span_can_reveal_a_turn_or_an_unresolved_difference(self):
        ends = {64: pair(1e9), 256: pair(1.001e9)}
        deferred = report(ends)
        self.assertEqual(deferred["intervals"], [])
        self.assertEqual(deferred["samples"][0]["next_withheld"], "refine two-sample span")
        turn = report({**ends, 128: pair(1.01e9)})
        self.assertEqual(turn["intervals"], [])
        self.assertEqual([r["next_sign"] for r in turn["samples"][:-1]], ["rising", "falling"])
        self.assertEqual(turn["codes"][0]["brackets_between_intervals"], "64-256 uA (sign change)")
        flat = report({64: pair(1e9), 128: pair(1e9 - 120000), 256: pair(1e9 - 339000)})
        self.assertEqual(flat["intervals"], [])
        self.assertEqual([r["next_sign"] for r in flat["samples"][:-1]], ["unresolved difference"] * 2)
        self.assertEqual(report({**ends, 128: pair(1.0005e9)})["intervals"][0]["samples"], 3)

    def test_unrefined_flat_stretch_is_withheld_even_inside_a_longer_run(self):
        out = report({32: pair(1e9), 64: pair(1.01e9), 256: pair(1.0104e9), 512: pair(1.03e9)})
        self.assertEqual(len(out["intervals"]), 2)
        self.assertEqual(out["samples"][1]["next_withheld"], "refine flat span")

    def test_coarse_same_sign_dip_needs_refinement_before_publication(self):
        survey = {32: pair(1e9), 128: pair(1.02e9), 512: pair(1.025e9), 2048: pair(1.04e9)}
        out = report(survey)
        self.assertEqual(out["intervals"], [])
        self.assertEqual(out["samples"][1]["next_withheld"], "refine local flattening")
        refined = report({**survey, 256: pair(1.022e9)})
        self.assertEqual(refined["intervals"][0]["samples"], 5)

    def test_a_sharp_change_of_slope_lists_its_untested_midpoints(self):
        grid = [32, 64, 128, 256, 512, 1024, 2048]
        listed = lambda samples: [point for _, point in intervals.refinement(
            intervals.reduce(BENCH, REFERENCES, runs_of(samples)), grid)]
        at = lambda ua: f"tt_25c_3.30v_load_code-5_tail_current-{ua}u"
        drop = {32: pair(1e9), 128: pair(1.06e9), 512: pair(1.07e9), 2048: pair(1.079e9)}
        self.assertEqual(listed(drop), [at(64), at(256)])
        self.assertEqual(listed({**drop, 128: pair(1.04e9), 512: pair(1.05e9)}), [])  # fourfold
        # A measured midpoint is not listed again; the other stays listed while the ratio holds.
        self.assertEqual(listed({**drop, 64: pair(1.03e9)}), [at(256)])
        # A turn is already bracketed and cut.
        self.assertEqual(listed({32: pair(1e9), 128: pair(1.06e9), 512: pair(1.05e9)}), [])

    def test_a_barely_resolved_half_beside_an_unresolved_half_is_withheld(self):
        out = report({64: pair(1e9), 128: pair(1e9 + 260670), 256: pair(1e9 + 464100)})
        self.assertEqual(out["intervals"], [])
        self.assertEqual(out["samples"][0]["next_withheld"], "beside unresolved difference")
        self.assertEqual(out["samples"][1]["next_sign"], "unresolved difference")

    def test_screen_sign_changes_are_bracketed_as_unconfirmed(self):
        out = report({64.0: {SCREEN: reading(1.0e9)}, 128.0: {SCREEN: reading(1.1e9)}, 256.0: {SCREEN: reading(1.0e9)}})
        self.assertEqual(out["codes"][0]["largest_step_sign_change_brackets"], "64-256 uA")

    def test_a_frequency_the_window_cannot_hold_three_late_periods_of_supports_nothing(self):
        # Three periods to the 6 ns final quarter of the 16-40 ns window: 0.5 GHz.
        slow = {64.0: pair(0.48e9), 128.0: pair(0.49e9)}
        out = report(slow)
        self.assertEqual(out["intervals"], [])
        self.assertEqual({row["state"] for row in out["samples"]}, {"window too short"})
        self.assertEqual(out["codes"][0]["result"], "unresolved, no sample sustained at both steps")
        self.assertEqual(len(report({64.0: pair(0.50e9), 128.0: pair(0.51e9)})["intervals"]), 1)

    def test_longer_window_supersedes_only_the_same_current(self):
        slow = {64.0: pair(0.48e9), 128.0: pair(0.49e9)}
        out = report({64: pair(0.6e9), 128: pair(0.7e9), 256: pair(0.8e9), 512: pair(0.9e9)},
                     extra=runs_of(slow, window=LONG))
        self.assertEqual([(i["window_ns"], i["set_low_uA"], i["set_high_uA"]) for i in out["intervals"]],
                         [("16-80", 64, 128), ("16-40", 256, 512)])
        self.assertEqual(out["intervals"][0]["difference_guard_Hz"], 2 * (129_000 + 0.6 + 0.05))
        self.assertEqual(out["intervals"][1]["difference_guard_Hz"], GUARD)
        self.assertEqual(out["codes"][0]["eligible_samples"], 4)
        self.assertEqual(out["codes"][0]["window_ns"], "16-40; 16-80")
        self.assertTrue(out["samples"][0]["fine_log"].startswith("bench/corners/run-8e-08-"))
        self.assertEqual([(row["loop_set_uA"], row["window_ns"], row["state"]) for row in out["samples"][4:]],
                         [(64, "16-40", "superseded by the longer window"),
                          (128, "16-40", "superseded by the longer window")])

    def test_quiet_long_window_retry_preserves_sustained_short_window_neighbors(self):
        short = {32: {SCREEN: reading(None, amp=0.0018)}, 64: pair(1e9), 128: pair(1.02e9)}
        out = report(short, code=19, extra=runs_of({32: {SCREEN: reading(None, amp=0.0003773)}}, 19, LONG))
        code, = out["codes"]
        self.assertEqual(code["result"], "sustained oscillation, rated interval")
        self.assertEqual((code["samples"], code["eligible_samples"]), (3, 2))
        self.assertEqual(out["intervals"][0]["window_ns"], "16-40")
        self.assertEqual(out["samples"][0]["state"], "no observed oscillation")

    def test_a_longer_retry_in_the_middle_splits_the_short_window_run(self):
        short = {32: pair(1e9), 64: pair(1.01e9), 128: pair(1.02e9), 256: pair(1.03e9), 512: pair(1.04e9)}
        for retry in (pair(1.02e9), {SCREEN: reading(None, amp=0.0)}):
            out = report(short, extra=runs_of({128: retry}, window=LONG))
            self.assertEqual([(i["set_low_uA"], i["set_high_uA"]) for i in out["intervals"]],
                             [(32, 64), (256, 512)])

    def test_every_code_of_every_combination_is_accounted_for(self):
        tables = intervals.reduce(BENCH, REFERENCES, [])
        self.assertEqual(len(tables["codes"]), 135 * 32)
        self.assertEqual({row["result"] for row in tables["codes"]}, {"not measured"})
        self.assertTrue(all(line.endswith("qualification OPEN") for line in intervals.summary(tables)))

    def test_a_step_pair_without_a_reference_run_is_refused(self):
        with self.assertRaisesRegex(ValueError, "no reference run"):
            intervals.reduce(BENCH, {SHORT: {COARSE: 0.3}}, runs_of({64.0: pair(1e9)}))

    def test_the_published_tables_rebuild_from_the_recorded_runs(self):
        intervals.main(["--check"])

    def test_measured_turns_and_flat_differences_do_not_reach_row_4(self):
        samples, spans = self.published("samples"), self.published("intervals")
        for rail, code, low, middle, high, signs in [
            ("2.97", "21", 1024, 1149.401, 1290.159, ["rising", "falling"]),
            ("2.97", "22", 812.7493, 912.2803, 1024, ["falling", "rising"]),
            ("2.97", "22", 1024, 1149.401, 1290.159, ["rising", "falling"]),
            ("3.63", "9", 1024, 1149.401, 1290.159, ["falling", "rising"]),
            ("2.97", "30", 256, 287.3503, 322.5398, ["rising", "falling"]),
            ("3.30", "19", 4096, 4597.605, 5160.637, ["unresolved difference"] * 2),
        ]:
            with self.subTest(rail=rail, code=code, middle=middle):
                rows = [r for r in samples if r["rail_V"] == rail and r["code"] == code
                        and r["state"] == "eligible" and low <= float(r["loop_set_uA"]) <= high]
                self.assertEqual([float(r["loop_set_uA"]) for r in rows], [low, middle, high])
                self.assertEqual([r["next_sign"] for r in rows[:2]], signs)
                rated = [r for r in spans if r["rail_V"] == rail and r["code"] == code]
                self.assertTrue(rated)
                for span in rated:
                    self.assertTrue(float(span["set_high_uA"]) <= low or float(span["set_low_uA"]) >= high)

    def test_the_bench_reproduces_the_row_3_readings_at_the_settings_they_share(self):
        def rows(path):
            with open(path, newline="") as stream:
                return list(csv.DictReader(stream))

        mine = {(r["rail_V"], r["MOS"], r["resistor"], float(r["temp_C"]), r["code"], float(r["loop_set_uA"])): r
                for r in rows(intervals.BENCH / "samples.csv") if r["window_ns"] == "16-40" and r["fine_Hz"]}
        shared = 0
        for row3 in rows(SIM / "top-frequency-row3" / "corners.csv"):
            key = (row3["rail_V"], row3["MOS"], row3["resistor"], float(row3["temp_C"]), row3["code"],
                   float(row3["loop_set_uA"]))
            if key in mine and mine[key]["fine_ps"] == row3["fine_ps"]:
                shared += 1
                self.assertEqual((mine[key]["coarse_Hz"], mine[key]["fine_Hz"]), (row3["coarse_Hz"], row3["fine_Hz"]))
        self.assertEqual(shared, 4)

    def published(self, name, corner=("typical", "res_typical", "25")):
        """The committed table's rows at one combination, by default the one every rail is sampled at."""
        with (intervals.BENCH / f"{name}.csv").open(newline="") as stream:
            return [r for r in csv.DictReader(stream) if (r["MOS"], r["resistor"], r["temp_C"]) == corner]

    def test_every_oscillating_code_is_rated_at_the_slow_cold_corner_at_3_63_V(self):
        slow = ("ss", "res_ss", "-40")
        codes = [r for r in self.published("codes", slow) if r["rail_V"] == "3.63"]
        self.assertEqual([r["result"] for r in codes],
                         ["sustained oscillation, rated interval"] * 31 + ["no observed oscillation"])
        rows = [r for r in self.published("samples", slow) if r["rail_V"] == "3.63" and r["state"] == "eligible"]
        for row in rows:
            self.assertEqual((int(row["coarse_excursions"]), int(row["fine_excursions"])), (0, 0))
            self.assertRegex(row["fine_log"], r"/points\.txt#ss_res_max_-40c_3\.63v_load_code-\d+_tail_current-[\d.]+u$")
        # Code 30 exceeds the ratings over most of its range; its one interval lies below that.
        span, = (r for r in self.published("intervals", slow) if r["rail_V"] == "3.63" and r["code"] == "30")
        self.assertEqual((span["sign"], float(span["set_low_uA"]), float(span["set_high_uA"])),
                         ("falling", 50.79683, 101.5937))

    def test_slow_cold_code_30_screen_excludes_junction_and_drain_body_excursions(self):
        rows = [r for r in self.published("samples", ("ss", "res_ss", "-40")) if r["code"] == "30"]
        for rail, source_uV, drain_uV in [("2.97", 352.282, 346.075), ("3.30", 54.749, 47.626)]:
            screen = [r for r in rows if r["rail_V"] == rail]
            for metric, peak in [("vsb_fwd_margin_V", source_uV), ("vdb_fwd_margin_V", drain_uV)]:
                worst = min(screen, key=lambda r: float(r[metric]))
                self.assertEqual((worst["state"], float(worst["loop_set_uA"])), ("stress excursion", 5160.637))
                self.assertAlmostEqual(-1e6 * float(worst[metric]), peak, places=3)
        for current, drain_mV, substrate_mV in [(128, 0.691, 0.685), (161.2699, 1.032, 1.025)]:
            row, = (r for r in rows if r["rail_V"] == "3.63" and float(r["loop_set_uA"]) == current)
            self.assertEqual(row["state"], "stress excursion")
            self.assertAlmostEqual(-1e3 * float(row["vdb_margin_V"]), drain_mV, places=3)
            self.assertAlmostEqual(-1e3 * float(row["vsub_margin_V"]), substrate_mV, places=3)

    def test_the_sharp_slope_at_3_30_V_code_18_is_measured_at_its_midpoints(self):
        rows = [r for r in self.published("samples") if r["rail_V"] == "3.30" and r["code"] == "18"
                and 1290 < float(r["loop_set_uA"]) < 2049]
        self.assertEqual([float(r["loop_set_uA"]) for r in rows], [1290.159, 1448.155, 1625.499, 1824.561, 2048])
        self.assertEqual({(r["state"], r["next_sign"], r["next_withheld"]) for r in rows}, {("eligible", "rising", "")})

    def test_the_longest_of_three_windows_decides_a_current_and_the_others_stay_recorded(self):
        xlong, settle = (16e-9, 160e-9), (16e-9, 640e-9)
        references = {**REFERENCES, xlong: {COARSE: 1.0, FINE: 0.2}, settle: {COARSE: 0.1, FINE: 0.2}}
        def late(amp):
            return {COARSE: reading(None, amp=amp), FINE: reading(None, amp=amp)}

        runs = (runs_of({64.0: {SCREEN: reading(None, amp=0.008)}, 128.0: pair(1.1e9), 256.0: pair(1.2e9)})
                + runs_of({64.0: late(0.004)}, window=LONG)
                + runs_of({64.0: late(0.002)}, window=xlong)
                + runs_of({64.0: late(0.0004)}, window=settle))
        tables = intervals.reduce(BENCH, references, runs)
        rows = [r for r in tables["samples"] if r["rail_V"] == "3.30" and r["code"] == 5 and r["loop_set_uA"] == 64]
        self.assertEqual({r["window_ns"]: r["state"] for r in rows},
                         {"16-640": "no observed oscillation", "16-160": "superseded by the longer window",
                          "16-80": "superseded by the longer window", "16-40": "superseded by the longer window"})
        # The quiet 16-640 ns reading is a gap: the two short-window neighbours still join.
        spans = [r for r in tables["intervals"] if r["rail_V"] == "3.30" and r["code"] == 5]
        self.assertEqual([(r["set_low_uA"], r["set_high_uA"], r["window_ns"]) for r in spans], [(128, 256, "16-40")])

    def test_a_completed_repeat_stands_in_for_a_failed_point_and_two_readings_still_collide(self):
        def run(folder, step, values):
            return dict(folder=folder, window=SHORT, cycles=10, step=step,
                        points={"tt_25c_3.30v_load_code-5_tail_current-64u": values})

        first = runs_of({64.0: {COARSE: reading(1e9)}, 128.0: pair(1.1e9)})
        failed, repeat = run("bench/corners/killed", FINE, None), run("bench/corners/repeat", FINE, reading(1e9 + 1e4))
        here = lambda tables, name: [r for r in tables[name] if r["rail_V"] == "3.30" and r["code"] == 5]
        gap = intervals.reduce(BENCH, REFERENCES, first + [failed])
        self.assertEqual(here(gap, "samples")[0]["state"], "failed measurement")
        self.assertEqual(here(gap, "intervals"), [])
        for order in ([failed, repeat], [repeat, failed]):
            tables = intervals.reduce(BENCH, REFERENCES, first + order)
            sample = here(tables, "samples")[0]
            self.assertEqual((sample["state"], sample["fine_Hz"]), ("eligible", 1e9 + 1e4))
            self.assertTrue(sample["fine_log"].startswith("bench/corners/repeat/"))
            self.assertEqual([(r["set_low_uA"], r["set_high_uA"]) for r in here(tables, "intervals")], [(64, 128)])
        with self.assertRaisesRegex(ValueError, "duplicate measurement"):
            intervals.reduce(BENCH, REFERENCES, first + [repeat, run("bench/corners/again", FINE, reading(1e9))])

    def test_each_longer_window_reserves_its_own_reference_bias(self):
        for bench, reference, _, records in intervals.WINDOWS:
            with self.subTest(bench=bench.name):
                self.assertEqual(len(records), 2)
                self.assertTrue((reference / "records" / f"{records[0]}.md").is_file())
        self.assertEqual([bench.name for bench, *_ in intervals.WINDOWS],
                         ["tuning-slope-row5", "tuning-slope-row5-long", "tuning-slope-row5-xlong",
                          "tuning-slope-row5-settle"])
        self.assertAlmostEqual(intervals.lowest_frequency((16e-9, 160e-9), 10), 3 / 36e-9)
        self.assertAlmostEqual(intervals.lowest_frequency((16e-9, 640e-9), 10), 3 / 156e-9)

    def test_code_30_above_2048_uA_at_3_63_V_is_measured_at_both_steps_and_excluded(self):
        high = [r for r in self.published("samples") if r["rail_V"] == "3.63" and r["code"] == "30"
                and r["window_ns"] == "16-80" and float(r["loop_set_uA"]) > 2048]
        self.assertEqual([float(r["loop_set_uA"]) for r in high], [2580.318, 3250.997, 4096, 5160.637])
        for row in high:
            with self.subTest(set_uA=row["loop_set_uA"]):
                self.assertEqual(row["state"], "stress excursion")
                self.assertEqual((float(row["coarse_ps"]), float(row["fine_ps"])), (0.78125, 0.390625))
                self.assertEqual((row["coarse_state"], row["fine_state"]), ("sustained", "sustained"))
                self.assertGreater(int(row["coarse_excursions"]), 0)
                self.assertGreater(int(row["fine_excursions"]), 0)
                self.assertLess(float(row["change_Hz"]), intervals.LIMIT_HZ)
                self.assertLess(float(row["vgb_margin_V"]), 0)
                self.assertLess(float(row["vsub_margin_V"]), 0)
                self.assertEqual(row["next_sign"], "")
        rated = [r for r in self.published("intervals") if r["rail_V"] == "3.63" and r["code"] == "30"]
        self.assertEqual(max(float(r["set_high_uA"]) for r in rated), 2048)

    def test_each_onset_sample_is_decided_by_its_longest_window_and_joins_no_interval(self):
        # (rail, code, set uA) -> (deciding window, verdict)
        onset = {
            ("2.97", 10, 512): ("16-640", "eligible"), ("2.97", 18, 406.3747): ("16-640", "no observed oscillation"),
            ("2.97", 25, 256): ("16-80", "eligible"), ("2.97", 30, 40.31747): ("16-640", "eligible"),
            ("3.30", 12, 512): ("16-640", "eligible"), ("3.30", 19, 406.3747): ("16-80", "no observed oscillation"),
            ("3.30", 23, 322.5398): ("16-80", "no observed oscillation"), ("3.30", 29, 101.5937): ("16-80", "eligible"),
            ("3.63", 13, 512): ("16-640", "no observed oscillation"), ("3.63", 20, 406.3747): ("16-640", "no observed oscillation"),
            ("3.63", 28, 161.2699): ("16-640", "eligible"),
        }
        samples = self.published("samples")
        spans = self.published("intervals")
        for (rail, code, current), (window, verdict) in onset.items():
            with self.subTest(rail=rail, code=code, set_uA=current):
                rows = [r for r in samples if r["rail_V"] == rail and int(r["code"]) == code
                        and float(r["loop_set_uA"]) == current]
                states = {r["window_ns"]: r["state"] for r in rows}
                self.assertEqual(states.pop(window), verdict)
                self.assertTrue(states)
                self.assertEqual(set(states.values()), {"superseded by the longer window"})
                decided = next(r for r in rows if r["window_ns"] == window)
                self.assertEqual(decided["next_sign"], "")
                if verdict == "eligible":
                    self.assertEqual((float(decided["coarse_ps"]), float(decided["fine_ps"])), (0.78125, 0.390625))
                    self.assertEqual((int(decided["coarse_excursions"]), int(decided["fine_excursions"])), (0, 0))
                    self.assertLess(float(decided["change_Hz"]), intervals.LIMIT_HZ)
                    self.assertGreater(float(decided["late_half_pp_V"]), 0.001)
                # No rated interval reaches down to an onset sample: each starts at a higher current.
                low = min(float(r["set_low_uA"]) for r in spans if r["rail_V"] == rail and int(r["code"]) == code)
                self.assertGreater(low, current)


if __name__ == "__main__":
    unittest.main()
