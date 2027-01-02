#!/usr/bin/env python3
"""Unit tests for the device-stress bench: PDK ratings and sources, generated
per-device transient measurements (including start-up), spec checks, evidence
rendering, portable batch-deck composition, the device table a bench names
instead of carrying inline, and the coverage of every committed bench that
carries a stress block. No PDK and no ngspice required.

    python3 -m unittest sim/tests/test_stress.py -v
"""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

from _fixtures import ExperimentFixture, fake_pdk
from harness import cli, corners, evidence, report, runner, stress, testbench

RECORD_ID = "20260101-000000-abcdef0"


def stress_manifest(**overrides) -> dict:
    base = {
        "netlist": "x.spice",
        "claim": "every device stays within its PDK voltage and current ratings",
        "nominal_supply_v": 3.63,
        "supply_tolerance": 0.0,
        "temperatures_c": [-40, 25, 125],
        "corners": ["ff_res_min"],
        "options": ["savecurrents"],
        "analyses": ["tran 2.5p 30n 0 2.5p"],
        "stress": {
            "devices": [
                {
                    "name": "x1_xm1",
                    "model": "nfet_03v3",
                    "role": "stage 1 forward pair (in_p)",
                    "terminals": ["xvco.stage1_out_n", "xvco.stage2_out_n", "xvco.x1.net1", "0"],
                },
                {
                    "name": "xm_tail",
                    "model": "nfet_03v3",
                    "role": "loop tail bias mirror (diode)",
                    "terminals": ["tail_bias", "tail_bias", "0", "0"],
                },
                {
                    "name": "x1_xm9",
                    "model": "pfet_03v3",
                    "role": "stage 1 switched finger bit 0",
                    "terminals": ["xvco.x1.net3", "xvco.x1.net8", "vdd", "vdd"],
                },
                {
                    "name": "x1_xr1",
                    "model": "ppolyf_u_1k",
                    "role": "stage 1 loop load (out_n)",
                    "terminals": ["xvco.stage1_out_n", "xvco.x1.net3", "0"],
                    "width_um": 1.0,
                    "current_vector": "@r.xvco.x1.xr1.rt1[i]",
                },
            ]
        },
    }
    base.update(copy.deepcopy(overrides))
    return base


class RatingsTableTests(unittest.TestCase):
    def test_all_three_block_devices_have_documented_ratings_and_sources(self):
        for model in ("nfet_03v3", "pfet_03v3", "ppolyf_u_1k"):
            self.assertIn(model, stress.PDK_RATINGS)
            rating = stress.PDK_RATINGS[model]
            self.assertEqual(rating.voltage_max_v, 3.63)
            self.assertTrue(rating.sources, f"{model} must record PDK documentation sources")
            for src in rating.sources:
                self.assertTrue(src.document.strip())
                self.assertTrue(src.section.strip())
                self.assertTrue(src.url.startswith("https://"))
        self.assertEqual(stress.PDK_RATINGS["ppolyf_u_1k"].current_max_ma_per_um, 1.0)
        self.assertEqual(stress.PDK_RATINGS["nfet_03v3"].vdb_fwd_max_v, 0.0)
        self.assertEqual(stress.PDK_RATINGS["pfet_03v3"].vdb_fwd_max_v, 0.0)


