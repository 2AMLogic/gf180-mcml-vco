# DR-003: Temperature envelope and corner set

- **Status: proposed**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 2, Temperature; the corner set that rows 3, 4 and 5 are checked over

## Context

The draft sets −40 °C to 125 °C. No result of this repo exists for the
oscillator at any temperature. The open question for this row is not the
number but how it is checked: a range cannot be simulated at every point, so
the row has to say where evidence is taken and what it claims between those
points. The same question decides the corner set every other row is checked
over.

## Decision

1. Row 2 stands as drafted: −40 °C to 125 °C.
2. Evidence temperatures: −40, 25 and 125 °C. A row holds over the envelope
   only if it holds at −40 °C and at 125 °C.
3. Nothing is claimed for temperatures between those three points. A
   dependence that is not monotonic between two of them would not be seen.
4. 25 °C is the middle point because it is the temperature of the upstream
   author's typical-corner result, so the reproduction (#5) compares like
   with like. The simulation harness uses it (`sim/README.md`); the generic
   core's default middle point, 27 °C, is not used.
5. Corner set: every crossing of MOS process {tt, ss, ff, sf, fs} × resistor
   {typical, min, max} × temperature {−40, 25, 125} °C × supply {2.97, 3.3,
   3.63} V, which is 135 points, the matrix the simulation harness runs
   (`sim/README.md`). The resistor corners are the PDK library's `res_ff`
   (800 Ω/sq) and `res_ss` (1200 Ω/sq) sections. These are the PDK's corner
   sections, not a statistical sample. No Monte Carlo row is set.
6. The devices' documented operating range is to be read when #9 records
   the PDK documentation's ratings. If it is narrower than this row, the row
   narrows through a superseding record; it is not left wider than the
   devices are documented for.

## Evidence recorded

The harness's self-test record
`sim/reference-oscillator/records/20261205-093221-52dcccf.md` (landed in
#13; main `a3aa7a0`, 2026-12-05) ran the full 135-point matrix on an ideal
source of known frequency and passed at every point. That evidences the
matrix and the measurement. It is not a result on the oscillator, and it
does not evidence this row: the row is evidenced when the oscillator's own
records hold at −40 °C and at 125 °C.

## Alternatives considered

- **Evidence at the two ends only.** Not chosen. The only existing result,
  the upstream author's, is at 25 °C; without a point there the port from
  Xyce to ngspice has nothing to compare against.
- **27 °C as the middle point**, the harness default. Not chosen, for the
  same reason.
- **A Monte Carlo row.** Not chosen. The draft has none, the corner matrix
  is deterministic, and no bench here runs a statistical sample.
- **A narrower range**, to make the rows easier to meet. Not chosen. No
  requirement in this repo derives a different envelope, and narrowing one
  to make results pass is what the repository's rules forbid.

## Consequences

- Every corner run that supports a row states its resistor corner and supply
  as well as its MOS corner and temperature. A result at 27 °C does not
  support a row.
- #9 gets one more thing to record: the documented operating range, beside
  the voltage ratings.
