"""Rebuild the row 4 tuning-continuity report from the row 5 lock intervals.

Row 4 (DR-005) asks two things of the lock-interval frequency spans of one
PVT point. Merged, they must form one component that starts at the corner's
top frequency and contains 2,578,125,000 Hz. And each numerically adjacent
pair of load codes with lock intervals must share a frequency, even where a
third code bridges the two. The stretch asks the same component to contain
1,250,000,000 Hz.

This reducer takes no measurement of its own. It reads the row 5 records
through the row 5 reducer, with any refinement runs listed here, and the row 3
corner table. A span endpoint is the unrounded finer-step reading of an
interval's end sample and reserves that reading's numerical guard. Two
endpoints compare as resolved only when they differ by more than the sum of
their guards, and two spans share a frequency only if each end of one clears
the opposite end of the other that way. Guards differ between windows, so the
outermost reading is not always the end that decides. An undecided current, or
a change row 5 withheld without locating a turn, can also leave a gap or a
target unresolved where it could still add to a span. Neither kind of
uncertainty joins spans.

Completing an undecided sample can also make row 5 withhold a change beside
it, or reveal a new highest reading even outside a lock interval. A pass or
a gap that depends on the outcome is unresolved, with the measured endpoints kept.
"""
import argparse
import csv
import io
import itertools
import math
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
ROW5 = SIM / "tuning-slope-row5"
ROW3 = SIM / "top-frequency-row3"

NOMINAL_HZ = 2_578_125_000.0  # DR-005 item 3
STRETCH_HZ = 1_250_000_000.0  # DR-005 item 4
LIMIT_HZ = 129_000  # DR-004 step and reference limit
PRINT_HZ = 0.05  # half the last printed digit of the reference reading
RAILS = ("2.97", "3.30", "3.63")
KEY = ("rail_V", "MOS", "resistor", "temp_C")
RATED, QUIET, UNMEASURED = "sustained oscillation, rated interval", "no observed oscillation", "not measured"
ELIGIBLE = "eligible"
DECIDED = (ELIGIBLE, QUIET, "stress excursion")
TURN = "turn bracket"
GRID_PER_OCTAVE = 6  # the row 5 bench's tail_current axis
ANYWHERE = (-math.inf, 0.0), (math.inf, 0.0)  # a stretch without a limit either way
SHARED, APART, UNRESOLVED = "shared", "apart", "unresolved"
TABLES = ("corners", "components", "pairs", "codes", "intervals", "refinements")
# Row 5 bench runs taken for a row 4 comparison, by the bench that recorded
# them. They are read with the row 5 records and judged by the row 5 rules.
REFINEMENTS = {
    "tuning-slope-row5": [
        "20270101-223521-dc94a7c",  # refine-tt-25c.txt at 0.78125 ps
        "20270101-223547-dc94a7c",  # refine-tt-25c.txt at 0.390625 ps
    ],
}


def compare(high, low):
    """Whether the endpoint ``high`` lies above the endpoint ``low``.

    Each is ``(Hz, guard)``. Returns the margin, the reserved guard and
    ``shared`` (above by more than the guard), ``apart`` (below by more than
    the guard) or ``unresolved``.
    """
    margin, guard = high[0] - low[0], high[1] + low[1]
    return margin, guard, SHARED if margin > guard else APART if margin < -guard else UNRESOLVED


def lower_bound(value):
    return value[0] - value[1]


def upper_bound(value):
    return value[0] + value[1]


def overlap(a, b):
    """Whether two stretches share a frequency, by the comparison of their ends that decides it.

    ``shared`` needs every high end above every low end by more than both
    guards, and one resolved the other way makes them ``apart``. The outermost
    readings alone do not show this where guards differ. Returns the deciding
    margin, its guard and the verdict, then the low and high ends compared.
    """
    found = [(*compare(high, low), low, high) for high in (a["hi"], b["hi"]) for low in (a["lo"], b["lo"])]
    farthest = min(found, key=lambda c: c[0] + c[1])
    return farthest if farthest[2] == APART else min(found, key=lambda c: c[0] - c[1])


def within(value, low, high):
    """Whether ``value`` lies on ``[low, high]``, both ends guarded.

    ``value`` is a reading of its own, or an exact target with a zero guard.
    The reading that sets an end is on the span by definition, which its
    frequency alone cannot show.
    """
    above = compare(value, high)[2]
    if above != APART:
        return "no" if above == SHARED else UNRESOLVED
    return {SHARED: "yes", APART: "no"}.get(compare(value, low)[2], UNRESOLVED)


def span_of(row):
    """One lock interval as a frequency span. Its ends are its end samples."""
    falling = row["sign"] == "falling"
    low_ua, high_ua = (row["set_high_uA"], row["set_low_uA"]) if falling else (row["set_low_uA"], row["set_high_uA"])
    guard = row["difference_guard_Hz"] / 2  # one reading's share of the row 5 difference guard
    return dict(code=row["code"], sign=row["sign"], window_ns=row["window_ns"], samples=row["samples"],
                set_low_uA=row["set_low_uA"], set_high_uA=row["set_high_uA"],
                lo=(row["span_low_Hz"], guard), hi=(row["span_high_Hz"], guard), lo_uA=low_ua, hi_uA=high_ua)


def holds_current(span, ua):
    return span["set_low_uA"] <= ua <= span["set_high_uA"]


def change_between(low, high, spans):
    """What row 5 made of the change between two neighbouring samples of one code.

    Returns its slope, ``None`` where unresolved, and why row 5 left it out of
    the lock intervals, empty inside one.
    """
    for span in spans:
        if holds_current(span, low["loop_set_uA"]) and holds_current(span, high["loop_set_uA"]):
            return span["sign"], ""
    sign = low.get("next_sign")
    if sign in ("rising", "falling"):
        return sign, low.get("next_withheld") or "withheld"
    return None, sign or ("different windows" if low["window_ns"] != high["window_ns"] else "no comparison")


def sample_name(row):
    return f"{row['loop_set_uA']:.7g} uA ({row['state']})"


def grid_steps(low, high):
    """How many steps of the bench's six-per-octave current grid separate two samples."""
    return round(GRID_PER_OCTAVE * math.log2(high["loop_set_uA"] / low["loop_set_uA"]))


def bounds(low, between, high):
    """Whether two qualifying readings bound what the one undecided sample between them could add.

    They do if row 5 would compare it with both. An interval from one reading
    then either runs on to the other or turns at the sample, and row 5
    withholds a turn. Row 5 does not compare samples across windows or step
    pairs, or more than two grid steps apart. Where it would compare only one
    side, the sample can end an interval at any frequency.
    """
    return (all(low.get(name) == high.get(name) for name in ("window_ns", "coarse_ps", "fine_ps"))
            and max(grid_steps(low, between), grid_steps(between, high)) <= 2)


def comparable(row, pending):
    """Whether row 5 would compare a reading with ``pending`` once it qualifies at the steps it has."""
    steps = [step for step, _ in sample_steps(pending)[:2]]
    return (row["window_ns"] == pending["window_ns"]
            and grid_steps(*sorted((row, pending), key=lambda r: r["loop_set_uA"])) <= 2
            and (len(steps) < 2 or steps == [float(row["fine_ps"]), float(row["coarse_ps"])]))


