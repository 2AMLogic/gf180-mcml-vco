"""Testbench manifests.

GENERIC CORE. This module has no block-specific content: it is the manifest
schema (``tb.json``) and the netlist-fragment discipline every testbench
built on this harness follows, whatever the block.

Directory convention (a block adopts this by scaffolding its experiments
this way; the harness does not create it for you beyond ``sim/harness/``
itself):

    sim/<experiment-slug>/testbench/tb.json            the manifest (this module)
    sim/<experiment-slug>/testbench/<something>.spice  a *netlist fragment*

The fragment must NOT contain ``.include`` of models, ``.lib``, ``.temp``,
``.control`` or ``.end`` -- the harness owns all of those (see
runner.compose_deck) so that one netlist fragment can be swept across the
whole PVT grid without editing. The harness hands the fragment:

    vdd_val   the supply for this PVT point (nominal, +tol or -tol)
    vdd_nom   the nominal supply, for ratio-style measurements
    temp_c    the temperature for this PVT point (also set via .temp)

plus anything in the manifest's ``params`` map. Those three names are
RESERVED (:data:`RESERVED_PVT_PARAMS`, compared case-insensitively): a
``params`` key that collides with one is rejected at load time, and
``runner.compose_deck`` refuses a hand-built Testbench that does the same.
Select supply/temperature via ``nominal_supply_v`` / ``supply_tolerance`` /
``temperatures_c`` instead.

The same ownership extends to the fragment's ``.param`` directives, under a
scope rule rather than a ban. A *top-level* (global) assignment --
``.param vdd_val=1.0``, in any letter case, several assignments per
directive, or split across ``+`` continuation lines -- competes with the
definition the harness emits ahead of the fragment include, so it is
rejected by :func:`validate_netlist` at load time (before inputs are
frozen, evidence reserved or a worker launched) and again by
``runner.compose_deck`` (so a hand-built Testbench cannot compose competing
definitions either), with the fragment path and the offending line.
Everything else keeps working: ordinary custom parameters, *uses* of the
reserved names in expressions or comments (``.param ratio='vdd_val/2'``
reads the harness's value -- that is the intended use), and
*subcircuit-local* parameters, i.e. a ``.param`` inside a ``.subckt`` ...
``.ends`` body or a parameter on the ``.subckt`` line itself, which are
scoped to that subcircuit and do not touch the global PVT values.

Both checks recognize directives the way ngspice does (case-insensitive
prefix match, see :func:`directive_kind`), not by exact spelling: ``.inc``
is an ``.include``, ``.params`` is a ``.param``, and ``.macro`` / ``.eom``
open and close a subcircuit scope like ``.subckt`` / ``.ends``.

EXTENSION POINT: a manifest's ``evidence`` block is parsed by
``evidence.from_manifest`` -- see evidence.py for how a block extends the
fields accepted there once it has ratified its own evidence convention. The
"schematic" versus "extracted" netlist-provenance distinction tracks a
repo's own pre-layout (``design/``) versus post-layout (``layout/``) split;
the specific wording lives in :data:`PROVENANCE_RULE` below, generic and
unmodified.

NUMERIC FIELDS are validated at load time (before any simulator launch or
evidence reservation), and a violation names the manifest, the field and the
offending value:

    nominal_supply_v   finite number > 0
    supply_tolerance   finite number with 0 <= tol < 1 (fraction, 0.1 = +/-10%)
    temperatures_c     non-empty array of finite numbers
    measure            a JSON object mapping measurement names to ngspice
                       expressions; required and non-empty (a pair array or
                       any other non-object is refused rather than
                       dict()-coerced)
    measure.*          each expression a non-blank string, preserved verbatim
                       (expression *syntax* stays the simulator's -- there is
                       deliberately no ngspice expression parser here)
    checks             a JSON object when present; explicit null is invalid,
                       omitted means {}
    checks.*           every limit (min, max, *_spread_pct, and the values of
                       *_spread_pct_by_axis) is a finite number
    checks             a corner-matrix manifest must carry at least one
                       executable limit (a ``description`` or an empty
                       ``*_by_axis`` object is not one); measurement-only
                       experiments declare ``evidence.record_kind =
                       "characterization"`` with ``data_provenance``

TOP-LEVEL KEYS are closed (:data:`MANIFEST_KEYS`): an unknown key such as
``temperaturs_c`` is rejected at load with the manifest path, the unknown
fields and the supported keys. A block that deliberately extends the loader
passes ``load(dir, extra_keys=("my_key",))``; otherwise put block data in
``evidence``.

THE ``dut`` KEY COMPOSES A DUT NETLIST AHEAD OF THE FRAGMENT (the
oscillator-bench pattern this harness is built for: a committed DUT netlist,
a bench fragment that only instantiates and stimulates it, and
harness-generated measurement commands -- never a copy of the DUT inside a
testbench). It is a non-empty JSON array of repository-relative netlist
files, included in order after the models and before the fragment. Each must
be a self-contained circuit file and follows the same discipline as the
fragment (no .include / .lib / .temp / .control / .end, no top-level .param
on a reserved PVT name), so the frozen copy of a recorded run is complete on
its own. A recorded run freezes the DUT files beside the manifest and
fragment (:func:`freeze`) and snapshots them with the fragment
(:func:`report.write_netlist_snapshot`), each behind its sha256, so a record
pins every netlist byte its numbers depend on.

THE ``sweep`` KEY CROSSES A DESIGN-PARAMETER SWEEP WITH THE PVT GRID (issue
#5). It is a non-empty JSON array of axes, each ``{"name": <identifier>,
"values": [...]}``; every combination of levels -- first axis slowest -- is
simulated at every PVT point of the run, one ngspice invocation each, and
the artifact id of a swept point carries one ``_<axis>-<label>`` tag per
axis (``tt_25c_3.30v_tail_current-64u``). A level is either a string, which
labels the level and assigns the parameter named like the axis
(``{"name": "tail_current", "values": ["64u", "128u"]}``), or an object
``{"label": "...", "params": {<identifier>: <value>, ...}}`` for a level
that sets several parameters (a digital code resolved into the bit
parameters the DUT takes). All levels of one axis assign the same parameter
names. The harness composes each level's ``.param`` lines ahead of the DUT
includes and the fragment, next to the manifest ``params``.

Because ngspice lets a later top-level ``.param`` win, a swept name that the
fragment or a DUT file also assigns at its top level would be silently
overridden -- every level would simulate the DUT's value while the record
claimed a sweep. :func:`swept_param_redefinitions` refuses that at load time
(the exported VCO netlists declare ``.param vco_tail_current``; a bench
sweeping the tail current therefore names its axis something else).

DERIVED ENTRIES. A block loader that generates deck lines from one
declaration (this block's: ``oscillator``, the averaged zero-crossing
frequency and amplitude measurement) passes ``derive``, called with the
parsed manifest after the unknown-key check and before any validation. It
may add ``analyses`` lines, ``measure`` entries and ``evidence`` fields --
and whatever it adds is validated exactly as if it had been written in the
file (an empty manifest ``measure`` that a hook fills is legal; a hook's
misspelt measurement name is still refused). The entries a hook generates
for ``measure``, ``checks`` or ``evidence`` go in through
:func:`merge_generated`, the one merge: the manifest's own entries keep
their place ahead of them, and a manifest that restates a generated name
is refused in the hook's own exception class and wording. The manifest hash
and the frozen copy stay those of the file as written; the derived lines
live in the composed decks a record retains.

A HOOK'S INPUT FILES. A declaration a hook derives from may name a committed
file rather than restate it (this block's: the ``stress`` block's device
table, one file per DUT netlist that every bench of that DUT names). The
hook resolves it with :func:`resolve_repo_file` -- the ``dut`` key's rules:
repository-relative, an existing file, inside the repository -- reads it
once, and returns what it read as :class:`InputFile` objects from the hook.
The loader keeps them on ``Testbench.inputs``: frozen beside the manifest,
fragment and DUT files (:func:`freeze`) and named with their sha256 in the
record's provenance, as the DUT files are, since the derived measurements
depend on their bytes. They are never included in a deck or the netlist
snapshot: the deck carries only the lines derived from them. The bytes the
hook parsed are the bytes frozen and hashed, as for the manifest.

Booleans, strings, null, NaN and +/-Infinity are rejected; JSON ``NaN`` /
``Infinity`` constants are refused when the manifest is parsed. So is an
object that declares the same key twice -- at the top level, in a
measurement's ``checks`` or inside a ``*_by_axis`` map, even when both
values are identical: the decoder would otherwise silently keep only the
last value (see :mod:`strict_json`).
"""

