# Work Log

Chronological record of merged PRs and closed issues, maintained by the Guide role.

<!-- Maintained automatically by the Guide triage agent. Entries are appended from the forge's merged-PR and closed-issue history. -->

## Archives

None yet.

## Entries

### 2026-12-07

- **PR #30**: refactor(sim): share one stress device table per DUT across benches
- **Issue #6** (closed): Maximum oscillation frequency across transistor, resistor and temperature corners
- **Issue #10** (closed): Start-up without the kick source, at every corner

### 2026-12-06

- **PR #25**: refactor(sim): merge generated manifest entries through one helper
- **PR #23**: feat(sim): record the maximum oscillation frequency at every corner on both netlists
- **Issue #24** (closed): Consolidate manifest-merge logic duplicated across bench derive hooks
- **PR #21**: feat(sim): record start-up without the kick at every corner and the points that do not start
- **PR #11**: Point the README at the real opening issues and drop the duplicate upstream licence file

### 2026-12-05

- **PR #19**: feat(sim): reproduce the upstream typical-corner VCO point in ngspice over load code and tail current
- **PR #17**: chore(ci): run the sim/tests suite in the netlist check
- **Issue #16** (closed): CI does not run the sim/ harness test suite
- **Issue #5** (closed): Reproduce the upstream typical-corner frequency point in ngspice
- **PR #15**: feat(sim): add whole-transient device-stress benches and 3.63 V corner evidence
- **PR #14**: docs(spec): propose the target spec with per-row decision records
- **PR #13**: feat(sim): resistor-corner matrix and zero-crossing oscillator benches
- **PR #12**: feat: export upstream VCO netlists for ngspice with a staleness check
- **PR #1**: chore: install Repo Skills v0.27.9
- **Issue #9** (closed): Device-stress check on every node, transients included
- **Issue #3** (closed): Harness bootstrap: oscillator benches and the resistor-corner matrix
- **Issue #4** (closed): Export an ngspice netlist of the upstream schematic, reproducibly
