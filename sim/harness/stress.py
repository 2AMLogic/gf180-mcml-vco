"""Device-stress bench: worst-case terminal-pair voltages (and resistor current)
per device over the whole transient, including start-up and the kick pulse.

BLOCK-SPECIFIC (gf180-mcml-vco, issue #9, DR-008). Every node of the oscillator
must stay inside its device's rated MOS terminal-pair voltages and both body junctions and
resistor voltage / current density limits over the entire transient, start-up
and the kick included. A frequency reached by exceeding a rating is a failing
result.

The authoritative ratings for ``nfet_03v3``, ``pfet_03v3`` and ``ppolyf_u_1k``
are recorded here in :data:`PDK_RATINGS`, each citing the GF180MCU PDK document
and section it comes from. A bench declares its monitored devices once in its
``tb.json`` under the ``stress`` key::

    "analyses": ["tran 2.5p 30n 0 2.5p"],
    "stress": {
      "mos_coverage": "all_terminal_pairs",
      "devices": [
        {
          "name": "x1_xm1",
          "model": "nfet_03v3",
          "role": "stage 1 forward pair (in_p)",
          "terminals": ["xvco.stage1_out_n", "xvco.stage2_out_n", "xvco.x1.net1", "0"]
        },
        {
          "name": "x1_xr1",
          "model": "ppolyf_u_1k",
          "role": "stage 1 loop load (out_n)",
          "terminals": ["xvco.stage1_out_n", "xvco.x1.net3", "0"],
          "width_um": 1.0,
          "current_vector": "@r.xvco.x1.xr1.rt1[i]"
        }
      ]
    }

and :func:`derive` generates the whole-transient ``vecmax(...)`` measurements,
the PDK rating checks in ``checks``, and the validated evidence fields.

``devices`` may instead name a committed JSON file holding that array, by its
repository path (issue #27)::

    "stress": {"devices": "design/netlist/vco_core_pfet_fingers.devices.json"}

One table per DUT netlist, which every bench of that DUT names rather than
copies, the way the ``dut`` key names the netlist. The file is resolved by
the ``dut`` key's rules (:func:`testbench.resolve_repo_file`: repository-
relative, existing, inside the repository), decoded strictly, and validated
entry for entry as the inline form is. The spec :func:`derive` returns holds
what it read as a :class:`testbench.InputFile`, so the loader freezes it with
the run and names it with its sha256 in the record's provenance; the
manifest's own hash stays that of the file as written. Each entry's error
names the table file it is in, not the manifest that named it.

Start-up discipline: ``analyses`` must carry one four-operand ``tran`` line
with ``tstart == 0`` (``tran <tstep> <tstop> 0 <tmax>``), so no stress bench
can silently skip start-up or the kick pulse.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

from .oscillator import (
    _OUTPUT_RE,
    _tran_lines,
    human_time,
    parse_tran,
)
from .strict_json import load_strict
from .testbench import InputFile, Testbench, merge_generated, resolve_repo_file

#: The manifest key this module reads (pass to ``testbench.load`` as ``extra_keys``).
MANIFEST_KEY = "stress"
EXTRA_KEYS = (MANIFEST_KEY,)

#: Valid node name in a terminal list: ground ``"0"`` or an ngspice node name.
_NODE_RE = re.compile(r"^(?:0|[A-Za-z_][A-Za-z0-9_.]*)$")

#: What a body-junction forward-bias check can resolve, in volts: ngspice's own
#: voltage tolerance (``vntol``, 1e-6 V). The rating is unchanged -- a core
#: junction is not forward biased, i.e. ``Vdb_fwd <= 0 V`` -- but a transient
#: that starts from an unpowered circuit (issue #10: a supply ramping from
#: 0) has every junction at 0 V bias in its operating point, and the solver
#: leaves those nodes at +/-1e-13 V, either sign. Without this the strict
#: comparison fails on which way the rounding went. Added to the check's
#: limit only; :data:`PDK_RATINGS` and the evidence a record keeps of the
#: rating are untouched.
FORWARD_BIAS_TOLERANCE_V = 1e-6

#: Pinned documentation URLs in the official GlobalFoundries GF180MCU PDK docs.
_DOCS_BASE = "https://gf180mcu-pdk.readthedocs.io/en/latest"


@dataclass(frozen=True)
class RatingSource:
    """One authoritative PDK document citation behind a device rating."""

    document: str
    section: str
    statement: str
    url: str


@dataclass(frozen=True)
class DeviceRating:
    """Rated operating limits for one GF180MCU PDK device model."""

    model: str
    kind: str  # "nmos" | "pmos" | "resistor"
    summary: str
    voltage_max_v: float
    vdb_fwd_max_v: float | None = None
    current_max_ma_per_um: float | None = None
    breakdown_note: str = ""
    sources: tuple[RatingSource, ...] = ()


#: Authoritative GF180MCU PDK ratings for the three devices in this block
#: (DR-001, DR-008, issue #9). Every number is traced to the official GF180MCU
#: PDK documentation (``google/gf180mcu-pdk``) and the pinned model library
#: (``open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7``).
PDK_RATINGS: dict[str, DeviceRating] = {
    "nfet_03v3": DeviceRating(
        model="nfet_03v3",
        kind="nmos",
        summary="3.3 V thin-oxide LV NMOS: |Vds|, |Vgs|, |Vgd|, |Vgb|, |Vdb|, |Vsb| <= 3.63 V; Vb - Vd and Vb - Vs <= 0 V",
        voltage_max_v=3.63,
        vdb_fwd_max_v=0.0,
        breakdown_note=(
            "Reference breakdowns (not operating limits): "
            "BVDSS >= 7 V, BVDSF >= 6.5 V, |BVox| >= 7 V, N+/P- junction >= 7 V."
        ),
        sources=(
            RatingSource(
                document="GF180MCU Design Manual (drm_14_1.rst)",
                section="14.1.2 Power Supply Voltage Limits & 14.1.4.1 Hot Carrier Induced FET Degradation",
                statement="3.3 V nominal LV supply with 10 % overshoot tolerance (Vddmax = 1.1 * 3.3 V = 3.63 V); FET drain-source voltage must stay within Vddmax.",
                url=f"{_DOCS_BASE}/physical_verification/design_manual/drm_14_1.html",
            ),
            RatingSource(
                document="GF180MCU Design Manual (drm_14_1.rst)",
                section="14.1.4.2 Voltage Limits Due to Gate Oxide Breakdown",
                statement="Maximum absolute DC voltage allowed between the gate and any other FET node (gate-node voltage) is 3.63 V for thin oxide.",
                url=f"{_DOCS_BASE}/physical_verification/design_manual/drm_14_1.html",
            ),
            RatingSource(
                document="GF180MCU Design Manual (drm_14_3.rst, drm_14_3_3.rst)",
                section="14.3 & 14.3.3 Latch-up Rules and Guidelines",
                statement="Core source/drain diffusions must not be forward biased under circuit operation without Latchup_MK and I/O latch-up rules (Vb - Vd <= 0 V for NMOS).",
                url=f"{_DOCS_BASE}/physical_verification/design_manual/drm_14_3.html",
            ),
            RatingSource(
                document="GF180MCU Electrical Parameters Specification (elec_specs_1.rst, 5_4.rst, 5_5.rst)",
                section="1.0 Low Voltage Devices (3.3V), 5.4 Oxide Breakdown, 5.5 Junction Breakdown",
                statement="Ioff characterized at |Vds| = 3.63 V; min breakdowns BVDSS = 7 V, BVDSF = 6.5 V, |BVox| = 7 V, N+/P- = 7 V.",
                url=f"{_DOCS_BASE}/analog/spice/elec_specs/elec_specs_1.html",
            ),
        ),
    ),
    "pfet_03v3": DeviceRating(
        model="pfet_03v3",
        kind="pmos",
        summary="3.3 V thin-oxide LV PMOS: |Vds|, |Vgs|, |Vgd|, |Vgb|, |Vdb|, |Vsb| <= 3.63 V; Vd - Vb and Vs - Vb <= 0 V",
        voltage_max_v=3.63,
        vdb_fwd_max_v=0.0,
        breakdown_note=(
            "Reference breakdowns (not operating limits): "
            "|BVDSS| >= 6.5 V, |BVDSF| >= 6.5 V, BVox >= 7 V, |P+/N- junction| >= 6.5 V."
        ),
        sources=(
            RatingSource(
                document="GF180MCU Design Manual (drm_14_1.rst)",
                section="14.1.2 Power Supply Voltage Limits & 14.1.4.1 Hot Carrier Induced FET Degradation",
                statement="3.3 V nominal LV supply with 10 % overshoot tolerance (Vddmax = 1.1 * 3.3 V = 3.63 V); FET drain-source voltage must stay within Vddmax.",
                url=f"{_DOCS_BASE}/physical_verification/design_manual/drm_14_1.html",
            ),
            RatingSource(
                document="GF180MCU Design Manual (drm_14_1.rst)",
                section="14.1.4.2 Voltage Limits Due to Gate Oxide Breakdown",
                statement="Maximum absolute DC voltage allowed between the gate and any other FET node (gate-node voltage) is 3.63 V for thin oxide.",
                url=f"{_DOCS_BASE}/physical_verification/design_manual/drm_14_1.html",
            ),
            RatingSource(
                document="GF180MCU Design Manual (drm_14_3.rst, drm_14_3_3.rst)",
                section="14.3 & 14.3.3 Latch-up Rules and Guidelines",
                statement="Core source/drain diffusions must not be forward biased under circuit operation without Latchup_MK and I/O latch-up rules (Vd - Vb <= 0 V for PMOS).",
                url=f"{_DOCS_BASE}/physical_verification/design_manual/drm_14_3.html",
            ),
            RatingSource(
                document="GF180MCU Electrical Parameters Specification (elec_specs_1.rst, 5_4.rst, 5_5.rst)",
                section="1.0 Low Voltage Devices (3.3V), 5.4 Oxide Breakdown, 5.5 Junction Breakdown",
                statement="Ioff characterized at |Vds| = 3.63 V; min breakdowns |BVDSS| = 6.5 V, |BVDSF| = 6.5 V, BVox = 7 V, |P+/N-| = 6.5 V.",
                url=f"{_DOCS_BASE}/analog/spice/elec_specs/elec_specs_1.html",
            ),
        ),
    ),
    "ppolyf_u_1k": DeviceRating(
        model="ppolyf_u_1k",
        kind="resistor",
        summary="1 kOhm/sq high-Rs P+ poly resistor (3.3 V area): |Vres|, |Vsub| <= 3.63 V; |Ires|/W <= 1.0 mA/um",
        voltage_max_v=3.63,
        vdb_fwd_max_v=None,
        current_max_ma_per_um=1.0,
        breakdown_note=(
            "Electrical Parameters Spec 6.1A gives Rsheet (800-1200 ohm/sq), TCR1 and VCR1 "
            "and states no standalone voltage breakdown beyond the 3.3 V area voltage limit (3.63 V) "
            "and Rule HRES.11 current density (1 mA/um)."
        ),
        sources=(
            RatingSource(
                document="GF180MCU Model Reference Guide (LV_1_4_4.rst, LV_4.rst) & sm141064.ngspice",
                section="1.4.4 & 4.0 Resistor Models (line 75 of sm141064.ngspice)",
                statement="ppolyf_u_1k is a 3-terminal 1k high-Rs P+ poly resistor on field oxide in the 3.3 V area; bounded by 3.3 V area Vddmax = 3.63 V (DRM 14.1.2).",
                url=f"{_DOCS_BASE}/analog/model_parameters/LV/LV_4.html",
            ),
            RatingSource(
                document="GF180MCU Design Manual (drm_10_03.rst)",
                section="10.3 HRES Poly Resistor (PHRES), Rule HRES.11*",
                statement="Maximum current density of Poly2 resistor is 1 mA/um of drawn width (1.0 mA for W = 1 um).",
                url=f"{_DOCS_BASE}/physical_verification/design_manual/drm_10_03.html",
            ),
            RatingSource(
                document="GF180MCU Electrical Parameters Specification (elec_specs_6_1.rst)",
                section="6.1A 1000 ohm/sq High Poly Resistor",
                statement="Sheet resistance 800/1000/1200 ohm/sq, TCR1 -1000 ppm/K, VCR1 -200 ppm/V (no separate voltage breakdown listed).",
                url=f"{_DOCS_BASE}/analog/spice/elec_specs/elec_specs_6_1.html",
            ),
        ),
    ),
}


class StressManifestError(ValueError):
    """The ``stress`` block, or the transient analysis it monitors, is malformed."""


def _abs_diff_max(a: str, b: str) -> str:
    """Whole-transient ``max_t |v(a) - v(b)|``, simplifying ground and identical nodes."""
    if a == b:
        return "0"
    if b == "0":
        return f"vecmax(abs(v({a})))"
    if a == "0":
        return f"vecmax(abs(v({b})))"
    return f"vecmax(abs(v({a}) - v({b})))"


def _signed_diff_max(a: str, b: str) -> str:
    """Whole-transient ``max_t (v(a) - v(b))``, simplifying ground and identical nodes."""
    if a == b:
        return "0"
    if b == "0":
        return f"vecmax(v({a}))"
    if a == "0":
        return f"vecmax(-v({b}))"
    return f"vecmax(v({a}) - v({b}))"


@dataclass(frozen=True)
class StressDevice:
    """One monitored device in a device-stress bench."""

    name: str
    model: str
    role: str
    terminals: tuple[str, ...]
    width_um: float | None = None
    current_vector: str = ""
    all_terminal_pairs: bool = False

    @property
    def rating(self) -> DeviceRating:
        return PDK_RATINGS[self.model]

    def measurements(self) -> dict[str, str]:
        """Whole-transient stress measurements for this device."""
        rating = self.rating
        if rating.kind in ("nmos", "pmos"):
            d, g, s, b = self.terminals

            def forward(node: str) -> str:
                return _signed_diff_max(b, node) if rating.kind == "nmos" else _signed_diff_max(node, b)

            out = {
                f"{self.name}_vds": _abs_diff_max(d, s),
                f"{self.name}_vgs": _abs_diff_max(g, s),
                f"{self.name}_vgd": _abs_diff_max(g, d),
                f"{self.name}_vdb": _abs_diff_max(d, b),
                f"{self.name}_vdb_fwd": forward(d),
            }
            if self.all_terminal_pairs:
                out.update({
                    f"{self.name}_vgb": _abs_diff_max(g, b),
                    f"{self.name}_vsb": _abs_diff_max(s, b),
                    f"{self.name}_vsb_fwd": forward(s),
                })
            return out
        # Resistor (3-terminal: n1, n2, sub)
        n1, n2, sub = self.terminals
        e1 = _abs_diff_max(n1, sub)
        e2 = _abs_diff_max(n2, sub)
        if e1 == "0" and e2 == "0":
            vsub = "0"
        elif e1 == "0":
            vsub = e2
        elif e2 == "0":
            vsub = e1
        else:
            vsub = f"max({e1}, {e2})"
        out = {
            f"{self.name}_vres": _abs_diff_max(n1, n2),
            f"{self.name}_vsub": vsub,
        }
        if self.current_vector:
            out[f"{self.name}_ires"] = f"vecmax(abs({self.current_vector}))"
        return out

    def checks(self) -> dict[str, dict]:
        """PDK rating checks for every generated measurement of this device."""
        rating = self.rating
        vmax = rating.voltage_max_v
        if rating.kind in ("nmos", "pmos"):
            assert rating.vdb_fwd_max_v is not None
            limits = {}
            voltages = [("ds", "14.1.2 / 14.1.4.1"), ("gs", "14.1.4.2"),
                        ("gd", "14.1.4.2"), ("db", "14.1.2")]
            junctions = [("db", "drain")]
            if self.all_terminal_pairs:
                voltages.extend([("gb", "14.1.4.2"), ("sb", "14.1.2")])
                junctions.append(("sb", "source"))
            for metric, section in voltages:
                limits[f"{self.name}_v{metric}"] = {
                    "max": vmax,
                    "description": f"{self.name} ({self.model}) |V{metric}| <= {vmax} V (DRM {section})",
                }
            for metric, terminal in junctions:
                limits[f"{self.name}_v{metric}_fwd"] = {
                    "max": rating.vdb_fwd_max_v + FORWARD_BIAS_TOLERANCE_V,
                    "description": (
                        f"{self.name} ({self.model}) {terminal}-bulk forward bias <= "
                        f"{rating.vdb_fwd_max_v} V (DRM 14.3 / 14.3.3)"
                    ),
                }
            return limits
        out: dict[str, dict] = {
            f"{self.name}_vres": {
                "max": vmax,
                "description": f"{self.name} ({self.model}) |Vres| <= {vmax} V (3.3 V area, DRM 14.1.2)",
            },
            f"{self.name}_vsub": {
                "max": vmax,
                "description": f"{self.name} ({self.model}) |Vsub| <= {vmax} V (3.3 V area, DRM 14.1.2)",
            },
        }
        if self.current_vector and self.width_um is not None:
            assert rating.current_max_ma_per_um is not None
            imax_a = rating.current_max_ma_per_um * self.width_um * 1e-3
            out[f"{self.name}_ires"] = {
                "max": imax_a,
                "description": (
                    f"{self.name} ({self.model}, W={self.width_um:g} um) |Ires| <= "
                    f"{rating.current_max_ma_per_um * self.width_um:g} mA (DRM 10.3 HRES.11)"
                ),
            }
        return out

    def as_evidence_dict(self) -> dict:
        """Compact descriptor persisted into the record for per-device rendering."""
        d: dict = {
            "name": self.name,
            "model": self.model,
            "kind": self.rating.kind,
            "role": self.role,
            "terminals": list(self.terminals),
            "voltage_max_v": self.rating.voltage_max_v,
        }
        if self.rating.vdb_fwd_max_v is not None:
            d["vdb_fwd_max_v"] = self.rating.vdb_fwd_max_v
            d["vdb_fwd_tolerance_v"] = FORWARD_BIAS_TOLERANCE_V
        if self.current_vector and self.width_um is not None and self.rating.current_max_ma_per_um is not None:
            d["width_um"] = self.width_um
            d["current_max_a"] = self.rating.current_max_ma_per_um * self.width_um * 1e-3
        return d


@dataclass(frozen=True)
class StressSpec:
    """Validated ``stress`` declaration together with the transient span,
    and the committed device-table file it was read from when ``devices``
    named one (empty for the inline form)."""

    devices: tuple[StressDevice, ...]
    tstop: float
    tmax: float
    inputs: tuple[InputFile, ...] = ()

    def measurements(self) -> dict[str, str]:
        out: dict[str, str] = {}
        for dev in self.devices:
            out.update(dev.measurements())
        return out

    def checks(self) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for dev in self.devices:
            out.update(dev.checks())
        return out

    def evidence_fields(self) -> dict[str, object]:
        models = sorted({dev.model for dev in self.devices})
        return {
            "stress_window": f"0 to {human_time(self.tstop)} (whole transient, start-up and kick included)",
            "stress_max_timestep": f"{human_time(self.tmax)} (tran tmax)",
            "stress_device_count": len(self.devices),
            "stress_ratings_source": (
                "GF180MCU Design Manual 14.1.2/14.1.4.1/14.1.4.2/14.3/10.3 (HRES.11), "
                "Electrical Parameters Spec 1.0/5.4/5.5/6.1A, LV Model Reference Guide 1.4.4/4.0 "
                f"(models: {', '.join(models)})"
            ),
            "stress_devices": [dev.as_evidence_dict() for dev in self.devices],
        }


def compact_groups(
    devices: tuple[StressDevice, ...], checks: dict[str, dict]
) -> dict[str, tuple[str, str]]:
    """``{stress measurement: (device model, metric)}`` over ``devices``: the
    map the compact evidence form reduces a point's stress block by
    (:func:`runner.compact_block`), checked against ``checks``.

    The devices are grouped by model because that is what a rating is stated
    for: the check on ``<device>_<metric>`` reads the limit of the device's
    model, so the largest value over that model's devices is the one a
    point's verdict turns on, and the model's limit less that value is the
    smallest margin of its devices. That holds only for a ``max`` check,
    which is all :meth:`StressDevice.checks` writes, and only while every
    member of a group has the *same* limit: the model's rating, except
    ``ires``, where it is the rating scaled by the device's own
    ``width_um``. A stress check of any other kind (a ``min``, a spread)
    could not be verified from the summary, so it is refused rather than
    silently reduced. A group whose members' ``max`` limits differ -- one
    resistor model at two drawn widths -- is left out of the map, so the
    compact form keeps every one of its lines per device and the verdict and
    the margins read as they do from a raw log.
    """
    limits: dict[tuple[str, str], set[float]] = {}
    names: dict[str, tuple[str, str]] = {}
    for dev in devices:
        for name in dev.measurements():
            spec = checks.get(name)
            if spec is not None and ("max" not in spec or set(spec) - {"max", "description"}):
                kinds = ", ".join(sorted(set(spec) - {"description"}))
                raise ValueError(
                    f"check on {name} is a {kinds} check: the compact evidence form keeps only "
                    "the largest value per device model and metric, which cannot verify it"
                )
            group = (dev.model, name[len(dev.name) + 1:])
            names[name] = group
            if spec is not None:
                limits.setdefault(group, set()).add(spec["max"])
    return {name: group for name, group in names.items() if len(limits.get(group, ())) <= 1}


def bench_groups(tb: Testbench) -> dict[str, tuple[str, str]]:
    """:func:`compact_groups` of a loaded bench: the devices its load
    validated (``tb.stress``) against the checks that load produced, so the
    grouping always describes the bytes the loader froze and hashed. Nothing
    is read or parsed again. ``{}`` for a bench without a stress block, whose
    compact records then keep every line."""
    return {} if tb.stress is None else compact_groups(tb.stress.devices, tb.checks)


def _has_savecurrents(options) -> bool:
    if not isinstance(options, (list, tuple)):
        return False
    return any(
        isinstance(opt, str) and "savecurrents" in opt.lower().split()
        for opt in options
    )


def parse_stress(manifest: dict, path: Path) -> StressSpec:
    """Validate the manifest's ``stress`` block against its ``analyses`` and ``options``.

    ``devices`` is the inline array or names a committed JSON file holding it
    (:func:`_read_device_table`); either way every entry is validated the
    same, and an entry's error names the file it is in."""
    raw = manifest.get(MANIFEST_KEY)
    if not isinstance(raw, dict):
        raise StressManifestError(
            f"{path}: '{MANIFEST_KEY}' must be a JSON object, got {type(raw).__name__}"
        )
    unknown = sorted(set(raw) - {"devices", "mos_coverage"})
    if unknown:
        raise StressManifestError(
            f"{path}: unknown key(s) in '{MANIFEST_KEY}': {', '.join(unknown)}; known: devices, mos_coverage"
        )
    # Manifests archived before full body coverage must still replay the
    # measurements their records actually contain.
    if "mos_coverage" in raw and raw["mos_coverage"] != "all_terminal_pairs":
        raise StressManifestError(f"{path}: stress.mos_coverage must be 'all_terminal_pairs'")
    full_coverage = "mos_coverage" in raw
    raw_devices = raw.get("devices")
    inputs: tuple[InputFile, ...] = ()
    if isinstance(raw_devices, str):
        source, raw_devices = _read_device_table(raw_devices, path)
        inputs = (source,)
    elif not isinstance(raw_devices, list) or not raw_devices:
        raise StressManifestError(
            f"{path}: '{MANIFEST_KEY}.devices' must be a non-empty JSON array, or name a JSON "
            f"file holding one by its repository path, got {type(raw_devices).__name__}"
        )
    # An entry's error names the file the entry is in: the table file for the
    # file form, the manifest for the inline one.
    origin = inputs[0].path if inputs else path

    has_sc = _has_savecurrents(manifest.get("options") or ())
    devices: list[StressDevice] = []
    seen_names: set[str] = set()
    allowed_dev_keys = {"name", "model", "role", "terminals", "width_um", "current_vector"}
    for idx, entry in enumerate(raw_devices):
        where = f"'{MANIFEST_KEY}.devices[{idx}]'"
        if not isinstance(entry, dict):
            raise StressManifestError(f"{origin}: {where} must be a JSON object")
        bad_keys = sorted(set(entry) - allowed_dev_keys)
        if bad_keys:
            raise StressManifestError(
                f"{origin}: {where} has unknown key(s): {', '.join(bad_keys)}"
            )
        name = entry.get("name")
        if not isinstance(name, str) or not _OUTPUT_RE.match(name):
            raise StressManifestError(
                f"{origin}: {where}.name must be lower-case alphanumeric or underscore "
                f"starting with a letter, got {name!r}"
            )
        if name in seen_names:
            raise StressManifestError(
                f"{origin}: '{MANIFEST_KEY}.devices' names device {name!r} twice (duplicate)"
            )
        seen_names.add(name)

        model = entry.get("model")
        if not isinstance(model, str) or model not in PDK_RATINGS:
            raise StressManifestError(
                f"{origin}: {where}.model must be one of {', '.join(sorted(PDK_RATINGS))}, "
                f"got {model!r}"
            )
        rating = PDK_RATINGS[model]

        role = entry.get("role")
        if not isinstance(role, str) or not role.strip():
            raise StressManifestError(f"{origin}: {where}.role must be a non-blank string")

        expected_n = 4 if rating.kind in ("nmos", "pmos") else 3
        terminals = entry.get("terminals")
        if (
            not isinstance(terminals, list)
            or len(terminals) != expected_n
            or not all(isinstance(t, str) and _NODE_RE.match(t) for t in terminals)
        ):
            raise StressManifestError(
                f"{origin}: {where}.terminals for {model} must be {expected_n} ngspice node names "
                f"({'[d, g, s, b]' if expected_n == 4 else '[n1, n2, sub]'}), got {terminals!r}"
            )

        width_um = entry.get("width_um")
        if width_um is not None:
            if isinstance(width_um, bool) or not isinstance(width_um, (int, float)) or not math.isfinite(width_um) or width_um <= 0:
                raise StressManifestError(
                    f"{origin}: {where}.width_um must be a finite positive number, got {width_um!r}"
                )
            width_um = float(width_um)

        current_vector = entry.get("current_vector", "")
        if current_vector != "":
            if not isinstance(current_vector, str) or not current_vector.strip():
                raise StressManifestError(
                    f"{origin}: {where}.current_vector must be a non-blank string, got {current_vector!r}"
                )
            if rating.kind != "resistor":
                raise StressManifestError(
                    f"{origin}: {where}.current_vector is only supported on resistor models"
                )
            if width_um is None:
                raise StressManifestError(
                    f"{origin}: {where} declares 'current_vector' without 'width_um' "
                    "(needed to compute the HRES.11 current limit)"
                )
            if not has_sc:
                raise StressManifestError(
                    f"{origin}: {where} declares 'current_vector' but 'options' does not "
                    "include 'savecurrents'"
                )

        devices.append(
            StressDevice(
                name=name,
                model=model,
                role=role.strip(),
                terminals=tuple(terminals),
                width_um=width_um,
                current_vector=current_vector.strip(),
                all_terminal_pairs=full_coverage,
            )
        )

    tran_lines = _tran_lines(manifest.get("analyses") or ())
    if len(tran_lines) != 1:
        raise StressManifestError(
            f"{path}: a device-stress bench needs exactly one four-operand 'tran' line "
            f"in 'analyses', found {len(tran_lines)}"
        )
    try:
        tran = parse_tran(tran_lines[0][1], path)
    except ValueError as exc:
        raise StressManifestError(str(exc)) from exc
    if tran.tstart != 0.0:
        raise StressManifestError(
            f"{path}: a device-stress bench must monitor from tstart = 0 so start-up "
            f"and the kick pulse are included; got tstart = {tran.tstart:g} s"
        )
    return StressSpec(tuple(devices), tran.tstop, tran.tmax, inputs)


