#!/usr/bin/env python3
"""Unit tests for the oscillator bench: the averaged zero-crossing frequency
and sustained differential amplitude generated from one ``oscillator``
declaration. No PDK and no ngspice required; the measurement itself is
exercised on a known-frequency source by ``test_cli.py``'s integration tests
and recorded by ``sim/reference-oscillator``.

    python3 -m unittest sim/tests/test_oscillator.py -v
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import math
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import ExperimentFixture, fake_pdk  # noqa: E402
from harness import corners, evidence, oscillator, runner, testbench  # noqa: E402


def toolchain_ready() -> bool:
    """ngspice on PATH, the PDK resolvable, and ``sim/toolchain.json`` met."""
    from harness import toolchain as toolchain_mod
    from harness.pdk import PdkConfigError, PdkNotFound, find_pdk
    from harness.runner import NgspiceMissing, ngspice_version

    try:
        ngspice = ngspice_version()
        pdk = find_pdk(SIM_DIR)
    except (NgspiceMissing, PdkNotFound, PdkConfigError):
        return False
    return not toolchain_mod.check(
        pdk.version, ngspice, sys.version.split()[0], toolchain_mod.load_pins(SIM_DIR)
    )


def oscillator_manifest(**overrides) -> dict:
    base = {
        "netlist": "x.spice",
        "analyses": ["tran 1p 40n 0 1p"],
        "oscillator": {
            "t_start": "10n",
            "t_stop": "30n",
            "cycles": 50,
            "outputs": {"osc": ["out_p", "out_n"]},
        },
        "checks": {"osc_freq": {"min": 0}},
    }
    base.update(copy.deepcopy(overrides))
    return base


MEASUREMENT_LINES = [
    "let h_osc_diff = v(out_p) - v(out_n)",
    "meas tran h_osc_span trig h_osc_diff val=0 rise=1 td=10n "
    "targ h_osc_diff val=0 rise=51 td=10n",
    "meas tran h_osc_first when h_osc_diff=0 rise=1 td=10n",
    "meas tran h_osc_last when h_osc_diff=0 rise=51 td=10n",
    "meas tran h_osc_vhi max h_osc_diff from=10n to=30n",
    "meas tran h_osc_vlo min h_osc_diff from=10n to=30n",
]

MEASUREMENTS = {
    "osc_freq": "50/h_osc_span",
    "osc_vdiff_amp": "(h_osc_vhi - h_osc_vlo)/2",
    "osc_t_first": "h_osc_first",
    "osc_t_last": "h_osc_last",
}


class DeriveTests(ExperimentFixture):
    def test_one_declaration_generates_the_deck_lines_and_the_measurements(self):
        tb = self.load(oscillator_manifest())
        self.assertEqual(tb.analyses, ("tran 1p 40n 0 1p", *MEASUREMENT_LINES))
        self.assertEqual(tb.measure, MEASUREMENTS)

    def test_the_record_states_window_cycles_and_time_step(self):
        tb = self.load(oscillator_manifest())
        ev = tb.evidence
        self.assertIsInstance(ev, evidence.OscillatorExtensions)
        self.assertEqual(ev.averaged_cycles, 50)
        self.assertEqual(ev.measurement_window, "10 ns to 30 ns after t = 0")
        self.assertEqual(ev.max_timestep, "1 ps (tran tmax)")
        self.assertEqual(ev.differential_outputs, "osc: v(out_p) - v(out_n)")
        lines = ev.render_lines()
        for expected in (
            "**Measurement window**: 10 ns to 30 ns after t = 0",
            "**Averaged cycles**: 50 rising zero-crossing periods",
            "**Maximum time step**: 1 ps (tran tmax)",
            "**Differential outputs**: osc: v(out_p) - v(out_n)",
        ):
            self.assertTrue(any(expected in line for line in lines), expected)

    def test_time_step_and_window_come_out_in_engineering_units(self):
        tb = self.load(
            oscillator_manifest(
                analyses=["tran 4.847728886p 200n 0 4.847728886p"],
                oscillator={"t_start": "2.5e-8", "t_stop": "1e-7", "cycles": 5,
                            "outputs": {"osc": ["p", "n"]}},
            )
        )
        self.assertEqual(tb.evidence.max_timestep, "4.847728886 ps (tran tmax)")
        self.assertEqual(tb.evidence.measurement_window, "25 ns to 100 ns after t = 0")
        self.assertEqual(tb.analyses[1], "let h_osc_diff = v(p) - v(n)")
        self.assertEqual(
            tb.analyses[2],
            "meas tran h_osc_span trig h_osc_diff val=0 rise=1 td=25n "
            "targ h_osc_diff val=0 rise=6 td=25n",
        )
        self.assertEqual(tb.measure["osc_freq"], "5/h_osc_span")

    def test_measure_may_be_absent_empty_or_add_its_own(self):
        for extra in ({}, {"measure": {}}, {"measure": {"i_supply": "i(vdd)"}}):
            with self.subTest(measure=extra):
                tb = self.load(oscillator_manifest(**extra))
                self.assertEqual(set(MEASUREMENTS) | set(extra.get("measure", {})), set(tb.measure))

    def test_redefining_a_generated_measurement_is_refused(self):
        with self.assertRaisesRegex(ValueError, "redefines the oscillator measurement.*osc_freq"):
            self.load(oscillator_manifest(measure={"osc_freq": "1"}))

    def test_restating_a_generated_evidence_field_is_refused(self):
        """A record states the window its deck measured, not one written by hand."""
        with self.assertRaisesRegex(ValueError, "restates the oscillator field.*max_timestep"):
            self.load(oscillator_manifest(evidence={"max_timestep": "1 ps"}))

    def test_the_manifests_own_evidence_block_is_kept(self):
        tb = self.load(oscillator_manifest(evidence={"record_kind": "characterization",
                                                     "data_provenance": "simulated",
                                                     "notes": ["a note"]}))
        self.assertTrue(tb.evidence.is_characterization)
        self.assertEqual(tb.evidence.notes, ["a note"])
        self.assertEqual(tb.evidence.max_timestep, "1 ps (tran tmax)")

    def test_two_outputs_are_measured_independently(self):
        outputs = {"osc": ["out_p", "out_n"], "quad": ["q_p", "q_n"]}
        tb = self.load(oscillator_manifest(oscillator={
            "t_start": "1n", "t_stop": "9n", "cycles": 3, "outputs": outputs}))
        self.assertEqual(len(tb.analyses), 1 + 2 * len(MEASUREMENT_LINES))
        suffixes = ("freq", "vdiff_amp", "t_first", "t_last")
        self.assertEqual(set(tb.measure), {f"{o}_{m}" for o in outputs for m in suffixes})
        self.assertEqual(tb.evidence.differential_outputs,
                         "osc: v(out_p) - v(out_n); quad: v(q_p) - v(q_n)")
        self.assertEqual(tb.measure["quad_freq"], "3/h_quad_span")

    def test_generated_lines_are_emitted_into_the_composed_deck(self):
        tb = self.load(oscillator_manifest())
        deck = runner.compose_deck(
            tb, fake_pdk(self.root / "pdk"), corners.PvtPoint(corners.CORNERS["ss_res_max"], 25.0, 3.3)
        )
        control = deck.split(".control", 1)[1]
        self.assertLess(control.index("tran 1p 40n 0 1p"), control.index("let h_osc_diff"))
        self.assertLess(control.index("meas tran h_osc_vlo"), control.index("let m_osc_freq"))
        self.assertIn("let m_osc_vdiff_amp = (h_osc_vhi - h_osc_vlo)/2", control)
        self.assertIn("meas tran h_osc_span trig h_osc_diff val=0 rise=1 td=10n", control)
        self.assertNotIn("$&", deck)

    def test_refusals_name_the_manifest_and_the_field(self):
        osc = oscillator_manifest()["oscillator"]
        cases = {
            "no tran": ({"analyses": ["op"]}, "exactly one 'tran'"),
            "two trans": ({"analyses": ["tran 1p 10n 0 1p", "tran 1p 20n 0 1p"]}, "exactly one 'tran'"),
            "two-operand tran": ({"analyses": ["tran 1p 40n"]}, "four-operand"),
            "three-operand tran": ({"analyses": ["tran 1p 40n 0"]}, "four-operand"),
            "window past the span": ({"oscillator": dict(osc, t_stop="50n")}, "outside the simulated span"),
            "window start past the span": ({"oscillator": dict(osc, t_start="41n", t_stop="50n")},
                                            "outside the simulated span"),
            "empty window": ({"oscillator": dict(osc, t_start="30n")}, "0 <= t_start < t_stop"),
            "negative window": ({"oscillator": dict(osc, t_start="-1n")}, "0 <= t_start < t_stop"),
            "zero cycles": ({"oscillator": dict(osc, cycles=0)}, "at least 1"),
            "fractional cycles": ({"oscillator": dict(osc, cycles=2.5)}, "at least 1"),
            "boolean cycles": ({"oscillator": dict(osc, cycles=True)}, "at least 1"),
            "missing t_start": ({"oscillator": {k: v for k, v in osc.items() if k != "t_start"}},
                                "'oscillator.t_start' is required"),
            "missing t_stop": ({"oscillator": {k: v for k, v in osc.items() if k != "t_stop"}},
                               "'oscillator.t_stop' is required"),
            "malformed time": ({"oscillator": dict(osc, t_stop="30 ns")}, "ngspice time"),
            "no outputs": ({"oscillator": dict(osc, outputs={})}, "non-empty JSON object"),
            "one node": ({"oscillator": dict(osc, outputs={"osc": "out_p"})}, "[positive node, negative node]"),
            "three nodes": ({"oscillator": dict(osc, outputs={"osc": ["a", "b", "c"]})},
                            "[positive node, negative node]"),
            "bad node": ({"oscillator": dict(osc, outputs={"osc": ["a", "1p"]})}, "node names"),
            "upper-case output": ({"oscillator": dict(osc, outputs={"Osc": ["a", "b"]})}, "lower-case"),
            "unknown key": ({"oscillator": dict(osc, settle="1n")}, "unknown key"),
            "not an object": ({"oscillator": []}, "JSON object"),
        }
        for label, (override, message) in cases.items():
            with self.subTest(case=label), self.assertRaisesRegex(ValueError, message) as caught:
                self.load(oscillator_manifest(**override))
            self.assertIn("tb.json", str(caught.exception))

    def test_the_oscillator_key_needs_the_block_loader(self):
        self.write("x.spice", "XDUT a b dut\n")
        self.write_manifest(oscillator_manifest())
        with self.assertRaisesRegex(ValueError, "unknown top-level manifest field.*'oscillator'"):
            testbench.load(self.tb_dir)
        # The key alone adds nothing: a hook that derives no measurement
        # leaves the manifest without the 'measure' the core requires.
        with self.assertRaisesRegex(ValueError, "missing required key 'measure'"):
            testbench.load(self.tb_dir, extra_keys=("oscillator",), derive=lambda m, p: None)

    def test_a_bench_without_the_block_is_unaffected(self):
        tb = self.load({"netlist": "x.spice", "measure": {"vout": "v(a)"},
                        "checks": {"vout": {"min": 0}}})
        self.assertEqual(tb.analyses, ("op",))
        self.assertEqual(tb.measure, {"vout": "v(a)"})
        self.assertFalse(tb.evidence.has_oscillator())
        self.assertEqual(tb.evidence.render_lines(), [])


class WindowMeasurementTests(ExperimentFixture):
    """The ``window`` map: further ``meas`` commands over the block's window."""

    def test_each_entry_becomes_one_meas_over_the_blocks_window_and_a_measurement(self):
        window = {"tail_current_1": "avg @m.xvco.x1.xm5.m0[id]", "rail_min": "min v(xvco.x1.net1)"}
        tb = self.load(oscillator_manifest(
            analyses=["tran 1p 80n 0 1p"],
            oscillator={"t_start": "2.5e-8", "t_stop": "60n", "cycles": 50,
                        "outputs": {"osc": ["p", "n"]}, "window": window}))
        self.assertEqual(tb.analyses[-2:], (
            "meas tran h_win_tail_current_1 avg @m.xvco.x1.xm5.m0[id] from=25n to=60n",
            "meas tran h_win_rail_min min v(xvco.x1.net1) from=25n to=60n",
        ))
        self.assertEqual(tb.measure["tail_current_1"], "h_win_tail_current_1")
        self.assertEqual(tb.measure["rail_min"], "h_win_rail_min")
        self.assertEqual(set(MEASUREMENTS) | set(window), set(tb.measure))
        self.assertEqual(tb.evidence.measurement_window, "25 ns to 60 ns after t = 0")

    def test_no_map_or_an_empty_map_adds_nothing(self):
        for window in (None, {}):
            with self.subTest(window=window):
                osc = oscillator_manifest()["oscillator"]
                tb = self.load(oscillator_manifest(
                    oscillator=dict(osc, window=window) if window is not None else osc))
                self.assertEqual(tb.analyses, ("tran 1p 40n 0 1p", *MEASUREMENT_LINES))
                self.assertEqual(tb.measure, MEASUREMENTS)

    def test_refusals_name_the_manifest_and_the_entry(self):
        osc = oscillator_manifest()["oscillator"]
        cases = {
            "not an object": ("avg v(x)", "must be a JSON object"),
            "blank operation": ({"i": "  "}, "such as"),
            "no operation": ({"i": ""}, "such as"),
            "multi-line operation": ({"i": "avg v(x)\nquit"}, "such as"),
            "operation not a string": ({"i": 5}, "such as"),
            "name not lower case": ({"I": "avg v(x)"}, "lower-case"),
            "name not an identifier": ({"tail-current": "avg v(x)"}, "lower-case"),
            "its own window": ({"i": "avg v(x) from=10n to=20n"},
                               "must not carry the keyword\\(s\\) from=10n, to=20n"),
            "its own delay": ({"i": "avg v(x) td=10n"}, "must not carry the keyword\\(s\\) td=10n"),
            "a crossing": ({"i": "trig v(x) val=1 rise=2"},
                           "must not carry the keyword\\(s\\) trig, rise=2"),
            "an output's measurement": ({"osc_freq": "avg v(x)"}, "names the measurement\\(s\\) osc_freq"),
        }
        for label, (window, message) in cases.items():
            with self.subTest(case=label), self.assertRaisesRegex(ValueError, message) as caught:
                self.load(oscillator_manifest(oscillator=dict(osc, window=window)))
            self.assertIn("tb.json", str(caught.exception))

    def test_a_node_whose_name_ends_in_a_keyword_is_not_one(self):
        tb = self.load(oscillator_manifest(oscillator=dict(
            oscillator_manifest()["oscillator"], window={"i": "avg v(xvco.to)"})))
        self.assertIn("meas tran h_win_i avg v(xvco.to) from=10n to=30n", tb.analyses)


