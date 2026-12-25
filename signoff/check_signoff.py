#!/usr/bin/env python3
"""Check the MCML VCO T1 baseline signoff manifest, envelopes and tier report.

Usage from the repository root::

    python3 signoff/check_signoff.py --offline [--format text|json]
    python3 signoff/check_signoff.py [--format text|json]
    python3 signoff/check_signoff.py --repo-root DIR [--offline] [--format json]

``--offline`` verifies the manifest contract, bound source hashes, derived
netlist hashes and offline exporter check, distinct layout variants and offline
join check, attestation set digests, DRC coverage disclosure parity, and
committed tier-report consistency without needing klt, xschem or the PDK.

The default full mode runs every offline check plus the repository-pinned klt
checks: live netlist regeneration (``design/export_netlist.py --check
--require-tools``), ``klt signoff --attest 1 --check``, ``klt signoff --attest
2 --check``, ``klt signoff --manifest --check``, and ``klt env-provenance
lint-envelope``. It also runs ``klt signoff --attest 9 --check`` and
``--attest 10 --check``. Offline, the item-9 and item-10 envelopes are held to
their inventories and bound file hashes, and the item-9 inventory to the benches
under ``sim/``; no declared command is run.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

SIGNOFF_DIR = Path(__file__).resolve().parent
REPO_ROOT = SIGNOFF_DIR.parent

sys.path.insert(0, str(REPO_ROOT / "sim"))
from harness.strict_json import no_duplicate_keys

PINNED_KLT_VERSION = "0.10.0"
PINNED_KLAYOUT_VERSION = "0.30.13"
DEFAULT_KLT_CMD = (
    "uvx",
    "--with",
    f"klayout=={PINNED_KLAYOUT_VERSION}",
    "--from",
    f"klayout-tools=={PINNED_KLT_VERSION}",
    "klt",
)

HOST_PATH_RE = re.compile(r"(?<![\w>])/(?:home|Users|tmp|root)/")
SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")

COMMITTED_ENVELOPE_PATHS = (
    "signoff/envelopes/item1.attest.json",
    "signoff/envelopes/item2.attest.json",
    "signoff/envelopes/item9.attest.json",
    "signoff/envelopes/item10.attest.json",
    "signoff/tier-report.json",
)


def sha256_file(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def input_set_digest(members: Sequence[tuple[str, str]]) -> str:
    lines = [
        f"{digest.removeprefix('sha256:')}  {rel_path}\n"
        for rel_path, digest in sorted(members, key=lambda pair: pair[0])
    ]
    return "sha256:" + hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()


def load_json_strict(path: Path) -> dict[str, Any]:
    data = json.loads(
        path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys
    )
    if not isinstance(data, dict):
        raise TypeError(f"{path}: expected a JSON object")
    return data


def _member_path_str(entry: dict[str, Any]) -> str:
    raw = entry.get("path")
    if isinstance(raw, dict):
        return str(raw.get("path", ""))
    return str(raw or "")


def _record_check(
    checks: list[dict[str, Any]],
    errors: list[str],
    name: str,
    check_errors: list[str],
    detail: dict[str, Any] | None = None,
) -> None:
    passed = not check_errors
    entry: dict[str, Any] = {"name": name, "passed": passed}
    if detail is not None:
        entry["detail"] = detail
    if check_errors:
        entry["errors"] = list(check_errors)
        errors.extend(check_errors)
    checks.append(entry)


def _check_manifest(repo_root: Path) -> tuple[dict[str, Any] | None, list[str]]:
    path = repo_root / "signoff/block-manifest.json"
    if not path.is_file():
        return None, ["signoff/block-manifest.json: missing"]
    try:
        manifest = load_json_strict(path)
    except (OSError, ValueError, TypeError) as exc:
        return None, [f"signoff/block-manifest.json: {exc}"]

    errs: list[str] = []
    if manifest.get("block") != "gf180-mcml-vco":
        errs.append(f"block must be 'gf180-mcml-vco', got {manifest.get('block')!r}")
    if manifest.get("kind") != "analog":
        errs.append(f"kind must be 'analog', got {manifest.get('kind')!r}")

    upstream = manifest.get("upstream_source")
    if not isinstance(upstream, dict):
        errs.append("upstream_source must be an object")
    else:
        if (
            not isinstance(upstream.get("repository"), str)
            or not upstream["repository"].strip()
        ):
            errs.append("upstream_source.repository must be a non-empty string")
        commit = upstream.get("commit")
        if not isinstance(commit, str) or not COMMIT_RE.match(commit):
            errs.append("upstream_source.commit must be a 40-char lowercase hex SHA")

    dut = manifest.get("dut_revision")
    if not isinstance(dut, dict):
        errs.append("dut_revision must be an object")
    else:
        if not isinstance(dut.get("id"), str) or not dut["id"].strip():
            errs.append("dut_revision.id must be a non-empty string")
        if dut.get("active_layout_variant") != "joined-loop-nodes":
            errs.append(
                "dut_revision.active_layout_variant must be 'joined-loop-nodes'"
            )
        spec = dut.get("spec")
        if not isinstance(spec, dict) or spec.get("ratified") is not False:
            errs.append(
                "dut_revision.spec must mark ratified=false while spec/target-spec.md is proposed"
            )

    variants = manifest.get("layout_variants")
    if not isinstance(variants, dict):
        errs.append("layout_variants must be an object")
    else:
        orig = variants.get("original_upstream")
        joined = variants.get("joined_loop_variant")
        if not isinstance(orig, dict) or not isinstance(joined, dict):
            errs.append(
                "layout_variants must declare both original_upstream and joined_loop_variant"
            )
        else:
            if orig.get("gds") != "upstream/gds/tt_um_mcml_vco.gds":
                errs.append(
                    "layout_variants.original_upstream.gds must name upstream/gds/tt_um_mcml_vco.gds"
                )
            if (
                joined.get("gds")
                != "layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds"
            ):
                errs.append(
                    "layout_variants.joined_loop_variant.gds must name layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds"
                )
            if orig.get("gds") == joined.get("gds"):
                errs.append(
                    "layout_variants must distinguish original_upstream from joined_loop_variant"
                )
            if orig.get("sha256") == joined.get("sha256"):
                errs.append(
                    "layout_variants hashes must differ between original_upstream and joined_loop_variant"
                )

    if manifest.get("require_coverage_disclosure") is not True:
        errs.append("require_coverage_disclosure must be true")

    spec_rows = manifest.get("spec_rows")
    if (
        not isinstance(spec_rows, dict)
        or not isinstance(spec_rows.get("5"), list)
        or not spec_rows["5"]
    ):
        errs.append("spec_rows['5'] must list the draft spec rows")
    else:
        for row in spec_rows["5"]:
            if not isinstance(row, dict) or row.get("ratified") is not False:
                errs.append(f"spec_rows['5'] entry must mark ratified=false: {row!r}")

    unmet = manifest.get("unmet_items")
    if not isinstance(unmet, dict):
        errs.append("unmet_items must be an object listing unmet T1 items")
    else:
        for item_id in ("4", "5", "6", "7", "8", "11"):
            entry = unmet.get(item_id)
            if not isinstance(entry, dict) or entry.get("status") != "unmet":
                errs.append(
                    f"unmet_items['{item_id}'] must be recorded with status='unmet'"
                )

    return manifest, errs


def _check_bound_sources_and_derived(
    repo_root: Path, manifest: dict[str, Any]
) -> tuple[list[str], list[str]]:
    source_errs: list[str] = []
    derived_errs: list[str] = []

    inv_path = repo_root / "signoff/item1-inventory.json"
    if not inv_path.is_file():
        return ["signoff/item1-inventory.json: missing"], [
            "signoff/item1-inventory.json: missing"
        ]
    try:
        inv = load_json_strict(inv_path)
    except (OSError, ValueError, TypeError) as exc:
        return [f"signoff/item1-inventory.json: {exc}"], [
            f"signoff/item1-inventory.json: {exc}"
        ]

    src_inv = manifest.get("source_inventory")
    if not isinstance(src_inv, dict):
        return ["source_inventory missing from manifest"], [
            "source_inventory missing from manifest"
        ]

    manifest_sources = src_inv.get("sources")
    manifest_derived = src_inv.get("derived")
    if not isinstance(manifest_sources, list) or not manifest_sources:
        source_errs.append("source_inventory.sources must be a non-empty list")
        manifest_sources = []
    if not isinstance(manifest_derived, list) or not manifest_derived:
        derived_errs.append("source_inventory.derived must be a non-empty list")
        manifest_derived = []

    inv_sources = list(inv.get("sources", []))
    manifest_source_paths = [
        e["path"] for e in manifest_sources if isinstance(e, dict) and "path" in e
    ]
    if sorted(inv_sources) != sorted(manifest_source_paths):
        source_errs.append(
            f"source list mismatch between manifest ({manifest_source_paths}) and signoff/item1-inventory.json ({inv_sources})"
        )

    for entry in manifest_sources:
        rel = entry.get("path", "")
        expected = entry.get("sha256", "")
        full = repo_root / rel
        if not full.is_file():
            source_errs.append(f"bound source missing: {rel}")
            continue
        actual = sha256_file(full)
        if actual != expected:
            source_errs.append(
                f"bound source hash mismatch: {rel} (expected {expected}, got {actual})"
            )

    inv_derived_paths = [
        e["path"] for e in inv.get("derived", []) if isinstance(e, dict) and "path" in e
    ]
    manifest_derived_paths = [
        e["path"] for e in manifest_derived if isinstance(e, dict) and "path" in e
    ]
    if sorted(inv_derived_paths) != sorted(manifest_derived_paths):
        derived_errs.append(
            f"derived list mismatch between manifest ({manifest_derived_paths}) and signoff/item1-inventory.json ({inv_derived_paths})"
        )

    for entry in manifest_derived:
        rel = entry.get("path", "")
        expected = entry.get("sha256", "")
        if not entry.get("generator"):
            derived_errs.append(
                f"derived artifact missing generator declaration: {rel}"
            )
        full = repo_root / rel
        if not full.is_file():
            derived_errs.append(f"derived artifact missing: {rel}")
            continue
        actual = sha256_file(full)
        if actual != expected:
            derived_errs.append(
                f"derived artifact hash mismatch: {rel} (expected {expected}, got {actual})"
            )

    exporter = repo_root / "design/export_netlist.py"
    if not exporter.is_file():
        derived_errs.append("design/export_netlist.py: missing")
    else:
        proc = subprocess.run(
            [sys.executable, str(exporter), "--check", "--offline"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            msg = (proc.stderr or proc.stdout).strip().splitlines()
            tail = msg[-1] if msg else f"exit {proc.returncode}"
            derived_errs.append(
                f"design/export_netlist.py --check --offline failed: {tail}"
            )

    return source_errs, derived_errs


def _check_layout_variants(repo_root: Path, manifest: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    variants = manifest.get("layout_variants", {})
    for key in ("original_upstream", "joined_loop_variant"):
        entry = variants.get(key)
        if not isinstance(entry, dict):
            errs.append(f"layout_variants.{key}: missing")
            continue
        rel = entry.get("gds", "")
        expected = entry.get("sha256", "")
        full = repo_root / rel
        if not full.is_file():
            errs.append(f"layout GDS missing: {rel}")
            continue
        actual = sha256_file(full)
        if actual != expected:
            errs.append(
                f"layout GDS hash mismatch: {rel} (expected {expected}, got {actual})"
            )

    join_script = repo_root / "layout/join_loop_nodes.py"
    if not join_script.is_file():
        errs.append("layout/join_loop_nodes.py: missing")
    else:
        proc = subprocess.run(
            [sys.executable, str(join_script), "--check", "--offline"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            msg = (proc.stderr or proc.stdout).strip().splitlines()
            tail = msg[-1] if msg else f"exit {proc.returncode}"
            errs.append(f"layout/join_loop_nodes.py --check --offline failed: {tail}")

    return errs


def _check_attested_envelope(
    repo_root: Path,
    manifest: dict[str, Any],
    item_key: str,
    expected_t1_item: int,
    required_paths: set[str],
) -> list[str]:
    errs: list[str] = []
    evidence = manifest.get("evidence", {})
    entry = evidence.get(item_key)
    if not isinstance(entry, dict):
        return [f"evidence['{item_key}'] must be an object with file and content_hash"]
    env_rel = entry.get("file", "")
    pinned_hash = entry.get("content_hash", "")
    env_path = repo_root / env_rel
    if not env_path.is_file():
        return [f"evidence['{item_key}'] file missing: {env_rel}"]
    try:
        env = load_json_strict(env_path)
    except (OSError, ValueError, TypeError) as exc:
        return [f"{env_rel}: {exc}"]

    if env.get("kind") != "generic":
        errs.append(f"{env_rel}: kind must be 'generic'")
    if env.get("t1_item") != expected_t1_item:
        errs.append(f"{env_rel}: t1_item must be {expected_t1_item}")
    if env.get("status") != "pass":
        errs.append(f"{env_rel}: status must be 'pass', got {env.get('status')!r}")

    prov_input = (env.get("provenance") or {}).get("input") or {}
    paths = prov_input.get("paths")
    if not isinstance(paths, list) or not paths:
        errs.append(f"{env_rel}: provenance.input.paths must be a non-empty list")
        return errs

    members: list[tuple[str, str]] = []
    seen_paths: set[str] = set()
    for member in paths:
        rel = _member_path_str(member)
        recorded = member.get("content_hash", "")
        seen_paths.add(rel)
        members.append((rel, recorded))
        full = repo_root / rel
        if not full.is_file():
            errs.append(f"{env_rel}: bound member missing: {rel}")
            continue
        actual = sha256_file(full)
        if actual != recorded:
            errs.append(
                f"{env_rel}: bound member hash mismatch: {rel} (expected {recorded}, got {actual})"
            )

    missing_required = sorted(required_paths - seen_paths)
    if missing_required:
        errs.append(f"{env_rel}: bound paths omit required files: {missing_required}")

    computed_set_digest = input_set_digest(members)
    recorded_set_digest = prov_input.get("content_hash")
    if computed_set_digest != recorded_set_digest:
        errs.append(
            f"{env_rel}: provenance.input.content_hash ({recorded_set_digest}) != computed set digest ({computed_set_digest})"
        )
    if pinned_hash != recorded_set_digest:
        errs.append(
            f"evidence['{item_key}'].content_hash ({pinned_hash}) != {env_rel} provenance.input.content_hash ({recorded_set_digest})"
        )

    return errs


def missing_bench_coverage(repo_root: Path, inventory: dict[str, Any]) -> list[str]:
    """Hold the item-9 inventory to the tree: every experiment under ``sim/``
    with a ``testbench/`` or a committed record must be listed, with every file
    of its ``testbench/`` directory bound."""
    errs: list[str] = []
    entries = {
        e["path"]: e
        for e in inventory.get("testbenches", [])
        if isinstance(e, dict) and "path" in e
    }
    slugs = {p.parent.name for p in repo_root.glob("sim/*/testbench")}
    slugs |= {p.parent.parent.name for p in repo_root.glob("sim/*/records/*.md")}
    for slug in sorted(slugs):
        manifest_rel = f"sim/{slug}/testbench/tb.json"
        entry = entries.get(manifest_rel)
        if entry is None:
            errs.append(f"item-9 inventory omits bench {slug} ({manifest_rel})")
            continue
        bound = {manifest_rel, *entry.get("depends_on", [])}
        for path in sorted((repo_root / "sim" / slug / "testbench").rglob("*")):
            rel = path.relative_to(repo_root).as_posix()
            if path.is_file() and "__pycache__" not in rel and rel not in bound:
                errs.append(f"item-9 inventory does not bind {rel}")
        argv = (entry.get("cold_start") or {}).get("argv") or []
        documented = (entry.get("cold_start") or {}).get("documented_argv") or []
        if argv[-1:] != [slug] or slug not in documented:
            errs.append(f"item-9 cold start for {slug} must name that bench")
    return errs


def _inventory_paths(item: int, inventory: dict[str, Any]) -> set[str]:
    if item == 9:
        paths: set[str] = set()
        for entry in inventory.get("testbenches", []):
            paths.add(entry["path"])
            paths.update(entry.get("depends_on", []))
        return paths
    return {
        e["path"] if isinstance(e, dict) else e for e in inventory.get("hygiene", [])
    }


def _check_inventory_envelope(
    repo_root: Path, manifest: dict[str, Any], item: int
) -> list[str]:
    """Items 9 and 10: the manifest pins the inventory, and each ``present``
    check pins one file (or, presence-only, only its existence)."""
    inv_rel = f"signoff/item{item}-inventory.json"
    env_rel = f"signoff/envelopes/item{item}.attest.json"
    entry = (manifest.get("evidence") or {}).get(str(item))
    if not isinstance(entry, dict) or entry.get("file") != env_rel:
        return [f"evidence['{item}'] must cite {env_rel}"]
    try:
        env = load_json_strict(repo_root / env_rel)
        inventory = load_json_strict(repo_root / inv_rel)
        declared = _inventory_paths(item, inventory)
        inv_hash = sha256_file(repo_root / inv_rel)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return [f"{env_rel} / {inv_rel}: {exc}"]

    errs: list[str] = []
    if env.get("t1_item") != item or env.get("status") != "pass":
        errs.append(f"{env_rel}: must be a passing T1 item {item} envelope")
    pinned = ((env.get("provenance") or {}).get("input") or {}).get("content_hash")
    if not pinned == inv_hash == entry.get("content_hash"):
        errs.append(
            f"{inv_rel}: hash ({inv_hash}) must equal the envelope's ({pinned}) "
            f"and the manifest pin ({entry.get('content_hash')})"
        )
    attested: set[str] = set()
    for check in (env.get("attestation") or {}).get("checks", []):
        if check.get("check") != "present":
            continue
        rel = check.get("path", "")
        attested.add(rel)
        full = repo_root / rel
        if not full.is_file():
            errs.append(f"{env_rel}: bound member missing: {rel}")
        elif check.get("attest") != "presence":
            actual = sha256_file(full)
            if actual != check.get("content_hash"):
                errs.append(
                    f"{env_rel}: bound member hash mismatch: {rel} "
                    f"(expected {check.get('content_hash')}, got {actual})"
                )
    if attested != declared:
        errs.append(
            f"{env_rel}: attested paths differ from {inv_rel}: "
            f"{sorted(attested ^ declared)}"
        )
    if item == 9:
        errs.extend(missing_bench_coverage(repo_root, inventory))
    return errs


def _check_physical_envelopes(repo_root: Path, manifest: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    active_gds = (manifest.get("dut_revision") or {}).get("active_layout_gds", "")
    active_sha = (manifest.get("dut_revision") or {}).get("active_layout_sha256", "")
    evidence = manifest.get("evidence", {})

    for key, expected_status in (("3", "clean"), ("4", "mismatch")):
        entry = evidence.get(key)
        if not isinstance(entry, dict):
            errs.append(f"evidence['{key}'] must be an object")
            continue
        rel = entry.get("file", "")
        full = repo_root / rel
        if not full.is_file():
            errs.append(f"evidence['{key}'] file missing: {rel}")
            continue
        try:
            doc = load_json_strict(full)
        except (OSError, ValueError, TypeError) as exc:
            errs.append(f"{rel}: {exc}")
            continue
        if doc.get("status") != expected_status:
            errs.append(
                f"{rel}: expected status {expected_status!r}, got {doc.get('status')!r}"
            )
        env_hash = ((doc.get("provenance") or {}).get("input") or {}).get(
            "content_hash"
        )
        if entry.get("content_hash") != active_sha or env_hash != active_sha:
            errs.append(
                f"{rel}: input hash ({env_hash}) / pin ({entry.get('content_hash')}) must match {active_gds} ({active_sha})"
            )
        if key == "3":
            disclosed = entry.get("coverage_disclosed")
            cov = doc.get("coverage") or {}
            if not isinstance(disclosed, dict):
                errs.append("evidence['3'].coverage_disclosed must be present")
            else:
                expected_cov = {
                    "layers_in_stream_without_rules": set(
                        cov.get("layers_in_stream_without_rules", [])
                    ),
                    "rules_skipped": {
                        r["id"] if isinstance(r, dict) else r
                        for r in cov.get("rules_skipped", [])
                    },
                    "deck_scope": set(cov.get("deck_scope", [])),
                }
                for field, expected_set in expected_cov.items():
                    claimed = set(disclosed.get(field, []))
                    if claimed != expected_set:
                        errs.append(
                            f"evidence['3'].coverage_disclosed.{field} disagrees with {rel}"
                        )

    return errs


def _check_tier_report(repo_root: Path) -> list[str]:
    errs: list[str] = []
    report_path = repo_root / "signoff/tier-report.json"
    if not report_path.is_file():
        return ["signoff/tier-report.json: missing"]
    try:
        report = load_json_strict(report_path)
    except (OSError, ValueError, TypeError) as exc:
        return [f"signoff/tier-report.json: {exc}"]

    if report.get("block") != "gf180-mcml-vco" or report.get("kind") != "analog":
        errs.append("signoff/tier-report.json: block/kind mismatch")
    if report.get("tier") is not None:
        errs.append(
            f"signoff/tier-report.json: expected tier=null, got {report.get('tier')!r}"
        )
    if report.get("t1_item_count") != 11 or report.get("t1_met_count") != 5:
        errs.append(
            f"signoff/tier-report.json: expected 5/11 T1 items met, got {report.get('t1_met_count')}/{report.get('t1_item_count')}"
        )

    by_key = {(it.get("tier"), it.get("id")): it for it in report.get("items", [])}
    for item_id in (1, 2, 3, 9, 10):
        if (by_key.get(("T1", item_id)) or {}).get("status") != "met":
            errs.append(
                f"signoff/tier-report.json: expected T1 #{item_id} status='met'"
            )
    for item_id in (4, 5, 6, 7, 8, 11):
        if (by_key.get(("T1", item_id)) or {}).get("status") != "unmet":
            errs.append(
                f"signoff/tier-report.json: expected T1 #{item_id} status='unmet'"
            )
    for tier in ("T2", "T3", "T4"):
        if (by_key.get((tier, None)) or {}).get("status") != "unmet":
            errs.append(f"signoff/tier-report.json: expected {tier} status='unmet'")

    item4 = by_key.get(("T1", 4)) or {}
    if item4.get("reason") != "check_failed" or item4.get("citation") is not None:
        errs.append(
            "signoff/tier-report.json: T1 #4 must be unmet/check_failed with citation=null"
        )
    item5 = by_key.get(("T1", 5)) or {}
    if item5.get("reason") != "partial_coverage" or not (item5.get("detail") or {}).get(
        "unratified_rows"
    ):
        errs.append(
            "signoff/tier-report.json: T1 #5 must be unmet/partial_coverage with unratified_rows"
        )

    for rel in COMMITTED_ENVELOPE_PATHS:
        full = repo_root / rel
        if full.is_file() and HOST_PATH_RE.search(full.read_text(encoding="utf-8")):
            errs.append(f"{rel}: leaked absolute host path")

    return errs


def check_offline(repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    repo_root = Path(repo_root).resolve()
    checks: list[dict[str, Any]] = []
    errors: list[str] = []

    manifest, manifest_errs = _check_manifest(repo_root)
    _record_check(checks, errors, "manifest_contract", manifest_errs)

    if manifest is not None:
        src_errs, derived_errs = _check_bound_sources_and_derived(repo_root, manifest)
        _record_check(checks, errors, "bound_sources", src_errs)
        _record_check(checks, errors, "derived_netlists", derived_errs)

        layout_errs = _check_layout_variants(repo_root, manifest)
        _record_check(checks, errors, "layout_variants", layout_errs)

        src_inv = manifest.get("source_inventory") or {}
        req_item1 = (
            {
                e["path"]
                for e in src_inv.get("sources", [])
                if isinstance(e, dict) and "path" in e
            }
            | {
                e["path"]
                for e in src_inv.get("derived", [])
                if isinstance(e, dict) and "path" in e
            }
            | {"signoff/item1-inventory.json"}
        )
        item1_errs = _check_attested_envelope(repo_root, manifest, "1", 1, req_item1)
        _record_check(checks, errors, "item1_envelope_binding", item1_errs)

        req_item2 = {
            "upstream/gds/tt_um_mcml_vco.gds",
            "layout/join_loop_nodes.py",
            "layout/joined-loop-nodes/vias.json",
            "layout/joined-loop-nodes/tt_um_mcml_vco_joined.gds",
        }
        item2_errs = _check_attested_envelope(repo_root, manifest, "2", 2, req_item2)
        _record_check(checks, errors, "item2_envelope_binding", item2_errs)

        for item in (9, 10):
            _record_check(
                checks,
                errors,
                f"item{item}_envelope_binding",
                _check_inventory_envelope(repo_root, manifest, item),
            )

        phys_errs = _check_physical_envelopes(repo_root, manifest)
        _record_check(checks, errors, "physical_envelopes_binding", phys_errs)

    tier_errs = _check_tier_report(repo_root)
    _record_check(checks, errors, "tier_report_consistency", tier_errs)

    dut_id = (
        (manifest.get("dut_revision") or {}).get("id")
        if isinstance(manifest, dict)
        else None
    )
    block_name = manifest.get("block") if isinstance(manifest, dict) else None
    return {
        "schema_version": 1,
        "mode": "offline",
        "status": "pass" if not errors else "fail",
        "block": block_name,
        "dut_revision": dut_id,
        "check_count": len(checks),
        "passed_count": sum(1 for c in checks if c["passed"]),
        "checks": checks,
        "errors": errors,
    }


def _resolve_klt_cmd(klt_override: str | None = None) -> list[str]:
    if klt_override:
        return shlex.split(klt_override)
    if os.environ.get("KLT"):
        return shlex.split(os.environ["KLT"])
    return list(DEFAULT_KLT_CMD)


def check_full(
    repo_root: Path = REPO_ROOT,
    klt_cmd: Sequence[str] | None = None,
) -> dict[str, Any]:
    repo_root = Path(repo_root).resolve()
    cmd = list(klt_cmd) if klt_cmd is not None else _resolve_klt_cmd()
    result = check_offline(repo_root)
    checks: list[dict[str, Any]] = list(result["checks"])
    errors: list[str] = list(result["errors"])

    export_env = dict(os.environ)
    export_env["KLT"] = shlex.join(cmd)
    export_proc = subprocess.run(
        [
            sys.executable,
            str(repo_root / "design/export_netlist.py"),
            "--check",
            "--require-tools",
        ],
        cwd=repo_root,
        env=export_env,
        capture_output=True,
        text=True,
        check=False,
    )
    export_errs = (
        []
        if export_proc.returncode == 0
        else [
            (
                f"design/export_netlist.py --check --require-tools exited {export_proc.returncode}: "
                f"{(export_proc.stderr or export_proc.stdout).strip()[:400]}"
            )
        ]
    )
    _record_check(
        checks,
        errors,
        "export_regeneration",
        export_errs,
        detail={"exit_status": export_proc.returncode},
    )

    klt_env = dict(os.environ)
    klt_env.pop("KLT", None)
    klt_steps = [
        (
            "klt_attest_item1",
            [
                *cmd,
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
            "match",
        ),
        (
            "klt_attest_item2",
            [
                *cmd,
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
            "match",
        ),
        *(
            (
                f"klt_attest_item{item}",
                [
                    *cmd,
                    "signoff",
                    "--attest",
                    str(item),
                    "--inventory",
                    f"signoff/item{item}-inventory.json",
                    "--check",
                    f"signoff/envelopes/item{item}.attest.json",
                    "--format",
                    "json",
                ],
                "match",
            )
            for item in (9, 10)
        ),
        (
            "klt_manifest_check",
            [
                *cmd,
                "signoff",
                "--manifest",
                "signoff/block-manifest.json",
                *(
                    ["--repo-root", str(repo_root)]
                    if not (repo_root / ".git").exists()
                    else []
                ),
                "--check",
                "signoff/tier-report.json",
                "--format",
                "json",
            ],
            "match",
        ),
        (
            "klt_env_provenance_lint",
            [
                *cmd,
                "env-provenance",
                "lint-envelope",
                *COMMITTED_ENVELOPE_PATHS,
                "--format",
                "json",
            ],
            "clean",
        ),
    ]

    for name, argv, expected_status in klt_steps:
        proc = subprocess.run(
            argv,
            cwd=repo_root,
            env=klt_env,
            capture_output=True,
            text=True,
            check=False,
        )
        step_errs: list[str] = []
        observed_status: str | None = None
        if proc.returncode != 0:
            step_errs.append(
                f"{name} exited {proc.returncode}: {(proc.stderr or proc.stdout).strip()[:400]}"
            )
        else:
            try:
                payload = json.loads(proc.stdout)
                observed_status = payload.get("status")
                if observed_status != expected_status:
                    step_errs.append(
                        f"{name} reported status={observed_status!r}, expected {expected_status!r}"
                    )
            except ValueError as exc:
                step_errs.append(f"{name} did not emit valid JSON: {exc}")
        _record_check(
            checks,
            errors,
            name,
            step_errs,
            detail={"exit_status": proc.returncode, "status": observed_status},
        )

    return {
        "schema_version": 1,
        "mode": "full",
        "status": "pass" if not errors else "fail",
        "block": result["block"],
        "dut_revision": result["dut_revision"],
        "pinned_klt": PINNED_KLT_VERSION,
        "check_count": len(checks),
        "passed_count": sum(1 for c in checks if c["passed"]),
        "checks": checks,
        "errors": errors,
    }


def _format_text(result: dict[str, Any]) -> str:
    lines = [
        (
            f"signoff check ({result['mode']}): {result['status'].upper()} "
            f"({result['passed_count']}/{result['check_count']} checks passed)"
        ),
        f"block: {result.get('block')}  dut_revision: {result.get('dut_revision')}",
    ]
    for check in result["checks"]:
        tag = "PASS" if check["passed"] else "FAIL"
        lines.append(f"  [{tag}] {check['name']}")
        for err in check.get("errors", []):
            lines.append(f"         {err}")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify the MCML VCO signoff manifest, envelopes and tier report."
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="run offline manifest, hash and contract checks without invoking klt or xschem",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=REPO_ROOT,
        help="repository checkout root to check (default: this checkout)",
    )
    parser.add_argument(
        "--klt",
        default=None,
        help="override the pinned klt command (default: uvx --with klayout==0.30.13 --from klayout-tools==0.10.0 klt)",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="output format (default: text)",
    )
    args = parser.parse_args(argv)

    if args.offline:
        result = check_offline(args.repo_root)
    else:
        result = check_full(args.repo_root, _resolve_klt_cmd(args.klt))

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(_format_text(result))

    return 0 if result["status"] == "pass" else 3


if __name__ == "__main__":
    raise SystemExit(main())
