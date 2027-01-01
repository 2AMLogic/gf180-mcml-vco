"""Draw the separately fed fingered ring and verify it against the row 3 schematic."""
import argparse
from pathlib import Path

import draw_fingered_core as draw
import verify_fingered_core as verify
from row3_netlist import NETLIST, SIZES


OUT = Path(__file__).resolve().parent / "row3-core"


def stage(tag, *pins):
    parts = draw.stage_devices(tag, *pins, sizes=SIZES)
    load, well = f"load_{tag}", f"well_{tag}"
    # Each bit retains its binary-weighted total W. Shorter arrays reduce
    # clock wiring, especially between the two sides of the ring.
    fingers = [draw.mos_item("p", SIZES["pfet_w"] * 2**bit, SIZES["pfet_l"], drain, f"b{bit}", load, 2.8)
               for drain in (f"n3{tag}", f"n4{tag}") for bit in range(5)]
    outside = [
        ("pwell", fingers, well),
        ("res", SIZES["feed_w"], SIZES["feed_l"], "VDD", load, min(0, 5 - SIZES["feed_w"])),
        ("res", SIZES["feed_w"], SIZES["feed_l"], "VDD", well, min(0, 5 - SIZES["feed_w"])),
        (*parts["r3"][:-1], well), (*parts["r4"][:-1], well),
        parts["takeoff_tail"], parts["tail"], parts["takeoff_n"], parts["takeoff_p"],
    ]
    inner = [parts["load_n"], *parts["core"], parts["load_p"]]
    return outside, inner


def drawing():
    a, first = stage("a", "s1p", "s1n", "s2n", "s2p", "clk_0", "clk_2")
    b, second = stage("b", "s2p", "s2n", "s1p", "s1n", "clk_1", "clk_3")
    # Each pair of stage-local rails lies at its own end of the row.
    items = [*a, *first, ("jump", "VSS"), *second, *reversed(b)]
    rails = ("load_a", "well_a", "load_b", "well_b")
    return draw.draw(items, [*draw.TOP_TRACKS, *rails], internal_labels=rails)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--draw-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    options = draw.db.SaveLayoutOptions()
    options.gds2_write_timestamps = False
    drawing().layout.write(str(args.out / f"{draw.TOP}.gds"), options)
    if args.draw_only:
        return 0
    klt = verify.eu.klt_command()
    return verify.verify_gds(args.out, klt, verify.eu.resolve_pdk(klt), verify.check_toolchain(klt),
                             NETLIST, SIZES)


if __name__ == "__main__":
    raise SystemExit(main())
