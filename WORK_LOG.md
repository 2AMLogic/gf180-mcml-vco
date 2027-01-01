# Work Log

Chronological record of merged PRs and closed issues, maintained by the Guide role.

<!-- Maintained automatically by the Guide triage agent. Entries are appended from the forge's merged-PR and closed-issue history. -->

## Archives

None yet.

## Entries

### 2026-12-31

- **PR #127**: Re-centre and lay out the fingered ring; record extracted top-frequency results (row 3 still unmet)
- **PR #108**: Ratify four target-specification rows and qualify the oscillator counter
- **Issue #2** (closed): Ratify the target spec

### 2026-12-30

- **PR #117**: Remove the unused subcircuit injection hook from the sim harness
- **Issue #83** (closed): Remove the unused extra_subckts deck-injection hook from the sim harness

### 2026-12-29

- **PR #115**: test: record ff_res_min quarter-step frequency convergence
- **PR #114**: sim(max-frequency-joined): eighth-step ff_res_min record for the DR-004 check

### 2026-12-28

- **PR #68**: Attest T1 items 9 and 10 and regenerate the tier report (5/11)
- **Issue #64** (closed): Attest T1 items 9 and 10 with bound inventories and regenerate the tier report
- **PR #111**: Share corner pairing and schematic defaults across the extraction reports (Closes #110)
- **Issue #110** (closed): Share corner pairing and schematic defaults across extraction reports

### 2026-12-27

- **PR #109**: Share the PVT grid layout between the coarse-code README tables
- **PR #106**: Record the last fifty-six corners, completing the coarse-code matrix (Closes #7)
- **PR #105**: Record sixteen corners, closing the slow process's typical-resistor row and opening its low-resistor row (Part of #7)
- **PR #104**: Use one extrema selector for the coarse-code tuning reports
- **PR #103**: Record two more corners, closing the fast process's high-resistor row (Part of #7)
- **PR #101**: Record twelve corners, opening the fast process's typical- and high-resistor rows and the slow process's typical-resistor row (Part of #7)
- **PR #100**: refactor: carry point slices with batch requests instead of parsing job names
- **PR #99**: Record twenty-two corners, closing the typical process's two skewed-resistor rows (Part of #7)
- **PR #97**: refactor: validate coarse-code full-step records once per README report
- **PR #95**: refactor: share unrounded adjacent-code bounds between the tuning tables
- **PR #94**: Record ten corners, closing the slow process's row and the fast process's (Part of #7)
- **PR #92**: refactor: reuse each corner summary in the tuning diagnostic
- **PR #90**: Record four corners of the slow process's row of the coarse-code matrix (Part of #7)
- **Issue #107** (closed): Share the PVT grid layout between the coarse-code README tables
- **Issue #7** (closed): Coarse-code overlap and tuning-slope sign across corners
- **Issue #102** (closed): Use one extrema selector for the coarse-code tuning reports
- **Issue #98** (closed): Carry point slices with batch requests instead of parsing job names
- **Issue #96** (closed): Validate coarse-code full-step records once per README report
- **Issue #93** (closed): Share unrounded adjacent-code overlap and gap bounds between tuning tables
- **Issue #91** (closed): Reuse each coarse-code corner summary in the tuning diagnostic

### 2026-12-26

