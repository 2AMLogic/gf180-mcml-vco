#!/usr/bin/env python3
"""The bench that finds each coarse code's lock range at every corner (issue
#7): what it sweeps, what its fragment contains, how a point is judged, and
how ``diagnostics/tuning_continuity.py`` reads a corner's record -- lock
ranges, sign changes, gaps and the lowest gap-free frequency -- from records
of the shape the harness writes. The ring-down replay uses ngspice and the
pinned PDK when available.

    python3 -m unittest sim/tests/test_coarse_code_continuity.py -v
"""

from __future__ import annotations

import csv
import importlib.util
import io
import json
import math
import re
import shlex
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from functools import cache
from itertools import product
from hashlib import sha256
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SIM_DIR.parent
sys.path.insert(0, str(SIM_DIR))
sys.path.insert(0, str(REPO_ROOT / "design"))

import export_netlist as en  # noqa: E402
from _fixtures import REQUIRES_TOOLS, fake_pdk  # noqa: E402
from harness.pdk import find_pdk  # noqa: E402
from harness import cli, corners, oscillator, report, runner, stress  # noqa: E402

BENCH = str(SIM_DIR / "coarse-code-continuity")
FINGERS = str(SIM_DIR / "max-frequency-pfet-fingers")
UPSTREAM_BENCH = str(SIM_DIR / "upstream-typical-point")
FRAGMENT = SIM_DIR / BENCH / "testbench/tb_coarse_code_continuity.spice"
FINGERS_FRAGMENT = SIM_DIR / FINGERS / "testbench/tb_max_frequency_pfet_fingers.spice"
UPSTREAM_FRAGMENT = SIM_DIR / UPSTREAM_BENCH / "testbench/tb_vco_core_pfet_fingers.spice"

#: Six points per octave from 8 uA to 1024 uA, then three per octave to 2048 uA.
FINE_TAILS = tuple(format(8.0 * 2 ** (k / 6), ".7g") + "u" for k in range(43))
TAILS = FINE_TAILS + ("1290.159u", "1625.499u", "2048u")
CODES = tuple(str(code) for code in range(32))


