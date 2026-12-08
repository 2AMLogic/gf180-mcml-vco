# layout

GDS and DRC/LVS reports, driven by klayout-tools (`klt`). This repo has no
layout of its own yet; the only GDS here is the upstream author's taped-out
`upstream/gds/tt_um_mcml_vco.gds`.

[`toolchain.json`](toolchain.json) pins the `klt` build the layout flow runs
against. [`pin-verification/`](pin-verification/README.md) holds the report of
the `klt drc` run that verified the pin (issue #3): the pin names a commit that
has been run here, not one copied from a sibling repository.

[`upstream-extraction/`](upstream-extraction/README.md) holds what that `klt`
reads out of the upstream GDS (issue #8), written by
[`extract_upstream.py`](extract_upstream.py): the DRC report, a device and
connectivity extraction with and without parasitics, the LVS report against the
supply-load netlist, and the extracted netlist renamed for ngspice, which is
the DUT of [`sim/max-frequency-extracted`](../sim/max-frequency-extracted/README.md).
[`toolchain_pin.py`](toolchain_pin.py) is the check that a `klt` build is the
pin and has the commands the flow needs; every runner under `layout/` calls
it first. **The upstream GDS is clean against the 61 rules the curated deck
checks, but it is not the schematic it is said to implement: the LVS reports
40 errors, and the extracted netlist does not oscillate.** This repository
still has no layout of its own.
