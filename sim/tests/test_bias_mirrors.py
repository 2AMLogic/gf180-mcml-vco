#!/usr/bin/env python3
"""The shared bias-mirror block (issue #29): the upstream testbench's two
diode-connected mirrors and their two current sources, committed once as
``design/netlist/vco_bias_mirrors.spice`` and named under each bench's ``dut``
key instead of a copy in every fragment. Its cards are held to the upstream's
own export -- the comparison no copy of a copy could make -- and every bench
is held to the one block. No PDK and no ngspice required.

    python3 -m unittest sim/tests/test_bias_mirrors.py -v
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # _fixtures, when run by path
SIM_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SIM_DIR.parent
sys.path.insert(0, str(SIM_DIR))
sys.path.insert(0, str(REPO_ROOT / "design"))

import export_netlist as en
from _fixtures import fake_pdk
from harness import cli, corners, runner, testbench

SHARED = REPO_ROOT / "design/netlist/vco_bias_mirrors.spice"
SHARED_REL = "design/netlist/vco_bias_mirrors.spice"
RAW_EXPORT = REPO_ROOT / "design/tests/data/vco_core_tb.raw.spice"
#: The benches of issue #29 and the parameter each feeds the block: the
#: device-stress benches set `itail` in their manifest, the rest sweep
#: `tail_current`.
BIAS_PARAMETER = {
    "device-stress-pfet-fingers": "itail",
    "device-stress-supply-load": "itail",
    "max-frequency-pfet-fingers": "tail_current",
    "max-frequency-supply-load": "tail_current",
    "startup-no-kick": "tail_current",
    "upstream-typical-point": "tail_current",
}
#: An instance of the block, fed by the parameter the braces name.
INSTANCE = re.compile(r"^XB tail_bias takeoff_tail_bias vco_bias_mirrors ibias=\{(\w+)\}$")
#: A diode-connected nfet on a bias node: the mirror's own connection.
MIRROR = re.compile(r"^X\S*\s+(tail_bias|takeoff_tail_bias)\s+\1\s+0\s+0\s+nfet_03v3\b")
#: The W both mirrors share, in the exact spelling of every former copy.
MIRROR_WIDTH = "vco_fwd_w * (1 + vco_pf_ratio) * vco_tail_ratio"
BIAS_SOURCE = re.compile(r"^I\S*\s+0\s+(tail_bias|takeoff_tail_bias)\s")
#: The benches whose DUT carries the mirrors on chip, so the bench biases it
#: with current sources of its own and names no shared block: slug -> the
#: parameter each source is scaled from. The extracted tile of issue #8, as
#: drawn and with its loop nodes joined (issue #43), has a diode-connected
#: device per stage on each bias pin; a second mirror beside them would change
#: the current each stage is delivered.
ON_CHIP_BIAS = {
    "max-frequency-extracted": "tail_current",
    "max-frequency-joined": "tail_current",
    "quadrature-joined": "tail_current",
}
BIAS_NODES = ("tail_bias", "takeoff_tail_bias")


def on_chip_mirror(node: str) -> str:
    """The pattern of a diode-connected device on bias node ``node`` of an
    extracted netlist: the node on both gate and drain, each with the
    extractor's ``__t<k>`` leg suffix, and ground on source and bulk."""
    return rf"(?m)^X\S+\s+{node}__t\d+\s+{node}__t\d+\s+GND\S*\s+GND\S*\s+nfet_03v3\b"


#: A current source into a bias pin, an expression in the harness-fed parameter.
ON_CHIP_SOURCE = r"I\S+\s+0\s+(tail_bias|takeoff_tail_bias)\s+'[^']*\b{parameter}\b[^']*'"


def live_lines(text: str) -> list[str]:
    """The cards of a netlist: every non-blank line that is not a comment."""
    return [line for line in text.splitlines() if line.strip() and not line.startswith("*")]


def the_card(cards: list[en.Card], name: str) -> str:
    """The one card of the device ``name`` among ``cards``, continuations
    joined and whitespace canonicalised, as ``design/export_netlist.py`` reads
    a netlist. Exactly one must exist: a comparison of nothing with nothing
    passes, and must not."""
    found = [card.text for card in cards if card.tokens[0] == name]
    if len(found) != 1:
        raise AssertionError(f"expected exactly one {name} card, found {len(found)}")
    return found[0]


