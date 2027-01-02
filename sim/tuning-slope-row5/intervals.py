"""Rebuild the row 5 lock-interval report from recorded harness runs.

A sample is one load code at one set current and one PVT point. Its readings
are keyed by maximum time step. The two finest steps decide it when one is
half the other; a reading at one step only is a screen and supports nothing.
The longest window at each current decides that current. A join needs
consecutive eligible samples measured over the same window. A point whose
simulation failed is a gap until the same point, step and window is repeated
and completes; two completed readings of one point, step and window are
refused.
"""
import argparse
import csv
import io
import json
import math
import re
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parent
SIM = BENCH.parent
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(SIM / "top-frequency-row3"))
import qualify  # row 3's reader: pins, frozen inputs, transient echo, finite measurements
from harness import cli, corners, oscillator, report as harness_report
from harness.testbench import MANIFEST_NAME

LIMIT_HZ = 129_000  # DR-004 step and reference limit
SHARP_RATIO = 6  # size ratio of neighbouring same-sign changes whose midpoints --refine lists
FLOOR_V = 1e-3  # DR-004 late half peak-to-peak floor
REFERENCE_HZ = 2_578_125_000
# Each window: DUT bench, its counter reference, and their published records.
WINDOWS = (
    (BENCH, SIM / "reference-late-counter", [
        "20270101-090646-3ad5937", "20270101-090247-3ad5937", "20270101-090651-3ad5937",  # 3.125 ps screens
        "20270101-092514-6246908", "20270101-091742-835049c", "20270101-092520-6246908",  # 0.78125 ps
        "20270101-092516-6246908", "20270101-091747-835049c", "20270101-092521-6246908",  # 0.390625 ps
        "20270101-115337-2b14725", "20270101-115645-c833594",  # turns and two-sample spans
        "20270101-115639-c833594", "20270101-120437-c833594",  # local flattening
        "20270102-044600-f9f6060", "20270102-044604-f9f6060",  # midpoints beside sharp slope changes
        "20270102-055535-ab909bf", "20270102-055537-ab909bf",  # second round of the same
        "20270102-050512-2f58b89",  # slow MOS, maximum resistors, -40 C, 3.63 V: 3.125 ps screen
        "20270102-054800-4f55f13", "20270102-054801-4f55f13",  # and its step pair
    ], qualify.REFERENCE_RECORDS[:2]),
    (SIM / "tuning-slope-row5-long", SIM / "reference-late-counter-long", [
        "20270101-091955-ef3471f",  # 3.125 ps screen
        "20270101-093030-7f4f175",  # 0.78125 ps
        "20270101-093032-7f4f175",  # 0.390625 ps
        "20270101-115337-2b14725", "20270101-115624-c833594",  # code 30 turns
        "20270101-175042-ffcf1ac", "20270101-175047-ffcf1ac",  # code 30 above 2048 uA set at 3.63 V
        "20270101-182308-14bcf9f", "20270101-181733-eebb564",  # ten onset samples of codes 10-29
        "20270102-044605-f9f6060", "20270102-044608-f9f6060",  # code 30 midpoints beside sharp slope changes
        "20270102-044610-f9f6060",  # slow MOS, maximum resistors, -40 C: code 30 screen
        "20270102-051508-4f55f13", "20270102-051510-4f55f13",  # and its step pair
    ], ["20270101-091956-ef3471f", "20270101-092000-ef3471f"]),
    (SIM / "tuning-slope-row5-xlong", SIM / "reference-late-counter-xlong", [
        "20270101-181547-eebb564", "20270101-182149-14bcf9f",  # code 30 onset at 2.97 V, step pair
    ], ["20270101-160523-5edf327", "20270101-160526-5edf327"]),
    (SIM / "tuning-slope-row5-settle", SIM / "reference-late-counter-settle", [
        "20270101-181157-eebb564",  # seven onset samples, 0.78125 ps
        "20270101-181132-eebb564",  # 0.390625 ps: two completed, five ended with ngspice exit -9
        "20270101-183657-14bcf9f",  # 0.390625 ps repeat: codes 10 and 30 at 2.97 V
        "20270101-183708-14bcf9f",  # 0.390625 ps repeat: code 18 at 2.97 V
        "20270102-042005-b05c99a",  # 0.390625 ps repeat: codes 13 and 28 at 3.63 V
    ], ["20270101-175410-eebb564", "20270101-175526-eebb564"]),
)
TABLES = ("samples", "intervals", "codes")
POINT = re.compile(r"^(?P<corner>[a-z_]+)_(?P<temp>-?\d+)c_(?P<vdd>\d\.\d\d)v"
                   r"_load_code-(?P<code>\d+)_tail_current-(?P<ua>[\d.]+)u$")