from __future__ import annotations

import hashlib
import math
import os
import re
import stat
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from . import evidence as evidence_mod
from .corners import (
    DEFAULT_CORNER_SET,
    DEFAULT_NOMINAL_SUPPLY_V,
    DEFAULT_SUPPLY_TOLERANCE,
    DEFAULT_TEMPERATURES_C,
    SweepAxis,
    SweepValue,
)
from .pdk import REPO_ROOT
from .strict_json import load_strict

if TYPE_CHECKING:  # stress imports this module
    from .stress import StressSpec

MANIFEST_NAME = "tb.json"

#: Name of the per-experiment subdirectory that holds the testbench.
TESTBENCH_DIRNAME = "testbench"

#: Canonical names of the directives a fragment may not carry. Matching is
#: by :func:`directive_kind`, i.e. by the spellings ngspice honors, not by
#: these exact strings: ``.inc`` / ``.INCLUDE`` are ``.include``,
#: ``.library`` is ``.lib``, ``.temperature`` is ``.temp``.
FORBIDDEN_DIRECTIVES = (".control", ".endc", ".end", ".lib", ".temp", ".include")

#: How ngspice recognizes the dot-directives this module classifies, as
#: ``(spelling, kind)`` pairs tried in order. ngspice's front end
#: (``src/frontend/inpcom.c``, ``inp.c``) tests each card with
#: ``ciprefix(spelling, line)``: case-insensitive, and satisfied once the
#: whole spelling is consumed, so any suffix also matches (``.params`` is a
#: ``.param``, ``.temperature`` a ``.temp``). Source basis -- ngspice
#: master, inspected 2026-10-11, not a pinned release:
#:
#:   .ends / .eom      ciprefix; inpcom.c rewrites ``.eom`` to ``.ends``
#:   .endc             ciprefix
#:   .end              the exception, see :func:`directive_kind`
#:   .subckt / .macro  ciprefix; inpcom.c rewrites ``.macro`` to ``.subckt``
#:   .param            ciprefix
#:   .control          ciprefix
#:   .inc              inpcom.c tests ``.include`` *or* ``.inc``, and the
#:                     latter, as a prefix, subsumes the former
#:   .lib              ciprefix
#:   .temp             ciprefix (inp.c)
#:
#: Only these spellings are honored; arbitrary abbreviations (``.par``,
#: ``.subc``) are *not* established by the source and are not matched.
#: Order is precedence: the ``.end`` family shares a prefix, so ``.ends``
#: and ``.endc`` are decided before the exact-token ``.end`` rule.
_DIRECTIVE_PREFIXES_BEFORE_END = (
    (".ends", ".ends"),
    (".eom", ".ends"),
    (".endc", ".endc"),
)
_DIRECTIVE_PREFIXES = (
    (".subckt", ".subckt"),
    (".macro", ".subckt"),
    (".param", ".param"),
    (".control", ".control"),
    (".inc", ".include"),
    (".lib", ".lib"),
    (".temp", ".temp"),
)


def directive_kind(word: str) -> str | None:
    """Canonical directive ngspice reads ``word`` (a card's first field) as.

    Returns one of ``.ends``, ``.endc``, ``.end``, ``.subckt``, ``.param``,
    ``.control``, ``.include``, ``.lib``, ``.temp`` -- or ``None`` for
    anything else, including directives this module does not police
    (``.option``, ``.endl``, ...). See :data:`_DIRECTIVE_PREFIXES` for the
    spelling rules and their ngspice source basis.

    ``.end`` is the one exact rule: ngspice treats a card as ``.end`` only
    when nothing alphabetic follows the four characters (inpcom.c requires
    end-of-line or whitespace; inp.c's listing uses ``!isalpha``), which is
    how ``.ends`` / ``.endc`` / ``.endl`` stay distinct. This uses the
    broader ``!isalpha`` form, so ``.end;comment`` is still caught.
    """
    word = word.lower()
    for spelling, kind in _DIRECTIVE_PREFIXES_BEFORE_END:
        if word.startswith(spelling):
            return kind
    if word.startswith(".end") and not word[4:5].isalpha():
        return ".end"
    for spelling, kind in _DIRECTIVE_PREFIXES:
        if word.startswith(spelling):
            return kind
    return None

#: Keys a ``checks`` entry may carry. Anything else is a typo that would
#: otherwise be silently ignored.
CHECK_KEYS = (
    "min",
    "max",
    "max_spread_pct",
    "min_spread_pct",
    "min_spread_pct_by_axis",
    "max_spread_pct_by_axis",
    "description",
)

#: Every top-level key a ``tb.json`` manifest may carry. Anything else is a
#: typo (``temperaturs_c``, ``chekcs``, ``corner``) that would otherwise fall
#: back to a default silently, so :func:`load` rejects it before freezing
#: inputs, reserving evidence or launching a simulator. Block-specific
#: metadata belongs in the ``evidence`` block (``evidence.from_manifest``); a
#: block whose loader intentionally reads more top-level keys passes them as
#: ``load(..., extra_keys=(...))`` (or wraps ``load`` with a fixed set).
MANIFEST_KEYS = (
    "name",
    "netlist",
    "description",
    "claim",
    "netlist_provenance",
    "nominal_supply_v",
    "supply_tolerance",
    "temperatures_c",
    "corners",
    "analyses",
    "measure",
    "params",
    "checks",
    "options",
    "evidence",
    "dut",
    "sweep",
)

#: Parameter names the harness itself defines per PVT point. Manifest
#: ``params`` may not reuse them (case-insensitive), and neither may a
#: fragment's top-level ``.param`` assignments
#: (:func:`validate_fragment_param_ownership`); shared by load-time
#: validation and ``runner.compose_deck``.
RESERVED_PVT_PARAMS = ("vdd_val", "vdd_nom", "temp_c")


def reserved_param_collisions(params) -> list[str]:
    """Keys of ``params`` that collide with a reserved PVT name (case-insensitive)."""
    return [k for k in params if str(k).strip().casefold() in RESERVED_PVT_PARAMS]


def _reserved_param_message(key, source: str = "params") -> str:
    return (
        f"{source}.{key} uses the harness-owned PVT parameter name "
        f"{str(key).strip().casefold()!r} (reserved: {', '.join(RESERVED_PVT_PARAMS)}); "
        "set the supply/temperature with 'nominal_supply_v' / 'supply_tolerance' / "
        "'temperatures_c' instead"
    )


#: An assignment target inside a ``.param`` directive's argument text: an
#: identifier followed by ``=``. ``(?!=)`` keeps an equality test inside an
#: expression (``x = a==b ? ...``) from reading as an assignment to ``a``;
#: the lookbehind keeps a longer identifier's tail or a dotted name from
#: matching part-way.
_ASSIGN_NAME_RE = re.compile(r"(?<![\w.])([A-Za-z_][A-Za-z0-9_]*)\s*=(?!=)")


def _mask_quotes_and_comments(text: str) -> str:
    """``text`` with quoted spans (``'...'`` / ``"..."``) and ``;`` / ``$``
    comments replaced by spaces, same length, so regex match offsets -- and
    the physical line numbers derived from them -- stay meaningful. A
    quoted expression may *use* a reserved name freely; only an assignment
    to one collides, and a comment mentioning one collides with nothing.
    Called on one physical line at a time (see :func:`_logical_lines`), so
    a comment masks only to its own line's end."""
    out = list(text)
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in "'\"":
            end = text.find(ch, i + 1)
            end = len(text) if end < 0 else end + 1
            for k in range(i, end):
                out[k] = " "
            i = end
        elif ch in ";$":
            for k in range(i, len(text)):
                out[k] = " "
            break
        else:
            i += 1
    return "".join(out)


