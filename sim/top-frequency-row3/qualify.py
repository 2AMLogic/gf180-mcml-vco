"""Rebuild the row 3 table from frozen harness inputs and full simulator logs."""
import argparse
import csv
import hashlib
import io
import json
import math
import re
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parent
SIM = BENCH.parent
sys.path.insert(0, str(SIM))
from harness import cli, corners, oscillator, report, runner, stress

# The published logs predate the transient echo. Pin each record that names
# the transient and its point logs together with those logs.
PUBLISHED_RUNS = BENCH / "published-runs.sha256"
TARGET_HZ = 2_579_414_062.5
STRETCH_HZ = 2_837_355_468.75
REFERENCE_HZ = 2_578_125_000
LIMIT_HZ = 129_000
REFERENCE_RECORDS = ["20261231-235334-50f463b", "20261231-235333-50f463b", "20270101-000914-50f463b"]
DUT_RECORDS = [
    "20270101-001429-74b9ab3",  # 0.78125 ps, full setting list
    "20270101-002038-ed7cfe9",  # 0.390625 ps, full setting list
    "20270101-004318-e1375cf",  # 0.1953125 ps, fast-MOS refinements
]


def published_checksums():
    """Allow a symlinked checkout, but keep each published record and log distinct."""
    published = {}
    for line in PUBLISHED_RUNS.read_text().splitlines():
        digest, name = line.split("  ", 1)
        key = (SIM / name).resolve()
        if key in published:
            raise ValueError(f"{PUBLISHED_RUNS}: two published paths resolve to {key}")
        published[key] = digest
    return published


def read_evidence(path, published):
    """Read the file once, checking its original bytes at a published path."""
    key = path.resolve()
    if key not in published:
        return key.read_text(), False
    raw = key.read_bytes()
    if hashlib.sha256(raw).hexdigest() != published[key]:
        raise ValueError(f"{path}: differs from its published checksum")
    return raw.decode(), True


def read_run(tb, record_id, tstop=41e-9, *, include_failed=False):
    """Tie each log to its point, bench, PDK and actual transient step.

    Interval sweeps need failed points as explicit gaps (None). Never use
    partial measurements from their logs.

    A bundle kept in the compact evidence form (``corners/<record>/points.txt``,
    ``--evidence-form compact``) is read in place of per-point logs
    (:func:`read_compact`). A stress summary line there, the largest value of
    a device model and metric with one limit, stands for every device of its
    group: each reads as that largest value, which decides its check and
    gives the group's smallest margin. Nothing else is read per device from
    the compact form. A metric whose devices carry more than one limit stays
    per device in the file.
    """
    published = published_checksums()
    record = tb.experiment_dir / "records" / f"{record_id}.md"
    text, published_record = read_evidence(record, published)
    pdk = json.loads((SIM / "toolchain.json").read_text())["pdk_version"]
    if (f"gf180mcuD ({pdk}," not in text or "- ngspice: ngspice-47 " not in text
            or "- Toolchain pins: **satisfied**" not in text):
        raise ValueError(f"{record}: different PDK or simulator")
    folder = tb.experiment_dir / "corners" / record_id
    for source in [tb.directory / "tb.json", tb.netlist, *tb.dut, *(i.path for i in tb.inputs)]:
        frozen = (folder / "frozen" / source.name).read_bytes()
        if source.read_bytes() != frozen or hashlib.sha256(frozen).hexdigest() not in text:
            raise ValueError(f"{record}: frozen {source.name} differs from the bench")

    tran_line, = re.findall(r"^  - `(tran [^`]+)`$", text, re.M)
    tran = oscillator.parse_tran(tran_line, record)
    if tran.tstart != 0 or not math.isclose(tran.tstop, tstop):
        raise ValueError(f"{record}: wrong stress window")
    compact = folder / report.COMPACT_FILENAME
    if compact.is_file():
        body, published_file = read_evidence(compact, published)
        if published_record != published_file:
            raise ValueError(f"{compact}: published checksums must cover both the record and its file")
        readings = read_compact(tb, text, body, tran_line, include_failed, where=compact)
        if not readings:
            raise ValueError(f"{record}: no completed points")
        return tran.tmax, readings
    readings = {}
    for point, status, relative in re.findall(r"^- `([^\s`]+)` (\w+): log `([^`]+)`", text, re.M):
        path = folder / f"{point}.log"
        if path != tb.experiment_dir / relative or point in readings:
            raise ValueError(f"{record}: ambiguous raw log for {point}")
        if status != "ok":
            if include_failed:
                readings[point] = None
            continue
        log, published_log = read_evidence(path, published)
        if published_record != published_log:
            raise ValueError(f"{path}: published checksums must cover both the record and its log")
        if f"Circuit: * {tb.name} @ {point} --" not in log:
            raise ValueError(f"{path}: circuit identity differs")
        if not published_log:
            ran = re.findall(rf"^{runner.TRAN_ECHO}(.*)$", log, re.M)
            if ran != [tran_line]:
                raise ValueError(f"{path}: ran {ran}, not the maximum step in {record}: {tran_line}")
        values = runner.parse_measurements(log)
        if set(tb.measure) != set(values) or not all(math.isfinite(v) for v in values.values()):
            raise ValueError(f"{path}: incomplete or nonfinite measurements")
        readings[point] = values
    if not readings:
        raise ValueError(f"{record}: no completed points")
    return tran.tmax, readings