SUSTAINED, NONE, UNRESOLVED = "sustained", "no observed oscillation", "unresolved persistence"
FAILED = "failed measurement"
OSCILLATING = ("eligible", "stress excursion", "unresolved convergence")


def reading_state(values):
    """One transient: persistent late periods, a quiet final quarter, or neither."""
    if values["clk_sustained"] == 1:
        return SUSTAINED
    return NONE if values["clk_vdiff_amp"] < FLOOR_V else UNRESOLVED


def excursions(checks, values):
    return sorted(name for name, check in checks.items() if values[name] > check["max"])


def deciding_pair(readings, references):
    """The two finest steps, if one halves the other and both have a reference bias."""
    steps = sorted(readings)
    if len(steps) < 2 or not math.isclose(steps[1], 2 * steps[0]):
        return None
    if any(step not in references for step in steps[:2]):
        raise ValueError(f"no reference run at {steps[0]:g} s or {steps[1]:g} s")
    return steps[1], steps[0]


def lowest_frequency(window, cycles):
    """DR-004 item 4: three periods fit the final quarter and N + 1 the whole window."""
    span = window[1] - window[0]
    return max(3 / (span / 4), (cycles + 1) / span)


def judge(checks, references, readings, floor_hz=0.0):
    """Classify one sample from its readings, ``{step: (raw evidence, values)}``."""
    over = {step: excursions(checks, values) for step, (_, values) in readings.items() if values is not None}
    states = {step: FAILED if values is None else reading_state(values) for step, (_, values) in readings.items()}
    if FAILED in states.values():
        return dict(pair=None, state=FAILED, states=states, over=over)
    pair = deciding_pair(readings, references)
    used = pair or readings
    if all(states[step] == NONE for step in used):
        state = NONE
    elif any(states[step] != SUSTAINED for step in used):
        state = UNRESOLVED
    elif any(readings[step][1]["clk_freq"] < floor_hz for step in used):
        state = "window too short"
    elif any(over[step] for step in used):
        state = "stress excursion"
    elif not pair:
        state = "incomplete step pair" if len(readings) > 1 or min(readings) in references else SUSTAINED
    else:
        bias = max(references[step] for step in pair)
        if bias >= LIMIT_HZ:
            raise ValueError("reference bias exceeds the allowance")
        change = abs(readings[pair[1]][1]["clk_freq"] - readings[pair[0]][1]["clk_freq"])
        state = "eligible" if change < LIMIT_HZ else "unresolved convergence"
    return dict(pair=pair, state=state, states=states, over=over)


def difference(low, high):
    """Frequency change from one eligible sample to the next, at both steps.

    Each reading reserves the whole step allowance, the reference's larger
    bias and half its last printed digit, as row 3 does. A difference of two
    readings reserves twice that.
    """
    if low["state"] != "eligible" or high["state"] != "eligible":
        return dict(sign=0, why="ineligible sample")
    if low["window_ns"] != high["window_ns"]:
        return dict(sign=0, why="different windows")
    if high["grid_index"] - low["grid_index"] > 2:
        return dict(sign=0, why="gap in current grid")
    coarse, fine = low["pair"]
    if high["pair"] != low["pair"]:
        return dict(sign=0, why="step pairs differ")
    guard = 2 * (LIMIT_HZ + low["bias"] + 0.05)
    d_coarse = high["freq"][coarse] - low["freq"][coarse]
    d_fine = high["freq"][fine] - low["freq"][fine]
    result = dict(coarse_Hz=d_coarse, fine_Hz=d_fine, guard_Hz=guard, sign=0)
    if min(abs(d_coarse), abs(d_fine)) <= guard:
        return {**result, "why": "unresolved difference"}
    if (d_coarse > 0) != (d_fine > 0):
        return {**result, "why": "steps disagree"}
    return {**result, "sign": 1 if d_fine > 0 else -1}


