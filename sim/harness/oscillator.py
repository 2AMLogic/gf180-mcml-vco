"""Oscillator bench: averaged zero-crossing frequency and the sustained
differential amplitude, generated from one declaration.

BLOCK-SPECIFIC (gf180-mcml-vco, issue #3). The generic core in this package
knows how to sweep a grid and record a result; it does not know what an
oscillator measurement is. This module is that half, and follows the
oscillator-bench pattern of ``2AMLogic/gf180-pll``: the DUT is a committed
netlist the manifest's ``dut`` key composes ahead of a fragment that only
instantiates and stimulates it, the period is taken between crossings after
a settle window, and the time step is bounded explicitly.

A bench declares the measurement once, in its ``tb.json``::

    "analyses": ["tran 4.847728886p 40n 0 4.847728886p"],
    "oscillator": {
      "t_start": "10n",
      "t_stop": "30n",
      "cycles": 50,
      "outputs": {"osc": ["out_p", "out_n"]}
    }

and :func:`derive` (the core's ``derive`` hook, see testbench.load) writes
the rest of the deck. Per output ``<o>`` on nodes ``p`` and ``n`` it adds
these control-block lines after the analysis::

    let h_<o>_diff = v(p) - v(n)
    meas tran h_<o>_span  trig h_<o>_diff val=0 rise=1     td=<t_start>
                         targ h_<o>_diff val=0 rise=<N + 1> td=<t_start>
    meas tran h_<o>_first when h_<o>_diff = 0 rise=1     td=<t_start>
    meas tran h_<o>_last  when h_<o>_diff = 0 rise=<N + 1> td=<t_start>
    meas tran h_<o>_vhi   max  h_<o>_diff from=<t_start> to=<t_stop>
    meas tran h_<o>_vlo   min  h_<o>_diff from=<t_start> to=<t_stop>

and these measurements::

    <o>_freq      = N / h_<o>_span             averaged zero-crossing frequency
    <o>_vdiff_amp = (h_<o>_vhi - h_<o>_vlo)/2  sustained differential amplitude
    <o>_t_first   = h_<o>_first                window start: first crossing used
    <o>_t_last    = h_<o>_last                 window end: last crossing used

OVER THE SAME WINDOW (issue #5), an optional ``window`` map of the block
names further ``meas`` commands, each evaluated between ``t_start`` and
``t_stop`` -- the delivered tail current of a stage, a supply rail's
minimum -- under names of their own::

    "window": {"tail_current_1": "avg @m.xvco.x1.m5[id]"}

becomes ``meas tran h_win_tail_current_1 avg @m.xvco.x1.m5[id]
from=<t_start> to=<t_stop>`` and ``tail_current_1 = h_win_tail_current_1``.
A device current is only a waveform when the deck asks for it
(``"options": ["savecurrents"]`` in the manifest); without that, ``@dev[id]`` is not stored per time point and a
``meas`` over it fails.

Definitions.

- **Frequency** is the mean of the first ``N`` periods after start-up:
  ``N`` divided by the time from the first rising zero-crossing of
  ``v(p) - v(n)`` after ``t_start`` to the ``(N + 1)``-th. The zero of the
  differential voltage is the switching threshold, independent of the
  common mode and the amplitude, so the measurement does not move when
  either does. A cycle count over a window is too coarse for this block:
  one cycle in 30 ns resolves about 33 MHz, more than 1 % of the target.
  Fifty averaged periods with interpolated crossings read 17 ideal sources
  spread over 2.50-2.66 GHz to within 0.26 ppm at 80 time steps per cycle,
  and to within 3.1 ppm at 20 (``sim/tests/test_oscillator.py``,
  ``BandAccuracyIntegrationTests``, ngspice-47).
- **Sustained differential amplitude** is half the peak-to-peak of
  ``v(p) - v(n)`` between ``t_start`` and ``t_stop``, i.e. after start-up.
  A point is oscillating only with this recorded (CLAUDE.md): a decaying
  ring-down reports a small amplitude or no frequency at all, never a
  clean number.

What the deck must look like. ``analyses`` carries exactly one ``tran``
command in the four-operand form ``tran <tstep> <tstop> <tstart> <tmax>``
(``uic`` may follow): the maximum time step has to be explicit because the
record states it, and a deck without one silently runs at ngspice's
default, which depends on ``tstep`` and ``tstop``. The window must lie
inside the simulated span. Take at least 80 time steps per cycle of the
fastest output expected (``tmax <= 1 / (80 f_max)``, the rule the
``gf180-pll`` benches use): the crossing times are linearly interpolated
between stored samples, and the amplitude is the extreme of the stored
samples, so it reads low by up to ``A (1 - cos(pi f tmax))`` -- 0.08 % at
80 steps per cycle, 1.3 % at 20.

Failure semantics. If fewer than ``N + 1`` rising zero-crossings exist
after ``t_start`` (no oscillation, too slow for the window, a ring-down
that stopped) the ``meas`` commands fail, the measurements that depend on
them are missing, and the runner reports the point as failed. A point
never acquires a frequency it did not produce.

Two ngspice details the generated lines depend on, both verified on
ngspice-47 by ``sim/tests/test_oscillator.py``:

- ``meas`` results are read as vector names (``h_<o>_span``), never as
  ``$&`` substitutions: the ``$&`` form is a six-significant-digit string
  and quantizes the frequency at about 0.5 ppm.
- Control-block ``meas`` does not accept a differential signal
  (``v(p, n)``), hence the differencing ``let``. Its nodes must be
  top-level: ngspice does not save a subcircuit's internal nodes, so a
  DUT's outputs are brought out through its ports and named there.

THE TIME-STEP CHECK (issue #5) is a second recorded run of the same bench
with the maximum step halved: ``harness.cli run <bench> --tmax-scale 0.5``.
:data:`derive`'s ``tmax_scale`` multiplies the ``tran`` line's fourth operand
*before* the block is parsed, so every deck line, evidence field and record
of that run states the step actually taken, and the record's ``notes`` say
which step the manifest states. The two records are compared point by point
by ``harness.cli compare`` (``report.compare_records``); a result that moves
with the step is a result about the integrator, not the circuit.

The ``h_`` prefix is the harness's: a bench that names a node or vector
``h_*`` collides with these.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

#: The manifest key this block reads (pass to ``testbench.load`` as ``extra_keys``).
MANIFEST_KEY = "oscillator"
EXTRA_KEYS = (MANIFEST_KEY,)

#: ngspice scale suffixes, smallest first (``m`` is milli; ``meg`` is mega),
#: and what each is worth in seconds.
_SCALES: tuple[tuple[str, float], ...] = (
    ("f", 1e-15), ("p", 1e-12), ("n", 1e-9), ("u", 1e-6), ("m", 1e-3),
    ("", 1.0), ("k", 1e3), ("meg", 1e6), ("g", 1e9), ("t", 1e12),
)
_SCALE_FACTOR = dict(_SCALES)

#: An ngspice number with an optional scale suffix and trailing unit
#: letters, in any letter case (``10n``, ``1.5ps``, ``4.8477p``,
#: ``2.578125g``, ``1e-9``). The trailing letters may not start with ``e``:
#: that is an exponent's letter, and a number that ends in one is malformed.
_TIME_RE = re.compile(
    r"^\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)(meg|[tgkmunpf])?(?!e)[a-zA-Z_]*\s*$",
    re.IGNORECASE,
)

#: An ngspice node or vector name: a letter or underscore, then letters,
#: digits, underscores or dots (a hierarchical name such as ``x1.out``).
_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*$")

#: A measurement-name prefix: it becomes part of a vector name (``osc_freq``).
_OUTPUT_RE = re.compile(r"^[a-z][a-z0-9_]*$")

#: The one analysis command an oscillator bench is measured on.
_TRAN_COMMAND = "tran"


class OscillatorManifestError(ValueError):
    """The ``oscillator`` block, or the deck it has to measure, is malformed."""


def parse_time(text: str, where: str, path: Path) -> float:
    """An ngspice time in seconds (``"10n"`` -> ``1e-8``), or refuse.

    Booleans, blanks, a bare suffix and a malformed number are refused with
    the manifest, the field and the offending text.
    """
    if isinstance(text, bool) or not isinstance(text, str) or not _TIME_RE.match(text):
        raise OscillatorManifestError(
            f"{path}: {where} must be an ngspice time such as \"10n\" or \"1e-9\", got {text!r}"
        )
    match = _TIME_RE.match(text)
    assert match is not None  # the test above just matched
    return float(match.group(1)) * _SCALE_FACTOR.get((match.group(2) or "").lower(), 1.0)


def format_time(seconds: float) -> str:
    """``seconds`` as the most compact ngspice time with a value of at least
    one (``1e-8`` -> ``10n``, ``4.8477e-12`` -> ``4.847728886p``).

    Ten significant digits, so a formatted time differs from the parsed one
    by far less than any step a deck can take.
    """
    chosen = "0"
    for suffix, factor in _SCALES:
        scaled = seconds / factor
        if abs(scaled) < 1.0:
            break
        chosen = f"{scaled:.10g}{suffix}"
    return chosen


def human_time(seconds: float) -> str:
    """``seconds`` for a record: ns, ps or fs, whichever gives a value of at
    least one (``1e-8`` -> ``"10 ns"``, ``4.8477e-12`` -> ``"4.8477 ps"``)."""
    for unit, factor in (("ns", 1e-9), ("ps", 1e-12), ("fs", 1e-15)):
        if abs(seconds) >= factor:
            return f"{seconds / factor:.10g} {unit}"
    return f"{seconds:.10g} s"


@dataclass(frozen=True)
class Output:
    """One differential output, as a bench names it."""

    name: str
    diff_p: str
    diff_n: str

    @property
    def diff(self) -> str:
        """The control-block vector holding ``v(diff_p) - v(diff_n)``."""
        return f"h_{self.name}_diff"

    def measurements(self, cycles: int) -> dict[str, str]:
        """The named measurements of this output and their ngspice expressions."""
        return {
            f"{self.name}_freq": f"{cycles}/h_{self.name}_span",
            f"{self.name}_vdiff_amp": f"(h_{self.name}_vhi - h_{self.name}_vlo)/2",
            f"{self.name}_t_first": f"h_{self.name}_first",
            f"{self.name}_t_last": f"h_{self.name}_last",
        }

    def analyses(self, t_start: float, t_stop: float, cycles: int) -> list[str]:
        """The control-block lines that make those measurements: the
        differencing ``let`` and the five ``meas`` commands."""
        start, stop = format_time(t_start), format_time(t_stop)
        d = self.diff
        return [
            f"let {d} = v({self.diff_p}) - v({self.diff_n})",
            f"meas tran h_{self.name}_span trig {d} val=0 rise=1 td={start} "
            f"targ {d} val=0 rise={cycles + 1} td={start}",
            f"meas tran h_{self.name}_first when {d}=0 rise=1 td={start}",
            f"meas tran h_{self.name}_last when {d}=0 rise={cycles + 1} td={start}",
            f"meas tran h_{self.name}_vhi max {d} from={start} to={stop}",
            f"meas tran h_{self.name}_vlo min {d} from={start} to={stop}",
        ]


@dataclass(frozen=True)
class Tran:
    """The deck's transient analysis, as the four-operand ``tran`` line states it."""

    tstep: float
    tstop: float
    tstart: float
    tmax: float


