# DR-007: Outputs

- **Status: RATIFIED**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 6, Outputs

## Context

The draft names the outputs: differential quadrature, 0°/180° and 90°/270°.
It sets no amplitude, phase-error, common-mode or load bound. The structure
below is read from the vendored upstream files (`upstream/README.md`,
`upstream/info.yaml`, `upstream/xschem/vco_core_tb.sch`) at the commit
`upstream/README.md` records, `0afdfee0`, and from `design/README.md` as of
main `a3aa7a0` (2026-12-05). Nothing had been measured
at that commit.

## Decision

1. Row 6 specifies the output pairs and their nominal phases. The core provides two
   differential output pairs, 0°/180° and 90°/270°. They are nominally in
   quadrature because the two stages are identical and each lags a quarter
   period.
2. Interoperability with a consumer requires separate limits for quadrature
   phase error, differential amplitude, common-mode level and output load.
3. Amplitude is recorded with every frequency point all the same: a point
   counts as oscillating only with its sustained differential amplitude
   recorded (`target-spec.md`, Definitions).
4. The frequencies of rows 3, 4 and 5 are measured on the 0°/180° pair:
   `clk_0` and `clk_2` in the committed netlists, `ua[2]` and `ua[3]` in the
   upstream pinout.
5. The outputs are the take-off nodes, and they have a tail source of their
   own, separate from the loop tail. The exported ring takes both tails as
   gate voltages and generates no bias of its own (`design/README.md`). The
   upstream testbench's bias condition sets the take-off tail current at 0.1
   times the loop tail current. An evidence record states the take-off tail
   current it used.

## Alternatives considered

- **Amplitude, phase-error or common-mode bounds.** Not chosen. No
  requirement states them and no load is defined for the outputs to drive.
  A bound nobody derives is not set.
- **Bind the take-off tail ratio at 0.1.** Not chosen. It is the upstream
  testbench's choice, not a requirement, and the ratio trades amplitude
  against current.

## Consequences

- The quadrature relationship is a property of a symmetric two-stage ring.
  In the [100-seed schematic run](../../sim/quadrature-mismatch-supply-load/records/20261225-231346-fe4b393.md)
  at the typical corner with NMOS local mismatch enabled, the quadrature
  error had a sample mean of +0.11° and a sample standard deviation of
  1.92°. These statistics apply to the sampled schematic and bias condition.
- The evidence records give the observed swing and phase for the stated
  bias, corner and netlist. A consumer needs its own load and electrical
  limits to evaluate compatibility.