def lock_intervals(samples, joins):
    """Trim turn brackets and under-sampled stretches before joining.

    A resolved endpoint difference alone does not locate a turn. Withhold
    both sides of each turn or unresolved difference, even after refinement.
    Where a bench midpoint is still untested, also withhold isolated and
    nearly flat differences.
    Keep the measured signs in the sample table, including withheld ones.
    """
    # On the three-per-octave survey, even a same-sign dip in the size of
    # the change can hide two turns (e.g. 2.97 V, code 22). Withhold its
    # neighborhood until refined. Compare only equally spaced survey joins.
    for i in range(len(joins) - 2):
        left, middle, right = joins[i:i + 3]
        if not middle["sign"] or not left["sign"] == middle["sign"] == right["sign"]:
            continue
        if any(samples[j + 1]["grid_index"] - samples[j]["grid_index"] != 2 for j in range(i, i + 3)):
            continue
        if any(abs(middle[k]) < min(abs(left[k]), abs(right[k])) for k in ("coarse_Hz", "fine_Hz")):
            left["hold"] = middle["hold"] = right["hold"] = "refine local flattening"

    turns = []
    for i, join in enumerate(joins):
        low, high = samples[i:i + 2]
        if not join["sign"]:
            if join["why"] != "ineligible sample":
                turns.append(f"{low['set_uA']:.7g}-{high['set_uA']:.7g} uA ({join['why']})")
            continue
        if i and joins[i - 1]["sign"] == -join["sign"]:
            turns.append(f"{samples[i - 1]['set_uA']:.7g}-{high['set_uA']:.7g} uA (sign change)")
            joins[i - 1]["hold"] = join["hold"] = "turn bracket"
        elif any(j.get("why") == "unresolved difference" for j in joins[max(0, i - 1):i + 2]):
            join["hold"] = "beside unresolved difference"
        elif high["grid_index"] - low["grid_index"] > 1:
            # Even a perfectly balanced split needs two guarded changes.
            if min(abs(join["coarse_Hz"]), abs(join["fine_Hz"])) <= 2 * join["guard_Hz"]:
                join["hold"] = "refine flat span"

    intervals = []
    start = 0
    for i, join in enumerate(joins + [dict(sign=0)]):
        if join["sign"] and "hold" not in join:
            continue
        if i == start + 1 and samples[i]["grid_index"] - samples[start]["grid_index"] > 1:
            joins[start]["hold"] = "refine two-sample span"
        elif i > start:
            intervals.append((samples[start:i + 1], joins[start:i]))
        start = i + 1
    return intervals, turns


def code_report(samples):
    """Compare only neighbors in set current, including every gap."""
    joins = []
    for low, high in zip(samples, samples[1:]):
        join = difference(low, high)
        low["next"] = join
        joins.append(join)
    intervals, turns = lock_intervals(samples, joins)
    deciding = [s for s in samples if s["pair"]]

    # The largest-step survey has its own grid, without the fine-only
    # refinements. A failed or quiet screen interrupts that survey.
    screen_turns = []
    screen = max((step for s in samples for step in s["states"]), default=None)
    survey = [s for s in samples if screen in s["states"]]
    for a, b, c in zip(survey, survey[1:], survey[2:]):
        if any(s["states"][screen] != SUSTAINED or s["window_ns"] != a["window_ns"] for s in (a, b, c)):
            continue
        first, second = b["freq"][screen] - a["freq"][screen], c["freq"][screen] - b["freq"][screen]
        if first * second < 0:
            screen_turns.append(f"{a['set_uA']:.7g}-{c['set_uA']:.7g} uA")

    if not samples:
        kind = "not measured"
    elif any(s["state"] in OSCILLATING for s in deciding):
        kind = "sustained oscillation, rated interval" if intervals else "sustained oscillation, NO rated interval"
    elif all(state == NONE for s in samples for state in s["states"].values()):
        kind = NONE
    elif any(s["state"] == FAILED for s in samples):
        kind = "unresolved, failed measurement"
    elif not deciding:
        kind = "unresolved, single step only"
    else:
        kind = "unresolved, no sample sustained at both steps"
    return dict(kind=kind, intervals=intervals, turns=turns, screen_turns=screen_turns,
                screen_ps=None if screen is None else screen * 1e12)


