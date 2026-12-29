# DR-010: No period-jitter or phase-noise row

- **Status: RATIFIED**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: none. This record decides what the table leaves out.

## Context

The draft table has no period-jitter or phase-noise row, and the README says
no such claim is made until a bench measures it. Issue #2 asks for the
decision to be made with reasons.

The block's purpose is a quadrature clock source for multi-gigabit serial
links, and for such a source jitter is a primary figure of merit. So the
question is a real one, and the absence should be a recorded decision rather
than an omission. No bench in this repo measures either quantity, and no
issue builds one (main `a3aa7a0`, 2026-12-05).

## Decision

This specification sets no period-jitter row and no phase-noise row. A later
record adds one when three things exist:

1. **A bench that measures the quantity, with the variance of its method
   recorded.** The natural first quantity is per-cycle period jitter, taken
   from the same zero crossings the frequency measurement already detects.
   Phase noise at an offset needs a spectral estimator with a stated window
   and its own variance. ngspice has no periodic steady-state or periodic
   noise analysis, so either is a transient-based method that has to be
   characterized before it grades anything.
2. **A first measurement across corners**, so that a bound is set against
   the design's real magnitude and not against a guess.
3. **A stated requirement** from whatever consumes the clock, an
   integrated-jitter or phase-noise budget; or a recorded decision to set
   the bound from the measured magnitude plus a stated margin.

If the requirement of item 3 is tighter than the measurement of item 2, the
row is set at the requirement and the design falls short of it, visibly.

## Reasons

- **No derivation.** Rows 1 to 8 trace their targets to the upstream goals,
  the sampled envelope, the layout or an explicit draft choice such as
  DR-005's 1.25 GHz stretch. The upstream author states no jitter or
  phase-noise goal. A bound written now would be invented.
- **No bench.** The specification sets no bound a bench cannot check, and
  no bench here measures either quantity.
- **No definition.** A free-running oscillator's phase error grows without
  bound, so a row would first have to say what is bounded: period jitter
  over a stated number of cycles, or single-sideband phase noise at a
  stated offset. None of that is defined.
- **Not needed for what this specification settles first**: whether the core
  reaches its top frequency at the worst corner and tunes continuously.

## Alternatives considered

- **A phase-noise row with a catalogue figure**, for example −100 dBc/Hz at
  1 MHz. Not chosen. A figure copied from other oscillators is not a
  derivation, and in a binding table it would be read as a requirement.
- **A period-jitter row with no number**, to be filled in later. Not
  chosen. A row without a bound can neither pass nor fail, and the table's
  rule is that every row traces to a result or is marked not yet evidenced.
  A row without a bound could never be evidenced.
- **Set a target now, ahead of any measurement**, for the reason the other
  rows are set before their evidence: so that a result cannot tempt
  whoever writes the bound. Not chosen. The other rows have a derivation
  that does not depend on the design; a jitter row has none, so an early
  number would fix a value with nothing behind it. The same guard is kept
  in another form: item 3 makes the requirement, not the measurement, the
  arbiter of the bound.

## Consequences

- As the specification of a product this table is incomplete until the row
  exists: a consumer of the block cannot judge it for its purpose from
  these rows alone. That is accepted for now and recorded here rather than
  left implicit.
- No issue in this repo builds a jitter or phase-noise bench. The
  oscillator benches this repo's harness bootstrap copies from (`CLAUDE.md`)
  include a period-jitter bench, which is a starting point for item 1.
  Filing that issue is a decision for the operator, since it commits
  simulation time before any requirement is stated.