def load_tuning():
    spec = importlib.util.spec_from_file_location(
        "tuning_continuity", SIM_DIR / BENCH / "diagnostics/tuning_continuity.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module   # its dataclasses look themselves up here
    spec.loader.exec_module(module)
    return module


class SweepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tb = cli.load(BENCH)
        cls.manifest = json.loads((SIM_DIR / BENCH / "testbench/tb.json").read_text())

    def test_the_grid_is_every_corner_of_the_matrix_crossed_with_32_codes_and_46_tail_currents(self):
        tb = self.tb
        self.assertEqual(tb.corners, ("mos_x_res",))
        self.assertEqual(tb.temperatures_c, (-40.0, 25.0, 125.0))
        self.assertEqual(tb.nominal_supply_v, 3.3)
        self.assertEqual(tb.supply_tolerance, 0.1)
        grid = cli._grid(tb, corners.resolve_corners(tb.corners))
        self.assertEqual(len(grid), 135 * 32 * 46)
        self.assertEqual(grid[0].corner_id, "tt_-40c_2.97v_load_code-0_tail_current-8u")
        self.assertEqual(grid[-1].corner_id, "sf_res_max_125c_3.63v_load_code-31_tail_current-2048u")
        selected = corners.resolve_corners(["ss_res_max"])
        point = cli._grid(tb, selected, pvt=cli._point_pvt(tb, selected, 125, 2.97))
        self.assertEqual(len(point), 32 * 46)  # one `point` record
        self.assertTrue(all(p.corner_id.startswith("ss_res_max_125c_2.97v_") for p in point))

    def test_documented_batch_commands_stage_single_threaded_decks(self):
        values = {"<corner>": "tt", "<temp>": "25", "<supply>": "3.3"}
        parser = cli.build_parser()
        for readme in (SIM_DIR / "README.md", Path(BENCH) / "README.md"):
            with self.subTest(readme=readme.relative_to(REPO_ROOT)):
                text = readme.read_text().replace("\\\n", " ")
                command = re.search(r"^python3 -m harness\.cli (point coarse-code-continuity .+)$",
                                    text, re.MULTILINE)
                self.assertIsNotNone(command)
                concrete_command = re.sub(r"<[^>]+>", lambda match: values[match[0]], command[1])
                args = parser.parse_args(shlex.split(concrete_command))
                self.assertEqual(args.backend, "batch")
                self.assertEqual((args.batch_workers, args.units_per_job), (8, None))
                selected = corners.resolve_corners([args.corner])
                pvt = cli._point_pvt(self.tb, selected, args.temperature, args.supply)
                point = cli._grid(self.tb, selected, pvt=pvt)[0]
                with tempfile.TemporaryDirectory() as scratch:
                    workdir = Path(scratch)
                    pdk = fake_pdk(workdir / "pdk")
                    (deck,) = runner._stage_batch_decks(
                        self.tb, pdk, [point], workdir, workdir, runner.DEFAULT_TIMEOUT_S,
                        args.num_threads, refs_by_id={},
                    )
                    settings = [line for line in Path(deck["deck"]).read_text().splitlines()
                                if line.startswith("set num_threads=")]
                    self.assertEqual(settings, ["set num_threads=1"])

    def test_every_load_code_is_applied_as_the_bits_the_export_computes(self):
        self.assertEqual([axis.name for axis in self.tb.sweep], ["load_code", "tail_current"])
        code_axis = self.tb.sweep[0]
        self.assertEqual(tuple(code_axis.labels), CODES)
        for level in code_axis.values:
            code = int(level.label)
            self.assertEqual(
                dict(level.params),
                dict(zip(en.BIT_PARAMS, (str(bit) for bit in en.load_code_bits(code)), strict=True)),
            )
        self.assertEqual(dict(code_axis.values[0].params)["vco_load_pfet_bit_0"], "0")  # code 0: all on
        self.assertEqual(set(dict(code_axis.values[31].params).values()), {"1"})  # code 31: all off
        self.assertEqual(self.tb.params, {})

    def test_the_tail_currents_are_six_points_per_octave_then_the_upstream_s_three(self):
        tails = next(axis for axis in self.tb.sweep if axis.name == "tail_current")
        self.assertEqual(tuple(tails.labels), TAILS)
        self.assertEqual(tails.param_names, ("tail_current",))
        currents = [oscillator.parse_scaled_number(label, "tail", Path("tb.json"), "a current")
                    for label in tails.labels]
        self.assertEqual(currents, sorted(currents))  # swept upward
        self.assertEqual((currents[0], currents[-1]), (8e-6, 2048e-6))
        for low, high in zip(currents[:43], currents[1:43]):
            self.assertAlmostEqual(high / low, 2 ** (1 / 6), delta=2e-5)
        for low, high in zip(currents[42:], currents[43:]):
            self.assertAlmostEqual(high / low, 2 ** (1 / 3), delta=2e-5)

    def test_every_point_of_the_upstream_s_step_from_8_ua_is_one_of_the_six(self):
        upstream = json.loads((SIM_DIR / UPSTREAM_BENCH / "testbench/tb.json").read_text())
        upstream_tails = next(a for a in upstream["sweep"] if a["name"] == "tail_current")["values"]
        for label in upstream_tails:
            self.assertIn(label, TAILS)
        amps = [oscillator.parse_scaled_number(label, "tail", Path("tb.json"), "a current")
                for label in TAILS]
        thirds = [math.log2(value / 8e-6) * 3 for value in amps if value <= 1024e-6]
        self.assertEqual(len(thirds), 43)
        for index, value in enumerate(thirds):  # every second point of the six is one of the three
            near = round(value) if index % 2 == 0 else math.floor(value) + 0.5
            self.assertAlmostEqual(value, near, delta=2e-4)


class FragmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bench = FRAGMENT.read_text()
        cls.fingers = FINGERS_FRAGMENT.read_text()
        cls.upstream = UPSTREAM_FRAGMENT.read_text()

    def cards(self, text, pattern=r"(?m)^(?:vdd|XB|I\d|R\d|XVCO)\S* .*$"):
        return re.findall(pattern, text)

    def test_the_fragment_is_the_max_frequency_bench_s_circuit_card_for_card(self):
        self.assertEqual(self.cards(self.bench), self.cards(self.fingers))
        self.assertEqual(self.cards(self.bench), self.cards(self.upstream))

    def test_no_fragment_declares_a_parameter_or_the_dut_s_own_tail_current(self):
        self.assertEqual(re.findall(r"(?m)^\.param\s+\S.*$", self.bench), [])
        live = [line for line in self.bench.splitlines() if not line.startswith("*")]
        self.assertNotIn("vco_tail_current", "\n".join(live))

    def test_the_bench_names_the_fingered_netlist_and_the_shared_bias_mirrors(self):
        tb = cli.load(BENCH)
        self.assertEqual([path.name for path in tb.dut],
                         ["vco_core_pfet_fingers.spice", "vco_bias_mirrors.spice"])
        self.assertEqual(tb.netlist_provenance, "schematic")
        self.assertIn("vco_core_ring_pfet_fingers vco_load_pfet_bit_0={vco_load_pfet_bit_0}",
                      tb.include_path.read_text())


class JudgementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tb = cli.load(BENCH)
        cls.manifest = json.loads((SIM_DIR / BENCH / "testbench/tb.json").read_text())

    def osc(self):
        manifest = self.manifest
        return oscillator.parse_oscillator(
            {"analyses": self.tb.analyses[:1], "oscillator": manifest["oscillator"]}, Path("tb.json"))

    def test_the_window_counts_six_crossings_and_qualifies_late_persistence(self):
        osc = self.osc()
        self.assertEqual(osc.cycles, 5)
        self.assertAlmostEqual(osc.t_start, 20e-9)
        self.assertAlmostEqual(osc.t_stop, 188e-9)
        self.assertEqual(osc.sustained_floor, 1e-3)
        self.assertTrue(osc.require_late_cycle)
        self.assertIn("if (h_clk_late_window_count >= 6)*(h_clk_late_count >= 3)", self.tb.analyses)
        self.assertIn("meas tran h_clk_vhi max h_clk_sig from=146n to=188n", self.tb.analyses)
        self.assertEqual(self.tb.measure["clk_freq"], "h_clk_sustained*(1/h_clk_late_period + 1) - 1")
        self.assertEqual([(o.name, o.diff_p, o.diff_n) for o in osc.outputs], [("clk", "clk_0", "clk_2")])
        self.assertEqual(self.tb.measure["loop_tail_1_current"], "h_win_loop_tail_1_current")

    def test_the_final_quarter_fits_two_complete_periods_at_75_mhz_at_any_phase(self):
        osc = self.osc()
        window = osc.t_stop - osc.t_start
        self.assertGreater(window, (osc.cycles + 1) / 75e6)
        self.assertGreater(window / 4, 3 / 75e6)

    def test_the_time_step_and_the_padding_are_the_max_frequency_bench_s(self):
        tran = oscillator.parse_tran(self.tb.analyses[0], Path("t"))
        self.assertAlmostEqual(tran.tstep, 3.125e-12)
        self.assertAlmostEqual(tran.tmax, 1 / (80 * 4e9))
        self.assertEqual(tran.tstart, 0.0)
        osc = self.osc()
        self.assertAlmostEqual(tran.tstop, 189e-9)
        self.assertAlmostEqual(tran.tstop - osc.t_stop, 1e-9)
        self.assertAlmostEqual(osc.pad_period, 75e-12)
        self.assertGreaterEqual(tran.tstop - osc.t_stop, (osc.cycles + 1) * osc.pad_period)

    def test_only_the_ratings_fail_a_point_and_every_device_is_checked(self):
        tb = self.tb
        self.assertTrue(all(
            name.endswith(("_vds", "_vgs", "_vgd", "_vdb", "_vdb_fwd", "_vres", "_vsub", "_ires"))
            for name in tb.checks
        ), sorted(tb.checks)[:4])
        self.assertNotIn("clk_freq", tb.checks)
        self.assertNotIn("clk_sustained", tb.checks)
        self.assertTrue(tb.evidence.is_characterization)
        landed = json.loads((SIM_DIR / FINGERS / "testbench/tb.json").read_text())
        self.assertEqual(self.manifest["stress"], landed["stress"])
        spec = stress.parse_stress(self.manifest, Path("tb.json"))
        self.assertEqual(len(spec.devices), 46)
        self.assertEqual(tb.evidence.as_dict()["stress_device_count"], 46)


COLUMNS = (
    "corner-id", "mos", "resistor", "temp (C)", "supply (V)", "load_code", "tail_current",
    "clk_sustained", "clk_freq", "clk_vdiff_amp", "clk_t_first", "clk_t_last",
    "loop_tail_1_current", "loop_tail_2_current", "max \\|Vds\\| (V)", "max \\|Vgs\\| (V)",
    "max \\|Vgd\\| (V)", "max \\|Vdb\\| (V)", "max Vdb_fwd (V)", "max \\|Vres\\| (V)",
    "max \\|Ires\\| (mA)", "verdict",
)


def record_text(rows, status="characterized", *, evidence_lines=None) -> str:
    if evidence_lines is None:
        evidence_lines = [
            "- **Evidence form**: `compact` -- one block per point",
            "- **Averaged cycles**: 5 rising zero-crossing periods per differential output, taken after "
            "the window start",
            "- **Measurement window**: 20 ns to 90 ns after t = 0",
            "- **Maximum time step**: 3.125 ps (tran tmax)",
            "- **Stress maximum time step**: 3.125 ps (tran tmax)",
        ]
    lines = [
        "# 20261207-000000-abcdef0", "", f"**Status**: {status}", "",
        "**Started (UTC)**: 2026-12-07T00:00:00+00:00", "**Wall time**: 1.00s", "",
        "## Input provenance", "- **Analysis and measurement commands**:",
        "  - `tran 3.125p 91n 0 3.125p`", "",
        "## Evidence", *evidence_lines, "",
        "## Result", "", "  | " + " | ".join(COLUMNS) + " |",
        "  |" + "---|" * len(COLUMNS),
    ]
    lines += ["  | " + " | ".join(row) + " |" for row in rows]
    lines += ["", "## Per-device worst-case stress", ""]
    return "\n".join(lines) + "\n"


@cache
def reduced_log(log, point_id):
    """The harness's compact block of one raw log, reduced once per run."""
    return runner.compact_block(point_id, log.read_text(), load_tuning().bench_measurements()[1])


def retain_compact_points(record, logs=None):
    """Write a record's compact evidence. With ``logs``, each block is the
    harness's reduction of that point's raw log; otherwise it is synthesized
    from the table row."""
    tuning = load_tuning()
    plain, groups, _ = tuning.bench_measurements()
    bundle = record["path"].parents[1] / report.EVIDENCE_DIR / record["id"]
    bundle.mkdir(parents=True, exist_ok=True)
    blocks = []
    for point in record["points"]:
        point_id = point["corner-id"]
        if logs is not None:
            blocks.append(reduced_log(logs / f"{point_id}.log", point_id))
            continue
        lines = [f"m_{name} = {point[name]}" for name in plain]
        for name, (_, metric) in groups.items():
            column, scale = tuning._ROLLUPS["vres" if metric == "vsub" else metric]
            lines.append(f"m_{name} = {float(point[column]) / scale!r}")
        blocks.append(runner.compact_block(point_id, "\n".join(lines), groups))
    path = bundle / report.COMPACT_FILENAME
    path.write_text("\n".join(report.compact_header(record["id"], [])) + "\n" + "".join(blocks))
    return path


def row(code, tail, freq, *, sustained=1, verdict="PASS", amp=1.5, temp=25, supply=3.3):
    """One record row: ``tail`` is the sweep label (``"64u"``), ``freq`` the
    frequency in Hz (−1 where the point is not sustained)."""
    return (
        f"`tt_{temp}c_{supply:.2f}v_load_code-{code}_tail_current-{tail}`", "typical", "res_typical",
        f"{temp:g}", f"{supply:.2f}", str(code), tail, str(sustained),
        *map(report._fmt, (float(freq), float(amp), 2e-8, 9e-8, 5e-4, 5e-4)),
        "2", "3", "3", "3", "-0.1", "1", "0.5", verdict,
    )





def spans(result):
    """A code's lock ranges as ``(sign, current from, current to)`` in whole
    microamps: the current is a float product of its label."""
    return [(lock.sign, round(lock.i_lo * 1e6), round(lock.i_hi * 1e6)) for lock in result.ranges]


def curve(code, points, **what):
    """Rows for one code from ``(current label, frequency in GHz or None)``
    pairs; ``None`` is a point that is not sustained."""
    return [row(code, tail, -1.0 if ghz is None else ghz * 1e9,
                sustained=0 if ghz is None else 1, amp=1e-9 if ghz is None else 1.5, **what)
            for tail, ghz in points]


class ReaderTests(unittest.TestCase):
    """``diagnostics/tuning_continuity.py``: how a corner's record is read."""

    @classmethod
    def setUpClass(cls):
        cls.tuning = load_tuning()
        cls.scratch = SIM_DIR / BENCH / "_build"
        cls.scratch.mkdir(exist_ok=True)
        cls.work = Path(tempfile.mkdtemp(prefix="test-tuning-", dir=cls.scratch))
        (cls.work / "records").mkdir()
        cls.addClassCleanup(shutil.rmtree, cls.work, ignore_errors=True)

    def test_the_compact_checks_use_the_loaded_benchs_devices(self):
        """The groups come from the load's own devices and checks (issue #137):
        one parse, the load's, and a bench without the declaration is refused."""
        load, loaded = cli.load, []
        measurements = self.tuning.bench_measurements.__wrapped__  # uncached

        def counted(path):
            loaded.append(load(path))
            return loaded[-1]

        with mock.patch.object(self.tuning.cli, "load", counted), \
                mock.patch.object(stress, "parse_stress", wraps=stress.parse_stress) as parse:
            plain, groups, checks = measurements()
        tb, = loaded
        self.assertEqual(parse.call_count, 1)
        self.assertIs(checks, tb.checks)
        self.assertEqual(groups, stress.compact_groups(tb.stress.devices, tb.checks))
        self.assertEqual(set(plain) | set(groups), set(tb.measure))

        bare = load(str(SIM_DIR / "corner-probe"))
        with mock.patch.object(self.tuning.cli, "load", return_value=bare), \
                self.assertRaisesRegex(stress.StressManifestError, "no 'stress' declaration"):
            measurements()

    def read(self, rows, name="record", **options):
        return self.tuning.read_corner(self.tuning.parse_record(self.write(name, rows)), **options)

    def code(self, points, **what):
        (result,) = self.read(curve(7, points, **what)).codes.values()
        return result

    def write(self, name, rows):
        path = self.work / "records" / f"{name}.md"
        path.write_text(record_text(rows))
        return path

    def test_the_floor_is_the_window_s_own_slowest_countable_oscillation(self):
        record = self.tuning.parse_record(self.write("floor", [row(0, "64u", 2e9)]))
        self.assertAlmostEqual(self.tuning.measurement_floor(record), 5 / 70e-9)

    def test_a_late_cycle_record_reports_the_stricter_phase_independent_floor(self):
        window = 168e-9
        evidence = cli.load(BENCH).evidence
        manifest = Path(BENCH) / "testbench/tb.json"
        osc = oscillator.parse_oscillator(json.loads(manifest.read_text()), manifest)
        path = self.work / "records/late-floor.md"
        for cycles, floor in ((5, 3 / (window / 4)), (14, 15 / window)):
            with self.subTest(cycles=cycles):
                fields = replace(osc, cycles=cycles).evidence_fields()
                lines = replace(evidence, **fields).render_lines()
                path.write_text(record_text([row(0, "64u", 2e9)], evidence_lines=lines))
                record = self.tuning.parse_record(path)
                self.assertAlmostEqual(self.tuning.measurement_floor(record) / floor, 1)
                _, document, _ = self.tuning.corner_documents(record)[0]
                self.assertIn(f"{self.tuning.mhz(floor)} MHz", document)
                self.assertIn("phase-independent", document)

    def test_a_clean_dip_and_peak_give_three_lock_ranges_and_two_sign_changes(self):
        ghz = [2.00, 1.90, 1.80, 1.85, 1.95, 2.05, 2.15, 2.10, 2.00, 1.90]
        result = self.code([(f"{10 * (i + 1)}u", f) for i, f in enumerate(ghz)])
        self.assertEqual([r.sign for r in result.ranges], [-1, 1, -1])
        self.assertEqual(spans(result), [(-1, 10, 30), (1, 30, 70), (-1, 70, 100)])
        self.assertEqual([(r.f_lo, r.f_hi) for r in result.ranges],
                         [(1.80e9, 2.00e9), (1.80e9, 2.15e9), (1.90e9, 2.15e9)])
        self.assertEqual([c.kind for c in result.changes], ["minimum", "maximum"])
        dip, peak = result.changes
        self.assertEqual((dip.before.label, dip.after.label), ("30u", "30u"))  # the extremum is at that point
        self.assertEqual((dip.before.freq, peak.before.label, peak.after.label), (1.80e9, "70u", "70u"))
        self.assertEqual(result.intervals, [(1.80e9, 2.15e9)])
        self.assertEqual(result.notes, ["still sustained at the grid's lowest current, 10u",
                                        "still sustained at the grid's highest current, 100u"])

    def test_the_extremum_is_ranked_before_rounding_keeps_the_first_of_two_that_tie_and_can_be_none(self):
        dips = self.code([("10u", 2.0), ("20u", 1.80002), ("30u", 2.0), ("40u", 1.80001), ("50u", 2.0)])
        self.assertEqual([c.kind for c in dips.changes], ["minimum", "maximum", "minimum"])
        self.assertEqual([self.tuning.ghz(c.before.freq) for c in dips.changes if c.kind == "minimum"],
                         ["1.8000", "1.8000"])
        dip, peak = dips.extremum("minimum"), dips.extremum("maximum")
        self.assertEqual((dip.label, peak.label), ("40u", "30u"))
        self.assertLess(dip.freq, dips.changes[0].before.freq)
        tied = self.code([("10u", 1.0), ("20u", 2.0), ("30u", 1.2), ("40u", 2.0), ("50u", 1.0)])
        self.assertEqual(tied.extremum("maximum").label, "20u")
        self.assertEqual(tied.extremum("minimum").label, "30u")
        rising = self.code([("10u", 2.0), ("20u", 2.1), ("30u", 2.2)])
        self.assertEqual((rising.extremum("minimum"), rising.extremum("maximum")), (None, None))
        falling_then_rising = self.code([("10u", 2.0), ("20u", 1.9), ("30u", 2.1), ("40u", 2.2)])
        self.assertEqual(falling_then_rising.extremum("minimum").label, "20u")
        self.assertIsNone(falling_then_rising.extremum("maximum"))

    def test_a_flat_stretch_within_the_uncertainty_belongs_to_no_range_and_brackets_the_extremum(self):
        result = self.code([("10u", 2.0), ("20u", 1.9), ("30u", 1.8000), ("40u", 1.8001),
                            ("50u", 1.9000), ("60u", 2.0)])  # +100 kHz at 30->40 is under 129 kHz
        self.assertEqual(spans(result), [(-1, 10, 30), (1, 40, 60)])
        (change,) = result.changes
        self.assertEqual(change.kind, "minimum")
        self.assertEqual((change.before.label, change.after.label), ("30u", "40u"))  # bracketed by two points

    def test_flat_steps_at_the_ends_of_the_oscillating_stretch_extend_the_signed_range(self):
        result = self.code([("10u", 1.5000), ("20u", 1.50005), ("30u", 1.60), ("40u", 1.70),
                            ("50u", 1.8000), ("60u", 1.8001)])
        self.assertEqual(spans(result), [(1, 10, 60)])
        self.assertEqual(result.changes, [])

    def test_a_point_that_stopped_breaks_the_range_even_when_the_sign_is_the_same(self):
        result = self.code([("10u", 2.0), ("20u", 2.1), ("30u", None), ("40u", 2.3), ("50u", 2.4)])
        self.assertEqual(spans(result), [(1, 10, 20), (1, 40, 50)])
        self.assertEqual(result.changes, [])
        self.assertEqual(result.unmeasured, [])
        self.assertIn("not sustained at 30u", " ".join(result.notes))

    def test_a_point_outside_the_ratings_is_left_out_and_breaks_the_range(self):
        rows = curve(7, [("10u", 2.0), ("20u", 2.1), ("30u", 2.2), ("40u", 2.3)])
        rows[1] = row(7, "20u", 2.1e9, verdict="FAIL - x1_xr1_ires max=1e-03 (got 1.1e-03)")
        result = self.read(rows, "ratings").codes[7]
        self.assertIn("oscillates only at single points, 10u", " ".join(result.notes))
        self.assertEqual(spans(result), [(1, 30, 40)])
        self.assertEqual([s.label for s in result.outside_ratings], ["20u"])
        self.assertIn("outside the PDK ratings at 20u", " ".join(result.notes))

    def test_an_isolated_point_is_no_lock_range_and_is_said_so(self):
        alone = self.code([("10u", 2.0), ("20u", None), ("30u", 2.2)])
        self.assertEqual(alone.ranges, [])
        self.assertIn("oscillates only at single points, 10u and 30u", " ".join(alone.notes))
        rated = self.code([("10u", 2.0), ("20u", 2.1), ("30u", 2.2)])
        self.assertEqual(len(rated.ranges), 1)

    def test_a_slope_never_resolved_out_of_the_uncertainty_is_no_lock_range(self):
        result = self.code([("10u", 2.0000), ("20u", 2.0001), ("30u", 2.00005), ("40u", 1.99995)])
        self.assertEqual(result.ranges, [])
        self.assertEqual(result.intervals, [])
        self.assertIn("no sign", " ".join(result.notes))

    def test_an_amplitude_without_a_frequency_is_flagged_and_a_dead_point_is_not(self):
        rows = curve(7, [("10u", None), ("20u", 2.0), ("30u", 2.1), ("40u", None)])
        rows[0] = row(7, "10u", -1.0, sustained=0, amp=0.2)
        rows[3] = row(7, "40u", -1.0, sustained=0, amp=2e-3)
        result = self.read(rows).codes[7]
        self.assertEqual([s.label for s in result.unmeasured], ["10u"])
        self.assertIn("no frequency in the window at 10u", " ".join(result.notes))

    def test_a_code_still_oscillating_at_the_end_of_the_grid_is_flagged(self):
        result = self.code([("10u", 2.0), ("20u", 2.1), ("30u", 2.2)])
        self.assertIn("still sustained at the grid's lowest current, 10u", " ".join(result.notes))
        self.assertIn("still sustained at the grid's highest current, 30u", " ".join(result.notes))

    def test_a_code_that_never_oscillates_has_no_interval_and_no_ranges(self):
        result = self.code([("10u", None), ("20u", None)])
        self.assertEqual((result.ranges, result.intervals), ([], []))

    def test_adjacent_codes_that_overlap_leave_no_gap_and_the_top_runs_down_to_the_lowest(self):
        rows = (curve(0, [("10u", 2.0), ("20u", 2.3)]) + curve(1, [("10u", 1.8), ("20u", 2.1)])
                + curve(2, [("10u", 1.5), ("20u", 1.9)]) + curve(3, [("10u", None), ("20u", None)]))
        summary = self.tuning.summarise(self.read(rows, "overlap"))
        self.assertEqual(summary.top, (2.3e9, 0))
        self.assertEqual(summary.gaps, [])
        self.assertEqual(summary.lowest_gap_free, (1.5e9, 2))
        self.assertEqual([(c["lo"], c["hi"], c["codes"]) for c in summary.components],
                         [(1.5e9, 2.3e9, [0, 1, 2])])
        self.assertFalse(summary.contains_nominal)  # the top, 2.3 GHz, is under the nominal frequency
        self.assertFalse(summary.reaches_stretch)   # and the lowest, 1.5 GHz, is over 1.25 GHz

    def test_the_top_interval_must_contain_the_stretch_frequency(self):
        for lo, hi, expected in ((0.8, 1.0, False), (0.8, 1.25, True),
                                 (1.25, 1.5, True), (1.3, 1.5, False)):
            with self.subTest(lo=lo, hi=hi):
                rows = curve(0, [("10u", lo), ("20u", hi)])
                summary = self.tuning.summarise(self.read(rows))
                self.assertEqual(summary.reaches_stretch, expected)

    def test_a_ratings_failure_splits_one_codes_reachable_frequencies(self):
        rows = curve(7, [("10u", 2.0), ("20u", 2.1), ("30u", 2.2), ("40u", 2.3), ("50u", 2.4)])
        rows[2] = row(7, "30u", 2.2e9, verdict="FAIL - vdb max=3.63 (got 3.638)")
        summary = self.tuning.summarise(self.read(rows))
        (gap,) = summary.gaps
        self.assertEqual((gap["lo"], gap["hi"], gap["below_codes"], gap["above_codes"]),
                         (2.1e9, 2.3e9, [7], [7]))
        self.assertEqual(summary.lowest_gap_free, (2.3e9, 7))
        self.assertEqual(summary.counted.gaps, [])
        self.assertEqual(summary.counted.lowest_gap_free, (2.0e9, 7))
        self.assertIn("2.0000 to 2.1000, 2.3000 to 2.4000", self.tuning.code_table(summary))

        full = self.tuning.parse_record(self.write("split-full", rows))
        half_path = self.write("split-half", [*rows[:2], row(7, "30u", 2.2e9), *rows[3:]])
        half_path.write_text(half_step_text(half_path.read_text()))
        half = self.tuning.parse_record(half_path)
        retain_compact_points(full)
        retain_compact_points(half)
        comparison = self.tuning.step_document(full, half)
        full_section, half_section = comparison.split("## Half-step tuning continuity")
        self.assertIn("200.0000 MHz", full_section)
        self.assertIn("**2.300000 GHz**", full_section)
        self.assertIn("- Gaps: none.", half_section)
        self.assertIn("**2.000000 GHz**", half_section)

        # Another code can bridge the interruption exactly at both endpoints.
        bridged = self.tuning.summarise(self.read(rows + curve(8, [("10u", 2.1), ("20u", 2.3)])))
        self.assertEqual(bridged.gaps, [])
        self.assertEqual(bridged.lowest_gap_free, (2.0e9, 7))

    def test_a_gap_between_two_codes_is_listed_with_its_edges_and_the_codes_at_them(self):
        rows = (curve(0, [("10u", 2.0), ("20u", 2.3)]) + curve(1, [("10u", 1.8), ("20u", 2.1)])
                + curve(2, [("10u", 1.5), ("20u", 1.75)]))
        summary = self.tuning.summarise(self.read(rows, "gap"))
        (gap,) = summary.gaps
        self.assertEqual((gap["lo"], gap["hi"], gap["width"]), (1.75e9, 1.8e9, 50e6))
        self.assertEqual((gap["below_codes"], gap["above_codes"]), ([2], [1]))
        self.assertEqual(summary.lowest_gap_free, (1.8e9, 1))

    def test_an_island_above_the_rest_ends_the_gap_free_run_at_its_own_lower_edge(self):
        rows = (curve(0, [("10u", 2.5), ("20u", 2.6)]) + curve(1, [("10u", 2.0), ("20u", 2.3)]))
        summary = self.tuning.summarise(self.read(rows, "island"))
        self.assertEqual(summary.top, (2.6e9, 0))
        self.assertEqual(summary.lowest_gap_free, (2.5e9, 0))
        self.assertEqual([(g["lo"], g["hi"]) for g in summary.gaps], [(2.3e9, 2.5e9)])
        self.assertTrue(summary.contains_nominal)

    def test_a_corner_where_nothing_oscillates_has_no_top(self):
        summary = self.tuning.summarise(self.read(curve(0, [("10u", None)]), "dead"))
        self.assertIsNone(summary.top)
        self.assertIsNone(summary.lowest_gap_free)

    def test_counting_the_points_outside_the_ratings_is_a_second_reading(self):
        rows = [row(0, "10u", 2.0e9), row(0, "20u", 2.1e9, verdict="FAIL - x1_xm6_vdb max=3.63 (got 3.635)"),
                row(0, "30u", 2.2e9)]
        strict = self.tuning.summarise(self.read(rows, "strict")).codes[0]
        self.assertEqual(strict.ranges, [])
        counted = self.tuning.summarise(self.read(rows, "counted", count_unrated=True)).codes[0]
        self.assertEqual(spans(counted), [(1, 10, 30)])
        self.assertEqual(counted.intervals, [(2.0e9, 2.2e9)])
        self.assertEqual([sample.label for sample in counted.outside_ratings], ["20u"])
        self.assertEqual(counted.unrated, {"x1_xm6_vdb": 3.635})

    def test_the_summary_table_counts_the_points_outside_the_ratings_and_their_reading(self):
        rows = [row(0, "10u", 2.0e9), row(0, "20u", 2.1e9, verdict="FAIL - x1_xm6_vdb max=3.63 (got 3.635)"),
                row(0, "30u", 2.2e9)]
        reading = self.read(rows, "table-unrated")
        strict = self.tuning.summarise(reading)
        table = self.tuning.summary_table([strict])
        self.assertIn("| tt | typical | 25 | 3.30 | none | -- | -- | -- | -- | -- | no | no | 1 | 2.0000 | 0 |", table)
        text = "\n".join(self.tuning.summary_lines(strict))
        self.assertIn("1 point is outside the PDK ratings", text)
        self.assertIn("x1_xm6_vdb 3.6350 V", text)
        self.assertIn("Those points counted, the top is 2.2000 GHz", text)

    def test_the_code_table_gives_each_code_s_onset_extremes_and_span(self):
        rows = (curve(0, [("10u", 2.0), ("20u", 1.9), ("30u", 2.1), ("40u", 2.0)])
                + curve(1, [("10u", None), ("20u", 1.5), ("30u", 1.4)]) + curve(2, [("10u", None)])
                + [row(3, "10u", 2.0e9), row(3, "20u", 2.1e9, verdict="FAIL - x1_xm6_vdb max=3.63 (got 3.635)")])
        table = self.tuning.code_table(self.tuning.summarise(self.read(rows, "codes")))
        self.assertIn("| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | "
                      "There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings |", table)
        self.assertIn("| 0 | 10 | 20 | 1.9000 | 30 | 2.1000 | 1.9000 to 2.1000 | 0 |", table)
        self.assertIn("| 1 | 20 | -- | -- | -- | -- | 1.4000 to 1.5000 | 0 |", table)
        self.assertIn("| 2 | none | -- | -- | -- | -- | -- | 0 |", table)
        self.assertIn("| 3 | 10 | -- | -- | -- | -- | -- | 1 |", table)

    def test_the_code_table_places_each_extremum_at_the_selector_s_sample(self):
        rows = (curve(0, [("10u", 2.0), ("20u", 1.80002), ("30u", 2.0), ("40u", 1.80001), ("50u", 2.0)])
                + curve(1, [("10u", 2.0), ("20u", 2.1), ("30u", 2.2)]))
        summary = self.tuning.summarise(self.read(rows, "selector"))
        table = self.tuning.code_table(summary)
        self.assertIn("| 0 | 10 | 40 | 1.8000 | 30 | 2.0000 | 1.8000 to 2.0000 | 0 |", table)
        self.assertIn("| 1 | 10 | -- | -- | -- | -- | 2.0000 to 2.2000 | 0 |", table)
        dip = summary.codes[0].extremum("minimum")
        self.assertIn(f"| 0 | 10 | {self.tuning.ua(dip.current)} | {self.tuning.ghz(dip.freq)} | 30 |", table)

    def test_adjacent_code_pair_returns_unrounded_overlaps_gaps_and_codes_without_a_range(self):
        rows = (curve(0, [("10u", 0.2641198), ("20u", 0.27)]) + curve(1, [("10u", 0.24), ("20u", 0.2490162)])
                + curve(2, [("10u", 1.2), ("20u", 1.3)]) + curve(3, [("10u", 1.3), ("20u", 1.4)])
                + curve(4, [("10u", None), ("20u", None)]))
        codes = self.read(rows, "pairs").codes
        pair = self.tuning.adjacent_code_pair
        self.assertEqual(pair(codes[0], codes[1]),
                         self.tuning.AdjacentPair((), ((0.2490162e9, 0.2641198e9),), ()))
        self.assertEqual(pair(codes[2], codes[3]), self.tuning.AdjacentPair(((1.3e9, 1.3e9),), (), ()))
        self.assertEqual(pair(codes[3], codes[4]), self.tuning.AdjacentPair((), (), (4,)))
        self.assertEqual(pair(codes[3], codes[4]).no_range_text, "no range for 4")
        self.assertEqual([self.tuning.adjacent_code_cells(codes[a], codes[b]) for a, b in ((0, 1), (2, 3), (3, 4))],
                         [("none", "0.249016 to 0.264120"), ("1.300000 (touch)", "none"), ("no range for 4", "--")])

    def test_adjacent_code_pair_keeps_each_overlap_and_gap_of_split_ranges(self):
        rows = (curve(0, [("10u", 1.0), ("20u", 1.1), ("30u", 1.2), ("40u", 1.5), ("50u", 1.6)])
                + curve(1, [("10u", 1.05), ("20u", 1.2), ("30u", None), ("40u", 1.55), ("50u", 1.65)]))
        rows[2] = row(0, "30u", 1.2e9, verdict="FAIL - vdb max=3.63 (got 3.638)")
        codes = self.read(rows, "split-pair").codes
        self.assertEqual(self.tuning.adjacent_code_pair(codes[0], codes[1]),
                         self.tuning.AdjacentPair(((1.05e9, 1.1e9), (1.55e9, 1.6e9)), ((1.2e9, 1.5e9),), ()))

    def test_the_excursions_are_stated_in_millivolts_under_ten(self):
        rows = [row(0, "10u", 2.0e9), row(0, "20u", 2.1e9), row(0, "30u", 2.2e9),
                row(1, "10u", 1.5e9, verdict="FAIL - x1_xm5_vdb_fwd max=1.000000e-06 (got 0.0005)"),
                row(1, "20u", 1.6e9, verdict="FAIL - x1_xm5_vdb_fwd max=1.000000e-06 (got 0.00025)")]
        text = "\n".join(self.tuning.summary_lines(self.tuning.summarise(self.read(rows, "two-unrated"))))
        self.assertIn("2 points are outside the PDK ratings and are left out", text)
        self.assertIn("x1_xm5_vdb_fwd 0.5 mV", text)   # the worst of the two, not the last
        self.assertIn("- Top frequency on a lock range: **2.2000 GHz**, at load code 0.", text)
        self.assertIn("- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: no.", text)

    def test_the_tables_name_the_corner_each_code_s_ranges_and_every_gap(self):
        rows = (curve(0, [("10u", 2.0), ("20u", 1.9), ("30u", 2.1)])
                + curve(1, [("10u", 1.5), ("20u", 1.6)]) + curve(31, [("10u", None)]))
        summary = self.tuning.summarise(self.read(rows, "table"))
        table = self.tuning.corner_table(summary)
        self.assertIn("| 0 | falling | 10 to 20 | 1.9000 to 2.0000 | 2 |", table)
        self.assertIn("| 0 | rising | 20 to 30 | 1.9000 to 2.1000 | 2 |", table)
        self.assertIn("minimum between 20u and 20u (1.9000 GHz)", table)
        self.assertIn("| 31 | none | -- | -- | 0 |", table)
        overview = self.tuning.summary_table([summary])
        self.assertIn("| tt | typical | 25 | 3.30 | 2.1000 | 0 | 1.9000 | 0 | 1 | 300.0000 | no | no |", overview)
        overlap = (curve(0, [("10u", 2.0), ("20u", 2.3)]) + curve(1, [("10u", 2.1), ("20u", 2.2)]))
        self.assertIn("| 2.3000 | 0 | 2.0000 | 0 | 0 | -- | no | no |",
                      self.tuning.summary_table([self.tuning.summarise(self.read(overlap, "whole"))]))

    def test_a_record_that_did_not_finish_is_refused(self):
        path = self.work / "unfinished.md"
        path.write_text("<!-- INCOMPLETE: run aborted -->\n")
        with self.assertRaises(self.tuning.RecordError):
            self.tuning.parse_record(path)


class StepComparisonTests(unittest.TestCase):
    """The time-step check: the same corner at half the maximum time step
    (``harness.cli point ... --tmax-scale 0.5``) against the manifest's step."""

    @classmethod
    def setUpClass(cls):
        cls.tuning = load_tuning()
        cls.scratch = SIM_DIR / BENCH / "_build"
        cls.scratch.mkdir(exist_ok=True)
        cls.work = Path(tempfile.mkdtemp(prefix="test-step-", dir=cls.scratch))
        cls.addClassCleanup(shutil.rmtree, cls.work, ignore_errors=True)

    def read(self, rows, name):
        path = self.work / f"{name}.md"
        path.write_text(record_text(rows))
        return self.tuning.read_corner(self.tuning.parse_record(path))

    def test_identical_ranges_at_half_the_step_move_less_than_the_uncertainty(self):
        full = self.read(curve(0, [("10u", 2.0000), ("20u", 1.9000), ("30u", 2.1000)])
                         + curve(1, [("10u", 1.5000), ("20u", 1.6000)]), "full")
        half = self.read(curve(0, [("10u", 2.0002), ("20u", 1.9001), ("30u", 2.1003)])
                         + curve(1, [("10u", 1.5001), ("20u", 1.6002)]), "half")
        compared = self.tuning.compare_step(full, half)
        self.assertEqual(compared.moved, {})
        self.assertAlmostEqual(compared.max_delta_hz, 300e3)
        self.assertAlmostEqual(compared.max_delta_ppm, 300e3 / 2.1e9 * 1e6)
        self.assertAlmostEqual(compared.max_step_delta_hz, 200e3)  # +2.0000 GHz step against +2.0002 GHz at code 0
        self.assertEqual(compared.points, 5)
        self.assertIn("inferred lock ranges and sign changes use the same current samples",
                      "\n".join(self.tuning.step_lines(compared)))

    def test_a_range_that_moves_at_half_the_step_is_named(self):
        # At the manifest's step the change from 20u to 30u is under 129 kHz and
        # has no sign, so the maximum is bracketed by 20u and 30u; at half the
        # step it is 300 kHz, and the rising range runs on to 30u.
        full = self.read(curve(0, [("10u", 2.0000), ("20u", 2.1000), ("30u", 2.1000), ("40u", 2.0500)])
                         + curve(1, [("10u", 1.5), ("20u", 1.6)]), "full")
        half = self.read(curve(0, [("10u", 2.0000), ("20u", 2.1000), ("30u", 2.1003), ("40u", 2.0500)])
                         + curve(1, [("10u", 1.5), ("20u", 1.6)]), "half")
        compared = self.tuning.compare_step(full, half)
        self.assertEqual(sorted(compared.moved), [0])
        self.assertIn("full: rising 10 to 20", compared.moved[0])
        self.assertIn("half: rising 10 to 30", compared.moved[0])
        text = self.tuning.step_table(compared)
        self.assertIn("| 0 | moved |", text)
        self.assertIn("| 1 | same |", text)

    def test_the_points_outside_the_ratings_are_counted_at_both_steps_with_their_worst_excursions(self):
        def rows(*cells):
            return [row(code, label, ghz * 1e9, verdict=verdict) for code, label, ghz, verdict in cells]

        full = self.read(rows(
            (0, "10u", 2.0000, "PASS"), (0, "20u", 2.1000, "PASS"),
            (1, "10u", 1.5, "FAIL - x1_xm6_vdb max=3.63 (got 3.638)"),
            (1, "20u", 1.6, "FAIL - x2_xm5_vdb_fwd max=0 (got 0.0002)"),
        ), "full")
        half = self.read(rows(
            (0, "10u", 2.0001, "PASS"), (0, "20u", 2.1001, "PASS"),
            (1, "10u", 1.5, "FAIL - x1_xm6_vdb max=3.63 (got 3.6375)"),
            (1, "20u", 1.6, "PASS"),
        ), "half")
        compared = self.tuning.compare_step(full, half)
        self.assertEqual(compared.outside, (2, 1, 1))
        self.assertEqual(compared.worst, {"x1_xm6_vdb": (3.638, 3.6375), "x2_xm5_vdb_fwd": (0.0002, None)})
        self.assertIn("- Points passing the counting rule outside the ratings: 2 at the manifest's step and 1 at "
                      "half of it, 1 of them the same points. The worst excursions, at the manifest's "
                      "step and at half of it: x1_xm6_vdb 3.6380 V and 3.6375 V; x2_xm5_vdb_fwd 0.2 mV "
                      "and none.", "\n".join(self.tuning.step_lines(compared)))

    def test_stress_is_reported_in_physical_units_without_a_shared_rated_frequency(self):
        def unrated(voltage, current):
            verdict = f"FAIL - vdb max=3.63 (got {voltage}); x1_xr1_ires max=0.001 (got {current})"
            return self.read([row(0, "8u", 2e9, verdict=verdict)], str(voltage))

        compared = self.tuning.compare_step(unrated(3.638, 0.0012), unrated(3.637, 0.0011))
        text = "\n".join(self.tuning.step_lines(compared))
        self.assertIn("share no point", text)
        self.assertIn("1 at the manifest's step and 1 at half of it", text)
        self.assertIn("vdb 3.6380 V and 3.6370 V", text)
        self.assertIn("x1_xr1_ires 1.2 mA and 1.1 mA", text)


def half_step_text(full_text):
    """Model a historical half-step record using the same frozen inputs."""
    return full_text.replace("3.125 ps (tran tmax)", "1.5625 ps (tran tmax)").replace(
        "tran 3.125p 91n 0 3.125p", "tran 3.125p 91n 0 1.5625p").replace(
        "/75p + PI)", "/37.5p + PI)").replace(
        "## Evidence\n", "## Evidence\n- **Evidence form**: `compact` -- one block per point\n")


FAST_RECORD = "20261207-010915-d87033f"


def replay_fast_corner(scratch, record_ids=("full", "half")):
    """Build synthetic reports for the two current setups using a saved log as fixture data."""
    pdk = fake_pdk(scratch / "gf180mcuD")
    full, half = (cli.load(BENCH, tmax_scale=scale) for scale in (None, 0.5))
    process = next(c for c in corners.resolve_corners(["mos_x_res"]) if c.name == "ff_res_min")
    points = corners.expand_sweep([corners.PvtPoint(process, -40, 3.63)],
                                  [axis.values for axis in full.sweep])
    logs = Path(BENCH) / "corners" / FAST_RECORD
    results = [runner.PointResult(
        point, "ok", runner.parse_measurements((logs / f"{point.corner_id}.log").read_text()))
        for point in points]
    return [
        report.render_markdown(report.build_record(
            tb, pdk, points, results, "ngspice-47", REPO_ROOT, record_id,
            "2026-12-26T00:00:00+00:00", 1.0, git={"commit": "replay"},
            evidence_dir=tb.experiment_dir / "corners" / record_id, evidence_form=runner.COMPACT_FORM,
        ))
        for tb, record_id in zip((full, half), record_ids, strict=True)
    ]


class StepPairTests(unittest.TestCase):
    def setUp(self):
        self.tuning = load_tuning()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tuning.SIM_DIR = Path(tmp.name)
        self.bench = self.tuning.SIM_DIR / self.tuning.BENCH
        source = Path(BENCH)
        shutil.copytree(source / "testbench", self.bench / "testbench")
        (self.bench / "records").mkdir()
        full_id = FAST_RECORD
        (self.bench / "corners").mkdir()
        self.full_text = (source / "records" / f"{full_id}.md").read_text()
        self.full = self.record(full_id, self.full_text)
        self.half_text = half_step_text(self.full_text)
        self.half = self.record("20261226-000001-aaaaaaa", self.half_text)

    def record(self, record_id, text):
        path = self.bench / "records" / f"{record_id}.md"
        path.write_text(text)
        record = self.tuning.parse_record(path)
        if "- **Evidence form**: `compact`" in text:
            retain_compact_points(record, Path(BENCH) / "corners" / FAST_RECORD)
        else:
            bundle = self.bench / "corners" / record_id
            if not bundle.exists():
                shutil.copytree(Path(BENCH) / "corners" / FAST_RECORD, bundle)
        return record

    def test_an_ineligible_retry_never_replaces_a_valid_pair(self):
        for old, new in (
            ("1.5625", "0.78125"),
            ("**Status**: fail", "**Status**: error"),
            ("20 ns to 90 ns", "25 ns to 90 ns"),
            ("5 rising zero-crossing", "4 rising zero-crossing"),
            ("1.5625p`", "3.125p`"),   # deck disagrees with reported tmax
            ("1.5625p`", "invalid`"),
            ("/37.5p + PI)", "/75p + PI)"),
            ("tran 3.125p 91n", "tran 3.125p 81n"),
            ("meas tran h_clk_first", "meas tran a_different_node"),
            ("01262fcab2548fc4", "11262fcab2548fc4"),
            ("**DUT netlist**:", "**Missing DUT netlist**:"),
            ("open_pdks f6eeac", "open_pdks 16eeac"),
        ):
            with self.subTest(change=new):
                retry = self.record("later", self.half_text.replace(old, new))
                self.assertEqual(self.tuning.split_records([self.full, retry])[1], {})
                checks = self.tuning.split_records([retry, self.half, self.full])[1]
                self.assertEqual(checks, {self.full["id"]: self.half})
        for full, half in ((dict(self.full, points=self.full["points"][:-1]), self.half),
                           (self.full, dict(self.half, points=self.half["points"][:1]))):
            self.assertEqual(self.tuning.split_records([full, half])[1], {})

    def test_production_report_pairs_both_steps_and_rejects_changed_setup(self):
        full_text, half_text = replay_fast_corner(self.bench)
        self.assertIn("/75p + PI)", full_text)
        self.assertIn("/37.5p + PI)", half_text)
        full, half = self.record("full", full_text), self.record("half", half_text)
        self.assertTrue(self.tuning.complete(full))
        self.assertTrue(self.tuning.complete(half))
        self.assertEqual(self.tuning.split_records([full, half]), ([full], {"full": half}))
        self.assertIn("final quarter", self.tuning.counting_rule_note(full))
        self.assertNotIn("can occur early", self.tuning.counting_rule_note(full))
        self.assertIn("h_clk_late_edge >= 146n", half_text)
        for altered in (
            half_text.replace("h_clk_late_edge >= 146n", "h_clk_late_edge >= 20n"),
            half_text.replace("from=20n to=188n", "from=25n to=188n"),
            re.sub(r"(- \*\*DUT netlist\*\*:.*sha256 `)[a-f0-9]{64}", r"\g<1>" + "0" * 64,
                   half_text, count=1),
        ):
            retry = self.record("retry", altered)
            self.assertEqual(self.tuning.split_records([full, retry]), ([full], {}))
            self.assertEqual(self.tuning.split_records([full, half, retry])[1], {"full": half})

    def test_comparison_reports_a_gap_closed_by_halving_the_step(self):
        clean = next(p for p in self.full["points"] if p["verdict"] == "PASS")
        ratings = {column: value for column, value in clean.items() if column.startswith("max")}

        def gap_record(record, code_one_low):
            frequencies = {
                ("0", "8u"): 2.0e9, ("0", "8.979696u"): 2.1e9,
                ("1", "8u"): code_one_low, ("1", "8.979696u"): 2.2e9,
            }
            points = []
            for point in record["points"]:
                frequency = frequencies.get((point["load_code"], point["tail_current"]), -1)
                points.append({**point, **ratings, "clk_freq": report._fmt(float(frequency)),
                               "verdict": "PASS",
                               "clk_sustained": str(int(frequency > 0))})
            altered = dict(record, points=points)
            retain_compact_points(altered)
            return altered

        full = gap_record(self.record("full", self.full_text.replace(
            "## Evidence\n", "## Evidence\n- **Evidence form**: `compact`\n")), 2.10001e9)
        half = gap_record(self.half, 2.09999e9)
        self.assertEqual(self.tuning.split_records([full, half])[1], {full["id"]: half})
        comparison = self.tuning.step_document(full, half)
        self.assertIn("**2.100010 GHz**", comparison)
        self.assertIn("**2.000000 GHz**", comparison)
        self.assertIn("- Gaps: 1.", comparison)
        self.assertIn("0.0100 MHz", comparison)
        self.assertIn("- Gaps: none.", comparison)

    def test_a_historical_baseline_needs_its_logged_frequencies_for_a_comparison(self):
        point_id = self.full["points"][0]["corner-id"]
        log = self.bench / "corners" / FAST_RECORD / f"{point_id}.log"
        log.write_text("m_clk_freq = 1\n")
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.tuning.split_records([self.full, self.half])[1], {})

    def test_retries_match_their_own_full_step_setup(self):
        old = "01262fcab2548fc4"
        new = "11262fcab2548fc4"
        compact_full = self.full_text.replace(
            "## Evidence\n", "## Evidence\n- **Evidence form**: `compact` -- one block per point\n")
        new_full = self.record("new-full", compact_full.replace(old, new))
        new_half = self.record("new-half", self.half_text.replace(old, new))
        retry = self.record("later-half", self.half_text)
        _, checks = self.tuning.split_records([new_half, retry, new_full, self.half, self.full])
        self.assertEqual(checks, {self.full["id"]: retry, "new-full": new_half})

    def test_the_step_partition_keeps_each_step_in_record_id_order_and_leaves_the_rest_out(self):
        quarter = self.record("quarter", self.half_text.replace("1.5625", "0.78125"))
        failed = self.record("failed", self.full_text.replace("**Status**: fail", "**Status**: error"))
        base, halves = self.tuning.partition_steps([self.half, quarter, failed, self.full])
        self.assertEqual([record["id"] for record in base], [self.full["id"]])
        self.assertEqual([record["id"] for record in halves], [self.half["id"]])

    def test_the_matcher_reads_its_eligible_full_steps_only_until_every_setup_is_matched(self):
        full_text, half_text = replay_fast_corner(self.bench, ("full", "half"))
        full, half = self.record("full", full_text), self.record("half", half_text)
        later = self.record("later", full_text)
        pulled = []

        def eligible():
            for record in (full, later):
                pulled.append(record["id"])
                yield record

        calls = []
        complete = self.tuning.complete

        def counted(record):
            calls.append(record["id"])
            return complete(record)

        self.tuning.complete = counted
        self.assertEqual(self.tuning.match_steps(eligible(), [half]), {"full": half})
        self.assertEqual(pulled, ["full"])
        self.assertEqual(calls, [half["id"]])
        calls.clear()
        self.assertEqual(self.tuning.split_records([full, later, half]), ([full, later], {"full": half}))
        self.assertCountEqual(calls, [full["id"], half["id"]])

    def test_write_publishes_both_ids_and_preserves_the_historical_report_bytes(self):
        folder = self.bench / "tuning"
        folder.mkdir()
        full_id, half_id = self.full["id"], self.half["id"]
        name = f"{full_id}__ff_res_min_-40c_3.63v.md"
        original = Path(BENCH) / "tuning" / name
        shutil.copyfile(original, folder / name)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.tuning.main(["--write"]), 0)
            self.assertEqual(self.tuning.main(["--write"]), 0)
        comparison = folder / f"{full_id}__vs__{half_id}.md"
        correction = folder / f"{Path(name).stem}__lock-ranges.md"
        self.assertEqual(set(folder.iterdir()), {folder / name, comparison, correction})
        self.assertIn("**1.0134 GHz**", correction.read_text())
        self.assertEqual((folder / name).read_bytes(), original.read_bytes())
        for needle in (full_id, half_id, "235 at the manifest's step and 235 at half"):
            self.assertIn(needle, comparison.read_text())

    def test_write_publishes_nothing_until_the_corner_is_complete(self):
        self.half["path"].unlink()
        folder = self.bench / "tuning"
        reading = folder / f"{FAST_RECORD}__ff_res_min_-40c_3.63v__lock-ranges.md"
        marker = self.bench / "corners" / FAST_RECORD / report.INCOMPLETE_MARKER
        lines = self.full_text.split("\n")
        rows = [i for i, line in enumerate(lines) if line.startswith("  | `ff_")]
        partial = "\n".join(line for i, line in enumerate(lines) if i not in rows[46:])

        for text, unfinished in ((partial, True), (partial, False), (self.full_text, True)):
            self.full["path"].write_text(text)
            marker.touch() if unfinished else marker.unlink(missing_ok=True)
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(self.tuning.main(["--write"]), 0)
                self.assertEqual(self.tuning.main(["--write", "--record", FAST_RECORD]), 1)
            self.assertEqual(list(folder.iterdir()), [])

        marker.unlink()
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.tuning.main(["--write"]), 0)
        self.assertIn("**1.0134 GHz**", reading.read_text())

    def test_retained_measurements_must_support_the_rows(self):
        full_text, half_text = replay_fast_corner(self.bench)
        half = self.record("half", half_text)
        path = self.bench / "corners/half" / report.COMPACT_FILENAME
        original = path.read_text()
        self.assertTrue(self.tuning.complete(half))
        for label, text in (
            ("no stress summaries", re.sub(r"(?m)^s_.*\n", "", original)),
            ("one stress summary short", re.sub(r"(?m)^s_nfet_03v3_vdb = .*\n", "", original, count=1)),
            ("every point stopped", re.sub(r"(?m)^(m_clk_sustained\s*=\s*)\S+", r"\g<1>0",
                                           re.sub(r"(?m)^(m_clk_freq\s*=\s*)\S+", r"\g<1>-1", original))),
            ("another amplitude", re.sub(r"(?m)^(m_clk_vdiff_amp\s*=\s*)\S+", r"\g<1>1", original, count=1)),
            ("excursions gone", re.sub(r"(?m)^(s_\w+ = )\S+", r"\g<1>0", original)),
            ("excursion unreported", re.sub(r"(?m)^(s_nfet_03v3_vdb = )\S+", r"\g<1>9", original, count=1)),
        ):
            with self.subTest(label):
                self.assertNotEqual(text, original)
                path.write_text(text)
                self.assertFalse(self.tuning.complete(half))

    def test_only_the_six_historical_records_may_keep_raw_logs(self):
        later = self.record("later", self.full_text)
        self.assertTrue(self.tuning.complete(self.full))
        self.assertFalse(self.tuning.complete(later))