def delivered(values, role, count):
    """Window-averaged current of one role's tail fingers, mean of the two stages, in uA."""
    return sum(values[f"{role}_tail_{stage}_finger_{i}"]
               for stage in (1, 2) for i in range(1, count + 1)) * 1e6 / 2


def build_sample(tb, references, ua, readings, window, cycles):
    verdict = judge(tb.checks, references, readings, lowest_frequency(window, cycles))
    valid = {step: values for step, (_, values) in readings.items() if values is not None}
    sample = dict(verdict, set_uA=ua, readings=readings, window_ns=window_label(window),
                  freq={step: values["clk_freq"] for step, values in valid.items()})
    if valid:
        finest = valid[min(valid)]
        used = verdict["pair"] or valid
        sample.update(amp=finest["clk_vdiff_amp"], loop_uA=delivered(finest, "loop", 16),
                      takeoff_uA=delivered(finest, "takeoff", 2),
                      margins=qualify.margins(tb.evidence.stress_devices, [valid[step] for step in used]))
    if verdict["pair"]:
        sample["bias"] = max(references[step] for step in verdict["pair"])
    return sample


def identity(pvt, code):
    corner, temp, vdd = pvt
    c = corners.resolve_corners([corner])[0]
    return dict(rail_V=vdd, MOS=c.section("mos"), resistor=c.section("resistor"), temp_C=temp, code=code)


def sample_row(pvt, code, s):
    row = dict(identity(pvt, code), loop_set_uA=s["set_uA"], takeoff_set_uA=s["set_uA"] * 0.1, state=s["state"],
               window_ns=s["window_ns"])
    # Show all available steps, even a lone repeat or a failed log.
    extras = sorted(set(s["readings"]) - set(s["pair"] or ()), reverse=True)
    steps = {"screen" if i == 0 else f"unpaired_{i}": step for i, step in enumerate(extras)}
    if s["pair"]:
        steps.update(zip(("coarse", "fine"), s["pair"]))
    for name, step in steps.items():
        source, values = s["readings"][step]
        row.update({f"{name}_ps": step * 1e12, f"{name}_Hz": s["freq"].get(step, ""),
                    f"{name}_state": s["states"][step],
                    f"{name}_excursions": len(s["over"][step]) if values is not None else "",
                    f"{name}_log": source})
    if "amp" in s:
        row.update(late_half_pp_V=s["amp"], loop_uA=s["loop_uA"], takeoff_uA=s["takeoff_uA"])
    if s["pair"]:
        fine = s["readings"][s["pair"][1]][1]
        row.update(change_Hz=abs(row["fine_Hz"] - row["coarse_Hz"]) if s["state"] in OSCILLATING else "",
                   reference_bias_Hz=s["bias"], first_crossing_s=fine["clk_t_first"], last_crossing_s=fine["clk_t_last"])
        join = s.get("next")
        if join and "fine_Hz" in join:
            row.update(next_coarse_diff_Hz=join["coarse_Hz"], next_fine_diff_Hz=join["fine_Hz"],
                       next_diff_guard_Hz=join["guard_Hz"],
                       next_sign={1: "rising", -1: "falling", 0: join.get("why", "")}[join["sign"]])
            row["next_withheld"] = join.get("hold", "")
    row.update(s.get("margins", {}))
    return row