@dataclass(frozen=True)
class WindowMeasurement:
    """One ``meas`` taken over the measurement window, as the ``window`` map
    of an ``oscillator`` block declares it (issue #5): ``operation`` is what
    ``meas tran`` evaluates between ``t_start`` and ``t_stop`` -- ``avg
    @m.x1.m5[id]``, ``min v(x)`` -- and ``name`` is the measurement the
    result is recorded under.

    The window is the block's, never the entry's: a delivered tail current
    averaged over some other span than the one the frequency was measured in
    would be a number about a different oscillation.
    """

    name: str
    operation: str

    def analysis(self, t_start: float, t_stop: float) -> str:
        return (
            f"meas tran h_win_{self.name} {self.operation} "
            f"from={format_time(t_start)} to={format_time(t_stop)}"
        )

    @property
    def measurement(self) -> str:
        return f"h_win_{self.name}"


@dataclass(frozen=True)
class Oscillator:
    """A validated ``oscillator`` declaration together with the ``tran`` line
    it measures."""

    outputs: tuple[Output, ...]
    t_start: float
    t_stop: float
    cycles: int
    tran: Tran
    window: tuple[WindowMeasurement, ...] = ()

    def analyses(self) -> list[str]:
        lines: list[str] = []
        for output in self.outputs:
            lines += output.analyses(self.t_start, self.t_stop, self.cycles)
        lines += [entry.analysis(self.t_start, self.t_stop) for entry in self.window]
        return lines

    def measurements(self) -> dict[str, str]:
        found: dict[str, str] = {}
        for output in self.outputs:
            found.update(output.measurements(self.cycles))
        for entry in self.window:
            found[entry.name] = entry.measurement
        return found

    def evidence_fields(self) -> dict[str, object]:
        """The oscillator keys of the manifest's ``evidence`` block, from the
        same declaration the deck was composed from."""
        return {
            "averaged_cycles": self.cycles,
            "measurement_window": (
                f"{human_time(self.t_start)} to {human_time(self.t_stop)} after t = 0"
            ),
            "max_timestep": f"{human_time(self.tran.tmax)} (tran tmax)",
            "differential_outputs": "; ".join(
                f"{o.name}: v({o.diff_p}) - v({o.diff_n})" for o in self.outputs
            ),
        }


