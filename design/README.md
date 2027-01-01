# design

The ngspice netlists of the upstream oscillator, and the script that exports
them. There is no schematic of this repo's own here yet: the design still
lives in `upstream/xschem/`, which is vendored and read-only.

```
design/
  export_netlist.py        exports the netlists from upstream/xschem and checks them
  xschemrc                 the library path that export runs with
  netlist/                 the two generated netlists (committed, never edited by hand), their
                           hand-written stress device tables (.devices.json), and the
                           hand-written bias-mirror block beside them
  tests/                   unit tests, and the raw xschem export they run against
```

## The two netlists

`design/netlist/` holds two SPICE netlists of the two-stage MCML ring. Both
are generated files: `design/export_netlist.py` derives them from the
vendored schematic. A third file in that directory, `vco_bias_mirrors.spice`,
is not generated: see [The bias mirrors](#the-bias-mirrors).

| File | Subcircuits | Circuit |
|---|---|---|
| `vco_core_pfet_fingers.spice` | `vco_core_segment_pfet_fingers`, `vco_core_ring_pfet_fingers` | The upstream schematic as drawn: five binary-weighted PMOS fingers in series with the loop load resistor on each side of each stage |
| `vco_core_supply_load.spice` | `vco_core_segment_supply_load`, `vco_core_ring_supply_load` | The loop load resistors tied straight to `VDD`, with no PMOS fingers and no bit drives |

**`vco_core_supply_load.spice` is the variant that matches the upstream
layout.** The upstream author states that the taped-out GDS connects the loop
load resistors directly to the supply and has no PMOS fingers
([`upstream/README.md`](../upstream/README.md)), and the netlist is built to
that description. That statement is the whole basis for the match: this repo
has not extracted the GDS or compared it with the netlist, so no result of
this repo confirms it yet.

`vco_core_pfet_fingers.spice` does not match the layout. It is the schematic
as the author drew it, with the coarse-tuning fingers that the GDS does not
contain, and it is the variant to simulate wherever the question is what the
schematic does.

### The re-centred fingered netlist

`vco_core_pfet_fingers_recentred.spice` (with its `.devices.json`) is a third
netlist, written by `design/recentre_netlist.py` from the fingered export: the
same circuit with the loop and take-off loads and the switched PMOS fingers
resized for speed (issue #120). The export and `upstream/` are unchanged.
`python3 design/recentre_netlist.py --check` compares the committed files.
Its layout is [`layout/fingered-core/`](../layout/fingered-core/README.md).

The row 3 derivative separates the PMOS source and well supplies and resizes
the forward pair, feedback pair and poly loads. The corresponding schematic
and GDS can be regenerated with the [row 3 layout instructions](../layout/row3-core/).

## What a netlist contains

Each file holds only the circuit:

- the design parameters, as `.param` cards in the order the upstream
  testbench declares them;
- `vco_core_segment_<variant>`: one oscillator stage, with the ports and the
  device cards xschem emits for it;
- `vco_core_ring_<variant>`: the two-stage ring, two instances of the stage.

It carries no simulator command: only `.param`, `.subckt` and `.ends` appear.
It carries no absolute path. The upstream testbench's own elements and its
Xyce deck (`.include`, `.lib`, `.option`, `.tran`, `.measure` and `.step`) are
left out, and each file's header lists them by name.

### Using a netlist in a bench

Include one variant per deck; both files declare the same `.param` names.

```
.include design/netlist/vco_core_supply_load.spice
XVCO vdd 0 tail_bias takeoff_tail_bias clk_0 clk_1 clk_2 clk_3 vco_core_ring_supply_load
```

The ring's ports, in this order, are `VDD VSS tail_bias takeoff_tail_bias
clk_0 clk_1 clk_2 clk_3`. `VSS` is ground, the testbench's `0`. `clk_0` and
`clk_2` are the first stage's take-off pair and `clk_1` and `clk_3` the
second stage's, under the names the upstream testbench gives them. The
stages' own output nodes are internal to the ring; ngspice reaches them as
`XVCO.stage1_out_p`, `XVCO.stage1_out_n`, `XVCO.stage2_out_p` and
`XVCO.stage2_out_n`.

The ring takes `tail_bias` and `takeoff_tail_bias` as gate voltages and
generates no bias of its own. The upstream testbench produces them from
currents. It pushes `vco_tail_current` into a diode-connected `nfet_03v3`
with the W, L and nf of M5, and `vco_tail_current * vco_takeoff_ratio *
vco_takeoff_tail_adjust` into one with the W, L and nf of M8, so by geometry
each stage's tail device mirrors those currents one to one. None of them is
part of the exported ring; they are the bias mirrors of the next section.

### The bias mirrors

`design/netlist/vco_bias_mirrors.spice` holds those two devices and their two
current sources as one subcircuit, `vco_bias_mirrors`, so that every bench on
an exported ring netlist biases the ring the same way instead of carrying its
own copy of the cards. The one bench on the extracted tile
(`sim/max-frequency-extracted`) does not use it: the tile carries a
diode-connected mirror per stage behind each bias pin, and a second mirror
beside them would change the current each stage is delivered, so that bench
pushes current into the pins and names no block.
It is written by hand, once, from the committed raw export
(`design/tests/data/vco_core_tb.raw.spice`): the two device cards are the
export's own, continuation lines joined, and `sim/tests/test_bias_mirrors.py`
holds them equal.

```
.include design/netlist/vco_core_supply_load.spice
.include design/netlist/vco_bias_mirrors.spice
XB tail_bias takeoff_tail_bias vco_bias_mirrors ibias={tail_current}
XVCO vdd 0 tail_bias takeoff_tail_bias clk_0 clk_1 clk_2 clk_3 vco_core_ring_supply_load
```

The block's ports are `tail_bias` and `takeoff_tail_bias`, the ring's two
bias nodes, and its one parameter is `ibias`, the current pushed into the
loop-tail mirror; the take-off mirror takes `ibias * vco_takeoff_ratio *
vco_takeoff_tail_adjust`. The size expressions read the design parameters
the ring netlist declares. A bench names both files under its manifest's
`dut` key, the ring first, and instantiates the block with the current the
bench programs: `tail_current` where that is swept, `itail` on the
device-stress benches.

### The load code

In `vco_core_pfet_fingers.spice` the PMOS fingers are switched by five
subcircuit parameters, `vco_load_pfet_bit_0` to `vco_load_pfet_bit_4`. A bit
holds the gates of the fingers of its weight at `VSS` when it is 0, which
turns them on, and at `VDD` when it is 1, which turns them off. The defaults
are the bits of code 30, the schematic's own default, which leaves only the
two lightest fingers on.

The upstream schematic derives those bits from `vco_load_pfet_code` with `%`
and `int()` inside `.param` expressions. The export does not carry that
arithmetic into the ngspice deck. The caller computes the bits, with
`load_code_bits()` from `design/export_netlist.py`: bit *k* of the code, least
significant first.

```python
bits = export_netlist.load_code_bits(0)  # (0, 0, 0, 0, 0): every finger on
names = export_netlist.BIT_PARAMS
params = " ".join(f"{name}={bit}" for name, bit in zip(names, bits, strict=True))
```

```
XVCO vdd 0 tail_bias takeoff_tail_bias clk_0 clk_1 clk_2 clk_3 vco_core_ring_pfet_fingers <params>
```

Code 0 turns every finger on. Code 31 turns every finger off, which leaves the
loop load resistors with no path to the supply at all. The upstream sweep
stepped the code from 1 to 31 and never reached 0.

### Nodes inside a stage

| Node | What it is |
|---|---|
| `net1` | Sources of the forward and cross-coupled pairs, drain of M5: the loop tail node |
| `net2` | Sources of the take-off pair, drain of M8: the take-off tail node |
| `net3`, `net4` | Between the loop load resistors and the PMOS fingers. The supply-load variant has neither |
| `net8`, `net9`, `net5`, `net6`, `net7` | Finger gates, driven by E1 to E5 in that order |

## Devices

Every device in one stage of `vco_core_pfet_fingers.spice`, in netlist order.
The size expressions are as written in the netlist. The nominal column is
what `design/export_netlist.py` evaluates them to at the declared parameters.
`vco_core_supply_load.spice` holds the same devices except for the ten
switched fingers and the five gate drives, and with R1 and R2 wired to `VDD`
instead of `net3` and `net4`.

| Schematic | Netlist | Device | Role | Connections | Size expressions | At the nominal parameters |
|---|---|---|---|---|---|---|
| M1 | XM1 | `nfet_03v3` | forward pair, `in_p` side | D `out_n` · G `in_p` · S `net1` · B `VSS` | `W='vco_fwd_w'`, `L=0.28u`, `nf='vco_fwd_fingers'` | W = 6 µm, L = 0.28 µm, nf = 2 |
| M3 | XM3 | `nfet_03v3` | cross-coupled pair, gate on `out_p` | D `out_n` · G `out_p` · S `net1` · B `VSS` | `W='vco_fwd_w * vco_pf_ratio'`, `L=0.28u`, `nf='vco_pf_fingers'` | W = 4 µm, L = 0.28 µm, nf = 1 |
| M4 | XM4 | `nfet_03v3` | cross-coupled pair, gate on `out_n` | D `out_p` · G `out_n` · S `net1` · B `VSS` | `W='vco_fwd_w * vco_pf_ratio'`, `L=0.28u`, `nf='vco_pf_fingers'` | W = 4 µm, L = 0.28 µm, nf = 1 |
| M5 | XM5 | `nfet_03v3` | loop tail current source | D `net1` · G `tail_bias` · S `VSS` · B `VSS` | `W='vco_fwd_w * (1 + vco_pf_ratio) * vco_tail_ratio'`, `L='vco_tail_l'`, `nf='vco_tail_fingers'` | W = 50 µm, L = 1 µm, nf = 6 |
| M2 | XM2 | `nfet_03v3` | forward pair, `in_n` side | D `out_p` · G `in_n` · S `net1` · B `VSS` | `W='vco_fwd_w'`, `L=0.28u`, `nf='vco_fwd_fingers'` | W = 6 µm, L = 0.28 µm, nf = 2 |
| R1 | XR1 | `ppolyf_u_1k` | loop load, `out_n` side | `out_n` — `net3` (well `VSS`) | `r_length='vco_load_l'`, `r_width='vco_load_w'` | L = 4 µm, W = 1 µm |
| R2 | XR2 | `ppolyf_u_1k` | loop load, `out_p` side | `out_p` — `net4` (well `VSS`) | `r_length='vco_load_l'`, `r_width='vco_load_w'` | L = 4 µm, W = 1 µm |
| M6 | XM6 | `nfet_03v3` | take-off pair, gate on `out_p` | D `takeoff_out_n` · G `out_p` · S `net2` · B `VSS` | `W='vco_fwd_w * vco_takeoff_ratio'`, `L=0.28u`, `nf='vco_takeoff_fingers'` | W = 0.6 µm, L = 0.28 µm, nf = 1 |
| M7 | XM7 | `nfet_03v3` | take-off pair, gate on `out_n` | D `takeoff_out_p` · G `out_n` · S `net2` · B `VSS` | `W='vco_fwd_w * vco_takeoff_ratio'`, `L=0.28u`, `nf='vco_takeoff_fingers'` | W = 0.6 µm, L = 0.28 µm, nf = 1 |
| M8 | XM8 | `nfet_03v3` | take-off tail current source | D `net2` · G `takeoff_tail_bias` · S `VSS` · B `VSS` | `W='vco_fwd_w * (1 + vco_pf_ratio) * vco_tail_ratio * vco_takeoff_ratio'`, `L='vco_takeoff_tail_l'`, `nf='vco_takeoff_tail_fingers'` | W = 5 µm, L = 1 µm, nf = 1 |
| R3 | XR3 | `ppolyf_u_1k` | take-off load, `takeoff_out_n` side | `takeoff_out_n` — `VDD` (well `VSS`) | `r_length='vco_takeoff_load_l'`, `r_width='vco_takeoff_load_w'` | L = 40 µm, W = 1 µm |
| R4 | XR4 | `ppolyf_u_1k` | take-off load, `takeoff_out_p` side | `takeoff_out_p` — `VDD` (well `VSS`) | `r_length='vco_takeoff_load_l'`, `r_width='vco_takeoff_load_w'` | L = 40 µm, W = 1 µm |
| M9 | XM9 | `pfet_03v3` | switched finger, `out_n` side, weight 2<sup>0</sup> | D `net3` · G `net8` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**0)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**0)'` | W = 0.22 µm, L = 0.7 µm, nf = 1 |
| M10 | XM10 | `pfet_03v3` | switched finger, `out_n` side, weight 2<sup>1</sup> | D `net3` · G `net9` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**1)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**1)'` | W = 0.44 µm, L = 0.7 µm, nf = 2 |
| M11 | XM11 | `pfet_03v3` | switched finger, `out_n` side, weight 2<sup>2</sup> | D `net3` · G `net5` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**2)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**2)'` | W = 0.88 µm, L = 0.7 µm, nf = 4 |
| M12 | XM12 | `pfet_03v3` | switched finger, `out_n` side, weight 2<sup>3</sup> | D `net3` · G `net6` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**3)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**3)'` | W = 1.76 µm, L = 0.7 µm, nf = 8 |
| M13 | XM13 | `pfet_03v3` | switched finger, `out_n` side, weight 2<sup>4</sup> | D `net3` · G `net7` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**4)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**4)'` | W = 3.52 µm, L = 0.7 µm, nf = 16 |
| M14 | XM14 | `pfet_03v3` | switched finger, `out_p` side, weight 2<sup>0</sup> | D `net4` · G `net8` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**0)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**0)'` | W = 0.22 µm, L = 0.7 µm, nf = 1 |
| M15 | XM15 | `pfet_03v3` | switched finger, `out_p` side, weight 2<sup>1</sup> | D `net4` · G `net9` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**1)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**1)'` | W = 0.44 µm, L = 0.7 µm, nf = 2 |
| M16 | XM16 | `pfet_03v3` | switched finger, `out_p` side, weight 2<sup>2</sup> | D `net4` · G `net5` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**2)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**2)'` | W = 0.88 µm, L = 0.7 µm, nf = 4 |
| M17 | XM17 | `pfet_03v3` | switched finger, `out_p` side, weight 2<sup>3</sup> | D `net4` · G `net6` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**3)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**3)'` | W = 1.76 µm, L = 0.7 µm, nf = 8 |
| M18 | XM18 | `pfet_03v3` | switched finger, `out_p` side, weight 2<sup>4</sup> | D `net4` · G `net7` · S `VDD` · B `VDD` | `W='vco_load_pfet_w * (vco_load_pfet_scale_base**4)'`, `L='vco_load_pfet_l'`, `nf='int(vco_load_pfet_scale_base**4)'` | W = 3.52 µm, L = 0.7 µm, nf = 16 |
| E1 | E1 | `vcvs` | finger gate drive: the 2<sup>0</sup>-weight fingers on both sides | `net8` = `vco_load_pfet_bit_0` × (`VDD` − `VSS`) | — | — |
| E2 | E2 | `vcvs` | finger gate drive: the 2<sup>1</sup>-weight fingers on both sides | `net9` = `vco_load_pfet_bit_1` × (`VDD` − `VSS`) | — | — |
| E3 | E3 | `vcvs` | finger gate drive: the 2<sup>2</sup>-weight fingers on both sides | `net5` = `vco_load_pfet_bit_2` × (`VDD` − `VSS`) | — | — |
| E4 | E4 | `vcvs` | finger gate drive: the 2<sup>3</sup>-weight fingers on both sides | `net6` = `vco_load_pfet_bit_3` × (`VDD` − `VSS`) | — | — |
| E5 | E5 | `vcvs` | finger gate drive: the 2<sup>4</sup>-weight fingers on both sides | `net7` = `vco_load_pfet_bit_4` × (`VDD` − `VSS`) | — | — |