def shared_cards() -> list[en.Card]:
    """The cards inside the shared block, below its ``.subckt`` line."""
    blocks = en.subckts_of(SHARED.read_text())
    if len(blocks) != 1:
        raise AssertionError(f"expected one subcircuit in {SHARED.name}, found {len(blocks)}")
    return list(blocks[0].cards)


def export_testbench_cards(raw: str) -> list[en.Card]:
    """The raw export's cards outside every ``.subckt``: the testbench's own
    elements, among them the two mirrors. The stage subcircuit has devices
    of the same names, XM1 and XM2, which are the forward pair, not mirrors."""
    return en.split_blocks(en.split_cards(raw))[0]


def shared_parameters() -> set[str]:
    """Every ``vco_*`` design parameter the block's cards read."""
    body = " ".join(card.text for card in shared_cards())
    return set(re.findall(r"\bvco_\w+", body))


class SharedBlockTests(unittest.TestCase):
    """What the committed file holds: the upstream's cards, and nothing else."""

    @classmethod
    def setUpClass(cls):
        cls.text = SHARED.read_text()
        cls.shared = shared_cards()
        cls.export = export_testbench_cards(RAW_EXPORT.read_text())

    def test_the_two_device_cards_are_the_upstream_export_s_own(self):
        for name in ("XM1", "XM2"):
            with self.subTest(device=name):
                self.assertEqual(the_card(self.shared, name), the_card(self.export, name))

    def test_the_two_sources_are_the_upstream_s_under_one_bias_parameter(self):
        for name in ("I0", "I1"):
            with self.subTest(source=name):
                self.assertEqual(
                    the_card(self.shared, name),
                    the_card(self.export, name).replace("vco_tail_current", "ibias"),
                )

    def test_it_is_one_subcircuit_over_the_two_bias_nodes_with_one_parameter(self):
        blocks = en.subckts_of(self.text)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0].name, "vco_bias_mirrors")
        self.assertEqual(blocks[0].ports, ("tail_bias", "takeoff_tail_bias"))
        self.assertEqual(blocks[0].params, ("ibias=0",))
        self.assertEqual([card.tokens[0] for card in blocks[0].cards], ["XM1", "I0", "XM2", "I1"])
        outside, _ = en.split_blocks(en.split_cards(self.text))
        self.assertTrue(all(card.kind == "comment" for card in outside))

    def test_it_declares_no_parameter_and_no_directive_beyond_its_own_subcircuit(self):
        # A top-level .param would compete with the harness's lines or a sweep.
        directives = [
            card.tokens[0].lower()
            for card in en.split_cards(self.text) if card.kind == "directive"
        ]
        self.assertEqual(directives, [".subckt", ".ends"])


