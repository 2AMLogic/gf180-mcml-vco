"""Row 5 lock intervals need connected, converged samples with one resolved sign."""
import csv
import sys
import types
import unittest
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM / "tuning-slope-row5"))
import intervals

SCREEN, COARSE, FINE = 3.125e-12, 0.78125e-12, 0.390625e-12
SHORT, LONG = (16e-9, 40e-9), (16e-9, 80e-9)
REFERENCES = {SHORT: {COARSE: 0.3, FINE: 0.0}, LONG: {COARSE: 0.6, FINE: 0.2}}
GUARD = 2 * (129_000 + 0.3 + 0.05)
MOS = ("vds", "vgs", "vgd", "vgb", "vdb", "vsb", "vdb_fwd", "vsb_fwd")
BENCH = types.SimpleNamespace(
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

    def test_a_turn_splits_the_samples_into_two_intervals_and_is_bracketed(self):
        out = report({32.0: pair(1.00e9), 64.0: pair(1.02e9), 128.0: pair(1.04e9),
                      256.0: pair(1.02e9), 512.0: pair(1.00e9)})
        self.assertEqual([(i["sign"], i["set_low_uA"], i["set_high_uA"]) for i in out["intervals"]],
                         [("rising", 32.0, 128.0), ("falling", 128.0, 512.0)])
        self.assertEqual(out["codes"][0]["brackets_between_intervals"], "64-256 uA (sign change)")

    def test_an_ineligible_sample_is_a_gap_and_a_lone_sample_beyond_it_is_not_an_interval(self):
        quiet = {COARSE: reading(None, amp=0.0), FINE: reading(None, amp=0.0)}
        out = report({32.0: pair(1.00e9), 64.0: pair(1.02e9), 128.0: quiet, 256.0: pair(1.06e9)})
        self.assertEqual([(i["set_low_uA"], i["set_high_uA"]) for i in out["intervals"]], [(32.0, 64.0)])

    def test_screen_samples_between_deciding_currents_must_be_sustained_and_ordered(self):
        def between(middle):
            low, high = pair(1.00e9), pair(1.10e9)
            low[SCREEN], high[SCREEN] = reading(1.001e9), reading(1.101e9)
            return report({64.0: low, 90.50967: {SCREEN: middle}, 128.0: high})

        self.assertEqual(len(between(reading(1.05e9))["intervals"]), 1)
        for middle, why in ((reading(None, amp=0.0), "gap between"), (reading(1.05e9, vds=3.64), "gap between"),
                            (reading(1.2e9), "reversal between")):
            out = between(middle)
            self.assertEqual(out["intervals"], [])
            self.assertEqual(out["codes"][0]["brackets_between_intervals"], f"64-128 uA ({why})")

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

    def test_a_code_measured_over_the_longer_window_is_judged_on_it_alone(self):
        slow = {64.0: pair(0.48e9), 128.0: pair(0.49e9)}
        out = report({256.0: pair(0.6e9), 512.0: pair(0.7e9)}, extra=runs_of(slow, window=LONG))
        (interval,) = out["intervals"]
        self.assertEqual((interval["window_ns"], interval["set_low_uA"], interval["set_high_uA"]), ("16-80", 64.0, 128.0))
        self.assertEqual(interval["difference_guard_Hz"], 2 * (129_000 + 0.6 + 0.05))
        self.assertTrue(out["samples"][0]["fine_log"].startswith("bench/corners/run-8e-08-"))
        self.assertEqual([(row["loop_set_uA"], row["window_ns"], row["state"]) for row in out["samples"]],
                         [(64.0, "16-80", "eligible"), (128.0, "16-80", "eligible"),
                          (256.0, "16-40", "superseded by the longer window"),
                          (512.0, "16-40", "superseded by the longer window")])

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
        self.assertEqual(shared, 3)


if __name__ == "__main__":
    unittest.main()