class CommittedEvidenceTests(unittest.TestCase):
    """The committed per-corner tables are what the diagnostic derives from the
    committed records; skipped until the first record exists."""

    def test_fast_corner_reports_rule_passes_and_uses_retained_frequency_precision(self):
        tuning = load_tuning()
        full, half = tuning.load_records(["20261226-105531-f244c2a", "20261226-121218-f244c2a"])
        comparison = tuning.step_document(full, half)
        self.assertIn("789 points passing the counting rule inside the ratings", comparison)
        self.assertIn("1.3571 MHz", comparison)
        self.assertIn("219.3 kHz", comparison)  # 219262.6 Hz from the compact measurements
        _, baseline, _ = tuning.corner_documents(full)[0]
        for text in (baseline, comparison):
            self.assertIn("codes 6, 21 and 28 rang down", text)
            self.assertIn("slope and reversal unconfirmed", text)
        self.assertIn("First rule pass (uA)", baseline)

    def test_fast_corner_amplitude_replays_at_both_steps(self):
        bench = Path(BENCH)
        with (bench / "tuning/20261226-fast-corner-ring-down.tsv").open() as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        currents = {6: "45.25483", 21: "28.50876", 28: "17.95939", 30: "8"}
        records = ["20261226-105531-f244c2a", "20261226-121218-f244c2a"]
        self.assertCountEqual([(row["source_record"], int(row["load_code"])) for row in rows],
                              product(records, currents))
        for record in records:
            bundle = report._bundle_measurements(bench / "corners" / record)
            for replay in (row for row in rows if row["source_record"] == record):
                code = int(replay["load_code"])
                self.assertEqual(replay["tail_current_uA"], currents[code])
                point = bundle[f"ff_res_min_-40c_3.63v_load_code-{code}_tail_current-{currents[code]}u"]
                self.assertEqual(float(replay["clk_t_last_s"]), point["clk_t_last"])
                self.assertEqual(float(replay["clk_sustained"]), point["clk_sustained"])
                self.assertEqual(point["clk_sustained"], 1)
                early, late = float(replay["early_pp_V"]) / 2, float(replay["late_pp_V"]) / 2
                self.assertGreater(early, 1e-3)
                if code == 30:
                    self.assertAlmostEqual(late, early, delta=1e-6)
                else:
                    self.assertLess(late, 1e-6)

    @REQUIRES_TOOLS
    def test_current_bench_rejects_the_code_6_burst_and_keeps_the_code_30_control(self):
        tb = cli.load(BENCH)
        corner, = corners.resolve_corners(["ff_res_min"])
        pvt = corners.PvtPoint(corner, -40, 3.63)
        grid = {p.corner_id: p for p in cli._grid(tb, [corner], pvt=[pvt])}
        pdk = find_pdk(SIM_DIR)
        with tempfile.TemporaryDirectory() as scratch:
            for code, tail, sustained in [(6, "45.25483u", False), (30, "8u", True)]:
                with self.subTest(code=code, tail=tail):
                    point = grid[f"{pvt.corner_id}_load_code-{code}_tail_current-{tail}"]
                    result = runner.run_point(tb, pdk, point, Path(scratch), num_threads=1)
                    self.assertEqual(result.status, "ok", result.message)
                    m = result.measurements
                    self.assertEqual(m["clk_sustained"], int(sustained))
                    self.assertEqual(m["clk_vdiff_amp"] >= 1e-3, sustained)
                    if sustained:
                        self.assertGreater(m["clk_freq"], 0.0)
                    else:
                        self.assertEqual(m["clk_freq"], -1.0)

    @REQUIRES_TOOLS
    def test_current_bench_resolves_the_slowest_counted_tuning_point_at_both_steps(self):
        corner, = corners.resolve_corners(["ss_res_max"])
        pvt = corners.PvtPoint(corner, 125, 2.97)
        point_id = f"{pvt.corner_id}_load_code-30_tail_current-11.31371u"
        pdk = find_pdk(SIM_DIR)
        readings = []
        for scale in (None, 0.5):
            with self.subTest(tmax_scale=scale), tempfile.TemporaryDirectory() as scratch:
                tb = cli.load(BENCH, tmax_scale=scale)
                point = next(p for p in cli._grid(tb, [corner], pvt=[pvt]) if p.corner_id == point_id)
                result = runner.run_point(tb, pdk, point, Path(scratch), num_threads=1)
                self.assertEqual(result.status, "ok", result.message)
                m = result.measurements
                self.assertEqual(m["clk_sustained"], 1)
                self.assertGreater(m["clk_vdiff_amp"], 0.08)
                self.assertAlmostEqual(m["clk_freq"], 84.47639e6, delta=129e3)
                readings.append(m["clk_freq"])
        if len(readings) == 2:
            self.assertLess(abs(readings[0] - readings[1]), 129e3)

    @REQUIRES_TOOLS
    def test_current_bench_leaves_a_decaying_tuning_endpoint_unresolved_at_both_steps(self):
        corner, = corners.resolve_corners(["sf_res_max"])
        pvt = corners.PvtPoint(corner, 125, 2.97)
        point_id = f"{pvt.corner_id}_load_code-0_tail_current-64u"
        pdk = find_pdk(SIM_DIR)
        for scale in (None, 0.5):
            with self.subTest(tmax_scale=scale), tempfile.TemporaryDirectory() as scratch:
                tb = cli.load(BENCH, tmax_scale=scale)
                point = next(p for p in cli._grid(tb, [corner], pvt=[pvt]) if p.corner_id == point_id)
                result = runner.run_point(tb, pdk, point, Path(scratch), num_threads=1)
                self.assertEqual(result.status, "ok", result.message)
                m = result.measurements
                self.assertGreater(m["clk_vdiff_amp"], 1e-3)
                self.assertEqual(m["clk_sustained"], 0)
                self.assertEqual(m["clk_freq"], -1)

    def test_december_7_timing_estimate_spans_the_six_corner_records(self):
        bench = Path(BENCH)
        tuning = load_tuning()
        record_ids = (
            "20261207-010914-d87033f", "20261207-010915-d87033f", "20261207-010916-d87033f",
            "20261207-012200-4ace1cb", "20261207-012201-4ace1cb", "20261207-012202-4ace1cb",
        )
        wall_seconds_per_point = []
        for record_id in record_ids:
            record = tuning.parse_record(bench / "records" / f"{record_id}.md")
            wall_seconds = float(record["wall"].removesuffix("s"))
            wall_seconds_per_point.append(wall_seconds / len(record["points"]))

        # The guide illustrates two or four busy decks across both jobs.
        low = 2 * min(wall_seconds_per_point)
        high = 4 * max(wall_seconds_per_point)
        estimate = f"{low:.1f} to {high:.1f} s per deck"
        self.assertIn(estimate, " ".join((bench / "README.md").read_text().split()))

    def test_the_pilot_extract_supports_the_timings_the_readme_sizes_jobs_from(self):
        bench = Path(BENCH)
        lines = (bench / "pilot/klt-sim-788c7fc84de3.tsv").read_text().splitlines()
        rows = [dict(zip(lines[0].split("\t"), line.split("\t"), strict=True)) for line in lines[1:]]
        self.assertEqual(
            sorted((r["load_code"], r["tail_current"], r["max_time_step_ps"]) for r in rows),
            sorted(product("4567", ("32u", "128u", "512u", "2048u"), ("3.125", "1.5625"))))
        self.assertEqual({(r["status"], r["timed_out"]) for r in rows}, {("pass", "false")})
        text = " ".join((bench / "README.md").read_text().split())
        for step, stated in (("3.125", "at the manifest's step took {} to {} s each"),
                             ("1.5625", "at half the step {} to {} s")):
            times = [float(r["elapsed_s"]) for r in rows if r["max_time_step_ps"] == step]
            self.assertIn(stated.format(f"{min(times):.2f}", f"{max(times):.2f}"), text)
        self.assertIn(f"{sum(float(r['elapsed_s']) for r in rows):.1f} s of deck time", text)

    def test_a_record_is_complete_when_it_holds_every_swept_point_once_at_one_pvt_point(self):
        tuning = load_tuning()
        scratch = SIM_DIR / BENCH / "_build"   # the harness's scratch root, absent in a fresh checkout
        scratch.mkdir(exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix="test-complete-", dir=scratch))
        self.addCleanup(shutil.rmtree, work, ignore_errors=True)
        axes = tuning.manifest_sweep()
        self.assertEqual((len(axes["load_code"]), len(axes["tail_current"]), axes["tail_current"][0]),
                         (32, 46, "8u"))
        every = [row(code, tail, 2.0e9) for code in range(32) for tail in axes["tail_current"]]

        def complete(rows, status="characterized"):
            path = work / "records/record.md"
            path.parent.mkdir(exist_ok=True)
            path.write_text(record_text(rows, status))
            record = tuning.parse_record(path)
            retain_compact_points(record)
            return tuning.complete(record)

        self.assertTrue(complete(every))
        self.assertFalse(complete(every[:-1]))                       # a point short of the grid
        self.assertFalse(complete(every + [every[0]]))               # a point twice
        self.assertFalse(complete(every, status="error"))            # a deck that failed
        two_points = [list(cells) for cells in every]
        two_points[5][:5] = ["`tt_-40c_3.63v_load_code-0_tail_current-8u`", "typical", "res_typical",
                             "-40", "3.63"]
        self.assertFalse(complete(two_points))                       # two PVT points in one record

    def test_the_committed_corner_tables_match_the_committed_records(self):
        tuning = load_tuning()
        records = sorted((SIM_DIR / BENCH / "records").glob("*.md"))
        if not records:
            self.skipTest("no record of the bench is committed yet")
        folder = SIM_DIR / BENCH / "tuning"
        committed = {path.name: path.read_text() for path in folder.glob("*.md")}
        by_id = {path.stem: tuning.parse_record(path) for path in records}
        base, checks = tuning.split_records(list(by_id.values()))
        historical = {
            "20261207-010915-d87033f__ff_res_min_-40c_3.63v.md":
                "09b049914ed138d00bda58185d24de63d2299f4c6c4d11bbcf2274ee20d67040",
            "20261207-012201-4ace1cb__ff_res_min_125c_3.63v.md":
                "6282ef4886db2664e2f79c66010cc21ae9d0a4b84d677e1588dc6d3231d10a02",
        }
        for name, digest in historical.items():
            self.assertEqual(sha256((folder / name).read_bytes()).hexdigest(), digest)
            del committed[name]
        expected = {}
        for record in base:
            for corner, text, _ in tuning.corner_documents(record):
                expected[tuning.corner_filename(record["id"], corner)] = text
        for full_id, half in checks.items():
            self.assertIn(f"{full_id}__vs__{half['id']}.md", committed)
        # A newer retry can supersede a comparison in the index. Its predecessor
        # is still an append-only document, reproducible from its two records.
        for path in folder.glob("*__vs__*.md"):
            full_id, half_id = path.stem.split("__vs__")
            full, half = by_id[full_id], by_id[half_id]
            self.assertEqual(tuning.split_records([full, half])[1], {full_id: half})
            expected[path.name] = tuning.step_document(full, half)
        self.assertEqual(committed, expected)


if __name__ == "__main__":
    unittest.main()
