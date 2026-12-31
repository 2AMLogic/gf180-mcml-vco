"""The mismatch tables of quadrature-supply-load's summary script (issue #63):
a sample that is missing, does not oscillate or fails a check is named."""

import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = (Path(__file__).resolve().parents[1]
          / "quadrature-supply-load" / "diagnostics" / "phase_summary.py")
_spec = importlib.util.spec_from_file_location("phase_summary", SCRIPT)
summary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(summary)


def sample(seed, valid=1, **extra):
    values = {f"{f}_{u}": float(seed) if valid else -999
              for f in summary.FIGURES for u in ("deg", "ps")}
    return {**values, "phase_valid": valid, "s_nfet_03v3_vds": 2 + seed / 10, **extra}


def render(full, halved, verdict=None, requested=5, others=None):
    """The printed tables for ``{seed: measurements}`` at each step; ``others``
    adds ``{PVT point: samples}``, taken at both steps; ``verdict``
    maps a seed to its record cell (default PASS, ``None`` leaves out its row)."""
    with tempfile.TemporaryDirectory() as tmp:
        bench = Path(tmp) / summary.MISMATCH
        (bench / "testbench").mkdir(parents=True)
        (bench / "records").mkdir()
        (bench / "testbench" / "tb.json").write_text(json.dumps(
            {"sweep": [{"name": "mismatch_seed",
                         "values": [str(s) for s in range(1, requested + 1)]}]}))
        data = {}
        for half, record, samples in ((False, "full", full), (True, "half", halved)):
            rows = []
            by_point = {"tt_25c_3.30v": samples, **(others or {})}
            for pvt, seed, values in ((p, s, v) for p, at in by_point.items() for s, v in at.items()):
                point = f"{pvt}_mismatch_seed-{seed}"
                data[(point, half)] = (record, values)
                cell = (verdict or {}).get(seed, "PASS")
                if cell is not None:
                    rows.append(f"  | `{point}` | typical | {cell} |")
            (bench / "records" / f"{record}.md").write_text("\n".join(rows) + "\n")
        out = io.StringIO()
        with mock.patch.object(summary, "SIM_DIR", Path(tmp)), contextlib.redirect_stdout(out):
            summary.mismatch_tables(data)
    return out.getvalue()


class PhaseTablesTest(unittest.TestCase):
    def test_invalid_phase_is_not_used_in_angles_or_differences(self):
        valid = sample(1)
        invalid = sample(2, valid=0, clk_sustained=1, clkq_sustained=1)
        for value, base in ((invalid, None), (valid, invalid), (invalid, valid)):
            self.assertEqual(summary.cell(value, "quad_err", base), "-")
            self.assertEqual(summary.angle(value, "quad_err_deg", base), "-")


class MismatchTablesTest(unittest.TestCase):
    def test_bad_samples_are_named_and_only_phaseless_ones_left_out(self):
        # seed 3 does not oscillate; seed 4 fails a check; seed 5 has no result
        samples = {s: sample(s, valid=int(s != 3)) for s in (1, 2, 3, 4)}
        text = render(samples, samples, verdict={4: "FAIL - s_vds max=3.63 (got 3.7)"})
        self.assertIn("| full | 5 | 4 | 1 (seed 5) | 1 (seed 3) | 1 (seed 4) | `full` |", text)
        # seeds 1, 2 and 4: a failed check is reported, not dropped
        self.assertIn("| quad_err | deg | 3 | +2.333 |", text)
        self.assertIn("| `nfet_03v3_vds` | 2.4 (seed 4) | 2.4 (seed 4) |", text)

    def test_one_step_not_taken(self):
        samples = {s: sample(s) for s in (1, 2, 3, 4)}
        for full, halved, counts, stress in (
            (samples, {}, "4 at the full step, 0 at the halved step", "| 2.4 (seed 4) | - |"),
            ({}, samples, "0 at the full step, 4 at the halved step", "| - | 2.4 (seed 4) |"),
        ):
            text = render(full, halved)
            self.assertIn("| 5 | 0 | 5 (seeds 1, 2, 3, 4, 5) | 0 | 0 | - |", text)
            self.assertIn(counts, text)
            self.assertIn(stress, text)
            self.assertNotIn("| Figure |", text)

    def test_nothing_oscillates(self):
        samples = {s: sample(s, valid=0) for s in (1, 2)}
        text = render(samples, samples, requested=2)
        self.assertIn("| full | 2 | 2 | 0 | 2 (seeds 1, 2) | 0 | `full` |", text)
        self.assertIn("0 at the full step, 0 at the halved step, 0 at both", text)

    def test_a_single_usable_sample_gives_no_statistics(self):
        samples = {1: sample(1), 2: sample(2, valid=0)}
        text = render(samples, samples, requested=2)
        self.assertIn("1 at the full step, 1 at the halved step, 1 at both", text)
        self.assertNotIn("| Figure |", text)

    def test_a_stress_figure_of_one_step_only_is_kept(self):
        full = {s: sample(s) for s in (1, 2)}
        halved = {s: sample(s, s_new_vgs=1.5) for s in (1, 2)}
        self.assertIn("| `new_vgs` | - | 1.5 (seed 2) |", render(full, halved, requested=2))

    def test_an_errored_sample_is_counted_as_not_pass(self):
        samples = {s: sample(s) for s in (1, 2)}
        text = render(samples, samples, verdict={2: "ERROR - timeout"}, requested=2)
        self.assertIn("| full | 2 | 2 | 0 | 0 | 1 (seed 2) | `full` |", text)

    def test_two_pvt_points_sharing_seeds_are_kept_apart(self):
        typical = {s: sample(s) for s in (1, 2, 3)}
        worst = {s: sample(s + 100) for s in (1, 2, 3)}
        text = render(typical, typical, requested=3, others={"ss_res_max_-40c_2.97v": worst})
        first, second = text.split("### PVT point `tt_25c_3.30v`")
        self.assertIn("### PVT point `ss_res_max_-40c_2.97v`", first)
        self.assertIn("| quad_err | deg | 3 | +102.000 |", first)
        self.assertIn("| quad_err | deg | 3 | +2.000 |", second)

    def test_an_unparsed_verdict_is_an_error_not_a_failure(self):
        samples = {s: sample(s) for s in (1, 2)}
        # no row for the point; a last column that is not a verdict
        for cell in (None, "0.676264"):
            with self.assertRaisesRegex(ValueError, "no verdict parsed.*seed-2"):
                render(samples, samples, verdict={2: cell}, requested=2)


if __name__ == "__main__":
    unittest.main()
