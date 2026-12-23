"""Offline deterministic inventory and proof checker for the complete SAT practice bank."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

from apcy import sat_blueprint as blueprint
from apcy import sat_blueprint_constants as K
from apcy import sat_evidence, sat_items, versioned
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[2]
REVIEWS = Path("reviews/sat")
BATCH = REVIEWS / "batch"
FORMS = tuple(f"sat-{n}" for n in range(1, 6))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entry(path: Path, root: Path) -> dict[str, str]:
    return {"path": path.resolve().relative_to(root.resolve()).as_posix(), "sha256": sha256(path)}


def package_inventory(
    record: dict[str, Any], items: dict[str, Any], base: Path, destination: Path | None = None
) -> tuple[str, dict[str, str]]:
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        source = sat_items.plan_source(record, items, base, work / "source", complete=True)
        compiled_digest = versioned.compile_plan(source, work / "package")
        files = {
            path.relative_to(work).as_posix(): sha256(path)
            for path in work.rglob("*")
            if path.is_file()
        }
        if destination is not None:
            shutil.copytree(work / "package", destination)
        return compiled_digest, files


def expected_pdfs() -> set[str]:
    modules = K.MODULE_IDS
    names = {"local-tally.pdf", "math-reference.pdf"}
    for module in modules:
        names.update(f"{kind}-{module}.pdf" for kind in ("booklet", "sheet", "review"))
    names.update(("routing-r1.pdf", "routing-m1.pdf"))
    return {f"pdf-{size}/{name}" for size in ("a4", "letter") for name in names} | {
        f"pdf-{size}/{file}"
        for size in ("a4", "letter")
        for file in ("pages.json", "print-plan.json", "render-check.json")
    }


def read_proof(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            digest, name = line.split("  ", 1)
        except ValueError as error:
            raise ValueError(f"malformed proof line in {path}") from error
        if Path(name).is_absolute() or ".." in Path(name).parts or name != Path(name).as_posix():
            raise ValueError(f"invalid proof path in {path}")
        if name in result or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"invalid or duplicate proof entry {name}")
        result[name] = digest
    if not expected_pdfs() <= set(result):
        raise ValueError(f"{path}: missing expected PDF/print paths")
    return result


def check_artifacts(root: Path, proof: dict[str, str]) -> None:
    for name, expected in proof.items():
        path = root / name
        if not path.is_file() or sha256(path) != expected:
            raise ValueError(f"missing or changed proof file: {name}")
        if name.endswith("render-check.json"):
            check = json.loads(path.read_text(encoding="utf-8"))
            if (
                check.get("failures") != 0
                or not check.get("checks")
                or any(c.get("ok") is not True for c in check["checks"])
            ):
                raise ValueError(f"failed render checks: {name}")


def require_accepted_review(name: str, review: dict[str, Any], item_hashes: dict[str, str]) -> None:
    """A valid draft schema can still contain a rejected or unfinished review."""
    rows = review["covered_items"]
    if {row["id"]: row["hash"] for row in rows} != item_hashes:
        raise ValueError(f"{name}: missing or stale item review")
    for row in rows:
        for flag in (
            "full_solve",
            "answer_ok",
            "rationale_ok",
            "independence_ok",
            "accessibility_ok",
            "clue_ok",
        ):
            if row[flag] is not True:
                raise ValueError(f"{row['id']}: review did not confirm {flag}")
    for finding in review["findings"]:
        if finding["status"] not in {"fixed", "withdrawn"}:
            raise ValueError(f"{name}: unresolved finding {finding['id']}")


def build_manifest(
    root: Path = ROOT, artifacts: Path | None = None, *, staging: Path | None = None
) -> dict[str, Any]:
    root = root.resolve()
    records = blueprint.generate_all()
    forms: list[dict[str, Any]] = []
    packages: dict[str, dict[str, str]] = {}
    for name in FORMS:
        record = records[name]
        base = root / "items/sat" / name
        items, problems = sat_items.load_form_items(root / "items/sat", name)
        if problems:
            raise ValueError(f"{name} item loading failed: {'; '.join(map(str, problems))}")
        if set(items) != set(sat_items.reservations(record)) or len(items) != K.FORM_ITEMS:
            raise ValueError(f"{name}: expected exactly {K.FORM_ITEMS} authored items")
        problems = sat_items.check_form(record, items, base, root / "registry/scenarios.yaml")
        if problems:
            raise ValueError(f"{name} item validation failed: {problems[0]}")
        item_hashes = sat_items.hashes(items, base)
        form_path = root / "blueprints/sat" / f"{name}.yaml"
        if form_path.read_bytes() != blueprint.dump_yaml(record).encode("utf-8"):
            raise ValueError(f"{name}: committed blueprint differs from deterministic generation")
        check_path = root / REVIEWS / name / "checks.yaml"
        for path in (
            check_path,
            root / REVIEWS / name / "drafts.yaml",
            root / REVIEWS / name / "blind-results.md",
        ):
            if not path.is_file():
                raise ValueError(f"missing review file: {path.relative_to(root)}")
        check_data = load_yaml(check_path)
        problems = sat_evidence.check_checks(record, check_data)
        if problems:
            raise ValueError(f"{name} checks validation failed: {problems[0]}")
        rounds = check_data["rounds"]
        if not rounds:
            raise ValueError(f"{name}: missing item review")
        require_accepted_review(name, rounds[-1], item_hashes)
        destination = staging / name if staging is not None else None
        compiled_digest, package_files = package_inventory(record, items, base, destination)
        packages[name] = package_files
        slots = sat_items.reservations(record)
        item_rows = [
            {
                "id": key,
                "item_sha256": item_hashes[key],
                "slot": slots[key][1],
                "slot_sha256": sat_evidence.slot_hash(record, *slots[key]),
                "provenance": items[key].get("provenance"),
                "source": entry(base / f"{key}.yaml", root),
            }
            for key in sorted(items)
        ]
        forms.append(
            {
                "id": name,
                "blueprint": entry(form_path, root),
                "items": item_rows,
                "compiled_package_digest": compiled_digest,
                "plan_sha256": package_files["source/plan.json"],
                "package_sha256": hashlib.sha256(
                    json.dumps(package_files, sort_keys=True).encode()
                ).hexdigest(),
            }
        )
    if sum(len(f["items"]) for f in forms) != 5 * 147:
        raise ValueError("unexpected authored item total")
    review_files = sorted((root / REVIEWS).glob("sat-*/**/*"))
    review_files = [
        p for p in review_files if p.is_file() and p.suffix in {".yaml", ".json", ".md", ".sha256"}
    ]
    evidence = [entry(p, root) for p in review_files]
    for name in FORMS:
        proof_path = root / REVIEWS / name / "proof.sha256"
        proof = read_proof(proof_path)
        expected = packages[name]
        if proof.keys() != set(expected) | expected_pdfs():
            raise ValueError(f"{name}: incomplete or unexpected proof inventory")
        if any(proof.get(key) != digest for key, digest in expected.items()):
            raise ValueError(f"{name}: proof.sha256 does not match freshly compiled package")
        if artifacts is not None:
            check_artifacts(artifacts / name, proof)
    route_rows = []
    for name, record in records.items():
        module_map = {module["id"]: module for module in record["modules"]}
        route_rows.extend(
            {
                "form": name,
                "path": path_id,
                "modules": list(module_ids),
                "scored_ids": sorted(
                    slot["id"]
                    for mid in module_ids
                    for slot in module_map[mid]["slots"]
                    if not slot["pretest"]
                ),
                "pretest_ids": sorted(
                    slot["id"]
                    for mid in module_ids
                    for slot in module_map[mid]["slots"]
                    if slot["pretest"]
                ),
            }
            for path_id, module_ids in K.PATH_TABLE
        )
    return {
        "schema": "apcy.sat-bank-manifest/1",
        "counts": {"forms": 5, "modules": 30, "items": 735, "routes": len(route_rows)},
        "routes": route_rows,
        "forms": forms,
        "reviews": evidence,
        "screen": entry(root / BATCH / "screen.yaml", root),
        "study_map": entry(root / BATCH / "study-map.md", root),
        "drill_sources": entry(root / REVIEWS / "study/drills/sources.sha256", root),
        "drill_print": entry(root / REVIEWS / "study/drills/print.sha256", root),
        "study_sources": entry(root / REVIEWS / "study/sources.sha256", root),
        "study_print": entry(root / REVIEWS / "study/print.sha256", root),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    parser.add_argument("--artifacts", type=Path)
    parser.add_argument(
        "--write", action="store_true", help="write reviews/sat/batch/manifest.json"
    )
    args = parser.parse_args(argv)
    try:
        manifest = build_manifest(args.root, args.artifacts)
        rendered = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        target = args.root / BATCH / "manifest.json"
        if args.write:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(rendered, encoding="utf-8")
        elif target.read_text(encoding="utf-8") != rendered:
            raise ValueError(f"{target}: manifest differs from current bank")
        print("SAT bank manifest: ok (735 items, 30 modules, 20 routes)")
        return 0
    except (OSError, ValueError) as error:
        print(f"SAT bank manifest: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