class TimestepScaleTests(ExperimentFixture):
    """``--tmax-scale``: the same bench with its maximum step scaled, for the
    time-step check. The scale is applied before anything is derived, so
    every line and field of the run states the step actually taken."""

    def load_scaled(self, scale, **overrides):
        self.write("x.spice", "XDUT a b dut\n")
        for entry in overrides.get("dut", []):
            self.write_dut(entry)
        self.write_manifest(oscillator_manifest(**overrides))
        from harness import cli
        return cli.load(self.tb_dir, tmax_scale=scale)

    def test_half_the_step_is_written_into_the_tran_line_and_every_derived_field(self):
        tb = self.load_scaled(0.5)
        self.assertEqual(tb.analyses[0], "tran 1p 40n 0 500f")  # the compact spelling, as ever
        self.assertEqual(tb.evidence.max_timestep, "500 fs (tran tmax)")
        self.assertEqual(tb.analyses[1:], tuple(MEASUREMENT_LINES))  # the window is untouched
        self.assertEqual(tb.measure, MEASUREMENTS)
        (note,) = tb.evidence.notes
        self.assertEqual(
            note,
            "maximum time step scaled by 0.5 (--tmax-scale, the time-step check): the "
            "manifest's 'tran' line states 1 ps, this run's decks used 500 fs",
        )

    def test_the_scaled_tran_line_keeps_uic_and_the_other_operands(self):
        tb = self.load_scaled(0.25, analyses=["tran 4.166666667p 80n 5n 4.166666667p uic"])
        self.assertEqual(tb.analyses[0], "tran 4.166666667p 80n 5n 1.041666667p uic")
        self.assertEqual(tb.evidence.max_timestep, "1.041666667 ps (tran tmax)")
        self.assertIn("states 4.166666667 ps, this run's decks used 1.041666667 ps",
                      tb.evidence.notes[0])

    def test_the_manifests_own_notes_are_kept_before_the_scale_note(self):
        tb = self.load_scaled(0.5, evidence={"record_kind": "characterization",
                                             "data_provenance": "simulated", "notes": ["a note"]})
        self.assertEqual(tb.evidence.notes, ["a note", tb.evidence.notes[1]])
        self.assertIn("scaled by 0.5", tb.evidence.notes[1])

    def test_a_string_note_stays_a_list(self):
        tb = self.load_scaled(0.5, evidence={"notes": "one note"})
        self.assertEqual(tb.evidence.notes[0], "one note")

    def test_the_file_on_disk_still_states_the_unscaled_step(self):
        """The hash and the frozen copy are of the manifest as written; the
        note is what tells a reader which step that was."""
        tb = self.load_scaled(0.5)
        self.assertNotIn("500f", (self.tb_dir / "tb.json").read_text())
        self.assertIn('"tran 1p 40n 0 1p"', (self.tb_dir / "tb.json").read_text())

    def test_refusals(self):
        self.write("x.spice", "XDUT a b dut\n")
        from harness import cli
        for scale in (0, -1, 1, float("inf"), float("nan"), True, "0.5"):
            with self.subTest(scale=scale), self.assertRaisesRegex(
                ValueError, "time-step scale must be a positive number other than 1"
            ):
                self.write_manifest(oscillator_manifest())
                cli.load(self.tb_dir, tmax_scale=scale)
        self.write_manifest({"netlist": "x.spice", "analyses": ["op"], "measure": {"v": "v(a)"},
                             "checks": {"v": {"min": 0}}})
        with self.assertRaisesRegex(ValueError, "needs an oscillator bench"):
            cli.load(self.tb_dir, tmax_scale=0.5)

    def test_without_a_scale_nothing_changes(self):
        self.write("x.spice", "XDUT a b dut\n")
        self.write_manifest(oscillator_manifest())
        from harness import cli
        tb = cli.load(self.tb_dir)
        self.assertEqual(tb.analyses[0], "tran 1p 40n 0 1p")
        self.assertEqual(tb.evidence.notes, [])


