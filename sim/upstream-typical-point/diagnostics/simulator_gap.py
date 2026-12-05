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
    geometries beside the same-width single-finger device, and two of the
    ring's NMOS devices. The two simulators agree to 0.02 % on every
    single-finger PMOS and to 1 % on the NMOS, and part by a factor of two
    on the eight- and sixteen-finger PMOS.

``fingers``
    The oscillator in ngspice twice: as exported, and with the ten fingers
    redrawn as single-finger devices of the same total width and the same
    junction geometry. The second reading is Xyce's.

``xyce``
    The upstream author's own deck (``design/tests/data/vco_core_tb.raw.spice``,
    the raw xschem export) in Xyce at the comparison points: as written, and
    at 25 C with a 1 ps maximum step and the waveform's crossings timed
    directly. Needs Xyce; the other parts need only ngspice and the PDK.

``startup``
    The differential output's amplitude in each 10 ns of the run at the
    lowest tail currents of the sweep, and the frequency averaged from 10 ns
    and from 20 ns (the upstream's window start). With the upstream's kick
    the envelope is settled within the first 10 ns at every current, so the
    upstream's window start is after start-up everywhere in the sweep.

A diagnostic, not evidence of the block: nothing here writes a record. The
results of each part, with the tool versions they were taken on, are in
``../README.md``. From ``sim/``::

    python3 upstream-typical-point/diagnostics/simulator_gap.py devices
    python3 upstream-typical-point/diagnostics/simulator_gap.py fingers
    python3 upstream-typical-point/diagnostics/simulator_gap.py xyce
    python3 upstream-typical-point/diagnostics/simulator_gap.py startup

Xyce reads the first line of a netlist as its title, so every Xyce deck
here opens with a comment.
"""

from __future__ import annotations

import dataclasses
import json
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

from harness import cli, corners, oscillator, runner  # noqa: E402
from harness.pdk import find_pdk  # noqa: E402

BENCH = "upstream-typical-point"
DUT = REPO_ROOT / "design/netlist/vco_core_pfet_fingers.spice"
RAW_EXPORT = REPO_ROOT / "design/tests/data/vco_core_tb.raw.spice"
XYCE = shutil.which("Xyce")

#: Load code 1 -- the fastest curve of the upstream's sweep -- at the tail
#: currents the issue names ("about 0.1 mA", "about 0.8 mA") and the middle
#: of the sweep.
COMPARISON_TAILS = ("101.5937u", "256u", "812.7493u")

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


def startup_probes(deck: str) -> str:
    """A composed deck of this bench with its control block extended by, for
    each 10 ns of its run, the amplitude of the differential output, and by
    the 50-period frequency averaged from 10 ns and from 20 ns (the
    upstream's window start). The harness's own measurements stay in place
    after them.
    """
    anchor = "  let h_clk_diff = v(clk_0) - v(clk_2)\n"
    tran = re.search(r"(?m)^  tran \S+ (\S+) ", deck)
    if anchor not in deck or tran is None:
        raise ValueError("not a composed deck of this bench")
    windows = int(oscillator.parse_time(tran.group(1), "tran tstop", Path("deck")) / 1e-8)
    lines = []
    for i in range(windows):
        low, high = i * 10, (i + 1) * 10
        lines += [
            f"  meas tran p_amp{i}_hi max h_clk_diff from={low}n to={high}n",
            f"  meas tran p_amp{i}_lo min h_clk_diff from={low}n to={high}n",
            f"  let m_amp{i} = (p_amp{i}_hi - p_amp{i}_lo)/2",
        ]
    for start in (10, 20):
        lines += [
            (
                f"  meas tran p_span{start} trig h_clk_diff val=0 rise=1 td={start}n "
                f"targ h_clk_diff val=0 rise=51 td={start}n"
            ),
            f"  let m_freq{start} = 50/p_span{start}",
            f"  print m_freq{start}",
        ]
    lines += [f"  print m_amp{i}" for i in range(windows)]
    head, rest = deck.split(anchor, 1)
    return head + anchor + "\n".join(lines) + "\n" + rest


def _run(argv: list[str], cwd: Path) -> str:
    return subprocess.run(argv, cwd=cwd, capture_output=True, text=True, check=False).stdout


def _xyce_measures(log: str) -> list[dict[str, float]]:
    """One dict per step of Xyce's "Measure Functions" block: measure name
    (upper case) to value."""
    found = []
    for block in log.split("Measure Functions")[1:]:
        values = {name: float(value) for name, value in
                  re.findall(r"^(\w+) =\s+([-+0-9.eE]+)", block, re.MULTILINE)}
        if values:
            found.append(values)
    return found


#: One device at DC: (label, model, W, L, nf, parallel, Vg, Vs, Vd, Vb). The
#: PMOS rows are the netlist's switched load fingers, each beside the
#: same-width single-finger device, gate at VSS and source at VDD (the finger
#: on), drain 0.35 V below the supply -- inside the range the VCO's fingers
#: see -- and sixteen of the lightest fingers in parallel. The NMOS rows are a
#: loop-pair device and a tail device at their bias voltages.
DEVICES = (
    ("pfet W = 0.22 um, L = 0.70 um, nf = 1", "pfet_03v3", "0.22u", "0.7u", 1, 1, "0", "3.3", "2.95", "3.3"),
    ("16 x pfet W = 0.22 um, L = 0.70 um, in parallel", "pfet_03v3", "0.22u", "0.7u", 1, 16,
     "0", "3.3", "2.95", "3.3"),
    ("pfet W = 0.44 um, L = 0.70 um, nf = 2", "pfet_03v3", "0.44u", "0.7u", 2, 1, "0", "3.3", "2.95", "3.3"),
    ("pfet W = 0.44 um, L = 0.70 um, nf = 1", "pfet_03v3", "0.44u", "0.7u", 1, 1, "0", "3.3", "2.95", "3.3"),
    ("pfet W = 0.88 um, L = 0.70 um, nf = 4", "pfet_03v3", "0.88u", "0.7u", 4, 1, "0", "3.3", "2.95", "3.3"),
    ("pfet W = 0.88 um, L = 0.70 um, nf = 1", "pfet_03v3", "0.88u", "0.7u", 1, 1, "0", "3.3", "2.95", "3.3"),
    ("pfet W = 1.76 um, L = 0.70 um, nf = 8", "pfet_03v3", "1.76u", "0.7u", 8, 1, "0", "3.3", "2.95", "3.3"),
    ("pfet W = 1.76 um, L = 0.70 um, nf = 1", "pfet_03v3", "1.76u", "0.7u", 1, 1, "0", "3.3", "2.95", "3.3"),
    ("pfet W = 3.52 um, L = 0.70 um, nf = 16", "pfet_03v3", "3.52u", "0.7u", 16, 1, "0", "3.3", "2.95", "3.3"),
    ("pfet W = 3.52 um, L = 0.70 um, nf = 1", "pfet_03v3", "3.52u", "0.7u", 1, 1, "0", "3.3", "2.95", "3.3"),
    ("nfet W = 6 um, L = 0.28 um, nf = 2", "nfet_03v3", "6u", "0.28u", 2, 1, "1.2", "0", "0.8", "0"),
    ("nfet W = 50 um, L = 1.00 um, nf = 6", "nfet_03v3", "50u", "1u", 6, 1, "0.935", "0", "1.36", "0"),
)


def devices() -> None:
    """One device at DC in both simulators, at 25 C, with the model card
    ngspice binned each device into (its ``show`` names it; Xyce is not
    asked)."""
    def geom(w: str, nf: int, parallel: int) -> str:
        # the area and perimeter cards the upstream netlist gives its devices
        return (f"ad='int((nf+1)/2) * W/nf * 0.18u' as='int((nf+2)/2) * W/nf * 0.18u' "
                f"pd='2*int((nf+1)/2) * (W/nf + 0.18u)' ps='2*int((nf+2)/2) * (W/nf + 0.18u)' "
                f"nrd='0.18u / W' nrs='0.18u / W' sa=0 sb=0 sd=0 m={parallel}")

    pdk = find_pdk(SIM_DIR)
    print(f"{'one device at DC, 25 C':40s}{'ngspice model':>15s}{'ngspice Id':>13s}{('Xyce Id' if XYCE else ''):>13s}")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for label, model, w, length, nf, parallel, vg, vs, vd, vb in DEVICES:
            cards = (f"Vs s 0 {vs}\nVg g 0 {vg}\nVb b 0 {vb}\nVd d 0 {vd}\n"
                     f"XDUT d g s b {model} W={w} L={length} nf={nf} {geom(w, nf, parallel)}\n")
            ng = tmp / "device.ngspice"
            ng.write_text("\n".join([
                "* device probe",
                f'.include "{pdk.design_include}"',
                f'.lib "{pdk.model_lib}" typical',
                ".temp 25", cards, ".control", "op", "print i(vd)", "show m.xdut.m0", ".endc",
                ".end", ""]))
            log = _run(["ngspice", "-b", str(ng)], tmp)
            found = re.search(r"i\(vd\)\s*=\s*(-?[-+0-9.eE]+)", log)
            ng_id = abs(float(found.group(1))) if found else float("nan")
            # the model card ngspice binned the device into
            binned = re.search(r"(?m)^\s+model\s+(\S+)", log)
            xy_id = float("nan")
            if XYCE:
                xy = tmp / "device.xyce"
                xy.write_text("\n".join([
                    "* device probe",
                    f".include {pdk.path}/libs.tech/xyce/design.xyce",
                    f".lib {pdk.path}/libs.tech/xyce/sm141064.xyce typical",
                    ".options temp=25", cards,
                    f".DC Vd {vd} {vd} 1", f".MEASURE DC id FIND I(VD) AT={vd}", ".end", ""]))
                found = re.search(r"^ID =\s+(-?[-+0-9.eE]+)", _run([XYCE, str(xy)], tmp), re.MULTILINE)
                xy_id = abs(float(found.group(1))) if found else float("nan")
            print(f"{label:40s}{(binned.group(1) if binned else '?'):>15s}{ng_id * 1e6:10.4f} uA"
                  f"{(f'{xy_id * 1e6:10.4f} uA' if XYCE else ''):>13s}")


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


def startup() -> None:
    """Amplitude per 10 ns window, and the frequency from 10 ns and from
    20 ns, at the lowest tail currents of the sweep."""
    tb = cli.load(BENCH)
    pdk = find_pdk(SIM_DIR)
    axes = {axis.name: axis for axis in tb.sweep}
    currents = [value for value in axes["tail_current"].values
                if value.label in ("64u", "80.63495u", "101.5937u")]
    points = corners.expand_sweep(corners.build_grid(corners.resolve_corners(["tt"]), [25.0], [3.3]),
                                  [axes["load_code"].values, currents])
    windows = int(oscillator.parse_oscillator(
        {"analyses": tb.analyses[:1], "oscillator": {
            key: value for key, value in json.loads(
                (SIM_DIR / BENCH / "testbench" / "tb.json").read_text())["oscillator"].items()
            if key != "window"}},
        Path("tb.json")).tran.tstop / 1e-8)
    with tempfile.TemporaryDirectory() as tmp:
        for point in points:
            deck = Path(tmp) / "startup.spice"
            deck.write_text(startup_probes(runner.compose_deck(tb, pdk, point, num_threads=1)))
            found = runner.parse_measurements(_run(["ngspice", "-b", str(deck)], Path(tmp)))
            amplitudes = "  ".join(f"{found.get(f'amp{i}', float('nan')):.4f}" for i in range(windows))
            print(f"load code {point.sweep[0].label}, tail {point.sweep[1].label}: "
                  f"amplitude (V) per 10 ns from 0 ns: {amplitudes}")
            print(f"    frequency from 10 ns: {found.get('freq10', float('nan')) / 1e9:.4f} GHz, "
                  f"from 20 ns: {found.get('freq20', float('nan')) / 1e9:.4f} GHz")


PARTS = {"devices": devices, "fingers": fingers, "xyce": xyce, "startup": startup}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in PARTS:
        sys.exit(f"usage: {Path(sys.argv[0]).name} {{{'|'.join(PARTS)}}}")
    PARTS[sys.argv[1]]()
