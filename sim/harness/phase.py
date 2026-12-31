"""Four-phase measurement: the edge spacing of two differential outputs that
are nominally a quarter period apart (issue #63).

BLOCK-SPECIFIC (gf180-mcml-vco). It sits on top of the ``oscillator`` block,
which already measures each pair's frequency and sustained amplitude::

    "oscillator": {..., "outputs": {"clk": ["clk_0", "clk_2"],
                                    "clkq": ["clk_1", "clk_3"]},
                   "sustained": {"min_amplitude": "1m"}},
    "phase": {"reference": "clk", "quadrature": "clkq"}

``reference`` is pair A and ``quadrature`` pair B; each pair's first node is
its ``p`` leg and its second its ``n`` leg.

**Edges.** Over the oscillator block's own window, the first ``N + 1`` rising
crossings after ``t_start`` are taken of six signals per pair-of-pairs: each
pair's differential voltage ``v(p) - v(n)`` through zero, and each leg's
single-ended voltage through its pair's threshold, the time average of
``(v(p) + v(n)) / 2`` over the window -- one level for both legs of a pair.
Each signal's edge time is the mean of those ``N + 1`` crossing times, and the
period ``T`` is the span of pair A's differential edges divided by ``N``. With
late-cycle qualification, the oscillator block reports frequency separately
over the final quarter. The phase calculation still uses the early edges.

**Figures.**

- ``quad_phase_deg``: ``360 (t_B - t_A) / T`` of the differential edges,
  pair B's minus pair A's, wrapped into [-180, 180). Positive: B's rising
  edge follows A's.
- ``quad_err_deg``: ``quad_phase_deg`` minus +90 when it is positive, minus
  -90 when it is negative; ``quad_err_ps`` is that angle as a time,
  ``quad_err_deg / 360 * T``.
- ``in_a_err_deg`` / ``in_b_err_deg``: ``360 (t_n - t_p) / T`` of the two
  single-ended edges of one pair, the ``n`` leg's minus the ``p`` leg's,
  wrapped into [0, 360), minus 180; ``..._err_ps`` likewise.
- ``phase_period_dev_ps``: the largest difference, over pair B and the four
  legs, between a signal's mean period and pair A's. A settled oscillation
  has one period, so this is the check that the edges belong to one.
- ``threshold_a_v`` / ``threshold_b_v``: the single-ended thresholds used.

``phase_valid`` is 1 only where both pairs are sustained and all six signals
have their first ``N + 1`` rising crossings inside the window. Where it is 0
every angle and time above reads :data:`NO_PHASE`.

The leg signals are padded beyond ``t_stop`` exactly as ``oscillator.py``
pads the differential one, so that a leg that does not cross fails no
``meas``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .evidence import PHASE_DEFINITION_KEY
from .oscillator import (
    _PAD_AMPLITUDE,
    _REST_OFFSET_V,
    MANIFEST_KEY as OSCILLATOR_KEY,
    Output,
    _number,
    format_time,
    parse_oscillator,
)
from .testbench import merge_generated

#: The manifest key this block reads (pass to ``testbench.load`` as ``extra_keys``).
MANIFEST_KEY = "phase"
EXTRA_KEYS = (MANIFEST_KEY,)

#: What every phase figure reads where there is no phase to report: outside
#: every range an angle in degrees or an edge error in ps can take here.
NO_PHASE = -999


class PhaseManifestError(ValueError):
    """The ``phase`` block, or the oscillator block it measures, is malformed."""


@dataclass(frozen=True)
class Phase:
    """A validated ``phase`` declaration with the oscillator it reads."""

    reference: Output
    quadrature: Output
    t_start: float
    t_stop: float
    cycles: int
    pad_period: float

    def _pairs(self) -> tuple[tuple[str, Output], tuple[str, Output]]:
        return (("a", self.reference), ("b", self.quadrature))

    def _edges(self) -> list[tuple[str, str]]:
        """``(edge name, signal vector)`` of the six signals crossed."""
        found: list[tuple[str, str]] = []
        for tag, output in self._pairs():
            found += [
                (f"{tag}_d", output.diff),
                (f"{tag}_p", f"h_phase_{tag}_p_sig"),
                (f"{tag}_n", f"h_phase_{tag}_n_sig"),
            ]
        return found

    def analyses(self) -> list[str]:
        start, stop = format_time(self.t_start), format_time(self.t_stop)
        t_stop = _number(self.t_stop)
        pad = (
            f"{_number(_REST_OFFSET_V)} + {_PAD_AMPLITUDE:g}*(time >= {t_stop})"
            f"*sin(2*PI*(time - {t_stop})/{format_time(self.pad_period)} + PI)"
        )
        lines: list[str] = []
        for tag, output in self._pairs():
            lines += [
                f"let h_phase_cm_{tag} = (v({output.diff_p}) + v({output.diff_n}))/2",
                f"meas tran h_phase_thr_{tag} avg h_phase_cm_{tag} from={start} to={stop}",
            ]
            for leg, node in (("p", output.diff_p), ("n", output.diff_n)):
                lines.append(f"let h_phase_{tag}_{leg}_sig = v({node}) - h_phase_thr_{tag} + {pad}")
        count = self.cycles + 1
        edges = self._edges()
        for edge, signal in edges:
            lines += [
                f"meas tran h_phase_{edge}_{k} when {signal}=0 rise={k} td={start}"
                for k in range(1, count + 1)
            ]
            total = " + ".join(f"h_phase_{edge}_{k}" for k in range(1, count + 1))
            lines.append(f"let h_phase_{edge} = ({total})/{count}")

        # Each sequence starts at td=start and rises are ordered, so its
        # last crossing bounds every timestamp used by the phase calculation.
        inside = "".join(
            f"*(h_phase_{edge}_{count} <= {t_stop})"
            for edge, _ in edges
        )
        a, b = self.reference, self.quadrature
        lines += [
            f"let h_phase_ok = {a.sustained}*{b.sustained}{inside}",
            f"let h_phase_period = (h_phase_a_d_{count} - h_phase_a_d_1)/{self.cycles}",
            "let h_phase_turns = (h_phase_b_d - h_phase_a_d)/h_phase_period",
            "let h_phase_quad = 360*(h_phase_turns - floor(h_phase_turns + 0.5))",
            "let h_phase_quad_err = h_phase_quad - 90*(2*(h_phase_quad >= 0) - 1)",
        ]
        for tag, _ in self._pairs():
            lines += [
                f"let h_phase_turns_{tag} = (h_phase_{tag}_n - h_phase_{tag}_p)/h_phase_period",
                (
                    f"let h_phase_in_{tag}_err = "
                    f"360*(h_phase_turns_{tag} - floor(h_phase_turns_{tag})) - 180"
                ),
            ]
        deviations = [
            f"abs((h_phase_{edge}_{count} - h_phase_{edge}_1)/{self.cycles} - h_phase_period)"
            for edge, _ in edges
            if edge != "a_d"
        ]
        lines.append("let h_phase_dev = 0")
        for term in deviations:
            lines.append(
                f"let h_phase_dev = h_phase_dev*(h_phase_dev >= {term}) "
                f"+ {term}*(h_phase_dev < {term})"
            )
        return lines

    def measurements(self) -> dict[str, str]:
        def gated(expr: str) -> str:
            return f"h_phase_ok*(({expr}) + {-NO_PHASE}) - {-NO_PHASE}"

        def as_ps(angle: str) -> str:
            return f"{angle}/360*h_phase_period*1e12"

        found = {
            "phase_valid": "h_phase_ok",
            "quad_phase_deg": gated("h_phase_quad"),
        }
        for name, angle in (
            ("quad", "h_phase_quad_err"),
            ("in_a", "h_phase_in_a_err"),
            ("in_b", "h_phase_in_b_err"),
        ):
            found[f"{name}_err_deg"] = gated(angle)
            found[f"{name}_err_ps"] = gated(as_ps(angle))
        found["phase_period_dev_ps"] = gated("h_phase_dev*1e12")
        found["threshold_a_v"] = "h_phase_thr_a"
        found["threshold_b_v"] = "h_phase_thr_b"
        return found

    def evidence_fields(self) -> dict[str, object]:
        a, b = self.reference, self.quadrature
        return {
            PHASE_DEFINITION_KEY: (
                f"pair A = v({a.diff_p}) - v({a.diff_n}), pair B = v({b.diff_p}) - "
                f"v({b.diff_n}). Each edge time is the mean of the first {self.cycles + 1} "
                f"rising crossings after the window start (the {self.cycles} averaged periods; "
                "T is pair A's period): differential edges through 0 V, single-ended edges "
                "through the pair's threshold, the window average of (v(p) + v(n))/2 "
                "(threshold_a_v, threshold_b_v). quad_phase_deg = 360 (t_B - t_A)/T wrapped "
                "into [-180, 180), positive when B's rising edge follows A's; quad_err = "
                "quad_phase_deg - 90 if it is positive, + 90 if negative. in_a_err and "
                f"in_b_err = 360 (t_n - t_p)/T in [0, 360) - 180, with p/n = {a.diff_p}/"
                f"{a.diff_n} and {b.diff_p}/{b.diff_n}. ps = deg/360 x T. phase_valid is 1 "
                "only if both pairs sustain and all six signals have all required crossings "
                f"inside the window. Otherwise every phase figure reads {NO_PHASE}: no figure"
            )
        }


def parse_phase(manifest: dict, path: Path) -> Phase:
    """Validate the manifest's ``phase`` block against its ``oscillator`` block."""
    raw = manifest.get(MANIFEST_KEY)
    if not isinstance(raw, dict) or set(raw) != {"reference", "quadrature"}:
        raise PhaseManifestError(
            f"{path}: '{MANIFEST_KEY}' must be a JSON object with exactly 'reference' and "
            f"'quadrature', got {raw!r}"
        )
    if OSCILLATOR_KEY not in manifest:
        raise PhaseManifestError(
            f"{path}: '{MANIFEST_KEY}' measures the outputs of an 'oscillator' block, and "
            "this manifest has none"
        )
    oscillator = parse_oscillator(manifest, path)
    if not oscillator.sustained:
        raise PhaseManifestError(
            f"{path}: '{MANIFEST_KEY}' needs the 'oscillator' block to declare 'sustained': "
            "a point without sustained oscillation reports no phase figure"
        )
    outputs = {output.name: output for output in oscillator.outputs}
    for key in ("reference", "quadrature"):
        if not isinstance(raw[key], str) or raw[key] not in outputs:
            raise PhaseManifestError(
                f"{path}: '{MANIFEST_KEY}.{key}' must name an output of the 'oscillator' "
                f"block ({', '.join(outputs)}), got {raw[key]!r}"
            )
    if raw["reference"] == raw["quadrature"]:
        raise PhaseManifestError(
            f"{path}: '{MANIFEST_KEY}' needs two different outputs, got {raw['reference']!r} twice"
        )
    return Phase(
        outputs[raw["reference"]], outputs[raw["quadrature"]], oscillator.t_start,
        oscillator.t_stop, oscillator.cycles, oscillator.pad_period,
    )


def derive(manifest: dict, path: Path) -> None:
    """The core's ``derive`` hook for a four-phase bench. Runs after
    ``oscillator.derive``, whose vectors it reads."""
    if MANIFEST_KEY not in manifest:
        return
    spec = parse_phase(manifest, path)
    manifest["analyses"] = list(manifest.get("analyses") or ()) + spec.analyses()
    for key, generated in (
        ("measure", spec.measurements()),
        ("evidence", spec.evidence_fields()),
    ):
        merge_generated(
            manifest, key, generated, path, PhaseManifestError,
            "restates the phase entr(y/ies) {clash}; they are generated from the 'phase' block",
        )
