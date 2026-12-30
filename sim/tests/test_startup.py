#!/usr/bin/env python3
"""Unit tests for a missing oscillation recorded rather than failed
(``oscillator.sustained``) and for the start-up measurement built on it
(``startup``): the padded crossings, the 0 / 1 verdict, the ``-1`` a point
without a sustained oscillation reads, and the time to reach 90 % of the
settled amplitude. The ideal-source tests run the composed deck with ngspice
and a stand-in library. They need no PDK.

    python3 -m unittest sim/tests/test_startup.py -v
"""

from __future__ import annotations

import copy
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import ExperimentFixture, fake_pdk
from harness import cli, corners, evidence, oscillator, runner


def sustained_manifest(**overrides) -> dict:
    base = {
        "netlist": "x.spice",
        "analyses": ["tran 1p 40n 0 1p"],
        "oscillator": {
            "t_start": "10n",
            "t_stop": "30n",
            "cycles": 50,
            "outputs": {"osc": ["out_p", "out_n"]},
            "sustained": {"min_amplitude": "1m"},
        },
        "checks": {"osc_sustained": {"min": 1}},
    }
    base.update(copy.deepcopy(overrides))
    return base


SUSTAINED_LINES = [
    "let h_osc_sig = v(out_p) - v(out_n)",
    (
        "let h_osc_diff = h_osc_sig + 1e-09 + 1000*(time >= 3e-08)"
        "*sin(2*PI*(time - 3e-08)/24p + PI)"
    ),
    "meas tran h_osc_span trig h_osc_diff val=0 rise=1 td=10n targ h_osc_diff val=0 rise=51 td=10n",
    "meas tran h_osc_first when h_osc_diff=0 rise=1 td=10n",
    "meas tran h_osc_last when h_osc_diff=0 rise=51 td=10n",
    "meas tran h_osc_vhi max h_osc_sig from=10n to=30n",
    "meas tran h_osc_vlo min h_osc_sig from=10n to=30n",
    "let h_osc_amp = (h_osc_vhi - h_osc_vlo)/2",
    "let h_osc_sustained = (h_osc_last <= 3e-08)*(h_osc_amp >= 0.001)",
]

SUSTAINED_MEASUREMENTS = {
    "osc_sustained": "h_osc_sustained",
    "osc_freq": "h_osc_sustained*(50/h_osc_span + 1) - 1",
    "osc_vdiff_amp": "(h_osc_vhi - h_osc_vlo)/2",
    "osc_t_first": "h_osc_sustained*(h_osc_first + 1) - 1",
    "osc_t_last": "h_osc_sustained*(h_osc_last + 1) - 1",
}

SUSTAINED_CRITERION = (
    "sustained oscillation = at least 51 rising zero crossings of the differential output inside "
    "the measurement window and a differential amplitude there of at least 1 mV; where it does not "
    "hold, <output>_sustained reads 0 and <output>_freq, <output>_t_first and <output>_t_last "
    "read -1"
)

#: The tran line needs ``cycles + 1`` padding periods past ``t_stop``: with a
#: 5 ps step the padding period is 120 ps, 51 of them 6.12 ns, so a 34 ns
#: run is too short for a 30 ns window.
TOO_SHORT = "tran 1p 34n 0 5p"


