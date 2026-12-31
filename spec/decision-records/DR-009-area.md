# DR-009: Area

- **Status: RATIFIED**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 8, Area

## Context

The draft reports area as measured, sets no ceiling, and cites the upstream
core's 26.87 × 121.15 µm. No layout of this repo's design exists. The only
layout is the upstream one, which has no coarse-tuning fingers
(`design/README.md`).

## Decision

1. Row 8 stands as drafted: area is reported as measured, and no ceiling is
   set.
2. What is reported: the width and height of the bounding box, and the area,
   of this repo's own layout, once it is DRC-clean and LVS-matched, taken
   from this repo's committed measurement. The README's status line carries
   the same number.
3. The upstream figure is context, not this repo's measurement.

## Evidence recorded

The upstream core's size was confirmed on 2026-12-05 from the vendored GDS.
Command, run from the repository root:

    klt cells upstream/gds/tt_um_mcml_vco.gds

With klt 0.10.1.dev342+gb7ed48814506 it reports the bounding box of the
`vco_core` cell as (−15.29, −76.285) to (11.58, 44.865) µm: 26.87 µm by
121.15 µm, an area of 3255 µm². The top cell, `tt_um_mcml_vco`, is the tile
wrapper around it and is much larger (346.64 µm by 325.36 µm), so the core's
figure has to name the cell.

## Alternatives considered

- **An area ceiling.** Not chosen. No requirement derives one, and the
  layout with the fingers does not exist to measure.
- **Adopt the upstream figure as the row's value.** Not chosen. The README's
  rule is that area is this repo's own measurement of its own layout, and
  until that exists the status line reads "not yet measured".

## Consequences

- The README's `Area (measured, post-layout)` line stays at "not yet
  measured" until the layout exists.
- A layout with the coarse-tuning fingers, and whatever drives their gates
  (DR-001), needs more device area than the upstream core and is expected to
  have a larger footprint. Whether the bounding box grows, and by how much,
  depends on placement and routing and is not measured.
