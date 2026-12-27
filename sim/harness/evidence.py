"""The base evidence-record extension slot, and where block-specific
evidence-schema fields attach.

GENERIC CORE: :data:`RECORD_KINDS` (a run is either a ``corner-matrix`` PVT
sweep checked against a pass/fail spec, or a ``characterization`` record
that states a measured value plus how it was obtained), and
:class:`BaseExtensions` -- an open, append-only-safe bag for whatever
record-level fields a block's own evidence convention needs beyond the base
fields already on ``testbench.Testbench`` (claim, netlist_provenance,
measure, checks, ...) and ``report.build_record``'s own fields (grid,
summary, sensitivity, environment). ``extra`` and ``notes`` round-trip
through a ``tb.json`` manifest's ``evidence`` block untouched, and render as
plain bullet lines in the Markdown record -- so a fresh block gets a working
evidence path with zero schema fields of its own before it has decided what
those fields are.

EXTENSION POINT -- once a block has ratified its own evidence convention
(the kind of methodology fields a spec doc names, e.g. "every FFT-derived
claim must state N samples, coherent bin, and window"), it should stop
routing that data through ``extra`` and instead subclass or replace
:class:`BaseExtensions` with a dataclass carrying named, *validated* fields
-- an unvalidated free-text field is exactly the footgun a ratified
convention exists to close. See
``gf180-sar-adc/sim/harness/evidence.py`` for a worked example: five
named extension groups (dynamic-test/FFT metadata, linearity methodology,
Monte Carlo convention, noise methodology, characterization provenance),
each with its own required-field and allowed-value validation, is what a
block's evidence.py grows into once its convention is ratified.

THIS BLOCK (issue #3): :class:`OscillatorExtensions` is that subclass. Its
convention comes from CLAUDE.md -- "Frequency is measured from averaged
zero-crossing periods after start-up, and each record states the measurement
window and the time-step limit" -- so an oscillator record carries the
window, the cycle count, the deck's maximum time step and the differential
outputs measured as four named fields, all-or-nothing.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

#: A run is either checked against a pass/fail spec (the common case) or
#: states a measured value plus its provenance ("characterization" --
#: sim/harness/report.py's Markdown record renders the two differently).
RECORD_KINDS: tuple[str, ...] = ("corner-matrix", "characterization")


class EvidenceFormatError(ValueError):
    """A record would not conform to the (block-ratified) evidence schema."""


@dataclass
class BaseExtensions:
    """Generic-core evidence extension fields for one record.

    Everything beyond ``record_kind`` is deliberately unstructured: ``extra``
    is a flat string-keyed bag for whatever a block wants to record before it
    has ratified a schema for it, and ``notes`` is free-text. Neither is
    validated beyond the checks below -- once a block's evidence convention
    is ratified, replace this class (see the module docstring) rather than
    growing ``extra`` into an ad hoc schema no validator enforces.
    """

    record_kind: str = "corner-matrix"
    #: Required on a "characterization" record: how the measured value was
    #: obtained (e.g. "simulated", "foundry-documentation"). Left as free
    #: text here; a block's ratified convention should constrain this to a
    #: named tag set the way gf180-sar-adc's DATA_PROVENANCE_TAGS does.
    data_provenance: str = ""
    extra: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    @property
    def is_characterization(self) -> bool:
        return self.record_kind == "characterization"

    def validate(self) -> None:
        """Raise :class:`EvidenceFormatError` if the record would not conform."""
        problems: list[str] = []
        if self.record_kind not in RECORD_KINDS:
            problems.append(
                f"record kind {self.record_kind!r} is not one of {', '.join(RECORD_KINDS)}"
            )
        if self.is_characterization and not self.data_provenance:
            problems.append(
                "a characterization record must state data_provenance "
                "(sim/harness/evidence.py: how the measured value was obtained)"
            )
        if problems:
            raise EvidenceFormatError(
                "record would not conform to the evidence schema:\n  - " + "\n  - ".join(problems)
            )

    def as_dict(self) -> dict:
        return asdict(self)

    def render_lines(self) -> list[str]:
        """Extension fields, as Markdown record bullets.

        Ordered to sit between the base fields (claim, statistical
        convention) and the result. A block replacing this class controls
        this ordering itself; see the module docstring.
        """
        lines: list[str] = []
        if self.data_provenance:
            lines.append(f"- **Data provenance**: {self.data_provenance}")
        for key, value in self.extra.items():
            lines.append(f"- **{key}**: {value}")
        for note in self.notes:
            lines.append(f"- **Note**: {note}")
        return lines


#: Manifest (``tb.json``) key -> :class:`BaseExtensions` attribute.
MANIFEST_KEYS: dict[str, str] = {
    "record_kind": "record_kind",
    "data_provenance": "data_provenance",
    "extra": "extra",
    "notes": "notes",
}

#: Manifest (``tb.json``) ``evidence`` keys -> :class:`OscillatorExtensions`
#: attributes. Filled in by ``oscillator.derive`` from the manifest's
#: ``oscillator`` block, so a record states its measurement window and
#: time-step limit from the same declaration the deck was composed from.
OSCILLATOR_MANIFEST_KEYS: dict[str, str] = {
    "averaged_cycles": "averaged_cycles",
    "measurement_window": "measurement_window",
    "max_timestep": "max_timestep",
    "differential_outputs": "differential_outputs",
}

#: Manifest (``tb.json``) ``evidence`` keys -> :class:`OscillatorExtensions`
#: stress attributes. Filled in by ``stress.derive`` from the manifest's
#: ``stress`` block; all-or-nothing when present. ``stress_record`` is an
#: optional citation on frequency benches naming a passing stress record at
#: the same operating point (DR-008, issue #9).
STRESS_MANIFEST_KEYS: dict[str, str] = {
    "stress_window": "stress_window",
    "stress_max_timestep": "stress_max_timestep",
    "stress_device_count": "stress_device_count",
    "stress_ratings_source": "stress_ratings_source",
    "stress_devices": "stress_devices",
}
STRESS_CITATION_KEY = "stress_record"

#: Manifest (``tb.json``) ``evidence`` keys that state how a start-up bench
#: judges its output, each filled in by a derive hook from the declaration
#: the deck was composed from: ``oscillator.derive`` (issue #10) writes
#: ``sustained_criterion`` when the ``oscillator`` block declares
#: ``sustained``, and ``startup.derive`` writes ``t90_definition``. Each is
#: optional and independent, but never blank.
SUSTAINED_CRITERION_KEY = "sustained_criterion"
T90_DEFINITION_KEY = "t90_definition"
#: ``phase.derive`` (issue #63): how the edge times and phase figures are defined.
PHASE_DEFINITION_KEY = "phase_definition"


@dataclass
class OscillatorExtensions(BaseExtensions):
    """This block's evidence extension: an oscillator record says how it was
    measured, and a device-stress record states its transient span, time-step
    limit, monitored device set and PDK rating sources.

    CLAUDE.md: "Frequency is measured from averaged zero-crossing periods
    after start-up, and each record states the measurement window and the
    time-step limit." Those are named, validated fields here rather than
    free text in ``extra``, because a record that merely *mentions* a window
    cannot be checked for one. The four oscillator fields are all-or-nothing:
    a manifest with any of them must carry all four, well-formed. The five
    stress fields follow the same all-or-nothing rule.

    ``averaged_cycles`` is the configured number of rising zero-crossing
    periods to average (an upper limit in late-cycle mode);
    ``measurement_window`` is the stated window containing the periods
    and amplitude measurements;
    ``max_timestep`` the deck's explicit ``.tran`` maximum time step; and
    ``differential_outputs`` the ``name: v(p) - v(n)`` pairs measured.
    """

    averaged_cycles: int = 0
    measurement_window: str = ""
    max_timestep: str = ""
    differential_outputs: str = ""
    stress_window: str = ""
    stress_max_timestep: str = ""
    stress_device_count: int = 0
    stress_ratings_source: str = ""
    stress_devices: list[dict] = field(default_factory=list)
    stress_record: str = ""
    #: Optional and independent (issue #10): ``None`` when the bench declares
    #: neither a ``sustained`` oscillator block nor a ``startup`` block.
    sustained_criterion: str | None = None
    t90_definition: str | None = None
    phase_definition: str | None = None

    def has_oscillator(self) -> bool:
        """Does the record carry the oscillator measurement fields?"""
        return any(
            getattr(self, attr) for attr in OSCILLATOR_MANIFEST_KEYS.values()
        )

    def has_stress(self) -> bool:
        """Does the record carry the device-stress measurement fields?"""
        return any(
            getattr(self, attr) for attr in STRESS_MANIFEST_KEYS.values()
        )

    def validate(self) -> None:
        super().validate()
        present = [
            key for key, attr in OSCILLATOR_MANIFEST_KEYS.items() if getattr(self, attr)
        ]
        problems: list[str] = []
        if present and len(present) != len(OSCILLATOR_MANIFEST_KEYS):
            missing = sorted(set(OSCILLATOR_MANIFEST_KEYS) - set(present))
            problems.append(
                "an oscillator record must state the whole measurement: missing "
                f"{', '.join(missing)} (given: {', '.join(sorted(present))})"
            )
        if present:
            if self.averaged_cycles < 1:
                problems.append(
                    f"'averaged_cycles' must be at least 1, got {self.averaged_cycles!r}"
                )
            for key in ("measurement_window", "max_timestep", "differential_outputs"):
                if not str(getattr(self, OSCILLATOR_MANIFEST_KEYS[key])).strip():
                    problems.append(f"'{key}' must not be blank on an oscillator record")

        stress_present = [
            key for key, attr in STRESS_MANIFEST_KEYS.items() if getattr(self, attr)
        ]
        if stress_present and len(stress_present) != len(STRESS_MANIFEST_KEYS):
            missing = sorted(set(STRESS_MANIFEST_KEYS) - set(stress_present))
            problems.append(
                "a device-stress record must state the whole stress check: missing "
                f"{', '.join(missing)} (given: {', '.join(sorted(stress_present))})"
            )
        if stress_present:
            if self.stress_device_count < 1:
                problems.append(
                    f"'stress_device_count' must be at least 1, got {self.stress_device_count!r}"
                )
            if len(self.stress_devices) != self.stress_device_count:
                problems.append(
                    f"'stress_device_count' ({self.stress_device_count}) does not match "
                    f"len(stress_devices) ({len(self.stress_devices)})"
                )
            for key in ("stress_window", "stress_max_timestep", "stress_ratings_source"):
                if not str(getattr(self, STRESS_MANIFEST_KEYS[key])).strip():
                    problems.append(f"'{key}' must not be blank on a device-stress record")
        for key in (SUSTAINED_CRITERION_KEY, T90_DEFINITION_KEY, PHASE_DEFINITION_KEY):
            value = getattr(self, key)
            if value is not None and not value.strip():
                problems.append(f"'{key}' must not be blank when given")
        if problems:
            raise EvidenceFormatError(
                "record would not conform to the evidence schema:\n  - " + "\n  - ".join(problems)
            )

    def render_lines(self) -> list[str]:
        lines = super().render_lines()
        if self.has_oscillator():
            lines += [
                f"- **Measurement window**: {self.measurement_window}",
                f"- **Averaged cycles**: {self.averaged_cycles} rising zero-crossing periods "
                "per differential output (configured count)",
                f"- **Maximum time step**: {self.max_timestep}",
                f"- **Differential outputs**: {self.differential_outputs}",
            ]
        if self.has_stress():
            lines += [
                f"- **Stress monitoring span**: {self.stress_window}",
                f"- **Stress maximum time step**: {self.stress_max_timestep}",
                f"- **Monitored devices**: {self.stress_device_count}",
                f"- **PDK ratings source**: {self.stress_ratings_source}",
            ]
        if self.stress_record.strip():
            lines.append(f"- **Stress record**: `{self.stress_record.strip()}`")
        if self.sustained_criterion:
            lines.append(f"- **Sustained-oscillation criterion**: {self.sustained_criterion}")
        if self.t90_definition:
            lines.append(f"- **Start-up time**: {self.t90_definition}")
        if self.phase_definition:
            lines.append(f"- **Phase definition**: {self.phase_definition}")
        return lines


def from_manifest(block: dict) -> OscillatorExtensions:
    """Build the evidence extension from a ``tb.json`` ``evidence`` block.

    The base keys, oscillator keys, stress keys and ``stress_record`` citation
    are accepted; anything else is refused. An omitted block is the caller's
    ``{}``; an explicit non-object (including null) is rejected.
    """
    if not isinstance(block, dict):
        raise EvidenceFormatError(
            f"the manifest's 'evidence' block must be an object, got {type(block).__name__}"
        )
    block = dict(block)
    known = {
        **MANIFEST_KEYS,
        **OSCILLATOR_MANIFEST_KEYS,
        **STRESS_MANIFEST_KEYS,
        STRESS_CITATION_KEY: STRESS_CITATION_KEY,
        SUSTAINED_CRITERION_KEY: SUSTAINED_CRITERION_KEY,
        T90_DEFINITION_KEY: T90_DEFINITION_KEY,
        PHASE_DEFINITION_KEY: PHASE_DEFINITION_KEY,
    }
    unknown = sorted(set(block) - set(known))
    if unknown:
        raise EvidenceFormatError(
            f"unknown key(s) in the manifest's 'evidence' block: {', '.join(unknown)}; "
            f"known: {', '.join(sorted(known))}"
        )
    kwargs = {known[key]: value for key, value in block.items()}
    if "notes" in kwargs and isinstance(kwargs["notes"], str):
        kwargs["notes"] = [kwargs["notes"]]
    _check_types(kwargs)
    return OscillatorExtensions(**kwargs)


def _check_types(kwargs: dict) -> None:
    """Reject wrongly-typed evidence values at manifest load."""
    where = "the manifest's 'evidence' block"
    for key in ("record_kind", "data_provenance", "stress_record"):
        if key in kwargs and not isinstance(kwargs[key], str):
            raise EvidenceFormatError(
                f"{where}: '{key}' must be a string, got {type(kwargs[key]).__name__}"
            )
    for key in (SUSTAINED_CRITERION_KEY, T90_DEFINITION_KEY, PHASE_DEFINITION_KEY):
        if key in kwargs and kwargs[key] is not None and not isinstance(kwargs[key], str):
            raise EvidenceFormatError(
                f"{where}: '{key}' must be a string, got {type(kwargs[key]).__name__}"
            )
    if kwargs.get("record_kind") == "characterization" and "data_provenance" in kwargs:
        if not kwargs["data_provenance"].strip():
            raise EvidenceFormatError(
                f"{where}: 'data_provenance' must not be blank for a characterization record"
            )
    if "extra" in kwargs:
        extra = kwargs["extra"]
        if not isinstance(extra, dict):
            raise EvidenceFormatError(
                f"{where}: 'extra' must be an object of string values, got {type(extra).__name__}"
            )
        for k, v in extra.items():
            if not isinstance(v, str):
                raise EvidenceFormatError(
                    f"{where}: 'extra' value for key {k!r} must be a string, "
                    f"got {type(v).__name__}"
                )
    if "notes" in kwargs:
        notes = kwargs["notes"]
        if not isinstance(notes, list):
            raise EvidenceFormatError(
                f"{where}: 'notes' must be a string or an array of strings, "
                f"got {type(notes).__name__}"
            )
        for i, n in enumerate(notes):
            if not isinstance(n, str):
                raise EvidenceFormatError(
                    f"{where}: 'notes[{i}]' must be a string, got {type(n).__name__}"
                )
    for key in ("averaged_cycles", "stress_device_count"):
        if key in kwargs:
            val = kwargs[key]
            if isinstance(val, bool) or not isinstance(val, int):
                raise EvidenceFormatError(
                    f"{where}: '{key}' must be an integer, got "
                    f"{type(val).__name__} {val!r}"
                )
    for key in (
        "measurement_window",
        "max_timestep",
        "differential_outputs",
        "stress_window",
        "stress_max_timestep",
        "stress_ratings_source",
    ):
        if key in kwargs and not isinstance(kwargs[key], str):
            raise EvidenceFormatError(
                f"{where}: '{key}' must be a string, got {type(kwargs[key]).__name__}"
            )
    if "stress_devices" in kwargs:
        devs = kwargs["stress_devices"]
        if not isinstance(devs, list) or not all(isinstance(d, dict) for d in devs):
            raise EvidenceFormatError(
                f"{where}: 'stress_devices' must be an array of device objects"
            )
