# DR-002: Supply range, set from corner evidence

- **Status: proposed**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 1, Supply

## Context

The draft makes 3.3 V the nominal supply and leaves the lower bound to corner
evidence, with operation down to 2.97 V as the stretch. The upstream author
proposed mandating a supply of no less than 3.3 V.

No corner result on the oscillator exists: as of main `a3aa7a0`
(2026-12-05) `sim/` holds the simulation harness and its self-test records
on a reference source, and no record of the oscillator itself. The lower
bound therefore cannot be set now.
What can be fixed now is the rule the evidence will be read by, written
before the evidence exists so that the bound cannot be chosen to fit it.

## Decision

1. Nominal supply 3.3 V.
2. Upper end of the range: 3.63 V, which is nominal plus 10 % and the
   highest supply the benches check. It stands only if row 7 holds there; if
   row 7 fails at 3.63 V, that failure is recorded as row 7's and the range
   is left to a superseding record that can see it.
3. Lower end of the range: not yet set. When #6 and #8 have reported every
   corner at 2.97, 3.3 and 3.63 V:
   - it is 2.97 V if every corner meets rows 3, 4 and 5 at 2.97 V;
   - otherwise it is 3.3 V if every corner meets them at 3.3 V and 3.63 V;
   - otherwise the row stays unset and its Evidence cell records, per
     supply, by how much the worst corner misses.
4. This rule never changes row 3's number.
5. The stretch, operation down to 2.97 V, is met when the rule lands on
   2.97 V.

## Alternatives considered

- **Set the lower bound at 3.3 V now**, as the upstream author proposed. Not
  chosen. It gives up a tenth of the supply range with no corner result in
  hand, and it decides by proposal what the draft says evidence decides.
- **Set no rule**, and pick the bound when the results are in. Not chosen. A
  bound chosen after the results are known can be fitted to them.
- **No upper end**, reading the upstream author's "no less than 3.3 V"
  literally. Not chosen. A range without an upper end is not a range, and
  row 7 needs a highest supply to be judged at.

## Consequences

- #6 and #8 report at each of the three supplies, which #6 already plans:
  once over all supplies and once restricted to 3.3 V and above. #9 runs at
  3.63 V.
- If the rule lands on 3.3 V, the block does not work over the common
  ±10 % supply tolerance, and the README says so.
- Rows 3, 4 and 5 are checked at the supplies inside whatever range this
  rule lands on, so a narrower range makes those rows easier to meet. That
  is why the rule is fixed here and not left to the records that fill them.
