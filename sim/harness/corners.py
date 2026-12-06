"""Process / voltage / temperature corner definitions and PVT grid mechanics.

GENERIC CORE:

- The classic five-corner MOS process sweep (``tt``, ``ff``, ``ss``, ``fs``,
  ``sf``) most open PDKs ship a ``.lib`` section for, registered below as the
  default ``CORNER_SETS["mos"]``. ``CORNER_SETS["tt"]`` is the reduced,
  single-corner smoke-test set (not a valid evidence matrix on its own).
- :class:`Corner`, :class:`PvtPoint`, :func:`build_grid`, :func:`supply_points`,
  :func:`resolve_corners` -- the PVT-grid arithmetic itself (a corner ×
  temperature × supply full factorial, in a stable order).
- :func:`select_corner_names` -- which selection a run uses: an explicit
  ``--corners`` override, else the testbench manifest's ``corners``, else
  :data:`DEFAULT_CORNER_SET`. Empty or unknown selections are a
  :class:`CornerSelectionError`, never a silent fallback.
- :func:`sabotage` -- the harness's negative control: forces every corner's
  sections to typical so a corner-runner self-test can prove that switching
  corners actually changes what gets simulated, rather than silently
  simulating typical everywhere no matter what was asked for.
- :class:`SweepAxis` / :class:`SweepValue` and :func:`expand_sweep` -- a
  bench's *design-parameter* sweep (a tail current, a digital code, an
  offset), crossed with the PVT grid: issue #5. A PVT point says what the
  environment is; a swept level says what the circuit is set to. Each
  (PVT point x combination of swept levels) is one :class:`PvtPoint` and so
  one ngspice run, and the run's ``.param`` lines for the swept names are
  composed by the harness ahead of the DUT and the fragment
  (:func:`runner.compose_deck`). A level's ``label`` joins the artifact id
  (``tt_25c_3.30v_tail_current-64u``) so two levels of one PVT point never
  share a deck or a log.

gf180mcu SECTION NAMES (this repo's PDK-specific edit, issue #3). The gf180mcu
ngspice library ``sm141064.ngspice`` has no single global corner switch: each
device family carries its own ``.lib`` sections, and this block sweeps two:

    MOS       typical | ff | ss | fs | sf
    resistor  res_typical | res_ff | res_ss

Two things here differ from a naive reading and are pinned by
:func:`library_sections` before any point runs:

- The typical MOS section is spelled ``typical``, not ``tt``. The corner is
  still *named* ``tt`` so the classic five keep their names and artifact ids
  (``ss_-40c_2.97v``).
- For a resistor the library's "fast" corner (``res_ff``) is the LOW sheet
  resistance (``rsh_ppolyf_u_1k = 1000-200``) and "slow" (``res_ss``) is the
  HIGH one. The corners are therefore named for the resistance, not the
  library: ``res_min`` selects ``res_ff`` and ``res_max`` selects ``res_ss``.

A named corner is a bundle of sections, one per :data:`FAMILIES` entry. The
load resistors set this oscillator's frequency, so the resistor corner is a
first-class axis here rather than a passive held at typical: the corner set
``mos_x_res`` is the full 5 x 3 cross of MOS corner x resistor corner, and
:func:`report.matrix_conformance` requires every one of those 15 bundles
(:data:`FULL_MATRIX_BUNDLES`) at every temperature and supply for a recorded
run to count as the full matrix. The five MOS corners on their own -- the
generic core's "full" matrix -- leave the resistors at typical and are a
*subset* here, so recording one needs a ``--subset-reason``.

EXTENSION POINT -- corner sections don't generalize across PDKs (a PDK's
``.lib`` section names for "fast", "slow", or a device family other than MOS
are PDK-specific), and *which* additional corners matter is block-specific
(a SAR ADC cares about CDAC capacitor corners; a bandgap cares about
resistor and BJT corners; plenty of blocks need only the five MOS corners
as-is). Two ways to extend:

1. Edit the ``sections`` tuple on the built-in :data:`CORNERS` entries if
   this PDK's model library uses different section names than the
   ``tt``/``ff``/``ss``/``fs``/``sf`` default (most open PDKs use exactly
   these names; if not, this is the one edit new to this PDK).
2. Call :func:`register_corner` (and optionally :func:`register_corner_set`)
   to add block-specific corners on top -- see
   ``gf180-sar-adc/sim/harness/corners.py`` for a worked example that adds
   MiM/MOS-cap-dominated corners for a CDAC-heavy block.
"""

from __future__ import annotations

import itertools
import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