def reading_reach(row, pending, retry):
    """What row 5 could still withhold beside a reading, without a turn, once ``pending`` qualifies.

    Row 5 locates a turn only between samples it compares. Otherwise it
    withholds the new change whatever its sign, which could then add all
    between the reading and the ``retry`` range. Between samples it does
    compare, a change inside the difference guard at either step is withheld
    like that.
    """
    here = row["fine_Hz"], reading_guard(row)
    low, high = retry.low, retry.high
    if comparable(row, pending):
        coarse, guard = row["coarse_Hz"], 2 * here[1]
        if retry.coarse_hz is None or abs(retry.coarse_hz - coarse) <= guard:
            # The fine reading can be one convergence allowance beyond the
            # coarse guard. This includes the entire fine guard because the
            # neighbour's own two readings converged.
            centre, radius = coarse, guard + LIMIT_HZ
        else:
            centre, radius = here[0], guard
        low = max(low, (centre - radius, here[1]))
        high = min(high, (centre + radius, here[1]))
        if low[0] > high[0]:
            return here, here
    return min(here, low, key=lower_bound), max(here, high, key=upper_bound)


def possible_stretches(spans, samples, guards=None):
    """Frequencies one code's lock intervals could still gain, each with the evidence it waits on.

    A withheld change can add the range between its two readings, unless it
    brackets a resolved turn. Undecided samples are taken by runs of neighbours:

    - Two or more could hold an interval of their own, at any frequency.
    - One between two readings that bound it can add only the range between them.
    - Any other one can only extend from a qualifying reading beside it. It
      continues the change on that reading's other side, which may be a turn
      bracket since the turn is farther on. Without a resolved sign there, it
      could go either way.
    - Once one qualifies, row 5 could still withhold its change from a reading
      beside it without locating a turn. ``reading_reach`` bounds what that
      adds, kept where it goes past the above. It is ``slight`` if it stays
      inside the difference guard at the fine step.

    Quiet samples and rating excursions are decided and add nothing. Each
    stretch keeps as ``beside`` the qualifying samples, one of which any
    interval it forms must include. It is empty for a run of two or more.
    """
    rows = sorted(samples, key=lambda row: row["loop_set_uA"])
    guards = pair_guards(samples) if guards is None else guards
    found = []

    def add(lo, hi, reason, *beside):
        found.append(dict(lo=lo, hi=hi, reason=f"code {rows[0]['code']} at {reason}", beside=beside))

    def between(low, high, reason):
        ends = [(row["fine_Hz"], reading_guard(row)) for row in (low, high)]
        add(min(ends, key=lower_bound), max(ends, key=upper_bound), reason, low, high)

    def extend(index, beside, reason):
        for step, row in beside.items():
            sign, end, farther = None, (row["fine_Hz"], reading_guard(row)), index + 2 * step
            if 0 <= farther < len(rows) and rows[farther]["state"] == ELIGIBLE:
                sign, _ = change_between(*(rows[i] for i in sorted((index + step, farther))), spans)
            if sign is None:
                add(*ANYWHERE, reason, row)
            elif (sign == "falling") == (step == 1):  # a falling slope reads higher at a smaller current
                add(end, ANYWHERE[1], reason, row)
            else:
                add(ANYWHERE[0], end, reason, row)

    for low, high in zip(rows, rows[1:]):
        if low["state"] == high["state"] == ELIGIBLE:
            _, why = change_between(low, high, spans)
            if why and why != TURN:
                between(low, high, f"{low['loop_set_uA']:.7g}-{high['loop_set_uA']:.7g} uA ({why})")

    for undecided, run in itertools.groupby(range(len(rows)), key=lambda i: rows[i]["state"] not in DECIDED):
        if not undecided:
            continue
        run = list(run)
        waiting = [sample_name(rows[i]) for i in run]
        if len(run) > 1:
            for reason in waiting:
                add(*ANYWHERE, reason)
            continue
        (index,), (reason,) = run, waiting
        beside = {step: rows[index + step] for step in (-1, 1)
                  if 0 <= index + step < len(rows) and rows[index + step]["state"] == ELIGIBLE}
        first = len(found)
        if len(beside) == 2 and bounds(beside[-1], rows[index], beside[1]):
            between(beside[-1], beside[1], reason)
        else:
            extend(index, beside, reason)
        retry = retry_range(rows[index], guards)
        for row in beside.values() if retry else ():
            low, high = reading_reach(row, rows[index], retry)
            if not any(lower_bound(p["lo"]) <= lower_bound(low) and upper_bound(high) <= upper_bound(p["hi"])
                       for p in found[first:]):
                add(low, high, reason, row)
                if comparable(row, rows[index]):
                    fine, guard = row["fine_Hz"], 2 * reading_guard(row)
                    found[-1]["slight"] = fine - guard <= low[0] and high[0] <= fine + guard
    return found


def duration(row):
    start, stop = row["window_ns"].split("-")
    return float(stop) - float(start)


def removable_changes(rows):
    """Changes between qualifying samples that completing an undecided one could make row 5 withhold.

    ``rows`` are one code's samples in order of current. Returns, by the
    position of each change's lower sample, the undecided samples it waits on.
    Row 5 withholds the change beside a turn or an unresolved difference. It
    also withholds three equally spaced changes of one sign if the middle one
    is the smallest, which reaches one change farther. An undecided sample can
    be completed over its own window or a longer one, never a shorter one.
    """
    found = {}
    for index, pending in enumerate(rows):
        if pending["state"] in DECIDED:
            continue
        for step in (-1, 1):
            # Going away from the undecided sample: the qualifying ones beside it, up to three.
            away = list(itertools.takewhile(lambda row: row["state"] == ELIGIBLE, rows[index + step::step]
                                            if index + step >= 0 else []))[:3]
            if len(away) < 2 or duration(away[0]) < duration(pending):
                continue
            spacing = [grid_steps(*sorted(ends, key=lambda row: row["loop_set_uA"]))
                       for ends in zip([pending, *away], away)]
            if spacing[0] > 2:
                continue
            lower = [index + step * n + min(step, 0) for n in (1, 2)]
            found.setdefault(lower[0], []).append(pending)
            if len(away) < 3 or spacing != [2, 2, 2]:
                continue
            near, far = (rows[i] for i in lower)
            if near.get("next_sign") == far.get("next_sign") in ("rising", "falling") and any(
                    abs(near[name]) < abs(far[name]) for name in ("next_coarse_diff_Hz", "next_fine_diff_Hz")):
                found.setdefault(lower[1], []).append(pending)
    return found


def secure(spans, samples):
    """Add to each of one code's spans what completing its undecided samples cannot take away.

    ``secure`` is the span over the changes no completion could withhold, or
    None where row 5 would keep no interval of them. ``waits`` names the
    samples the rest depends on. ``changes`` are a span's single changes where
    nothing of it is secure, since any one of them might be left.
    """
    rows = sorted(samples, key=lambda row: row["loop_set_uA"])
    removable = removable_changes(rows)
    for span in spans:
        def part(first, last):
            guard, ends = span["lo"][1], sorted((rows[first], rows[last]), key=lambda row: row["fine_Hz"])
            return dict(span, samples=last - first + 1, set_low_uA=rows[first]["loop_set_uA"],
                        set_high_uA=rows[last]["loop_set_uA"], lo=(ends[0]["fine_Hz"], guard),
                        hi=(ends[1]["fine_Hz"], guard), lo_uA=ends[0]["loop_set_uA"], hi_uA=ends[1]["loop_set_uA"])

        held = [i for i, row in enumerate(rows) if row["state"] == ELIGIBLE and holds_current(span, row["loop_set_uA"])]
        kept = [i for i in held[:-1] if i not in removable]
        span.update(secure=dict(span), waits=[], changes=[])
        if len(kept) == len(held[:-1]):
            continue
        span["waits"] = [dict(reason=f"code {span['code']} at {sample_name(row)}")
                         for i in held[:-1] for row in removable.get(i, [])]
        # Only changes at either end can go, so what is left is connected. Row 5 keeps no two-sample
        # interval across an untested grid current.
        if len(kept) > 1 or kept and grid_steps(rows[kept[0]], rows[kept[0] + 1]) == 1:
            span["secure"] = part(kept[0], kept[-1] + 1)
        else:
            span.update(secure=None, changes=[part(i, i + 1) for i in held[:-1]])
    return spans


