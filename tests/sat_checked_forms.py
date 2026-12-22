"""Assemble checked SAT ledgers from verified, current module returns."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

import sat_form_checks
import yaml
from apcy import sat_drafts
from apcy.sat_solves import SolveError
from sat_multi_evidence import imported_module

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("m1", "m2-lower", "m2-upper", "r1", "r2-lower", "r2-upper")


def checked_drafts(form: str) -> dict[str, Any]:
    """Return a complete ledger with each row backed by current verified solve returns."""
    ledger = sat_form_checks.ledger(form)
    expected_rows = [dict(row) for row in ledger["rows"]]
    reviews = ROOT / "reviews/sat" / form
    timed = reviews / "timed"
    with tempfile.TemporaryDirectory(prefix="sat-checked-ledger-") as temporary:
        staged_reviews = Path(temporary) / "sat" / form
        staged_reviews.mkdir(parents=True)
        (staged_reviews / "drafts.yaml").write_text(
            yaml.safe_dump(ledger, sort_keys=False), encoding="utf-8"
        )
        imported = {
            module: imported_module(form, module, reviews=staged_reviews, timed=timed)
            for module in MODULES
        }
    rows_by_item = {row["item"]: row for row in ledger["rows"]}
    for module, evidence in imported.items():
        for returned in evidence["rows"]:
            row = rows_by_item[returned["item"]]
            if (returned["item_hash"], returned["slot_hash"]) != (
                row["item_hash"],
                row["slot_hash"],
            ):
                raise SolveError(f"{returned['item']}: imported item or slot hash is stale")
            if row["solves"]:
                raise SolveError(f"{returned['item']}: current ledger already has solve evidence")
            row["solves"] = returned["solves"]
            row["status"] = "checked"

    plan = sat_form_checks.load_yaml(ROOT / "blueprints/sat" / f"{form}.yaml")
    items, problems = sat_form_checks.sat_items.load_form_items(sat_form_checks.ITEMS_ROOT, form)
    sat_form_checks.need(not problems, f"items do not load: {problems}")
    violations = sat_drafts.check_drafts(
        plan, ledger, items, sat_form_checks.ITEMS_ROOT / form, expected_rows
    )
    if violations:
        raise SolveError("checked ledger failed validation: " + "; ".join(map(str, violations)))
    return ledger