def _tran_lines(analyses) -> list[tuple[int, str]]:
    """``(index, line)`` of every ``tran`` command in ``analyses``. A missing
    or wrongly-shaped ``analyses`` yields none: the core's own validation
    then reports the bad shape with its wording."""
    if not isinstance(analyses, (list, tuple)):
        return []
    return [
        (index, line)
        for index, line in enumerate(analyses)
        if isinstance(line, str) and line.split() and line.split()[0].lower() == _TRAN_COMMAND
    ]


def parse_tran(line: str, path: Path) -> Tran:
    """The four operands of ``tran <tstep> <tstop> <tstart> <tmax> [uic]``.

    A two- or three-operand line has no explicit maximum time step and is
    refused: the record must state one.
    """
    words = line.split()
    assert words and words[0].lower() == _TRAN_COMMAND
    operands = words[1:]
    if operands and operands[-1].lower() == "uic":
        operands = operands[:-1]
    where = f"'analyses' entry {line!r}"
    if len(operands) != 4:
        raise OscillatorManifestError(
            f"{path}: {where}: the oscillator bench needs one transient analysis in the "
            "four-operand form 'tran <tstep> <tstop> <tstart> <tmax>' so the maximum "
            "time step is explicit and can be recorded; got "
            f"{len(operands)} operand(s)"
        )
    tstep, tstop, tstart, tmax = (
        parse_time(word, f"{where}, operand {i + 1}", path) for i, word in enumerate(operands)
    )
    for ok, field, rule in (
        (tstep > 0, "tstep (operand 1)", "> 0"),
        (tstart >= 0, "tstart (operand 3)", ">= 0"),
        (tstop > tstart, "tstop (operand 2)", "> tstart"),
        (tmax > 0, "tmax (operand 4)", "> 0 (0 would disable the explicit maximum time step)"),
    ):
        if not ok:
            raise OscillatorManifestError(f"{path}: {where}: {field} must be {rule}")
    return Tran(tstep, tstop, tstart, tmax)


