# klt pin verification

One `klt drc` run, made to verify that `layout/toolchain.json` pins a
klayout-tools commit that actually runs here (issue #3). The seed commit
copied the pin from a sibling repository without running it in this one.

## The run

| | |
|---|---|
| When | 2026-12-05T08:40Z |
| `klt` commit | `046ba74652fc096bd97071fc3237f7159dd40183` (`klt` 0.9.2, tag `v0.9.2`, not dirty) |
| Install | throwaway environment: `uvx --with klayout==0.30.12 --from "klayout-tools @ git+https://github.com/2AMLogic/klayout-tools@046ba74652fc096bd97071fc3237f7159dd40183" klt ...` |
| KLayout engine | 0.30.12, the version this `klt` commit's own `uv.lock` tests against, so the report carries `klayout_version_mismatch: false` |
| Command | `klt drc --deck gf180mcu --format json -o <report> upstream/gds/tt_um_mcml_vco.gds` |
| Input | `upstream/gds/tt_um_mcml_vco.gds`, sha256 `073861376a3c61a1ee79bf2a9ca1a03a4e814f5d651ff1147825d01cec08b52d` (`upstream/SHA256SUMS`) |
| Exit status | 0 |
| Report | [`20261205T0840Z-046ba746.tt_um_mcml_vco.drc.json`](20261205T0840Z-046ba746.tt_um_mcml_vco.drc.json) |

## What it shows

- The pinned commit installs and runs to completion in this repository.
- Its `provenance` block names the pin: `klt_git_commit` is
  `046ba746...`, `klt_version` `0.9.2`.
- `drc`, the one entry in `klt_required_commands`, is in that build's command
  list (so are `extract`, `lvs` and `netlist`).
- `klayout_package_min` (`0.30`) equals the floor of that commit's own
  `pyproject.toml` (`klayout>=0.30`).

The pin therefore holds and is unchanged.

## What it does not show

- **That any layout is DRC-clean in the foundry's terms.** The report says
  `status: clean`, `violation_count: 0` over the 61 rules the curated
  `gf180mcu` deck checks. The same report lists 210 rules the deck does not
  model and 65 more that did not apply to any geometry in this stream, plus
  four stream layers without a rule. "Clean" here means no violation among
  the rules checked.
- **That this repository's layout passes.** The input is the upstream
  author's GDS, used because it is the only GDS in the repository and a
  verification run needs one.
- **That a newer `klt` would not do.** The pin is 7719 commits behind
  klayout-tools `main` as of this date. A bump should be its own change,
  recorded as a new paragraph in `layout/toolchain.json`.

A default install of this commit resolves KLayout 0.30.14 and prints a
version-mismatch warning; a report from such an install carries
`klayout_version_mismatch: true`. The committed report is from the pinned
engine so that it does not.
