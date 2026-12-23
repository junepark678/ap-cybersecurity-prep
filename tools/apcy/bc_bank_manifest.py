"""Deterministic, offline inventory and integrity check for the Calculus BC bank."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

from apcy import bc_blueprint, bc_frq, bc_items, bc_ledger, bc_study, versioned
from apcy.bc_bank_study import study_map
from apcy.bc_blueprint import FORM_NAMES
from apcy.bc_blueprint_constants import MCQ_COUNT
from apcy.bc_draft_reviews import check_draft_reviews
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[2]
BATCH = Path("reviews/calculus-bc/batch")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def entry(path: Path, root: Path) -> dict[str, str]:
    return {"path": relative(path, root), "sha256": sha256(path)}


def package_inventory(
    form: dict[str, Any],
    items: dict[str, Any],
    base: Path,
    staging: Path | None = None,
) -> tuple[str, dict[str, str]]:
    """Build exactly the files delivered to the compiler and the offline reader."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        output = work / form["form"]
        bc_items.plan_source(form, items, base, output / "src")
        digest = versioned.compile_plan(output / "src", output / "compiled")
        files = {}
        for path in output.rglob("*"):
            if not path.is_file():
                continue
            name = relative(path, work)
            files[name] = sha256(path)
            if staging is not None:
                destination = staging / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(path.read_bytes())
        return digest, files


def print_paths() -> set[str]:
    """Require every document and its validation records in both paper sizes."""
    names = {"local-tally"}
    for module in ("mcq-a", "mcq-b", "frq-a", "frq-b"):
        names.update(f"{kind}-{module}" for kind in ("booklet", "sheet", "review"))
        if module.startswith("frq"):
            names.add(f"responses-{module}")
    study = {"plan", "checklist"} | {
        f"unit-{unit}{suffix}" for unit in range(1, 11) for suffix in bc_study.ROLES.values()
    }
    paths = set()
    for form in (*FORM_NAMES, "bc-study"):
        documents = study if form == "bc-study" else names
        report = "sources.json" if form == "bc-study" else "print-plan.json"
        for size in ("a4", "letter"):
            for file in [
                *(f"{doc}.pdf" for doc in documents),
                "render-check.json",
                "pages.json",
                report,
            ]:
                paths.add(f"{form}/pdf-{size}/{file}")
    return paths


def check_artifacts(root: Path, expected: dict[str, str]) -> None:
    """Verify regenerated packages and proofs, excluding only the TeX run logs."""
    files = {
        relative(f, root): sha256(f)
        for folder in (*FORM_NAMES, "bc-study")
        for f in (root / folder).rglob("*")
        if f.is_file() and f.suffix != ".log"
    }
    changed = sorted(k for k in set(files) | set(expected) if expected.get(k) != files.get(k))
    if changed:
        raise ValueError("missing, extra or changed proof files: " + ", ".join(changed))
    for key in expected:
        if key.endswith("/render-check.json"):
            result = json.loads((root / key).read_text(encoding="utf-8"))
            if (
                result["failures"] != 0
                or not result["checks"]
                or any(c["ok"] is not True for c in result["checks"])
            ):
                raise ValueError(f"failed render checks in {key}")


def read_proof(path: Path, packages: dict[str, str]) -> dict[str, str]:
    """Bind the separate print proof to the exact source and compiled bytes."""
    inventory = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if name in inventory or len(digest) != 64 or not set(digest) <= set("0123456789abcdef"):
            raise ValueError(f"invalid proof entry for {name}")
        inventory[name] = digest
    if set(inventory) != set(packages) | print_paths():
        raise ValueError("incomplete or unexpected bank proof paths")
    for name, digest in packages.items():
        if inventory[name] != digest:
            raise ValueError(f"stale bank proof for {name}")
    return inventory


