#!/usr/bin/env python3
"""Shared fixtures for ``sim/tests/``.

Not itself a ``test_*.py`` module, so ``unittest discover`` never collects it
-- it exists to be imported by the test modules that need a stand-in PDK, a
throwaway ``sim/<slug>/testbench/`` layout, or the toolchain-readiness gate on
their integration tests.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SIM_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_DIR))

import harness.testbench as testbench_mod  # noqa: E402
from harness.pdk import Pdk  # noqa: E402


def fake_pdk(root: Path) -> Pdk:
    """A PDK install stub: the two files a composed deck includes, no models."""
    ngspice = root / "libs.tech" / "ngspice"
    ngspice.mkdir(parents=True, exist_ok=True)
    (ngspice / "sm141064.ngspice").write_text("* fake model library\n")
    (ngspice / "design.ngspice").write_text("* fake design include\n")
    (root / "SOURCES").write_text("open_pdks deadbeef\n")
    return Pdk(
        name="gf180", path=root, variant=root.name, source="test",
        model_lib_rel="libs.tech/ngspice/sm141064.ngspice",
        design_include_rel="libs.tech/ngspice/design.ngspice",
    )


def toolchain_ready(*, need_pdk: bool = True) -> bool:
    """Check the pinned tools, omitting the PDK for ideal sources."""
    from harness import toolchain as toolchain_mod
    from harness.pdk import PdkConfigError, PdkNotFound, find_pdk
    from harness.runner import NgspiceMissing, ngspice_version

    pins = toolchain_mod.load_pins(SIM_DIR)
    try:
        ngspice = ngspice_version()
        if need_pdk:
            pdk_version = find_pdk(SIM_DIR).version
        else:
            pins.pop("pdk_version", None)
            pdk_version = "unknown"
    except (NgspiceMissing, PdkNotFound, PdkConfigError):
        return False
    return not toolchain_mod.check(pdk_version, ngspice, sys.version.split()[0], pins)


REQUIRES_TOOLS = unittest.skipUnless(
    toolchain_ready(), "ngspice and the pinned gf180mcu PDK are required"
)
REQUIRES_NGSPICE = unittest.skipUnless(
    toolchain_ready(need_pdk=False), "ngspice meeting sim/toolchain.json is required"
)


def cards(text: str, pattern: str) -> list[str]:
    return re.findall(r"(?m)^(?:" + pattern + r")\s+\S.*$", text)


class ExperimentFixture(unittest.TestCase):
    """A throwaway ``sim/<slug>/testbench/`` layout, loaded through the
    block's own loader (the ``oscillator`` key and its ``derive`` hook).

    ``dut`` entries are repository-relative, so the fixture's temporary root
    *is* the repository for the test's duration: ``testbench.REPO_ROOT`` is
    patched to it in ``setUp``.
    """

    slug = "an-experiment"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        patcher = mock.patch.object(testbench_mod, "REPO_ROOT", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.tb_dir = self.root / "sim" / self.slug / "testbench"
        self.tb_dir.mkdir(parents=True)

    def write(self, name: str, text: str, *, under_testbench: bool = True) -> Path:
        path = (self.tb_dir if under_testbench else self.root) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def write_manifest(self, data: dict) -> Path:
        path = self.tb_dir / "tb.json"
        path.write_text(json.dumps(data, indent=1) + "\n")
        return path

    def write_dut(self, entry: str, text: str = ".subckt dut a b\nR1 a b 1k\n.ends dut\n") -> Path:
        return self.write(entry, text, under_testbench=False)

    def load(self, data: dict, fragment: str = "XDUT a b dut\n"):
        """Write ``fragment``, ``tb.json`` and a DUT per ``dut`` entry, then load."""
        self.write("x.spice", fragment)
        for entry in data.get("dut", []):
            if not (self.root / entry).exists():
                self.write_dut(entry)
        self.write_manifest(data)
        from harness import cli
        return cli.load(self.tb_dir)