class StressDeriveTests(ExperimentFixture):
    def test_generates_per_device_measurements_checks_and_evidence(self):
        tb = self.load(stress_manifest())

        # NMOS (ordinary)
        self.assertEqual(tb.measure["x1_xm1_vds"], "vecmax(abs(v(xvco.stage1_out_n) - v(xvco.x1.net1)))")
        self.assertEqual(tb.measure["x1_xm1_vgs"], "vecmax(abs(v(xvco.stage2_out_n) - v(xvco.x1.net1)))")
        self.assertEqual(tb.measure["x1_xm1_vgd"], "vecmax(abs(v(xvco.stage2_out_n) - v(xvco.stage1_out_n)))")
        self.assertEqual(tb.measure["x1_xm1_vdb"], "vecmax(abs(v(xvco.stage1_out_n)))")
        self.assertEqual(tb.measure["x1_xm1_vdb_fwd"], "vecmax(-v(xvco.stage1_out_n))")

        # NMOS (diode-connected: G == D, S == B == 0)
        self.assertEqual(tb.measure["xm_tail_vds"], "vecmax(abs(v(tail_bias)))")
        self.assertEqual(tb.measure["xm_tail_vgs"], "vecmax(abs(v(tail_bias)))")
        self.assertEqual(tb.measure["xm_tail_vgd"], "0")
        self.assertEqual(tb.measure["xm_tail_vdb"], "vecmax(abs(v(tail_bias)))")
        self.assertEqual(tb.measure["xm_tail_vdb_fwd"], "vecmax(-v(tail_bias))")

        # PMOS (forward bias is v(d) - v(b))
        self.assertEqual(tb.measure["x1_xm9_vds"], "vecmax(abs(v(xvco.x1.net3) - v(vdd)))")
        self.assertEqual(tb.measure["x1_xm9_vgs"], "vecmax(abs(v(xvco.x1.net8) - v(vdd)))")
        self.assertEqual(tb.measure["x1_xm9_vgd"], "vecmax(abs(v(xvco.x1.net8) - v(xvco.x1.net3)))")
        self.assertEqual(tb.measure["x1_xm9_vdb"], "vecmax(abs(v(xvco.x1.net3) - v(vdd)))")
        self.assertEqual(tb.measure["x1_xm9_vdb_fwd"], "vecmax(v(xvco.x1.net3) - v(vdd))")

        # Resistor (voltage across, terminal-to-substrate, and current density)
        self.assertEqual(tb.measure["x1_xr1_vres"], "vecmax(abs(v(xvco.stage1_out_n) - v(xvco.x1.net3)))")
        self.assertEqual(
            tb.measure["x1_xr1_vsub"],
            "max(vecmax(abs(v(xvco.stage1_out_n))), vecmax(abs(v(xvco.x1.net3))))",
        )
        self.assertEqual(tb.measure["x1_xr1_ires"], "vecmax(abs(@r.xvco.x1.xr1.rt1[i]))")

        # Rating checks populated automatically
        self.assertEqual(tb.checks["x1_xm1_vds"]["max"], 3.63)
        self.assertEqual(tb.checks["x1_xm1_vdb_fwd"]["max"], 1e-6)  # rating 0 + what a check resolves
        self.assertIn("forward bias <= 0.0 V", tb.checks["x1_xm1_vdb_fwd"]["description"])
        self.assertEqual(tb.checks["x1_xm9_vgs"]["max"], 3.63)
        self.assertEqual(tb.checks["x1_xm9_vdb_fwd"]["max"], stress.FORWARD_BIAS_TOLERANCE_V)
        self.assertEqual(tb.checks["x1_xr1_vres"]["max"], 3.63)
        self.assertEqual(tb.checks["x1_xr1_vsub"]["max"], 3.63)
        self.assertAlmostEqual(tb.checks["x1_xr1_ires"]["max"], 1e-3)

        # Evidence metadata populated
        self.assertTrue(tb.evidence.has_stress())
        self.assertIn("0 to 30 ns", tb.evidence.stress_window)
        self.assertIn("2.5 ps", tb.evidence.stress_max_timestep)
        self.assertEqual(tb.evidence.stress_device_count, 4)
        self.assertEqual(len(tb.evidence.stress_devices), 4)

    def test_both_body_junctions_and_gate_to_bulk_are_checked_on_extracted_nodes(self):
        for model, a, b in (("nfet_03v3", "body", "source"), ("pfet_03v3", "source", "body")):
            with self.subTest(model=model):
                dev = stress.StressDevice("xm1", model, "extracted", ("drain", "gate", "source", "body"),
                                          all_terminal_pairs=True)
                self.assertEqual(dev.measurements()["xm1_vgb"], "vecmax(abs(v(gate) - v(body)))")
                self.assertEqual(dev.measurements()["xm1_vsb"], "vecmax(abs(v(source) - v(body)))")
                self.assertEqual(dev.measurements()["xm1_vsb_fwd"], f"vecmax(v({a}) - v({b}))")
                self.assertEqual(dev.checks()["xm1_vgb"]["max"], 3.63)
                self.assertEqual(dev.checks()["xm1_vsb"]["max"], 3.63)
                self.assertEqual(dev.checks()["xm1_vsb_fwd"]["max"], stress.FORWARD_BIAS_TOLERANCE_V)

    def test_manifest_requests_complete_mos_coverage_explicitly(self):
        data = stress_manifest()
        data["stress"]["mos_coverage"] = "all_terminal_pairs"
        tb = self.load(data)
        self.assertEqual(tb.measure["xm_tail_vsb_fwd"], "0")
        self.assertEqual(tb.measure["x1_xm1_vgb"], "vecmax(abs(v(xvco.stage2_out_n)))")
        self.assertEqual(tb.checks["x1_xm9_vsb_fwd"]["max"], stress.FORWARD_BIAS_TOLERANCE_V)
        data["stress"]["mos_coverage"] = "all_terminals"
        with self.assertRaisesRegex(stress.StressManifestError, "mos_coverage"):
            self.load(data)

    def test_composes_cleanly_with_oscillator_block_in_same_manifest(self):
        data = stress_manifest(
            oscillator={
                "t_start": "10n",
                "t_stop": "30n",
                "cycles": 30,
                "outputs": {"clk02": ["clk_0", "clk_2"]},
            }
        )
        tb = self.load(data)
        self.assertIn("clk02_freq", tb.measure)
        self.assertIn("x1_xm1_vds", tb.measure)
        self.assertTrue(tb.evidence.has_oscillator())
        self.assertTrue(tb.evidence.has_stress())

    def test_refuses_tran_that_skips_startup(self):
        data = stress_manifest(analyses=["tran 2.5p 30n 5n 2.5p"])
        with self.assertRaisesRegex(stress.StressManifestError, "tstart"):
            self.load(data)

    def test_refuses_unknown_device_model(self):
        data = stress_manifest()
        data["stress"]["devices"][0]["model"] = "nfet_06v0"
        with self.assertRaisesRegex(stress.StressManifestError, "nfet_06v0"):
            self.load(data)

    def test_refuses_wrong_terminal_count(self):
        data = stress_manifest()
        data["stress"]["devices"][0]["terminals"] = ["d", "g", "s"]
        with self.assertRaisesRegex(stress.StressManifestError, "4"):
            self.load(data)

    def test_refuses_duplicate_device_name(self):
        data = stress_manifest()
        data["stress"]["devices"].append(copy.deepcopy(data["stress"]["devices"][0]))
        with self.assertRaisesRegex(stress.StressManifestError, "duplicate|twice"):
            self.load(data)

    def test_refuses_redefining_generated_check_or_measurement(self):
        data = stress_manifest(checks={"x1_xm1_vds": {"max": 5.0}})
        with self.assertRaisesRegex(stress.StressManifestError, "x1_xm1_vds"):
            self.load(data)

        data2 = stress_manifest(measure={"x1_xm1_vds": "0"})
        with self.assertRaisesRegex(stress.StressManifestError, "x1_xm1_vds"):
            self.load(data2)

    def test_refuses_restating_a_generated_evidence_field_in_its_words(self):
        data = stress_manifest(evidence={"stress_window": "0 to 1 ns"})
        with self.assertRaisesRegex(
            stress.StressManifestError,
            r": 'evidence' restates generated stress field\(s\) stress_window$",
        ):
            self.load(data)
        data2 = stress_manifest(evidence={"stress_window": "0 to 1 ns", "stress_device_count": 1})
        with self.assertRaisesRegex(
            stress.StressManifestError, r"field\(s\) stress_device_count, stress_window$"
        ):
            self.load(data2)

    def test_refuses_current_vector_without_savecurrents_or_width(self):
        data = stress_manifest(options=[])
        with self.assertRaisesRegex(stress.StressManifestError, "savecurrents"):
            self.load(data)

        data2 = stress_manifest()
        del data2["stress"]["devices"][3]["width_um"]
        with self.assertRaisesRegex(stress.StressManifestError, "width_um"):
            self.load(data2)

    def test_devices_of_another_shape_is_refused(self):
        for bad in (None, 7, [], {}):
            data = stress_manifest()
            data["stress"]["devices"] = bad
            with self.subTest(bad=bad), self.assertRaisesRegex(
                stress.StressManifestError, "must be a non-empty JSON array, or name a JSON file"
            ):
                self.load(data)