def secure_parts(spans):
    return [span["secure"] for span in spans if span["secure"]]


def detachable(component, spans, possible):
    """What could be left apart from a secure component: measured spans, and stretches still possible.

    A stretch stays with the component if each qualifying sample it can start
    from is surely inside it, or on a measured span with a secure part. A span
    with no secure part stays if each of its changes alone shares a frequency.
    """
    whole = dict(zip(("lo", "hi"), component["sure"]))

    def stays(row):
        return (within((row["fine_Hz"], reading_guard(row)), *component["sure"]) == "yes"
                or any(span["secure"] and span["code"] == row["code"] and holds_current(span, row["loop_set_uA"])
                       for span in spans))

    return ([wait for span in spans if any(overlap(change, whole)[2] != SHARED for change in span["changes"])
             for wait in span["waits"]]
            + [stretch for stretch in possible if not stretch["beside"] or not all(map(stays, stretch["beside"]))])


def could_share(a, b):
    """Whether two stretches meet, or come too close to call."""
    return overlap(a, b)[2] != APART


def reasons(stretches):
    return "; ".join(sorted({stretch["reason"] for stretch in stretches}))


def groups_of(stretches):
    """Group stretches by their possible reach, keeping the outermost guarded ends."""
    groups = []
    for stretch in sorted(stretches, key=lambda s: lower_bound(s["lo"])):
        if groups and compare(groups[-1]["hi"], stretch["lo"])[2] != APART:
            groups[-1]["hi"] = max(groups[-1]["hi"], stretch["hi"], key=upper_bound)
        else:
            groups.append(dict(lo=stretch["lo"], hi=stretch["hi"]))
    return groups


def awaited(possible, components, low_hz, high_hz):
    """The possible stretches that reach between two frequencies, where no measured component lies."""
    ends = [math.inf, *(hz for c in components for hz in (c["top"]["hi"][0], c["bottom"]["lo"][0])), -math.inf]
    holes = [(max(low, low_hz), min(high, high_hz)) for high, low in zip(ends[::2], ends[1::2])]
    return [p for p in possible if any(max(p["lo"][0], low) < min(p["hi"][0], high) for low, high in holes)]


def running_past(possible, component):
    """The possible stretches that could carry a component past its high end, and past its low end.

    Each starts on the component or has no limit either way. One that could only
    move an end inside the difference guard is left out.
    """
    possible = [p for p in possible if not p.get("slight")]
    low, high = component["bottom"]["lo"][0], component["top"]["hi"][0]
    free = [p for p in possible if (p["lo"], p["hi"]) == ANYWHERE]
    return (free + [p for p in possible if low <= p["lo"][0] <= high < p["hi"][0]],
            free + [p for p in possible if p["lo"][0] < low <= p["hi"][0] <= high])


def settle_miss(components, possible, target):
    """Whether the top component's miss of ``target`` is decided: ``no`` or ``unresolved``.

    The target is (Hz, guard), with zero guard for an exact specification.
    Undecided if the target lies on the same stretch as the top component
    once everything still possible is counted. Also returns what it waits on.
    """
    low, high = components[0]["bottom"]["lo"], components[0]["top"]["hi"]
    spans = [span for component in components for span in component["members"]]
    reach = next(group for group in groups_of(spans + possible) if could_share(components[0]["top"], group))
    if within(target, reach["lo"], reach["hi"]) == "no":
        return "no", ""
    return UNRESOLVED, reasons(awaited(possible, components, min(target[0], high[0]), max(target[0], low[0])))


def merge(spans, possible=()):
    """Components of the merged spans, highest first.

    Spans join only where they share a frequency by ``overlap``. Every lock
    interval is wider than its own two guards, so each surely covers what lies
    between its ends less their guards, and sweeping those stretches upwards
    finds every join. ``top`` and ``bottom`` are the members with the
    outermost readings, for reporting. ``sure`` holds the ends the component
    certainly reaches and ``most`` the farthest it could. Each component but
    the lowest records how it is separated from the next one down: ``apart``,
    or ``unresolved`` inside the guards or where the ``possible`` stretches
    could close the gap.
    """
    runs = []
    for span in sorted(spans, key=lambda s: (upper_bound(s["lo"]), s["hi"][0], s["code"])):
        if runs and compare(max((s["hi"] for s in runs[-1]), key=lower_bound), span["lo"])[2] == SHARED:
            runs[-1].append(span)
        else:
            runs.append([span])
    components = []
    for members in reversed(runs):
        lows, highs = [s["lo"] for s in members], [s["hi"] for s in members]
        components.append(dict(members=members, top=max(members, key=lambda s: s["hi"][0]),
                               bottom=min(members, key=lambda s: s["lo"][0]),
                               sure=(min(lows, key=upper_bound), max(highs, key=lower_bound)),
                               most=(min(lows, key=lower_bound), max(highs, key=upper_bound))))
    groups = groups_of([*spans, *possible])
    for upper, lower in zip(components, components[1:]):
        high, low = lower["top"]["hi"], upper["bottom"]["lo"]
        margin, guard, _ = compare(high, low)
        closable = any(could_share(lower["top"], group) and could_share(upper["bottom"], group) for group in groups)
        upper["below"] = dict(verdict=UNRESOLVED if closable else APART, gap_Hz=-margin, guard_Hz=guard,
                              reason=reasons(awaited(possible, components, high[0], low[0])) if closable else "")
    return components


def holds_value(component, value):
    """Whether a component holds a reading, or an exact target with a zero guard."""
    if within(value, *component["sure"]) == "yes":
        return "yes"
    return "no" if within(value, *component["most"]) == "no" else UNRESOLVED


def pair_result(first, second, first_possible=(), second_possible=()):
    """The shared frequencies of two codes' spans, or how far apart they lie.

    Every span of one code is compared with every span of the other. The
    widest resolved shared stretch is reported. Failing that, the closest
    approach, unresolved if any comparison is inside its guard or if what
    either code could still gain would meet the other. Either result is
    unresolved if it needs a change that an undecided sample could withhold:
    a shared frequency must survive between secure parts, and a gap needs a
    secure part of both codes. ``measured`` keeps the comparison as read.
    """
    best, sharing = None, []
    for a in first:
        for b in second:
            margin, guard, verdict, low, high = overlap(a, b)
            sharing += [a, b] if verdict == SHARED else []
            upper, lower = (a, b) if a["hi"][0] >= b["hi"][0] else (b, a)
            rank = (verdict == SHARED, verdict == UNRESOLVED, margin)
            if best is None or rank > best["rank"]:
                best = dict(rank=rank, verdict=verdict, margin=margin, guard=guard, low=low, high=high,
                            a=a, b=b, upper=upper, lower=lower)
    if best["verdict"] != SHARED:
        waiting = [stretch for a in [*first, *first_possible] for b in [*second, *second_possible]
                   if could_share(a, b) for stretch in (a, b) if "reason" in stretch]
        if waiting:
            best.update(verdict=UNRESOLVED, reason=reasons(waiting))
    best["measured"] = SHARED if sharing else best["verdict"]
    left = secure_parts(first), secure_parts(second)
    if best["verdict"] == SHARED:
        lasting = any(overlap(a, b)[2] == SHARED for a in left[0] for b in left[1])
    else:
        lasting = best["verdict"] == UNRESOLVED or all(left)
    if not lasting:
        best.update(verdict=UNRESOLVED, reason=reasons(wait for span in sharing or [*first, *second]
                                                       for wait in span["waits"]))
    return best


