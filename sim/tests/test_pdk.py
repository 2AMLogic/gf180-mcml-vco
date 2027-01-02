#!/usr/bin/env python3
"""PDK discovery order, provenance labels and failure messages (issue #130)."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from _fixtures import fake_pdk

from harness import pdk as pdk_mod

VARIANT = "gf180mcuD"


class FindPdkTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.sim_dir = self.tmp / "sim"
        self.sim_dir.mkdir()
        (self.sim_dir / "pdk.json").write_text(json.dumps({
            "name": "gf180",
            "default_variant": VARIANT,
            "model_lib": "libs.tech/ngspice/sm141064.ngspice",
            "design_include": "libs.tech/ngspice/design.ngspice",
            "search_roots": ["$STORE/configured"],
        }))
        self.builtin = str(self.tmp / "builtin")
        for patch in (
            mock.patch.object(pdk_mod, "BUILTIN_SEARCH_ROOTS", (self.builtin,)),
            mock.patch.dict(os.environ, {"STORE": str(self.tmp)}),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        for var in ("PDK", "PDK_ROOT", "GF180_PDK_PATH"):
            os.environ.pop(var, None)

    def install(self, root: str) -> Path:
        path = self.tmp / root / VARIANT
        fake_pdk(path)
        return path

    def check(self, path: Path, source: str) -> None:
        self.assertEqual(pdk_mod.find_pdk(self.sim_dir), pdk_mod.Pdk(
            name="gf180", path=path, variant=VARIANT, source=source,
            model_lib_rel="libs.tech/ngspice/sm141064.ngspice",
            design_include_rel="libs.tech/ngspice/design.ngspice",
        ))

    def test_each_earlier_location_wins_over_the_later_ones(self):
        os.environ["PDK_ROOT"] = "$STORE/env"
        self.check(self.install("builtin"), f"search_root:{self.builtin}")
        # The label keeps the root as configured, not its expansion.
        self.check(self.install("configured"), "search_root:$STORE/configured")
        self.check(self.install("env"), "PDK_ROOT")
        direct = self.install("direct")
        os.environ["GF180_PDK_PATH"] = str(direct)
        self.check(direct, "GF180_PDK_PATH")

    def test_invalid_direct_path_fails_without_searching(self):
        self.install("configured")
        os.environ["GF180_PDK_PATH"] = str(self.tmp / "missing")
        with self.assertRaisesRegex(pdk_mod.PdkNotFound, r"^\$GF180_PDK_PATH="):
            pdk_mod.find_pdk(self.sim_dir)

    def test_failure_lists_every_expanded_path_in_order_with_duplicates(self):
        for pdk_root, roots in (
            ("$STORE/configured", ["configured", "configured", "builtin"]),
            ("", ["configured", "builtin"]),
        ):
            with self.subTest(pdk_root=pdk_root):
                os.environ["PDK_ROOT"] = pdk_root
                with self.assertRaises(pdk_mod.PdkNotFound) as caught:
                    pdk_mod.find_pdk(self.sim_dir)
                tried = "\n  ".join(str(self.tmp / root / VARIANT) for root in roots)
                self.assertEqual(
                    str(caught.exception),
                    f"Looked for gf180 variant {VARIANT!r} in:\n  {tried}\n\n"
                    + pdk_mod.INSTALL_HINT,
                )


if __name__ == "__main__":
    unittest.main()