# Default PVT axes. A block's own CLAUDE.md / spec should state its PVT
# requirement explicitly; these are reasonable open-PDK defaults to start
# from, not a substitute for that statement.
#
# This block's temperatures are -40, 25 and 125 C (issue #3; CLAUDE.md gives
# the -40 to 125 C range and the upstream reference point is at 25 C), not
# the generic 27 C. report.matrix_conformance reads this tuple, so a recorded
# run is "full" only when it covers these three.
DEFAULT_TEMPERATURES_C: tuple[float, ...] = (-40.0, 25.0, 125.0)
DEFAULT_SUPPLY_TOLERANCE: float = 0.10  # +/-10 %
DEFAULT_NOMINAL_SUPPLY_V: float = 3.3   # 3.3 V devices, 3.3 V nominal supply

#: Device families in the order their ``.lib`` sections are included in the
#: generated deck (see runner.compose_deck). The generic core sweeps only
#: "mos" by default; this block adds the resistor family because its load
#: resistors set the oscillation frequency.
FAMILIES: tuple[str, ...] = ("mos", "resistor")

#: The five MOS skews, in the classic corner order: (corner suffix, section).
MOS_SKEWS: tuple[tuple[str, str], ...] = (
    ("tt", "typical"),
    ("ff", "ff"),
    ("ss", "ss"),
    ("fs", "fs"),
    ("sf", "sf"),
)

#: The three resistor corners, lowest resistance first: (suffix, section).
#: ``min``/``max`` name the resistance -- see the module docstring for why
#: that is the opposite of the library's own ``ff``/``ss`` spelling.
RESISTOR_SKEWS: tuple[tuple[str, str], ...] = (
    ("typ", "res_typical"),
    ("min", "res_ff"),
    ("max", "res_ss"),
)


@dataclass(frozen=True)
class Corner:
    """A named process corner: an ordered list of model ``.lib`` sections,
    one per entry in :data:`FAMILIES`."""

    name: str
    sections: tuple[str, ...]
    description: str = ""

    def section(self, family: str) -> str:
        """The ``.lib`` section this corner selects for ``family``
        (one of :data:`FAMILIES`)."""
        return self.sections[FAMILIES.index(family)]


def _bundle(mos: str, resistor: str) -> tuple[str, ...]:
    return (mos, resistor)


def _description(mos: str, resistor: str) -> str:
    mos_text = {
        "typical": "typical NMOS / typical PMOS",
        "ff": "fast NMOS / fast PMOS",
        "ss": "slow NMOS / slow PMOS",
        "fs": "fast NMOS / slow PMOS",
        "sf": "slow NMOS / fast PMOS",
    }[mos]
    res_text = {
        "res_typical": "typical",
        "res_ff": "low (res_ff)",
        "res_ss": "high (res_ss)",
    }[resistor]
    return f"{mos_text}, resistors {res_text}"


#: The classic five MOS corners: MOS skewed, resistors at ``res_typical``.
#: Their names and artifact ids are the generic core's (``ss_-40c_2.97v``).
_MOS_ONLY: dict[str, Corner] = {
    suffix: Corner(suffix, _bundle(section, "res_typical"), _description(section, "res_typical"))
    for suffix, section in MOS_SKEWS
}

#: The resistor corners at typical MOS, named for the resistance. The typical
#: resistor corner is ``tt`` itself -- the same bundle under one name -- so
#: only the two skews are registered here.
_RES_ONLY: dict[str, Corner] = {
    f"res_{suffix}": Corner(
        f"res_{suffix}", _bundle("typical", section), _description("typical", section)
    )
    for suffix, section in RESISTOR_SKEWS
    if suffix != "typ"
}

#: The off-diagonal MOS x resistor combinations: ``<mos>_res_<min|max>``.
_CROSS: dict[str, Corner] = {
    f"{mos_suffix}_res_{res_suffix}": Corner(
        f"{mos_suffix}_res_{res_suffix}",
        _bundle(mos_section, res_section),
        _description(mos_section, res_section),
    )
    for mos_suffix, mos_section in MOS_SKEWS
    if mos_suffix != "tt"
    for res_suffix, res_section in RESISTOR_SKEWS
    if res_suffix != "typ"
}

CORNERS: dict[str, Corner] = {**_MOS_ONLY, **_RES_ONLY, **_CROSS}


def _corner_name(mos_section: str, resistor_section: str) -> str:
    """The one registered name for a (MOS section, resistor section) pair."""
    bundle = _bundle(mos_section, resistor_section)
    for corner in CORNERS.values():
        if corner.sections == bundle:
            return corner.name
    raise KeyError(  # pragma: no cover - the tables above are exhaustive
        f"no corner selects MOS {mos_section!r} with resistor {resistor_section!r}"
    )