def reaches_top(component, readings, samples):
    """Whether a component starts at the highest qualifying reading of the point.

    ``readings`` are ``dict(value, where, code, uA, row3)``. A row 5 sample on
    one of the component's spans is on it. Row 3's reading is too if the
    component holds that operating point with the same frequency. Any other
    must lie below the upper end. Returns the verdict, the reading that
    decides a miss, those inside the guards and whether row 3's is held.
    """
    def on_it(reading):
        same = [(row["fine_Hz"], reading_guard(row)) for row in samples
                if row["state"] == ELIGIBLE and (row["code"], row["loop_set_uA"]) == (reading["code"], reading["uA"])]
        return (any(span["code"] == reading["code"] and holds_current(span, reading["uA"])
                    for span in component["members"])
                and (not reading["row3"] or any(compare(reading["value"], value)[2] == UNRESOLVED for value in same)))

    sure_end, farthest_end = component["sure"][1], component["most"][1]
    independent = [reading for reading in readings if not on_it(reading)]
    beside = sorted(r["where"] for r in independent
                    if compare(r["value"], sure_end)[2] != APART and compare(r["value"], farthest_end)[2] != SHARED)
    # A miss is certain if any independent reading's lower bound exceeds
    # the upper bound of the end, even after a possible extension.
    required = max((r["value"] for r in independent), key=lower_bound, default=component["top"]["hi"])
    verdict = "no" if compare(required, farthest_end)[2] == SHARED else UNRESOLVED if beside else "yes"
    return verdict, required, beside, any(r["row3"] and r not in independent for r in readings)


def describe(span):
    return f"{span['set_low_uA']:.7g}-{span['set_high_uA']:.7g} uA {span['sign']}"


def reading_guard(row):
    """What one qualifying reading reserves, as the row 5 difference guard does for each of its two."""
    return LIMIT_HZ + row["reference_bias_Hz"] + PRINT_HZ


def sample_steps(row):
    """Step sizes and row 5 column prefixes, finest first, including screens and unpaired steps."""
    return sorted((float(value), key.removesuffix("_ps")) for key, value in row.items()
                  if key.endswith("_ps") and value != "")


def pair_guards(samples):
    """What a qualifying reading reserves, by window and step pair, where the samples have that pair."""
    return {(row["window_ns"], float(row["coarse_ps"]), float(row["fine_ps"])): reading_guard(row)
            for row in samples if row.get("fine_ps") and row.get("coarse_ps")}


class Retry(NamedTuple):
    """Possible guarded fine readings and the coarse frequency if it survived."""

    low: tuple[float, float] = ANYWHERE[0]
    high: tuple[float, float] = ANYWHERE[1]
    coarse_hz: float | None = None


def retry_range(row, guards):
    """The readings an undecided sample could qualify at.

    Retrying a failed step keeps the other step at that window. A missing fine
    reading must converge to the coarse one, and a surviving fine reading is
    fixed. A new window or two missing readings give no such bound. None if a
    surviving step already rules the sample out.
    """
    steps = sample_steps(row)
    if row["state"] == "incomplete step pair" and steps:
        coarse, coarse_name = steps[0]
        fine, fine_name = coarse / 2, None
        if (row["window_ns"], coarse, fine) not in guards:
            return Retry()  # a screen alone cannot constrain a different pair
    elif row["state"] == "failed measurement" and len(steps) >= 2:
        (fine, fine_name), (coarse, coarse_name) = steps[:2]
        if not math.isclose(coarse, 2 * fine):
            return Retry()
    else:
        return Retry()
    # The reference bias belongs to the window and step pair. Without a
    # completed pair use the largest bias DR-004 would allow.
    guard = guards.get((row["window_ns"], coarse, fine), 2 * LIMIT_HZ + PRINT_HZ)
    found = Retry()
    for step in (coarse_name, fine_name):
        if step is None or row[f"{step}_state"] == "failed measurement":
            continue
        if row[f"{step}_state"] != "sustained" or int(row[f"{step}_excursions"]):
            return None
        hz = float(row[f"{step}_Hz"])
        if step == coarse_name:
            found = Retry((hz - LIMIT_HZ, guard), (hz + LIMIT_HZ, guard), hz)
        else:
            found = Retry((hz, guard), (hz, guard), found.coarse_hz)
    return found


def pending_tops(samples, end):
    """Undecided samples that could qualify within the upper end's guard or above it.

    DR-004 counts a reading even if a turn keeps it out of every lock interval.
    """
    guards = pair_guards(samples)
    waiting = [(row, retry_range(row, guards)) for row in samples if row["state"] not in DECIDED]
    return sorted(f"code {row['code']} at {sample_name(row)}" for row, retry in waiting
                  if retry and compare(retry.high, end)[2] != APART)


def reach(samples):
    """Per code, its qualifying readings from the lowest up, inside an interval or not."""
    found = {}
    for row in samples:
        if row["state"] == ELIGIBLE:
            found.setdefault(row["code"], []).append(
                (row["fine_Hz"], reading_guard(row), row["loop_set_uA"], row["window_ns"]))
    return {code: sorted(readings) for code, readings in found.items()}


def inside(samples, low, high):
    """Qualifying samples strictly between two endpoints, as ``{code: count}``."""
    counts = {}
    for row in samples:
        if row["state"] == ELIGIBLE:
            guard = reading_guard(row)
            if low[0] + low[1] + guard < row["fine_Hz"] < high[0] - high[1] - guard:
                counts[row["code"]] = counts.get(row["code"], 0) + 1
    return counts


def codes_text(codes):
    return " ".join(str(code) for code in sorted(codes))


