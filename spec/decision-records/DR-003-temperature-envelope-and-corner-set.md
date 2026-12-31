# DR-003: Temperature envelope and corner set

- **Status: RATIFIED**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 2, Temperature; the corner set that rows 3, 4 and 5 are checked over

## Context

The draft sets −40 °C to 125 °C. At the original draft (2026-12-05), no
result of this repo existed for the oscillator at any temperature. The open question for this row is not the
number but how it is checked: a range cannot be simulated at every point, so
the row has to say where evidence is taken and what it claims between those
points. The same question decides the corner set every other row is checked
over.

## Decision

1. Row 2 sets −40 °C to 125 °C as the test envelope. Item 6 governs
   qualification against the documented operating ranges of the devices.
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
6. Compare the documented operating temperature ranges of the devices
   listed in DR-001 with the test envelope before using it as a qualified
   operating range. The #9 stress records give electrical limits. The
   device temperature comparison is outstanding. If the devices' common
   documented operating range is narrower than this row, the row narrows
   through a superseding record. It is not left wider than the devices are
   documented for. The superseding record requires fresh EE and market
   review under the repository's ratification process.

## Evidence recorded

The harness's self-test record
`sim/reference-oscillator/records/20261205-093221-52dcccf.md` (landed in
#13; main `a3aa7a0`, 2026-12-05) ran the full 135-point matrix on an ideal
source of known frequency and passed at every point. That evidences the
matrix and the measurement. The oscillator sweeps cited in the row's
Evidence column subsequently covered both endpoints on the schematics and
the joined extraction. These runs establish coverage of the specified
test points. Item 6 requires separate evidence.

## Alternatives considered

- **Evidence at the two ends only.** Not chosen. The only result at the
  original draft, the upstream author's, was at 25 °C; without a point there the port from
  Xyce to ngspice has nothing to compare against.
- **27 °C as the middle point**, the harness default. Not chosen, for the
  same reason.
- **A Monte Carlo row.** Not chosen. The draft specifies a deterministic temperature
  matrix. The NMOS mismatch sample cited in DR-007 characterizes
  quadrature at one temperature.
- **A narrower range**, to make the rows easier to meet. Not chosen. No
  requirement in this repo derives a different envelope, and narrowing one
  to make results pass is what the repository's rules forbid.

## Consequences

- Every corner run that supports a row states its resistor corner and supply
  as well as its MOS corner and temperature. A result at 27 °C does not
  support a row.
- The documented operating ranges are owed beside the voltage ratings and
  are tracked in [#123](https://github.com/2AMLogic/gf180-mcml-vco/issues/123).
