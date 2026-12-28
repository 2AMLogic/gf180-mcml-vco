# Roadmap

This repository is an open-source canary block: a two-stage MCML ring VCO with
quadrature outputs on gf180mcuD, started from the vendored `tt_um_mcml_vco`
design and verified by AI agents through xschem, ngspice and klayout-tools
([`README.md`](README.md)). The question it exists to answer first is whether
that core reaches its target top frequency, at least 2.5794 GHz, at the slowest
process, resistor and temperature corner with layout parasitics included, and
tunes continuously downward from there
([`spec/target-spec.md`](spec/target-spec.md) rows 3 to 5). The deliverable it
is driving toward is a ratified target specification (#2) with every row
answered by a recorded result, graded through `klt signoff`
([`signoff/README.md`](signoff/README.md)).

Status as of 2026-12-21, `main` @ `9d526308`. This file orders the work. It is
not evidence and makes no claim of its own: the evidence of record is the
append-only records under [`sim/`](sim/README.md) and
[`layout/`](layout/README.md), the specification and decision records under
[`spec/`](spec/README.md), and [`signoff/tier-report.json`](signoff/tier-report.json).
`WORK_PLAN.md` is a generated snapshot of the tracker, not direction.

## Where it stands

The README's status fields read `Design stage: schematic-sim` and
`Area (measured, post-layout): not yet measured`. Nothing has been taped out
and nothing has been measured in silicon ([`measurements/`](measurements/README.md)
is empty).

Done and recorded on `main`:

- **Specification drafted, not ratified.** [`spec/target-spec.md`](spec/target-spec.md)
  holds rows 0 to 8 with DR-001 to DR-010, all `Status: proposed` (#2).
- **Netlists exported reproducibly** from the upstream schematic (#4), in two
  variants: with the switched PMOS coarse-tuning fingers, and with the loop
  loads tied to the supply as the upstream layout has them
  ([`design/README.md`](design/README.md)).
- **Schematic-level top frequency at all 135 corners** (#6). Slowest corner:
  2.5670 GHz with supply-tied loads (−0.5 % against the target) and 1.3183 GHz
  with the PMOS fingers (−48.9 %) ([`README.md`](README.md)).
- **Coarse-code tuning at all 135 corners** (#7). At the typical corner the
  codes' lock ranges form one unbroken interval from 2.3152 GHz down to
  0.1559 GHz; at 98 corners the two slowest codes do not meet on their rated
  ranges, 29 of those because the slowest code has no rated range at 3.63 V.
  Schematic level, so not a spec result
  ([`sim/coarse-code-continuity/`](sim/coarse-code-continuity/README.md)).
- **Device stress and start-up without the kick source** checked at schematic
  level (#9, #10).
- **The upstream GDS does not work as drawn** (#8): DRC clean on the 61 checked
  rules, but LVS reports 40 errors and the extracted netlist does not sustain
  oscillation at any corner
  ([`layout/upstream-extraction/`](layout/upstream-extraction/README.md)).
- **Joined-loop copy of the upstream GDS** (#43), this repository's first
  layout: eight via-1s added, DRC clean, oscillates at all 135 corners
  extracted, and is 23.1 % to 26.4 % slower than the schematic. Worst corner
  1.9283 GHz, −25.24 % against 2.5794 GHz
  ([`sim/max-frequency-joined/`](sim/max-frequency-joined/README.md)). The
  top-frequency row is read on an extracted netlist and is not met.
- **T1 baseline graded** (#50, #52): `tier: null`, 3 of 11 T1 items met
  (design sources, layout, DRC), checked offline in CI
  ([`signoff/README.md`](signoff/README.md)).

Not done: ratification (#2), a layout of this repository's own design, and
T1 items 4 to 11.

## Now

- **#7 Coarse-code overlap and tuning-slope sign across corners**
  (`loom:important`, closing). All 135 corners are recorded at schematic level
  ([`sim/coarse-code-continuity/`](sim/coarse-code-continuity/README.md));
  at 98 of them the two slowest codes do not meet, 29 of those because the
  slowest code has no rated lock range at 3.63 V (no point inside the ratings at
  eighteen, a single isolated one at 8 µA at eleven). The time-step check at
  one corner is recorded. Rows 4 and 5 of the specification have no other evidence.
- **PR #41**, the README and retry tooling for that staged landing, merged on
  2026-12-25.

## Next

- **#2 Ratify the target spec** (`loom:important`). Fill the Evidence cells of
  the frequency, supply and tuning rows from the recorded corner results, set
  the supply range's lower end by DR-002's rule, then open the ratifying PR:
  EE and market reviews, then the operator ratifies
  ([`CLAUDE.md`](CLAUDE.md), [`spec/README.md`](spec/README.md)). A binding
  row is not relaxed to make a result pass; a missed row stays in the table
  with its shortfall recorded.

## Later

Each of these is named in the repository as work that follows, and none has an
issue yet.

- **A layout of this repository's own design**: the ring drawn for speed, with
  the coarse-tuning fingers, "once the design has been re-centred on what the
  extracted corner results show" ([`README.md`](README.md)). It is also what
  clears T1 item 4: the joined copy's eight remaining LVS errors are the
  upstream tile's doubled bias mirrors and tied-off devices
  ([`signoff/README.md`](signoff/README.md)). The area row is reported from
  this layout (DR-009).
- **The remaining T1 evidence**, each `unmet` in
  [`signoff/README.md`](signoff/README.md): full corner verification against a
  ratified spec with `klt sim` envelopes (item 5), Monte Carlo (item 6),
  `klt pex` post-layout verification (item 7), a characterization report
  (item 8), testbench and repo-hygiene attestations (items 9, 10), structural
  power delivery (item 11).
- **Friction reports.** Wherever klayout-tools is awkward, missing a capability
  or wrong, file the gap generically on its tracker; this is standing work, not
  a milestone ([`CLAUDE.md`](CLAUDE.md)).

## Blocked and waiting

- **#2** is `loom:blocked` on #7 until the closing PR merges: the ratifying
  PR takes the tuning corner results from it.
- **#7's fleet record** is history. On 2026-12-25 all 44 recovered decks of a
  four-worker fleet job hit their 300 s timeout, and launch reservations
  exceeded the fleet's shared vCPU budget, leaving jobs `pending`
  ([klayout-tools#11029](https://github.com/2AMLogic/klayout-tools/issues/11029),
  [#11055](https://github.com/2AMLogic/klayout-tools/issues/11055)); under
  `--num-threads 1 --batch-workers 8` the other 129 corners were then
  recorded at 6.3 to 7.7 s a deck, one job of about 21 min each, capacity
  refusals costing waits and resubmissions but never a corner
  ([coarse-code bench](sim/coarse-code-continuity/README.md),
  [klayout-tools#5332](https://github.com/2AMLogic/klayout-tools/issues/5332)).
- **Silicon characterization** waits on a tape-out; none is planned in this
  repository ([`measurements/README.md`](measurements/README.md)).

## Not planned

From the README's "Deliberately not being built yet" and the specification:

- **A phase-locked loop around the oscillator.** It waits on the open-loop
  tuning range being shown across corners.
- **A jitter or phase-noise claim.** No row sets one, and none is added until a
  bench measures it with its method's variance recorded (DR-010).
- **A divider or output buffer** to bring the clock off-die. The upstream
  benches for these are not vendored.
- **Edits to `upstream/`.** It is vendored and read-only; a newer upstream
  revision arrives as a new pinned copy ([`CLAUDE.md`](CLAUDE.md)).
- **T2 to T4 signoff tiers.** Outside the open-source T1 scope
  ([`signoff/README.md`](signoff/README.md)).

## Open direction questions

1. The extracted joined-loop netlist misses the top-frequency row by 25 % at
   the worst corner, and the README says the design is to be "re-centred on
   what the extracted corner results show". No issue scopes that re-centring.
   Should it be opened now, alongside #7, or only after #2 is ratified?
2. #2 waits on #7 covering all 135 corners for rows 4 and 5, and those rows
   apply to the PMOS-finger netlist, which reads 1.3183 GHz at the slowest
   corner at schematic level. Should ratification wait for the full #7 matrix
   on that netlist, or should the rows be ratified first (a partial
   ratification is allowed by `CLAUDE.md`) so the redesign has a binding
   target?
3. Row 3 is proposed at 2.5794 GHz and is currently not met on an extracted
   netlist. Is the bound to be ratified as written, with the shortfall
   recorded against it, or is it open to change in review?
4. Is the T1 signoff tier this repository's finish line, or does the canary
   stop earlier, once the first question (does the core reach its frequency at
   the worst extracted corner) has a recorded answer?
5. The remaining 56 corners of #7 (the 135-corner matrix is about 310 MB of
   compact evidence) depend on batch capacity that did not hold on
   2026-12-08. Is the full matrix still wanted for the schematic the layout does not yet implement, or
   should the sweep be re-run on the re-centred design instead?