def interval_row(pvt, code, members, joins):
    coarse, fine = members[0]["pair"]
    freqs = [s["freq"][fine] for s in members]
    return dict(identity(pvt, code), sign="rising" if joins[0]["sign"] > 0 else "falling", samples=len(members),
                window_ns=members[0]["window_ns"],
                set_low_uA=members[0]["set_uA"], set_high_uA=members[-1]["set_uA"],
                loop_low_uA=members[0]["loop_uA"], loop_high_uA=members[-1]["loop_uA"],
                f_at_low_Hz=freqs[0], f_at_high_Hz=freqs[-1], span_low_Hz=min(freqs), span_high_Hz=max(freqs),
                coarse_ps=coarse * 1e12, fine_ps=fine * 1e12,
                largest_step_change_Hz=max(abs(s["freq"][fine] - s["freq"][coarse]) for s in members),
                smallest_difference_Hz=min(min(abs(j["coarse_Hz"]), abs(j["fine_Hz"])) for j in joins),
                difference_guard_Hz=joins[0]["guard_Hz"],
                smallest_late_half_pp_V=min(s["amp"] for s in members),
                **{name: min(s["margins"][name] for s in members) for name in members[0]["margins"]})


def point_id(pvt, code, set_ua):
    return f"{pvt[0]}_{pvt[1]}c_{pvt[2]}v_load_code-{code}_tail_current-{set_ua:.7g}u"


def evidence_path(run, name):
    """Where one point's raw evidence is: its own log, or its block of a compact bundle's one file."""
    if run.get("compact"):
        return f"{run['folder']}/{harness_report.COMPACT_FILENAME}#{name}"
    return f"{run['folder']}/{name}.log"


def all_pvt():
    grid = corners.build_grid(corners.resolve_corners(["mos_x_res"]), [-40, 25, 125], [2.97, 3.30, 3.63])
    return sorted(((p.corner.name, f"{p.temp_c:g}", f"{p.vdd:.2f}") for p in grid),
                  key=lambda pvt: (pvt[2], pvt[0], float(pvt[1])))


def window_label(window):
    return "" if window is None else f"{window[0] * 1e9:g}-{window[1] * 1e9:g}"


def reduce(tb, references, runs):
    """Returns the three tables.

    ``runs`` holds ``dict(folder, window, cycles, step, points)``, ``folder``
    being the run's evidence folder under ``sim/``. A run recorded in the
    compact evidence form also holds ``compact=True``. ``references`` is
    ``{window: {step: bias}}``.
    """
    axis, = (axis for axis in tb.sweep if axis.name == "tail_current")
    grid = {float(label.removesuffix("u")): i for i, label in enumerate(axis.labels)}
    readings, cycles = {}, {}
    for run in runs:
        cycles[run["window"]] = run["cycles"]
        for name, values in run["points"].items():
            match = POINT.match(name)
            if not match:
                raise ValueError(f"{run['folder']}: {name} is not a row 5 point")
            code = ((match["corner"], match["temp"], match["vdd"]), int(match["code"]))
            steps = readings.setdefault(code, {}).setdefault(float(match["ua"]), {}).setdefault(run["window"], {})
            earlier = steps.get(run["step"])
            if earlier is not None and earlier[1] is not None and values is not None:
                raise ValueError(f"{name}: duplicate measurement at {run['step']} s")
            # A failed attempt holds no reading. A completed repeat of the same point at the same
            # step and window stands in its place; the failed log stays in its own record.
            if earlier is None or values is not None:
                steps[run["step"]] = (evidence_path(run, name), values)

    tables = {name: [] for name in TABLES}
    for pvt in all_pvt():
        for code in range(32):
            samples, superseded = [], []
            for ua, windows in sorted(readings.get((pvt, code), {}).items()):
                longest = max(windows, key=lambda w: w[1] - w[0])
                for window, steps in sorted(windows.items()):
                    sample = build_sample(tb, references[window], ua, steps, window, cycles[window])
                    sample["grid_index"] = grid[ua]
                    if window == longest:
                        samples.append(sample)
                    else:
                        sample["state"] = "superseded by the longer window"
                        superseded.append(sample)
            report = code_report(samples)
            label = "; ".join(sorted({s["window_ns"] for s in samples}))
            tables["samples"] += [sample_row(pvt, code, s) for s in samples + superseded]
            tables["intervals"] += [interval_row(pvt, code, *pair) for pair in report["intervals"]]
            currents = [s["set_uA"] for s in samples]
            tables["codes"].append(dict(
                identity(pvt, code), result=report["kind"], intervals=len(report["intervals"]),
                window_ns=label, samples=len(samples), deciding_samples=sum(bool(s["pair"]) for s in samples),
                eligible_samples=sum(s["state"] == "eligible" for s in samples),
                set_low_uA=min(currents, default=""), set_high_uA=max(currents, default=""),
                brackets_between_intervals="; ".join(report["turns"]),
                largest_step_ps=report["screen_ps"] or "",
                largest_step_sign_change_brackets="; ".join(report["screen_turns"])))
    return tables