def parse_oscillator(manifest: dict, path: Path) -> Oscillator:
    """Validate the manifest's ``oscillator`` block against its ``analyses``.

    Refuses, naming the manifest and the field: a missing or non-object
    block; no output; a malformed output name or node name; duplicate
    output names or measurements; a non-positive or non-integer cycle count;
    a malformed time; a window that is empty or lies outside the simulated
    span; anything but one four-operand ``tran`` line.
    """
    raw = manifest.get(MANIFEST_KEY)
    if not isinstance(raw, dict):
        raise OscillatorManifestError(
            f"{path}: '{MANIFEST_KEY}' must be a JSON object, got {type(raw).__name__}"
        )
    unknown = sorted(set(raw) - {"outputs", "t_start", "t_stop", "cycles", "window"})
    if unknown:
        raise OscillatorManifestError(
            f"{path}: unknown key(s) in the '{MANIFEST_KEY}' block: {', '.join(unknown)}; "
            "known: outputs, t_start, t_stop, cycles, window"
        )

    raw_outputs = raw.get("outputs")
    if not isinstance(raw_outputs, dict) or not raw_outputs:
        raise OscillatorManifestError(
            f"{path}: '{MANIFEST_KEY}.outputs' must be a non-empty JSON object mapping an "
            f"output name to [positive node, negative node], got {raw_outputs!r}"
        )
    outputs: list[Output] = []
    for name, nodes in raw_outputs.items():
        where = f"'{MANIFEST_KEY}.outputs[{name!r}]'"
        if not isinstance(name, str) or not _OUTPUT_RE.match(name):
            raise OscillatorManifestError(
                f"{path}: {where}: output name must be lower-case alphanumeric or "
                f"underscore and start with a letter, got {name!r}"
            )
        if not isinstance(nodes, list) or len(nodes) != 2 or not all(
            isinstance(node, str) and _NAME_RE.match(node) for node in nodes
        ):
            raise OscillatorManifestError(
                f"{path}: {where} must be [positive node, negative node] as two ngspice "
                f"node names, got {nodes!r}"
            )
        outputs.append(Output(name, nodes[0], nodes[1]))
    if len({o.name for o in outputs}) != len(outputs):
        raise OscillatorManifestError(
            f"{path}: '{MANIFEST_KEY}.outputs' names an output twice"
        )

    cycles = raw.get("cycles")
    if isinstance(cycles, bool) or not isinstance(cycles, int) or cycles < 1:
        raise OscillatorManifestError(
            f"{path}: '{MANIFEST_KEY}.cycles' must be an integer of at least 1, got {cycles!r}"
        )
    for key in ("t_start", "t_stop"):
        if key not in raw:
            raise OscillatorManifestError(
                f"{path}: '{MANIFEST_KEY}.{key}' is required: the record must state "
                "the measurement window"
            )
    t_start = parse_time(raw.get("t_start"), f"'{MANIFEST_KEY}.t_start'", path)
    t_stop = parse_time(raw.get("t_stop"), f"'{MANIFEST_KEY}.t_stop'", path)
    if t_start < 0 or t_start >= t_stop:
        raise OscillatorManifestError(
            f"{path}: the measurement window must satisfy 0 <= t_start < t_stop, got "
            f"{format_time(t_start)} to {format_time(t_stop)}"
        )

    tran_lines = _tran_lines(manifest.get("analyses") or ())
    if len(tran_lines) != 1:
        raise OscillatorManifestError(
            f"{path}: an oscillator bench needs exactly one 'tran' line in 'analyses', "
            f"found {len(tran_lines)}"
        )
    tran = parse_tran(tran_lines[0][1], path)
    if t_start < tran.tstart or t_stop > tran.tstop:
        raise OscillatorManifestError(
            f"{path}: the measurement window {format_time(t_start)} to {format_time(t_stop)} "
            f"lies outside the simulated span {format_time(tran.tstart)} to "
            f"{format_time(tran.tstop)}; extend the 'tran' line or move the window"
        )
    window = _parse_window(raw.get("window"), path)
    taken = {name for output in outputs for name in output.measurements(cycles)}
    clash = sorted(taken & {entry.name for entry in window})
    if clash:
        raise OscillatorManifestError(
            f"{path}: '{MANIFEST_KEY}.window' names the measurement(s) {', '.join(clash)} "
            "that an output of the same block already generates; give each measurement "
            "its own name"
        )
    return Oscillator(tuple(outputs), t_start, t_stop, cycles, tran, window)


