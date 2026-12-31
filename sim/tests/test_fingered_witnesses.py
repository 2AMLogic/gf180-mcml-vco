"""The witness diagnostic takes only a full-step/half-step record pair (issue #120)."""

import importlib.util
import unittest
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "fingered_witnesses", SIM / "max-frequency-fingered-recentred-fine" / "diagnostics" / "witnesses.py")
witnesses = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(witnesses)

FULL, FINE = "20261231-175053-55316f6", "20261231-175054-55316f6"


class PairTests(unittest.TestCase):
    def test_the_committed_pair_is_accepted(self):
        witnesses.check_pair(FULL, FINE)

    def test_a_record_is_not_its_own_half_step(self):
        for pair in ((FULL, FULL), (FINE, FINE), (FINE, FULL)):
            with self.subTest(pair=pair), self.assertRaises(SystemExit):
                witnesses.check_pair(*pair)


if __name__ == "__main__":
    unittest.main()