def _logical_lines(text: str) -> list[tuple[list[tuple[int, int, int]], str]]:
    """SPICE logical lines as ``(segments, joined)`` pairs.

    A physical line whose first non-blank character is ``+`` continues the
    previous logical line (the ``+`` counts as the separating space); blank
    and ``*`` comment lines are skipped and do not interrupt a continuation.
    Quoted spans and ``;`` / ``$`` comments are masked -- same-length
    spaces -- on each physical line *before* continuations are joined, the
    order ngspice itself preprocesses a deck (strip comments, then stitch
    continuations): a comment therefore ends at its own line's end and
    cannot hide an assignment on a later continuation line. ``segments``
    maps offsets in ``joined`` back to physical line numbers via
    ``(start, length, lineno)`` spans, one per contributing physical
    line, so a match found in the joined text can report the line its
    assigned name actually sits on.
    """
    logical: list[tuple[list[tuple[int, int, int]], str]] = []
    segments: list[tuple[int, int, int]] = []
    parts: list[str] = []
    offset = 0

    def close() -> None:
        nonlocal segments, parts, offset
        if parts:
            logical.append((segments, "".join(parts)))
        segments, parts, offset = [], [], 0

    for lineno, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("*"):
            continue
        if stripped.startswith("+") and parts:
            body = _mask_quotes_and_comments(stripped[1:].strip())
            if body.strip():
                segments.append((offset + 1, len(body), lineno))
                parts.append(" " + body)
                offset += 1 + len(body)
            continue
        close()
        masked = _mask_quotes_and_comments(stripped)
        segments.append((0, len(masked), lineno))
        parts.append(masked)
        offset = len(masked)
    close()
    return logical


def _segment_line(segments: list[tuple[int, int, int]], pos: int) -> int:
    """Physical line number for offset ``pos`` within a joined logical line."""
    for start, length, lineno in segments:
        if start <= pos < start + length:
            return lineno
    return segments[-1][2] if segments else 0


def toplevel_param_assignments(text: str) -> list[tuple[int, str]]:
    """``(line, name)`` for every *top-level* ``.param`` assignment in ``text``.

    Top-level means outside any ``.subckt`` ... ``.ends`` body -- the scope
    rule. A global ``.param vdd_val=1.0`` competes with the harness's own
    per-PVT-point definition, while a subcircuit-local ``.param`` (or a
    parameter on the ``.subckt`` line itself, which is not a ``.param``
    directive) is scoped to that subcircuit and stays supported.
    Continuation lines and multiple assignments per directive are handled;
    the reported line is the physical line the assigned name sits on.
    Quoted spans and comments are already masked per physical line by
    :func:`_logical_lines`.

    Directives are recognized the way ngspice recognizes them
    (:func:`directive_kind`): ``.params`` / ``.PARAMETERS`` assign like
    ``.param``, and the ``.macro`` / ``.eom`` aliases open and close a
    subcircuit scope like ``.subckt`` / ``.ends``.
    """
    assignments: list[tuple[int, str]] = []
    depth = 0
    for segments, joined in _logical_lines(text):
        fields = joined.split(None, 1)
        directive = directive_kind(fields[0])
        if directive == ".subckt":
            depth += 1
        elif directive == ".ends":
            depth = max(depth - 1, 0)
        elif directive == ".param" and depth == 0:
            rest = fields[1] if len(fields) > 1 else ""
            # ``rest`` is a suffix of ``joined`` (split strips only the
            # whitespace run after the directive), so this is its offset.
            base = len(joined) - len(rest)
            for match in _ASSIGN_NAME_RE.finditer(rest):
                name = match.group(1)
                assignments.append((_segment_line(segments, base + match.start()), name))
    return assignments


def reserved_fragment_param_assignments(text: str) -> list[tuple[int, str]]:
    """``(line, name)`` for every *top-level* ``.param`` assignment in
    ``text`` to a reserved PVT name (:data:`RESERVED_PVT_PARAMS`,
    case-insensitive): the subset of :func:`toplevel_param_assignments` the
    harness's own PVT parameters are at stake in."""
    return [
        (line, name)
        for line, name in toplevel_param_assignments(text)
        if name.casefold() in RESERVED_PVT_PARAMS
    ]


def validate_fragment_param_ownership(tb: Testbench) -> None:
    """Reject a fragment whose top-level ``.param`` assigns a reserved PVT
    name, naming the fragment path and each offending line.

    Called from :func:`validate_netlist` (hence by :func:`load`, before
    inputs are frozen, evidence reserved or a worker launched) and again by
    ``runner.compose_deck``, so neither a loaded nor a hand-built
    Testbench can compose competing definitions of the quantities the
    recorded PVT tuple claims to control. The captured netlist bytes are
    checked, not a later read of the live file.
    """
    problems = reserved_fragment_param_assignments(
        tb.captured_netlist().decode("utf-8"))
    if problems:
        detail = "\n".join(
            f"  line {line}: assigns {name!r}" for line, name in problems)
        raise ValueError(
            f"{tb.netlist}: netlist fragment must not assign the harness-owned "
            f"PVT parameters ({', '.join(RESERVED_PVT_PARAMS)}) at the top level -- "
            "the harness defines them per PVT point ahead of the fragment include, "
            "so a fragment definition competes with the recorded PVT tuple. Set the "
            "supply/temperature with 'nominal_supply_v' / 'supply_tolerance' / "
            "'temperatures_c', or scope the name to a subcircuit (a .param inside "
            ".subckt ... .ends, or on the .subckt line):\n" + detail
        )


def swept_param_redefinitions(tb: Testbench) -> list[tuple[str, int, str]]:
    """``(where, line, name)`` for every top-level ``.param`` assignment in
    the fragment or a DUT file to a parameter the bench sweeps.

    ``where`` names the file. The harness composes a swept parameter's
    ``.param`` line ahead of the DUT includes and the fragment, and ngspice
    honours the last top-level assignment, so such a line would override the
    sweep: every level would simulate the same value while the record
    claimed a sweep. Caught from :func:`validate_netlist`, at load time.

    The captured bytes are checked, not a later read of the live files.
    """
    swept = {name.casefold() for axis in tb.sweep for name in axis.param_names}
    if not swept:
        return []
    sources = [("netlist fragment", tb.netlist.name, tb.captured_netlist())]
    sources += [
        ("dut", path.name, data) for path, data in zip(tb.dut, tb.captured_dut(), strict=True)
    ]
    found: list[tuple[str, int, str]] = []
    for kind, name, data in sources:
        assignments = toplevel_param_assignments(data.decode("utf-8"))
        found += [
            (f"{kind} {name!r}", line, param)
            for line, param in assignments
            if param.casefold() in swept
        ]
    return found


def _manifest_params(manifest: dict, path: Path) -> dict:
    params = manifest.get("params", {})
    if not isinstance(params, dict):
        raise ValueError(
            f"{path}: 'params' must be a JSON object, got {type(params).__name__}"
        )
    for key in reserved_param_collisions(params):
        raise ValueError(f"{path}: {_reserved_param_message(key)}")
    return dict(params)


#: Axis names accepted by the per-axis sensitivity checks.
AXES = ("process", "temperature", "supply")

PROVENANCE_RULE = (
    "netlist_provenance must be 'schematic', 'schematic (<detail>)' or start with "
    "'extracted' -- 'schematic' for a design/ netlist, 'extracted' for a post-layout "
    "one, 'schematic (<detail>)' for a parametric variant of the schematic deck run "
    "at a deliberately different device value (neither the ratified schematic deck "
    "nor ever taken through layout, so calling it either would misstate it)"
)


def valid_netlist_provenance(value: str) -> bool:
    """Is ``value`` an acceptable ``netlist_provenance`` field? See
    :data:`PROVENANCE_RULE` for the three accepted forms and why the middle
    one exists."""
    return (
        value == "schematic"
        or value.startswith("schematic (")
        or value.startswith("extracted")
    )


