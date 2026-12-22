"""Focused checks for the reusable SAT2–5 author checker and ledger assembly."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import sat_form_checks as checks


def test_no_items_emits_draft_protocol_and_empty_ledger(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "_chunks", lambda form: {})
    monkeypatch.setattr(checks.sat_items, "load_form_items", lambda *args: ({}, []))
    ledger = checks.ledger("sat-2")
    assert ledger["protocol"] == "sat-review-drafts/2"
    assert ledger["form"] == "sat-2" and ledger["rows"] == []


def test_missing_math_coverage_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "_chunks", lambda form: {})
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


def test_checker_must_belong_to_the_same_form(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "_chunks", lambda form: {"sat-3-m1-q01": {}})
    monkeypatch.setattr(checks.sat_items, "load_form_items", lambda *args: ({}, []))
    with pytest.raises(checks.CheckFailure, match="unknown checker IDs"):
        checks.records("sat-2")


def test_load_only_one_form(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "ROOT", tmp_path)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/sat2_m1_q02.py").write_text("def records(): return {'sat-2-m1-q02': {}}")
    (tmp_path / "tests/sat3_m1_q02.py").write_text("raise AssertionError('unrelated form')")
    assert checks._chunks("sat-2") == {"sat-2-m1-q02": {}}


def test_spr_multiple_answers_and_rejected_distractors() -> None:
    values = [Fraction(-2), Fraction(3, 2)]
    item = {"key": ["-2", "3/2"], "distractors": [{"error": "lost-sign", "value": "2"}]}
    assert checks.entry_checks(item, values) == values
    item["distractors"][0]["value"] = "1.5"
    with pytest.raises(checks.CheckFailure, match="would be accepted"):
        checks.entry_checks(item, values)