_WINDOW_KEYWORDS = ("trig", "targ", "when", "from", "to", "td", "rise", "fall", "cross")


def _parse_window(raw, path: Path) -> tuple[WindowMeasurement, ...]:
    """The ``window`` map of an ``oscillator`` block: measurement names to
    the ``meas`` operation each evaluates over the block's window. Absent or
    empty means none. Refused, naming the manifest and the entry: a non-object
    map, a malformed name, a blank or multi-line operation, and an operation
    that carries its own ``from`` / ``to`` / ``td`` or crossing keywords --
    the window is the block's, and the generated line supplies it.
    """
    if raw is None:
        return ()
    where = f"'{MANIFEST_KEY}.window'"
    if not isinstance(raw, dict):
        raise OscillatorManifestError(
            f"{path}: {where} must be a JSON object mapping a measurement name to the "
            f"operation a 'meas tran' evaluates over the window, got {raw!r}"
        )
    found: list[WindowMeasurement] = []
    for name, operation in raw.items():
        entry = f"{where}[{name!r}]"
        if not isinstance(name, str) or not _OUTPUT_RE.match(name):
            raise OscillatorManifestError(
                f"{path}: {entry}: measurement name must be lower-case alphanumeric or "
                f"underscore and start with a letter, got {name!r}"
            )
        if not isinstance(operation, str) or not operation.strip() or "\n" in operation:
            raise OscillatorManifestError(
                f"{path}: {entry} must be the operation and expression 'meas tran' evaluates "
                f"over the window, such as \"avg v(x)\", got {operation!r}"
            )
        keywords = [
            token
            for token in operation.split()
            if token.casefold().partition("=")[0] in _WINDOW_KEYWORDS
        ]
        if keywords:
            raise OscillatorManifestError(
                f"{path}: {entry} must not carry the keyword(s) {', '.join(keywords)}: the "
                "measurement window and the crossings are the block's, and the generated "
                "line supplies them"
            )
        found.append(WindowMeasurement(name, operation.strip()))
    return tuple(found)