class SustainedDeriveTests(ExperimentFixture):
    def test_the_crossings_are_counted_on_a_padded_copy_and_the_verdict_is_a_measurement(self):
        tb = self.load(sustained_manifest())
        self.assertEqual(list(tb.analyses), ["tran 1p 40n 0 1p", *SUSTAINED_LINES])
        self.assertEqual(
            {name: tb.measure[name] for name in SUSTAINED_MEASUREMENTS}, SUSTAINED_MEASUREMENTS
        )

    def test_the_padding_follows_the_window_and_the_time_step(self):
        # 24 x 5 ps = 120 ps, and the padding starts where the window ends.
        tb = self.load(sustained_manifest(
            analyses=["tran 1p 60n 0 5p"],
            oscillator={"t_start": "20n", "t_stop": "40n", "cycles": 50,
                        "outputs": {"osc": ["out_p", "out_n"]},
                        "sustained": {"min_amplitude": "2m"}},
        ))
        self.assertEqual(
            tb.analyses[2],
            (
                "let h_osc_diff = h_osc_sig + 1e-09 + 1000*(time >= 4e-08)"
                "*sin(2*PI*(time - 4e-08)/120p + PI)"
            ),
        )
        self.assertEqual(
            tb.analyses[9], "let h_osc_sustained = (h_osc_last <= 4e-08)*(h_osc_amp >= 0.002)"
        )

    def test_without_sustained_nothing_changes(self):
        plain = sustained_manifest()
        del plain["oscillator"]["sustained"]
        plain["checks"] = {"osc_freq": {"min": 0}}
        tb = self.load(plain)
        self.assertNotIn("osc_sustained", tb.measure)
        self.assertEqual(tb.measure["osc_freq"], "50/h_osc_span")
        self.assertEqual(tb.analyses[1], "let h_osc_diff = v(out_p) - v(out_n)")
        self.assertIsNone(tb.evidence.sustained_criterion)
        self.assertIsNone(tb.evidence.t90_definition)

    def test_the_lines_follow_the_time_step_and_its_scaling(self):
        self.load(sustained_manifest())
        one = cli.load(self.tb_dir).analyses[2]
        self.assertIn("/24p + PI", one)  # 24 x 1 ps
        half = cli.load(self.tb_dir, tmax_scale=0.5).analyses
        self.assertEqual(half[0], "tran 1p 40n 0 500f")
        self.assertIn("/12p + PI", half[2])  # 24 x 0.5 ps

    def test_the_record_states_the_criterion(self):
        tb = self.load(sustained_manifest())
        self.assertEqual(tb.evidence.sustained_criterion, SUSTAINED_CRITERION)
        self.assertIn(f"- **Sustained-oscillation criterion**: {SUSTAINED_CRITERION}",
                      tb.evidence.render_lines())
        ev = evidence.from_manifest({"sustained_criterion": SUSTAINED_CRITERION})
        ev.validate()
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "must not be blank"):
            evidence.from_manifest({"sustained_criterion": " "}).validate()
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "must be a string"):
            evidence.from_manifest({"sustained_criterion": 1})

    def test_the_manifest_may_not_restate_the_criterion_or_redefine_a_measurement(self):
        with self.assertRaisesRegex(ValueError, "restates the oscillator field"):
            self.load(sustained_manifest(evidence={"sustained_criterion": "x"}))
        with self.assertRaisesRegex(ValueError, "redefines the oscillator measurement"):
            self.load(sustained_manifest(measure={"osc_sustained": "1"}))
        with self.assertRaisesRegex(ValueError, "names the measurement"):
            self.load(sustained_manifest(oscillator={
                "t_start": "10n", "t_stop": "30n", "cycles": 50,
                "outputs": {"osc": ["out_p", "out_n"]},
                "sustained": {"min_amplitude": "1m"},
                "window": {"osc_sustained": "avg v(out_p)"},
            }))

    def test_a_malformed_sustained_block_is_refused_naming_the_field(self):
        block = {"t_start": "10n", "t_stop": "30n", "cycles": 50, "outputs": {"osc": ["out_p", "out_n"]}}
        cases = [
            ("must be a JSON object", {**block, "sustained": "1m"}),
            ("unknown key.*floor", {**block, "sustained": {"floor": "1m"}}),
            ("require_late_cycle must be a boolean",
             {**block, "sustained": {"min_amplitude": "1m", "require_late_cycle": "false"}}),
            ("cycles.*must be at least 2",
             {**block, "cycles": 1, "sustained": {"min_amplitude": "1m", "require_late_cycle": True}}),
            ("must state 'min_amplitude'", {**block, "sustained": {}}),
            ("must be an ngspice voltage", {**block, "sustained": {"min_amplitude": "big"}}),
            ("must be greater than 0", {**block, "sustained": {"min_amplitude": "0"}}),
            ("must be greater than 0", {**block, "sustained": {"min_amplitude": "-1m"}}),
        ]
        for message, oscillator_block in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.load(sustained_manifest(oscillator=oscillator_block))

    def test_the_tran_must_run_past_the_padding(self):
        with self.assertRaisesRegex(ValueError, "at least 51 padding periods past t_stop"):
            self.load(sustained_manifest(analyses=[TOO_SHORT]))
        with self.assertRaisesRegex(ValueError, "here 120 ps"):
            self.load(sustained_manifest(analyses=[TOO_SHORT]))
        # 30 ns + 51 x 120 ps = 36.12 ns: the first line that is long enough.
        self.load(sustained_manifest(analyses=["tran 1p 36.12n 0 5p"]))
        with self.assertRaises(ValueError):
            self.load(sustained_manifest(analyses=["tran 1p 36.11n 0 5p"]))

    def test_the_padding_period_is_never_fewer_than_twenty_four_steps(self):
        for tmax in (4.166666666e-12, 2.083333333e-12, 1e-12, 3.3e-13, 1e-11, 2.5e-12):
            with self.subTest(tmax=tmax):
                self.assertGreaterEqual(oscillator._pad_period(tmax), 24 * tmax)
                self.assertLess(oscillator._pad_period(tmax), 24 * tmax * 1.01)
        self.assertEqual(oscillator.format_time(oscillator._pad_period(4.166666666e-12)), "100p")
        self.assertEqual(oscillator.format_time(oscillator._pad_period(2.083333333e-12)), "50p")
        self.assertEqual(oscillator.format_time(oscillator._pad_period(5e-12)), "120p")


