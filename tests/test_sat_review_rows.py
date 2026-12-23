from __future__ import annotations

import json
import statistics
from pathlib import Path

import sat_form_checks
from apcy import sat_evidence, sat_items
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
FORMS = ("sat-2", "sat-3", "sat-4", "sat-5")
FLAGS = ("answer_ok", "rationale_ok", "independence_ok", "accessibility_ok", "clue_ok")


def test_current_review_rows_match_sources_and_sealed_panel() -> None:
    for form in FORMS:
        plan = load_yaml(ROOT / "blueprints/sat" / f"{form}.yaml")
        checks = load_yaml(ROOT / "reviews/sat" / form / "checks.yaml")
        items, problems = sat_items.load_form_items(sat_form_checks.ITEMS_ROOT, form)
        assert not problems
        slots = sat_evidence.slot_rows(plan)
        slot_hashes = {row["id"]: row["slot_hash"] for row in slots}
        panel_path = ROOT / "reviews/sat" / form / "panel.json"
        panel = json.loads(panel_path.read_text(encoding="utf-8"))
        covered = [row for round_ in checks["rounds"] for row in round_["covered_items"]]
        decisions = {r["item"]: r for r in sat_form_checks.ledger(form)["rows"]}
        by_id = {row["id"]: row for row in covered}
        assert len(by_id) == len(covered) == 147
        assert by_id.keys() == decisions.keys() == panel.keys() == items.keys()

        for row in covered:
            item = items[row["id"]]
            decision = decisions[row["id"]]
            assert decision["status"] == "checked"
            assert row["hash"] == sat_items.item_hash(item, sat_form_checks.ITEMS_ROOT / form)
            assert row["slot_hash"] == slot_hashes[row["id"]]
            assert row["fingerprint"] == item["fingerprint"]
            assert row["author"] == item["provenance"]["author"]["model"]
            expected_provenance = "original" if item["provenance"]["original"] else "adapted"
            assert row["provenance"] == expected_provenance
            assert row["full_solve"] is True
            assert all(row[field] is True for field in FLAGS)
            assert panel[row["id"]]["hash"] == decision["item_hash"] == row["hash"]
            votes = panel[row["id"]]["votes"]
            assert len(votes) == 3
            median = statistics.median(vote[0] for vote in votes)
            expected_band = "easy" if median == 1 else "medium" if median == 2 else "hard"
            assert row["review_band"] == expected_band
            solves = decision["solves"]
            assert len(solves) == 2 and all(s["blind"] and s["agrees"] for s in solves)
            assert len({s["solver"]["line"] for s in solves}) == 2
            assert row["elapsed_seconds"] == max(s["seconds"] for s in solves)

        for module in {item["slot"]["module"] for item in items.values()}:
            module_rows = [row for row in covered if items[row["id"]]["slot"]["module"] == module]
            limit = 32 * 60 if module.startswith("r") else 35 * 60
            assert sum(row["elapsed_seconds"] for row in module_rows) <= limit

        lower = sum(
            sat_items.passage_length(item)
            for item in items.values()
            if item["slot"]["module"] == "r2-lower"
        )
        upper = sum(
            sat_items.passage_length(item)
            for item in items.values()
            if item["slot"]["module"] == "r2-upper"
        )
        assert 10 * abs(lower - upper) <= min(lower, upper)
