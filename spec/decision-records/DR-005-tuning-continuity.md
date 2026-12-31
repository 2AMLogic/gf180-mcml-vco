# DR-005: Tuning continuity

- **Status: proposed**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 4, Tuning

## Context

The upstream author's goal is a core that reaches 2.578125 GHz plus about
500 ppm across process, voltage and temperature and tunes continuously
downward from there. The draft states that as: adjacent coarse codes overlap
in their tail-current range at every corner, with continuity down to 1.25 GHz
as the stretch.

As drafted, the target has no lower end. Any unbroken interval under the top
frequency, however short, would satisfy it, so the row could not fail. Two
things are visible in the upstream typical-corner plot and are not measured
here: the higher load codes run nearly flat against tail current, so their
ranges are narrow, and the faster codes stop oscillating below roughly
70 µA of tail current. This repo has recorded no simulation of the
oscillator itself (main `a3aa7a0`, 2026-12-05).

## Decision

1. A coarse code contributes to tuning only on its lock range (row 5): the
   tail currents at which the oscillation is sustained and the slope keeps
   one sign. A frequency a loop cannot hold is not part of the tuning range.
2. Tuning is continuous at a corner when the frequencies reached on the lock
   ranges of all the codes that oscillate at that corner form one unbroken
   interval. A code that does not oscillate contributes nothing and is not a
   gap.
3. Target: at every corner that interval's top is the corner's top frequency
   (row 3), and the interval contains 2.578125 GHz.
4. Stretch requires the interval in item 3 to also contain 1.25 GHz at
   every corner.
5. Every numerically adjacent pair of codes with lock ranges must share
   at least one frequency on those ranges. The two codes may reach the
   frequency at different tail currents. Check pairwise overlap as well
   as the union in item 2. The union can be continuous because a third
   code bridges a gap between two adjacent codes.
6. The row applies to `vco_core_pfet_fingers`, the only committed netlist
   with coarse codes. `vco_core_supply_load`, the circuit the upstream
   layout implements, tunes by tail current alone and is not covered. The
   row names the same netlist as row 3 once a layout with the fingers
   exists; until then the results are schematic-level and are reported as
   such.
7. No numeric lower end is set for the Target beyond the nominal frequency.
   When #7 has reported each corner's unbroken interval, the lowest
   frequency reachable without a gap at the worst corner is recorded in the
   row's Evidence cell.

## Why the interval must contain the nominal frequency

The second clause of item 3 is added to the draft's wording. Without it the
row cannot fail (see Context). It is also the least the block has to do. At
a fast corner the top frequency may sit well above 2.578125 GHz, and the
block can produce its nominal frequency there only if it tunes down to it.
A loop cannot recover a frequency the oscillator cannot reach.

## Alternatives considered

- **The target as drafted, with no lower end.** Not chosen: it cannot fail.
- **Derive a larger lower end** from the spread of top frequencies across
  corners, since the tuning range has to cover the fastest corner's excess.
  The right requirement in principle, but it needs #6's top frequencies,
  which do not exist. Item 3 states exactly as much as can be stated now.
- **Make 1.25 GHz the target.** Not chosen. It is a round figure a little
  under half the nominal frequency (half is 1.289 GHz). No requirement in
  this repo derives it. It stays as the draft's stretch, and the market
  review should confirm it or replace it.

## Consequences

- Use the [coarse-code sweep](../../sim/coarse-code-continuity/README.md#how-a-corner-is-read)
  to read both the global union and each adjacent pair's shared
  frequencies. Check sustained oscillation and convergence of the slope
  signs on the extracted fingered design before grading either check.
  The nine schematic corners that pass both sampled checks remain provisional.
- If any corner's interval does not reach down to 2.578125 GHz, the block
  cannot produce its nominal frequency at that corner. That is a failure of
  this row, and a loop cannot fix it.
