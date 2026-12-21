"""The author-side ledger of a SAT form: shape, currency, derived fields, solver independence (#357)
and the editorial events."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest
from apcy import sat_drafts as D
from apcy import sat_items as I  # noqa: E741
from apcy.yamlio import load_yaml

BASE = Path("items/sat/sat-1")
LEDGER = Path("reviews/sat/sat-1/drafts.yaml")


@pytest.fixture(scope="module")
def world() -> tuple[
    dict[str, Any], dict[str, dict[str, Any]], dict[str, Any], list[dict[str, Any]]
]:
    record = load_yaml(Path("blueprints/sat/sat-1.yaml"))
    items, problems = I.load_form_items(Path("items/sat"), "sat-1")
    assert problems == []
    ledger = load_yaml(LEDGER)
    duplicates = D.duplicate_pairs(Path("items/sat"), I.REGISTRY_PATH)
    expected = D.ledger_rows(record, items, BASE, {}, ledger["rows"][0]["author"], duplicates)
    return record, items, ledger, expected


def reasons(found: list[Any]) -> set[str]:
    return {v.rule for v in found}


def check(world: Any, ledger: dict[str, Any]) -> list[Any]:
    record, items, _, expected = world
    return D.check_drafts(record, ledger, items, BASE, expected)


def test_the_committed_ledger_is_current(world: Any) -> None:
    assert check(world, world[2]) == []
    assert [r["item"] for r in world[2]["rows"]] == sorted(
        world[1], key=list(I.reservations(world[0])).index
    )


def test_every_row_is_author_side_with_no_solves(world: Any) -> None:
    for row in world[2]["rows"]:
        assert row["solves"] == [] and row["status"] == "drafted"
        assert row["author"] == {
            "model": "claude-sonnet-5-5",
            "family": "claude",
            "line": "claude-sonnet",
        }
    assert world[2]["editorial"] == [] and world[2]["findings"] == []


def test_a_changed_item_makes_its_row_stale(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    ledger["rows"][0]["item_hash"] = "0" * 64
    assert "drafts stale" in reasons(check(world, ledger))


def test_a_stale_blueprint_hash_is_found(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    ledger["blueprint_hash"] = "1" * 64
    assert "drafts stale" in reasons(check(world, ledger))


def test_a_missing_row_and_a_row_out_of_order_are_found(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    ledger["rows"].pop()
    assert "drafts row" in reasons(check(world, ledger))
    ledger = copy.deepcopy(world[2])
    ledger["rows"].reverse()
    assert "drafts order" in reasons(check(world, ledger))


def test_a_screen_that_disagrees_with_the_record_is_found(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    ledger["rows"][0]["screens"]["clues"]["result"] = "flagged"
    assert "drafts screens" in reasons(check(world, ledger))


def solve(row: dict[str, Any], line: str, family: str) -> dict[str, Any]:
    return {
        "solver": {"model": line + "-1", "family": family, "line": line},
        "blind": True,
        "sealed_sha256": "2" * 64,
        "item_hash": row["item_hash"],
        "answer": "A",
        "value": None,
        "method": "read the passage",
        "seconds": 40,
        "agrees": True,
    }


def test_a_solve_by_the_authors_own_line_is_found(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    row = ledger["rows"][0]
    row["solves"] = [solve(row, "claude-sonnet", "claude")]
    assert "drafts solver" in reasons(check(world, ledger)) or "drafts schema" in reasons(
        check(world, ledger)
    )


def test_a_checked_row_needs_a_solver_of_another_family(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    row = ledger["rows"][0]
    row["solves"] = [solve(row, "claude-opus", "claude")]
    row["status"] = "checked"
    found = reasons(check(world, ledger))
    assert found & {"drafts solver", "drafts schema"}


def test_an_editorial_reviewer_of_the_authors_line_is_found(world: Any) -> None:
    record, items, ledger, expected = world
    ledger = copy.deepcopy(ledger)
    ids = [r["item"] for r in ledger["rows"]]
    hashes = I.hashes(items, BASE)
    ledger["editorial"] = [
        {
            "id": "sat-1-E001",
            "date": "2026-12-21",
            "author_lines": ["claude-sonnet"],
            "reviewer": {"model": "claude-sonnet-5-5", "family": "claude", "line": "claude-sonnet"},
            "items": ids,
            "source_sha256": D.source_hash(hashes, ids),
            "verdict": "pass",
            "report": "reviews/sat/sat-1/editorial-pilot.md",
            "findings": [],
        }
    ]
    assert "drafts editorial" in reasons(
        D.check_drafts(record, ledger, items, BASE, expected)
    ) or "drafts schema" in reasons(D.check_drafts(record, ledger, items, BASE, expected))
