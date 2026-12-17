"""Focused ledger validation tests."""

import pytest
from apcy.council import _validate_round


def round_fixture():
    return {
        "stage": "astra",
        "reviewer_model": "fixture",
        "date": "2026-12-17",
        "exam_hash": "a" * 64,
        "scores": {**{str(i): 100 for i in range(1, 10)}, "overall": 100},
        "covered_items": [{"id": "item-1", "hash": "b" * 64, "full_solve": True}],
        "findings": [],
        "report": "fixture.md",
    }


def test_incomplete_solve_cannot_claim_perfect_item_criteria():
    row = round_fixture()
    row["covered_items"][0]["full_solve"] = False
    with pytest.raises(ValueError, match="incomplete full-solve"):
        _validate_round(row)


def test_perfect_item_criteria_require_coverage():
    row = round_fixture()
    row["covered_items"] = []
    with pytest.raises(ValueError, match="without item coverage"):
        _validate_round(row)


def test_open_finding_is_a_valid_round_but_blocks_status_clearance():
    row = round_fixture()
    row["findings"] = [{"id": "F-1", "status": "open"}]
    _validate_round(row)
