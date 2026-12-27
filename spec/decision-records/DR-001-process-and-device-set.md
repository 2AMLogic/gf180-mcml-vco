# DR-001: Process and device set

- **Status: RATIFIED**
- **Date**: 2026-12-05
- **Decided by**: Builder agent, issue #2
- **Supersedes**: none
- **Row**: 0, Process and devices

## Context

The draft fixes the platform: gf180mcuD with three device models. That is
the platform of the vendored design. The upstream schematic instantiates
only those three PDK models, and the upstream layout is drawn against the
same PDK variant.

The netlist export landed in #12. As of main `a3aa7a0` (2026-12-05),
`design/netlist/` holds the two generated netlists, `vco_core_pfet_fingers`
and `vco_core_supply_load`, and `design/README.md` lists every device in
them. The survey below was run first on the vendored schematics, at the
upstream commit `upstream/README.md` records, `0afdfee0`, and then on the
exported netlists.

## Decision

1. Row 0 stands as drafted: gf180mcuD; `nfet_03v3`, `pfet_03v3`,
   `ppolyf_u_1k`. Design work in this repo stays within these three devices.
   Any other device (the 5 V or 6 V MOSFETs, another resistor, a capacitor,
   a bipolar device) is a change to this row and needs a superseding record.
2. The row covers PDK devices. Ideal elements that stand in for circuitry
   the core does not contain are listed with the netlist, not counted as
   devices (last item under Consequences).
3. The check is a survey of the exported netlists.
   `python3 design/export_netlist.py --devices` prints the device tables
   `design/README.md` pins, and the script's `--check` mode, which runs in
   CI on every pull request, fails if a netlist no longer matches what it
   records.

## Evidence recorded

Device survey of the vendored schematics, 2026-12-05. Command, run from the
repository root:

    grep '^model=' upstream/xschem/*.sch | sort | uniq -c

Output:

          8 upstream/xschem/vco_core_segment.sch:model=nfet_03v3
         10 upstream/xschem/vco_core_segment.sch:model=pfet_03v3
          4 upstream/xschem/vco_core_segment.sch:model=ppolyf_u_1k
          2 upstream/xschem/vco_core_tb.sch:model=nfet_03v3

One stage is eight `nfet_03v3`, ten `pfet_03v3` and four `ppolyf_u_1k`. The
ring is two stages, and the testbench adds two `nfet_03v3` as the inputs of
the two current mirrors: 46 PDK devices, three models, no other. The
layout's PDK variant is read from `upstream/tt_um_mcml_vco.mag`, whose
technology line is `tech gf180mcuD`.

The same survey on this repo's exported netlists, same day:

    grep -oE ' (nfet_03v3|pfet_03v3|ppolyf_u_1k) ' design/netlist/*.spice | sort | uniq -c

      8 design/netlist/vco_core_pfet_fingers.spice: nfet_03v3
     10 design/netlist/vco_core_pfet_fingers.spice: pfet_03v3
      4 design/netlist/vco_core_pfet_fingers.spice: ppolyf_u_1k
      8 design/netlist/vco_core_supply_load.spice: nfet_03v3
      4 design/netlist/vco_core_supply_load.spice: ppolyf_u_1k

Both netlists use a subset of the same three allowed models and nothing else:
the fingered one uses all three, the supply-load one has no `pfet_03v3`.
The exported ring leaves out the two mirror inputs along with the rest of
the testbench, and a bench rebuilds them (`design/README.md`). The only
other elements are the five ideal sources of the last Consequence.

## Alternatives considered

- **5 V or 6 V devices**, for headroom at the top of the supply range. Not
  chosen. The vendored design, its layout and the upstream author's result
  are all on the 3.3 V devices. Another device class is a new design, not a
  row change.
- **Leave the row out** because the platform is obvious. Not chosen. A
  specification that does not name its devices lets a later change of
  device class pass without a record.

## Consequences

- Row 7 is judged against the 3.3 V devices' ratings. If those ratings do
  not cover the supply range, the way out is a design change through a new
  record, not a quiet device swap.
- `design/README.md` lists every device, so the row stays checkable.
- **The coarse code's gate drive is not a PDK device.** Each stage of the
  upstream schematic contains five ideal voltage-controlled voltage sources
  (`E1` to `E5`), one per load-code bit, each holding its finger gates at
  the bit times the supply voltage. A layout cannot contain them. A design
  that implements the coarse tuning needs a real gate driver, or five
  control inputs, and that is a change to this row through a superseding
  record. `vco_core_supply_load`, the netlist the upstream layout
  implements, has neither the fingers nor the gate drives, so the
  difference has not mattered yet.
