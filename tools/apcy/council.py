"""Hash-aware council review ledger commands."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

STAGES = ("astra", "opus", "fable")
CRITERIA = tuple(str(number) for number in range(1, 10))
ITEM_HASH = re.compile(r"^[0-9a-f]{64}$")


def _read(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("rounds"), list):
        raise ValueError(f"{path}: expected mapping with rounds list")
    for round_ in value["rounds"]:
        _validate_round(round_)
    return value


def _validate_round(round_: Any) -> None:
    if not isinstance(round_, dict):
        raise ValueError("round must be a mapping")
    required = {
        "stage",
        "reviewer_model",
        "date",
        "exam_hash",
        "scores",
        "covered_items",
        "findings",
        "report",
    }
    if not required <= round_.keys() or round_["stage"] not in STAGES:
        raise ValueError("round is missing required fields or has an unknown stage")
    if not ITEM_HASH.fullmatch(str(round_["exam_hash"])):
        raise ValueError("exam_hash must be 64 lowercase hexadecimal characters")
    scores = round_["scores"]
    if not isinstance(scores, dict) or set(scores) != {*CRITERIA, "overall"}:
        raise ValueError("scores must contain criteria 1-9 and overall")
    if any(not isinstance(v, int) or not 0 <= v <= 100 for v in scores.values()):
        raise ValueError("scores must be integers from 0 to 100")
    if not isinstance(round_["covered_items"], list) or any(
        not isinstance(row, dict)
        or not isinstance(row.get("id"), str)
        or not ITEM_HASH.fullmatch(str(row.get("hash", "")))
        or not isinstance(row.get("full_solve"), bool)
        for row in round_["covered_items"]
    ):
        raise ValueError("covered_items must have id, hash, and full_solve")
    if (
        scores["1"] == 100
        or scores["2"] == 100
        or scores["3"] == 100
        or scores["4"] == 100
        or scores["6"] == 100
    ):
        if any(not row["full_solve"] for row in round_["covered_items"]):
            raise ValueError(
                "criteria 1-4 and 6 cannot score 100 with incomplete full-solve coverage"
            )
        if not round_["covered_items"]:
            raise ValueError("criteria 1-4 and 6 cannot score 100 without item coverage")
    if not isinstance(round_["findings"], list) or any(
        not isinstance(f, dict)
        or not isinstance(f.get("id"), str)
        or f.get("status") not in {"open", "fixed", "disputed", "withdrawn"}
        for f in round_["findings"]
    ):
        raise ValueError("findings must have id and a valid status")


def _build_hashes(exam: str) -> tuple[str, dict[str, str], dict[str, str]]:
    root = Path("build") / exam
    hashes_path = root / "hashes.json"
    if not hashes_path.is_file():
        raise ValueError(f"missing compiled hashes: {hashes_path}; run apcy compile first")
    doc = json.loads(hashes_path.read_text(encoding="utf-8"))
    current = {str(row["id"]): str(row["hash"]) for row in doc["items"]}
    page_path = root / "pdf" / "pages.json"
    pages = {}
    if page_path.is_file():
        for row in json.loads(page_path.read_text(encoding="utf-8"))["pages"]:
            name = row["document"]
            if (
                not isinstance(row["page"], int)
                or row["page"] < 1
                or not ITEM_HASH.fullmatch(row["sha256"])
            ):
                raise ValueError("pages.json must use 1-based page numbers and lowercase SHA-256")
            pages[f"{name}:{row['page']}"] = row["sha256"]
    return doc["exam_hash"], current, pages


def _ledger(exam: str) -> dict[str, Any]:
    return _read(Path("reviews") / exam / "ledger.yaml")


def _latest(ledger: dict[str, Any], stage: str) -> dict[str, Any] | None:
    rows = [r for r in ledger["rounds"] if r["stage"] == stage]
    return rows[-1] if rows else None


def _status(exam: str) -> dict[str, Any]:
    exam_hash, current, _ = _build_hashes(exam)
    ledger = _ledger(exam)
    stages = {}
    cleared = True
    for stage in STAGES:
        round_ = _latest(ledger, stage)
        covered = (
            {r["id"]: r["hash"] for r in round_["covered_items"] if r["full_solve"]}
            if round_
            else {}
        )
        missing = sorted(item for item, digest in current.items() if covered.get(item) != digest)
        whole_due = round_ is None or round_["exam_hash"] != exam_hash
        bad_findings = (
            []
            if not round_
            else [f["id"] for f in round_["findings"] if f["status"] in {"open", "disputed"}]
        )
        scores_ok = bool(round_) and all(round_["scores"][c] == 100 for c in (*CRITERIA, "overall"))
        stages[stage] = {
            "missing_items": missing,
            "whole_exam_due": whole_due,
            "open_or_disputed_findings": bad_findings,
            "scores_100": scores_ok,
        }
        cleared &= not missing and not whole_due and not bad_findings and scores_ok
    return {"exam": exam, "exam_hash": exam_hash, "stages": stages, "cleared": cleared}


def _pages_for_scope(exam: str, stage: str) -> list[str]:
    _, _, current = _build_hashes(exam)
    round_ = _latest(_ledger(exam), stage)
    if not round_ or not isinstance(round_.get("pages"), dict):
        return sorted(current)
    previous = round_["pages"]
    return sorted(k for k, v in current.items() if previous.get(k) != v)


def _bundle(exam: str, stage: str, destination: Path) -> None:
    status = _status(exam)
    _, items, _ = _build_hashes(exam)
    build = Path("build") / exam / "pdf"
    destination.mkdir(parents=True, exist_ok=True)
    sealed = destination / "sealed"
    sealed.mkdir(exist_ok=True)
    for source in ("section-i.pdf", "section-ii.pdf", "answer-sheet.pdf"):
        path = build / source
        if path.is_file():
            (destination / source).write_bytes(path.read_bytes())
    for source in ("answer-key.pdf", "explanations.pdf", "scoring-guidelines.pdf"):
        path = build / source
        if path.is_file():
            (sealed / source).write_bytes(path.read_bytes())
    rows = [
        {"id": item, "hash": digest, "full_solve": False} for item, digest in sorted(items.items())
    ]
    (destination / "solve-table.yaml").write_text(
        yaml.safe_dump(
            {"exam": exam, "exam_hash": status["exam_hash"], "items": rows}, sort_keys=False
        ),
        encoding="utf-8",
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy council")
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("status", "next"):
        p = commands.add_parser(name)
        p.add_argument("exam")
    commands.add_parser("check", help="validate checked-in review ledgers")
    bundle = commands.add_parser("bundle")
    bundle.add_argument("exam")
    bundle.add_argument("--stage", choices=STAGES, required=True)
    bundle.add_argument("--output", type=Path, default=Path("build/review-bundle"))
    args = parser.parse_args(argv)
    try:
        if args.action == "check":
            schema = json.loads(
                Path("schemas/review-ledger.schema.json").read_text(encoding="utf-8")
            )
            validator = Draft202012Validator(
                schema, format_checker=Draft202012Validator.FORMAT_CHECKER
            )
            paths = sorted(Path("reviews").glob("*/ledger.yaml")) + sorted(
                Path("reviews/batch").glob("ledger.yaml")
            )
            for path in paths:
                value = yaml.safe_load(path.read_text(encoding="utf-8"))
                errors = sorted(validator.iter_errors(value), key=lambda e: list(e.path))
                if errors:
                    raise ValueError(f"{path}: " + "; ".join(e.message for e in errors))
                _read(path)
            print(f"apcy council check: ok ({len(paths)} ledgers)")
            return 0
        if args.action == "status":
            print(json.dumps(_status(args.exam), indent=2))
        elif args.action == "next":
            state = _status(args.exam)
            stage = next(
                (
                    s
                    for s in STAGES
                    if not state["stages"][s]["scores_100"]
                    or state["stages"][s]["missing_items"]
                    or state["stages"][s]["whole_exam_due"]
                    or state["stages"][s]["open_or_disputed_findings"]
                ),
                None,
            )
            if stage is None:
                print(json.dumps({"stage": None, "scope": None}, indent=2))
            else:
                row = _latest(_ledger(args.exam), stage)
                full = row is None
                print(
                    json.dumps(
                        {
                            "stage": stage,
                            "scope": {
                                "type": "full" if full else "changed",
                                "items": sorted(_build_hashes(args.exam)[1])
                                if full
                                else state["stages"][stage]["missing_items"],
                                "whole_exam_criteria": [] if full else ["5", "7", "9"],
                                "criterion_8_pages": _pages_for_scope(args.exam, stage),
                            },
                        },
                        indent=2,
                    )
                )
        else:
            _bundle(args.exam, args.stage, args.output)
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"apcy council: {error}", file=sys.stderr)
        return 1
