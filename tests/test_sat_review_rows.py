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
        all_ids: list[str] = []
        by_id = {row["id"]: row for row in covered}
        assert len(by_id) == len(covered)

        for row in covered:
            item = items[row["id"]]
            all_ids.append(row["id"])
            assert row["hash"] == sat_items.item_hash(item, sat_form_checks.ITEMS_ROOT / form)
            assert row["slot_hash"] == slot_hashes[row["id"]]
            assert row["fingerprint"] == item["fingerprint"]
            assert row["author"] == item["provenance"]["author"]["model"]
            expected_provenance = "original" if item["provenance"]["original"] else "adapted"
            assert row["provenance"] == expected_provenance
            assert row["full_solve"] is True
            assert all(row[field] is True for field in FLAGS)
            assert row["id"] in panel
            votes = panel[row["id"]]["votes"]
            median = statistics.median(vote[0] for vote in votes)
            expected_band = "easy" if median == 1 else "medium" if median == 2 else "hard"
            assert row["review_band"] == expected_band
            assert row["elapsed_seconds"] > max(vote[0] for vote in votes)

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
        assert abs(lower - upper) / min(lower, upper) <= 0.10

        assert len(all_ids) == len(set(all_ids)) == 147