def _read_device_table(entry: str, path: Path) -> tuple[InputFile, list]:
    """The JSON file ``stress.devices`` names, read once.

    Resolved by the ``dut`` key's rules and decoded strictly (a repeated key
    or a non-finite constant is refused as the manifest's would be), it must
    hold the non-empty array the inline form is; its entries are validated
    by :func:`parse_stress` exactly as inline ones. Returns the file with the
    bytes parsed, for the loader to freeze and hash, and the array.
    """
    where = f"'{MANIFEST_KEY}.devices'"
    resolved = resolve_repo_file(entry, where, path, StressManifestError)
    source = InputFile(resolved, resolved.read_bytes())
    try:
        table = load_strict(source.data.decode("utf-8"))
    except ValueError as exc:
        raise StressManifestError(
            f"{path}: {where} names a file that is not valid JSON, {entry!r}: {exc}"
        ) from exc
    if not isinstance(table, list) or not table:
        raise StressManifestError(
            f"{path}: {where} must name a JSON file holding a non-empty array, got "
            f"{type(table).__name__} in {entry!r}"
        )
    return source, table


def derive(manifest: dict, path: Path) -> StressSpec | None:
    """The core's ``derive`` hook for a device-stress bench: add whole-transient
    per-device measurements, PDK rating checks, and evidence fields.

    Returns the validated declaration, whose ``inputs`` is the committed
    device-table file it read, when ``stress.devices`` named one, for the
    loader to freeze and hash; ``None`` for a bench without the key."""
    if MANIFEST_KEY not in manifest:
        return None
    spec = parse_stress(manifest, path)
    entries_clash = (
        "redefines generated stress entr(y/ies) {clash}; they are derived from the 'stress' "
        "block and PDK ratings"
    )
    merge_generated(manifest, "measure", spec.measurements(), path, StressManifestError, entries_clash)
    merge_generated(manifest, "checks", spec.checks(), path, StressManifestError, entries_clash)
    merge_generated(
        manifest,
        "evidence",
        spec.evidence_fields(),
        path,
        StressManifestError,
        "restates generated stress field(s) {clash}",
    )
    return spec
