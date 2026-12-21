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


def event(
    world: Any, ledger: dict[str, Any], reviewer: dict[str, str], ids: list[str]
) -> dict[str, Any]:
    authors = {r["item"]: r["author"] for r in ledger["rows"]}
    return {
        "id": "sat-1-E001",
        "date": "2026-12-21",
        "author_lines": sorted({authors[i]["line"] for i in ids}),
        "reviewer": reviewer,
        "items": ids,
        "source_sha256": D.source_hash(I.hashes(world[1], BASE), ids),
        "verdict": "pass",
        "report": "reviews/sat/sat-1/editorial-pilot.md",
        "findings": [],
    }


def editorial(world: Any, ledger: dict[str, Any]) -> list[Any]:
    return [v for v in check(world, ledger) if v.rule == "drafts editorial"]


GPT = {"model": "gpt-6.3-astra", "family": "openai", "line": "gpt-astra"}
GEMINI = {"model": "gemini-4", "family": "google", "line": "gemini"}
SONNET = {"model": "claude-sonnet-5-5", "family": "claude", "line": "claude-sonnet"}
OPUS = {"model": "claude-opus-5-5", "family": "claude", "line": "claude-opus"}


def test_an_independent_reviewer_is_accepted(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    ids = [r["item"] for r in ledger["rows"]]
    ledger["editorial"] = [event(world, ledger, GPT, ids)]
    assert editorial(world, ledger) == []


def test_a_reviewer_of_the_authors_own_line_or_family_is_found(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    ids = [r["item"] for r in ledger["rows"]]
    for reviewer in (SONNET, OPUS):
        ledger["editorial"] = [event(world, ledger, reviewer, ids)]
        assert editorial(world, ledger), reviewer["line"]


def test_a_reviewer_must_be_independent_of_every_author_of_a_mixed_batch(world: Any) -> None:
    ledger = copy.deepcopy(world[2])
    ids = [r["item"] for r in ledger["rows"]]
    ledger["rows"][0]["author"] = dict(GPT)  # one item of the batch is the reviewer's own family
    ledger["editorial"] = [
        event(world, ledger, {**GPT, "line": "gpt-other", "model": "gpt-6.4"}, ids)
    ]
    found = editorial(world, ledger)
    assert found and any("family" in v.measured for v in found)
    # the same batch read by a third family is fine
    ledger["editorial"] = [event(world, ledger, GEMINI, ids)]
    assert editorial(world, ledger) == []
    # and the authors' own line is refused whatever the family says
    ledger["editorial"] = [event(world, ledger, {**GEMINI, "line": "gpt-astra"}, ids)]
    assert editorial(world, ledger)


def test_a_refresh_keeps_the_events_findings_and_solves_of_unchanged_items(world: Any) -> None:
    record, items, committed, expected = world
    old = copy.deepcopy(committed)
    ids = [r["item"] for r in old["rows"]]
    old["editorial"] = [event(world, old, GPT, ids)]
    old["findings"] = [
        {"id": "sat-1-F001", "item": ids[0], "kind": "clue", "status": "open", "summary": "A cue."}
    ]
    old["rows"][0]["solves"] = []
    fresh = D.ledger_rows(record, items, BASE, {}, dict(committed["rows"][0]["author"]), {})
    refreshed = D.refresh_ledger(record, copy.deepcopy(fresh), old)
    assert refreshed["editorial"] == old["editorial"] and refreshed["findings"] == old["findings"]
    assert editorial(world, refreshed) == []
    assert D.refresh_ledger(record, copy.deepcopy(fresh), None)["editorial"] == []


def test_a_refresh_after_an_edit_keeps_the_event_and_the_check_flags_it(world: Any) -> None:
    record, items, committed, expected = world
    old = copy.deepcopy(committed)
    ids = [r["item"] for r in old["rows"]]
    old["editorial"] = [event(world, old, GPT, ids)]
    changed = copy.deepcopy(items)
    changed["sat-1-m1-q16"]["rationale"][0]["text"] += " Check: g(4) = 19."
    rows = D.ledger_rows(record, changed, BASE, {}, dict(committed["rows"][0]["author"]), {})
    for row in rows:  # keep the committed machine records and screens
        row["machine"] = next(r for r in committed["rows"] if r["item"] == row["item"])["machine"]
    refreshed = D.refresh_ledger(record, rows, old)
    assert refreshed["editorial"] == old["editorial"], "an event is not erased by a refresh"
    found = D.check_drafts(record, refreshed, changed, BASE, rows)
    assert any(v.rule == "drafts editorial" and "source_sha256" in v.measured for v in found)


def test_a_later_valid_review_supersedes_a_stale_revision_request(world: Any) -> None:
    """E001 asks for a revision; the author revises; a valid E002 that read the new version
    clears the stale coverage while E001 stays in the history."""
    record, items, committed, expected = world
    old = copy.deepcopy(committed)
    ids = [r["item"] for r in old["rows"]]
    first = event(world, old, GPT, ids)
    first["verdict"] = "revise"
    old["editorial"] = [first]
    assert editorial(world, old) == []
    changed = copy.deepcopy(items)
    changed["sat-1-m1-q16"]["rationale"][0]["text"] += " Check: g(4) = 19."
    rows = D.ledger_rows(record, changed, BASE, {}, dict(committed["rows"][0]["author"]), {})
    for row in rows:
        row["machine"] = next(r for r in committed["rows"] if r["item"] == row["item"])["machine"]
    refreshed = D.refresh_ledger(record, rows, old)
    stale = [
        v
        for v in D.check_drafts(record, refreshed, changed, BASE, rows)
        if v.rule == "drafts editorial"
    ]
    assert stale and "sat-1-m1-q16" in stale[0].measured
    second = event(world, refreshed, GPT, ids)
    second["id"] = "sat-1-E002"
    second["source_sha256"] = D.source_hash(I.hashes(changed, BASE), ids)
    refreshed["editorial"] = [first, second]
    again = D.check_drafts(record, refreshed, changed, BASE, rows)
    assert [v for v in again if v.rule == "drafts editorial"] == []
    assert refreshed["editorial"][0] == first, "E001 stays in the history"
    # a re-review that covers only some of the stale items leaves the rest open
    partial = copy.deepcopy(refreshed)
    partial["editorial"][1]["items"] = ["sat-1-r1-q08"]
    partial["editorial"][1]["author_lines"] = sorted({r["author"]["line"] for r in rows})[:1]
    partial["editorial"][1]["source_sha256"] = D.source_hash(
        I.hashes(changed, BASE), ["sat-1-r1-q08"]
    )
    left = [
        v
        for v in D.check_drafts(record, partial, changed, BASE, rows)
        if v.rule == "drafts editorial" and "source_sha256" in v.measured
    ]
    assert left and "sat-1-m1-q16" in left[0].measured


def test_only_an_independent_review_supersedes_a_stale_event(world: Any) -> None:
    """A current-hash re-read by the author's own line, or by the author's family, leaves the
    stale event reported: superseding needs an event that passes the independence rules."""
    record, items, committed, expected = world
    old = copy.deepcopy(committed)
    ids = [r["item"] for r in old["rows"]]
    first = event(world, old, GPT, ids)
    first["verdict"] = "revise"
    old["editorial"] = [first]
    changed = copy.deepcopy(items)
    changed["sat-1-m1-q16"]["rationale"][0]["text"] += " Check: g(4) = 19."
    rows = D.ledger_rows(record, changed, BASE, {}, dict(committed["rows"][0]["author"]), {})
    for row in rows:
        row["machine"] = next(r for r in committed["rows"] if r["item"] == row["item"])["machine"]
    refreshed = D.refresh_ledger(record, rows, old)

    def stale_after(reviewer: dict[str, str]) -> list[Any]:
        later = event(world, refreshed, reviewer, ids)
        later["id"] = "sat-1-E002"
        later["source_sha256"] = D.source_hash(I.hashes(changed, BASE), ids)
        ledger = copy.deepcopy(refreshed)
        ledger["editorial"] = [first, later]
        return [
            v
            for v in D.check_drafts(record, ledger, changed, BASE, rows)
            if v.rule == "drafts editorial" and v.where == "sat-1-E001"
        ]

    assert stale_after(SONNET) != [], "the author's own line"
    assert stale_after(OPUS) != [], "another line of the author's family"
    assert stale_after(GPT) == [], "an independent review does supersede"