- **PR #89**: Share the SPICE cards matcher across the maximum-frequency tests
- **PR #87**: Record the typical process's row of the coarse-code matrix (Part of #7)
- **PR #86**: Record three typical-process corners of the coarse-code matrix (Part of #7)
- **PR #84**: fix: report frequency overlap for adjacent coarse codes
- **PR #82**: Record the coarse-code time-step check at the fast corner on a current full-step baseline (Part of #7)
- **PR #80**: feat(sim): coverage table of the coarse-code matrix and the fleet deck-time pilot (Part of #7)
- **PR #81**: feat(sim): attribute the joined layout's frequency cost to net groups (#62)
- **PR #79**: refactor(sim): remove three unused harness options
- **PR #76**: docs(sim): coarse-code fleet guidance from the first job run at a known pool
- **PR #78**: feat(sim): record the seeded NMOS mismatch run of the quadrature errors (#63)
- **Issue #88** (closed): Share the SPICE cards matcher across the maximum-frequency tests
- **Issue #62** (closed): Attribute the joined layout's frequency loss to individual nets' wiring capacitance
- **Issue #77** (closed): Remove three unused harness options: allow_unswept_axes, statistical_convention, on_result
- **Issue #63** (closed): Measure the quadrature phase error of the four outputs on the schematic and joined netlists

### 2026-12-25

- **PR #74**: fix(sim): report bad mismatch samples in the phase summary (#63)
- **PR #75**: refactor(sim, signoff): delete three unreferenced definitions (#71)
- **PR #41**: feat(sim): README corner sections from records, --retry-interrupted on batch sets, fleet job sizing
- **Issue #71** (closed): Delete three unreferenced definitions: _node_expr, SHA256_RE, SWEEP_ORDER
- **PR #70**: test(sim): add the joined netlist's time-step comparison (issue #61)
- **PR #72**: feat(sim): measure quadrature phase error on the schematic and joined netlists
- **PR #67**: Reuse finished_records from schematic_against_extracted in schematic_against_joined
- **Issue #61** (closed): Run the DR-004 half-step check on the joined extracted netlist and find a step that passes
- **Issue #65** (closed): Reuse finished_records from schematic_against_extracted in schematic_against_joined

### 2026-12-21

- **PR #59**: docs: write the roadmap

### 2026-12-17

- **PR #55**: Bump Repo Skills 0.27.9 -> 0.29.20

### 2026-12-13

- **PR #53**: chore(ci): run offline signoff tests and check in netlist-check
- **PR #51**: feat(signoff): add T1 baseline manifest and source export checks
- **Issue #52** (closed): Run the offline signoff check in CI
- **Issue #50** (closed): T1 baseline — grade the MCML oscillator from a clean checkout

### 2026-12-08

- **PR #48**: fix(layout): name the checked directory in extract_upstream.py's derived-file messages (issue #47)
- **PR #46**: feat(layout,sim): join the eight open loop nodes with via-1s and record the extracted top frequency at every corner
- **PR #44**: feat(layout,sim): extract the upstream GDS at the pinned klt, run DRC and LVS, and bench the extracted tile at every corner
- **Issue #47** (closed): extract_upstream.py --check names the default out-dir in three failure messages, not the one it checked
- **Issue #43** (closed): Join the eight open loop nodes of the upstream layout and repeat the top-frequency corners on that extracted netlist
- **Issue #8** (closed): Extract the upstream GDS and re-run the top-frequency corners with parasitics

### 2026-12-07

- **PR #40**: feat(sim): compact evidence form for per-point records (--evidence-form compact)
- **Issue #37** (closed): sim/coarse-code-continuity must take its bias from the shared vco_bias_mirrors block
- **PR #38**: fix(sim): move coarse-code-continuity onto the shared bias mirrors
- **Issue #31** (closed): Share one row builder between the two corner-table loops in report.py
- **PR #34**: refactor(sim): build the corner table's rows from one column list
- **Issue #29** (closed): Share the upstream bias mirrors through the `dut` key instead of a copy in every bench fragment
- **PR #33**: refactor(sim): share the upstream bias mirrors through one dut block
- **PR #28**: feat(sim): coarse-code lock ranges, slope-sign changes and gaps at six corners
- **Issue #27** (closed): Share one stress device table per DUT netlist instead of a copy in every bench manifest
- **Issue #32** (closed): Share one toolchain-readiness check between the sim/tests modules instead of a copy in each
- **PR #35**: refactor(sim): share one toolchain-readiness check between the test modules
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