class TimeTests(unittest.TestCase):
    def test_parse_accepts_ngspice_spellings(self):
        path = Path("tb.json")
        for text, seconds in (
            ("10n", 1e-8), ("1.5ps", 1.5e-12), ("2.578125g", 2578125000.0), ("1e-9", 1e-9),
            ("0", 0.0), ("10N", 1e-8), ("1meg", 1e6), ("40n", 4e-8), ("-5n", -5e-9),
        ):
            with self.subTest(text=text):
                self.assertEqual(oscillator.parse_time(text, "f", path), seconds)

    def test_parse_refuses_what_ngspice_would_garble(self):
        path = Path("tb.json")
        for text in ("3e", "abc", "", "10 m", "mil", "1,5n", True, None, 10):
            with self.subTest(text=text), self.assertRaises(oscillator.OscillatorManifestError):
                oscillator.parse_time(text, "f", path)

    def test_parse_tran_refuses_non_positive_steps_and_inverted_window(self):
        for line in ("tran 1p 40n 0 0", "tran 1p 40n 0 -1p", "tran 0 40n 0 1p",
                     "tran -1p 40n 0 1p", "tran 1p 40n -1n 1p", "tran 1p 0 0 1p",
                     "tran 1p 10n 20n 1p"):
            with self.subTest(line=line), self.assertRaises(oscillator.OscillatorManifestError):
                oscillator.parse_tran(line, Path("tb.json"))

    def test_parse_tran_accepts_a_valid_line(self):
        tran = oscillator.parse_tran("tran 1p 40n 0 1p uic", Path("tb.json"))
        self.assertEqual((tran.tstep, tran.tstop, tran.tstart, tran.tmax), (1e-12, 4e-8, 0.0, 1e-12))

    def test_format_is_compact_and_round_trips(self):
        self.assertEqual(oscillator.format_time(1e-8), "10n")
        self.assertEqual(oscillator.format_time(4.847728886e-12), "4.847728886p")
        self.assertEqual(oscillator.format_time(0), "0")
        self.assertEqual(oscillator.format_time(2.5e-7), "250n")
        self.assertEqual(oscillator.format_time(40.0), "40")
        for text in ("10n", "4.847728886p", "1.5ps", "2.578125g", "19.39n"):
            formatted = oscillator.format_time(oscillator.parse_time(text, "f", Path("x")))
            self.assertAlmostEqual(
                oscillator.parse_time(formatted, "f", Path("x")),
                oscillator.parse_time(text, "f", Path("x")),
                delta=1e-15 * oscillator.parse_time(text, "f", Path("x")),
            )

    def test_human_time_picks_ns_ps_or_fs(self):
        self.assertEqual(oscillator.human_time(1e-8), "10 ns")
        self.assertEqual(oscillator.human_time(4.847728886e-12), "4.847728886 ps")
        self.assertEqual(oscillator.human_time(0.5e-9), "500 ps")


