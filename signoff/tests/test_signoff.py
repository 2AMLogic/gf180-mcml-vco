#!/usr/bin/env python3
"""Tests for the MCML VCO T1 baseline signoff manifest and checks.

Run from the repository root with

    python3 -m unittest discover -s signoff/tests -v

The offline tests need no PDK, xschem, or klt. Live pinned-klt integration
tests run when ``uvx`` is on PATH and the pinned wheel is resolvable, or
when ``KLT`` overrides the klt command.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SIGNOFF_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SIGNOFF_DIR.parent
sys.path.insert(0, str(SIGNOFF_DIR))

HOST_PATH_RE = re.compile(r"(?<![\w>])/(?:home|Users|tmp|root)/")

TREE_FILES = (
    "upstream/xschem/vco_core_tb.sch",
    "upstream/xschem/vco_core_segment.sch",
    "upstream/xschem/vco_core_segment.sym",
    "upstream/gds/tt_um_mcml_vco.gds",
    "design/export_netlist.py",
    "design/xschemrc",
    "design/netlist/vco_core_pfet_fingers.spice",
    "design/netlist/vco_core_supply_load.spice",
    "design/netlist/vco_bias_mirrors.spice",
    "layout/join_loop_nodes.py",
    "layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds",
    "layout/joined-loop-nodes/vias.json",
    "layout/joined-loop-nodes/20261208T212439Z-046ba74.tt_um_mcml_vco.drc.json",
    "layout/joined-loop-nodes/20261208T212439Z-046ba74.tt_um_mcml_vco.lvs.json",
    "sim/harness/strict_json.py",
    "sim/max-frequency-joined/README.md",
    "sim/README.md",
    "spec/target-spec.md",
    "signoff/block-manifest.json",
    "signoff/item1-inventory.json",
    "signoff/item2-inventory.json",
    "signoff/envelopes/item1.attest.json",
    "signoff/envelopes/item2.attest.json",
    "signoff/item9-inventory.json",
    "signoff/item10-inventory.json",
    "signoff/envelopes/item9.attest.json",
    "signoff/envelopes/item10.attest.json",
    "signoff/tier-report.json",
    "signoff/check_signoff.py",
)


def attested_files() -> set[str]:
    """Every file the committed item-9 and item-10 envelopes name."""
    names: set[str] = set()
    for item in (9, 10):
        env = json.loads(
            (SIGNOFF_DIR / f"envelopes/item{item}.attest.json").read_text("utf-8")
        )
        names.update(
            c["path"] for c in env["attestation"]["checks"] if c["check"] == "present"
        )
    return names


def copy_signoff_tree(dst: Path) -> Path:
    for rel in sorted({*TREE_FILES, *attested_files()}):
        src = REPO_ROOT / rel
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    return dst


def resolve_klt_cmd() -> list[str] | None:
    if os.environ.get("KLT"):
        return shlex.split(os.environ["KLT"])
    if not shutil.which("uvx"):
        return None
    import check_signoff as cs

    cmd = list(cs.DEFAULT_KLT_CMD)
    probe = subprocess.run(
        [*cmd, "version", "--format", "json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode != 0:
        return None
    return cmd


class ManifestContractTests(unittest.TestCase):
    def test_manifest_exists_and_declares_dut_revision_and_distinct_layout_variants(
        self,
    ):
        import check_signoff as cs

        manifest = cs.load_json_strict(SIGNOFF_DIR / "block-manifest.json")
        self.assertEqual(manifest["block"], "gf180-mcml-vco")
        self.assertEqual(manifest["kind"], "analog")
        self.assertEqual(
            manifest["upstream_source"],
            {
                "repository": "https://github.com/namibj/tt_gf-0p3_mcml",
                "commit": "0afdfee092d921fd1e6c776b8b5be3b28ba95abc",
            },
        )
        dut = manifest["dut_revision"]
        self.assertEqual(dut["active_layout_variant"], "joined-loop-nodes")
        self.assertEqual(
            dut["active_layout_gds"],
            "layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds",
        )
        self.assertFalse(dut["spec"]["ratified"])
        self.assertEqual(dut["spec"]["status"], "proposed")

        variants = manifest["layout_variants"]
        upstream_layout = variants["original_upstream"]
        joined_layout = variants["joined_loop_variant"]
        self.assertEqual(upstream_layout["gds"], "upstream/gds/tt_um_mcml_vco.gds")
        self.assertEqual(
            joined_layout["gds"], "layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds"
        )
        self.assertNotEqual(upstream_layout["gds"], joined_layout["gds"])
        self.assertNotEqual(upstream_layout["sha256"], joined_layout["sha256"])

    def test_manifest_records_draft_spec_rows_and_unmet_items_explicitly(self):
        import check_signoff as cs

        manifest = cs.load_json_strict(SIGNOFF_DIR / "block-manifest.json")
        self.assertTrue(manifest["require_coverage_disclosure"])
        rows = manifest["spec_rows"]["5"]
        self.assertGreaterEqual(len(rows), 1)
        for row in rows:
            self.assertFalse(row["ratified"], msg=row)
        unmet = manifest["unmet_items"]
        for item_id in ("4", "5", "6", "7", "8", "11"):
            self.assertIn(item_id, unmet)
            self.assertEqual(unmet[item_id]["status"], "unmet")

    def test_committed_tier_report_records_honest_baseline_and_no_host_paths(self):
        import check_signoff as cs

        report_path = SIGNOFF_DIR / "tier-report.json"
        report = cs.load_json_strict(report_path)
        self.assertEqual(report["block"], "gf180-mcml-vco")
        self.assertEqual(report["kind"], "analog")
        self.assertIsNone(report["tier"])
        self.assertEqual(report["t1_item_count"], 11)
        self.assertEqual(report["t1_met_count"], 5)

        by_key = {(item["tier"], item["id"]): item for item in report["items"]}
        for item_id in (1, 2, 3, 9, 10):
            self.assertEqual(by_key[("T1", item_id)]["status"], "met")
        for item_id in (4, 5, 6, 7, 8, 11):
            self.assertEqual(by_key[("T1", item_id)]["status"], "unmet")
        for tier in ("T2", "T3", "T4"):
            self.assertEqual(by_key[(tier, None)]["status"], "unmet")

        item4 = by_key[("T1", 4)]
        self.assertEqual(item4["reason"], "check_failed")
        self.assertIsNone(item4["citation"])

        item5 = by_key[("T1", 5)]
        self.assertEqual(item5["reason"], "partial_coverage")
        self.assertTrue(item5["detail"]["unratified_rows"])

        for rel in (
            "signoff/tier-report.json",
            "signoff/envelopes/item1.attest.json",
            "signoff/envelopes/item2.attest.json",
            "signoff/envelopes/item9.attest.json",
            "signoff/envelopes/item10.attest.json",
        ):
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(
                HOST_PATH_RE.search(text), msg=f"host path leaked in {rel}"
            )


class OfflineTamperDetectionTests(unittest.TestCase):
    def test_offline_check_passes_on_clean_repo(self):
        import check_signoff as cs

        result = cs.check_offline(REPO_ROOT)
        self.assertEqual(result["status"], "pass", msg=result)
        self.assertEqual(result["errors"], [])

    def test_cli_offline_emits_machine_readable_json_and_exits_zero(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(SIGNOFF_DIR / "check_signoff.py"),
                "--offline",
                "--format",
                "json",
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "pass")
        self.assertEqual(payload["block"], "gf180-mcml-vco")

    def test_removing_any_bound_source_is_detected(self):
        import check_signoff as cs

        for rel in (
            "upstream/xschem/vco_core_segment.sch",
            "upstream/xschem/vco_core_tb.sch",
            "design/xschemrc",
            "design/export_netlist.py",
        ):
            with self.subTest(removed=rel), tempfile.TemporaryDirectory() as tmp:
                root = copy_signoff_tree(Path(tmp))
                (root / rel).unlink()
                result = cs.check_offline(root)
                self.assertEqual(result["status"], "fail")
                self.assertTrue(
                    any(rel in err for err in result["errors"]),
                    msg=result["errors"],
                )

    def test_altering_a_bound_source_is_detected(self):
        import check_signoff as cs

        with tempfile.TemporaryDirectory() as tmp:
            root = copy_signoff_tree(Path(tmp))
            target = root / "upstream/xschem/vco_core_segment.sch"
            target.write_text(
                target.read_text(encoding="utf-8") + "\n", encoding="utf-8"
            )
            result = cs.check_offline(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(
                any("vco_core_segment.sch" in err for err in result["errors"]),
                msg=result["errors"],
            )

    def test_altering_a_derived_artifact_is_detected(self):
        import check_signoff as cs

        for rel, edit in (
            ("design/netlist/vco_core_supply_load.spice", "\n* hand edit\n"),
            ("design/netlist/vco_core_pfet_fingers.spice", "\n* hand edit\n"),
        ):
            with self.subTest(altered=rel), tempfile.TemporaryDirectory() as tmp:
                root = copy_signoff_tree(Path(tmp))
                target = root / rel
                target.write_text(
                    target.read_text(encoding="utf-8") + edit, encoding="utf-8"
                )
                result = cs.check_offline(root)
                self.assertEqual(result["status"], "fail")
                self.assertTrue(
                    any(rel in err for err in result["errors"]),
                    msg=result["errors"],
                )

    def test_removing_a_derived_artifact_is_detected(self):
        import check_signoff as cs

        with tempfile.TemporaryDirectory() as tmp:
            root = copy_signoff_tree(Path(tmp))
            (root / "design/netlist/vco_core_supply_load.spice").unlink()
            result = cs.check_offline(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(
                any("vco_core_supply_load.spice" in err for err in result["errors"]),
                msg=result["errors"],
            )

    def test_substituting_upstream_gds_for_joined_variant_is_detected(self):
        import check_signoff as cs

        with tempfile.TemporaryDirectory() as tmp:
            root = copy_signoff_tree(Path(tmp))
            shutil.copy2(
                root / "upstream/gds/tt_um_mcml_vco.gds",
                root / "layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds",
            )
            result = cs.check_offline(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(
                any("tt_um_mcml_vco_joined.gds" in err for err in result["errors"]),
                msg=result["errors"],
            )

    def test_cli_returns_nonzero_when_bound_source_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = copy_signoff_tree(Path(tmp))
            (root / "upstream/xschem/vco_core_segment.sch").unlink()
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SIGNOFF_DIR / "check_signoff.py"),
                    "--offline",
                    "--repo-root",
                    str(root),
                    "--format",
                    "json",
                ],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "fail")


def append_byte(path: Path) -> None:
    path.write_bytes(path.read_bytes() + b"\n")


class BenchAndHygieneAttestationTests(unittest.TestCase):
    BENCH_FILE = "sim/corner-probe/testbench/tb.json"

    def load_inventory(self) -> dict:
        return json.loads((SIGNOFF_DIR / "item9-inventory.json").read_text("utf-8"))

    def test_item9_inventory_covers_every_bench_in_the_tree(self):
        import check_signoff as cs

        self.assertEqual(
            cs.missing_bench_coverage(REPO_ROOT, self.load_inventory()), []
        )

    def test_removing_one_bench_from_the_inventory_fails_coverage(self):
        import check_signoff as cs

        for index, entry in enumerate(self.load_inventory()["testbenches"]):
            slug = entry["path"].split("/")[1]
            with self.subTest(removed=slug):
                inventory = self.load_inventory()
                del inventory["testbenches"][index]
                errs = cs.missing_bench_coverage(REPO_ROOT, inventory)
                self.assertTrue(any(slug in e for e in errs), msg=errs)

    def test_an_unbound_bench_file_or_new_bench_fails_coverage(self):
        import check_signoff as cs

        for rel in (
            "sim/corner-probe/testbench/extra.spice",
            "sim/new-bench/testbench/tb.json",
            "sim/record-only/records/20260101-000000-abc.md",
        ):
            with self.subTest(added=rel), tempfile.TemporaryDirectory() as tmp:
                root = copy_signoff_tree(Path(tmp))
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text("x\n", encoding="utf-8")
                errs = cs.missing_bench_coverage(root, self.load_inventory())
                self.assertEqual(len(errs), 1, msg=errs)
                self.assertIn(rel.split("/")[1], errs[0])

    def test_one_byte_change_to_a_bound_file_is_named(self):
        import check_signoff as cs

        for rel in (
            self.BENCH_FILE,
            "sim/reference-oscillator/testbench/reference_oscillator.spice",
            "signoff/check_bench.py",
            "LICENSE",
            ".github/workflows/netlist-check.yml",
        ):
            with self.subTest(altered=rel), tempfile.TemporaryDirectory() as tmp:
                root = copy_signoff_tree(Path(tmp))
                append_byte(root / rel)
                result = cs.check_offline(root)
                self.assertEqual(result["status"], "fail")
                self.assertTrue(
                    any(rel in err for err in result["errors"]), msg=result["errors"]
                )

    def test_presence_only_readmes_may_change_but_not_vanish(self):
        import check_signoff as cs

        for rel in ("README.md", "sim/README.md"):
            with self.subTest(readme=rel), tempfile.TemporaryDirectory() as tmp:
                root = copy_signoff_tree(Path(tmp))
                append_byte(root / rel)
                errs = cs._check_inventory_envelope(
                    root, cs.load_json_strict(root / "signoff/block-manifest.json"), 10
                )
                self.assertEqual(errs, [])
                (root / rel).unlink()
                result = cs.check_offline(root)
                self.assertTrue(
                    any(rel in err for err in result["errors"]), msg=result["errors"]
                )


def member_path(entry: dict) -> str:
    raw = entry.get("path")
    return raw["path"] if isinstance(raw, dict) else str(raw)


class PinnedKltSignoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.klt_cmd = resolve_klt_cmd()
        if cls.klt_cmd is None:
            raise unittest.SkipTest(
                "pinned klt via uvx is not available in this environment"
            )

    def test_committed_tier_report_reproduces_under_pinned_klt(self):
        proc = subprocess.run(
            [
                *self.klt_cmd,
                "signoff",
                "--manifest",
                "signoff/block-manifest.json",
                "--check",
                "signoff/tier-report.json",
                "--format",
                "json",
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "match")
        self.assertEqual(payload["drift"], [])

    def test_klt_signoff_detects_removed_bound_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = copy_signoff_tree(Path(tmp))
            (root / "upstream/xschem/vco_core_segment.sch").unlink()
            proc = subprocess.run(
                [
                    *self.klt_cmd,
                    "signoff",
                    "--manifest",
                    "signoff/block-manifest.json",
                    "--repo-root",
                    str(root),
                    "--format",
                    "json",
                ],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 3, msg=proc.stderr or proc.stdout)
            report = json.loads(proc.stdout)
            item1 = next(
                it for it in report["items"] if it["tier"] == "T1" and it["id"] == 1
            )
            self.assertEqual(item1["status"], "unmet")
            self.assertEqual(item1["reason"], "unverifiable_provenance")
            members = item1["detail"]["artifact_binding"]["members"]
            missing = [
                m
                for m in members
                if member_path(m) == "upstream/xschem/vco_core_segment.sch"
                and m["status"] == "unverifiable"
            ]
            self.assertEqual(len(missing), 1, msg=members)

            check_proc = subprocess.run(
                [
                    *self.klt_cmd,
                    "signoff",
                    "--manifest",
                    "signoff/block-manifest.json",
                    "--repo-root",
                    str(root),
                    "--check",
                    "signoff/tier-report.json",
                    "--format",
                    "json",
                ],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                check_proc.returncode, 3, msg=check_proc.stderr or check_proc.stdout
            )
            self.assertEqual(json.loads(check_proc.stdout)["status"], "drifted")

    def test_klt_signoff_detects_altered_derived_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = copy_signoff_tree(Path(tmp))
            derived = root / "design/netlist/vco_core_supply_load.spice"
            derived.write_text(
                derived.read_text(encoding="utf-8") + "\n* tampered\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [
                    *self.klt_cmd,
                    "signoff",
                    "--manifest",
                    "signoff/block-manifest.json",
                    "--repo-root",
                    str(root),
                    "--format",
                    "json",
                ],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 3, msg=proc.stderr or proc.stdout)
            report = json.loads(proc.stdout)
            item1 = next(
                it for it in report["items"] if it["tier"] == "T1" and it["id"] == 1
            )
            self.assertEqual(item1["status"], "unmet")
            self.assertEqual(item1["reason"], "stale_evidence")
            members = item1["detail"]["artifact_binding"]["members"]
            stale = [
                m
                for m in members
                if member_path(m) == "design/netlist/vco_core_supply_load.spice"
                and m["status"] == "stale"
            ]
            self.assertEqual(len(stale), 1, msg=members)

            check_proc = subprocess.run(
                [
                    *self.klt_cmd,
                    "signoff",
                    "--manifest",
                    "signoff/block-manifest.json",
                    "--repo-root",
                    str(root),
                    "--check",
                    "signoff/tier-report.json",
                    "--format",
                    "json",
                ],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                check_proc.returncode, 3, msg=check_proc.stderr or check_proc.stdout
            )
            self.assertEqual(json.loads(check_proc.stdout)["status"], "drifted")

    def test_klt_attest_item1_check_fails_when_source_removed_or_derived_altered(self):
        for mode in ("remove_source", "alter_derived"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                root = copy_signoff_tree(Path(tmp))
                subprocess.run(
                    ["git", "init", "-q"],
                    cwd=root,
                    check=True,
                    capture_output=True,
                )
                if mode == "remove_source":
                    (root / "upstream/xschem/vco_core_segment.sch").unlink()
                else:
                    derived = root / "design/netlist/vco_core_supply_load.spice"
                    derived.write_text(
                        derived.read_text(encoding="utf-8") + "\n* tampered\n",
                        encoding="utf-8",
                    )
                env = dict(os.environ)
                env.pop("KLT", None)
                proc = subprocess.run(
                    [
                        *self.klt_cmd,
                        "signoff",
                        "--attest",
                        "1",
                        "--inventory",
                        "signoff/item1-inventory.json",
                        "--check",
                        "signoff/envelopes/item1.attest.json",
                        "--format",
                        "json",
                    ],
                    cwd=root,
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 3, msg=proc.stderr or proc.stdout)
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["status"], "drifted")
                self.assertEqual(payload["fresh_status"], "fail")

    def test_klt_attest_item2_check_matches_on_clean_repo(self):
        env = dict(os.environ)
        env.pop("KLT", None)
        proc = subprocess.run(
            [
                *self.klt_cmd,
                "signoff",
                "--attest",
                "2",
                "--input",
                "layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds",
                "--inventory",
                "signoff/item2-inventory.json",
                "--check",
                "signoff/envelopes/item2.attest.json",
                "--format",
                "json",
            ],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "match")
        self.assertEqual(payload["fresh_status"], "pass")

    def test_klt_attest_item9_check_names_an_altered_testbench(self):
        rel = BenchAndHygieneAttestationTests.BENCH_FILE
        with tempfile.TemporaryDirectory() as tmp:
            root = copy_signoff_tree(Path(tmp))
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            append_byte(root / rel)
            proc = subprocess.run(
                [
                    *self.klt_cmd,
                    "signoff",
                    "--attest",
                    "9",
                    "--inventory",
                    "signoff/item9-inventory.json",
                    "--check",
                    "signoff/envelopes/item9.attest.json",
                    "--format",
                    "json",
                ],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 3, msg=proc.stderr or proc.stdout)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "drifted")
            self.assertIn(rel, json.dumps(payload["drift"]))

    def test_full_check_passes_with_live_export_regeneration(self):
        if not shutil.which("xschem"):
            self.skipTest("xschem is not available in this environment")
        import check_signoff as cs

        result = cs.check_full(REPO_ROOT, self.klt_cmd)
        self.assertEqual(result["status"], "pass", msg=result)
        self.assertEqual(result["errors"], [])


if __name__ == "__main__":
    unittest.main()