class StressDeviceTableTests(ExperimentFixture):
    """``stress.devices`` naming a committed JSON file instead of carrying the
    array inline (issue #27): its entries derive exactly what the inline form
    does, the file is captured, frozen and hashed like a ``dut`` file, and a
    refusal names the file it is in."""

    TABLE = "design/netlist/dut.devices.json"

    def write_table(self, text: str) -> Path:
        return self.write(self.TABLE, text, under_testbench=False)

    def filed(self, entry: str = TABLE) -> dict:
        """A stress manifest whose ``devices`` names ``entry``."""
        data = stress_manifest()
        data["stress"]["devices"] = entry
        return data

    def test_the_file_form_derives_what_the_inline_form_does(self):
        inline = stress_manifest()
        self.write_table(json.dumps(inline["stress"]["devices"], indent=1))
        expected = self.load(inline)
        tb = self.load(self.filed())
        self.assertEqual(expected.inputs, ())
        self.assertEqual(tb.measure, expected.measure)
        self.assertEqual(tb.checks, expected.checks)
        self.assertEqual(tb.evidence.as_dict(), expected.evidence.as_dict())
        pdk = fake_pdk(self.root / "pdk")
        point = corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63)
        deck = runner.compose_deck(tb, pdk, point)
        self.assertEqual(deck, runner.compose_deck(expected, pdk, point))
        self.assertNotIn("devices.json", deck)  # the table is never part of the deck

    def test_the_table_is_captured_provenanced_and_frozen_like_a_dut_file(self):
        self.write_table(json.dumps(stress_manifest()["stress"]["devices"], indent=1))
        tb = self.load(self.filed())
        table = self.root / self.TABLE
        self.assertEqual(tb.inputs, (testbench.InputFile(table, table.read_bytes()),))
        prov = tb.provenance()
        self.assertEqual(
            prov["inputs"],
            [{"path": self.TABLE, "sha256": hashlib.sha256(table.read_bytes()).hexdigest()}],
        )
        self.assertNotIn("frozen_inputs", prov)
        self.assertNotIn("inputs", self.load(stress_manifest()).provenance())  # the inline form
        frozen = testbench.freeze(tb, tb.experiment_dir / "frozen")
        self.assertEqual(sorted(p.name for p in frozen.iterdir()),
                         ["dut.devices.json", "tb.json", "x.spice"])
        self.assertEqual((frozen / "dut.devices.json").read_bytes(), table.read_bytes())
        self.assertEqual(tb.provenance()["frozen_inputs"], ["frozen/dut.devices.json"])

    def test_each_malformed_table_reference_is_refused_with_its_reason(self):
        self.write_table(json.dumps(stress_manifest()["stress"]["devices"]))
        cases = {
            "missing file": ("design/netlist/none.json", "does not name a file"),
            "directory": ("design/netlist", "does not name a file"),
            "absolute": ("/etc/passwd", "repository-relative"),
            "escapes": ("../outside.json", "escapes the repository"),
            "blank": ("  ", "non-blank string"),
        }
        for label, (entry, message) in cases.items():
            with self.subTest(case=label), self.assertRaisesRegex(stress.StressManifestError, message):
                self.load(self.filed(entry))

    def test_the_table_must_be_valid_json_holding_a_non_empty_array(self):
        cases = (
            ("not json", "{", "not valid JSON"),
            ("duplicate key", '[{"name": "a", "name": "b"}]',
             "not valid JSON.*duplicate JSON object key 'name'"),
            ("nan", '[{"width_um": NaN}]', "not valid JSON.*non-finite JSON constant NaN"),
            ("object", "{}", "non-empty array.*got dict"),
            ("empty array", "[]", "non-empty array.*got list"),
            ("string", '"x"', "non-empty array.*got str"),
        )
        for label, text, message in cases:
            with self.subTest(case=label):
                self.write_table(text)
                with self.assertRaisesRegex(stress.StressManifestError, message) as caught:
                    self.load(self.filed())
                # the manifest, the key and the file it named
                self.assertIn(f"{self.tb_dir / 'tb.json'}: 'stress.devices'", str(caught.exception))
                self.assertIn(repr(self.TABLE), str(caught.exception))

    def test_an_entry_of_the_table_is_validated_as_an_inline_one_and_names_the_file(self):
        devices = copy.deepcopy(stress_manifest()["stress"]["devices"])
        devices[0]["model"] = "nfet_06v0"
        self.write_table(json.dumps(devices))
        with self.assertRaisesRegex(stress.StressManifestError, "nfet_06v0") as caught:
            self.load(self.filed())
        message = str(caught.exception)
        self.assertIn(f"{self.root / self.TABLE}: 'stress.devices[0]'.model", message)
        self.assertNotIn(str(self.tb_dir / "tb.json"), message)


