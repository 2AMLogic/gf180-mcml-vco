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


class MismatchTablesTest(unittest.TestCase):
    def test_bad_samples_are_named_and_only_phaseless_ones_left_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            bench = Path(tmp) / summary.MISMATCH
            (bench / "testbench").mkdir(parents=True)
            (bench / "records").mkdir()
            (bench / "testbench" / "tb.json").write_text(
                json.dumps({"sweep": [{"values": ["1", "2", "3", "4", "5"]}]}))
            data = {}
            for half, record in ((False, "full"), (True, "half")):
                rows = []
                for seed in (1, 2, 3, 4):  # seed 5 has no result
                    point = f"tt_25c_3.30v_mismatch_seed-{seed}"
                    # seed 3 does not oscillate; seed 4 fails a check
                    values = {f"{f}_{u}": -999 if seed == 3 else float(seed)
                              for f in summary.FIGURES for u in ("deg", "ps")}
                    values["phase_valid"] = 0 if seed == 3 else 1
                    values["s_nfet_03v3_vds"] = 2 + seed / 10
                    data[(point, half)] = (record, values)
                    rows.append(f"  | `{point}` | typical | {'FAIL' if seed == 4 else 'PASS'} |")
                (bench / "records" / f"{record}.md").write_text("\n".join(rows) + "\n")
            out = io.StringIO()
            with mock.patch.object(summary, "SIM_DIR", Path(tmp)), contextlib.redirect_stdout(out):
                summary.mismatch_tables(data)

        text = out.getvalue()
        self.assertIn("| full | 5 | 4 | 1 (seeds 5) | 1 (seeds 3) | 1 (seeds 4) | `full` |", text)
        # seeds 1, 2 and 4: a failed check is reported, not dropped
        self.assertIn("| quad_err | deg | 3 | +2.333 |", text)
        self.assertIn("| `nfet_03v3_vds` | 2.4 (seed 4) | 2.4 (seed 4) |", text)


if __name__ == "__main__":
    unittest.main()
