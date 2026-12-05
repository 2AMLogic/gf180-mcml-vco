#!/usr/bin/env python3
"""Where ngspice and Xyce part company on this oscillator (issue #5).

The upstream author's figures were taken in Xyce. This bench, in ngspice,
reads the same circuit about 20 % slower at the same points, and neither the
time step nor the frequency measure explains it. These three diagnostics
locate the difference in the ten switched PMOS load fingers, which the
exported netlist draws as multi-finger ``pfet_03v3`` devices of 0.22 um per
finger (``nf`` = 1, 2, 4, 8, 16):

``devices``
    One ``pfet_03v3`` at DC, in ngspice and in Xyce: the netlist's finger
    geometries beside the same-width single-finger device. The two
    simulators agree to 0.02 % on every single-finger device and part by a
    factor of two on the eight- and sixteen-finger ones.

``fingers``
    The oscillator in ngspice twice: as exported, and with the ten fingers
    redrawn as single-finger devices of the same total width and the same
    junction geometry. The second reading is Xyce's.

``xyce``
    The upstream author's own deck (``design/tests/data/vco_core_tb.raw.spice``,
    the raw xschem export) in Xyce at the comparison points: as written, and
    at 25 C with a 1 ps maximum step and the waveform's crossings timed
    directly. Needs Xyce; the other two need only ngspice and the PDK.

A diagnostic, not evidence of the block: nothing here writes a record. The
results of each part, with the tool versions they were taken on, are in
``../README.md``. From ``sim/``::

    python3 upstream-typical-point/diagnostics/simulator_gap.py devices
    python3 upstream-typical-point/diagnostics/simulator_gap.py fingers
    python3 upstream-typical-point/diagnostics/simulator_gap.py xyce

Xyce reads the first line of a netlist as its title, so every Xyce deck
here opens with a comment.
"""

from __future__ import annotations

import dataclasses
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM_DIR = HERE.parents[1]
REPO_ROOT = SIM_DIR.parent
sys.path.insert(0, str(SIM_DIR))

from harness import cli, corners, runner  # noqa: E402
from harness.pdk import find_pdk  # noqa: E402

BENCH = "upstream-typical-point"
DUT = REPO_ROOT / "design/netlist/vco_core_pfet_fingers.spice"
RAW_EXPORT = REPO_ROOT / "design/tests/data/vco_core_tb.raw.spice"
XYCE = shutil.which("Xyce")

#: Load code 1 -- the fastest curve of the upstream's sweep -- at the tail
#: currents the issue names ("about 0.1 mA", "about 0.8 mA") and the middle
#: of the sweep.
COMPARISON_TAILS = ("101.5937u", "256u", "812.7493u")

#: The five switched fingers of one side, as the netlist draws them: the
#: scale exponent k of W = 0.22 u x 2^k, which is also log2(nf).
FINGER_K = (0, 1, 2, 3, 4)

_FINGER_LINE = re.compile(
    r"XM(?P<n>\d+) (?P<nodes>\S+ \S+ VDD VDD) pfet_03v3 L='vco_load_pfet_l' "
    r"W='vco_load_pfet_w \* \(vco_load_pfet_scale_base\*\*(?P<k>\d)\)' "
    r"nf='int\(vco_load_pfet_scale_base\*\*\d\)' "
    r"ad='(?P<ad>.*?)' as='(?P<as>.*?)' pd='(?P<pd>.*?)' ps='(?P<ps>.*?)' nrd='0\.18u / W' "
    r"nrs='0\.18u / W' sa=0 sb=0 sd=0 m=1")


def single_finger_variant(netlist: str) -> str:
    """The exported DUT with its ten switched PMOS fingers drawn as
    single-finger devices: ``nf=1`` at the same total width, with the
    junction geometry frozen at the multi-finger values. Everything else
    is the netlist's own text.

    Raises ``ValueError`` unless exactly the ten finger lines are found, so
    a re-pinned export cannot pass through silently half-rewritten.
    """
    def rewrite(match: re.Match) -> str:
        k = int(match.group("k"))
        frozen = {name: match.group(name).replace("nf", f"2**{k}")
                  for name in ("ad", "as", "pd", "ps")}
        return (
            f"XM{match.group('n')} {match.group('nodes')} pfet_03v3 L='vco_load_pfet_l' "
            f"W='vco_load_pfet_w * (vco_load_pfet_scale_base**{k})' nf=1 "
            + " ".join(f"{name}='{frozen[name]}'" for name in ("ad", "as", "pd", "ps"))
            + " nrd='0.18u / W' nrs='0.18u / W' sa=0 sb=0 sd=0 m=1"
        )

    text, count = _FINGER_LINE.subn(rewrite, netlist)
    if count != 10:
        raise ValueError(f"expected the ten switched PMOS finger lines, found {count}")
    return text