def build_tables(dut_records=None, reference_records=None, window_bench=BENCH.name, windows=None):
    """Read every window's published records, or the given ones for one window's bench.

    ``windows`` replaces the published record lists, for a reducer that adds runs of its own (row 4).
    """
    references, runs = {}, []
    for bench, reference_bench, duts, refs in WINDOWS if windows is None else windows:
        if dut_records is not None:
            if bench.name != window_bench:
                continue
            duts, refs = dut_records, reference_records
        tb = cli.load(bench)
        block = json.loads(tb.manifest_bytes)["oscillator"]
        window = tuple(oscillator.parse_time(block[key], f"'{oscillator.MANIFEST_KEY}.{key}'",
                                             tb.directory / MANIFEST_NAME) for key in ("t_start", "t_stop"))
        tstop = window[1] + 1e-9
        reference, biases = cli.load(reference_bench), references.setdefault(window, {})
        for record in refs:
            step, points = qualify.read_run(reference, record, tstop)
            reading = points["tt_25c_3.30v"]
            if reading["osc_sustained"] != 1:
                raise ValueError(f"{record}: reference persistence failed")
            biases[step] = abs(reading["osc_freq"] - REFERENCE_HZ)
        for record in duts:
            step, points = qualify.read_run(tb, record, tstop, include_failed=True)
            runs.append(dict(folder=f"{bench.name}/corners/{record}", window=window, cycles=block["cycles"],
                             step=step, points=points,
                             compact=(bench / "corners" / record / harness_report.COMPACT_FILENAME).is_file()))
    return reduce(cli.load(BENCH), references, runs)


def render(rows):
    stream = io.StringIO()
    columns = dict.fromkeys(key for row in rows for key in row)
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def summary(tables):
    """Per rail: how each of the 45 x 32 corner codes stands, and whether the rail is qualified."""
    lines = []
    for rail in ("2.97", "3.30", "3.63"):
        rows = [row for row in tables["codes"] if row["rail_V"] == rail]
        counts = {}
        for row in rows:
            counts[row["result"]] = counts.get(row["result"], 0) + 1
        combination = lambda r: (r["MOS"], r["resistor"], r["temp_C"])
        measured = {combination(r) for r in rows if r["result"] != "not measured"}
        whole = measured - {combination(r) for r in rows if r["result"] == "not measured"}
        closed = all(r["result"] in ("sustained oscillation, rated interval", NONE) for r in rows)
        lines.append(f"{rail} V: {len(whole)}/45 combinations measured at every code, {len(measured - whole)} at some codes; "
                     + "; ".join(f"{n} {kind}" for kind, n in sorted(counts.items()))
                     + f"; qualification {'met on these samples' if closed else 'OPEN'}")
    return lines


def corner_name(row):
    """The harness's name of a table row's process corner, as its point IDs spell it."""
    name, = (c.name for c in corners.resolve_corners(["mos_x_res"])
             if (c.section("mos"), c.section("resistor")) == (row["MOS"], row["resistor"]))
    return name