def read_compact(tb, text, body, tran_line, include_failed=False, *, where="points.txt"):
    """The points of a compact bundle, each tied to its record as a log is.

    ``text`` is the record's Markdown and ``body`` its bundle's
    ``points.txt``. The record's Raw evidence section names every point whose
    status is not ``ok``; each other block is a completed point. A block
    carries the deck title and the transient echo a log does, so the circuit
    identity and the step actually run are checked the same way.
    """
    _, _, rest = text.partition("\n## Raw evidence\n")
    if not _:
        raise ValueError(f"{where}: the record has no Raw evidence section")
    section = rest.split("\n## ", 1)[0]
    status = {}
    if "has status `ok`; none is listed here." not in section:
        status = dict(re.findall(r"^- `([^\s`]+)` (\w+)", section, re.M))
    members = {}
    for name, (model, metric) in stress.bench_groups(tb).items():
        members.setdefault(f"s_{model}_{metric}", []).append(name)
    lines = body.splitlines()
    starts = [i for i, line in enumerate(lines) if runner._COMPACT_POINT_RE.match(line)]
    readings = {}
    for n, start in enumerate(starts):
        point = runner._COMPACT_POINT_RE.match(lines[start]).group(1)
        if point in readings:
            raise ValueError(f"{where}: ambiguous raw block for {point}")
        if status.get(point, "ok") != "ok":
            if include_failed:
                readings[point] = None
            continue
        end = starts[n + 1] if n + 1 < len(starts) else len(lines)
        block = lines[start:end]
        joined = "\n".join(block) + "\n"
        if f"Circuit: * {tb.name} @ {point} --" not in joined:
            raise ValueError(f"{where}: circuit identity differs at {point}")
        ran = re.findall(rf"^{runner.TRAN_ECHO}(.*)$", joined, re.M)
        if ran != [tran_line]:
            raise ValueError(f"{where}: {point} ran {ran}, not the maximum step of its record: {tran_line}")
        (_, values), = runner.iter_compact_points(block)
        for key in [key for key in values if key.startswith("s_")]:
            for name in members.get(key, ()):
                values[name] = values[key]
            del values[key]
        if set(tb.measure) != set(values) or not all(math.isfinite(v) for v in values.values()):
            raise ValueError(f"{where}: incomplete or nonfinite measurements at {point}")
        readings[point] = values
    return readings