@dataclass(frozen=True)
class InputFile:
    """A committed file a ``derive`` hook read to derive a bench's entries,
    with the exact bytes it parsed: what the loader freezes and hashes for
    the record, never a later read of the live file."""

    path: Path  # absolute
    data: bytes


@dataclass
class Testbench:
    directory: Path
    name: str
    netlist: Path
    description: str = ""
    claim: str = ""
    netlist_provenance: str = "schematic"
    nominal_supply_v: float = DEFAULT_NOMINAL_SUPPLY_V
    supply_tolerance: float = DEFAULT_SUPPLY_TOLERANCE
    temperatures_c: tuple[float, ...] = DEFAULT_TEMPERATURES_C
    corners: tuple[str, ...] = (DEFAULT_CORNER_SET,)
    analyses: tuple[str, ...] = ("op",)
    measure: dict[str, str] = field(default_factory=dict)
    params: dict[str, str | float] = field(default_factory=dict)
    checks: dict[str, dict] = field(default_factory=dict)
    options: tuple[str, ...] = ()
    evidence: evidence_mod.BaseExtensions = field(default_factory=evidence_mod.BaseExtensions)
    #: DUT netlist files composed ahead of the fragment, in manifest order
    #: (repo-relative in the manifest; absolute here). Frozen and snapshotted
    #: with the fragment, so a record pins every netlist byte it depends on.
    dut: tuple[Path, ...] = ()
    #: The bench's swept design-parameter axes, in manifest order (empty for
    #: an unswept bench). Each level's ``.param`` lines are composed per grid
    #: point ahead of the DUT includes; see ``corners.expand_sweep``.
    sweep: tuple[SweepAxis, ...] = ()
    #: The exact bytes of ``tb.json`` / the netlist fragment that :func:`load`
    #: parsed and validated (product#229). Every hash, snapshot and frozen
    #: copy derives from these, never from a later read of the live files.
    #: ``None`` only for a hand-built Testbench, which falls back to reading
    #: the live file.
    manifest_bytes: bytes | None = field(default=None, repr=False, compare=False)
    netlist_bytes: bytes | None = field(default=None, repr=False, compare=False)
    #: Captured bytes of each DUT file, in :attr:`dut` order.
    dut_bytes: tuple[bytes, ...] = field(default=(), repr=False, compare=False)
    #: Run-owned immutable copies written by :func:`freeze`; ``None`` until
    #: then. When set, composed decks include ``frozen_netlist``.
    frozen_netlist: Path | None = field(default=None, repr=False, compare=False)
    frozen_manifest: Path | None = field(default=None, repr=False, compare=False)
    #: Frozen copies of the DUT files, in :attr:`dut` order; empty until
    #: :func:`freeze` runs. When set, composed decks include these.
    frozen_dut: tuple[Path, ...] = field(default=(), repr=False, compare=False)
    #: Committed files the block's ``derive`` hook read to generate its
    #: entries (:class:`InputFile`), in the order the hook returned them.
    #: Never part of a composed deck, but frozen beside it and named with
    #: their sha256 in the provenance like the DUT files, since the
    #: generated measurements and checks depend on their bytes.
    inputs: tuple[InputFile, ...] = field(default=(), repr=False, compare=False)
    #: Frozen copies of :attr:`inputs`, in its order; empty until
    #: :func:`freeze` runs.
    frozen_inputs: tuple[Path, ...] = field(default=(), repr=False, compare=False)
    #: BLOCK ADDITION (issue #137): the ``stress`` declaration as the block's
    #: loader (``cli.load``) validated it, from the bytes in
    #: :attr:`manifest_bytes` and :attr:`inputs`; ``None`` for a bench without
    #: one. Later readers group by these devices, never by a second parse.
    stress: StressSpec | None = field(default=None, repr=False, compare=False)

    @property
    def experiment(self) -> str:
        """``sim/<experiment-slug>/testbench/tb.json`` -> ``<experiment-slug>``."""
        return self.directory.parent.name

    @property
    def experiment_dir(self) -> Path:
        """``sim/<experiment-slug>/`` -- where records/corners/snapshots live."""
        return self.directory.parent

    def captured_netlist(self) -> bytes:
        """The netlist bytes this testbench was validated against."""
        if self.netlist_bytes is None:
            return self.netlist.read_bytes()
        return self.netlist_bytes

    def captured_manifest(self) -> bytes:
        """The manifest bytes this testbench was parsed from."""
        if self.manifest_bytes is None:
            return (self.directory / MANIFEST_NAME).read_bytes()
        return self.manifest_bytes

    def captured_dut(self) -> tuple[bytes, ...]:
        """The DUT bytes this testbench was validated against, in order.

        A hand-built Testbench that names DUT files but captured no bytes
        falls back to reading the live files, as :meth:`captured_netlist` does.
        """
        if len(self.dut_bytes) == len(self.dut):
            return self.dut_bytes
        return tuple(path.read_bytes() for path in self.dut)

    @property
    def include_path(self) -> Path:
        """What composed decks ``.include``: the frozen copy once
        :func:`freeze` has run, else the live fragment."""
        return self.frozen_netlist if self.frozen_netlist is not None else self.netlist

    @property
    def dut_paths(self) -> tuple[Path, ...]:
        """The DUT includes of a composed deck: the frozen copies once
        :func:`freeze` has run, else the live files."""
        return self.frozen_dut if self.frozen_dut else self.dut

    @property
    def netlist_sha256(self) -> str:
        return hashlib.sha256(self.captured_netlist()).hexdigest()

    @property
    def manifest_sha256(self) -> str:
        return hashlib.sha256(self.captured_manifest()).hexdigest()

    def dut_sha256(self) -> tuple[str, ...]:
        """sha256 of each captured DUT file, in :attr:`dut` order."""
        return tuple(hashlib.sha256(data).hexdigest() for data in self.captured_dut())

    def input_sha256(self) -> tuple[str, ...]:
        """sha256 of each hook input file, in :attr:`inputs` order."""
        return tuple(hashlib.sha256(f.data).hexdigest() for f in self.inputs)

    def _frozen_ref(self, path: Path | None) -> str:
        """``path`` relative to the experiment directory (POSIX form), or
        ``""`` if there is no frozen copy or it lies outside that directory
        (e.g. disposable scratch) -- never an absolute host path."""
        if path is None:
            return ""
        try:
            return (
                Path(os.path.abspath(path))
                .relative_to(Path(os.path.abspath(self.experiment_dir)))
                .as_posix()
            )
        except ValueError:
            return ""

    def provenance(self) -> dict:
        frozen = {}
        manifest_ref = self._frozen_ref(self.frozen_manifest)
        netlist_ref = self._frozen_ref(self.frozen_netlist)
        if manifest_ref and netlist_ref:
            frozen = {"frozen_manifest": manifest_ref, "frozen_netlist": netlist_ref}
        dut_refs = [ref for ref in map(self._frozen_ref, self.frozen_dut) if ref]
        if dut_refs:
            frozen["frozen_dut"] = dut_refs
        input_refs = [ref for ref in map(self._frozen_ref, self.frozen_inputs) if ref]
        if input_refs:
            frozen["frozen_inputs"] = input_refs
        dut = [
            {"path": self.repo_rel(path), "sha256": digest}
            for path, digest in zip(self.dut, self.dut_sha256(), strict=True)
        ]
        inputs = [
            {"path": self.repo_rel(source.path), "sha256": digest}
            for source, digest in zip(self.inputs, self.input_sha256(), strict=True)
        ]
        # The swept axes with every level and the parameters it assigns, so a
        # record's provenance states the whole sweep, not just the axes' names.
        sweep = [
            {
                "name": axis.name,
                "levels": [
                    {"label": value.label, "params": dict(value.params)} for value in axis.values
                ],
            }
            for axis in self.sweep
        ]
        return {
            **frozen,
            "name": self.name,
            "description": self.description,
            "claim": self.claim,
            "experiment": self.experiment,
            "directory": self.directory.name,
            "netlist": self.netlist.name,
            "netlist_sha256": self.netlist_sha256,
            "netlist_provenance": self.netlist_provenance,
            "manifest_sha256": self.manifest_sha256,
            "nominal_supply_v": self.nominal_supply_v,
            "supply_tolerance": self.supply_tolerance,
            "analyses": list(self.analyses),
            "params": dict(self.params),
            "dut": dut,
            **({"inputs": inputs} if inputs else {}),
            **({"sweep": sweep} if sweep else {}),
        }

    @staticmethod
    def repo_rel(path: Path) -> str:
        """``path`` relative to the repository root (POSIX form) when it lies
        under it -- the form a committed record may name -- else its basename."""
        try:
            return Path(os.path.abspath(path)).relative_to(Path(os.path.abspath(REPO_ROOT))).as_posix()
        except ValueError:
            return path.name


