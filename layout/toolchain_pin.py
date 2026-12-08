#!/usr/bin/env python3
"""The layout/ toolchain pin: one check that every layout/ runner shares.

``layout/toolchain.json`` pins the klayout-tools (``klt``) commit the layout
flow runs against and lists the ``klt`` commands the runners under
``layout/`` invoke. This module reads that file and checks a ``klt`` build
against it, so a DRC, extraction or LVS runner never runs a command the pin
does not list, or a build that is not the pinned commit.

The check is a capability check, not a version string: ``klt --version``
reports klayout-tools' own ``pyproject.toml`` version, which lags what
commands an install has. ``klt version --format json`` reports the build's
git commit, its command list and the KLayout engine it runs on, and that is
what is compared here:

- every entry of ``klt_required_commands`` is a subcommand of ``klt --help``;
- the build's ``git_commit`` (``klt version --format json``) equals
  ``klt_last_verified_commit``;
- the build's KLayout engine equals the one the build expects
  (``klayout_version`` vs ``klayout_version_expected``).

A failed check raises :class:`PinDrift` naming the field and the two values.
Nothing here needs the PDK or klt to be installed: the check is a pure
function of the parsed ``klt version`` document and the pin file, and the
runner that calls it supplies the document.

Run from the repository root::

    python3 layout/toolchain_pin.py            # check the klt on PATH
    python3 layout/toolchain_pin.py --klt .venv/bin/klt
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN_FILE = HERE / "toolchain.json"

sys.path.insert(0, str(HERE.parent / "sim"))
from harness.strict_json import no_duplicate_keys  # noqa: E402


class PinError(ValueError):
    """The pin file itself is malformed."""


class PinDrift(RuntimeError):
    """The ``klt`` build under check is not the pinned one."""


@dataclass(frozen=True)
class ToolchainPin:
    klt_install: str
    required_commands: tuple[str, ...]
    last_verified_commit: str
    klayout_package_min: str
    path: Path


_FIELDS = {
    "klt_install": str,
    "klt_required_commands": list,
    "klt_last_verified_commit": str,
    "klayout_package_min": str,
}


def load_pin(path: Path | str = PIN_FILE) -> ToolchainPin:
    """Read ``toolchain.json``; a missing or malformed field is a :class:`PinError`."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise PinError(f"{path}: cannot read the pin file: {exc}") from exc
    try:
        data = json.loads(text, object_pairs_hook=no_duplicate_keys)
    except ValueError as exc:
        raise PinError(f"{path}: {exc}") from exc
    if not isinstance(data, dict):
        raise PinError(f"{path}: the pin file must be a JSON object")
    missing = [name for name in _FIELDS if name not in data]
    if missing:
        raise PinError(f"{path}: missing field(s) {', '.join(missing)}")
    for name, kind in _FIELDS.items():
        value = data[name]
        if not isinstance(value, kind) or (kind is str and not value.strip()):
            raise PinError(f"{path}: '{name}' must be a non-blank {kind.__name__}")
    commands = data["klt_required_commands"]
    if not commands or not all(isinstance(c, str) and c.strip() for c in commands):
        raise PinError(f"{path}: 'klt_required_commands' must be a non-empty list of command names")
    if len(set(commands)) != len(commands):
        raise PinError(f"{path}: 'klt_required_commands' lists a command twice")
    return ToolchainPin(
        klt_install=data["klt_install"],
        required_commands=tuple(commands),
        last_verified_commit=data["klt_last_verified_commit"],
        klayout_package_min=data["klayout_package_min"],
        path=path,
    )


#: One subcommand line of ``klt --help``'s usage block: four spaces, the
#: command, then two or more spaces or the end of the line. A summary that
#: wraps continues on a line indented further, so it never matches.
_HELP_COMMAND = re.compile(r"^ {4}([a-z0-9-]+)(?: {2,}|$)")


def commands_of(help_text: str) -> set[str]:
    """The subcommands ``klt --help`` lists, in order of appearance."""
    found: set[str] = set()
    for line in help_text.splitlines():
        match = _HELP_COMMAND.match(line)
        if match:
            found.add(match.group(1))
    return found


def check_build(build: dict, commands: set[str], pin: ToolchainPin) -> dict:
    """Check a parsed ``klt version --format json`` document and a command
    set (from :func:`commands_of`) against ``pin``.

    Returns the provenance a report should carry (commit, version, engine,
    the commands checked). Raises :class:`PinDrift` on any difference.
    """
    if not isinstance(build, dict):
        raise PinDrift("klt version did not report a JSON object")
    if not commands:
        raise PinDrift("klt --help listed no command")
    missing = [name for name in pin.required_commands if name not in commands]
    if missing:
        raise PinDrift(
            f"this klt build lacks {', '.join(missing)}, which layout/toolchain.json "
            f"requires; install the pin with: uv tool install \"{pin.klt_install}\""
        )
    commit = build.get("git_commit")
    if commit != pin.last_verified_commit:
        raise PinDrift(
            f"klt git commit {commit!r} is not the pinned "
            f"klt_last_verified_commit {pin.last_verified_commit!r}"
        )
    engine = build.get("klayout_version")
    expected = build.get("klayout_version_expected")
    if engine != expected:
        raise PinDrift(
            f"klt runs KLayout {engine!r} but expects {expected!r}; install the "
            "engine the pin was verified with (see layout/toolchain.json)"
        )
    return {
        "klt_version": build.get("version"),
        "klt_git_commit": commit,
        "klt_git_tag": build.get("git_tag"),
        "klt_dirty": build.get("dirty"),
        "klayout_version": engine,
        "required_commands": list(pin.required_commands),
    }


def read_build(klt: str) -> dict:
    """Run ``<klt> version --format json`` and parse it."""
    try:
        proc = subprocess.run(
            [klt, "version", "--format", "json"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        raise PinDrift(f"cannot run {klt!r}: {exc}") from exc
    if proc.returncode != 0:
        raise PinDrift(
            f"`{klt} version --format json` exited {proc.returncode}: "
            f"{(proc.stderr or proc.stdout).strip()[:400]}"
        )
    try:
        return json.loads(proc.stdout)
    except ValueError as exc:
        raise PinDrift(f"`{klt} version --format json` did not print JSON: {exc}") from exc


def read_commands(klt: str) -> set[str]:
    """The subcommands ``<klt> --help`` lists."""
    try:
        proc = subprocess.run([klt, "--help"], capture_output=True, text=True, check=False)
    except OSError as exc:
        raise PinDrift(f"cannot run {klt!r}: {exc}") from exc
    if proc.returncode != 0:
        raise PinDrift(f"`{klt} --help` exited {proc.returncode}")
    return commands_of(proc.stdout)


def check(klt: str, pin: ToolchainPin | None = None) -> dict:
    """Check the ``klt`` executable ``klt`` against the pin; returns the provenance."""
    pin = pin or load_pin()
    return check_build(read_build(klt), read_commands(klt), pin)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--klt", default="klt", help="klt executable to check (default: klt on PATH)")
    parser.add_argument("--pin", default=str(PIN_FILE), help="pin file to check against")
    args = parser.parse_args(argv)
    try:
        provenance = check(args.klt, load_pin(args.pin))
    except (PinError, PinDrift) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 3
    for key, value in provenance.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