def corner_report(key, codes, intervals, samples, row3):
    """One PVT point: its component rows, its pair rows, its code rows and its corner row.

    ``codes`` are the 32 row 5 code rows, ``intervals`` and ``samples`` the
    row 5 interval and sample rows of the point, ``row3`` its row of the row 3
    corner table or None.
    """
    identity = dict(zip(KEY, key))
    results = {row["code"]: row["result"] for row in codes}
    if all(result == UNMEASURED for result in results.values()):
        return [], [], [], dict(identity, result=UNMEASURED, stretch=UNMEASURED)
    samples = [row for row in samples if row["state"] != "superseded by the longer window"]
    spans = [span_of(row) for row in intervals]
    by_code = {}
    for span in spans:
        by_code.setdefault(span["code"], []).append(span)
    open_codes = sorted(code for code, result in results.items() if result not in (RATED, QUIET))
    # A code can have no interval and still gain one. Without any sample, it could be anywhere.
    possible, guards = {}, pair_guards(samples)
    for code in results:
        mine = [row for row in samples if row["code"] == code]
        possible[code] = possible_stretches(by_code.get(code, []), mine, guards)
        if not mine and code in open_codes:
            possible[code] = [dict(zip(("lo", "hi"), ANYWHERE), reason=f"code {code} ({results[code]})", beside=())]
        secure(by_code.get(code, []), mine)
    every_possible = [stretch for stretches in possible.values() for stretch in stretches]
    reached = reach(samples)
    components = merge(spans, every_possible)
    for index, component in enumerate(components[:-1]):
        # A break needs something on both sides that no undecided sample can take away.
        sides = [[span for c in side for span in c["members"]]
                 for side in (components[:index + 1], components[index + 1:])]
        loose = [wait for side in sides if not secure_parts(side) for span in side for wait in span["waits"]]
        if loose and component["below"]["verdict"] == APART:
            component["below"].update(verdict=UNRESOLVED, reason=reasons(loose))
    member_of = {id(span): index for index, component in enumerate(components) for span in component["members"]}

    component_rows = []
    for index, component in enumerate(components):
        top, bottom = component["top"], component["bottom"]
        past_high, past_low = running_past(every_possible, component)
        row = dict(identity, component=index + 1, high_Hz=top["hi"][0], high_code=top["code"], high_set_uA=top["hi_uA"],
                   low_Hz=bottom["lo"][0], low_code=bottom["code"], low_set_uA=bottom["lo_uA"],
                   codes=codes_text({span["code"] for span in component["members"]}),
                   intervals=len(component["members"]),
                   holds_nominal=holds_value(component, (NOMINAL_HZ, 0.0)),
                   holds_stretch=holds_value(component, (STRETCH_HZ, 0.0)),
                   high_undecided=reasons(past_high), low_undecided=reasons(past_low))
        below = component.get("below")
        if below:
            lower = components[index + 1]["top"]
            held = inside(samples, lower["hi"], bottom["lo"])
            row.update(below=below["verdict"], gap_below_Hz=below["gap_Hz"], gap_guard_Hz=below["guard_Hz"],
                       qualifying_samples_in_gap=sum(held.values()), codes_in_gap=codes_text(held),
                       below_reason=below["reason"])
        component_rows.append(row)

    code_rows = []
    for code in range(32):
        mine = sorted(by_code.get(code, []), key=lambda span: span["set_low_uA"])
        row = dict(identity, code=code, load_fingers_on=31 - code, row5_result=results[code], intervals=len(mine),
                   spans="; ".join(f"{describe(span)} {span['lo'][0]:.1f}-{span['hi'][0]:.1f} Hz" for span in mine),
                   components=codes_text({member_of[id(span)] + 1 for span in mine}))
        if code in reached:
            low, high = reached[code][0], reached[code][-1]
            row.update(lowest_qualifying_Hz=low[0], lowest_set_uA=low[2], highest_qualifying_Hz=high[0],
                       highest_set_uA=high[2], highest_over_lowest=high[0] / low[0])
        code_rows.append(row)

    pair_rows, tally = [], dict.fromkeys((SHARED, APART, UNRESOLVED, "open", "no span"), 0)
    apart, unresolved = [], []
    for code in range(31):
        row = dict(identity, code=code, next_code=code + 1)
        first, second = by_code.get(code), by_code.get(code + 1)
        if not first or not second:
            missing = [c for c in (code, code + 1) if not by_code.get(c)]
            is_open = any(results[c] != QUIET for c in missing)
            row.update(result="open" if is_open else "no span",
                       reason="; ".join(f"code {c}: {results[c]}" for c in missing))
            tally[row["result"]] += 1
            pair_rows.append(row)
            continue
        best = pair_result(first, second, possible[code], possible[code + 1])
        row.update(result=best["verdict"], margin_Hz=best["margin"], guard_Hz=best["guard"],
                   code_interval=describe(best["a"]), next_code_interval=describe(best["b"]))
        if best["measured"] == SHARED:
            row.update(shared_low_Hz=best["low"][0], shared_high_Hz=best["high"][0])
            if best["verdict"] == UNRESOLVED:
                row["reason"] = best["reason"]
                unresolved.append(f"{code}-{code + 1}")
        else:
            # The closest approach: the gap runs up from the lower span's top to the upper span's bottom.
            upper, lower = best["upper"], best["lower"]
            row.update(gap_low_Hz=lower["hi"][0], gap_low_code=lower["code"], gap_low_set_uA=lower["hi_uA"],
                       gap_high_Hz=upper["lo"][0], gap_high_code=upper["code"], gap_high_set_uA=upper["lo_uA"])
            same = member_of[id(upper)] == member_of[id(lower)]
            # A single span of another code that holds the whole gap, both ends resolved.
            bridge = {span["code"] for span in components[member_of[id(upper)]]["members"]
                      if span["code"] not in (code, code + 1)
                      and overlap(span, lower)[2] == overlap(span, upper)[2] == SHARED} if same else set()
            row.update(bridged="yes" if same else "no", bridging_codes=codes_text(bridge))
            # Every qualifying reading of each code, inside an interval or withheld from one.
            if upper["code"] in reached and lower["code"] in reached:
                floor, ceiling = reached[upper["code"]][0], reached[lower["code"]][-1]
                found = {compare(high, low)[2] for high in reached[lower["code"]] for low in reached[upper["code"]]}
                row.update(upper_code_lowest_qualifying_Hz=floor[0], upper_code_lowest_set_uA=floor[2],
                           lower_code_highest_qualifying_Hz=ceiling[0], lower_code_highest_set_uA=ceiling[2],
                           qualifying_readings_gap_Hz=floor[0] - ceiling[0],
                           qualifying_readings="overlap outside the lock intervals" if SHARED in found
                           else APART if found == {APART} else UNRESOLVED)
            if "reason" in best:
                row["reason"] = best["reason"]
            (apart if best["verdict"] == APART else unresolved).append(f"{code}-{code + 1}")
        tally[best["verdict"]] += 1
        pair_rows.append(row)

    # The corner's top is its highest qualifying reading, row 3's witness or a row 5 sample.
    # The two reports may have sampled the same operating point.
    readings = [dict(value=(row["fine_Hz"], reading_guard(row)), code=row["code"], uA=row["loop_set_uA"], row3=False,
                     where=f"row 5 sample, code {row['code']}, {row['loop_set_uA']:.7g} uA")
                for row in samples if row["state"] == ELIGIBLE]
    row3_ok = bool(row3) and row3["result"] == "qualified"
    if row3_ok:
        witness = row3["fine_Hz"], row3["uncertainty_Hz"]
        readings.append(dict(value=witness, code=row3["code"], uA=row3["loop_set_uA"], row3=True,
                             where=f"row 3 table, code {row3['code']}, {row3['loop_set_uA']:.7g} uA"))
    corner = dict(identity, codes_with_intervals=len(by_code),
                  codes_without_oscillation=sum(result == QUIET for result in results.values()),
                  codes_open=codes_text(open_codes), intervals=len(spans), components=len(components),
                  resolved_breaks=sum(c.get("below", {}).get("verdict") == APART for c in components),
                  unresolved_breaks=sum(c.get("below", {}).get("verdict") == UNRESOLVED for c in components))
    # Undecided samples could leave these codes without any interval, and so open too.
    could_open = [code for code, mine in by_code.items() if not secure_parts(mine)]
    fails, opens = [], []
    if open_codes:
        opens.append(f"codes without a row 5 verdict or rated interval: {codes_text(open_codes)}")
    if could_open:
        opens.append("codes that could lose every interval: " + reasons(
            wait for code in could_open for span in by_code[code] for wait in span["waits"]))
    if not row3_ok:
        opens.append("no qualified row 3 top")
    holds = {"stretch": UNRESOLVED}
    if components:
        top = components[0]
        high, low = top["top"], top["bottom"]
        highest = max(readings, key=lambda r: (*r["value"], r["where"]),
                      default=dict(value=high["hi"], where="lock interval end"))
        top_reached, required_top, beside_top, row3_held = reaches_top(top, readings, samples)
        targets = {"nominal": (NOMINAL_HZ, 0.0), "stretch": (STRETCH_HZ, 0.0), "top": required_top}
        holds = dict(nominal=component_rows[0]["holds_nominal"], stretch=component_rows[0]["holds_stretch"],
                     top=top_reached)
        corner.update(top_high_Hz=high["hi"][0], top_high_code=high["code"], top_high_set_uA=high["hi_uA"],
                      top_low_Hz=low["lo"][0], top_low_code=low["code"], top_low_set_uA=low["lo_uA"],
                      top_low_guard_Hz=low["lo"][1], highest_qualifying_Hz=highest["value"][0],
                      highest_qualifying_at=highest["where"],
                      reaches_highest_qualifying=top_reached)
        if row3_ok:
            corner.update(row3_top_Hz=row3["fine_Hz"], row3_code=row3["code"], row3_set_uA=row3["loop_set_uA"],
                          row3_top_inside="yes" if row3_held else holds_value(top, witness))
        corner.update(holds_nominal=holds["nominal"], holds_stretch=holds["stretch"])
        # The columns above report the measured top component. A target it misses is a failure only
        # once nothing still undecided, and no unresolved break, could bring that target into it.
        notes = dict.fromkeys(targets, "")
        if holds["top"] == UNRESOLVED:
            notes["top"] = f", within the guard of {'; '.join(beside_top)}"
        for name, target in targets.items():
            if holds[name] == "no":
                holds[name], waits = settle_miss(components, every_possible, target)
                notes[name] = f", awaiting {waits}" if waits else ""
        # A check passes only if completing the undecided samples cannot undo it.
        left = merge(secure_parts(spans))
        loose = [wait for span in spans for wait in span["waits"]]
        apart_later = loose if len(left) != 1 else detachable(left[0], spans, every_possible)
        lasting = dict(union=not apart_later, **{name: bool(left) and holds_value(left[0], targets[name]) == "yes"
                                                 for name in ("nominal", "stretch")},
                       top=bool(left) and reaches_top(left[0], readings, samples)[0] == "yes")
        notes["union"] = ""
        if len(components) == 1 and not lasting["union"]:
            notes["union"] = f", could come apart on completing {reasons(apart_later)}"
        for name in targets:
            if holds[name] == "yes" and not lasting[name]:
                holds[name], notes[name] = UNRESOLVED, f", could be lost on completing {reasons(loose)}"
        top_issue = "the top component stops below the highest qualifying reading"
        if holds["top"] == "yes":
            pending = pending_tops(samples, left[0]["sure"][1])
            if pending:
                holds["top"] = UNRESOLVED
                notes["top"] = ", possible new highest reading for " + "; ".join(pending)
        if top_reached == "yes" and holds["top"] == UNRESOLVED:
            corner["reaches_highest_qualifying"] = UNRESOLVED
            top_issue = "the top component reaches the highest qualifying reading"
        # A code open now, or once an undecided sample completes, could bridge a break or move an end.
        verdicts = {"yes": None, "no": APART, UNRESOLVED: UNRESOLVED}
        union = [(f"the merged spans break into {len(components)} components" if len(components) > 1 else
                  "the merged spans form one component",
                  APART if corner["resolved_breaks"] else
                  UNRESOLVED if corner["unresolved_breaks"] or notes["union"] else None, notes["union"]),
                 (top_issue, verdicts[holds["top"]], notes["top"]),
                 ("the top component does not hold 2,578,125,000 Hz", verdicts[holds["nominal"]], notes["nominal"])]
        for text, verdict, note in union:
            if verdict == APART and not open_codes and not could_open:
                fails.append(text)
            elif verdict:
                opens.append(f"{text} (not resolved){note}")
    elif not open_codes:
        fails.append("no code has a lock interval")
    if apart:
        fails.append("adjacent codes share no frequency: " + ", ".join(apart))
    if unresolved:
        opens.append("adjacent pairs unresolved: " + ", ".join(unresolved))
    if tally["open"]:
        opens.append(f"{tally['open']} adjacent pairs wait on a code")
    corner.update(pairs_shared=tally[SHARED], pairs_apart=tally[APART], pairs_unresolved=tally[UNRESOLVED],
                  pairs_open=tally["open"], pairs_without_span=tally["no span"], pairs_apart_list=" ".join(apart),
                  result="not met" if fails else UNRESOLVED if opens else "met")
    if corner["result"] == "not met" or holds["stretch"] == "no" and not open_codes and not could_open:
        corner["stretch"] = "not met"
    else:
        corner["stretch"] = "met" if corner["result"] == "met" and holds["stretch"] == "yes" else UNRESOLVED
    corner["misses"] = "; ".join(fails + opens)
    return component_rows, pair_rows, code_rows, corner


