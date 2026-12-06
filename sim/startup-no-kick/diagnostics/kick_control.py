#!/usr/bin/env python3
"""Diagnostic, not a record: does the upstream's start-up kick make a
difference at the operating points that do not reach sustained oscillation on
their own?

For each ``CORNER TEMP VDD CODE TAIL`` argument this runs one point of the
start-up bench (``sim/startup-no-kick``) as the upstream testbench starts it:
the supply a DC source from ``t = 0`` and the 5 uA, 80 ps kick across stage
2's outputs at 1 ns, with no asymmetry -- everything else the bench's own,
so the reading is the bench's ``clk_sustained``, ``clk_freq``,
``clk_vdiff_amp`` and ``clk_t90``. The decks are written under the bench's
scratch directory and nothing is recorded; a point is one local ngspice run.

    python3 sim/startup-no-kick/diagnostics/kick_control.py \\
        tt 125 3.30 0 64u tt 25 3.30 30 128u

A point that reads ``clk_sustained = 0`` here does not oscillate with the
kick either: it is outside the oscillation range of this schematic at that
operating point, not a start-up failure. One that reads 1 here and 0 in the
bench's records starts only when it is kicked.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

SIM_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_DIR))

from harness import cli, corners, runner
from harness.pdk import find_pdk

BENCH = SIM_DIR / "startup-no-kick"
KICK = "I2 xvco.stage2_out_n xvco.stage2_out_p PULSE(0 5u 1n 20p 20p 80p 0 1)"
RAMPED_SUPPLY = "vdd vdd 0 PWL(0 {vdd_val*supply_step} {supply_ramp} {vdd_val})"
STEPPED_SUPPLY = "vdd vdd 0 dc 'vdd_val'"
ASYMMETRY = "G3 xvco.stage1_out_p 0 vdd 0 'startup_asymmetry / vdd_nom'\n"


def kick_bench(workdir: Path):
    """The start-up bench started the way the upstream testbench starts it."""
    manifest = json.loads((BENCH / "testbench" / "tb.json").read_text())
    ramp = dict(manifest["sweep"][2]["values"][0], params={"supply_step": 1, "ic_s1_p": 0,
                                                             "ic_s1_n": 0, "ic_s2_p": 0, "ic_s2_n": 0})
    manifest["sweep"][2]["values"] = [ramp]
    manifest["params"]["startup_asymmetry"] = "0"
    manifest["name"] = "kick-control"
    directory = workdir / "testbench"
    directory.mkdir(parents=True)
    fragment = (BENCH / "testbench" / "tb_startup_no_kick.spice").read_text()
    assert RAMPED_SUPPLY in fragment and ASYMMETRY in fragment and ".ic " in fragment
    fragment = fragment.replace(RAMPED_SUPPLY, STEPPED_SUPPLY)
    fragment = fragment.replace(ASYMMETRY, KICK + "\n")
    (directory / "x.spice").write_text(fragment)
    manifest["netlist"] = "x.spice"
    (directory / "tb.json").write_text(json.dumps(manifest))
    return cli.load(directory)


def main(argv: list[str]) -> int:
    if len(argv) % 5 or not argv:
        print(__doc__)
        return 2
    pdk = find_pdk(SIM_DIR)
    scratch = BENCH / "_build"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="kick-control-", dir=scratch) as bench_dir:
        tb = kick_bench(Path(bench_dir))
        axes = [axis.values for axis in tb.sweep]
        start_level = axes[2][0]
        print("with the upstream's kick: DC supply from t = 0, 5 uA for 80 ps at 1 ns, no asymmetry")
        for corner, temp, vdd, code, tail in zip(argv[0::5], argv[1::5], argv[2::5], argv[3::5], argv[4::5]):
            bits = {f"vco_load_pfet_bit_{k}": str((int(code) >> k) & 1) for k in range(5)}
            level = corners.SweepValue("load_code", code, tuple(bits.items()))
            tail_level = next(value for value in axes[1] if value.label == tail)
            pvt = corners.build_grid(corners.resolve_corners([corner]), [float(temp)], [float(vdd)])
            point = corners.expand_sweep(pvt, [(level,), (tail_level,), (start_level,)])[0]
            with tempfile.TemporaryDirectory(dir=scratch) as work:
                result = runner.run_point(tb, pdk, point, Path(work), num_threads=1)
            m = result.measurements
            if result.status != "ok":
                print(f"{corner:11s} {float(temp):>4g} C {float(vdd):.2f} V code {code:>2s} {tail:>6s}: "
                      f"ERROR {result.message}")
                continue
            t90 = "n/a" if m["clk_t90"] < 0 else f"{m['clk_t90'] * 1e9:.4g} ns"
            freq = "n/a" if m["clk_freq"] < 0 else f"{m['clk_freq'] / 1e9:.4f} GHz"
            print(f"{corner:11s} {float(temp):>4g} C {float(vdd):.2f} V code {code:>2s} {tail:>6s}: "
                  f"clk_sustained {m['clk_sustained']:.0f}  clk_freq {freq}  "
                  f"clk_vdiff_amp {m['clk_vdiff_amp']:.4g} V  clk_t90 {t90}  "
                  f"loop_tail_1 {m['loop_tail_1_current'] * 1e6:.4g} uA")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