def xyce_deck(tran: str, tails: tuple[str, ...], codes: tuple[int, ...], pdk_root: Path,
              *, temp_c: float | None = None, crossings: bool = False) -> str:
    """A runnable Xyce deck of the upstream author's testbench, from the
    committed raw xschem export: the two ``.STEP`` loops replaced by the
    given points and the ``.TRAN`` line by ``tran``. ``temp_c`` adds what
    the upstream deck lacks, a temperature; the default is Xyce's own
    27 C. ``crossings`` adds ``WHEN`` measures that time the differential
    output's zero crossings, so the deck's own ``FREQ`` measure can be
    checked against crossings counted directly. ``pdk_root`` is the PDK
    install root: the export's ``<pdk>`` spells ``<pdk>/gf180mcuD/...``.
    """
    lines = []
    for line in RAW_EXPORT.read_text().splitlines():
        line = line.replace("<checkout>", str(REPO_ROOT)).replace("<pdk>", str(pdk_root))
        if line.startswith(".STEP OCT vco_tail_current"):
            line = f".STEP vco_tail_current LIST {' '.join(tails)}"
        elif line.startswith(".STEP vco_load_pfet_code"):
            line = f".STEP vco_load_pfet_code LIST {' '.join(str(code) for code in codes)}"
        elif line.startswith(".TRAN"):
            line = f".TRAN {tran}"
        lines.append(line)
    extra = []
    if temp_c is not None:
        extra.append(f".options temp={temp_c:g}")
    if crossings:
        for kind in ("RISE", "FALL"):
            for n in (1, 51):
                extra.append(f".MEASURE TRAN tc_{kind}_{n} WHEN V(clk_0, clk_2)=0 {kind}={n} TD=20n")
        extra += [
            ".MEASURE TRAN vhi MAX V(clk_0, clk_2) FROM=20n TO=50n",
            ".MEASURE TRAN vlo MIN V(clk_0, clk_2) FROM=20n TO=50n",
        ]
    end = max(i for i, line in enumerate(lines) if line.strip().startswith(".end"))
    return "\n".join(["* upstream testbench, issue #5 diagnostic", *lines[:end], *extra, lines[end]]) + "\n"


def _run(argv: list[str], cwd: Path) -> str:
    return subprocess.run(argv, cwd=cwd, capture_output=True, text=True, check=False).stdout


def _xyce_measures(log: str) -> list[dict[str, float]]:
    """One dict per step of Xyce's "Measure Functions" block: measure name
    (upper case) to value."""
    found = []
    for block in log.split("Measure Functions")[1:]:
        values = {name: float(value) for name, value in
                  re.findall(r"^(\w+) =\s+([-+0-9.eE]+)", block, re.M)}
        if values:
            found.append(values)
    return found


def devices() -> None:
    """One pfet_03v3 at DC in both simulators: each finger geometry beside
    the same-width single-finger device."""
    def geom(w: str, nf: int) -> str:
        # the area and perimeter cards the upstream netlist gives a finger
        return (f"ad='int((nf+1)/2) * W/nf * 0.18u' as='int((nf+2)/2) * W/nf * 0.18u' "
                f"pd='2*int((nf+1)/2) * (W/nf + 0.18u)' ps='2*int((nf+2)/2) * (W/nf + 0.18u)' "
                f"nrd='0.18u / W' nrs='0.18u / W' sa=0 sb=0 sd=0 m=1")

    pdk = find_pdk(SIM_DIR)
    # Gate at VSS, source and bulk at VDD (3.3 V): the finger on. Drain 0.35 V
    # below the supply, inside the range the VCO's fingers see.
    bias = "Vs s 0 3.3\nVg g 0 0\nVb b 0 3.3\nVd d 0 2.95\n"
    print(f"{'pfet_03v3, L = 0.7 um, Vsg = 3.3 V, Vsd = 0.35 V, 25 C':52s}"
          f"{'ngspice Id':>12s}{('Xyce Id' if XYCE else ''):>12s}")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for k in FINGER_K:
            w, nf = f"{0.22 * 2 ** k:g}u", 2 ** k
            rows = [(f"W = {0.22 * 2 ** k:g} um, nf = {nf}", nf)]
            if nf != 1:  # the lightest finger already is a single-finger device
                rows.append((f"W = {0.22 * 2 ** k:g} um, nf = 1", 1))
            for label, fingers in rows:
                cards = bias + f"XDUT d g s b pfet_03v3 W={w} L=0.7u nf={fingers} {geom(w, fingers)}\n"
                ng = tmp / "device.ngspice"
                ng.write_text("\n".join([
                    "* device probe",
                    f'.include "{pdk.design_include}"',
                    f'.lib "{pdk.model_lib}" typical',
                    ".temp 25", cards, ".control", "op", "print i(vd)", ".endc", ".end", ""]))
                found = re.search(r"i\(vd\)\s*=\s*(-?[-+0-9.eE]+)", _run(["ngspice", "-b", str(ng)], tmp))
                ng_id = abs(float(found.group(1))) if found else float("nan")
                xy_id = float("nan")
                if XYCE:
                    xy = tmp / "device.xyce"
                    xy.write_text("\n".join([
                        "* device probe",
                        f".include {pdk.path}/libs.tech/xyce/design.xyce",
                        f".lib {pdk.path}/libs.tech/xyce/sm141064.xyce typical",
                        ".options temp=25", cards,
                        ".DC Vd 2.95 2.95 1", ".MEASURE DC id FIND I(VD) AT=2.95", ".end", ""]))
                    found = re.search(r"^ID =\s+(-?[-+0-9.eE]+)", _run([XYCE, str(xy)], tmp), re.M)
                    xy_id = abs(float(found.group(1))) if found else float("nan")
                print(f"{label:52s}{ng_id * 1e6:9.4f} uA{(f'{xy_id * 1e6:9.4f} uA' if XYCE else ''):>12s}")