def key_of(row):
    return tuple(str(row[name]) for name in KEY)


def reduce(lock, row3_rows, published=(), refinement_records=()):
    """The tables of this report, from the row 5 tables and the row 3 corner table.

    ``published`` are the rows of the row 5 interval table as committed. An
    interval found there unchanged is marked as such; any other comes from a
    refinement run listed in this reducer. A sample with a log in one of
    ``refinement_records`` is listed whole in the refinement table. Each is
    ``(bench, record)``, since two benches can hold runs of one record ID.
    """
    def group(rows):
        found = {}
        for row in rows:
            found.setdefault(key_of(row), []).append(row)
        return found

    known = {tuple(render_cell(row[name]) for name in INTERVAL_IDENTITY) for row in published}
    codes, intervals, samples = group(lock["codes"]), group(lock["intervals"]), group(lock["samples"])
    row3 = {key_of(row): row for row in row3_rows}
    folders = tuple(f"{bench}/corners/{record}/" for bench, record in refinement_records)
    tables = {name: [] for name in TABLES}
    for key in sorted(codes, key=lambda k: (k[0], k[1], k[2], float(k[3]))):
        components, pairs, code_rows, corner = corner_report(key, codes[key], intervals.get(key, []),
                                                             samples.get(key, []), row3.get(key))
        tables["components"] += components
        tables["pairs"] += pairs
        tables["codes"] += code_rows
        tables["corners"].append(corner)
        for row in intervals.get(key, []):
            same = tuple(render_cell(row[name]) for name in INTERVAL_IDENTITY) in known
            tables["intervals"].append(dict({name: row[name] for name in INTERVAL_COLUMNS},
                                            source="row 5 interval table" if same else "row 4 refinement"))
        for row in samples.get(key, []):
            if any(str(log).startswith(folders) for name, log in row.items() if name.endswith("_log")):
                tables["refinements"].append(dict(row))
    return tables


INTERVAL_COLUMNS = (*KEY, "code", "sign", "samples", "window_ns", "set_low_uA", "set_high_uA", "loop_low_uA",
                    "loop_high_uA", "f_at_low_Hz", "f_at_high_Hz", "span_low_Hz", "span_high_Hz", "coarse_ps",
                    "fine_ps", "largest_step_change_Hz", "smallest_difference_Hz", "difference_guard_Hz",
                    "smallest_late_half_pp_V")
INTERVAL_IDENTITY = (*KEY, "code", "sign", "samples", "window_ns", "set_low_uA", "set_high_uA", "span_low_Hz",
                     "span_high_Hz")


def render_cell(value):
    return value if isinstance(value, str) else repr(value) if isinstance(value, float) else str(value)


def read_csv(path, numeric):
    """Rows of a committed table, with the named columns as numbers where filled."""
    rows = []
    with open(path, newline="") as handle:
        for row in csv.DictReader(handle):
            for name, kind in numeric.items():
                if row.get(name, "") != "":
                    row[name] = kind(row[name])
            rows.append(row)
    return rows


def read_row3(path=ROW3 / "corners.csv"):
    rows = read_csv(path, dict(code=int, loop_set_uA=float, fine_Hz=float, uncertainty_Hz=float))
    for row in rows:  # the row 5 tables write 25 where this one writes 25.0
        row["temp_C"] = f"{float(row['temp_C']):g}"
    return rows