class LoadedDeviceGroupingTests(ExperimentFixture):
    """Compact grouping reads the devices the load validated (issue #137): a
    live file edited after the freeze cannot make a compact reading disagree
    with the frozen table and the provenance hash beside it."""

    TABLE = "design/netlist/dut.devices.json"
    POINT = "ff_res_min_25c_3.63v"
    FORMS = ("inline", "file")

    def bench(self, form):
        """Load the bench with its devices in the manifest or in the table file."""
        data = stress_manifest(temperatures_c=[25])
        if form == "file":
            self.write(self.TABLE, json.dumps(data["stress"]["devices"], indent=1), under_testbench=False)
            data["stress"]["devices"] = self.TABLE
        return self.load(data)

    def source(self, form):
        return self.root / self.TABLE if form == "file" else self.tb_dir / "tb.json"

    def turn_xm1_into_a_pmos(self, form):
        path = self.source(form)
        document = json.loads(path.read_text())
        devices = document if form == "file" else document["stress"]["devices"]
        self.assertEqual((devices[0]["name"], devices[0]["model"]), ("x1_xm1", "nfet_03v3"))
        devices[0]["model"] = "pfet_03v3"
        path.write_text(json.dumps(document))

    def log(self, tb):
        values = {name: 0.0 for name in tb.measure} | {"x1_xm1_vds": 2.1, "x1_xm9_vds": 0.5}
        return (f"Circuit: * {tb.name} @ {self.POINT} --\n{runner.TRAN_ECHO}{tb.analyses[0]}\n"
                + "".join(f"m_{name} = {value}\n" for name, value in values.items()))

    def assert_original_grouping(self, text):
        self.assertIn("s_nfet_03v3_vds = 2.1 x1_xm1\n", text)
        self.assertIn("s_pfet_03v3_vds = 0.5 x1_xm9\n", text)

    def test_an_edit_after_the_freeze_does_not_change_the_groups_of_the_loaded_bench(self):
        for form in self.FORMS:
            with self.subTest(form=form):
                tb = self.bench(form)
                source, original = self.source(form), self.source(form).read_bytes()
                frozen = testbench.freeze(tb, tb.experiment_dir / f"frozen-{form}")
                self.turn_xm1_into_a_pmos(form)
                self.assertNotEqual(source.read_bytes(), original)

                groups = stress.bench_groups(tb)
                self.assertEqual(groups["x1_xm1_vds"], ("nfet_03v3", "vds"))
                self.assert_original_grouping(runner.compact_block(self.POINT, self.log(tb), groups))

                self.assertEqual((frozen / source.name).read_bytes(), original)
                prov = tb.provenance()
                digest = prov["inputs"][0]["sha256"] if form == "file" else prov["manifest_sha256"]
                self.assertEqual(digest, hashlib.sha256(original).hexdigest())

                fresh = stress.bench_groups(cli.load(self.tb_dir))
                self.assertEqual(fresh["x1_xm1_vds"], ("pfet_03v3", "vds"))

    def test_grouping_a_loaded_bench_neither_parses_nor_reads_again(self):
        for form in self.FORMS:
            with self.subTest(form=form):
                tb = self.bench(form)
                self.source(form).unlink()
                with mock.patch.object(stress, "parse_stress", side_effect=AssertionError("parsed again")), \
                        mock.patch.object(Path, "read_bytes", side_effect=AssertionError("read again")), \
                        mock.patch.object(Path, "read_text", side_effect=AssertionError("read again")):
                    groups = stress.bench_groups(tb)
                self.assertEqual(set(groups), set(tb.measure))

    def test_the_row_3_compact_reader_expands_by_the_loaded_devices(self):
        sys.path.insert(0, str(SIM_DIR / "top-frequency-row3"))
        import qualify  # noqa: PLC0415
        record = ("# r\n\n## Raw evidence\n\nEvery one of the 1 points has status `ok`; "
                  "none is listed here.\n")
        for form in self.FORMS:
            with self.subTest(form=form):
                tb = self.bench(form)
                body = runner.compact_block(self.POINT, self.log(tb), stress.bench_groups(tb))
                self.turn_xm1_into_a_pmos(form)
                values = qualify.read_compact(tb, record, body, tb.analyses[0])[self.POINT]
                self.assertEqual((values["x1_xm1_vds"], values["xm_tail_vds"]), (2.1, 2.1))
                self.assertEqual(values["x1_xm9_vds"], 0.5)

    def record_compact(self, backend, results, *, between=lambda tb: None):
        """``run --evidence-form compact`` on a stubbed toolchain, ``between``
        called once the inputs are frozen. Returns the exit code, stderr and
        the two worker backends' mocks."""
        freeze = cli._freeze_inputs

        def freeze_then(tb, destination):
            frozen = freeze(tb, destination)
            between(tb)
            return frozen

        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(cli, "_resolve_pdk", return_value=fake_pdk(self.root / "pdk")), \
                mock.patch.object(cli, "_sections_ok", return_value=True), \
                mock.patch.object(cli, "_toolchain_preflight", return_value=("ngspice-47", {})), \
                mock.patch.object(cli, "_freeze_inputs", freeze_then), \
                mock.patch.object(cli, "run_grid", side_effect=results) as local, \
                mock.patch.object(cli, "run_grid_batch", side_effect=results) as batch, \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["run", str(self.tb_dir), "--subset-reason", "unit test", "--backend", backend,
                             "--evidence-form", "compact", "--workdir", str(self.root / "scratch")])
        return code, err.getvalue(), local, batch

    def test_a_recorded_compact_run_groups_by_the_frozen_devices_on_either_backend(self):
        def results(tb, pdk, points, workdir, **_):
            point, = points
            self.assertEqual(point.corner_id, self.POINT)
            log = Path(workdir) / f"{self.POINT}.log"
            log.write_text(self.log(tb))
            return [runner.PointResult(point=point, status="ok", log=log.name, log_path=log,
                                       measurements=runner.parse_measurements(log.read_text()))]

        for form in self.FORMS:
            for backend in ("local", "batch"):
                with self.subTest(form=form, backend=backend):
                    self.bench(form)
                    original = self.source(form).read_bytes()
                    before = set(self.root.glob("sim/*/corners/*"))
                    code, err, _, _ = self.record_compact(
                        backend, results, between=lambda tb: self.turn_xm1_into_a_pmos(form))
                    self.assertEqual(code, 0, err)
                    bundle, = set(self.root.glob("sim/*/corners/*")) - before
                    self.assert_original_grouping((bundle / report.COMPACT_FILENAME).read_text())
                    self.assertEqual((bundle / "frozen" / self.source(form).name).read_bytes(), original)

    def test_a_check_the_form_cannot_reduce_stops_the_run_before_either_backend(self):
        def unsupported(tb):
            tb.checks["x1_xm1_vds"] = {"min": 0.1, "description": "x"}

        for backend in ("local", "batch"):
            with self.subTest(backend=backend):
                self.bench("inline")
                code, err, local, batch = self.record_compact(backend, None, between=unsupported)
                self.assertEqual(code, 2)
                self.assertIn("check on x1_xm1_vds is a min check", err)
                local.assert_not_called()
                batch.assert_not_called()


