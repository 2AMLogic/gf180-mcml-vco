# layout

GDS and DRC/LVS reports, driven by klayout-tools (`klt`). Two GDS files are
read here: the upstream author's taped-out `upstream/gds/tt_um_mcml_vco.gds`,
and this repository's first layout, a copy of it with the eight open loop
nodes of the ring closed ([`joined-loop-nodes/`](joined-loop-nodes/README.md)).

[`toolchain.json`](toolchain.json) pins the `klt` build the layout flow runs
against. [`pin-verification/`](pin-verification/README.md) holds the report of
the `klt drc` run that verified the pin (issue #3): the pin names a commit that
has been run here, not one copied from a sibling repository.

[`upstream-extraction/`](upstream-extraction/README.md) holds what that `klt`
reads out of the upstream GDS as drawn (issue #8), written by
[`extract_upstream.py`](extract_upstream.py): the DRC report, a device and
connectivity extraction with and without parasitics, the LVS report against the
supply-load netlist, and the extracted netlist renamed for ngspice, which is
the DUT of [`sim/max-frequency-extracted`](../sim/max-frequency-extracted/README.md).
[`joined-loop-nodes/`](joined-loop-nodes/README.md) holds the layout this
repository drew (issue #43) -- [`join_loop_nodes.py`](join_loop_nodes.py) puts
two via-1 squares into `vco_core_segment` of a copy of the upstream GDS, eight
in the layout, and records each beside the GDS -- and what the same flow
(`extract_upstream.py --gds`) reads out of it: the DRC, extraction, parasitics
and LVS reports, and the extracted netlist that is the DUT of
[`sim/max-frequency-joined`](../sim/max-frequency-joined/README.md).
[`toolchain_pin.py`](toolchain_pin.py) is the check that a `klt` build is the
pin and has the commands the flow needs; every runner under `layout/` calls
it first. **The upstream GDS is clean against the 61 rules the curated deck
checks, but it is not the schematic it is said to implement: the LVS reports
40 errors, and the extracted netlist does not oscillate.** The joined copy is
clean against the same 61 rules and is the supply-load ring as a netlist --
every stage's loads and cross-coupled pair on its drain nodes, 24 of the
schematic's 26 devices paired by LVS -- and its extracted netlist oscillates.
It is not LVS-clean: eight errors stay, the tile's doubled bias mirrors and
its tied-off devices, which the schematic does not have. A layout of this
repository's own design, without them, is still to draw.
