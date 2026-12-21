"""Focused checks for the reusable SAT2–5 author checker and ledger assembly."""
from __future__ import annotations

import pytest
import sat_form_checks as checks


def test_no_items_emits_draft_protocol_and_empty_ledger(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "_chunks", lambda: {})
    monkeypatch.setattr(checks.sat_items, "load_form_items", lambda *args: ({}, []))
    ledger = checks.ledger("sat-2")
    assert ledger["protocol"] == "sat-review-drafts/2"
    assert ledger["form"] == "sat-2" and ledger["rows"] == []


def test_missing_math_coverage_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "_chunks", lambda: {})
    item = {"slot": {"module": "m1"}}
    monkeypatch.setattr(
        checks.sat_items, "load_form_items", lambda *args: ({"sat-2-m1-q01": item}, [])
    )
    with pytest.raises(checks.CheckFailure, match="missing Math checker coverage"):
        checks.records("sat-2")


def test_duplicate_checker_id_is_rejected() -> None:
    found: dict[str, dict] = {}
    checks._add_check(found, "sat-2-m1-q01", {})
    with pytest.raises(checks.CheckFailure, match="duplicate checker"):
        checks._add_check(found, "sat-2-m1-q01", {})