def startup_manifest(**overrides) -> dict:
    base = sustained_manifest(
        startup={"t90_fraction": 0.9},
        checks={"osc_sustained": {"min": 1}},
    )
    base.update(copy.deepcopy(overrides))
    return base


STARTUP_LINES = [
    "let h_osc_t90_level = h_osc_sustained*0.9*h_osc_amp + (1 - h_osc_sustained)*600",
    "let h_osc_abs = abs(h_osc_diff)",
    "meas tran h_osc_t90 when h_osc_abs = h_osc_t90_level rise=1 td=0",
    "meas tran h_osc_dc avg h_osc_sig from=10n to=30n",
]


class StartupDeriveTests(ExperimentFixture):
    def test_one_declaration_generates_the_crossing_the_direct_component_and_the_record_field(self):
        tb = self.load(startup_manifest())
        self.assertEqual(list(tb.analyses[-4:]), STARTUP_LINES)
        self.assertEqual(tb.measure["osc_t90"], "h_osc_sustained*(h_osc_t90 + 1) - 1")
        self.assertEqual(tb.measure["osc_dc"], "h_osc_dc")
        self.assertEqual(
            tb.evidence.t90_definition,
            "time after t = 0 at which the magnitude of the differential output first rises "
            "through 0.9 x its settled amplitude (half the peak-to-peak over the measurement "
            "window); -1 s where the oscillation is not sustained",
        )
        self.assertIn("- **Start-up time**: time after t = 0", "\n".join(tb.evidence.render_lines()))

    def test_the_fraction_is_declared_and_must_lie_strictly_inside_the_unit_interval(self):
        tb = self.load(startup_manifest(startup={"t90_fraction": 0.5}))
        self.assertIn("h_osc_sustained*0.5*h_osc_amp", tb.analyses[-4])
        self.assertIn("through 0.5 x", tb.evidence.t90_definition)
        for bad in (0, 1, 1.5, -0.9, True, "0.9", None):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "strictly between 0 and 1"):
                self.load(startup_manifest(startup={"t90_fraction": bad}))

    def test_a_malformed_startup_block_is_refused_naming_the_field(self):
        with self.assertRaisesRegex(ValueError, "must be a JSON object"):
            self.load(startup_manifest(startup=True))
        with self.assertRaisesRegex(ValueError, "unknown key.*t90"):
            self.load(startup_manifest(startup={"t90": 0.9}))

    def test_it_needs_an_oscillator_block_that_records_a_missing_oscillation(self):
        manifest = startup_manifest()
        del manifest["oscillator"]
        with self.assertRaisesRegex(ValueError, "this manifest has no"):
            self.load(manifest)
        manifest = startup_manifest()
        del manifest["oscillator"]["sustained"]
        with self.assertRaisesRegex(ValueError, "to declare 'sustained'"):
            self.load(manifest)

    def test_the_transient_must_start_at_zero(self):
        with self.assertRaisesRegex(ValueError, "must simulate from tstart = 0"):
            self.load(startup_manifest(analyses=["tran 1p 60n 10n 1p"]))

    def test_the_manifest_may_not_restate_or_redefine_what_the_block_generates(self):
        with self.assertRaisesRegex(ValueError, "restates the start-up field"):
            self.load(startup_manifest(evidence={"t90_definition": "x"}))
        with self.assertRaisesRegex(ValueError, "redefines the start-up measurement"):
            self.load(startup_manifest(measure={"osc_t90": "0"}))