#: Every MOS x resistor combination of the library's sections, MOS-major:
#: 5 x 3 = 15 distinct corner names, each a distinct section bundle (the
#: typical-resistor row is the five MOS names, the typical-MOS column is
#: ``tt`` + the two resistor names).
MOS_X_RES: tuple[str, ...] = tuple(
    _corner_name(mos_section, res_section)
    for _, mos_section in MOS_SKEWS
    for _, res_section in RESISTOR_SKEWS
)

#: The process bundles a full corner matrix of this block must contain, each
#: at every temperature and supply: every MOS section with every resistor
#: section. ``report.matrix_conformance`` reads this set.
FULL_MATRIX_BUNDLES: frozenset[tuple[str, ...]] = frozenset(
    _bundle(mos_section, res_section)
    for _, mos_section in MOS_SKEWS
    for _, res_section in RESISTOR_SKEWS
)

CORNER_SETS: dict[str, tuple[str, ...]] = {
    # Minimum bar for a quick smoke run. Not a valid evidence matrix on its own.
    "tt": ("tt",),
    # The five classic MOS corners, resistors typical -- the default.
    "mos": ("tt", "ff", "ss", "fs", "sf"),
    # Resistors skewed at typical MOS: isolates the resistor axis (the
    # negative control for resistor-corner switching; see cli.selftest).
    "res": ("tt", "res_min", "res_max"),
    # The full 5 x 3 cross of MOS corner x resistor corner.
    "mos_x_res": MOS_X_RES,
}
DEFAULT_CORNER_SET = "mos"


#: One ``.lib <section>`` entry of an ngspice library file (``.lib typical``,
#: ``.lib res_ss``), as opposed to a nested include (``.lib 'file' sec``).
_LIB_SECTION_RE = re.compile(r"^\.lib\s+([A-Za-z_][\w.]*)\s*$", re.IGNORECASE | re.MULTILINE)


def library_sections(model_lib: Path | str) -> set[str]:
    """Every top-level ``.lib`` section name the library file defines.

    Reads only the section *headers*; the bodies are never parsed. Used to
    check a corner's sections against the pinned PDK before anything runs.
    """
    return set(_LIB_SECTION_RE.findall(Path(model_lib).read_text(errors="replace")))


def missing_sections(corners: list[Corner], model_lib: Path | str) -> dict[str, list[str]]:
    """``{corner name: [sections the library does not define]}`` for every
    corner naming a section absent from ``model_lib`` (empty when all hold).
    """
    available = library_sections(model_lib)
    bad: dict[str, list[str]] = {}
    for corner in corners:
        absent = [section for section in corner.sections if section not in available]
        if absent:
            bad[corner.name] = absent
    return bad


def register_corner(
    name: str, sections: tuple[str, ...], description: str = "", *, sets: tuple[str, ...] = ()
) -> None:
    """Extension point: add a block-specific corner (and optionally the
    corner set(s) it belongs to) on top of the generic core.

    ``sections`` must have one entry per :data:`FAMILIES` in order -- add to
    ``FAMILIES`` first if this corner needs a device family the core does not
    already sweep (e.g. a capacitor or resistor family).
    """
    if len(sections) != len(FAMILIES):
        raise ValueError(
            f"corner {name!r}: {len(sections)} section(s) given, "
            f"expected one per family {FAMILIES!r}"
        )
    CORNERS[name] = Corner(name=name, sections=sections, description=description)
    for set_name in sets:
        CORNER_SETS[set_name] = CORNER_SETS.get(set_name, ()) + (name,)


def register_corner_set(name: str, corner_names: tuple[str, ...]) -> None:
    """Extension point: name a group of (already-registered) corners."""
    unknown = [c for c in corner_names if c not in CORNERS]
    if unknown:
        raise KeyError(f"corner set {name!r} references unknown corner(s): {unknown}")
    CORNER_SETS[name] = tuple(corner_names)


class CornerSelectionError(KeyError, ValueError):
    """A corner selection that cannot be resolved: empty, blank, or naming a
    corner / corner set that is not registered.

    Subclasses ``KeyError`` (what :func:`resolve_corners` raised for unknown
    names before) and ``ValueError`` (what manifest validation raises), so
    existing ``except`` clauses keep working. ``str()`` is the plain message,
    not ``KeyError``'s quoted repr, so a CLI can print it as-is.
    """

    def __str__(self) -> str:
        return str(self.args[0]) if self.args else ""