def placement(tables):
    """Point IDs for the deciding step pairs, from screen records.

    Every screen sample that is sustained inside the ratings, so adjacent
    deciding samples are adjacent screen samples. A code with no observed
    oscillation gets three currents across the range.
    """
    quiet = {tuple(row[k] for k in ("rail_V", "MOS", "resistor", "temp_C", "code"))
             for row in tables["codes"] if row["result"] == NONE}
    for row in tables["samples"]:
        key = tuple(row[k] for k in ("rail_V", "MOS", "resistor", "temp_C", "code"))
        if "screen_log" in row and (row["state"] == SUSTAINED
                                    or key in quiet and row["loop_set_uA"] in (64.0, 512.0, 5160.637)):
            yield point_id((corner_name(row), row["temp_C"], row["rail_V"]), row["code"], row["loop_set_uA"])


def refinement(tables, grid, ratio=SHARP_RATIO):
    """Point IDs of the untested midpoints beside a sharp change of slope.

    Two consecutive resolved changes of one sign whose sizes per grid spacing
    differ by ``ratio`` or more can hide a pair of turns that the
    local-flattening rule, which needs a dip on both sides, does not see. The
    midpoint of either change is listed if the bench grid has one and no
    sample is there. Pairs with both changes already withheld are left out.
    """
    index = {ua: i for i, ua in enumerate(grid)}
    codes = {}
    for row in tables["samples"]:
        if row["state"] != "superseded by the longer window":
            codes.setdefault(tuple(row[k] for k in ("rail_V", "MOS", "resistor", "temp_C", "code")), []).append(row)
    for rows in codes.values():
        joins = [dict(at=index[low["loop_set_uA"]], width=index[high["loop_set_uA"]] - index[low["loop_set_uA"]],
                      change=low["next_fine_diff_Hz"], held=low["next_withheld"], row=low)
                 if low.get("next_sign") in ("rising", "falling") else None for low, high in zip(rows, rows[1:])]
        listed = {}
        for a, b in zip(joins, joins[1:]):
            if not a or not b or a["change"] * b["change"] < 0 or a["held"] and b["held"]:
                continue
            slopes = sorted(abs(j["change"]) / j["width"] for j in (a, b))
            if slopes[1] >= ratio * slopes[0]:
                listed.update({j["at"] + 1: j["row"] for j in (a, b) if j["width"] == 2})
        for at, row in sorted(listed.items()):
            pvt = (corner_name(row), row["temp_C"], row["rail_V"])
            yield row["window_ns"], point_id(pvt, row["code"], grid[at])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed tables against the records")
    parser.add_argument("--write", action="store_true", help="rewrite the committed tables")
    parser.add_argument("--place", action="store_true",
                        help="print the point IDs the deciding step pairs take, from the screen records in --dut")
    parser.add_argument("--refine", action="store_true",
                        help="print the window and point ID of each untested midpoint beside a sharp change of slope")
    parser.add_argument("--dut", nargs="+", metavar="RECORD", help="judge these DUT record IDs instead")
    parser.add_argument("--reference", nargs="+", metavar="RECORD", help="reference record IDs for --dut")
    parser.add_argument("--bench", default=BENCH.name, choices=[bench.name for bench, *_ in WINDOWS],
                        help="the window's bench that --dut and --reference were recorded on")
    args = parser.parse_args(argv)
    if bool(args.dut) != bool(args.reference):
        parser.error("--dut and --reference must be given together")
    tables = build_tables(args.dut, args.reference, args.bench)
    if args.place:
        print("\n".join(placement(tables)))
        return
    if args.refine:
        axis, = (axis for axis in cli.load(BENCH).sweep if axis.name == "tail_current")
        for window, point in refinement(tables, [float(label.removesuffix("u")) for label in axis.labels]):
            print(window, point)
        return
    rendered = {name: render(tables[name]) for name in TABLES}
    if args.check:
        stale = [name for name in TABLES if (BENCH / f"{name}.csv").read_text() != rendered[name]]
        if stale:
            sys.exit(f"row 5 tables are stale: {', '.join(stale)}")
    elif args.write:
        for name in TABLES:
            (BENCH / f"{name}.csv").write_text(rendered[name])
    print("\n".join(summary(tables)))


if __name__ == "__main__":
    main()