def planned_points(tb):
    grid = cli._grid(tb, corners.resolve_corners(tb.corners))
    selected = cli.select_artifact_ids(grid, BENCH / "settings.txt")
    mandated = corners.build_grid(corners.resolve_corners(["mos_x_res"]), [-40, 25, 125], [2.97, 3.30, 3.63])

    def pvt(point):
        return point.corner.sections, point.temp_c, point.vdd

    if len(selected) != 135 or set(map(pvt, selected)) != set(map(pvt, mandated)):
        raise ValueError("settings.txt must select one setting at each of the 135 DR-003 corners")
    return sorted(selected, key=lambda p: (p.vdd, p.corner.sections, p.temp_c))


def margins(devices, values):
    """Smallest physical headroom over both transients in each rating's own units."""
    result = {}
    for device in devices:
        if device["kind"] == "resistor":
            metrics = ("vres", "vsub", "ires")
        else:
            metrics = ("vds", "vgs", "vgd", "vgb", "vdb", "vsb", "vdb_fwd", "vsb_fwd")
        for metric in metrics:
            name = f"{device['name']}_{metric}"
            peak = max(v[name] for v in values)
            if metric == "ires":
                # HRES.11 reference is in mA per micrometre of drawn width.
                margin = (device["current_max_a"] - peak) * 1000 / device["width_um"]
                column = "res_current_margin_mA_per_um"
            elif metric.endswith("_fwd"):
                margin = device["vdb_fwd_max_v"] - peak
                column = f"{metric}_margin_V"
            else:
                margin = device["voltage_max_v"] - peak
                column = f"{metric}_margin_V"
            result[column] = min(margin, result.get(column, math.inf))
    return result


def frequency_state(coarse, fine, uncertainty):
    if abs(fine - coarse) >= LIMIT_HZ:
        return "unresolved convergence"
    if fine + uncertainty < TARGET_HZ:
        return "sampled shortfall"
    if fine - uncertainty < TARGET_HZ:
        return "unresolved at bound"
    return "qualified"


def compare(tb, point, samples, references):
    params = dict(point.sweep_params())
    set_ua = float(params["tail_current"].removesuffix("u"))
    code = sum(int(params[f"vco_load_pfet_bit_{i}"]) << i for i in range(5))
    row = dict(rail_V=f"{point.vdd:.2f}", MOS=point.corner.section("mos"), resistor=point.corner.section("resistor"),
               temp_C=point.temp_c, code=code, loop_set_uA=set_ua, takeoff_set_uA=set_ua * 0.1)
    if len(samples) < 2:
        return {**row, "result": "unresolved missing step"}
    samples.sort(reverse=True, key=lambda s: s[0])
    (coarse_step, coarse_id, a), (fine_step, fine_id, b) = samples[-2:]
    if coarse_step != 2 * fine_step:
        raise ValueError(f"{point.corner_id}: steps are not a halving pair")
    missing = [step for step in (coarse_step, fine_step) if step not in references]
    if missing:
        raise ValueError(f"{point.corner_id}: no reference run at {missing[0]:g} s")
    bias = max(references[step] for step in (coarse_step, fine_step))
    if bias >= LIMIT_HZ:
        raise ValueError(f"{point.corner_id}: reference bias exceeds the allowance")
    # Reserve the entire convergence allowance and the reference's worst bias,
    # including half of the 0.1 Hz last printed digit in its raw source logs.
    uncertainty = LIMIT_HZ + bias + 0.05
    fa, fb = a["clk_freq"], b["clk_freq"]
    state = frequency_state(fa, fb, uncertainty)
    if any(v["clk_sustained"] != 1 for v in (a, b)):
        state = "unresolved persistence"
    violations = [name for name, check in tb.checks.items()
                  if max(a[name], b[name]) > check["max"]]
    if violations:
        state = "stress excursion " + ", ".join(violations)

    row.update(result=state, stretch=state == "qualified" and fb - uncertainty >= STRETCH_HZ,
               coarse_ps=coarse_step * 1e12, fine_ps=fine_step * 1e12,
               coarse_Hz=fa, fine_Hz=fb, change_Hz=abs(fb - fa), uncertainty_Hz=uncertainty,
               late_half_pp_V=b["clk_vdiff_amp"], first_crossing_s=b["clk_t_first"], last_crossing_s=b["clk_t_last"])
    for role, count in (("loop", 16), ("takeoff", 2)):
        for stage in (1, 2):
            total = sum(b[f"{role}_tail_{stage}_finger_{i}"] for i in range(1, count + 1))
            row[f"{role}_{stage}_uA"] = total * 1e6
    row.update(margins(tb.evidence.stress_devices, (a, b)))
    # Keep the rejected larger-step reading visible when a corner needed refinement.
    if len(samples) > 2:
        prior_step, prior_id, prior = samples[-3]
        row.update(prior_coarse_ps=prior_step * 1e12, prior_coarse_Hz=prior["clk_freq"],
                   prior_change_Hz=abs(prior["clk_freq"] - fa),
                   prior_coarse_log=f"corners/{prior_id}/{point.corner_id}.log")
    row.update(coarse_log=f"corners/{coarse_id}/{point.corner_id}.log",
               fine_log=f"corners/{fine_id}/{point.corner_id}.log")
    return row