def _require(manifest: dict, key: str, path: Path):
    if key not in manifest:
        raise ValueError(f"{path}: missing required key {key!r}")
    return manifest[key]


def _finite_number(value, where: str, path: Path) -> float:
    """``value`` as a float, or ValueError naming ``where`` if not a finite number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"{path}: {where} must be a finite number, got {type(value).__name__} {value!r}"
        )
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{path}: {where} must be a finite number, got {value!r}")
    return number


def _pvt_axes(manifest: dict, path: Path) -> tuple[float, float, tuple[float, ...]]:
    nominal = _finite_number(
        manifest.get("nominal_supply_v", DEFAULT_NOMINAL_SUPPLY_V), "'nominal_supply_v'", path
    )
    if nominal <= 0:
        raise ValueError(f"{path}: 'nominal_supply_v' must be > 0, got {nominal!r}")
    tol = _finite_number(
        manifest.get("supply_tolerance", DEFAULT_SUPPLY_TOLERANCE), "'supply_tolerance'", path
    )
    if not 0 <= tol < 1:
        raise ValueError(
            f"{path}: 'supply_tolerance' must satisfy 0 <= tolerance < 1 "
            f"(a fraction, e.g. 0.1 for +/-10%), got {tol!r}"
        )
    temps = manifest.get("temperatures_c", DEFAULT_TEMPERATURES_C)
    if not isinstance(temps, (list, tuple)):
        raise ValueError(
            f"{path}: 'temperatures_c' must be a JSON array of numbers, got {type(temps).__name__}"
        )
    if not temps:
        raise ValueError(f"{path}: 'temperatures_c' is empty; give at least one temperature")
    return nominal, tol, tuple(
        _finite_number(t, f"'temperatures_c'[{i}]", path) for i, t in enumerate(temps)
    )


def _validate_checks(checks: dict[str, dict], measure: dict[str, str], path: Path) -> None:
    for name, spec in checks.items():
        if name not in measure:
            raise ValueError(
                f"{path}: check {name!r} does not name a measurement "
                f"(known: {', '.join(sorted(measure))})"
            )
        if not isinstance(spec, dict):
            raise ValueError(f"{path}: check {name!r} must be an object, got {type(spec).__name__}")
        unknown = sorted(set(spec) - set(CHECK_KEYS))
        if unknown:
            raise ValueError(
                f"{path}: check {name!r} has unknown key(s) {', '.join(unknown)}; "
                f"known: {', '.join(CHECK_KEYS)}"
            )
        for axis_key in ("min_spread_pct_by_axis", "max_spread_pct_by_axis"):
            axes = spec.get(axis_key)
            if axes is None:
                continue
            if not isinstance(axes, dict):
                raise ValueError(f"{path}: check {name!r}: {axis_key} must be an object")
            unknown_axes = sorted(set(axes) - set(AXES))
            if unknown_axes:
                raise ValueError(
                    f"{path}: check {name!r}: unknown axis/axes {', '.join(unknown_axes)} in "
                    f"{axis_key}; known: {', '.join(AXES)}"
                )
            for axis, limit in axes.items():
                _finite_number(limit, f"check {name!r}: {axis_key}[{axis!r}]", path)
        for key, limit in spec.items():
            if key == "description":
                if not isinstance(limit, str):
                    raise ValueError(
                        f"{path}: check {name!r}: 'description' must be a string, "
                        f"got {type(limit).__name__}"
                    )
            elif key not in ("min_spread_pct_by_axis", "max_spread_pct_by_axis"):
                _finite_number(limit, f"check {name!r}: {key!r}", path)


#: Check keys that are executable limits (``description`` is prose).
LIMIT_KEYS = tuple(k for k in CHECK_KEYS if k != "description")


def has_executable_limit(checks: dict) -> bool:
    """Does any check carry a real limit? ``description`` and empty
    ``*_by_axis`` objects do not count."""
    for spec in checks.values():
        for key in LIMIT_KEYS:
            if key in spec and (spec[key] or key not in (
                    "min_spread_pct_by_axis", "max_spread_pct_by_axis")):
                return True
    return False


def _require_executable_limits(checks: dict, path: Path) -> None:
    if has_executable_limit(checks):
        return
    raise ValueError(
        f"{path}: a corner-matrix manifest must define at least one executable limit in "
        f"'checks' (one of {', '.join(LIMIT_KEYS)}); omitted, empty and description-only "
        "checks test no specification, so a passing run would not verify anything. "
        "Either add a real limit, or, for a measurement-only experiment, declare "
        "\"evidence\": {\"record_kind\": \"characterization\", \"data_provenance\": "
        "\"<how the values were obtained>\"}. Do not invent limits just to satisfy this check."
    )


def _manifest_corners(manifest: dict, path: Path) -> tuple[str, ...]:
    """The manifest's corner selection, shape-checked.

    Absent means the generic :data:`corners.DEFAULT_CORNER_SET`. Present
    means a non-empty JSON array of non-blank corner / corner-set names --
    an empty array or a bare string is refused here rather than silently
    running some other matrix. Whether each name is *registered* is checked
    when the CLI resolves the selection (corners.resolve_corners), so a
    block's own ``register_corner_set()`` calls are honoured.
    """
    if "corners" not in manifest:
        return (DEFAULT_CORNER_SET,)
    corners = manifest["corners"]
    if not isinstance(corners, list):
        raise ValueError(
            f"{path}: 'corners' must be a JSON array of corner / corner-set names, "
            f"got {type(corners).__name__}"
        )
    if not corners:
        raise ValueError(f"{path}: 'corners' is empty; omit it to use the default set "
                         f"{DEFAULT_CORNER_SET!r}")
    bad = [c for c in corners if not isinstance(c, str) or not c.strip()]
    if bad:
        raise ValueError(f"{path}: 'corners' entries must be non-empty strings, got {bad!r}")
    return tuple(c.strip() for c in corners)


def _manifest_string_array(manifest: dict, path: Path, field: str,
                           default: tuple[str, ...], allow_empty: bool) -> tuple[str, ...]:
    """A simulator-command array field (``analyses`` / ``options``), shape-checked.

    Absent means ``default``. Present means a JSON array of non-blank strings
    (non-empty unless ``allow_empty``). A bare string would otherwise be split
    into characters by ``tuple()``. Entries are full ngspice command / option
    text and are passed through verbatim: there is no command allowlist.
    """
    if field not in manifest:
        return default
    value = manifest[field]
    if not isinstance(value, list):
        raise ValueError(
            f"{path}: '{field}' must be a JSON array of strings, got {type(value).__name__}"
        )
    if not value and not allow_empty:
        raise ValueError(f"{path}: '{field}' is empty; omit it to use the default "
                         f"{list(default)!r}")
    for index, entry in enumerate(value):
        if not isinstance(entry, str) or not entry.strip():
            raise ValueError(
                f"{path}: '{field}'[{index}] must be a non-blank string, got {entry!r}"
            )
    return tuple(value)


#: An ngspice identifier: a swept axis name and every parameter name a level assigns.
_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

#: A swept level's label: letters, digits, ``.``, ``_``, ``+`` and ``-`` only
#: (it is part of every artifact file name of the level), ``+`` being an
#: exponent's sign; at least one letter or digit, so ``.`` and ``..`` are out.
_LABEL_RE = re.compile(r"^[A-Za-z0-9._+-]+$")
_LABEL_ALNUM_RE = re.compile(r"[A-Za-z0-9]")


def _sweep_value_text(value, where: str, path: Path) -> str:
    """A swept parameter's value as the text of its ``.param`` assignment: a
    non-blank single-line string, verbatim, or a finite number."""
    if isinstance(value, bool):
        raise ValueError(f"{path}: {where} must be a string or a finite number, got {value!r}")
    if isinstance(value, str):
        if not value.strip() or any(ord(char) < 32 for char in value):
            raise ValueError(f"{path}: {where} must be a non-blank single-line string, got {value!r}")
        return value.strip()
    if isinstance(value, (int, float)):
        if not math.isfinite(value):
            raise ValueError(f"{path}: {where} must be a finite number, got {value!r}")
        return repr(value)
    raise ValueError(
        f"{path}: {where} must be a string or a finite number, "
        f"got {type(value).__name__} {value!r}"
    )


def _manifest_sweep(manifest: dict, path: Path, params: dict) -> tuple[SweepAxis, ...]:
    """The manifest's ``sweep`` axes, validated (see the module docstring).

    Absent means no sweep. Present means a non-empty JSON array of
    ``{"name": ..., "values": [...]}`` axes. Refused, naming the manifest and
    the place: a malformed axis name or parameter name; a label that cannot
    be part of a file name; a repeated axis, label or parameter; a level
    assigning a different set of parameters than its siblings; a swept
    parameter that is a harness-owned PVT name or one the manifest ``params``
    already set.
    """
    if "sweep" not in manifest:
        return ()
    raw = manifest["sweep"]
    if not isinstance(raw, list):
        raise ValueError(f"{path}: 'sweep' must be a JSON array of axes, got {type(raw).__name__}")
    if not raw:
        raise ValueError(f"{path}: 'sweep' is empty; omit it when the bench sweeps nothing")

    axes: list[SweepAxis] = []
    axis_names: set[str] = set()
    owner: dict[str, str] = {key.casefold(): "'params'" for key in params}
    for index, entry in enumerate(raw):
        where = f"'sweep'[{index}]"
        if not isinstance(entry, dict):
            raise ValueError(f"{path}: {where} must be a JSON object, got {type(entry).__name__}")
        unknown = sorted(set(entry) - {"name", "values"})
        if unknown:
            raise ValueError(
                f"{path}: {where} has unknown key(s) {', '.join(unknown)}; known: name, values"
            )
        name = entry.get("name")
        if not isinstance(name, str) or not _IDENT_RE.match(name):
            raise ValueError(
                f"{path}: {where}: 'name' must be an ngspice identifier (letters, digits and "
                f"underscore, not starting with a digit), got {name!r}"
            )
        if name.casefold() in axis_names:
            raise ValueError(f"{path}: 'sweep' declares the axis {name!r} twice")
        axis_names.add(name.casefold())
        me = f"'sweep' axis {name!r}"
        raw_values = entry.get("values")
        if not isinstance(raw_values, list) or not raw_values:
            raise ValueError(
                f"{path}: {where}: 'values' must be a non-empty JSON array of levels, "
                f"got {raw_values!r}"
            )

        values: list[SweepValue] = []
        labels: set[str] = set()
        param_names: list[str] = []
        for vindex, level in enumerate(raw_values):
            vwhere = f"{where}.values[{vindex}]"
            if isinstance(level, dict):
                unknown = sorted(set(level) - {"label", "params"})
                if unknown:
                    raise ValueError(
                        f"{path}: {vwhere} has unknown key(s) {', '.join(unknown)}; known: label, params"
                    )
                label = level.get("label")
                raw_params = level.get("params")
                if not isinstance(raw_params, dict) or not raw_params:
                    raise ValueError(
                        f"{path}: {vwhere}: 'params' must be a non-empty JSON object mapping "
                        f"parameter names to values, got {raw_params!r}"
                    )
            else:
                if isinstance(level, bool) or not isinstance(level, (str, int, float)):
                    raise ValueError(
                        f"{path}: {vwhere}: a swept level is a string or a number (it labels "
                        "the level and sets the parameter named like the axis) or an object "
                        f"{{label, params}}, got {type(level).__name__} {level!r}"
                    )
                label = _sweep_value_text(level, f"{vwhere} (its label and its value)", path)
                raw_params = {name: level}
            if (
                isinstance(label, bool) or not isinstance(label, str)
                or not _LABEL_RE.match(label) or not _LABEL_ALNUM_RE.search(label)
            ):
                raise ValueError(
                    f"{path}: {vwhere}: the label {label!r} must be letters, digits, '.', '_', "
                    "'+' or '-', with at least one letter or digit: it is part of every "
                    "artifact file name of the level"
                )
            if label in labels:
                raise ValueError(f"{path}: 'sweep' axis {name!r} declares the level {label!r} twice")
            labels.add(label)

            pairs: list[tuple[str, str]] = []
            for pname, pvalue in raw_params.items():
                if not isinstance(pname, str) or not _IDENT_RE.match(pname):
                    raise ValueError(
                        f"{path}: {vwhere}: parameter name {pname!r} must be an ngspice identifier"
                    )
                if pname.casefold() in RESERVED_PVT_PARAMS:
                    raise ValueError(
                        f"{path}: {vwhere}: assigns the harness-owned PVT parameter name "
                        f"{pname!r} (reserved: {', '.join(RESERVED_PVT_PARAMS)}); the supply and "
                        "the temperature are set by the PVT axes, not swept"
                    )
                seen = owner.setdefault(pname.casefold(), me)
                if seen != me:
                    raise ValueError(
                        f"{path}: {vwhere}: parameter {pname!r} is assigned twice, by {me} and "
                        f"by {seen}; every swept parameter needs exactly one source"
                    )
                pairs.append((pname, _sweep_value_text(pvalue, f"{vwhere}: params[{pname!r}]", path)))
            names_here = [pname for pname, _ in pairs]
            if not param_names:
                param_names = names_here
            elif names_here != param_names:
                raise ValueError(
                    f"{path}: {vwhere}: assigns {names_here} where the axis' first level assigns "
                    f"{param_names}; every level of one axis sets the same parameters"
                )
            values.append(SweepValue(axis=name, label=label, params=tuple(pairs)))
        axes.append(SweepAxis(name=name, values=tuple(values)))
    return tuple(axes)


def resolve_repo_file(entry, where: str, path: Path, error_cls: type[Exception] = ValueError) -> Path:
    """The committed file a manifest entry names, as an absolute path.

    ``entry`` must be a non-blank, repository-relative file name of an
    existing regular file inside the repository -- the form a committed
    record names it by. An absolute path or one that climbs out of the
    repository is refused. ``where`` names the place (``'dut'[1]``) and
    ``path`` the manifest; every refusal is raised as ``error_cls`` with
    the manifest prefixed, so a block hook keeps its own exception class,
    as it does for :func:`merge_generated`.
    """
    if not isinstance(entry, str) or not entry.strip():
        raise error_cls(f"{path}: {where} must be a non-blank string, got {entry!r}")
    if os.path.isabs(entry):
        raise error_cls(
            f"{path}: {where} must be repository-relative, got the absolute path {entry!r}"
        )
    repo_root = Path(os.path.abspath(REPO_ROOT))
    resolved = Path(os.path.abspath(repo_root / entry))
    if not resolved.is_relative_to(repo_root):
        raise error_cls(f"{path}: {where} escapes the repository: {entry!r}")
    if not resolved.is_file():
        raise error_cls(f"{path}: {where} does not name a file in this repository: {entry!r}")
    return resolved


def _manifest_dut(manifest: dict, path: Path) -> tuple[Path, ...]:
    """The manifest's ``dut`` list as absolute paths, or ``()`` when absent.

    Present means a non-empty JSON array of non-blank, repository-relative
    file names, each naming an existing regular file inside the repository
    (:func:`resolve_repo_file`). An absolute path or one that climbs out of
    the repository is refused: a DUT is a committed netlist, and a committed
    record names it by its repository path. Basenames must be unique and
    differ from the fragment's -- all of them are frozen into one directory
    beside it.
    """
    if "dut" not in manifest:
        return ()
    raw = manifest["dut"]
    if not isinstance(raw, list):
        raise ValueError(
            f"{path}: 'dut' must be a JSON array of repository-relative netlist "
            f"paths, got {type(raw).__name__}"
        )
    if not raw:
        raise ValueError(f"{path}: 'dut' is empty; omit it when the bench has no DUT netlist")
    files = [resolve_repo_file(entry, f"'dut'[{index}]", path) for index, entry in enumerate(raw)]
    names = [p.name for p in files]
    clash = sorted({n for n in names if names.count(n) > 1})
    if clash:
        raise ValueError(
            f"{path}: 'dut' entries share the file name(s) {', '.join(clash)}; "
            "DUT files are frozen into one directory, so their names must differ"
        )
    return tuple(files)


def _check_manifest_keys(manifest: dict, path: Path, extra_keys: tuple[str, ...]) -> None:
    allowed = MANIFEST_KEYS + tuple(k for k in extra_keys if k not in MANIFEST_KEYS)
    unknown = sorted(set(manifest) - set(allowed), key=str)
    if unknown:
        raise ValueError(
            f"{path}: unknown top-level manifest field(s) {', '.join(map(repr, unknown))} "
            f"(a misspelt field would silently fall back to its default); "
            f"supported: {', '.join(allowed)}. Block-specific data belongs in the "
            "'evidence' block"
        )


#: A block hook: ``(manifest, manifest_path) -> Iterable[InputFile] | None``,
#: free to add entries. A hook that reads a committed file to derive them
#: returns what it read (:class:`InputFile`), so the loader captures, freezes
#: and hashes it for the record exactly as it does a ``dut`` file; a hook
#: that reads nothing returns ``None``.
Derive = Callable[[dict, Path], "Iterable[InputFile] | None"]


def load(
    directory: str | Path,
    extra_keys: tuple[str, ...] = (),
    derive: Derive | None = None,
) -> Testbench:
    """Load a testbench manifest into a :class:`Testbench`.

    Unknown top-level manifest keys are rejected; ``extra_keys`` lets a block
    that intentionally extends the loader add to the allowed set.

    ``derive`` is that block's hook into the loader: called with the parsed
    manifest (after the unknown-key check, before any validation) to add
    generated ``analyses`` lines, ``measure`` entries and ``evidence``
    fields. Everything it adds is validated as if written in the file; the
    manifest hash and frozen copy stay those of the file. A hook that read a
    committed file to derive them returns it as an :class:`InputFile`; the
    loader keeps what it returns on ``Testbench.inputs``, frozen and hashed
    like a ``dut`` file. Their base names must differ from each other's, the
    fragment's, ``tb.json``'s and every ``dut`` file's, since all of them
    are frozen into one directory.

    Accepts the experiment directory (``sim/<slug>/``), its ``testbench/``
    subdirectory, or the ``tb.json`` path itself.
    """
    directory = Path(directory).resolve()
    if directory.is_file() and directory.name == MANIFEST_NAME:
        directory = directory.parent
    if (directory / TESTBENCH_DIRNAME / MANIFEST_NAME).is_file():
        directory = directory / TESTBENCH_DIRNAME
    manifest_path = directory / MANIFEST_NAME
    if not manifest_path.is_file():
        raise FileNotFoundError(f"no {MANIFEST_NAME} in {directory}")

    # Capture once (product#229): parsing, validation, hashes, the frozen copy
    # and the snapshot all use these bytes, so a concurrent edit of the live
    # files cannot make them disagree.
    manifest_bytes = manifest_path.read_bytes()
    try:
        manifest = load_strict(manifest_bytes.decode("utf-8"))
    except ValueError as exc:
        raise ValueError(f"{manifest_path}: {exc}") from exc
    if not isinstance(manifest, dict):
        raise ValueError(f"{manifest_path}: manifest must be a JSON object")
    _check_manifest_keys(manifest, manifest_path, tuple(extra_keys))
    inputs: tuple[InputFile, ...] = ()
    if derive is not None:
        inputs = tuple(derive(manifest, manifest_path) or ())
    nominal_supply_v, supply_tolerance, temperatures_c = _pvt_axes(manifest, manifest_path)
    params = _manifest_params(manifest, manifest_path)
    sweep = _manifest_sweep(manifest, manifest_path, params)
    analyses = _manifest_string_array(manifest, manifest_path, "analyses", ("op",), False)
    options = _manifest_string_array(manifest, manifest_path, "options", (), True)
    dut = _manifest_dut(manifest, manifest_path)

    netlist = directory / _require(manifest, "netlist", manifest_path)
    if not netlist.is_file():
        raise FileNotFoundError(f"{manifest_path}: netlist {netlist} does not exist")
    netlist_bytes = netlist.read_bytes()
    if any(p.name == netlist.name for p in dut):
        raise ValueError(
            f"{manifest_path}: netlist fragment {netlist.name} and a 'dut' entry share a "
            "file name; DUT files are frozen beside the fragment, so the names must differ"
        )
    dut_bytes = tuple(p.read_bytes() for p in dut)
    input_names = [source.path.name for source in inputs]
    if len(set(input_names)) != len(input_names) or set(input_names) & {
        netlist.name, MANIFEST_NAME, *(p.name for p in dut),
    }:
        raise ValueError(
            f"{manifest_path}: the files the derive hook read share a file name with each "
            "other, the fragment, a 'dut' entry or "
            f"{MANIFEST_NAME} ({', '.join(sorted(input_names))}); they are frozen beside "
            "them all, so their names must differ"
        )

    raw_measure = _require(manifest, "measure", manifest_path)
    if not isinstance(raw_measure, dict):
        raise ValueError(
            f"{manifest_path}: 'measure' must be a JSON object mapping measurement "
            f"names to ngspice expressions, got {type(raw_measure).__name__}"
        )
    measure = dict(raw_measure)
    if not measure:
        raise ValueError(f"{manifest_path}: 'measure' must define at least one measurement")
    for key, expr in measure.items():
        if not key.replace("_", "").isalnum():
            raise ValueError(
                f"{manifest_path}: measurement name {key!r} must be alphanumeric/underscore "
                "(it becomes an ngspice vector name)"
            )
        if key != key.lower():
            # ngspice folds vector names to lower case, so an upper-case
            # measurement name is printed back lower-cased and the runner's
            # exact-name match never finds it -- refuse at load time instead
            # of discovering it after the whole grid has already run.
            raise ValueError(
                f"{manifest_path}: measurement name {key!r} must be lower case "
                "(ngspice folds vector names)"
            )
        if not isinstance(expr, str) or not expr.strip():
            raise ValueError(
                f"{manifest_path}: measurement {key!r} must map to a non-blank "
                f"expression string, got {type(expr).__name__} {expr!r}"
            )

    raw_checks = manifest.get("checks", {})
    if not isinstance(raw_checks, dict):
        raise ValueError(
            f"{manifest_path}: 'checks' must be a JSON object mapping measurement "
            f"names to limit objects, got {type(raw_checks).__name__}"
        )
    checks = dict(raw_checks)
    _validate_checks(checks, measure, manifest_path)

    extensions = evidence_mod.from_manifest(manifest.get("evidence", {}))
    extensions.validate()
    if not extensions.is_characterization:
        _require_executable_limits(checks, manifest_path)

    netlist_provenance = str(manifest.get("netlist_provenance", "schematic"))
    if not valid_netlist_provenance(netlist_provenance):
        raise ValueError(f"{manifest_path}: {PROVENANCE_RULE}; got {netlist_provenance!r}")

    tb = Testbench(
        directory=directory,
        name=manifest.get("name", directory.parent.name),
        netlist=netlist,
        description=manifest.get("description", ""),
        claim=manifest.get("claim", ""),
        netlist_provenance=netlist_provenance,
        nominal_supply_v=nominal_supply_v,
        supply_tolerance=supply_tolerance,
        temperatures_c=temperatures_c,
        corners=_manifest_corners(manifest, manifest_path),
        analyses=analyses,
        measure=measure,
        params=params,
        checks=checks,
        options=options,
        evidence=extensions,
        dut=dut,
        sweep=sweep,
        manifest_bytes=manifest_bytes,
        netlist_bytes=netlist_bytes,
        dut_bytes=dut_bytes,
        inputs=inputs,
    )
    validate_netlist(tb)
    return tb


def merge_generated(
    manifest: dict,
    key: str,
    generated: dict,
    path: Path,
    error_cls: type[Exception],
    clash_message: str,
) -> dict | None:
    """Merge the entries a ``derive`` hook ``generated`` into the manifest's
    ``key`` map -- ``measure``, ``checks`` or ``evidence`` -- in place, and
    return the merged map.

    The entries the manifest declares stay ahead of the generated ones; an
    absent or ``null`` map starts empty. A name the manifest declares that
    the hook also generates is refused with ``error_cls``, raised as
    ``"{path}: '{key}' "`` followed by ``clash_message`` -- a
    :meth:`str.format` template whose ``{key}`` is the map's name and
    ``{clash}`` the clashing names, sorted -- so each hook keeps its own
    exception class and wording.

    A manifest that states something else under ``key`` (a pair array in
    place of an object) is left as it is and ``None`` is returned: the
    core's own validation reports the bad shape with its wording once the
    hook has returned.

    The return value is the map at ``manifest[key]``, for a hook that adds
    to the declared entries on top of the merge (the oscillator's ``notes``).
    """
    declared = manifest.get(key)
    declared = {} if declared is None else declared
    if not isinstance(declared, dict):
        return None
    clash = sorted(set(declared) & set(generated))
    if clash:
        message = clash_message.format(key=key, clash=", ".join(clash))
        raise error_cls(f"{path}: '{key}' {message}")
    manifest[key] = {**declared, **generated}
    return manifest[key]


def _write_frozen(path: Path, data: bytes) -> None:
    """Exclusively create ``path`` with ``data``, verify it, make it read-only."""
    with open(path, "xb") as fh:
        fh.write(data)
    if hashlib.sha256(path.read_bytes()).digest() != hashlib.sha256(data).digest():
        raise OSError(f"{path}: frozen copy does not match the captured bytes")
    try:  # best effort; not every platform/filesystem honours it
        os.chmod(path, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    except OSError:
        pass


def freeze(tb: Testbench, directory: str | Path) -> Path:
    """Write the captured manifest, netlist fragment, DUT files and the
    ``derive`` hook's input files into ``directory`` (created if missing;
    files are created exclusively, never overwritten) and point ``tb`` at
    the frozen manifest, fragment and DUT copies: every deck composed
    afterwards includes those, so editing the original files mid-run changes
    nothing. The input files are not composed into any deck; they are frozen
    so the manifest beside them, which names them by repository path, points
    inside the bundle too.

    Call before launching any point. A recorded run freezes into its reserved
    evidence bundle (``corners/<record-id>/frozen/``); a disposable run into
    its scratch workspace. Returns the directory (absolute). Raises OSError
    on failure.
    """
    out = Path(os.path.abspath(directory))
    out.mkdir(parents=True, exist_ok=True)
    netlist_dst = out / tb.netlist.name
    manifest_dst = out / MANIFEST_NAME
    if netlist_dst == manifest_dst:  # a fragment literally named tb.json
        raise OSError(f"{tb.netlist}: fragment name collides with {MANIFEST_NAME}")
    dut_dst = tuple(out / path.name for path in tb.dut)
    input_dst = tuple(out / source.path.name for source in tb.inputs)
    taken = {manifest_dst, netlist_dst, *dut_dst, *input_dst}
    if len(taken) != 2 + len(dut_dst) + len(input_dst):
        raise OSError(
            f"{tb.netlist}: the fragment, a DUT file, a derive-hook input file or "
            f"{MANIFEST_NAME} share a file name; frozen copies of one run live in a "
            "single directory"
        )
    _write_frozen(manifest_dst, tb.captured_manifest())
    _write_frozen(netlist_dst, tb.captured_netlist())
    for dst, data in zip(dut_dst, tb.captured_dut(), strict=True):
        _write_frozen(dst, data)
    for dst, source in zip(input_dst, tb.inputs, strict=True):
        _write_frozen(dst, source.data)
    tb.frozen_manifest = manifest_dst
    tb.frozen_netlist = netlist_dst
    tb.frozen_dut = dut_dst
    tb.frozen_inputs = input_dst
    return out


def _forbidden_directive_problems(text: str) -> list[str]:
    """``"  line N: <card>"`` for every card in ``text`` the harness owns.

    Directives are matched by the spellings ngspice honors
    (:func:`directive_kind`), in any letter case: ``.inc`` is ``.include``,
    ``.library`` is ``.lib``, ``.temperature`` is ``.temp``. The legal
    subcircuit terminators ``.ends`` / ``.eom`` are not ``.end``.
    """
    problems: list[str] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line.startswith("."):
            continue
        if directive_kind(line.split()[0]) in FORBIDDEN_DIRECTIVES:
            problems.append(f"  line {lineno}: {line}")
    return problems


def validate_netlist(tb: Testbench) -> None:
    """Reject fragments (and DUT files) that try to own what the harness owns.

    Catching this here is much friendlier than debugging a duplicated
    ``.end`` or a hardcoded ``.temp 27`` that silently pins every corner to
    room temperature. The same goes for a top-level ``.param`` assignment
    to a reserved PVT name (see :func:`validate_fragment_param_ownership`
    for the scope rule): load runs this before anything is frozen,
    reserved or launched.

    A ``dut`` file is held to the same discipline, for the same reasons and
    one more: it is frozen beside the fragment, so a relative ``.include``
    inside it would resolve against whichever directory ngspice happens to
    run in. A DUT that needs another file names it in its own ``dut`` entry.

    The same call refuses a swept parameter that the fragment or a DUT file
    assigns at its top level (:func:`swept_param_redefinitions`).
    """
    what = (
        f"netlist fragments must not contain {', '.join(FORBIDDEN_DIRECTIVES)} "
        "(in any spelling ngspice accepts, e.g. .inc, .library, .temperature) -- "
        "the harness supplies the models, corner libs, temperature and control block"
    )
    problems = _forbidden_directive_problems(
        tb.captured_netlist().decode("utf-8")  # the captured bytes, not the live file
    )
    if problems:
        raise ValueError(f"{tb.netlist}: {what}:\n" + "\n".join(problems))
    validate_fragment_param_ownership(tb)
    for path, data in zip(tb.dut, tb.captured_dut(), strict=True):
        text = data.decode("utf-8")
        problems = _forbidden_directive_problems(text)
        reserved = reserved_fragment_param_assignments(text)
        if problems or reserved:
            lines = problems + [f"  line {line}: assigns {name!r}" for line, name in reserved]
            raise ValueError(
                f"{tb.netlist}: dut {path.name!r}: {what}, must stay self-contained "
                "(a frozen copy has no neighbours to include), and must not assign the "
                f"harness-owned PVT parameters ({', '.join(RESERVED_PVT_PARAMS)}) at the "
                "top level:\n" + "\n".join(lines)
            )
    # A swept parameter that the fragment or a DUT re-assigns at its top
    # level would silently win over the harness's line (see
    # swept_param_redefinitions).
    redefined = swept_param_redefinitions(tb)
    if redefined:
        raise ValueError(
            f"{tb.netlist}: a swept parameter is also assigned at the top level of:\n"
            + "\n".join(f"  {where}: line {line}: assigns {name!r}" for where, line, name in redefined)
            + "\nThe harness composes a swept parameter's .param line ahead of the DUT includes "
            "and the fragment, and ngspice honours the last top-level assignment, so every "
            "level of the sweep would silently simulate the assigned value. Name the sweep "
            "axis, or the DUT parameter, something else."
        )


def discover(root: str | Path) -> list[Path]:
    """Every experiment directory under ``root`` that owns a testbench.

    Looks for ``<root>/<experiment-slug>/testbench/tb.json`` and returns the
    ``<experiment-slug>`` directories, sorted.
    """
    root = Path(root)
    return sorted(
        p.parent.parent for p in root.glob(f"*/{TESTBENCH_DIRNAME}/{MANIFEST_NAME}")
    )