def lock_tables():
    """The row 5 tables, rebuilt from the row 5 records and the refinement runs listed here."""
    sys.path.insert(0, str(ROW5))
    import intervals
    windows = tuple((bench, reference, duts + [r for r in REFINEMENTS.get(bench.name, []) if r not in duts], refs)
                    for bench, reference, duts, refs in intervals.WINDOWS)
    return intervals.build_tables(windows=windows)


def published_lock_tables():
    """The row 5 tables as committed: its published records alone, without the runs listed here."""
    spans = dict(code=int, samples=int, set_low_uA=float, set_high_uA=float, span_low_Hz=float, span_high_Hz=float,
                 difference_guard_Hz=float)
    readings = dict(code=int, loop_set_uA=float, coarse_Hz=float, fine_Hz=float, reference_bias_Hz=float,
                    next_coarse_diff_Hz=float, next_fine_diff_Hz=float)
    return dict(codes=read_csv(ROW5 / "codes.csv", dict(code=int)), intervals=read_csv(ROW5 / "intervals.csv", spans),
                samples=read_csv(ROW5 / "samples.csv", readings))


def refinement_records():
    return [(bench, record) for bench, records in REFINEMENTS.items() for record in records]


def build():
    """This report's tables, and the same reduction of the row 5 tables as committed."""
    baseline, row3 = published_lock_tables(), read_row3()
    return (reduce(lock_tables(), row3, baseline["intervals"], refinement_records()),
            reduce(baseline, row3, baseline["intervals"]))


def render(rows):
    stream = io.StringIO()
    columns = dict.fromkeys(key for row in rows for key in row)
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def coverage(tables, rail):
    """Count corners with all or only some codes measured. Unsampled corners have no code rows."""
    codes = [row for row in tables["codes"] if row["rail_V"] == rail]
    sampled = {key_of(row) for row in codes}
    partial = {key_of(row) for row in codes if row["row5_result"] == UNMEASURED}
    return len(sampled - partial), len(partial)


def summary(tables):
    """Per rail: how the 45 combinations stand against the target and the stretch."""
    lines = []
    for rail in RAILS:
        rows = [row for row in tables["corners"] if row["rail_V"] == rail]
        count = lambda name, value: sum(row[name] == value for row in rows)
        full, partial = coverage(tables, rail)
        lines.append(f"{rail} V: {full}/45 combinations measured at every code, {partial} at some codes; "
                     f"target met {count('result', 'met')}, "
                     f"not met {count('result', 'not met')}, unresolved {count('result', UNRESOLVED)}; "
                     f"stretch met {count('stretch', 'met')}; "
                     f"qualification {'met' if count('result', 'met') == 45 else 'OPEN'}")
    return lines


def ghz(value):
    return f"{value / 1e9:.6f}"


def mhz(value):
    return f"{value / 1e6:.3f}"


MOS_NAMES = {"typical": "typical", "ff": "fast", "ss": "slow", "fs": "fast-N slow-P", "sf": "slow-N fast-P"}
RES_NAMES = {"res_typical": "typical", "res_ff": "minimum", "res_ss": "maximum"}


def step_reading(row, step_ps):
    """One sample's frequency and count of checks over a rating at a maximum step, as report cells.

    Row 5 names a step ``coarse`` or ``fine`` only inside a deciding pair. A
    step that failed or was never run is ``unavailable``. One that ran
    without a sustained late half has no frequency to show.
    """
    for step, name in sample_steps(row):
        if math.isclose(step, step_ps):
            hz = row.get(f"{name}_Hz", "")
            if hz != "":
                return f"{hz:,.1f}" if row[f"{name}_state"] == "sustained" else "—", str(row[f"{name}_excursions"])
    return MISSING, MISSING


def optional(row, name, show):
    return MISSING if row.get(name, "") == "" else show(row[name])


def where(row):
    return f"| {row['rail_V']} V | {MOS_NAMES[row['MOS']]} | {RES_NAMES[row['resistor']]} | {row['temp_C']} |"


def table(header, rows):
    return "\n".join([header, "|" + "---|" * (header.count("|") - 1), *rows])


MISSING = "unavailable"
PLACE = "| VDD | MOS | Resistors | Temperature (°C) |"


