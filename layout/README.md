# layout

GDS and DRC/LVS reports, driven by klayout-tools (`klt`). This repo has no
layout of its own yet; the only GDS here is the upstream author's taped-out
`upstream/gds/tt_um_mcml_vco.gds`.

[`toolchain.json`](toolchain.json) pins the `klt` build the layout flow runs
against. [`pin-verification/`](pin-verification/README.md) holds the report of
the `klt drc` run that verified the pin (issue #3): the pin names a commit that
has been run here, not one copied from a sibling repository.
