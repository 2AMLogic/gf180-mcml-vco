#!/usr/bin/env python3
"""Cold-start validation of one testbench for the T1 item-9 attestation.

Run from anywhere in the repository::

    python3 signoff/check_bench.py <experiment-slug>

Loads ``sim/<slug>/testbench/`` through the harness's own loader: the manifest,
the netlist fragment, every ``dut`` file and device table it names, and the
fragment rules. It needs no PDK, ngspice or klt and it SIMULATES NOTHING, so a
pass says the bench is complete and loadable, not that any recorded number
reproduces. The reproducing command is the ``documented_argv`` beside each cold
start in ``signoff/item9-inventory.json``.
"""

from __future__ import annotations

import sys
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[1] / "sim"
sys.path.insert(0, str(SIM_DIR))

from harness import cli


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: check_bench.py <experiment-slug>", file=sys.stderr)
        return 2
    bench = cli.load(SIM_DIR / argv[0])
    print(f"{argv[0]}: loads ({bench.netlist.name}); nothing was simulated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