class StressEvidenceAndRenderingTests(ExperimentFixture):
    def setUp(self):
        super().setUp()
        self.pdk = fake_pdk(self.root / "pdk")

    def _sample_measurements(self, *, vgs_pfet=3.63, vds_nmos=2.1, ires=0.8e-3) -> dict[str, float]:
        return {
            "x1_xm1_vds": vds_nmos,
            "x1_xm1_vgs": 1.9,
            "x1_xm1_vgd": 1.6,
            "x1_xm1_vdb": 2.9,
            "x1_xm1_vdb_fwd": -0.4,
            "xm_tail_vds": 1.1,
            "xm_tail_vgs": 1.1,
            "xm_tail_vgd": 0.0,
            "xm_tail_vdb": 1.1,
            "xm_tail_vdb_fwd": -1.0,
            "x1_xm9_vds": 0.5,
            "x1_xm9_vgs": vgs_pfet,
            "x1_xm9_vgd": 3.2,
            "x1_xm9_vdb": 0.5,
            "x1_xm9_vdb_fwd": -0.3,
            "x1_xr1_vres": 2.4,
            "x1_xr1_vsub": 3.2,
            "x1_xr1_ires": ires,
        }

    def test_renders_ratings_sources_and_per_device_table_pass(self):
        tb = self.load(stress_manifest())
        pts = [
            corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63),
            corners.PvtPoint(corners.CORNERS["ff_res_min"], 125.0, 3.63),
        ]
        res = [
            runner.PointResult(point=pts[0], status="ok", measurements=self._sample_measurements(vds_nmos=2.1)),
            runner.PointResult(point=pts[1], status="ok", measurements=self._sample_measurements(vds_nmos=2.3)),
        ]
        rec = report.build_record(
            tb, self.pdk, pts, res, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
            subset_reason="single corner stress check",
        )
        self.assertEqual(rec["status"], "pass")
        md = report.render_markdown(rec)
        self.assertIn("## Device ratings and PDK sources", md)
        self.assertIn("14.1.4.2", md)
        self.assertIn("HRES.11", md)
        self.assertIn("## Per-device worst-case stress", md)
        self.assertIn("`x1_xm1`", md)
        self.assertIn("`x1_xm9`", md)
        self.assertIn("`x1_xr1`", md)
        self.assertIn("2.3", md)
        self.assertIn("3.63", md)
        self.assertIn("| PASS |", md)
        # No unescaped pipes breaking Markdown table cells in Device ratings table
        for line in md.splitlines():
            if line.startswith("| `nfet_03v3` |"):
                self.assertIn("\\|Vds\\|", line)
                self.assertNotIn(" |Vds|", line)

    def test_per_device_worst_at_skips_a_failed_point_and_keeps_the_first_tie(self):
        tb = self.load(stress_manifest())
        pts = [corners.PvtPoint(corners.CORNERS["ff_res_min"], temp, 3.63)
               for temp in (-40.0, 25.0, 125.0)]
        res = [
            runner.PointResult(point=pts[0], status="failed",
                               measurements=self._sample_measurements(vds_nmos=7.0)),
            runner.PointResult(point=pts[1], status="ok",
                               measurements=self._sample_measurements(vds_nmos=3.2)),
            runner.PointResult(point=pts[2], status="ok",
                               measurements=self._sample_measurements(vds_nmos=3.2)),
        ]
        rec = report.build_record(
            tb, self.pdk, pts, res, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
            subset_reason="single corner stress check",
        )
        md = report.render_markdown(rec)
        row = next(line for line in md.splitlines() if line.startswith("| `x1_xm1` |"))
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        self.assertEqual(cells[3], "3.2")
        self.assertEqual(cells[-2:], ["`ff_res_min_25c_3.63v`", "PASS"])
        self.assertEqual(rec["summary"]["x1_xm1_vds"]["max_at"], "ff_res_min_25c_3.63v")

    def test_per_device_table_shows_na_and_error_with_no_successful_point(self):
        tb = self.load(stress_manifest())
        pts = [corners.PvtPoint(corners.CORNERS["ff_res_min"], temp, 3.63)
               for temp in (-40.0, 25.0, 125.0)]
        res = [
            runner.PointResult(point=pt, status="failed",
                               measurements=self._sample_measurements(vds_nmos=7.0))
            for pt in pts
        ]
        rec = report.build_record(
            tb, self.pdk, pts, res, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
            subset_reason="single corner stress check",
        )
        self.assertEqual(rec["status"], "error")
        md = report.render_markdown(rec)
        mos = next(line for line in md.splitlines() if line.startswith("| `x1_xm1` |"))
        cells = [cell.strip() for cell in mos.strip("|").split("|")]
        self.assertEqual(cells[3:8], ["n/a"] * 5)
        self.assertEqual(cells[-3:], ["n/a", "n/a", "ERROR"])
        resistor = next(line for line in md.splitlines() if line.startswith("| `x1_xr1` |"))
        cells = [cell.strip() for cell in resistor.strip("|").split("|")]
        self.assertEqual(cells[3:6], ["n/a"] * 3)
        self.assertEqual(cells[-3:], ["n/a", "n/a", "ERROR"])

    def test_corner_table_pins_its_header_and_worst_across_devices_rows(self):
        tb = self.load(stress_manifest())
        pts = [
            corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63),
            corners.PvtPoint(corners.CORNERS["ff_res_min"], 125.0, 3.63),
        ]
        res = [
            runner.PointResult(point=pts[0], status="ok", measurements=self._sample_measurements(vds_nmos=2.1)),
            runner.PointResult(point=pts[1], status="ok", measurements=self._sample_measurements(vds_nmos=2.3)),
        ]
        rec = report.build_record(
            tb, self.pdk, pts, res, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
            subset_reason="single corner stress check",
        )
        md = report.render_markdown(rec)
        header = "  | corner-id | mos | resistor | temp (C) | supply (V) | max \\|Vds\\| (V) | " \
                 "max \\|Vgs\\| (V) | max \\|Vgd\\| (V) | max \\|Vdb\\| (V) | max Vdb_fwd (V) | " \
                 "max \\|Vres\\| (V) | max \\|Ires\\| (mA) | verdict |"
        self.assertIn(header, md)
        self.assertIn("  | `ff_res_min_-40c_3.63v` | ff | res_ff | -40 | 3.63 | 2.1 | 3.63 | 3.2 | "
                      "2.9 | -0.3 | 2.4 | 0.8 | PASS |", md)
        self.assertIn("  | `ff_res_min_125c_3.63v` | ff | res_ff | 125 | 3.63 | 2.3 | 3.63 | 3.2 | "
                      "2.9 | -0.3 | 2.4 | 0.8 | PASS |", md)

    def test_renders_failing_device_when_rating_exceeded(self):
        tb = self.load(stress_manifest())
        pt = corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63)
        res = [
            runner.PointResult(
                point=pt,
                status="ok",
                measurements=self._sample_measurements(vgs_pfet=3.75, ires=1.15e-3),
            )
        ]
        rec = report.build_record(
            tb, self.pdk, [pt], res, "ngspice-47 : test", self.root,
            RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
            subset_reason="single corner stress check",
        )
        self.assertEqual(rec["status"], "fail")
        md = report.render_markdown(rec)
        self.assertIn("**FAIL**", md)
        self.assertIn("3.75", md)
        self.assertIn("FAIL", md)

    def test_body_excursions_are_visible_in_point_and_device_verdicts(self):
        manifest = stress_manifest()
        manifest["stress"]["mos_coverage"] = "all_terminal_pairs"
        tb = self.load(manifest)
        point = corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63)
        values = dict.fromkeys(tb.measure, 0.0)
        values.update(x1_xm9_vgb=3.63005, x1_xm9_vsb_fwd=0.002)
        result = runner.PointResult(point=point, status="ok", measurements=values)
        rec = report.build_record(tb, self.pdk, [point], [result], "ngspice-47 : test", self.root,
                                  RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0, subset_reason="body coverage")
        self.assertEqual(rec["status"], "fail")
        md = report.render_markdown(rec)
        device_row = next(line for line in md.splitlines() if line.startswith("| `x1_xm9` |"))
        self.assertIn("3.63005", device_row)
        self.assertIn("FAIL (V, fwd)", device_row)
        point_row = next(line for line in md.splitlines() if line.lstrip().startswith("| `ff_res_min_-40c"))
        self.assertIn("x1_xm9_vgb", point_row)
        self.assertIn("x1_xm9_vsb_fwd", point_row)

    def test_stress_record_citation_renders_on_evidence(self):
        ext = evidence.OscillatorExtensions(
            stress_record="sim/device-stress-pfet-fingers/records/20260101-000000-abcdef0.md",
        )
        ext.validate()
        self.assertIn(
            "- **Stress record**: `sim/device-stress-pfet-fingers/records/20260101-000000-abcdef0.md`",
            ext.render_lines(),
        )

    def test_the_record_names_the_device_table_file_and_its_retained_copy(self):
        self.write("design/netlist/dut.devices.json", json.dumps(stress_manifest()["stress"]["devices"]),
                   under_testbench=False)
        pt = corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63)

        def record(tb, where):
            testbench.freeze(tb, tb.experiment_dir / where)
            return report.render_markdown(report.build_record(
                tb, self.pdk, [pt],
                [runner.PointResult(point=pt, status="ok", measurements=self._sample_measurements())],
                "ngspice-47 : test", self.root,
                RECORD_ID, "2026-01-01T00:00:00+00:00", 1.0,
                subset_reason="single corner stress check",
            ))

        filed = stress_manifest()
        filed["stress"]["devices"] = "design/netlist/dut.devices.json"
        tb = self.load(filed)
        md = record(tb, "frozen-filed")
        self.assertIn(f"- **Input file**: `design/netlist/dut.devices.json` "
                      f"(sha256 `{tb.input_sha256()[0]}`)", md)
        self.assertIn("- **Retained input file(s)**: `frozen-filed/dut.devices.json`", md)
        self.assertIn("derived from `stress.devices`", md)
        self.assertNotIn("Input file", record(self.load(stress_manifest()), "frozen-inline"))


