"""Verify and atomically stage the ten reviewed BC and SAT compiled plans."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from apcy import bc_blueprint, bc_items, bc_ledger, sat_blueprint, sat_items, versioned

ROOT = Path(__file__).resolve().parents[2]
BC_NAMES = tuple(f"bc-{n}" for n in range(1, 6))
SAT_NAMES = tuple(f"sat-{n}" for n in range(1, 6))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_proof(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9._/-]+)", line)
        if not match or match[2] in entries or ".." in Path(match[2]).parts:
            raise ValueError(f"{path}: invalid or duplicate proof entry")
        entries[match[2]] = match[1]
    if not entries:
        raise ValueError(f"{path}: empty proof")
    return entries


def inventory(folder: Path, prefix: str) -> dict[str, str]:
    return {
        f"{prefix}/{p.relative_to(folder).as_posix()}": digest(p)
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


def verify_exact(proof: dict[str, str], actual: dict[str, str], label: str) -> None:
    if set(proof) != set(actual):
        raise ValueError(f"{label}: proof paths differ (missing or extra files)")
    for name, value in actual.items():
        if proof[name] != value:
            raise ValueError(f"{label}: digest mismatch for {name}")


def compile_bc(root: Path, dest: Path, name: str, validated: bool = False) -> None:
    blueprints = root / "blueprints/calculus-bc"
    if not validated:
        problems, _, count = bc_blueprint.run_check(blueprints, BC_NAMES)
        if problems or count != 5:
            raise ValueError("BC blueprint validation failed: " + "; ".join(problems[:5]))
    form, errors = bc_blueprint.load_form(blueprints / f"{name}.yaml")
    if errors or form is None:
        raise ValueError(f"{name}: invalid blueprint")
    item_root = root / "items/calculus-bc"
    items, errors = bc_items.load_form_items(item_root, name)
    if errors or set(items) != {x["id"] for x in form["slots"] + form["frq"]}:
        raise ValueError(f"{name}: invalid or incomplete item identities")
    base = item_root / name
    errors = bc_items.check_form(form, items, base)
    if errors:
        raise ValueError(f"{name}: item validation failed: {errors[0]}")
    ledger_path = root / "reviews/calculus-bc" / name / "checks.yaml"
    problems, _ = bc_ledger.run_ledger_check(
        ledger_path, blueprints, bc_items.hashes(items, base), complete=True
    )
    if problems:
        raise ValueError(f"{name}: review ledger validation failed: {problems[0]}")
    with tempfile.TemporaryDirectory(prefix="stage-bc-") as temporary:
        source, compiled = Path(temporary) / "src", dest
        bc_items.plan_source(form, items, base, source)
        versioned.compile_plan(source, compiled)
        proof = read_proof(root / "reviews/calculus-bc/batch/bank.sha256")
        actual = inventory(source, f"{name}/src") | inventory(compiled, f"{name}/compiled")
    subset = {k: v for k, v in proof.items() if k.startswith((f"{name}/src/", f"{name}/compiled/"))}
    verify_exact(subset, actual, name)


def compile_sat(root: Path, dest: Path, name: str, validated: bool = False) -> None:
    blueprints = root / "blueprints/sat"
    if not validated:
        problems, count = sat_blueprint.check_root(blueprints, spec_root=root)
        if problems or count != 5:
            first = problems[0] if problems else "form count"
            raise ValueError("SAT blueprint validation failed: " + str(first))
    record, errors = sat_blueprint.load_form(blueprints / f"{name}.yaml")
    if errors or not isinstance(record, dict):
        raise ValueError(f"{name}: invalid blueprint")
    base = root / "items/sat" / name
    items, errors = sat_items.load_form_items(root / "items/sat", name)
    slots = sat_items.reservations(record)
    if errors or set(items) != set(slots):
        raise ValueError(f"{name}: invalid or incomplete item identities")
    errors = sat_items.check_form(record, items, base)
    if errors:
        raise ValueError(f"{name}: item validation failed: {errors[0]}")
    proof = read_proof(root / "reviews/sat" / name / "proof.sha256")
    with tempfile.TemporaryDirectory(prefix="stage-sat-") as temporary:
        source, compiled = Path(temporary) / "source", dest
        sat_items.plan_source(record, items, base, source, complete=True)
        versioned.compile_plan(source, compiled)
        actual = inventory(source, "source") | inventory(compiled, "package")
        subset = {k: v for k, v in proof.items() if k.startswith(("source/", "package/"))}
        verify_exact(subset, actual, name)
    manifest_path = root / "reviews/sat/batch/manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schema") != "apcy.sat-bank-manifest/1":
        raise ValueError("SAT manifest has invalid schema")
    proof_name = f"reviews/sat/{name}/proof.sha256"
    listed = manifest.get("reviews")
    if not isinstance(listed, list):
        raise ValueError("SAT manifest has invalid reviews list")
    if any(
        not isinstance(entry, dict)
        or not isinstance(entry.get("path"), str)
        or not isinstance(entry.get("sha256"), str)
        or not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
        for entry in listed
    ):
        raise ValueError("SAT manifest has malformed review entry")
    if len({entry["path"] for entry in listed}) != len(listed):
        raise ValueError("SAT manifest has duplicate review path")
    proof_entry = next(
        (entry for entry in listed if isinstance(entry, dict) and entry.get("path") == proof_name),
        None,
    )
    if proof_entry is None:
        raise ValueError(f"{name}: SAT manifest proof path mismatch")
    proof_path = root / "reviews/sat" / name / "proof.sha256"
    if proof_entry.get("sha256") != digest(proof_path):
        raise ValueError(f"{name}: SAT manifest proof digest mismatch")


def validate_roots(root: Path) -> None:
    problems, _, count = bc_blueprint.run_check(root / "blueprints/calculus-bc", BC_NAMES)
    if problems or count != 5:
        raise ValueError("BC blueprint validation failed: " + "; ".join(problems[:5]))
    problems, count = sat_blueprint.check_root(root / "blueprints/sat", spec_root=root)
    if problems or count != 5:
        first = problems[0] if problems else "form count"
        raise ValueError("SAT blueprint validation failed: " + str(first))


def build(root: Path, output: Path) -> None:
    if output.exists():
        raise ValueError(f"output must be a new directory: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".stage-plans-", dir=output.parent))
    try:
        validate_roots(root)
        for name in (*BC_NAMES, *SAT_NAMES):
            destination = staging / name
            destination.mkdir()
            (compile_bc if name.startswith("bc-") else compile_sat)(root, destination, name, True)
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
