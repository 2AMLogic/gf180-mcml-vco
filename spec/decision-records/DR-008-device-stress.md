# DR-008: Device stress

- **Status: proposed**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 7, Device stress

## Context

The core uses 3.3 V devices on a 3.3 V nominal supply, and the corner matrix
takes that supply to 3.63 V. With 4 kΩ loop loads and tail currents
approaching 1 mA the single-ended swing approaches the full supply, and the
start-up kick and the fast corners can overshoot. A frequency reached by
exceeding a rating is not a result.

The ratings are the PDK's to state. None is recorded in this repo (main
`a3aa7a0`, 2026-12-05).

## Decision

1. Row 7 stands as drafted: every node inside its device's rated Vds, Vgs
   and Vdb, transients included.
2. Meaning: over the whole transient, start-up and the kick included, every
   terminal-pair voltage the PDK documentation rates for a device stays
   within that rating, in both polarities. MOSFET coverage includes
   drain-to-source, gate-to-source, gate-to-drain and gate-to-bulk
   voltages, and the source-to-body and drain-to-body junction biases.
   The switched fingers count. Check the resistor drop, terminal-to-
   substrate voltages and current against their documented limits.
3. The ratings, and the PDK document each comes from, are recorded with the
   check itself (#9). This record does not quote them. A rating copied from
   memory into a specification is not evidence.
4. Check at the highest test supply, at the fast and slow corners, and
   at every operating point behind a row 3 result. DR-002 uses the
   stress result to determine whether that supply qualifies as the
   operating range's upper end.
5. A row 3 result at an operating point with no passing row 7 record at
   that same operating point is not a result. The joined sweep's checks
   omit gate-to-bulk voltage and source-to-body forward bias. Establish
   both quantities by measurement or circuit bounds before using those
   data for row 3.

## Alternatives considered

- **Quote the ratings here.** Not chosen; see item 3.
- **A derating margin below the rating**, for example 90 % of it. Not
  chosen. The draft says inside the rated limits. A derating factor is a
  policy choice that no requirement in this repo derives. If the review
  wants one, it is a change to this row through a record.
- **Drop the 3.63 V supply point** so the question does not arise. Not
  chosen. That hides the stress instead of measuring it, and row 1's range
  would then have no top.

## Consequences

- Every record that supports a maximum-frequency claim cites a stress record
   at the same operating point. The bench that finds the top frequency and
   the bench that checks stress are run together or not at all.
- Row 7 stays proposed. The fingered schematic has measured excursions
  at every 3.63 V corner. Qualifying it requires resolving those excursions
  and demonstrating the documented terminal-pair and current limits
  throughout start-up and steady operation at each qualifying point.
  The joined supply-load results have the omissions in item 5.
