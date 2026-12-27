# DR-012: A start-up row is owed

- **Status: RATIFIED**
- **Date**: 2026-12-27
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: none. It decides what the table leaves out for now, as DR-010
  does.

## Context

The table of absent rows in `../target-spec.md` says of start-up without a
kick: "#10's first record: a latched or non-starting operating point brings a
row and a design fix". The condition was written before any record existed.

Issue #10's records are on `main` at `8ce8718c` (2026-12-27):
`sim/startup-no-kick/README.md`, fifteen records taken 2026-12-06, one per
transistor × resistor bundle, at schematic level on `vco_core_pfet_fingers`.
Each runs three load codes (0, 16 and 30) at three tail currents (64, 128
and 1024 µA) from five starts, a supply ramp with a 1 µA asymmetry and the
four latched initial conditions: 6075 points, 1215 operating points.
The figures below are counts under those records' whole-window criterion:
at least 21 rising crossings of `clk_0 - clk_2` between 60 ns and 100 ns,
and at least 1 mV of amplitude. Twenty periods fit in 40 ns only at 500 MHz
or above, so the criterion rejects a slower signal however steady it is.
A repeat using the late-cycle rule in DR-011, or a longer window, can revise
the counts.

- 769 operating points meet the criterion from all five starts and 445 from
  none; one is marginal.
- The 445 are 46 operating points at rest, all at 64 µA, with amplitude
  below 0.25 mV, and 399 at code 30 where the output swings with 0.26 V to
  3.03 V of amplitude.
- The bench reads stage 1's separately
  biased take-off pair over 60 to 100 ns and neither stage's loop nodes, so
  it does not establish whether a point latches internally.
- Codes 0 and 16 at 128 µA and 1024 µA start from every start at every
  corner, temperature and supply, 2700 points.
- These records do not classify the 399 code-30 points as starting or not.
  At `tt`, 25 °C, 3.30 V, code 30 and 128 µA the no-kick bench counts none of
  five starts, while the coarse-code sweep records 291.9365 MHz at 0.685 V
  there under its own historical counter, with a kick
  (`sim/coarse-code-continuity/records/20261227-151219-9742cd5.md`). That
  reading does not establish persistence, and a steady signal at that rate
  would fail the 21-crossing criterion.
- Code 0 at 64 µA comes to rest at the hot corner of the matrix.

## Decision

1. The condition is triggered. It rests on the 46 operating points that come
   to rest without the kick, which is a non-starting operating point in the
   table's words. The counting floor does not explain an output below
   0.25 mV. The 445 is the number rejected by the 21-crossing criterion, not
   a count of points that do not start. Whether the other 399 start is open
   until a window long enough for the observed rates, with a check that the
   last cycles persist, has been run. The trigger rests on no claim about
   latching, which these records leave open.
2. The row is not added by this record, and the design fix is not scoped by
   it. The row comes by its own record, which has to say which operating
   points it covers, which starts, and what is measured: the rated lock
   ranges of rows 4 and 5 are the natural set, and the no-kick bench does
   not sweep them. Until that record exists the table's cell says the
   condition is triggered.
3. The finding stands as recorded. It is schematic level and is read against
   the coarse-code sweep only as the two records overlap.

## Alternatives considered

- **Add the row now, with no bound.** Not chosen, for DR-010's reason: a row
  without a bound can neither pass nor fail.
- **Add the row now, over the rated lock ranges.** Not chosen. The bench
  covers three codes at three currents, not the lock ranges, and the rule is
  no bound without a check.
- **Read the condition as not triggered**, because the at-rest points lie
  outside the range a loop would use. Not chosen. The no-kick bench has not
  been read against the lock ranges (`sim/coarse-code-continuity/`).

## Consequences

- A ratified table that owes a row. The operator decides at ratification
  whether the row is opened before or after the spec is ratified.
- The tuning sweep also provisionally infers no rated lock range for code
  30 at 29 corners (row 5).
- A later record that adds the row supersedes this one's item 2.