def fingers() -> None:
    """The oscillator in ngspice as exported, and with its fingers drawn as
    single-finger devices."""
    tb = cli.load(BENCH)
    pdk = find_pdk(SIM_DIR)
    axes = {axis.name: axis for axis in tb.sweep}
    code = next(value for value in axes["load_code"].values if value.label == "1")
    tails = [value for value in axes["tail_current"].values if value.label in COMPARISON_TAILS]
    pvt = corners.build_grid(corners.resolve_corners(["tt"]), [25.0], [3.3])
    points = corners.expand_sweep(pvt, [(code,), tails])
    print(f"{'load code 1, tail current':28s}{'as exported':>22s}{'fingers as nf = 1':>24s}")
    with tempfile.TemporaryDirectory() as tmp:
        variant = Path(tmp) / DUT.name
        variant.write_text(single_finger_variant(DUT.read_text()))
        redrawn = dataclasses.replace(tb, dut=(variant,), dut_bytes=(variant.read_bytes(),))
        for point in points:
            base = runner.run_point(tb, pdk, point, tmp, num_threads=1).measurements
            other = runner.run_point(redrawn, pdk, point, tmp, num_threads=1).measurements
            print(f"{point.sweep[1].label:28s}{base['clk_freq'] / 1e9:17.4f} GHz"
                  f"{other['clk_freq'] / 1e9:19.4f} GHz")


def xyce() -> None:
    """The upstream author's own deck in Xyce at the comparison points."""
    if not XYCE:
        sys.exit("Xyce not found on PATH; the 'devices' and 'fingers' parts need only ngspice")
    tails = (COMPARISON_TAILS[0], COMPARISON_TAILS[2])
    runs = (
        ("as the upstream wrote it: .TRAN 100p 50n, Xyce's default 27 C", "100p 50n", None, False),
        ("at 25 C, maximum step 1 ps, crossings timed with WHEN", "1p 50n 0 1p", 25, True),
    )
    pdk_root = find_pdk(SIM_DIR).path.parent
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for label, tran, temp_c, crossings in runs:
            deck = tmp / "upstream.spice"
            deck.write_text(xyce_deck(tran, tails, (1,), pdk_root, temp_c=temp_c, crossings=crossings))
            print(label)
            for values in _xyce_measures(_run([XYCE, str(deck)], tmp)):
                line = f"  tail {values['VCO_TAIL_CURRENT'] * 1e6:.1f} uA: FREQ = {values['OUTPUT_FREQ'] / 1e9:.4f} GHz"
                if crossings:
                    rise = 50 / (values["TC_RISE_51"] - values["TC_RISE_1"])
                    fall = 50 / (values["TC_FALL_51"] - values["TC_FALL_1"])
                    line += (f"; 50 rising crossings {rise / 1e9:.4f} GHz, 50 falling {fall / 1e9:.4f} GHz;"
                             f" amplitude {(values['VHI'] - values['VLO']) / 2:.4f} V")
                print(line)


PARTS = {"devices": devices, "fingers": fingers, "xyce": xyce}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in PARTS:
        sys.exit(f"usage: {Path(sys.argv[0]).name} {{{'|'.join(PARTS)}}}")
    PARTS[sys.argv[1]]()
