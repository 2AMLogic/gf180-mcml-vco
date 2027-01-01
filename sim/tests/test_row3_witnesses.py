"""The row 3 decision must survive re-reading the archived evidence."""
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM / "top-frequency-row3"))
import qualify


# Each pair lists the earlier manifest entry first.
STEP_PAIRS = (
    (SIM / "reference-late-counter", "tt_25c_3.30v.log",
     qualify.REFERENCE_RECORDS[1], qualify.REFERENCE_RECORDS[2]),
    (qualify.BENCH, "ff_res_min_25c_2.97v_tail_current-5160.637u-code0.log",
     qualify.DUT_RECORDS[0], qualify.DUT_RECORDS[1]),
)


@contextlib.contextmanager
def copy_run(bench, source_id, record_id=None, via_symlink=False):
    """Make a writable copy of one real bundle under its published or a fresh ID.

    ``via_symlink`` reaches that copy through a symlinked directory, the way a
    symlinked ``TMPDIR`` or checkout does, so the published-evidence guard is
    exercised on every host rather than only where this one spells its
    temporary directory through a link.
    """
    record_id = record_id or source_id
    with tempfile.TemporaryDirectory() as tmp:
        sim = Path(tmp)
        if via_symlink:
            (sim / "real").mkdir()
            (sim / "reached").symlink_to(sim / "real", target_is_directory=True)
            sim = sim / "reached"
        copy = sim / bench.name
        shutil.copyfile(SIM / "toolchain.json", sim / "toolchain.json")
        shutil.copytree(bench / "testbench", copy / "testbench")
        folder = copy / "corners" / record_id
        shutil.copytree(bench / "corners" / source_id, folder)
        record = copy / "records" / f"{record_id}.md"
        record.parent.mkdir()
        original = (bench / "records" / f"{source_id}.md").read_bytes()
        record.write_bytes(original.replace(source_id.encode(), record_id.encode()))
        with mock.patch.object(qualify, "SIM", sim):
            yield qualify.cli.load(copy), record, folder


