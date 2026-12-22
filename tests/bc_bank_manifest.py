"""Deterministic, offline inventory and integrity check for the Calculus BC bank."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from apcy import bc_blueprint, bc_frq, bc_items, bc_ledger, bc_study
from apcy.bc_blueprint import FORM_NAMES
from apcy.bc_blueprint_constants import MCQ_COUNT

ROOT = Path(__file__).resolve().parents[1]
STUDY_FILES = ("plan.md", "checklist.md")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def entry(path: Path, root: Path) -> dict[str, str]:
    return {"path": relative(path, root), "sha256": sha256(path)}


def _proof(root: Path, form: str) -> list[dict[str, str]]:
    proof = root / "reviews/calculus-bc" / form / "proof.sha256"
    if not proof.is_file():
        return []
    result = []
    for number, line in enumerate(proof.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            expected, name = line.split(None, 1)
        except ValueError as error:
            raise ValueError(f"{proof}:{number}: malformed proof line") from error
        name = name.lstrip("*")
        if len(expected) != 64:
            raise ValueError(f"{proof}:{number}: malformed SHA-256 for {name}")
        result.append({"path": name, "sha256": expected})
    return [{"path": relative(proof, root), "sha256": sha256(proof)}, *result]


def build_manifest(root: Path = ROOT) -> dict[str, Any]:
    root = root.resolve()
    blueprint_root = root / "blueprints/calculus-bc"
    problems, _, checked = bc_blueprint.run_check(blueprint_root, FORM_NAMES)
    if problems or checked != 5:
        raise ValueError("blueprint validation failed: " + "; ".join(problems))
    strands, errors = bc_blueprint.load_strands(blueprint_root / "strands.yaml")
    if errors or strands is None:
        raise ValueError("cannot load BC strands: " + "; ".join(map(str, errors)))

    forms = []
    mcq_total = frq_total = part_total = 0
    for name in FORM_NAMES:
        form_path = blueprint_root / f"{name}.yaml"
        form, errors = bc_blueprint.load_form(form_path)
        if errors or form is None:
            raise ValueError(f"{form_path}: " + "; ".join(map(str, errors)))
        item_root = root / "items/calculus-bc"
        items, errors = bc_items.load_form_items(item_root, name)
        if errors:
            raise ValueError(f"{name} item loading failed: " + "; ".join(map(str, errors)))
        if set(items) != {s["id"] for s in form["slots"]} | {q["id"] for q in form["frq"]}:
            raise ValueError(f"{name}: item IDs do not exactly match blueprint slots and FRQs")
        base = item_root / name
        check_errors = bc_items.check_form(form, items, base)
        if check_errors:
            raise ValueError(f"{name} item validation failed: " + "; ".join(map(str, check_errors)))
        digests = bc_items.hashes(items, base)
        ledger_path = root / "reviews/calculus-bc" / name / "checks.yaml"
        ledger_problems, rows = bc_ledger.run_ledger_check(
            ledger_path, blueprint_root, digests, complete=True
        )
        if ledger_problems:
            raise ValueError(f"{name} ledger validation failed: " + "; ".join(ledger_problems))
        slots = {slot["id"]: slot for slot in form["slots"]}
        records = []
        for item_id, item in sorted(items.items()):
            record: dict[str, Any] = {
                "id": item_id,
                "source": entry(base / f"{item_id}.yaml", root),
            }
            if bc_frq.is_frq(item):
                frq_total += 1
                record["parts"] = [
                    {
                        "id": f"{item_id}/{part['part']}",
                        "content_sha256": digests[f"{item_id}/{part['part']}"] ,
                        "skill": part.get("tags", {}).get("skill_groups", []),
                        "response_format": part.get("slot", {}).get("answer_form"),
                    }
                    for part in item["parts"]
                ]
                part_total += len(item["parts"])
            else:
                slot = slots[item_id]
                record["slot"] = {
                    "number": slot["number"],
                    "skill": slot.get("skill_group"),
                    "response_format": slot.get("response_format"),
                }
                record["content_sha256"] = digests[item_id]
                mcq_total += 1
            records.append(record)
        forms.append({
            "id": name,
            "blueprint": entry(form_path, root),
            "ledger": entry(ledger_path, root),
            "ledger_rows": rows,
            "archived_proof": _proof(root, name),
            "items": records,
        })

    if mcq_total != 5 * MCQ_COUNT or frq_total != 30 or part_total == 0:
        raise ValueError(
            f"unexpected bank counts: {mcq_total} MCQ, {frq_total} FRQ, {part_total} parts"
        )

    collection = bc_study.load_collection(root / "study-bc", blueprint_root / "strands.yaml")
    collection.check()
    if collection.covered != len(collection.index):
        raise ValueError(f"BC study coverage is {collection.covered}/{len(collection.index)}")
    study_paths = sorted(p for p in (root / "study-bc").rglob("*") if p.is_file())
    study = [entry(path, root) for path in study_paths]
    derived = []
    for path in sorted((root / "compiled").rglob("*") if (root / "compiled").exists() else []):
        if path.is_file():
            derived.append(entry(path, root))
    return {
        "schema": "apcy.bc-bank-manifest/1",
        "counts": {"forms": 5, "mcq": mcq_total, "frq": frq_total, "frq_parts": part_total,
                   "study_strands": collection.covered},
        "authoritative_blueprint": [entry(p, root) for p in sorted(blueprint_root.glob("*.yaml"))],
        "forms": forms,
        "study": study,
        "reproducible_derived_files": derived,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path, help="compare with an existing JSON manifest")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        manifest = build_manifest(args.root)
        rendered = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        if args.check:
            if args.check.read_text(encoding="utf-8") != rendered:
                raise ValueError(f"{args.check}: manifest differs from current repository")
            print(f"BC bank manifest: ok ({manifest['counts']})")
        else:
            sys.stdout.write(rendered)
        return 0
    except (OSError, ValueError) as error:
        print(f"BC bank manifest: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
