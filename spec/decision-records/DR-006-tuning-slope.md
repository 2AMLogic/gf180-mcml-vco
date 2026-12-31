# DR-006: Tuning slope

- **Status: proposed**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 5, Tuning slope

## Context

A loop can hold a frequency only where the tuning slope keeps one sign. On a
stretch where the sign changes, the loop's gain changes sign with it, and
the loop locks to the wrong side or hunts around the dip. In the upstream
typical-corner plot most codes dip between roughly 0.08 mA and 0.2 mA of
tail current before rising again. Nothing is measured on the oscillator in
this repo (main `a3aa7a0`, 2026-12-05).

The draft bounds the slope "over the range a loop would use" and does not
say which range that is. A row with an undefined range cannot be checked.

## Decision

1. **Lock range.** At a corner, a coarse code's lock range is a connected
   interval of tail current on which the oscillation is sustained and the
   tuning slope keeps one sign within the measurement uncertainty of
   DR-004.
2. **Row 5.** At every corner, every coarse code that oscillates has a
   rated lock range spanning a nonzero tail-current interval. A single
   sample gives no frequency difference from which to determine the
   slope. Use persistent points (DR-004 item 4) on the extracted fingered
   design. At the deciding current pairs, resolve the sign beyond the
   129 kHz frequency-difference threshold and confirm it at half the
   maximum time step. An unresolved difference cannot establish the sign.
3. **The range a loop would use** is the lock range. Outside it the slope
   may change sign. That is reported, per code and corner, as the tail
   currents where the sign changes, and is not a failure of this row.
4. **The sign is reported, not bound.** A loop is wired for whichever sign
   the design has. What it cannot tolerate is a change of sign inside the
   lock range.
5. **Continuity uses lock ranges only** (DR-005), so every frequency a loop
   can hold lies on a single-signed stretch.

## Alternatives considered

- **Monotonic over the code's whole oscillating range.** Not chosen. The
  draft says "the range a loop would use", and the dip is known from the
  upstream plot. The whole range would fail the row on a stretch the loop
  never uses.
- **Bind the sign to positive.** Not chosen. No requirement derives it.
- **Bind the slope's magnitude**, a gain range in Hz per amp. Not chosen.
  No loop gain budget exists in this repo, so no number can be derived.

## Consequences

- #7 reports, per code and corner: the lock range in tail current, the
  frequency span it covers, the slope's sign, and where outside it the sign
  changes.
- The tail-current grid must be fine enough to find a narrow lock range.
  Three points per octave, the upstream author's sweep, is too coarse where
  a code's range is narrow.
- A code that oscillates and has no rated lock range fails this row at
  that corner. The schematic sweep's inferred ranges require a
  late-window persistence check and converged slope signs to qualify.
  DR-005 uses the qualified ranges to check both the frequency union and
  adjacent pairs.