class OscillatorEvidenceTests(unittest.TestCase):
    FIELDS = {
        "averaged_cycles": 50,
        "measurement_window": "10 ns to 30 ns after t = 0",
        "max_timestep": "1 ps (tran tmax)",
        "differential_outputs": "osc: v(out_p) - v(out_n)",
    }

    def test_complete_fields_validate_and_render(self):
        ev = evidence.from_manifest({**self.FIELDS, "record_kind": "characterization",
                                     "data_provenance": "simulated"})
        ev.validate()
        self.assertTrue(ev.has_oscillator())
        self.assertEqual(ev.as_dict()["max_timestep"], "1 ps (tran tmax)")

    def test_partial_fields_are_refused_naming_what_is_missing(self):
        partial = {k: v for k, v in self.FIELDS.items() if k != "max_timestep"}
        ev = evidence.from_manifest(partial)
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "missing max_timestep"):
            ev.validate()

    def test_no_oscillator_fields_is_a_valid_ordinary_record(self):
        evidence.from_manifest({}).validate()

    def test_field_types_are_checked_at_load(self):
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "'averaged_cycles' must be an integer"):
            evidence.from_manifest({**self.FIELDS, "averaged_cycles": 50.0})
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "'averaged_cycles' must be an integer"):
            evidence.from_manifest({**self.FIELDS, "averaged_cycles": True})
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "'max_timestep' must be a string"):
            evidence.from_manifest({**self.FIELDS, "max_timestep": 1e-12})

    def test_zero_cycles_and_blank_fields_are_refused(self):
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "at least 1"):
            evidence.from_manifest({**self.FIELDS, "averaged_cycles": 0}).validate()
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "'measurement_window' must not be blank"):
            evidence.from_manifest({**self.FIELDS, "measurement_window": " "}).validate()

    def test_unknown_evidence_key_is_still_refused(self):
        with self.assertRaisesRegex(evidence.EvidenceFormatError, "unknown key.*timestep"):
            evidence.from_manifest({"timestep": "1p"})


