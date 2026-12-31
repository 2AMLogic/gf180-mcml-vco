# signoff

Analog T1 baseline signoff manifest, attestation inventories, committed
envelopes, and reproducible verification check for the `gf180-mcml-vco` block
on `gf180mcuD`.

```
signoff/
  block-manifest.json          analog klt signoff manifest (DUT revision, layout variants,
                               bound source inventory, coverage disclosure, draft spec rows,
                               evidence citations, explicit unmet items)
  item1-inventory.json         T1 item 1 attestation inventory (bound sources + derived netlists)
  item2-inventory.json         T1 item 2 attestation inventory (joined-loop GDS + generator inputs)
  item9-inventory.json         T1 item 9 attestation inventory (benches, cold starts, PDK/tool pins)
  item10-inventory.json        T1 item 10 attestation inventory (hygiene files, offline audits)
  check_bench.py               item-9 cold start: loads one bench, simulates nothing
  envelopes/
    item1.attest.json          tool-produced T1 item 1 envelope (klt signoff --attest 1)
    item2.attest.json          tool-produced T1 item 2 envelope (klt signoff --attest 2)
    item9.attest.json          tool-produced T1 item 9 envelope (klt signoff --attest 9)
    item10.attest.json         tool-produced T1 item 10 envelope (klt signoff --attest 10)
  tier-report.json             committed machine-readable T1-T4 verdict (klt signoff --manifest)
  check_signoff.py             offline and pinned-klt verification runner
  tests/test_signoff.py        unit, tamper-detection, and pinned-klt integration tests
```

## DUT revision and layout variants

- **Block / kind**: `gf180-mcml-vco` (`analog`)
- **DUT revision**: `gf180-mcml-vco/joined-loop-nodes-r1` (design baseline
  commit `f439b2f9946d637d7b261e2a51972524aa4c548b`, PDK `gf180mcuD` at
  `open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`)
- **Upstream source**: `https://github.com/namibj/tt_gf-0p3_mcml` @
  `0afdfee092d921fd1e6c776b8b5be3b28ba95abc` (vendored unmodified under
  `upstream/`)

Two schematic netlists are derived reproducibly from `upstream/xschem/` by
`design/export_netlist.py`:

| Netlist | SHA-256 | Role |
|---|---|---|
| `design/netlist/vco_core_pfet_fingers.spice` | `01262fca…1def86e` | Upstream schematic as drawn (5-bit switched PMOS coarse-tuning fingers; no matching layout yet) |
| `design/netlist/vco_core_supply_load.spice` | `21be6a30…6c91d8` | Loop load resistors tied straight to `VDD` without PMOS fingers; schematic counterpart to the layout topology |

Two GDS layouts exist in this repository and are tracked separately in
`signoff/block-manifest.json`:

