from __future__ import annotations

import copy
from pathlib import Path

import pytest
import sat_checked_forms as checked
import sat_form_checks
from apcy import sat_drafts, sat_items
from apcy.sat_solves import SolveError


def test_sat2_checked_ledger_uses_all_verified_module_returns() -> None:
    form = "sat-2"
    ledger = checked.checked_drafts(form)
    plan = sat_form_checks.load_yaml(checked.ROOT / "blueprints/sat" / f"{form}.yaml")
    items, problems = sat_items.load_form_items(sat_form_checks.ITEMS_ROOT, form)
    assert not problems
    assert len(ledger["rows"]) == len(items) == 147
    assert {row["status"] for row in ledger["rows"]} == {"checked"}
    assert sum(len(row["solves"]) for row in ledger["rows"]) == 294
    assert not sat_drafts.check_drafts(
        plan, ledger, items, sat_form_checks.ITEMS_ROOT / form, sat_form_checks.ledger(form)["rows"]
    )


def test_second_import_reverifies_checked_ledger(monkeypatch: pytest.MonkeyPatch) -> None:
    first = checked.checked_drafts("sat-2")
    monkeypatch.setattr(checked.sat_form_checks, "ledger", lambda _form: copy.deepcopy(first))
    second = checked.checked_drafts("sat-2")
    assert second == first


def test_rejects_tampered_stored_solve(monkeypatch: pytest.MonkeyPatch) -> None:
    stored = checked.checked_drafts("sat-2")
    stored["rows"][0]["solves"][0]["answer"] = "tampered"
    monkeypatch.setattr(checked.sat_form_checks, "ledger", lambda _form: copy.deepcopy(stored))
    with pytest.raises(SolveError, match="stored solve evidence does not match"):
        checked.checked_drafts("sat-2")


def test_rejects_checked_state_without_evidence(monkeypatch: pytest.MonkeyPatch) -> None:
    stored = checked.checked_drafts("sat-2")
    stored["rows"][0]["solves"] = []
    monkeypatch.setattr(checked.sat_form_checks, "ledger", lambda _form: copy.deepcopy(stored))
    with pytest.raises(SolveError, match="checked state has no verified"):
        checked.checked_drafts("sat-2")


def test_sat2_has_six_current_returns_and_panel() -> None:
    reviews = checked.ROOT / "reviews/sat/sat-2"
    assert (reviews / "panel.json").is_file()
    for module in checked.MODULES:
        assert list((reviews / "timed" / module).iterdir())
    ledger = checked.checked_drafts("sat-2")
    assert len(ledger["rows"]) == 147


def test_rejects_stale_imported_hash_in_memory(monkeypatch: pytest.MonkeyPatch) -> None:
    original = checked.imported_module

    def stale(form: str, module: str, **kwargs: Path) -> dict:
        result = original(form, module, **kwargs)
        result = copy.deepcopy(result)
        result["rows"][0]["slot_hash"] = "0" * 64
        return result

    monkeypatch.setattr(checked, "imported_module", stale)
    with pytest.raises(SolveError, match="item or slot hash is stale"):
        checked.checked_drafts("sat-2")


def test_rejects_unresolved_dissent(monkeypatch: pytest.MonkeyPatch) -> None:
    stored = checked.checked_drafts("sat-2")
    stored["rows"][0]["status"] = "drafted"
    stored["rows"][0]["solves"] = []
    monkeypatch.setattr(checked.sat_form_checks, "ledger", lambda _form: copy.deepcopy(stored))
    original = checked.imported_module

    def dissent(form: str, module: str, **kwargs: Path) -> dict:
        result = copy.deepcopy(original(form, module, **kwargs))
        result["rows"][0]["solves"][0]["agrees"] = False
        result["rows"][0]["solves"][1]["agrees"] = False
        return result

    monkeypatch.setattr(checked, "imported_module", dissent)
    with pytest.raises(SolveError, match="failed validation"):
        checked.checked_drafts("sat-2")


def test_rejects_staged_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    stored = checked.checked_drafts("sat-2")
    stored["rows"][0]["status"] = "drafted"
    stored["rows"][0]["solves"] = []
    monkeypatch.setattr(checked.sat_form_checks, "ledger", lambda _form: copy.deepcopy(stored))
    original = checked.imported_module

    def staged(form: str, module: str, **kwargs: Path) -> dict:
        result = copy.deepcopy(original(form, module, **kwargs))
        result["rows"][0]["solves"] = result["rows"][0]["solves"][:1]
        return result

    monkeypatch.setattr(checked, "imported_module", staged)
    with pytest.raises(SolveError, match="failed validation"):
        checked.checked_drafts("sat-2")
