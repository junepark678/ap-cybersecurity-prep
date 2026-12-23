"""Verify and atomically stage the ten reviewed BC and SAT compiled plans."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from apcy import bc_bank_manifest, sat_bank_manifest, sat_blueprint

ROOT = Path(__file__).resolve().parents[2]


def snapshot(manifest: dict) -> bytes:
    return (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")


def stage_bc(root: Path, staging: Path) -> None:
    # Reproduce the historical bank.json in memory, including its unit map,
    # ledger hashes and exact package proofs, before accepting the compiled files.
    manifest = bc_bank_manifest.build_manifest(root, staging=staging)
    digest = hashlib.sha256(snapshot(manifest)).hexdigest()
    pin = root / bc_bank_manifest.BATCH / "manifest.sha256"
    if pin.read_bytes() != f"{digest}  bank.json\n".encode("ascii"):
        raise ValueError("BC manifest digest differs from the accepted bank")


def stage_sat(root: Path, staging: Path) -> None:
    problems, count = sat_blueprint.check_root(root / "blueprints/sat", spec_root=root)
    if problems or count != 5:
        first = problems[0] if problems else "form count"
        raise ValueError(f"SAT blueprint validation failed: {first}")
    manifest = sat_bank_manifest.build_manifest(root, staging=staging)
    pin = root / sat_bank_manifest.BATCH / "manifest.json"
    if pin.read_bytes() != snapshot(manifest):
        raise ValueError("SAT manifest differs from the accepted forms or reviews")


def build(root: Path, output: Path) -> None:
    if output.exists():
        raise ValueError(f"output must be a new directory: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".stage-plans-", dir=output.parent))
    try:
        stage_bc(root, staging)
        stage_sat(root, staging)
        os.rename(staging, output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        build(ROOT, args.output.resolve())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"stage plans: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