def build_table(dut_records=DUT_RECORDS, reference_records=REFERENCE_RECORDS):
    reference = cli.load(SIM / "reference-late-counter")
    references = {}
    for record in reference_records:
        step, points = read_run(reference, record)
        if step in references:
            raise ValueError(f"{record}: duplicate reference at {step} s")
        reading = points["tt_25c_3.30v"]
        if reading["osc_sustained"] != 1:
            raise ValueError(f"{record}: reference persistence failed")
        references[step] = abs(reading["osc_freq"] - REFERENCE_HZ)

    tb = cli.load(BENCH)
    if json.loads(tb.manifest_bytes)["stress"].get("mos_coverage") != "all_terminal_pairs":
        raise ValueError("full MOS body coverage is required")
    samples = {}
    for record in dut_records:
        step, points = read_run(tb, record)
        for name, values in points.items():
            per_step = samples.setdefault(name, {})
            if step in per_step:
                raise ValueError(f"{name}: duplicate measurement at {step} s")
            per_step[step] = (step, record, values)
    return [compare(tb, p, list(samples.get(p.corner_id, {}).values()), references) for p in planned_points(tb)]


def render(rows):
    stream = io.StringIO()
    columns = dict.fromkeys(key for row in rows for key in row)
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed table and all 135 witnesses")
    parser.add_argument("--dut", nargs="+", metavar="RECORD",
                        help="judge these DUT record IDs in place of the published ones")
    parser.add_argument("--reference", nargs="+", metavar="RECORD",
                        help="reference record IDs from the same replay as --dut")
    args = parser.parse_args(argv)
    if bool(args.dut) != bool(args.reference):
        parser.error("--dut and --reference must be given together")
    if args.dut and args.check:
        parser.error("--check verifies the published records; omit it with --dut")
    rows = build_table(args.dut or DUT_RECORDS, args.reference or REFERENCE_RECORDS)
    table = render(rows)
    unresolved = [row for row in rows if row["result"] != "qualified"]
    if args.check:
        if (BENCH / "corners.csv").read_text() != table or unresolved:
            sys.exit("row 3 table is stale or has unresolved corners")
        return
    sys.stdout.write(table)
    if args.dut:
        for row in unresolved:
            print(f"{row['rail_V']} V, {row['MOS']}/{row['resistor']}, {row['temp_C']} C: "
                  f"{row['result']}", file=sys.stderr)
        summary = (f"{len(rows) - len(unresolved)}/{len(rows)} corners qualified, "
                   f"{sum(bool(row.get('stretch')) for row in rows)} at stretch")
        if unresolved:
            sys.exit(summary)
        print(summary, file=sys.stderr)


if __name__ == "__main__":
    main()