The two loop load resistors in `vco_core_supply_load.spice` differ from the
rows above only in where their far end goes:

| Schematic | Netlist | Device | Role | Connections | Size expressions | At the nominal parameters |
|---|---|---|---|---|---|---|
| R1 | XR1 | `ppolyf_u_1k` | loop load tied straight to `VDD`, `out_n` side | `out_n` — `VDD` (well `VSS`) | `r_length='vco_load_l'`, `r_width='vco_load_w'` | L = 4 µm, W = 1 µm |
| R2 | XR2 | `ppolyf_u_1k` | loop load tied straight to `VDD`, `out_p` side | `out_p` — `VDD` (well `VSS`) | `r_length='vco_load_l'`, `r_width='vco_load_w'` | L = 4 µm, W = 1 µm |

## Stress device tables

Beside the two netlists sit two hand-written companions, one per netlist:
`netlist/vco_core_pfet_fingers.devices.json` (46 devices) and
`netlist/vco_core_supply_load.devices.json` (26 devices). Each is a JSON
array naming every device a simulation of that netlist checks for stress
(DR-008): each device of both stages (22 per stage on the fingered netlist,
12 on the supply-load one) under the hierarchical names a deck gives it
(`x1_xm1`, `x2_xr3`, ...) with the node each terminal sits on, plus the two
testbench bias mirrors (`xm_tail`, `xm_takeoff_tail`). Every schematic bench
under `sim/` that carries a `stress` block names its netlist's file by
repository path instead of copying the array (issue #27), so a change to a
table lands once and a new bench gains the block with one line. The bench on
the extracted tile, whose DUT has no table beside it, carries the array inline
as `python3 layout/extract_upstream.py --stress-block` writes it from the DUT.

The tables are not written by `design/export_netlist.py`, and `--check`
does not cover them: a netlist's header digest is of the netlist alone. A
test in `sim/tests/test_stress.py` holds each table to its netlist's device
cards, terminals included, so a re-export that moves a node fails that test
until the table follows. Having the export emit the tables is a possible
follow-up.

## Design parameters

Every `.param` card of `vco_core_pfet_fingers.spice`, as declared and as
evaluated at the declared values. `vco_core_supply_load.spice` holds the same
parameters without `vco_load_pfet_w`, `vco_load_pfet_l` and
`vco_load_pfet_scale_base`, which only the absent fingers used.
`vco_tail_current` and `vco_takeoff_tail_adjust` size no device in either
file: the upstream testbench uses them in its two bias current sources.

| Parameter | As declared | Nominal |
|---|---|---|
| `vco_fwd_w` | `6u` | 6u |
| `vco_pf_S` | `1.5` | 1.5 |
| `vco_pf_ratio` | `'1/vco_pf_S'` | 0.6667 |
| `vco_fwd_fingers` | `2` | 2 |
| `vco_pf_fingers` | `1` | 1 |
| `vco_tail_fingers` | `6` | 6 |
| `vco_takeoff_tail_fingers` | `1` | 1 |
| `vco_takeoff_ratio` | `0.1` | 0.1 |
| `vco_takeoff_fingers` | `1` | 1 |
| `vco_tail_ratio` | `5` | 5 |
| `vco_tail_l` | `1u` | 1u |
| `vco_takeoff_tail_ratio` | `5` | 5 |
| `vco_takeoff_tail_l` | `1u` | 1u |
| `vco_load_w` | `1u` | 1u |
| `vco_load_r` | `4k` | 4k |
| `vco_load_l` | `'vco_load_r/1000 * vco_load_w'` | 4u |
| `vco_load_pfet_w` | `0.22u` | 220n |
| `vco_load_pfet_l` | `0.7u` | 700n |
| `vco_load_pfet_scale_base` | `2.0` | 2 |
| `vco_takeoff_load_adjust` | `1` | 1 |
| `vco_takeoff_load_w` | `1u` | 1u |
| `vco_takeoff_load_r` | `'(vco_load_r / vco_takeoff_ratio) * vco_takeoff_load_adjust'` | 40k |
| `vco_takeoff_load_l` | `'vco_takeoff_load_r/1000 * vco_takeoff_load_w'` | 40u |
| `vco_takeoff_tail_adjust` | `1` | 1 |
| `vco_tail_current` | `128u` | 128u |

## Regenerating and checking

```
python3 design/export_netlist.py            # re-export and rewrite design/netlist/*.spice
python3 design/export_netlist.py --check    # verify the committed netlists
python3 design/export_netlist.py --devices  # print the two tables above
```

The export needs `klt` with its `netlist` command, `xschem` and a gf180mcuD
install. `PDK_ROOT` selects the install; without it the root comes from
`klt pdk find` and is passed back to `klt netlist` as `--pdk-root`, so the
export never depends on which of several installs is searched first. xschem
is only ever run through `klt netlist`, with `design/xschemrc`.

`--check` fails when a committed netlist is stale against `upstream/`. It
always runs offline first: each netlist's header records the sha256 of the
three `upstream/xschem` files, of `design/export_netlist.py` and of the
netlist's own body, and the check compares them with what is on disk. Where
the tools are installed it then also re-exports and compares byte for byte;
`--offline` skips that step on purpose and `--require-tools` fails instead of
skipping it.

Two workflows run the check in CI:

- `.github/workflows/netlist-check.yml`, on every push and pull request: the
  unit tests and `--check --offline`, with no PDK, xschem or klt installed.
- `.github/workflows/netlist-reexport.yml`, on a pull request or push that
  touches the export's inputs and once a week: `--check --require-tools`,
  with klt 0.10.0, xschem 3.4.7 built from source, and gf180mcuD at open_pdks
  `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`.

When `upstream/` is re-pinned or the script changes, re-run the export and
commit both netlists with it. The tests then fail until the tables in this
file match the new netlists; `--devices` prints them.

## Tests

```
python3 -m unittest discover -s design/tests -v
```

`design/tests/test_export_netlist.py` needs no PDK, xschem, klt or ngspice.
It runs the whole transformation against a committed copy of the raw xschem
export, `design/tests/data/vco_core_tb.raw.spice`, checks the two committed
netlists, and pins the tables in this file to the netlists they describe.
Refresh that copy after a re-pin with

```
python3 design/export_netlist.py --save-raw design/tests/data/vco_core_tb.raw.spice
```

which writes the raw export with the checkout and PDK paths replaced by
placeholders.

## Provenance of the committed netlists

The committed files were exported with xschem 3.4.7, a klt 0.10.1 development
build, and gf180mcuD at open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`. The same bytes were reproduced
with klt 0.10.0 from PyPI and with a gf180mcuD install fetched by ciel from
its public release site at that revision, which is what the PDK-backed
workflow installs.
