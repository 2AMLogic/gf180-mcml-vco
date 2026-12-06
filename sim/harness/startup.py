"""Start-up bench: the time to reach 90 % of the settled amplitude, and the
direct component left in the output.

BLOCK-SPECIFIC (gf180-mcml-vco, issue #10). :mod:`oscillator` says whether a
point oscillates, how fast and with what amplitude. It does not say how long
the circuit took to get there, which is the question of a bench that starts
the oscillator without the testbench's kick (issue #10): a bench that always
kicks cannot tell a ring that starts on its own from one that latches, or
from one that rings down to rest. This module measures the start-up time of
every differential output of an ``oscillator`` block that records a missing
oscillation instead of failing on it (``oscillator.sustained``).

A bench declares::

    "startup": {"t90_fraction": 0.9}

beside its ``oscillator`` block, and :func:`derive` (the core's ``derive``
hook, see testbench.load) adds, per output ``<o>`` on nodes ``p`` and ``n``::

    let h_<o>_t90_level = h_<o>_sustained*<f>*h_<o>_amp
                         + (1 - h_<o>_sustained)*<no-start level>
    let h_<o>_abs = abs(h_<o>_diff)
    meas tran h_<o>_t90 when h_<o>_abs = h_<o>_t90_level rise=1 td=0
    meas tran h_<o>_dc  avg h_<o>_sig from=<t_start> to=<t_stop>

and these measurements::

    <o>_t90 = h_<o>_sustained*(h_<o>_t90 + 1) - 1
    <o>_dc  = h_<o>_dc

Definitions.

- **Time to 90 % of the settled amplitude** (``<o>_t90``, with ``f`` the
  declared fraction) is the time after ``t = 0`` at which
  ``|v(p) - v(n)|`` first rises through ``f`` times the settled amplitude --
  half the peak-to-peak of the same signal over the measurement window, the
  ``oscillator`` block's amplitude. It is searched from ``t = 0``, so a ring
  that reaches the level while its supply is still ramping reports that
  time. It reads ``-1`` (in seconds) where the oscillation is not sustained:
  there is no settled amplitude to take 90 % of. The crossing is found on
  the padded copy of the signal (``oscillator.py``, sustained mode), so the
  ``meas`` never fails for want of a crossing: at a sustained point the
  window holds the full amplitude, so the level is reached inside the run;
  at a point that is not sustained the level is the *no-start level*,
  :data:`NO_START_LEVEL`, which the real signal never reaches and the
  padding crosses within its first half-wave -- beyond the window, so the
  time is the padding's, and the verdict ``h_<o>_sustained`` turns it into
  ``-1``. Without that substitution a point with no amplitude at all would
  look for the level ``0`` and find none: ``|x|`` never rises through zero.
- **Direct component** (``<o>_dc``) is the time average of ``v(p) - v(n)``
  over the measurement window. An oscillation symmetric about zero leaves
  ``0``; a stage that is latched leaves a direct component of the order of
  its swing, with no amplitude to speak of.

Start-up discipline: ``analyses`` must carry its ``tran`` line with
``tstart == 0``. What brings the circuit out of rest -- a supply ramp and a
small deliberate asymmetry, latched initial conditions, the kick -- is the
fragment's and the sweep's to state; this module measures the consequence
from the first time point on.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from .evidence import T90_DEFINITION_KEY
from .oscillator import (
    MANIFEST_KEY as OSCILLATOR_KEY,
)
from .oscillator import (
    Output,
    _tran_lines,
    format_time,
    parse_oscillator,
)

#: The manifest key this block reads (pass to ``testbench.load`` as ``extra_keys``).
MANIFEST_KEY = "startup"
EXTRA_KEYS = (MANIFEST_KEY,)

#: The level, in volts, that the t90 crossing looks for at a point whose
#: oscillation is not sustained: 60 % of the padding's amplitude. The
#: padding's stored samples (twelve or more to a half-wave) straddle it on
#: both sides whatever their phase, and the real signal, a few volts at
#: most, never reaches it.
NO_START_LEVEL = 600.0


class StartupManifestError(ValueError):
    """The ``startup`` block, or the oscillator block it measures, is malformed."""


@dataclass(frozen=True)
class Startup:
    """A validated ``startup`` declaration together with the oscillator
    outputs and window it is measured on."""

    outputs: tuple[Output, ...]
    t_start: float
    t_stop: float
    fraction: float

    def analyses(self) -> list[str]:
        start, stop = format_time(self.t_start), format_time(self.t_stop)
        lines: list[str] = []
        for output in self.outputs:
            level = f"h_{output.name}_t90_level"
            lines += [
                (
                    f"let {level} = {output.sustained}*{self.fraction:.12g}*{output.amp} "
                    f"+ (1 - {output.sustained})*{NO_START_LEVEL:g}"
                ),
                f"let h_{output.name}_abs = abs({output.diff})",
                f"meas tran h_{output.name}_t90 when h_{output.name}_abs = {level} rise=1 td=0",
                f"meas tran h_{output.name}_dc avg {output.sig} from={start} to={stop}",
            ]
        return lines

    def measurements(self) -> dict[str, str]:
        found: dict[str, str] = {}
        for output in self.outputs:
            found[f"{output.name}_t90"] = f"{output.sustained}*(h_{output.name}_t90 + 1) - 1"
            found[f"{output.name}_dc"] = f"h_{output.name}_dc"
        return found

    def evidence_fields(self) -> dict[str, object]:
        return {
            T90_DEFINITION_KEY: (
                f"time after t = 0 at which the magnitude of the differential output first "
                f"rises through {self.fraction:g} x its settled amplitude (half the "
                f"peak-to-peak over the measurement window); -1 s where the oscillation "
                "is not sustained"
            )
        }


def parse_startup(manifest: dict, path: Path) -> Startup:
    """Validate the manifest's ``startup`` block against its ``oscillator``
    block and ``analyses``.

    Refused, naming the manifest and the field: a missing or non-object
    block; an unknown key; a fraction that is not a finite number strictly
    between 0 and 1; no ``oscillator`` block; an ``oscillator`` block
    without ``sustained`` (the time to a fraction of the settled amplitude
    is only defined where a missing oscillation is recorded, not failed);
    a transient that does not start at ``t = 0``.
    """
    raw = manifest.get(MANIFEST_KEY)
    if not isinstance(raw, dict):
        raise StartupManifestError(
            f"{path}: '{MANIFEST_KEY}' must be a JSON object, got {type(raw).__name__}"
        )
    where = f"'{MANIFEST_KEY}'"
    unknown = sorted(set(raw) - {"t90_fraction"})
    if unknown:
        raise StartupManifestError(
            f"{path}: unknown key(s) in the '{MANIFEST_KEY}' block: {', '.join(unknown)}; "
            "known: t90_fraction"
        )
    fraction = raw.get("t90_fraction")
    if (
        isinstance(fraction, bool) or not isinstance(fraction, (int, float))
        or not math.isfinite(fraction) or not 0 < fraction < 1
    ):
        raise StartupManifestError(
            f"{path}: {where}.t90_fraction must be a finite number strictly between 0 and 1 "
            f"(0.9 is the time to 90 % of the settled amplitude), got {fraction!r}"
        )
    if OSCILLATOR_KEY not in manifest:
        raise StartupManifestError(
            f"{path}: '{MANIFEST_KEY}' measures the outputs of an 'oscillator' block, and "
            "this manifest has none"
        )
    oscillator = parse_oscillator(manifest, path)
    if not oscillator.sustained:
        raise StartupManifestError(
            f"{path}: '{MANIFEST_KEY}' needs the 'oscillator' block to declare 'sustained': "
            "the time to a fraction of the settled amplitude is defined only where a "
            "missing oscillation is recorded, not failed"
        )
    tran_lines = _tran_lines(manifest.get("analyses") or ())
    if not tran_lines:
        raise StartupManifestError(
            f"{path}: '{MANIFEST_KEY}' needs the 'oscillator' block's 'tran' line in 'analyses'"
        )
    if oscillator.tran.tstart != 0.0:
        raise StartupManifestError(
            f"{path}: a start-up bench must simulate from tstart = 0 so the start-up is "
            f"measured from the first time point on; the 'tran' line starts at "
            f"{oscillator.tran.tstart:g} s"
        )
    return Startup(oscillator.outputs, oscillator.t_start, oscillator.t_stop, float(fraction))


def derive(manifest: dict, path: Path) -> None:
    """The core's ``derive`` hook for a start-up bench: add the time-to-90 %
    crossing and the direct component of every oscillator output, their
    measurements and the evidence field that states the definition. Runs
    after ``oscillator.derive``, whose vectors it reads; everything it adds
    is validated by the core exactly as if it had been written in the
    manifest."""
    if MANIFEST_KEY not in manifest:
        return
    spec = parse_startup(manifest, path)
    manifest["analyses"] = list(manifest.get("analyses") or ()) + spec.analyses()
    declared = manifest.get("measure")
    declared = {} if declared is None else declared
    if isinstance(declared, dict):
        generated = spec.measurements()
        clash = sorted(set(declared) & set(generated))
        if clash:
            raise StartupManifestError(
                f"{path}: 'measure' redefines the start-up measurement(s) {', '.join(clash)}; "
                "they are generated from the 'startup' block -- remove them from 'measure'"
            )
        manifest["measure"] = {**declared, **generated}
    evidence = manifest.get("evidence")
    evidence = {} if evidence is None else evidence
    if isinstance(evidence, dict):
        fields = spec.evidence_fields()
        clash = sorted(set(evidence) & set(fields))
        if clash:
            raise StartupManifestError(
                f"{path}: 'evidence' restates the start-up field(s) {', '.join(clash)}; "
                "they are generated from the 'startup' block"
            )
        manifest["evidence"] = {**evidence, **fields}