def parse_corner_list(text: str) -> list[str]:
    """Split a comma-separated ``--corners`` value into names.

    Surrounding whitespace is ignored; an empty value or an empty element
    (``""``, ``"mos,"``, ``" , "``) is a :class:`CornerSelectionError` rather
    than silently meaning "the default".
    """
    names = [part.strip() for part in text.split(",")]
    if not any(names):
        raise CornerSelectionError("empty corner selection; name at least one corner or corner set")
    if not all(names):
        raise CornerSelectionError(f"corner selection {text!r} contains an empty name")
    return names


def select_corner_names(
    cli_names: list[str] | tuple[str, ...] | None,
    manifest_names: list[str] | tuple[str, ...] | None,
) -> list[str]:
    """Which corner / corner-set names a run should use.

    Precedence: an explicit CLI selection (``cli_names`` not ``None``) wins;
    otherwise the testbench manifest's ``corners`` selection; otherwise the
    generic :data:`DEFAULT_CORNER_SET`. A selection that is present but
    empty is an error, never a fallback to the next source.
    """
    for source, names in (("--corners", cli_names), ("manifest 'corners'", manifest_names)):
        if names is None:
            continue
        names = list(names)
        if not names:
            raise CornerSelectionError(f"{source}: empty corner selection")
        return names
    return [DEFAULT_CORNER_SET]


def resolve_corners(names: list[str] | tuple[str, ...] | None) -> list[Corner]:
    """Turn a list of corner *or* corner-set names into Corner objects.

    ``None`` means the generic :data:`DEFAULT_CORNER_SET`. An empty list, a
    blank name, or a name that is neither a registered corner nor a
    registered corner set raises :class:`CornerSelectionError`.
    """
    if names is None:
        names = [DEFAULT_CORNER_SET]
    names = list(names)
    if not names:
        raise CornerSelectionError("empty corner selection; name at least one corner or corner set")
    resolved: list[Corner] = []
    seen: set[str] = set()
    for name in names:
        if not isinstance(name, str) or not name.strip():
            raise CornerSelectionError(f"invalid corner name {name!r}")
        expanded = CORNER_SETS.get(name, (name,))
        for corner_name in expanded:
            if corner_name in seen:
                continue
            if corner_name not in CORNERS:
                raise CornerSelectionError(
                    f"unknown corner {corner_name!r}; "
                    f"known corners: {', '.join(sorted(CORNERS))}; "
                    f"known sets: {', '.join(sorted(CORNER_SETS))}"
                )
            seen.add(corner_name)
            resolved.append(CORNERS[corner_name])
    return resolved


def sabotage(corner_list: list[Corner]) -> list[Corner]:
    """Return the same corner *names* with every section forced to typical.

    This is the harness's negative control, not a feature: it reproduces the
    exact silent failure mode a corner sweep is most exposed to -- a runner
    that appears to sweep process corners but actually simulates typical
    everywhere (wrong model include, ignored parameter, wrong section name).
    A self-test should run once normally and once sabotaged; the sabotaged
    run's per-axis sensitivity checks (see report.axis_sensitivity) MUST
    fail. If they pass, corner switching is not taking effect and every
    downstream evidence record is worthless. Force ``--no-write`` whenever
    this is used -- a sabotaged run must never enter the evidence tree.
    """
    typical = CORNERS["tt"].sections
    return [
        Corner(name=corner.name, sections=typical, description=f"SABOTAGED ({corner.description})")
        for corner in corner_list
    ]


def supply_points(
    nominal_v: float = DEFAULT_NOMINAL_SUPPLY_V,
    tolerance: float = DEFAULT_SUPPLY_TOLERANCE,
) -> list[float]:
    """Nominal supply and its +/- tolerance rails, low to high."""
    if tolerance <= 0:
        return [round(nominal_v, 6)]
    return [
        round(nominal_v * (1.0 - tolerance), 6),
        round(nominal_v, 6),
        round(nominal_v * (1.0 + tolerance), 6),
    ]


def _format_supply(vdd: float) -> str:
    """Shortest fixed-point text of ``vdd`` with >= 2 and <= 6 decimals."""
    text = f"{vdd:.6f}".rstrip("0")
    whole, _, frac = text.partition(".")
    return f"{whole}.{frac.ljust(2, '0')}"


class DuplicateArtifactError(ValueError):
    """Two grid points map to the same per-point artifact id."""


def check_unique_artifact_ids(points: "list[PvtPoint]") -> None:
    """Raise :class:`DuplicateArtifactError` if any two points share a
    ``corner_id`` (and so would overwrite each other's deck and log)."""
    seen: dict[str, PvtPoint] = {}
    dupes: list[str] = []
    for point in points:
        cid = point.corner_id
        if cid in seen:
            dupes.append(cid)
        seen[cid] = point
    if dupes:
        raise DuplicateArtifactError(
            "duplicate PVT artifact id(s) in grid: "
            + ", ".join(sorted(set(dupes)))
            + "; remove duplicate corners/temperatures/supplies"
        )


