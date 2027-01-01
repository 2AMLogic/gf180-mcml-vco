"""Rebuild the row 5 lock-interval report from recorded harness runs.

A sample is one load code at one set current and one PVT point. Its readings
are keyed by maximum time step. The two finest steps decide it when one is
half the other; a reading at one step only is a screen and supports nothing.
A code measured over the longer window is judged on that window alone.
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
from harness import cli, corners

LIMIT_HZ = 129_000  # DR-004 step and reference limit
FLOOR_V = 1e-3  # DR-004 late half peak-to-peak floor
REFERENCE_HZ = 2_578_125_000
# Each window: DUT bench, its counter reference, and their published records.
WINDOWS = (
    (BENCH, SIM / "reference-late-counter", [
        "20270101-090646-3ad5937", "20270101-090247-3ad5937", "20270101-090651-3ad5937",  # 3.125 ps screens
        "20270101-092514-6246908", "20270101-091742-835049c", "20270101-092520-6246908",  # 0.78125 ps
        "20270101-092516-6246908", "20270101-091747-835049c", "20270101-092521-6246908",  # 0.390625 ps
    ], qualify.REFERENCE_RECORDS[:2]),
    (SIM / "tuning-slope-row5-long", SIM / "reference-late-counter-long", [
        "20270101-091955-ef3471f",  # 3.125 ps screen
        "20270101-093030-7f4f175",  # 0.78125 ps
        "20270101-093032-7f4f175",  # 0.390625 ps
    ], ["20270101-091956-ef3471f", "20270101-092000-ef3471f"]),
)
TABLES = ("samples", "intervals", "codes")
POINT = re.compile(r"^(?P<corner>[a-z_]+)_(?P<temp>-?\d+)c_(?P<vdd>\d\.\d\d)v"
                   r"_load_code-(?P<code>\d+)_tail_current-(?P<ua>[\d.]+)u$")
SUSTAINED, NONE, UNRESOLVED = "sustained", "no observed oscillation", "unresolved persistence"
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
    """Classify one sample from its readings, ``{step: (log folder, values)}``."""
    over = {step: excursions(checks, values) for step, (_, values) in readings.items()}
    states = {step: reading_state(values) for step, (_, values) in readings.items()}
    pair = deciding_pair(readings, references)
    used = pair or (max(readings),)
    if all(states[step] == NONE for step in used):
        state = NONE
    elif any(states[step] != SUSTAINED for step in used):
        state = UNRESOLVED
    elif any(readings[step][1]["clk_freq"] < floor_hz for step in used):
        state = "window too short"
    elif any(over[step] for step in used):
        state = "stress excursion"
    elif not pair:
        state = SUSTAINED
    else:
        bias = max(references[step] for step in pair)
        if bias >= LIMIT_HZ:
            raise ValueError("reference bias exceeds the allowance")
        change = abs(readings[pair[1]][1]["clk_freq"] - readings[pair[0]][1]["clk_freq"])
        state = "eligible" if change < LIMIT_HZ else "unresolved convergence"
    return dict(pair=pair, state=state, states=states, over=over)


def difference(references, low, high):
    """Frequency change from one eligible sample to the next, at both steps.

    Each reading reserves the whole step allowance, the reference's larger
    bias and half its last printed digit, as row 3 does. A difference of two
    readings reserves twice that.
    """
    coarse, fine = low["pair"]
    if high["pair"] != low["pair"]:
        return dict(sign=0, why="step pairs differ")
    guard = 2 * (LIMIT_HZ + max(references[coarse], references[fine]) + 0.05)
    d_coarse = high["freq"][coarse] - low["freq"][coarse]
    d_fine = high["freq"][fine] - low["freq"][fine]
    result = dict(coarse_Hz=d_coarse, fine_Hz=d_fine, guard_Hz=guard, sign=0)
    if min(abs(d_coarse), abs(d_fine)) <= guard:
        return {**result, "why": "unresolved difference"}
    if (d_coarse > 0) != (d_fine > 0):
        return {**result, "why": "steps disagree"}
    return {**result, "sign": 1 if d_fine > 0 else -1}


def screen_breaks(between, sign):
    """Why single-step samples between two deciding currents forbid joining them.

    ``between`` runs from the lower deciding sample to the upper one. Every
    sample must be sustained inside the ratings at one common step and ordered
    the way the deciding pair is.
    """
    if len(between) < 3:
        return ""
    common = set.intersection(*(set(s["freq"]) for s in between))
    screen = max(common, default=None)
    if screen is None:
        return "no common step between"
    if any(s["states"][screen] != SUSTAINED or s["over"][screen] for s in between):
        return "gap between"
    series = [s["freq"][screen] for s in between]
    if any((b - a) * sign <= 0 for a, b in zip(series, series[1:])):
        return "reversal between"
    return ""


def code_report(references, samples):
    """Intervals, turns and the class of one code at one PVT point.

    ``samples`` are in rising set current. A lock interval is a run of
    consecutive deciding samples, all eligible, whose differences keep one
    resolved sign and whose intermediate screen samples agree.
    """
    deciding = [s for s in samples if s["pair"]]
    place = {id(s): n for n, s in enumerate(samples)}
    joins = []
    for low, high in zip(deciding, deciding[1:]):
        if low["state"] != "eligible" or high["state"] != "eligible":
            joins.append(dict(sign=0, why="ineligible sample"))
            continue
        join = difference(references, low, high)
        if join["sign"]:
            why = screen_breaks(samples[place[id(low)]:place[id(high)] + 1], join["sign"])
            if why:
                join.update(sign=0, why=why)
        joins.append(join)
        low["next"] = join

    intervals, turns, start = [], [], 0
    for i, join in enumerate(joins + [dict(sign=0, why="")]):
        if i > start and join["sign"] != joins[start]["sign"]:
            intervals.append((deciding[start:i + 1], joins[start:i]))
        if i < len(joins) and join["sign"] == 0:
            if join["why"] != "ineligible sample":
                turns.append(f"{deciding[i]['set_uA']:g}-{deciding[i + 1]['set_uA']:g} uA ({join['why']})")
            start = i + 1
        elif i and i < len(joins) and joins[i - 1]["sign"] not in (0, join["sign"]):
            turns.append(f"{deciding[i - 1]['set_uA']:g}-{deciding[i + 1]['set_uA']:g} uA (sign change)")
            start = i

    # Sign changes along the code's largest sampled step alone: located, not confirmed.
    screen_turns = []
    steps = {step for s in samples for step in s["freq"]}
    screen = max(steps, default=None)
    held = [s for s in samples if s["states"].get(screen) == SUSTAINED]
    for a, b, c in zip(held, held[1:], held[2:]):
        first, second = b["freq"][screen] - a["freq"][screen], c["freq"][screen] - b["freq"][screen]
        if first * second < 0:
            screen_turns.append(f"{a['set_uA']:g}-{c['set_uA']:g} uA")

    if not samples:
        kind = "not measured"
    elif any(s["state"] in OSCILLATING for s in deciding):
        kind = "sustained oscillation, rated interval" if intervals else "sustained oscillation, NO rated interval"
    elif all(state == NONE for s in samples for state in s["states"].values()):
        kind = NONE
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


def build_sample(tb, references, key, readings, floor_hz):
    verdict = judge(tb.checks, references, readings, floor_hz)
    finest = readings[min(readings)][1]
    sample = dict(verdict, set_uA=key[-1], readings=readings,
                  freq={step: values["clk_freq"] for step, (_, values) in readings.items()},
                  amp=finest["clk_vdiff_amp"], loop_uA=delivered(finest, "loop", 16),
                  takeoff_uA=delivered(finest, "takeoff", 2))
    used = verdict["pair"] or (max(readings),)
    if verdict["pair"]:
        sample["bias"] = max(references[step] for step in verdict["pair"])
    sample["margins"] = qualify.margins(tb.evidence.stress_devices, [readings[step][1] for step in used])
    return sample


def identity(pvt, code):
    corner, temp, vdd = pvt
    c = corners.resolve_corners([corner])[0]
    return dict(rail_V=vdd, MOS=c.section("mos"), resistor=c.section("resistor"), temp_C=temp, code=code)


def sample_row(pvt, code, s, window):
    row = dict(identity(pvt, code), loop_set_uA=s["set_uA"], takeoff_set_uA=s["set_uA"] * 0.1, state=s["state"],
               window_ns=window)
    screen = max(s["readings"])
    if not s["pair"] or screen not in s["pair"]:
        folder, values = s["readings"][screen]
        row.update(screen_ps=screen * 1e12, screen_Hz=values["clk_freq"], screen_state=s["states"][screen],
                   screen_excursions=len(s["over"][screen]),
                   screen_log=f"{folder}/{point_id(pvt, code, s['set_uA'])}.log")
    row.update(late_half_pp_V=s["amp"], loop_uA=s["loop_uA"], takeoff_uA=s["takeoff_uA"])
    if s["pair"]:
        for name, step in zip(("coarse", "fine"), s["pair"]):
            folder, values = s["readings"][step]
            row.update({f"{name}_ps": step * 1e12, f"{name}_Hz": values["clk_freq"],
                        f"{name}_state": s["states"][step], f"{name}_excursions": len(s["over"][step]),
                        f"{name}_log": f"{folder}/{point_id(pvt, code, s['set_uA'])}.log"})
        fine = s["readings"][s["pair"][1]][1]
        row.update(change_Hz=abs(row["fine_Hz"] - row["coarse_Hz"]) if s["state"] in OSCILLATING else "",
                   reference_bias_Hz=s["bias"], first_crossing_s=fine["clk_t_first"], last_crossing_s=fine["clk_t_last"])
        join = s.get("next")
        if join and "fine_Hz" in join:
            row.update(next_coarse_diff_Hz=join["coarse_Hz"], next_fine_diff_Hz=join["fine_Hz"],
                       next_diff_guard_Hz=join["guard_Hz"],
                       next_sign={1: "rising", -1: "falling", 0: join.get("why", "")}[join["sign"]])
    row.update(s["margins"])
    return row


def interval_row(pvt, code, window, members, joins):
    coarse, fine = members[0]["pair"]
    freqs = [s["freq"][fine] for s in members]
    return dict(identity(pvt, code), sign="rising" if joins[0]["sign"] > 0 else "falling", samples=len(members),
                window_ns=window,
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


def all_pvt():
    grid = corners.build_grid(corners.resolve_corners(["mos_x_res"]), [-40, 25, 125], [2.97, 3.30, 3.63])
    return sorted(((p.corner.name, f"{p.temp_c:g}", f"{p.vdd:.2f}") for p in grid),
                  key=lambda pvt: (pvt[2], pvt[0], float(pvt[1])))


def window_label(window):
    return "" if window is None else f"{window[0] * 1e9:g}-{window[1] * 1e9:g}"


def reduce(tb, references, runs):
    """Returns the three tables.

    ``runs`` holds ``dict(folder, window, cycles, step, points)``, ``folder``
    being the run's log folder under ``sim/``. ``references`` is
    ``{window: {step: bias}}``.
    """
    readings, cycles = {}, {}
    for run in runs:
        cycles[run["window"]] = run["cycles"]
        for name, values in run["points"].items():
            match = POINT.match(name)
            if not match:
                raise ValueError(f"{run['folder']}: {name} is not a row 5 point")
            code = ((match["corner"], match["temp"], match["vdd"]), int(match["code"]))
            steps = readings.setdefault(code, {}).setdefault(run["window"], {}).setdefault(float(match["ua"]), {})
            if run["step"] in steps:
                raise ValueError(f"{name}: duplicate measurement at {run['step']} s")
            steps[run["step"]] = (run["folder"], values)

    tables = {name: [] for name in TABLES}
    for pvt in all_pvt():
        for code in range(32):
            # The longest window measured for the code supersedes the shorter ones.
            windows = readings.get((pvt, code), {})
            window = max(windows, key=lambda w: w[1] - w[0], default=None)
            built = {w: [build_sample(tb, references[w], (pvt, code, ua), steps, lowest_frequency(w, cycles[w]))
                         for ua, steps in sorted(windows[w].items())] for w in windows}
            samples, label = built.get(window, []), window_label(window)
            report = code_report(references.get(window, {}), samples)
            tables["samples"] += [sample_row(pvt, code, s, label) for s in samples]
            for other in sorted(set(windows) - {window}):
                for s in built[other]:
                    s["state"] = "superseded by the longer window"
                    tables["samples"].append(sample_row(pvt, code, s, window_label(other)))
            tables["intervals"] += [interval_row(pvt, code, label, *pair) for pair in report["intervals"]]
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


def seconds(text):
    return float(text[:-1]) * 1e-9 if text.endswith("n") else float(text)


def build_tables(dut_records=None, reference_records=None, window_bench=BENCH.name):
    """Read every window's published records, or the given ones for one window's bench."""
    references, runs = {}, []
    for bench, reference_bench, duts, refs in WINDOWS:
        if dut_records is not None:
            if bench.name != window_bench:
                continue
            duts, refs = dut_records, reference_records
        tb = cli.load(bench)
        block = json.loads(tb.manifest_bytes)["oscillator"]
        window = (seconds(block["t_start"]), seconds(block["t_stop"]))
        tstop = window[1] + 1e-9
        reference, biases = cli.load(reference_bench), references.setdefault(window, {})
        for record in refs:
            step, points = qualify.read_run(reference, record, tstop)
            reading = points["tt_25c_3.30v"]
            if reading["osc_sustained"] != 1:
                raise ValueError(f"{record}: reference persistence failed")
            biases[step] = abs(reading["osc_freq"] - REFERENCE_HZ)
        for record in duts:
            step, points = qualify.read_run(tb, record, tstop)
            runs.append(dict(folder=f"{bench.name}/corners/{record}", window=window, cycles=block["cycles"],
                             step=step, points=points))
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
        measured = {(r["MOS"], r["resistor"], r["temp_C"]) for r in rows if r["result"] != "not measured"}
        closed = all(r["result"] in ("sustained oscillation, rated interval", NONE) for r in rows)
        lines.append(f"{rail} V: {len(measured)}/45 combinations measured; "
                     + "; ".join(f"{n} {kind}" for kind, n in sorted(counts.items()))
                     + f"; qualification {'met on these samples' if closed else 'OPEN'}")
    return lines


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
            yield Path(row["screen_log"]).stem


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed tables against the records")
    parser.add_argument("--write", action="store_true", help="rewrite the committed tables")
    parser.add_argument("--place", action="store_true",
                        help="print the point IDs the deciding step pairs take, from the screen records in --dut")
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
