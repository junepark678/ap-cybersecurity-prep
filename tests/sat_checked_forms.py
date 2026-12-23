"""Assemble checked SAT ledgers from verified, current module returns."""

from __future__ import annotations

import copy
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
    stored_solves = {row["item"]: copy.deepcopy(row["solves"]) for row in ledger["rows"]}
    stored_status = {row["item"]: row["status"] for row in ledger["rows"]}
    for item, status in stored_status.items():
        if status != "drafted" and not stored_solves[item]:
            raise SolveError(f"{item}: checked state has no verified stored solve evidence")
    items, problems = sat_form_checks.sat_items.load_form_items(sat_form_checks.ITEMS_ROOT, form)
    sat_form_checks.need(not problems, f"items do not load: {problems}")
    staged = copy.deepcopy(ledger)
    for row in staged["rows"]:
        row["solves"] = []
        row["status"] = "drafted"
    reviews = ROOT / "reviews/sat" / form
    timed = reviews / "timed"
    with tempfile.TemporaryDirectory(prefix="sat-checked-ledger-") as temporary:
        staged_reviews = Path(temporary) / "sat" / form
        staged_reviews.mkdir(parents=True)
        (staged_reviews / "drafts.yaml").write_text(
            yaml.safe_dump(staged, sort_keys=False), encoding="utf-8"
        )
        imported = {
            module: imported_module(form, module, reviews=staged_reviews, timed=timed)
            for module in MODULES
        }
    rows_by_item = {row["item"]: row for row in ledger["rows"]}
    imported_items: set[str] = set()
    for module, evidence in imported.items():
        module_items: set[str] = set()
        for returned in evidence["rows"]:
            if returned["item"] in imported_items:
                raise SolveError(f"{returned['item']}: duplicate module solve coverage")
            imported_items.add(returned["item"])
            module_items.add(returned["item"])
            row = rows_by_item[returned["item"]]
            if (returned["item_hash"], returned["slot_hash"]) != (
                row["item_hash"],
                row["slot_hash"],
            ):
                raise SolveError(f"{returned['item']}: imported item or slot hash is stale")
            if (
                stored_solves[returned["item"]]
                and stored_solves[returned["item"]] != returned["solves"]
            ):
                raise SolveError(
                    f"{returned['item']}: stored solve evidence does not match verified seals"
                )
            row["solves"] = returned["solves"]
            row["status"] = "checked"
        expected_module_items = {
            item for item, value in items.items() if value["slot"]["module"] == module
        }
        if module_items != expected_module_items:
            raise SolveError(f"{module}: incomplete or unexpected solve coverage")

    if imported_items != set(rows_by_item):
        raise SolveError("checked ledger failed validation: incomplete module solve coverage")
    plan = sat_form_checks.load_yaml(ROOT / "blueprints/sat" / f"{form}.yaml")
    items, problems = sat_form_checks.sat_items.load_form_items(sat_form_checks.ITEMS_ROOT, form)
    sat_form_checks.need(not problems, f"items do not load: {problems}")
    violations = sat_drafts.check_drafts(
        plan, ledger, items, sat_form_checks.ITEMS_ROOT / form, expected_rows
    )
    if violations:
        raise SolveError("checked ledger failed validation: " + "; ".join(map(str, violations)))
    return ledger