class PortableBatchDeckTests(ExperimentFixture):
    def test_compose_deck_portable_pdk_and_staged_inputs(self):
        pdk = fake_pdk(self.root / "gf180mcuD")
        data = stress_manifest(dut=["design/netlist/fake_dut.spice"])
        tb = self.load(data)
        pt = corners.PvtPoint(corners.CORNERS["ff_res_min"], -40.0, 3.63)
        deck = runner.compose_deck(tb, pdk, pt, portable_pdk=True, staged_inputs=True)
        self.assertIn('.include "$PDK_ROOT/gf180mcuD/libs.tech/ngspice/design.ngspice"', deck)
        self.assertIn('.lib "$PDK_ROOT/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" ff', deck)
        self.assertIn('.lib "$PDK_ROOT/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" res_ff', deck)
        self.assertIn('.include "fake_dut.spice"', deck)
        self.assertIn('.include "x.spice"', deck)
        self.assertNotIn(str(self.root), deck)


class CommittedBenchCoverageTests(unittest.TestCase):
    """Every bench that carries a ``stress`` block names the device table of
    its DUT netlist, and that table monitors every device of the netlist (both
    stages) plus the two bias mirrors -- each with the model and the terminals
    the netlist and the fragment wire it with, under the hierarchical names a
    composed deck gives them. One table per DUT is read by every bench of that
    DUT, so this one check guards what no copy of the table could."""

    #: slug -> (DUT netlist, monitored device count). The extracted tile's
    #: table is the manifest's own (``layout/extract_upstream.py
    #: --stress-block`` writes it); the schematic benches name a table file
    #: beside their netlist.
    EXPECTED = {
        "top-frequency-rev2": ("layout/fingered-core/vco_core_fingered.extracted.spice", 172),
        "top-frequency-row3": ("layout/row3-core/vco_core_fingered.extracted.spice", 106),
        "tuning-slope-row5": ("layout/row3-core/vco_core_fingered.extracted.spice", 106),
        "tuning-slope-row5-long": ("layout/row3-core/vco_core_fingered.extracted.spice", 106),
        "tuning-slope-row5-xlong": ("layout/row3-core/vco_core_fingered.extracted.spice", 106),
        "tuning-slope-row5-settle": ("layout/row3-core/vco_core_fingered.extracted.spice", 106),
        "device-stress-pfet-fingers": ("design/netlist/vco_core_pfet_fingers.spice", 46),
        "upstream-typical-point": ("design/netlist/vco_core_pfet_fingers.spice", 46),
        "startup-no-kick": ("design/netlist/vco_core_pfet_fingers.spice", 46),
        "max-frequency-pfet-fingers": ("design/netlist/vco_core_pfet_fingers.spice", 46),
        "coarse-code-continuity": ("design/netlist/vco_core_pfet_fingers.spice", 46),
        "device-stress-supply-load": ("design/netlist/vco_core_supply_load.spice", 26),
        "max-frequency-supply-load": ("design/netlist/vco_core_supply_load.spice", 26),
        "max-frequency-extracted": ("layout/upstream-extraction/tt_um_mcml_vco.extracted.spice", 68),
        "max-frequency-joined": ("layout/joined-loop-nodes/tt_um_mcml_vco.extracted.spice", 68),
        "quadrature-supply-load": ("design/netlist/vco_core_supply_load.spice", 26),
        "quadrature-mismatch-supply-load": ("design/netlist/vco_core_supply_load.spice", 26),
        "quadrature-joined": ("layout/joined-loop-nodes/tt_um_mcml_vco.extracted.spice", 68),
        "max-frequency-fingered-recentred": ("layout/fingered-core/vco_core_fingered.extracted.spice", 172),
        "max-frequency-fingered-recentred-fine": (
            "layout/fingered-core/vco_core_fingered.extracted.spice", 172),
        "max-frequency-fingered-recentred-high-codes": (
            "layout/fingered-core/vco_core_fingered.extracted.spice", 172),
    }
    #: A flat, extracted DUT with the bias mirrors outside it: its ports are
    #: the bench's nodes, and its table is a file beside the layout.
    EXTRACTED_EXTERNAL_MIRRORS = (
        "top-frequency-row3", "tuning-slope-row5", "tuning-slope-row5-long", "tuning-slope-row5-xlong",
        "tuning-slope-row5-settle",
        "top-frequency-rev2",
        "max-frequency-fingered-recentred", "max-frequency-fingered-recentred-fine",
        "max-frequency-fingered-recentred-high-codes")
    #: The benches on a flat, extracted DUT: its devices sit directly in the
    #: DUT's subcircuit and are wired to the bench's instance of it.
    EXTRACTED = ("max-frequency-extracted", "max-frequency-joined", "quadrature-joined")
    #: The device models an extracted DUT's cards name, as its cards spell them.
    MODELS = ("nfet_03v3", "pfet_03v3", "ppolyf_u_1k")

    def test_every_bench_that_carries_a_stress_block_is_checked_here(self):
        carrying = {
            path.parents[1].name: json.loads(path.read_text())["dut"][0]
            for path in sorted(SIM_DIR.glob("*/testbench/tb.json"))
            if "stress" in json.loads(path.read_text())
        }
        self.assertEqual(carrying, {slug: dut for slug, (dut, _) in self.EXPECTED.items()})

    def test_every_bench_monitors_every_netlist_device_with_its_own_terminals(self):
        from harness import cli

        tables: dict[str, bytes] = {}
        for slug, (dut, expected_count) in self.EXPECTED.items():
            with self.subTest(bench=slug):
                tb = cli.load(SIM_DIR / slug)
                self.assertEqual(tb.evidence.stress_device_count, expected_count)
                monitored = {
                    d["name"]: (d["model"], tuple(d["terminals"])) for d in tb.evidence.stress_devices
                }
                stem = Path(dut).stem
                if slug in self.EXTRACTED_EXTERNAL_MIRRORS:
                    self.assertEqual(
                        [tb.repo_rel(source.path) for source in tb.inputs],
                        [str(Path(dut).with_name("vco_core_fingered.devices.json"))],
                    )
                    self.assertEqual(monitored, self._ported_devices(tb), f"device coverage mismatch in {slug}")
                    continue
                if slug in self.EXTRACTED:
                    # No table file to share: one bench reads this DUT. Its
                    # table is held to the netlist here, and to what
                    # layout/extract_upstream.py derives from the netlist in
                    # that bench's own test module.
                    self.assertEqual([tb.repo_rel(source.path) for source in tb.inputs], [])
                    self.assertEqual(monitored, self._flat_devices(tb), f"device coverage mismatch in {slug}")
                    continue
                # The block names the DUT's one table file; every bench of a
                # DUT reads the same bytes.
                self.assertEqual(
                    [tb.repo_rel(source.path) for source in tb.inputs],
                    [f"design/netlist/{stem}.devices.json"],
                )
                self.assertEqual(tb.inputs[0].data, tables.setdefault(stem, tb.inputs[0].data))
                self.assertEqual(
                    monitored, self._wired_devices(tb), f"device coverage mismatch in {slug}"
                )
                for stage in ("x1", "x2"):
                    for inst in ("xr1", "xr2", "xr3", "xr4"):
                        if f"{stage}_{inst}" in monitored:
                            self.assertEqual(
                                tb.measure[f"{stage}_{inst}_ires"],
                                f"vecmax(abs(@r.xvco.{stage}.{inst}.rt1[i]))",
                            )

    @staticmethod
    def _subckt(text: str, name: str, kinds: tuple[str, ...]) -> tuple[list[str], list[list[str]]]:
        """``(ports, cards)`` of ``.subckt name`` in a lower-cased netlist: the
        ports as the ``.subckt`` line names them, and the tokens of every card
        in its body whose first token starts with one of ``kinds``."""
        lines = text.splitlines()
        head = next(i for i, line in enumerate(lines) if line.split()[:2] == [".subckt", name])
        ports = []
        for token in lines[head].split()[2:]:
            if token == "params:":
                break
            ports.append(token)
        cards = []
        for line in lines[head + 1:]:
            tokens = line.split()
            if not tokens or tokens[0].startswith("*"):
                continue
            if tokens[0] == ".ends":
                break
            if tokens[0].startswith(kinds):
                cards.append(tokens)
        return ports, cards

    def _flat_devices(self, tb) -> dict[str, tuple[str, tuple[str, ...]]]:
        """``name -> (model, terminals)`` for every device of a flat, extracted
        DUT, read off its one subcircuit in the netlist's own spelling: each
        device card's nodes, under the lower-cased instance the fragment
        gives the DUT, in the card's terminal order."""
        dut = tb.captured_dut()[0].decode("utf-8")
        heads = [i for i, line in enumerate(dut.splitlines())
                 if line.split()[:1] and line.split()[0].upper() == ".SUBCKT"]
        self.assertEqual(len(heads), 1, heads)
        tokens = dut.splitlines()[heads[0]].split()
        name = tokens[1]
        instance = next(
            row[0].lower() for row in map(str.split, tb.captured_netlist().decode("utf-8").splitlines())
            if row and row[-1].lower() == name.lower()
        )
        wired = {}
        for line in dut.splitlines()[heads[0] + 1:]:
            card = line.split()
            if card and card[0].upper() == ".ENDS":
                break
            if not card or not card[0].startswith("X"):
                continue
            model = next((i for i, token in enumerate(card) if token in self.MODELS), None)
            self.assertIsNotNone(model, line)
            wired[card[0].lower()] = (
                card[model], tuple(f"{instance}.{node}" for node in card[1:model]),
            )
        return wired

    def _ported_devices(self, tb) -> dict[str, tuple[str, tuple[str, ...]]]:
        """:meth:`_flat_devices`, with a DUT port under the node the fragment's
        ``xvco`` card gives it, plus the two diode-connected bias mirrors."""
        dut = tb.captured_dut()[0].decode("utf-8").lower()
        ports = next(line.split()[2:] for line in dut.splitlines() if line.startswith(".subckt"))
        instance = next(
            line.split() for line in tb.captured_netlist().decode("utf-8").lower().splitlines()
            if line.startswith("xvco ")
        )
        given = {f"xvco.{port}": node for port, node in zip(ports, instance[1:-1], strict=True)}
        wired = {
            name: (model, tuple(given.get(n.lower(), n.lower()) for n in nodes))
            for name, (model, nodes) in (
                (k, (v[0].lower(), v[1])) for k, v in self._flat_devices(tb).items()
            )
        }
        for name, node in (("xm_tail", "tail_bias"), ("xm_takeoff_tail", "takeoff_tail_bias")):
            wired[name] = ("nfet_03v3", (node, node, "0", "0"))
        return wired

    def _wired_devices(self, tb) -> dict[str, tuple[str, tuple[str, ...]]]:
        """``name -> (model, terminals)`` for every device of the bench's DUT
        ring and its two bias mirrors, read off the committed netlist and the
        fragment: a segment port becomes the node the stage instance gives it,
        which becomes the node the ring instance ``xvco`` gives it when it is
        a ring port, else ``xvco.<node>``; a segment-internal node is
        ``xvco.<stage>.<node>``."""
        dut = tb.captured_dut()[0].decode("utf-8").lower()
        fragment = tb.captured_netlist().decode("utf-8").lower()
        names = re.findall(r"(?m)^\s*\.subckt\s+(\S+)", dut)
        ring = next(n for n in names if n.startswith("vco_core_ring_"))
        segment = next(n for n in names if n.startswith("vco_core_segment_"))
        ring_ports, ring_cards = self._subckt(dut, ring, ("x",))
        segment_ports, segment_cards = self._subckt(dut, segment, ("xm", "xr"))

        ring_instance = next(
            tokens for tokens in map(str.split, fragment.splitlines())
            if tokens and tokens[0] == "xvco"
        )
        top = dict(zip(ring_ports, ring_instance[1:1 + len(ring_ports)], strict=True))
        self.assertEqual(ring_instance[1 + len(ring_ports)], ring)

        def hier(node: str, stage: str, given: dict[str, str]) -> str:
            if node not in given:
                return f"xvco.{stage}.{node}"
            return top.get(given[node], f"xvco.{given[node]}")

        wired: dict[str, tuple[str, tuple[str, ...]]] = {}
        for stage_card in ring_cards:
            stage = stage_card[0]
            given = dict(zip(segment_ports, stage_card[1:1 + len(segment_ports)], strict=True))
            self.assertEqual(stage_card[1 + len(segment_ports)], segment)
            for card in segment_cards:
                inst, model, nodes = (
                    (card[0], card[5], card[1:5]) if card[0].startswith("xm") else (card[0], card[4], card[1:4])
                )
                wired[f"{stage}_{inst}"] = (model, tuple(hier(n, stage, given) for n in nodes))
        # The bias mirrors sit in the shared vco_bias_mirrors block, composed after the
        # ring and instantiated once by the fragment; each is diode-connected on its
        # bias node, which the instance wires to the bench's node of that name.
        block = tb.captured_dut()[1].decode("utf-8").lower()
        block_ports, block_cards = self._subckt(block, "vco_bias_mirrors", ("xm",))
        instance = next(
            tokens for tokens in map(str.split, fragment.splitlines())
            if tokens and tokens[0].startswith("xb") and "vco_bias_mirrors" in tokens
        )
        outer = dict(zip(block_ports, instance[1:1 + len(block_ports)], strict=True))
        self.assertEqual(instance[1 + len(block_ports)], "vco_bias_mirrors")
        for tokens in block_cards:
            if tokens[1] in block_ports:
                name = "xm_tail" if tokens[1] == "tail_bias" else "xm_takeoff_tail"
                wired[name] = (tokens[5], tuple(outer.get(n, n) for n in tokens[1:5]))
        return wired


if __name__ == "__main__":
    unittest.main()