class WitnessTests(unittest.TestCase):
    def test_published_table_rebuilds_with_one_qualified_setting_per_corner(self):
        subprocess.run([sys.executable, str(qualify.BENCH / "qualify.py"), "--check"], check=True)

    def test_a_log_from_another_step_of_the_same_setting_is_rejected(self):
        for bench, log, coarse, fine in STEP_PAIRS:
            for donor, slot in ((coarse, fine), (fine, coarse)):
                with self.subTest(bench=bench.name, slot=slot), copy_run(bench, slot) as (tb, _, folder):
                    shutil.copyfile(bench / "corners" / donor / log, folder / log)
                    with self.assertRaisesRegex(ValueError, "published checksum"):
                        qualify.read_run(tb, slot)

    def test_published_log_cannot_link_to_a_later_step_in_the_manifest(self):
        for bench, log, coarse, fine in STEP_PAIRS:
            with self.subTest(bench=bench.name), copy_run(bench, coarse) as (tb, _, folder):
                # Both paths must be in the copied tree for their manifest keys to collide.
                target = folder.parent / fine / log
                target.parent.mkdir()
                shutil.copyfile(bench / "corners" / fine / log, target)
                (folder / log).unlink()
                (folder / log).symlink_to(target)
                with self.assertRaisesRegex(ValueError, "two published paths resolve to"):
                    qualify.read_run(tb, coarse)

    def test_published_step_cannot_be_relabelled(self):
        for bench, slot in ((SIM / "reference-late-counter", qualify.REFERENCE_RECORDS[1]),
                            (qualify.BENCH, qualify.DUT_RECORDS[1])):
            with self.subTest(bench=bench.name), copy_run(bench, slot) as (tb, record, _):
                original = b"  - `tran 3.125p 41n 0 390.625f`"
                data = record.read_bytes()
                self.assertEqual(data.count(original), 1)
                record.write_bytes(data.replace(original, b"  - `tran 3.125p 41n 0 195.3125f`"))
                with self.assertRaisesRegex(ValueError, "published checksum"):
                    qualify.read_run(tb, slot)

    def test_published_log_requires_its_exact_bytes_even_with_a_matching_echo(self):
        bench, slot = SIM / "reference-late-counter", qualify.REFERENCE_RECORDS[0]
        with copy_run(bench, slot) as (tb, _, folder):
            path = folder / "tt_25c_3.30v.log"
            raw = path.read_bytes()
            echo = f"{qualify.runner.TRAN_ECHO}tran 3.125p 41n 0 781.25f\n".encode()
            for change, replacement in (("matching echo", echo + raw), ("CRLF", raw.replace(b"\n", b"\r\n"))):
                with self.subTest(change=change):
                    path.write_bytes(replacement)
                    with self.assertRaisesRegex(ValueError, "published checksum"):
                        qualify.read_run(tb, slot)

    def test_published_evidence_is_found_through_a_symlinked_tree(self):
        # The lookup must key on the file read, not on the path the caller
        # spelled. When it keyed on a lexically normalised path, a symlinked
        # TMPDIR or checkout dropped every published log out of the manifest
        # and the guard reported "ran [], not the maximum step" instead.
        bench, slot = SIM / "reference-late-counter", qualify.REFERENCE_RECORDS[0]
        with copy_run(bench, slot, via_symlink=True) as (tb, record, folder):
            self.assertNotEqual(Path(qualify.SIM).resolve(), Path(qualify.SIM))
            self.assertNotEqual(tb.experiment_dir, qualify.SIM / bench.name)
            # Reached through the link, the archived pair still reads as published.
            step, points = qualify.read_run(tb, slot)
            self.assertAlmostEqual(step / 1e-12, 0.78125)
            self.assertIn("tt_25c_3.30v", points)
            for target in (folder / "tt_25c_3.30v.log", record):
                with self.subTest(target=target.name):
                    raw = target.read_bytes()
                    target.write_bytes(raw + b"\n")
                    with self.assertRaisesRegex(ValueError, "published checksum"):
                        qualify.read_run(tb, slot)
                    target.write_bytes(raw)

    def test_fresh_log_requires_one_echo_of_the_exact_recorded_transient(self):
        bench = SIM / "reference-late-counter"
        fresh = "20270101-010000-replay"
        with copy_run(bench, qualify.REFERENCE_RECORDS[0], fresh) as (tb, _, folder):
            path = folder / "tt_25c_3.30v.log"
            raw = path.read_bytes()
            echo = f"{qualify.runner.TRAN_ECHO}tran 3.125p 41n 0 781.25f\n".encode()
            path.write_bytes(echo + raw)
            step, points = qualify.read_run(tb, fresh)
            self.assertAlmostEqual(step / 1e-12, 0.78125)
            self.assertIn("tt_25c_3.30v", points)
            # A 0.750 ps run can be within 5% of the correct row count.
            for prefix in (b"", echo.replace(b"781.25f", b"750f"), echo + echo):
                with self.subTest(prefix=prefix):
                    path.write_bytes(prefix + raw)
                    with self.assertRaisesRegex(ValueError, "maximum step"):
                        qualify.read_run(tb, fresh)

    def test_replay_verdict_follows_the_record_ids_it_is_given(self):
        def replay(dut):
            argv = ["--dut", *dut, "--reference", *qualify.REFERENCE_RECORDS]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                qualify.main(argv)
            return err.getvalue()

        self.assertIn("135/135 corners qualified", replay(qualify.DUT_RECORDS))
        # Without the refinement run, the seven fast-MOS pairs have not converged.
        with self.assertRaisesRegex(SystemExit, "128/135 corners qualified"):
            replay(qualify.DUT_RECORDS[:2])

    def test_uncertainty_and_convergence_use_unrounded_frequencies(self):
        bound = qualify.TARGET_HZ
        u = qualify.LIMIT_HZ
        self.assertEqual(qualify.frequency_state(bound + u, bound + u - 0.01, u), "unresolved at bound")
        self.assertEqual(qualify.frequency_state(bound + u, bound + u, u), "qualified")
        self.assertEqual(qualify.frequency_state(bound, bound + u, u), "unresolved convergence")
        self.assertEqual(qualify.frequency_state(bound - 2 * u, bound - 2 * u, u), "sampled shortfall")

    def test_final_setting_in_hot_corner_requires_persistence_and_all_ratings(self):
        tb = qualify.cli.load(qualify.BENCH)
        point = next(p for p in qualify.planned_points(tb) if p.corner.name == "sf_res_min"
                     and p.temp_c == 125 and p.vdd == 2.97)
        _, raw = qualify.read_run(tb, "20270101-001322-50f463b")
        # Mutate copies of one completed raw output; this is a decision-rule test.
        data = raw[point.corner_id]
        self.assertEqual(data["clk_sustained"], 1)
        pair = [(2.0, "a", data), (1.0, "b", data.copy())]
        refs = {1.0: 0.0, 2.0: 0.0}
        self.assertEqual(qualify.compare(tb, point, pair[:1], refs)["result"], "unresolved missing step")
        for metric in ("xm1_vgb", "xm1_vsb", "xm1_vsb_fwd", "xm103_ires"):
            with self.subTest(metric=metric):
                altered = dict(data, **{metric: tb.checks[metric]["max"] + 1e-6})
                self.assertIn(metric, qualify.compare(tb, point, [pair[0], (1.0, "b", altered)], refs)["result"])
        pair[1][2]["clk_sustained"] = 0
        self.assertEqual(qualify.compare(tb, point, pair, refs)["result"], "unresolved persistence")
        with self.assertRaisesRegex(ValueError, "reference bias"):
            qualify.compare(tb, point, pair, {1.0: 0.0, 2.0: qualify.LIMIT_HZ})
        with self.assertRaisesRegex(ValueError, "halving"):
            qualify.compare(tb, point, [pair[0], (0.9, "b", data)], refs)

    def test_current_sums_cover_every_extracted_tail_finger_once(self):
        # Read the unbiased terminals from the extraction. Adjacent fingers
        # alternate D/S orientation but share a stage tail, bias gate and VSS.
        tb = qualify.cli.load(qualify.BENCH)
        groups = {}
        for line in tb.dut[0].read_text().lower().splitlines():
            if not line.startswith("xm"):
                continue
            name, d, g, s, _, model, *_ = line.split()
            gate = g.split("__")[0]
            if gate not in ("tail_bias", "takeoff_tail_bias"):
                continue
            self.assertEqual(model, "nfet_03v3")
            nodes = {d.split("__")[0], s.split("__")[0]}
            nodes.remove("vss")
            tail, = nodes
            groups.setdefault((gate, tail), []).append(name)
        window = json.loads(tb.manifest_bytes)["oscillator"]["window"]
        for role, gate, count in (("loop", "tail_bias", 16), ("takeoff", "takeoff_tail_bias", 2)):
            stages = [ids for (bias, tail), ids in groups.items() if bias == gate]
            self.assertEqual([len(stage) for stage in stages], [count, count])
            for stage, devices in enumerate(stages, 1):
                for finger, device in enumerate(devices, 1):
                    self.assertEqual(window[f"{role}_tail_{stage}_finger_{finger}"], f"avg @m.xvco.{device}.m0[id]")