def _merge_string_map(manifest: dict, key: str, generated: dict[str, str], path: Path) -> None:
    """Add ``generated`` to the manifest's ``key`` map, refusing a redefinition."""
    declared = manifest.get(key)
    if declared is None:
        declared = {}
    if not isinstance(declared, dict):
        return  # the core's own validation reports the bad shape, with its wording
    clash = sorted(set(declared) & set(generated))
    if clash:
        raise OscillatorManifestError(
            f"{path}: 'measure' redefines the oscillator measurement(s) {', '.join(clash)}; "
            "they are generated from the 'oscillator' block -- remove them from 'measure'"
        )
    manifest[key] = {**declared, **generated}


def _scale_tmax(manifest: dict, path: Path, scale: float) -> Tran:
    """Multiply the maximum time step of the manifest's ``tran`` line by
    ``scale``, in place, and return the ``tran`` as the manifest stated it.
    The line is written back in the ten-significant-digit form
    :func:`format_time` gives every deck, so the scaled step the deck takes
    is whatever that form spells.

    A ``scale`` that is not a positive finite number other than 1 is refused
    here as well as by the CLI, so a hand-built call cannot pass one.
    """
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not (
        math.isfinite(scale) and scale > 0 and scale != 1
    ):
        raise OscillatorManifestError(
            f"{path}: the time-step scale must be a positive number other than 1 "
            f"(0.5 halves the maximum step), got {scale!r}"
        )
    tran_lines = _tran_lines(manifest.get("analyses") or ())
    if len(tran_lines) != 1:
        raise OscillatorManifestError(
            f"{path}: an oscillator bench needs exactly one 'tran' line in 'analyses', "
            f"found {len(tran_lines)}"
        )
    index, line = tran_lines[0]
    stated = parse_tran(line, path)
    scaled = Tran(stated.tstep, stated.tstop, stated.tstart, stated.tmax * scale)
    words = ["tran"]
    words += [format_time(value) for value in (scaled.tstep, scaled.tstop, scaled.tstart, scaled.tmax)]
    if line.split()[-1].lower() == "uic":
        words.append("uic")
    manifest["analyses"][index] = " ".join(words)
    return stated


def derive(manifest: dict, path: Path, tmax_scale: float | None = None) -> None:
    """The core's ``derive`` hook for an oscillator bench: read the
    ``oscillator`` block and add the measurement commands, the named
    measurements and the evidence fields it implies. Everything added is
    then validated by the core exactly as if it had been written in the
    manifest.

    ``tmax_scale`` (the ``--tmax-scale`` flag) multiplies the maximum time
    step of the ``tran`` line first -- see the module docstring's time-step
    check -- and adds a ``notes`` entry naming the step the manifest states.
    """
    if MANIFEST_KEY not in manifest:
        if tmax_scale is not None:
            raise OscillatorManifestError(
                f"{path}: a time-step scale needs an oscillator bench: this manifest has "
                f"no '{MANIFEST_KEY}' block"
            )
        return
    stated = None
    if tmax_scale is not None:
        stated = _scale_tmax(manifest, path, tmax_scale)
    osc = parse_oscillator(manifest, path)
    manifest["analyses"] = list(manifest.get("analyses") or ()) + osc.analyses()
    _merge_string_map(manifest, "measure", osc.measurements(), path)
    evidence = manifest.get("evidence")
    evidence = {} if evidence is None else evidence
    if isinstance(evidence, dict):
        fields = osc.evidence_fields()
        clash = sorted(set(evidence) & set(fields))
        if clash:
            raise OscillatorManifestError(
                f"{path}: 'evidence' restates the oscillator field(s) {', '.join(clash)}; "
                "they are generated from the 'oscillator' block, so a record cannot "
                "state a window other than the one its deck measured"
            )
        if stated is not None:
            notes = evidence.get("notes") or []
            fields["notes"] = [
                *(notes if isinstance(notes, list) else [notes]),
                (
                    f"maximum time step scaled by {tmax_scale:g} (--tmax-scale, the time-step "
                    f"check): the manifest's 'tran' line states {human_time(stated.tmax)}, "
                    f"this run's decks used {human_time(osc.tran.tmax)}"
                ),
            ]
        manifest["evidence"] = {**evidence, **fields}