| Variant | GDS path | SHA-256 | Status |
|---|---|---|---|
| **Original upstream layout** (vendored, read-only) | `upstream/gds/tt_um_mcml_vco.gds` | `07386137…08b52d` | 8 open metal-1 loop-node islands under `out_n`/`out_p`; DRC clean on 61 checked rules, LVS mismatch (46 findings, 40 errors); extracted netlist fails to sustain oscillation at all 135 corners (`sim/max-frequency-extracted/`) |
| **Joined-loop variant** (active graded DUT, issue #43) | `layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds` | `d821e68c…c6cdbd` | Copy of upstream GDS with 2 via-1 squares added in `vco_core_segment` (8 across 4 instances) via `layout/join_loop_nodes.py` (`vias.json`). DRC clean on 61 checked rules; LVS mismatch (14 findings, 8 errors: doubled bias mirrors and tied-off devices); supply-load topology without PMOS fingers |

## Reproducible invocations (clean checkout)

Run from the repository root using the repository-pinned `klayout-tools==0.10.0`
release (pinned in `.github/workflows/netlist-reexport.yml` for `klt netlist`,
with `klayout==0.30.13` matching `klayout_version_expected`; no host tool
installed):

```bash
# 1. Grade the block manifest directly with the repo-pinned klt (exits 3: tier=null, 5/11 T1 met)
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --manifest signoff/block-manifest.json --format json

# 2. Verify the committed tier-report.json reproduces with zero drift (exits 0)
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --manifest signoff/block-manifest.json --check signoff/tier-report.json --format json

# 3. Verify T1 items 1 (sources + live netlist re-export), 2 (joined-loop GDS), 9 (benches) and 10 (hygiene)
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --attest 1 --inventory signoff/item1-inventory.json \
  --check signoff/envelopes/item1.attest.json --format json
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --attest 2 --input layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds \
  --inventory signoff/item2-inventory.json \
  --check signoff/envelopes/item2.attest.json --format json
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --attest 9 --inventory signoff/item9-inventory.json \
  --check signoff/envelopes/item9.attest.json --format json
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --attest 10 --inventory signoff/item10-inventory.json \
  --check signoff/envelopes/item10.attest.json --format json

# 4. Single combined verification command (offline + live export regeneration + pinned klt checks)
python3 signoff/check_signoff.py --format json
python3 signoff/check_signoff.py --offline --format json

# 5. Unit, tamper-detection, and pinned-klt tests
python3 -m unittest discover -s signoff/tests -v
```

To re-mint the committed envelopes and tier report after an intentional design
or evidence change (never to mask a failing check):

```bash
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --attest 1 --inventory signoff/item1-inventory.json -o signoff/envelopes/item1.attest.json
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --attest 2 --input layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds \
  --inventory signoff/item2-inventory.json -o signoff/envelopes/item2.attest.json
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --attest 9 --inventory signoff/item9-inventory.json -o signoff/envelopes/item9.attest.json
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --attest 10 --inventory signoff/item10-inventory.json -o signoff/envelopes/item10.attest.json
uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
  --manifest signoff/block-manifest.json -o signoff/tier-report.json --format json
```

Stage new files with `git add` before grading: the manifest reads an untracked
inventory as `unverifiable_provenance`. After a re-mint, copy each envelope's
`provenance.input.content_hash` into `block-manifest.json`, then grade.

## What the item-9 and item-10 envelopes attest

**Item 9 only validates.** Each bench's cold start (`check_bench.py`) loads its
manifest, netlist fragment, `dut` files and device table through the harness. It
runs no simulation and needs no PDK, ngspice or klt. The `documented_argv`
beside it in `item9-inventory.json` (run from `sim/`) is the reproducing
command for the active manifest. The envelope records these commands. The
committed measurements describe their own simulation settings.

- They cover each bench's manifest grid and are not in general the invocations
  behind the committed records, which were taken in slices or corner by corner.
- For `coarse-code-continuity` the argv selects `ss_res_max`, −40 °C and
  2.97 V, one of the 135 corners.
- Each quadrature and `reference-four-phase` argv is the typical-point run
  (`tt`, 25 C, 3.30 V). The records at the worst sampled top-frequency
  corner, the halved-step records and the remaining mismatch records are
  listed in
  [`sim/quadrature-supply-load/README.md`](../sim/quadrature-supply-load/README.md).
- Bound: each `tb.json`, the netlists in its `testbench/` directory, and
  `check_bench.py`. **Not** bound: `sim/harness/` (so harness edits do not make
  item 9 stale, and a changed measurement method is not detected here) and the
  DUT netlists and device tables outside `sim/*/testbench/`.
- A new bench, or a new file in a `testbench/` directory, fails
  `check_signoff.py` and `signoff/tests` until it is listed and re-attested.
- The spec row 6 (quadrature, #63) benches are characterizations: no bound
  exists on phase error, so none of them is a pass of that row. Row 8 (area) has
  no bench or measurement.

**Item 10** binds `spec/target-spec.md`, `LICENSE` and
`.github/workflows/netlist-check.yml` by content, so editing any of them makes
the envelope stale. `README.md` and `sim/README.md` carry living status, so they
are bound **presence-only**: the envelope shows that they exist and certifies
nothing about what they say. Its audit commands are offline (the harness tests
run with the PDK hidden, so PDK-backed tests are skipped).

Re-attesting item 10 is the repository owner's sign-off: a PR that changes its
envelope needs the owner's review, approval and merge. Do not re-mint it only to
turn a red check green.

## Baseline T1 grading summary

[`tier-report.json`](tier-report.json) records **`tier: null`** with `5/11`
T1 items met and exit status `3`. The item 5 baseline uses the
[draft specification at commit `d2ae004f`](https://github.com/2AMLogic/gf180-mcml-vco/blob/d2ae004f35ab63749cfa9a8e8c82885191eaf126/spec/target-spec.md).
That file has SHA-256
`8877f049be7659d4a32f1194a7dd21c3950409c6fc9e7b98793e4e28537668a0`,
as pinned in [`block-manifest.json`](block-manifest.json). Item 10 binds the
[current specification](../spec/target-spec.md) as a repository artifact.

| Tier / Item | Title | Status | Reason | Basis / Gap |
|---|---|---|---|---|
| T1 #1 | Design sources | `met` | — | `envelopes/item1.attest.json`: 9 bound members (6 sources, 2 derived netlists, inventory), byte-for-byte export regeneration via `design/export_netlist.py --check --require-tools` |
| T1 #2 | Layout | `met` | — | `envelopes/item2.attest.json`: joined-loop GDS (`tt_um_mcml_vco_joined.gds`), bound to `upstream/gds/tt_um_mcml_vco.gds`, `layout/join_loop_nodes.py`, and `vias.json`; verified by `layout/join_loop_nodes.py --check --offline` |
| T1 #3 | DRC clean | `met` | — | `layout/joined-loop-nodes/20261208T212439Z-046ba74.tt_um_mcml_vco.drc.json` (`status: clean`, 0 violations over 61 checked rules; `require_coverage_disclosure: true` verified all 4 rule-free layers `0/0`, `34/10`, `36/10`, `46/10`, 65 skipped rules, and 19 deck chapters; 210 unmodeled rules remain outside the curated deck) |
| T1 #4 | LVS clean | `unmet` | `check_failed` | `layout/joined-loop-nodes/20261208T212439Z-046ba74.tt_um_mcml_vco.lvs.json` (`status: mismatch`, 14 findings, 8 errors: doubled on-chip bias mirrors and tied-off devices); zero credit |
| T1 #5 | Full corner verification vs a ratified spec | `unmet` | `partial_coverage` | The graded draft carries `ratified: false` for all 9 rows, with partial coverage of tuning rows 4–5 and no `klt sim` JSON envelopes |
| T1 #6 | Statistical claims carry Monte Carlo evidence | `unmet` | `no_evidence` | No `klt yield` Monte Carlo campaign exists yet |
| T1 #7 | Post-layout verification | `unmet` | `evidence_not_klt_native` | Disclosed `sim/max-frequency-joined/README.md` (zero credit); the joined-loop sweep measured a frequency shortfall for the supply-load layout and supplies no `klt pex` verification envelope |
| T1 #8 | Characterization report | `unmet` | `no_evidence` | No T1 characterization report envelope in the baseline |
| T1 #9 | Testbenches shipped | `met` | — | `envelopes/item9.attest.json`: all 15 benches under `sim/`, PDK/tool pins; cold starts load and validate only, no simulation |
| T1 #10 | Repo hygiene | `met` | — | `envelopes/item10.attest.json`: README and `sim/README.md` (presence only), spec table, license, offline CI workflow, 5 offline audit commands |
| T1 #11 | Power delivery (structural) | `unmet` | `no_evidence` | No `klt erc` / structural power-delivery signoff envelope yet |
| T2–T4 | Commercial / silicon / production | `unmet` | `tier_not_supported` | Outside open-source T1 scope |

## Measurements in the draft baseline

The baseline uses provisional measurements against the proposed draft.

- **Joined-loop extracted worst-corner frequency (draft row 3 shortfall)**: on
  the extracted joined-loop supply-load netlist
  (`layout/joined-loop-nodes/tt_um_mcml_vco.extracted.spice`, 277 R / 37 C /
  17 cc, no switched PMOS load fingers), at transistor corner `ss`, resistor
  corner `res_max` (`res_ss`), temperature `−40 °C`, supply `2.97 V`, and tail
  current `2580.32 µA`, the ring sustains oscillation at **`1.9283 GHz`** with
  `1.034 V` differential take-off amplitude, measured from 10 averaged rising
  zero-crossing periods after `20 ns` (amplitude over `20–40 ns`) with a
  `2.403846153 ps` maximum time step to `41 ns`. The sampled top passes
  the stress checks performed on 68 extracted devices
  (`sim/max-frequency-joined/records/20261208-221428-2376173.md`).
  Gate-to-bulk voltage and source-to-body forward bias remain to be checked.
  The sampled top is `651.1 MHz` (`25.24 %`) below the draft target.
- **Coarse-code tuning continuity and slope (draft rows 4 and 5)**: all 135
  corners are recorded for the [fingered schematic](../sim/coarse-code-continuity/README.md)
  under the provisional counting rule. They earn no T1 verification credit.

## Remaining failures and reproducers

1. **T1 #4 LVS mismatch (8 errors on joined-loop GDS)**:
   - Cause: doubled on-chip bias mirrors (`100 µm` vs `50 µm`, `10 µm` vs `5 µm`)
     and tied-off devices in the upstream tile wrapper; requires a new layout of
     this repository's own design.
   - Reproducer:
     ```bash
     python3 layout/extract_upstream.py --check \
       --gds layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds \
       --out-dir layout/joined-loop-nodes
     ```
2. **T1 #5 and #7 lack graded verification envelopes in this baseline**
   - Reproducers:
     ```bash
     python3 sim/max-frequency-joined/diagnostics/schematic_against_joined.py
     uvx --with klayout==0.30.13 --from "klayout-tools==0.10.0" klt signoff \
       --manifest signoff/block-manifest.json --format text --no-color
     ```
3. **T1 #6, #8, #11 missing evidence**: no `klt yield`, item-8 or `klt erc`
   envelopes exist yet; each stays `unmet` with
   zero credit until produced and bound.

## Toolchain pin provenance

Existing repository tool pins are unchanged:

- **Signoff grading and `klt netlist` export**: `klayout-tools==0.10.0`
  (pinned in `.github/workflows/netlist-reexport.yml`, `KLT_VERSION: "0.10.0"`,
  run with `klayout==0.30.13`).
- **Layout DRC / extract / LVS reports**: `klayout-tools==0.9.2` at commit
  `046ba74652fc096bd97071fc3237f7159dd40183` with `klayout==0.30.12` (pinned in
  `layout/toolchain.json`), which produced the committed DRC/extract/PEX/LVS
  reports under `layout/upstream-extraction/` and `layout/joined-loop-nodes/`.
- **Simulation harness**: `open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`,
  `ngspice >= 47`, `python >= 3.10` (`sim/toolchain.json`).
