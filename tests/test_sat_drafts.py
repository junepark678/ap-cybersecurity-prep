"""The author-side ledger of a SAT form: shape, currency, derived fields, solver independence (#357)
and the editorial events."""

from __future__ import annotations

import copy
import hashlib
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


@pytest.fixture(scope="module")
def bare_world(world: Any) -> Any:
    """Synthetic author-only ledger for tests independent of live solves and editorial history."""
    record, items, committed, _ = world
    duplicates = D.duplicate_pairs(Path("items/sat"), I.REGISTRY_PATH)
    rows = D.ledger_rows(record, items, BASE, {}, dict(committed["rows"][0]["author"]), duplicates)
    return record, items, D.new_ledger(record, rows), rows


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


def test_every_row_is_author_side_with_no_solves(bare_world: Any) -> None:
    for row in bare_world[2]["rows"]:
        assert row["solves"] == [] and row["status"] == "drafted"
        assert row["author"] == {
            "model": "claude-sonnet-5-5",
            "family": "claude",
            "line": "claude-sonnet",
        }
    assert bare_world[2]["editorial"] == [] and bare_world[2]["findings"] == []


def test_a_changed_item_makes_its_row_stale(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    ledger["rows"][0]["item_hash"] = "0" * 64
    assert "drafts stale" in reasons(check(bare_world, ledger))


def test_a_stale_blueprint_hash_is_found(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    ledger["blueprint_hash"] = "1" * 64
    assert "drafts stale" in reasons(check(bare_world, ledger))


def test_a_missing_row_and_a_row_out_of_order_are_found(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    ledger["rows"].pop()
    assert "drafts row" in reasons(check(bare_world, ledger))
    ledger = copy.deepcopy(bare_world[2])
    ledger["rows"].reverse()
    assert "drafts order" in reasons(check(bare_world, ledger))


def test_a_screen_that_disagrees_with_the_record_is_found(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    ledger["rows"][0]["screens"]["clues"]["result"] = "flagged"
    assert "drafts screens" in reasons(check(bare_world, ledger))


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


def test_a_solve_by_the_authors_own_line_is_found(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    row = ledger["rows"][0]
    row["solves"] = [solve(row, "claude-sonnet", "claude")]
    assert "drafts solver" in reasons(check(bare_world, ledger)) or "drafts schema" in reasons(
        check(bare_world, ledger)
    )


def test_a_checked_row_needs_a_solver_of_another_family(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    row = ledger["rows"][0]
    row["solves"] = [solve(row, "claude-opus", "claude")]
    row["status"] = "checked"
    found = reasons(check(bare_world, ledger))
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


def test_an_independent_reviewer_is_accepted(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    ids = [r["item"] for r in ledger["rows"]]
    ledger["editorial"] = [event(bare_world, ledger, GPT, ids)]
    assert editorial(bare_world, ledger) == []


def test_a_reviewer_of_the_authors_own_line_or_family_is_found(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    ids = [r["item"] for r in ledger["rows"]]
    for reviewer in (SONNET, OPUS):
        ledger["editorial"] = [event(bare_world, ledger, reviewer, ids)]
        assert editorial(bare_world, ledger), reviewer["line"]


def test_a_reviewer_must_be_independent_of_every_author_of_a_mixed_batch(bare_world: Any) -> None:
    ledger = copy.deepcopy(bare_world[2])
    ids = [r["item"] for r in ledger["rows"]]
    ledger["rows"][0]["author"] = dict(GPT)  # one item of the batch is the reviewer's own family
    ledger["editorial"] = [
        event(bare_world, ledger, {**GPT, "line": "gpt-other", "model": "gpt-6.4"}, ids)
    ]
    found = editorial(bare_world, ledger)
    assert found and any("family" in v.measured for v in found)
    # the same batch read by a third family is fine
    ledger["editorial"] = [event(bare_world, ledger, GEMINI, ids)]
    assert editorial(bare_world, ledger) == []
    # and the authors' own line is refused whatever the family says
    ledger["editorial"] = [event(bare_world, ledger, {**GEMINI, "line": "gpt-astra"}, ids)]
    assert editorial(bare_world, ledger)


def test_a_refresh_keeps_the_events_findings_and_solves_of_unchanged_items(bare_world: Any) -> None:
    record, items, committed, expected = bare_world
    old = copy.deepcopy(committed)
    ids = [r["item"] for r in old["rows"]]
    old["editorial"] = [event(bare_world, old, GPT, ids)]
    old["findings"] = [
        {"id": "sat-1-F001", "item": ids[0], "kind": "clue", "status": "open", "summary": "A cue."}
    ]
    old["rows"][0]["solves"] = [solve(old["rows"][0], "gpt-sol", "openai")]
    old["rows"][0]["status"] = "checked"
    fresh = D.ledger_rows(record, items, BASE, {}, dict(committed["rows"][0]["author"]), {})
    refreshed = D.refresh_ledger(record, copy.deepcopy(fresh), old)
    assert refreshed["editorial"] == old["editorial"] and refreshed["findings"] == old["findings"]
    assert refreshed["rows"][0]["solves"] == old["rows"][0]["solves"]
    assert refreshed["rows"][0]["status"] == "checked"
    assert editorial(bare_world, refreshed) == []
    assert D.refresh_ledger(record, copy.deepcopy(fresh), None)["editorial"] == []


def test_a_refresh_after_an_edit_keeps_the_event_and_the_check_flags_it(bare_world: Any) -> None:
    record, items, committed, expected = bare_world
    old = copy.deepcopy(committed)
    ids = [r["item"] for r in old["rows"]]
    old["editorial"] = [event(bare_world, old, GPT, ids)]
    changed = copy.deepcopy(items)
    changed["sat-1-m1-q16"]["rationale"][0]["text"] += " Check: g(4) = 19."
    rows = D.ledger_rows(record, changed, BASE, {}, dict(committed["rows"][0]["author"]), {})
    for row in rows:  # keep the committed machine records and screens
        row["machine"] = next(r for r in committed["rows"] if r["item"] == row["item"])["machine"]
    refreshed = D.refresh_ledger(record, rows, old)
    assert refreshed["editorial"] == old["editorial"], "an event is not erased by a refresh"
    found = D.check_drafts(record, refreshed, changed, BASE, rows)
    assert any(v.rule == "drafts editorial" and "source_sha256" in v.measured for v in found)


def test_a_later_valid_review_supersedes_a_stale_revision_request(bare_world: Any) -> None:
    """E001 asks for a revision; the author revises; a valid E002 that read the new version
    clears the stale coverage while E001 stays in the history."""
    record, items, committed, expected = bare_world
    old = copy.deepcopy(committed)
    ids = [r["item"] for r in old["rows"]]
    first = event(bare_world, old, GPT, ids)
    first["verdict"] = "revise"
    old["editorial"] = [first]
    assert editorial(bare_world, old) == []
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
    second = event(bare_world, refreshed, GPT, ids)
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


def test_only_an_independent_review_supersedes_a_stale_event(bare_world: Any) -> None:
    """A current-hash re-read by the author's own line, or by the author's family, leaves the
    stale event reported: superseding needs an event that passes the independence rules."""
    record, items, committed, expected = bare_world
    old = copy.deepcopy(committed)
    ids = [r["item"] for r in old["rows"]]
    first = event(bare_world, old, GPT, ids)
    first["verdict"] = "revise"
    old["editorial"] = [first]
    changed = copy.deepcopy(items)
    changed["sat-1-m1-q16"]["rationale"][0]["text"] += " Check: g(4) = 19."
    rows = D.ledger_rows(record, changed, BASE, {}, dict(committed["rows"][0]["author"]), {})
    for row in rows:
        row["machine"] = next(r for r in committed["rows"] if r["item"] == row["item"])["machine"]
    refreshed = D.refresh_ledger(record, rows, old)

    def stale_after(reviewer: dict[str, str]) -> list[Any]:
        later = event(bare_world, refreshed, reviewer, ids)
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


def test_committed_live_editorial_history_keeps_e001_and_e002(world: Any) -> None:
    events = world[2]["editorial"]
    by_id = {entry["id"]: entry for entry in events}
    assert {"sat-1-E001", "sat-1-E002"} <= by_id.keys()
    assert by_id["sat-1-E001"]["source_sha256"] != by_id["sat-1-E002"]["source_sha256"]
    assert all(
        entry["items"] and entry["report"] for entry in (by_id["sat-1-E001"], by_id["sat-1-E002"])
    )
    authors = [row["author"] for row in world[2]["rows"]]
    assert all(
        event["reviewer"]["line"] not in {author["line"] for author in authors}
        and event["reviewer"]["family"] not in {author["family"] for author in authors}
        for event in (by_id["sat-1-E001"], by_id["sat-1-E002"])
    )


def test_pilot_checks_join_current_items_and_measured_primary_returns(world: Any) -> None:
    _, items, ledger, _ = world
    current = load_yaml(LEDGER.with_name("checks.yaml"))["rounds"][-1]
    checks = {row["id"]: row for row in current["covered_items"]}
    assert checks.keys() == items.keys()
    # The original whole-form approval is followed by the item reviews for #517.
    history = ledger["editorial"]
    pilot = next(event for event in history if event["id"] == "sat-1-E027")
    assert pilot["reviewer"]["line"] == "gpt-sol"
    assert set(pilot["items"]) == items.keys()
    latest = {
        name: event for event in history[history.index(pilot) + 1 :] for name in event["items"]
    }
    assert latest.keys() == items.keys()
    hashes = I.hashes(items, BASE)
    assert all(f["status"] in ("fixed", "withdrawn") for f in ledger["findings"])
    for row in ledger["rows"]:
        name = row["item"]
        item, check = items[name], checks[name]
        final = latest[name]
        assert final["reviewer"]["line"] == "gpt-sol"
        assert final["verdict"] == "pass"
        assert final["source_sha256"] == D.source_hash(hashes, final["items"])
        assert Path(final["report"]).is_file()
        assert check["hash"] == row["item_hash"] == I.item_hash(item, BASE)
        assert check["slot_hash"] == row["slot_hash"]
        assert check["fingerprint"] == item["fingerprint"]
        assert row["status"] == "checked"
        assert all(
            check[field]
            for field in (
                "full_solve",
                "answer_ok",
                "rationale_ok",
                "accessibility_ok",
                "independence_ok",
                "clue_ok",
            )
        )
        assert Path(check["blind_result_ref"]).is_file()
        primary = row["solves"]
        lines = {s["solver"]["line"] for s in primary}
        assert len(primary) == 2 and lines == {"gpt-astra", "gpt-terra"}
        assert final["reviewer"]["line"] not in lines
        assert len({s["sealed_sha256"] for s in primary}) == 2
        assert all(s["blind"] and s["agrees"] for s in primary)
        assert check["elapsed_seconds"] == max(s["seconds"] for s in primary)
        for solve in row["solves"]:
            answer = solve["answer"]
            correct = (
                D.numeric_entry_matches(answer, item["key"])
                if row["response_format"] == "spr"
                else answer == item["key"]
            )
            assert solve["agrees"] == correct, name


@pytest.mark.parametrize("section", ["r", "m"])
@pytest.mark.parametrize("scored", [False, True])
def test_pilot_observed_branch_separation(world: Any, section: str, scored: bool) -> None:
    checks = load_yaml(LEDGER.with_name("checks.yaml"))["rounds"][-1]["covered_items"]
    indices = {"easy": 1, "medium": 2, "hard": 3}
    means = []
    for suffix in ("2-lower", "1", "2-upper"):
        bands = [
            indices[row["review_band"]]
            for row in checks
            if (slot := world[1][row["id"]]["slot"])["module"] == section + suffix
            and not (scored and slot["pretest"])
        ]
        assert len(bands) == (27 if section == "r" else 22) - (2 if scored else 0)
        means.append(sum(bands) / len(bands))
    lower, first, upper = means
    assert lower < first < upper
    assert upper - lower >= 0.5


def test_pilot_proof_references_match_the_archived_inventory() -> None:
    proof = LEDGER.with_name("proof.sha256")
    report = LEDGER.with_name("pilot.md").read_text(encoding="utf-8")
    hashes = {
        path: digest
        for digest, path in (line.split("  ", 1) for line in proof.read_text().splitlines())
    }
    assert len(hashes) == 108
    assert f"Source plan `{hashes['source/plan.json']}`" in report
    assert f"Inventory `{hashlib.sha256(proof.read_bytes()).hexdigest()}`" in report
