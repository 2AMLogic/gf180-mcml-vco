#!/usr/bin/env python3
"""Re-check an archived layout revision's klt reports against its own inputs (issue #120).

The reports of ``layout/fingered-core/rev<N>/`` record the paths they were run
at, ``layout/fingered-core/``, which now hold a later revision.  This stages the
archived files at those paths in a throwaway git repository and runs
``klt drc --check`` and ``klt lvs --check`` there.

    KLT=.venv/bin/klt python3 layout/replay_archived.py layout/fingered-core/rev1
"""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RUN_AT = Path("layout/fingered-core")


def stage(archive: Path, root: Path) -> list[tuple[str, Path]]:
    """Copy the archive to its run paths under ``root``; the (subcommand, report) checks to run."""
    target = root / RUN_AT
    shutil.copytree(archive, target)
    checks = []
    for kind in ("drc", "lvs"):
        reports = sorted(target.glob(f"*.{kind}.json"))
        if len(reports) != 1:
            raise ValueError(f"{archive}: expected one {kind} report, found {len(reports)}")
        checks.append((kind, reports[0].relative_to(root)))
    return checks


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    klt = shlex.split(os.environ.get("KLT", "klt"))
    if os.sep in klt[0]:
        klt[0] = os.path.abspath(klt[0])
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        checks = stage(Path(argv[0]), root)
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        for kind, report in checks:
            code = subprocess.run(klt + [kind, "--check", report.as_posix()], cwd=root).returncode
            failed += code != 0
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