def build_manifest(
    root: Path = ROOT, artifacts: Path | None = None, *, staging: Path | None = None
) -> dict[str, Any]:
    root = root.resolve()
    blueprint_root = root / "blueprints/calculus-bc"
    problems, _, checked = bc_blueprint.run_check(blueprint_root, FORM_NAMES)
    if problems or checked != 5:
        raise ValueError("blueprint validation failed: " + "; ".join(problems))
    strands, errors = bc_blueprint.load_strands(blueprint_root / "strands.yaml")
    if errors or strands is None:
        raise ValueError("cannot load BC strands: " + "; ".join(map(str, errors)))

    forms = []
    reports = set()
    packages: dict[str, str] = {}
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
        ledger = load_yaml(ledger_path)
        reports.update(e["report"] for e in ledger.get("events", []) if e["phase"] == "draft")
        if name in {"bc-3", "bc-5"}:
            check_draft_reviews(ledger, digests, root)
        slots = {slot["id"]: slot for slot in form["slots"] + form["frq"]}
        plan_hash, files = package_inventory(form, items, base, staging)
        packages.update(files)
        records = []
        for item_id, item in sorted(items.items()):
            slot = slots[item_id]
            record: dict[str, Any] = {
                "id": item_id,
                "slot": {k: slot[k] for k in ("module", "number", "response_format")},
                "source": entry(base / f"{item_id}.yaml", root),
            }
            if bc_frq.is_frq(item):
                frq_total += 1
                record["parts"] = [
                    {
                        "id": f"{item_id}/{part['part']}",
                        "content_sha256": digests[f"{item_id}/{part['part']}"],
                        "skill": part["tags"]["skill_groups"],
                        "response_format": part["slot"]["answer_form"],
                        "strand": part["slot"]["strand"],
                        "calculator": part["slot"]["calculator"],
                        "points": [point["id"] for point in part["rubric"]],
                    }
                    for part in item["parts"]
                ]
                part_total += len(item["parts"])
            else:
                record["slot"].update(
                    skill=slot["skill_group"],
                    strand=slot["strand"],
                    calculator=slot["calculator"],
                    difficulty=slot["difficulty"],
                )
                record["content_sha256"] = digests[item_id]
                mcq_total += 1
            records.append(record)
        forms.append(
            {
                "id": name,
                "blueprint": entry(form_path, root),
                "ledger": entry(ledger_path, root),
                "ledger_rows": rows,
                "plan_hash": plan_hash,
                "items": records,
            }
        )

    if mcq_total != 5 * MCQ_COUNT or frq_total != 30 or part_total != 112:
        raise ValueError(
            f"unexpected bank counts: {mcq_total} MCQ, {frq_total} FRQ, {part_total} parts"
        )

    collection = bc_study.load_collection(root / "study-bc", blueprint_root / "strands.yaml")
    collection.check()
    if collection.covered != len(collection.index):
        raise ValueError(f"BC study coverage is {collection.covered}/{len(collection.index)}")
    study_paths = sorted(p for p in (root / "study-bc").rglob("*") if p.is_file())
    study = [entry(path, root) for path in study_paths]
    proof = root / BATCH / "bank.sha256"
    inventory = read_proof(proof, packages)
    if artifacts is not None:
        check_artifacts(artifacts, inventory)
    return {
        "schema": "apcy.bc-bank-manifest/1",
        "counts": {
            "forms": 5,
            "mcq": mcq_total,
            "frq": frq_total,
            "frq_parts": part_total,
            "study_strands": collection.covered,
        },
        "authoritative_blueprint": [entry(p, root) for p in sorted(blueprint_root.glob("*.yaml"))],
        "forms": forms,
        "study": study,
        "strand_links": study_map(root),
        "draft_reports": [entry(root / path, root) for path in sorted(reports)],
        "review_scopes": entry(root / BATCH / "replacements.yaml", root),
        "proof": entry(proof, root),
        "reproducible_derived_files": inventory,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path, help="compare with an existing JSON manifest")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    parser.add_argument(
        "--artifacts", type=Path, help="also verify the complete regenerated packages and prints"
    )
    args = parser.parse_args(argv)
    try:
        manifest = build_manifest(args.root, args.artifacts)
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