def ngspice_present() -> bool:
    from harness.runner import NgspiceMissing, ngspice_version

    try:
        ngspice_version()
    except NgspiceMissing:
        return False
    return True


@unittest.skipUnless(ngspice_present(), "ngspice is required")
class SustainedIdealSourceTests(unittest.TestCase):
    """The padded crossings on three ideal sources, through the composed
    deck: a sine that is sustained, one below the amplitude floor, and a
    constant. No PDK is needed: the sources are behavioral and the stand-in
    library is empty."""

    FREQ = 1e9

    def measure(self, amplitude: float, *, signal: str | None = None,
                require_late_cycle: bool = False, step_ps: float = 10,
                cycles: int = 20, start_ns: int = 5, stop_ns: int = 30) -> dict[str, float]:
        """Run a differential sine or a supplied behavioral voltage expression."""
        import json
        from unittest import mock

        import harness.testbench as testbench_mod
        from harness import cli

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tb_dir = root / "sim" / "ideal" / "testbench"
            tb_dir.mkdir(parents=True)
            if signal is None:
                signal = f"{amplitude}*sin({math.tau}*{self.FREQ}*time)"
            (tb_dir / "x.spice").write_text(
                "vdd vdd 0 dc 'vdd_val'\n"
                f"Bp p 0 V = {{1.5 + ({signal})}}\nBn n 0 V = {{1.5}}\nRp p 0 1G\nRn n 0 1G\n"
            )
            (tb_dir / "tb.json").write_text(json.dumps({
                "netlist": "x.spice",
                "analyses": [f"tran {step_ps}p {stop_ns + 6}n 0 {step_ps}p"],
                "oscillator": {
                    "t_start": f"{start_ns}n", "t_stop": f"{stop_ns}n", "cycles": cycles,
                    "outputs": {"osc": ["p", "n"]},
                    "sustained": {"min_amplitude": "1m", "require_late_cycle": require_late_cycle},
                },
                "startup": {"t90_fraction": 0.9},
                "checks": {"osc_sustained": {"min": 1}},
            }))
            with mock.patch.object(testbench_mod, "REPO_ROOT", root):
                tb = cli.load(tb_dir)
            point = corners.build_grid(corners.resolve_corners(["tt"]), [25.0], [3.3])[0]
            # The stand-in library defines the two sections the corner selects,
            # as empty sections: nothing in this deck needs a model.
            pdk = fake_pdk(root / "pdk")
            pdk.model_lib.write_text(
                ".lib typical\n.endl typical\n.lib res_typical\n.endl res_typical\n"
            )
            result = runner.run_point(tb, pdk, point, root / "work", num_threads=1)
        self.assertEqual(result.status, "ok", result.message)
        return result.measurements

    def test_an_oscillating_source_is_sustained_with_its_frequency_and_time_to_90_percent(self):
        m = self.measure(0.5)
        self.assertEqual(m["osc_sustained"], 1.0)
        self.assertAlmostEqual(m["osc_freq"], self.FREQ, delta=1e4)
        self.assertAlmostEqual(m["osc_vdiff_amp"], 0.5, delta=2e-3)
        # 0.5 x |sin| first reaches 0.9 x 0.5 at asin(0.9) / (2 pi f).
        self.assertAlmostEqual(m["osc_t90"], math.asin(0.9) / (2 * math.pi * self.FREQ), delta=2e-12)
        # A sine averaged with the trapezoid rule over 2500 stored points.
        self.assertLess(abs(m["osc_dc"]), 1e-5)
        self.assertAlmostEqual(m["osc_t_first"], 6e-9, delta=2e-12)  # 1 GHz: crossings on the ns
        self.assertAlmostEqual(m["osc_t_last"], 26e-9, delta=2e-12)

    def test_late_amplitude_and_crossings_are_both_required(self):
        # Both bursts complete 20 periods before 20 ns. The first keeps
        # crossing at 50 µV. The second has ample late swing but crosses once.
        carrier = f"sin({math.tau}*2e9*time)"
        for late_signal, above_floor in ((f"50u*{carrier}", False), ("(time-27n)/10n", True)):
            with self.subTest(late_signal=late_signal):
                burst = f"time < 20n ? 0.5*{carrier} : {late_signal}"
                legacy = self.measure(0.5, signal=burst)
                qualified = self.measure(0.5, signal=burst, require_late_cycle=True)
                self.assertEqual(legacy["osc_sustained"], 1)
                self.assertEqual(qualified["osc_vdiff_amp"] >= 1e-3, above_floor)
                self.assertEqual(qualified["osc_sustained"], 0)
                for name in ("osc_freq", "osc_t_first", "osc_t_last", "osc_t90"):
                    self.assertEqual(qualified[name], -1)

        steady = self.measure(0.5, require_late_cycle=True)
        self.assertEqual(steady["osc_sustained"], 1)
        self.assertAlmostEqual(steady["osc_freq"], self.FREQ, delta=1e4)
        self.assertAlmostEqual(steady["osc_vdiff_amp"], 0.5, delta=2e-3)

    def test_an_unsettled_rate_envelope_or_terminal_edge_is_unresolved(self):
        def switched(before, after, at_ns):
            phase = f"{math.tau}*(time - {at_ns}e-9)"
            return (f"(time < {at_ns}n ? 0.5*sin({phase}*{before}) : "
                    f"0.5*sin({phase}*{after}))")

        cases = {
            # The mean of the run (3.33 GHz) is far from the terminal 2 GHz.
            "rate change": switched("4e9", "2e9", 46.875),
            # The last edge is on time for the mean period, late for the terminal one.
            "missed edge": f"(time < 47.6875n ? {switched('2e9', '4e9', 47.375)} : 0.5)",
            # Every cycle clears the floor while the envelope falls.
            "decay": f"0.5*exp(-time/55n)*sin({math.tau}*1.37e9*time)",
        }
        for step_ps in (2.403846153, 1.2019230765):
            for name, signal in cases.items():
                with self.subTest(step_ps=step_ps, case=name):
                    m = self.measure(0.5, signal=signal, require_late_cycle=True, step_ps=step_ps,
                                     cycles=10, start_ns=20, stop_ns=48)
                    self.assertGreater(m["osc_vdiff_amp"], 1e-3)
                    self.assertEqual(m["osc_sustained"], 0)
                    self.assertEqual(m["osc_freq"], -1)

    def test_late_qualification_requires_real_polarity_reversals_in_both_counts(self):
        carrier = f"sin({math.tau}*2.6e9*time)"
        ripple = f"-1e-9 + 0.5e-9*{carrier}"
        late_carrier = f"sin({math.tau}*2.6e9*(time-46n))"
        cases = (
            ("rectified output", f"time < 40n ? {ripple} : max(0, 0.4*{carrier})", False),
            ("too few real crossings", f"time < 46n ? {ripple} : 0.4*{late_carrier}", False),
            ("only early reversals", f"time < 40n ? 0.4*{carrier} : max(0, 0.4*{carrier})", False),
            ("bipolar control", f"0.4*{carrier}", True),
            ("bipolar across exact zeros", f"abs({carrier}) < 0.1 ? 0 : 0.4*{carrier}", True),
        )
        for step_ps in (2.403846153, 1.2019230765):
            for name, signal, sustained in cases:
                with self.subTest(step_ps=step_ps, case=name):
                    m = self.measure(0.4, signal=signal, require_late_cycle=True, step_ps=step_ps,
                                     cycles=10, start_ns=20, stop_ns=48)
                    self.assertGreater(m["osc_vdiff_amp"], 0.19)
                    self.assertEqual(m["osc_sustained"], int(sustained))
                    if sustained:
                        self.assertAlmostEqual(m["osc_freq"], 2.6e9, delta=129e3)
                    else:
                        for key in ("osc_freq", "osc_t_first", "osc_t_last", "osc_t90"):
                            self.assertEqual(m[key], -1)

    def test_the_tuning_window_rejects_40_mhz_and_counts_75_mhz_at_both_steps(self):
        for step_ps in (3.125, 1.5625):
            for frequency in (40e6, 75e6):
                with self.subTest(step_ps=step_ps, frequency=frequency):
                    signal = f"0.4*sin({math.tau}*({frequency}*time + 0.6))"
                    m = self.measure(0.4, signal=signal, require_late_cycle=True, step_ps=step_ps,
                                     cycles=5, start_ns=20, stop_ns=188)
                    if frequency == 40e6:
                        self.assertEqual(m["osc_sustained"], 0)
                        self.assertEqual(m["osc_freq"], -1)
                    else:
                        self.assertEqual(m["osc_sustained"], 1)
                        self.assertAlmostEqual(m["osc_freq"], frequency, delta=129e3)

    def test_a_burst_in_the_final_quarter_must_sustain_to_the_end(self):
        carrier = f"sin({math.tau}*2e9*time)"
        for step_ps in (10, 5):
            for tail_amplitude in ("0", "50u"):
                with self.subTest(step_ps=step_ps, tail_amplitude=tail_amplitude):
                    burst = f"(time < 25n ? 0.5 : {tail_amplitude})*{carrier}"
                    m = self.measure(0.5, signal=burst, require_late_cycle=True, step_ps=step_ps)
                    self.assertGreater(m["osc_vdiff_amp"], 0.49)
                    self.assertEqual(m["osc_sustained"], 0)
                    for name in ("osc_freq", "osc_t_first", "osc_t_last", "osc_t90"):
                        self.assertEqual(m[name], -1)

    def test_a_single_above_floor_swing_at_the_end_is_not_enough(self):
        # Only the final complete period clears the floor. The previous
        # period has the same frequency but a sub-millivolt swing.
        signal = f"(time < 28.5n ? 50u : 0.5)*sin({math.tau}*1e9*(time-0.5n))"
        m = self.measure(0.5, signal=signal, require_late_cycle=True)
        self.assertGreater(m["osc_vdiff_amp"], 0.49)
        self.assertEqual(m["osc_sustained"], 0)
        self.assertEqual(m["osc_freq"], -1)

    def test_frequency_uses_the_late_cycles_after_the_oscillator_changes_rate(self):
        signal = f"0.5*sin({math.tau}*(time < 20n ? 3e9*time : 60 + 1e9*(time-20n)))"
        for step_ps in (10, 5):
            with self.subTest(step_ps=step_ps):
                m = self.measure(0.5, signal=signal, require_late_cycle=True, step_ps=step_ps)
                self.assertEqual(m["osc_sustained"], 1)
                self.assertAlmostEqual(m["osc_freq"], 1e9, delta=129e3)
                self.assertGreaterEqual(m["osc_t_first"], 23.75e-9)
                self.assertGreaterEqual(m["osc_t_last"], 29e-9 - 1e-12)
                self.assertLessEqual(m["osc_t_last"], 30e-9 + 1e-15)

    def test_sub_floor_cycles_do_not_enter_the_frequency_or_its_timestamps(self):
        signal = (
            f"time < 38.25n ? 50u*sin({math.tau}*4e9*(time-38.25n)) : "
            f"0.5*sin({math.tau}*1.25e9*(time-38.25n))"
        )
        for step_ps in (3.125, 1.5625):
            with self.subTest(step_ps=step_ps):
                m = self.measure(0.5, signal=signal, require_late_cycle=True,
                                 start_ns=20, stop_ns=40, cycles=10, step_ps=step_ps)
                self.assertEqual(m["osc_sustained"], 1)
                # The first crossing straddles the abrupt amplitude change.
                # Its interpolation is bounded by the sample interval.
                self.assertAlmostEqual(m["osc_freq"], 1.25e9, delta=2.5e6)
                self.assertAlmostEqual(m["osc_t_first"], 38.25e-9, delta=step_ps * 1e-12)
                self.assertAlmostEqual(m["osc_t_last"], 39.85e-9, delta=1e-12)
                self.assertAlmostEqual(m["osc_freq"] * (m["osc_t_last"] - m["osc_t_first"]),
                                       2, delta=1e-5)

                extended = self.measure(0.5, signal=signal, require_late_cycle=True,
                                        start_ns=20, stop_ns=48, cycles=10, step_ps=step_ps)
                self.assertEqual(extended["osc_sustained"], 1)
                self.assertAlmostEqual(extended["osc_freq"], 1.25e9, delta=64e3)

    def test_cycles_before_a_sub_floor_gap_are_not_part_of_the_final_run(self):
        signal = f"(time < 25.5n || time >= 27.5n ? 0.5 : 50u)*sin({math.tau}*1e9*(time-0.5n))"
        m = self.measure(0.5, signal=signal, require_late_cycle=True, step_ps=3.125)
        self.assertEqual(m["osc_sustained"], 1)
        self.assertAlmostEqual(m["osc_freq"], 1e9, delta=2e6)
        self.assertAlmostEqual(m["osc_t_first"], 27.5e-9, delta=3.125e-12)
        self.assertAlmostEqual(m["osc_t_last"], 29.5e-9, delta=1e-12)

    def test_a_dc_recovery_after_a_burst_cannot_supply_the_last_crossing(self):
        # The EE and Judge traces both leave a full swing between the last
        # two crossings. The second crossing is a slow return through zero.
        for start, stop, cycles, rate, cutoff, recovery, zero, step in (
            (5, 30, 20, 2e9, 24.76, 25, 29.5, 10),
            (20, 40, 10, 4e9, 38.66, 38.75, 39.9, 3.125),
        ):
            carrier = f"0.5*sin({math.tau}*{rate}*time)"
            initial = 0.5 * math.sin(math.tau * rate * cutoff * 1e-9)
            final = (recovery - zero) * 1e-5  # 10 µV/ns
            signal = (
                f"time < {cutoff}n ? {carrier} : time < {recovery}n ? "
                f"({initial}) + ({final - initial})*(time-{cutoff}n)/{recovery - cutoff}n : "
                f"1e4*(time-{zero}n)"
            )
            for step_ps in (step, step / 2):
                with self.subTest(rate=rate, step_ps=step_ps):
                    m = self.measure(0.5, signal=signal, require_late_cycle=True,
                                     start_ns=start, stop_ns=stop, cycles=cycles, step_ps=step_ps)
                    self.assertGreater(m["osc_vdiff_amp"], 0.49)
                    self.assertEqual(m["osc_sustained"], 0, m)
                    for name in ("osc_freq", "osc_t_first", "osc_t_last", "osc_t90"):
                        self.assertEqual(m[name], -1)

    def test_a_steady_slow_source_needs_a_longer_window_for_two_complete_periods(self):
        signal = f"0.5*sin({math.tau}*250e6*time)"
        for step_ps in (10, 5):
            with self.subTest(step_ps=step_ps):
                short = self.measure(0.5, signal=signal, require_late_cycle=True, cycles=5,
                                     step_ps=step_ps)
                self.assertEqual(short["osc_sustained"], 0)
                self.assertEqual(short["osc_freq"], -1)
                m = self.measure(0.5, signal=signal, require_late_cycle=True, cycles=5,
                                 step_ps=step_ps, stop_ns=45)
                self.assertEqual(m["osc_sustained"], 1)
                self.assertAlmostEqual(m["osc_freq"], 250e6, delta=129e3)
                self.assertAlmostEqual(m["osc_t_first"], 36e-9, delta=1e-12)
                self.assertAlmostEqual(m["osc_t_last"], 44e-9, delta=1e-12)

    def test_the_late_frequency_averages_up_to_the_configured_count_near_the_bound(self):
        frequency = 2.5794140625e9
        signal = f"0.5*sin({math.tau}*{frequency}*time)"
        readings = []
        for step_ps in (2.4, 1.2):
            with self.subTest(step_ps=step_ps):
                m = self.measure(0.5, signal=signal, require_late_cycle=True,
                                 cycles=10, step_ps=step_ps)
                readings.append(m["osc_freq"])
                self.assertEqual(m["osc_sustained"], 1)
                self.assertAlmostEqual(m["osc_freq"], frequency, delta=129e3)
                self.assertAlmostEqual(m["osc_t_last"] - m["osc_t_first"],
                                       10 / frequency, delta=1e-13)
        self.assertAlmostEqual(*readings, delta=129e3)

    def test_the_top_frequency_window_measures_half_a_ghz_with_an_incomplete_first_cycle(self):
        signal = f"0.5*sin({math.tau}*(0.5e9*time + 0.6))"
        for step_ps in (3.125, 1.5625):
            with self.subTest(step_ps=step_ps):
                m = self.measure(0.5, signal=signal, require_late_cycle=True,
                                 start_ns=20, stop_ns=48, cycles=10, step_ps=step_ps)
                self.assertEqual(m["osc_sustained"], 1)
                self.assertAlmostEqual(m["osc_freq"], 0.5e9, delta=64e3)
                self.assertAlmostEqual(m["osc_t_first"], 42.8e-9, delta=1e-12)
                self.assertAlmostEqual(m["osc_t_last"], 46.8e-9, delta=1e-12)

    def test_an_oscillation_below_the_amplitude_floor_is_not_sustained(self):
        m = self.measure(100e-6)
        self.assertEqual(m["osc_sustained"], 0.0)
        self.assertEqual(m["osc_freq"], -1.0)
        self.assertEqual(m["osc_t_first"], -1.0)
        self.assertEqual(m["osc_t_last"], -1.0)
        self.assertEqual(m["osc_t90"], -1.0)
        self.assertAlmostEqual(m["osc_vdiff_amp"], 100e-6, delta=2e-6)

    def test_a_constant_is_recorded_as_not_sustained_and_never_acquires_a_frequency(self):
        m = self.measure(0.0)
        self.assertEqual(m["osc_sustained"], 0.0)
        self.assertEqual(m["osc_freq"], -1.0)
        self.assertEqual(m["osc_t_first"], -1.0)
        self.assertEqual(m["osc_t_last"], -1.0)
        self.assertEqual(m["osc_t90"], -1.0)
        self.assertEqual(m["osc_vdiff_amp"], 0.0)
        self.assertEqual(m["osc_dc"], 0.0)


if __name__ == "__main__":
    unittest.main()