class BenchTests(unittest.TestCase):
    """Every bench that checks device stress takes its bias from the one block,
    and no fragment carries a mirror of its own -- save a bench whose DUT
    carries the mirrors on chip, which biases it with current sources."""

    @classmethod
    def setUpClass(cls):
        cls.benches = {path.name: cli.load(path) for path in testbench.discover(SIM_DIR)}

    def stress_benches(self) -> dict[str, testbench.Testbench]:
        return {
            slug: tb for slug, tb in self.benches.items()
            if "stress" in json.loads(tb.captured_manifest())
        }

    def shared_block_benches(self) -> dict[str, testbench.Testbench]:
        """The stress benches that take their bias from the shared block."""
        return {
            slug: tb for slug, tb in self.stress_benches().items() if slug not in ON_CHIP_BIAS
        }

    def test_every_bench_that_checks_stress_names_the_block_after_its_ring(self):
        """The ring first, then the block that biases it: the order a deck is
        authored in and reads by."""
        stress = self.shared_block_benches()
        self.assertGreaterEqual(set(stress), set(BIAS_PARAMETER))
        read = sorted(shared_parameters())
        self.assertTrue(read)
        for slug, tb in stress.items():
            with self.subTest(bench=slug):
                names = [path.name for path in tb.dut]
                self.assertEqual(names.count(SHARED.name), 1)
                ahead = tb.dut[: names.index(SHARED.name)]
                self.assertTrue(ahead, "the ring netlist precedes the block it is biased by")
                declared = "\n".join(path.read_text() for path in ahead)
                for name in read:
                    self.assertRegex(declared, rf"(?m)^\.param {name}=")

    def test_every_such_fragment_instantiates_the_block_once_on_a_parameter_the_harness_feeds(self):
        for slug, tb in self.shared_block_benches().items():
            with self.subTest(bench=slug):
                fragment = tb.captured_netlist().decode()
                instances = [line for line in live_lines(fragment) if line.startswith("XB")]
                self.assertEqual(len(instances), 1, instances)
                instance = INSTANCE.match(instances[0])
                self.assertIsNotNone(instance, instances[0])
                parameter = instance.group(1)
                provided = set(tb.params) | {axis.name for axis in tb.sweep}
                self.assertIn(parameter, provided)
                if slug in BIAS_PARAMETER:
                    self.assertEqual(parameter, BIAS_PARAMETER[slug])

    def test_no_fragment_holds_a_mirror_device_or_a_bias_source(self):
        for slug, tb in self.benches.items():
            for line in live_lines(tb.captured_netlist().decode()):
                with self.subTest(bench=slug, card=line[:60]):
                    self.assertNotRegex(line, MIRROR)
                    self.assertNotIn(MIRROR_WIDTH, line)
                    for node in BIAS_NODES:
                        self.assertNotRegex(line, on_chip_mirror(node))
                    if slug not in ON_CHIP_BIAS:
                        self.assertNotRegex(line, BIAS_SOURCE)

    def test_a_bench_whose_dut_carries_the_mirrors_on_chip_biases_it_with_sources_and_no_block(self):
        """The exception is earned, not declared: the DUT itself holds a
        diode-connected mirror on each bias node, the bench names no shared
        block, and its fragment holds exactly one source into each bias
        pin, each scaled from the parameter the harness feeds."""
        self.assertLessEqual(set(ON_CHIP_BIAS), set(self.stress_benches()))
        for slug, parameter in ON_CHIP_BIAS.items():
            with self.subTest(bench=slug):
                tb = self.benches[slug]
                dut = list(tb.dut)
                self.assertNotIn(SHARED.name, [path.name for path in dut])
                devices = "\n".join(line for path in dut for line in live_lines(path.read_text()))
                for node in BIAS_NODES:
                    self.assertRegex(devices, on_chip_mirror(node))
                fragment = live_lines(tb.captured_netlist().decode())
                self.assertFalse([line for line in fragment if line.startswith("XB")])
                sources = {m.group(1): line for line in fragment if (m := BIAS_SOURCE.match(line))}
                self.assertEqual(sorted(sources), ["tail_bias", "takeoff_tail_bias"])
                for line in sources.values():
                    self.assertRegex(line, ON_CHIP_SOURCE.format(parameter=parameter))
                provided = set(tb.params) | {axis.name for axis in tb.sweep}
                self.assertIn(parameter, provided)


class FrozenRunTests(unittest.TestCase):
    """A recorded run carries the block: frozen with its captured bytes,
    composed after the ring and ahead of the fragment, listed by its sha256."""

    def test_the_block_is_frozen_composed_after_the_ring_and_listed_by_its_sha256(self):
        tb = cli.load(str(SIM_DIR / "upstream-typical-point"))
        point = corners.PvtPoint(corners.CORNERS["tt"], 25.0, 3.3)
        with tempfile.TemporaryDirectory() as tmp:
            frozen = testbench.freeze(tb, Path(tmp) / "frozen")
            self.assertEqual(sorted(path.name for path in frozen.iterdir()), [
                "tb.json", "tb_vco_core_pfet_fingers.spice",
                SHARED.name, "vco_core_pfet_fingers.devices.json", "vco_core_pfet_fingers.spice",
            ])
            self.assertEqual((frozen / SHARED.name).read_bytes(), SHARED.read_bytes())
            self.assertEqual([path.parent for path in tb.dut_paths], [frozen, frozen])
            deck = runner.compose_deck(tb, fake_pdk(Path(tmp) / "pdk"), point)
        includes = re.findall(r'(?m)^\.include "([^"]+)"$', deck)
        self.assertEqual(includes[-3:], [
            str(frozen / "vco_core_pfet_fingers.spice"), str(frozen / SHARED.name),
            str(frozen / "tb_vco_core_pfet_fingers.spice"),
        ])
        self.assertEqual(tb.provenance()["dut"][1], {
            "path": SHARED_REL, "sha256": hashlib.sha256(SHARED.read_bytes()).hexdigest(),
        })


if __name__ == "__main__":
    unittest.main()