@unittest.skipUnless(toolchain_ready(),
                     "ngspice and the pinned gf180mcu PDK are required for the integration tests")
class BandAccuracyIntegrationTests(unittest.TestCase):
    """The measurement's accuracy across the band, on known-frequency sources.

    One deck holds an ideal differential source at each of 17 frequencies from
    2.50 to 2.66 GHz, all measured in one transient at the time step the
    reference bench takes (80 steps per cycle of 2.578125 GHz). This is the
    evidence behind ``oscillator.py``'s accuracy statements; the per-frequency
    reference bench (``sim/reference-oscillator``) records one point of it.
    """

    F0 = 2.578125e9
    TMAX = 1.0 / (80.0 * F0)
    FREQUENCIES = [2.50e9 + 0.01e9 * k for k in range(17)]

    def test_frequency_error_stays_within_2_ppm_across_the_band(self):
        measurements = self.measure(self.TMAX)
        worst = max(
            abs(measurements[name]["freq"] - freq) / freq * 1e6
            for name, freq in self.frequencies()
        )
        self.assertLess(worst, 2.0, {name: m["freq"] for name, m in measurements.items()})

    #: Each source swings its two outputs by +/- 0.2 V, so v(p) - v(n) is a
    #: 0.4 V-amplitude sine.
    A = 0.4

    def test_amplitude_reads_low_by_the_sample_peak_bias_at_most(self):
        """Amplitude is the extreme of the stored samples: it can only read
        low, by at most A (1 - cos(pi f tmax)) -- 0.08 % at 80 steps/cycle."""
        measurements = self.measure(self.TMAX)
        for name, freq in self.frequencies():
            bound = self.A * (1.0 - math.cos(math.pi * freq * self.TMAX))
            amp = measurements[name]["amp"]
            self.assertLessEqual(amp, self.A + 1e-9)
            self.assertGreaterEqual(amp, self.A - bound - 1e-9, f"{name} at {freq:.3e} Hz")

    def test_a_coarser_step_costs_accuracy_but_not_silently(self):
        """At 20 steps per cycle the interpolation error grows more than
        fivefold -- still far inside the 1 % a cycle count resolves, and
        measured rather than assumed. This is why a bench's time step is
        recorded with its result."""
        fine = self.measure(self.TMAX)
        coarse = self.measure(4 * self.TMAX)
        worst_fine = max(abs(fine[n]["freq"] - f) / f * 1e6 for n, f in self.frequencies())
        worst_coarse = max(abs(coarse[n]["freq"] - f) / f * 1e6 for n, f in self.frequencies())
        self.assertLess(worst_coarse, 200.0)
        self.assertGreater(worst_coarse, 5 * worst_fine)

    def frequencies(self):
        return [(f"f{k:02d}", freq) for k, freq in enumerate(self.FREQUENCIES)]

    def measure(self, tmax: float) -> dict[str, dict[str, float]]:
        """Run the multi-source deck once and return ``{output: {freq, amp}}``."""
        from harness import cli

        hold = Path(tempfile.mkdtemp(prefix="_test-", dir=SIM_DIR))
        try:
            tb_dir = hold / "band" / "testbench"
            tb_dir.mkdir(parents=True)
            # SPICE device names are the letters after the type letter, so each
            # source needs its index in its name (Bp0, Bn0, ...), not only in its nodes.
            sources = "".join(
                f"Bp{k} p{k} 0 V = {{1.5 + 0.2*sin(6.283185307179586*{freq:.9e}*time)}}\n"
                f"Bn{k} n{k} 0 V = {{1.5 - 0.2*sin(6.283185307179586*{freq:.9e}*time)}}\n"
                f"Rp{k} p{k} 0 1G\nRn{k} n{k} 0 1G\n"
                for k, freq in enumerate(self.FREQUENCIES)
            )
            (hold / "band.spice").write_text(sources)
            (tb_dir / "x.spice").write_text("vdd vdd 0 dc 'vdd_val'\n")
            step = oscillator.format_time(tmax)
            outputs = {name: [f"p{k}", f"n{k}"] for k, (name, _) in enumerate(self.frequencies())}
            (tb_dir / "tb.json").write_text(json.dumps({
                "netlist": "x.spice",
                "dut": [f"sim/{hold.name}/band.spice"],
                "analyses": [f"tran {step} 40n 0 {step}"],
                "oscillator": {"t_start": "10n", "t_stop": "30n", "cycles": 50,
                               "outputs": outputs},
                "checks": {f"{name}_freq": {"min": 1e9} for name, _ in self.frequencies()},
            }))
            with tempfile.TemporaryDirectory() as work:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    code = cli.main(["run", str(tb_dir), "--corners", "tt", "--no-write",
                                     "--workdir", work])
                self.assertEqual(code, 0, out.getvalue())
                workspace = Path(re.search(r"scratch workspace: (\S+)", out.getvalue()).group(1))
                log = (workspace / "tt_25c_3.30v.log").read_text()
            shutil.rmtree(workspace.parent, ignore_errors=True)
        finally:
            shutil.rmtree(hold)
        found: dict[str, dict[str, float]] = {}
        for output, kind, value in re.findall(
            r"^m_(\w+)_(freq|vdiff_amp) = ([-+0-9.eE]+)$", log, re.MULTILINE
        ):
            found.setdefault(output, {})["freq" if kind == "freq" else "amp"] = float(value)
        self.assertEqual(len(found), len(self.FREQUENCIES))  # every source measured
        return found


if __name__ == "__main__":
    unittest.main()