def blocks(tables, baseline):
    """The report's generated tables, by marker name.

    ``baseline`` is the same reduction of the row 5 tables as committed, for
    the table that shows what the refinement runs changed.
    """
    out = {}
    rows = []
    for rail in RAILS:
        here = [row for row in tables["corners"] if row["rail_V"] == rail]
        count = lambda name, value: sum(row[name] == value for row in here)
        full, partial = coverage(tables, rail)
        rows.append(f"| {rail} V | {full} / 45 | {partial} | {count('result', 'met')} | "
                    f"{count('result', 'not met')} | {count('result', UNRESOLVED)} | {count('result', UNMEASURED)} | "
                    f"{count('stretch', 'met')} | {'met' if count('result', 'met') == 45 else '**open**'} |")
    out["summary"] = table("| VDD | All codes measured / required combinations | Some codes measured | "
                           "Target met | Target not met | Unresolved | "
                           "Not measured | Stretch met | Row 4 at this rail |", rows)

    measured = [row for row in tables["corners"] if row["result"] != UNMEASURED]
    rows = []
    for row in measured:
        pairs = f"{row['pairs_shared']} / {row['pairs_apart']} / {row['pairs_unresolved']} / {row['pairs_open']}"
        if "top_high_Hz" not in row:
            rows.append(f"{where(row)} {row['result']} | 0 | — | — | — | — | — | {pairs} | — |")
            continue
        rows.append(
            f"{where(row)} **{row['result']}** | {row['components']} | {ghz(row['top_low_Hz'])} to "
            f"{ghz(row['top_high_Hz'])} | {row['reaches_highest_qualifying']} | {row['holds_nominal']} | "
            f"code {row['top_low_code']} at {row['top_low_set_uA']:.7g} µA | {row['holds_stretch']} | "
            f"{pairs} | "
            f"{row['pairs_apart_list'].replace(' ', ', ').replace('-', '–') or '—'} |")
    out["corners"] = table(f"{PLACE} Target | Components | Top component (GHz) | Starts at the highest qualifying "
                           "reading | Holds 2.578125 GHz | Lower end set by | Holds 1.25 GHz | Adjacent pairs shared / "
                           "apart / unresolved / open | Pairs apart |", rows)

    rows = []
    for row in tables["components"]:
        gap = "—"
        if row.get("below"):
            gap = f"{mhz(row['gap_below_Hz'])} ({row['below']})"
        held = "—" if not row.get("below") else (
            f"{row['qualifying_samples_in_gap']} (codes {row['codes_in_gap'].replace(' ', ', ')})"
            if row["qualifying_samples_in_gap"] else "none")
        rows.append(f"{where(row)} {row['component']} | {ghz(row['low_Hz'])} (code {row['low_code']}, "
                    f"{row['low_set_uA']:.7g} µA) | {ghz(row['high_Hz'])} (code {row['high_code']}, "
                    f"{row['high_set_uA']:.7g} µA) | {row['intervals']} | {gap} | {held} |")
    out["components"] = table(f"{PLACE} Component | Lower end (GHz) | Upper end (GHz) | Lock intervals | "
                              "Gap below (MHz) | Qualifying samples inside that gap |", rows)

    rows = []
    for row in tables["pairs"]:
        # Open pairs have no span to compare. Their counts are above and the reasons are in pairs.csv.
        if row["result"] not in (APART, UNRESOLVED):
            continue
        result = row["result"]
        if row.get("reason"):
            result += " — " + row["reason"].replace(" uA", " µA")
        if "shared_low_Hz" in row:
            rows.append(f"{where(row)} {row['code']}–{row['next_code']} | {result} | none: {mhz(row['margin_Hz'])} shared "
                        f"as measured | {ghz(row['shared_low_Hz'])} to {ghz(row['shared_high_Hz'])} shared | — | — |")
            continue
        reading = "—"
        if "qualifying_readings" in row:
            reading = (f"{row['qualifying_readings']}: {ghz(row['lower_code_highest_qualifying_Hz'])} GHz at "
                       f"{row['lower_code_highest_set_uA']:.7g} µA against {ghz(row['upper_code_lowest_qualifying_Hz'])} "
                       f"GHz at {row['upper_code_lowest_set_uA']:.7g} µA")
        rows.append(
            f"{where(row)} {row['code']}–{row['next_code']} | {result} | {mhz(-row['margin_Hz'])} | "
            f"{ghz(row['gap_low_Hz'])} (code {row['gap_low_code']}, {row['gap_low_set_uA']:.7g} µA) to "
            f"{ghz(row['gap_high_Hz'])} (code {row['gap_high_code']}, {row['gap_high_set_uA']:.7g} µA) | "
            f"{'yes' + (': code ' + row['bridging_codes'].replace(' ', ', ') if row['bridging_codes'] else '') if row['bridged'] == 'yes' else 'no'} | "
            f"{reading} |")
    out["misses"] = table(f"{PLACE} Codes | Result | Gap (MHz) | Gap between lock intervals (GHz) | Bridged by "
                          "other codes | Comparison using only qualifying readings |",
                          rows or [f"| — | — | — | — | — | — | — | — | — | none |"])

    rows = []
    cells = {(row["rail_V"], row["code"]): row for row in tables["pairs"]
             if (row["MOS"], row["resistor"], row["temp_C"]) == ("typical", "res_typical", "25")}
    for code in range(31):
        line = f"| {code}–{code + 1} |"
        for rail in RAILS:
            row = cells.get((rail, code))
            if row is None:
                line += " not measured |"
            elif row["result"] == SHARED:
                line += (f" {ghz(row['shared_low_Hz'])} to {ghz(row['shared_high_Hz'])} "
                         f"({mhz(row['margin_Hz'])} MHz) |")
            elif "shared_low_Hz" in row:
                line += (f" **{row['result']}**: {ghz(row['shared_low_Hz'])} to {ghz(row['shared_high_Hz'])} "
                         f"({mhz(row['margin_Hz'])} MHz) as measured |")
            elif row["result"] in (APART, UNRESOLVED):
                line += (f" **{row['result']}**: {ghz(row['gap_low_Hz'])} to {ghz(row['gap_high_Hz'])} "
                         f"({mhz(-row['margin_Hz'])} MHz) |")
            else:
                line += f" {row['result']}: {row['reason']} |"
        rows.append(line)
    out["pairs-typical-25c"] = table("| Codes | 2.97 V: shared frequencies (GHz) | 3.30 V: shared frequencies (GHz) | "
                                     "3.63 V: shared frequencies (GHz) |", rows)

    # How far one code tunes against how far the next code steps, where the bank is coarsest.
    rows = []
    cells = {(row["rail_V"], row["code"]): row for row in tables["codes"]
             if (row["MOS"], row["resistor"], row["temp_C"]) == ("typical", "res_typical", "25")}
    for code in range(22, 31):
        line = f"| {code} | {31 - code} | {(31 - code) / (30 - code):.3f} |" if code < 30 else f"| {code} | 1 | — |"
        for rail in RAILS:
            row = cells.get((rail, code))
            if row is None or "lowest_qualifying_Hz" not in row:
                line += " — |"
            else:
                line += (f" {ghz(row['lowest_qualifying_Hz'])} to {ghz(row['highest_qualifying_Hz'])} "
                         f"({row['highest_over_lowest']:.3f}) |")
        rows.append(line)
    out["reach-typical-25c"] = table("| Code | Unit fingers on | Fingers on over the next code's | 2.97 V: lowest to "
                                     "highest qualifying reading (GHz), and their ratio | 3.30 V | 3.63 V |", rows)

    # What the runs listed in this reducer changed, against the row 5 tables as committed.
    # A point without a lock interval has no top component, and one not measured has no counts.
    before = {key_of(row): row for row in baseline["corners"]}
    rows = []
    for row in measured:
        def change(name, show=str):
            old, new = (show(side[name]) if name in side else "—" for side in (before[key_of(row)], row))
            return new if old == new else f"{old} → {new}"
        rows.append(f"{where(row)} {change('components')} | {change('top_low_Hz', ghz)} | {change('holds_stretch')} | "
                    f"{change('pairs_apart')} | {change('pairs_apart_list', lambda t: t.replace('-', '–') or '—')} | "
                    f"{change('pairs_unresolved')} |")
    out["refinement"] = table(f"{PLACE} Components | Lower end of the top component (GHz) | Holds 1.25 GHz | "
                              "Adjacent pairs apart | Pairs apart | Unresolved pairs |", rows)

    rows = []
    for row in tables["refinements"]:
        (coarse, coarse_over), (fine, fine_over) = (step_reading(row, step) for step in (0.78125, 0.390625))
        moved = "—" if row.get("change_Hz", "") == "" else f"{row['change_Hz'] / 1e3:.3f}"
        onward = row.get("next_sign") or "—"
        if row.get("next_withheld"):
            onward += f", withheld: {row['next_withheld']}"
        rows.append(f"| {row['rail_V']} V | {row['code']} | {row['loop_set_uA']:.7g} | "
                    f"{optional(row, 'loop_uA', '{:.2f}'.format)} | {row['state']} | {coarse} | {fine} | {moved} | "
                    f"{optional(row, 'late_half_pp_V', lambda volts: f'{volts * 1e3:.3f}')} | "
                    f"{coarse_over} and {fine_over} | {onward} |")
    out["refinement-samples"] = table(
        "| VDD | Code | Loop set (µA) | Loop delivered (µA) | Verdict by the row 5 rules | 0.78125 ps (Hz) | "
        "0.390625 ps (Hz) | Change (kHz) | Late half peak-to-peak (mV) | Checks over a rating, each step | "
        "Change to the next sample up |", rows or ["| — | — | — | — | none listed | — | — | — | — | — | — |"])
    return out


def fill(text, tables, baseline):
    """Replace each generated table of the report, between its markers."""
    for name, body in blocks(tables, baseline).items():
        start, end = f"<!-- row4:{name} -->", f"<!-- /row4:{name} -->"
        if start not in text or end not in text:
            raise ValueError(f"the report has no {start} block")
        head, rest = text.split(start, 1)
        text = f"{head}{start}\n{body}\n{end}{rest.split(end, 1)[1]}"
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed tables and the report's tables")
    parser.add_argument("--write", action="store_true", help="rewrite the committed tables and the report's tables")
    args = parser.parse_args(argv)
    tables, baseline = build()
    rendered = {f"{name}.csv": render(tables[name]) for name in TABLES}
    rendered["README.md"] = fill((HERE / "README.md").read_text(), tables, baseline)
    if args.write:
        for name, text in rendered.items():
            (HERE / name).write_text(text)
    elif args.check:
        stale = [name for name, text in rendered.items()
                 if not (HERE / name).is_file() or (HERE / name).read_text() != text]
        if stale:
            raise SystemExit("stale: " + ", ".join(stale))
    print("\n".join(summary(tables)))


if __name__ == "__main__":
    main()