@dataclass(frozen=True)
class SweepValue:
    """One level of a swept design-parameter axis, as a grid point carries it.

    ``axis`` names the axis (``tail_current``), ``label`` names the level
    (``64u``) in records and artifact ids, and ``params`` are the top-level
    ``.param`` assignments the level makes, in writing order
    (``(("tail_current", "64u"),)``). A level that sets one parameter named
    like its axis is the common case; one that sets several (a digital code
    resolved into its bits, which the DUT takes as separate subcircuit
    parameters) is why ``params`` is a list and ``label`` is its own field.
    """

    axis: str
    label: str
    params: tuple[tuple[str, str], ...]

    @property
    def tag(self) -> str:
        """``<axis>-<label>``, the artifact-id suffix of this level."""
        return f"{self.axis}-{self.label}"


@dataclass(frozen=True)
class SweepAxis:
    """A swept design-parameter axis of a bench: its name and its levels, in
    the order the manifest declares them."""

    name: str
    values: tuple[SweepValue, ...]

    @property
    def labels(self) -> tuple[str, ...]:
        return tuple(value.label for value in self.values)

    @property
    def param_names(self) -> tuple[str, ...]:
        """Every parameter the axis assigns, first-seen order."""
        return tuple(dict.fromkeys(name for value in self.values for name, _ in value.params))


@dataclass(frozen=True)
class PvtPoint:
    """One point in the PVT grid -- exactly one ngspice invocation.

    ``sweep`` holds the swept design-parameter levels of the invocation, one
    per axis the bench declares (empty for an unswept bench). It changes
    neither the corner nor the environment; it is part of the point's
    identity, because two levels at one PVT point are two simulations.
    """

    corner: Corner
    temp_c: float
    vdd: float
    index: int = field(default=0, compare=False)
    sweep: tuple[SweepValue, ...] = ()

    @property
    def corner_id(self) -> str:
        """``<process>_<temp>c_<supply>v`` -- the per-corner log/evidence id.

        The supply keeps at least two decimals (``1.80``) and grows to as many
        as needed (up to 6, matching :func:`supply_points` rounding) so close
        supplies such as 1.801 and 1.804 get distinct ids. Grids whose
        supplies are exact to two decimals (the defaults) keep their
        historical ids.

        A swept point appends one ``<axis>-<label>`` tag per swept axis, so
        its id stays unique where its PVT coordinates are not.
        """
        base = f"{self.corner.name}_{self.temp_c:g}c_{_format_supply(self.vdd)}v"
        return base + "".join(f"_{value.tag}" for value in self.sweep)

    def sweep_params(self) -> tuple[tuple[str, str], ...]:
        """Every top-level ``.param`` assignment the swept levels make, axis
        order then writing order."""
        return tuple(pair for value in self.sweep for pair in value.params)

    def as_dict(self) -> dict:
        record = {
            "corner": self.corner.name,
            "corner_sections": list(self.corner.sections),
            "temp_c": self.temp_c,
            "vdd": self.vdd,
            "corner_id": self.corner_id,
        }
        if self.sweep:
            record["sweep"] = {value.axis: value.label for value in self.sweep}
            record["sweep_params"] = dict(self.sweep_params())
        return record


def expand_sweep(points: list[PvtPoint], axes: Sequence[Sequence[SweepValue]]) -> list[PvtPoint]:
    """One :class:`PvtPoint` per swept-parameter combination at every PVT point.

    PVT-major with the first axis slowest, so the grid runs in the order the
    manifest declares it. With no axis (or no level) the grid is returned as
    it is, swept by nothing.
    """
    levels = [tuple(axis) for axis in axes if axis]
    if not levels:
        return list(points)
    return [
        PvtPoint(corner=point.corner, temp_c=point.temp_c, vdd=point.vdd, index=i, sweep=combo)
        for i, (point, combo) in enumerate(
            (point, combo)
            for point in points
            for combo in itertools.product(*levels)
        )
    ]


def build_grid(
    corners: list[Corner],
    temperatures: list[float] | tuple[float, ...],
    supplies: list[float],
) -> list[PvtPoint]:
    """Full factorial P x V x T grid, in a stable, reproducible order."""
    return [
        PvtPoint(corner=corner, temp_c=float(temp), vdd=float(vdd), index=i)
        for i, (corner, temp, vdd) in enumerate(
            itertools.product(corners, temperatures, supplies)
        )
    ]
