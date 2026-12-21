"""Verify the machine evidence and the boundary between authorship and independent review."""

from __future__ import annotations

from copy import deepcopy

import assemble_bc2_checks as checks
import pytest
import yaml
from apcy.yamlio import load_yaml


def draft_snapshot(ledger):
    """Reconstruct the pre-solve state in memory without touching the sealed evidence."""
    draft = deepcopy(ledger)
    draft["findings"] = []
    draft["events"] = [event for event in draft["events"] if event["phase"] in {"plan", "draft"}]
    for slot in draft["inventory"]:
        slot["state"] = "drafted"
    for row in draft["rows"]:
        row.update(solves=[], status="agree", adjudication=None)
        if row["machine"]["calc_path"] == "verified":
            row["machine"]["calc_path"] = "pending"
        for point in row.get("points", []):
            point["solvers"] = []
    return draft


def test_checked_form_has_two_bound_solves_and_complete_scoring():
    ledger = load_yaml(checks.LEDGER)
    assert {slot["state"] for slot in ledger["inventory"]} == {"checked"}
    assert sum(r["machine"]["calc_path"] == "verified" for r in ledger["rows"]) == 13
    points = []
    for row in ledger["rows"]:
        assert len(row["solves"]) == 2
        assert all(
            solve["item_hash"] == row["item_hash"] and solve["blind"] and solve["agrees"]
            for solve in row["solves"]
        )
        for point in row.get("points", []):
            assert len(point["solvers"]) == 2
            if not all(point["solvers"]):
                points.append((row["item"], row["part"], point["id"], point["solvers"]))
    assert points == [("bc-2-frq-b-q04", "d", "d1", [True, False])]
    assert any(
        f["kind"] == "rubric" and f["item"] == "bc-2-frq-b-q04" and f["status"] == "fixed"
        for f in ledger["findings"]
    )
    revised = [row for row in ledger["rows"] if row["adjudication"]]
    assert [row["item"] for row in revised] == ["bc-2-mcq-a-q19"]
    decision = revised[0]["adjudication"]
    assert decision["outcome"] == "item-revised"
    assert decision["superseded_dissenting_lines"] == ["gpt-terra"]
    assert decision["supersedes_hash"] != revised[0]["item_hash"]
    with pytest.raises(ValueError, match="beyond the draft stage"):
        checks.assemble(checks._records())


def test_all_draft_machine_records_and_original_authors_match(tmp_path, monkeypatch) -> None:
    ledger = load_yaml(checks.LEDGER)
    assert len(ledger["inventory"]) == 48
    assert len(ledger["rows"]) == 64
    assert sum(len(row.get("points", [])) for row in ledger["rows"]) == 54
    assert sum(row["author"]["model"] == "gpt-6.2-sol" for row in ledger["rows"]) == 13
    draft = draft_snapshot(ledger)
    path = tmp_path / "draft.yaml"
    path.write_text(yaml.safe_dump(draft), encoding="utf-8")
    monkeypatch.setattr(checks, "LEDGER", path)
    assert checks.assemble(checks._records()) == draft


def test_draft_machine_coverage_cannot_drop_a_part_or_accept_an_alias() -> None:
    records = checks._records()
    records["bc-2-frq-b-q01"] = records.pop("bc-2-frq-b-q01/a")
    with pytest.raises(ValueError, match="cover exactly"):
        checks.assemble(records)


def test_any_changed_hash_invalidates_cross_question_review() -> None:
    ledger = load_yaml(checks.LEDGER)
    hashes = {
        row["item"] + ("/" + row["part"] if "part" in row else ""): row["item_hash"]
        for row in ledger["rows"]
    }
    ledger = draft_snapshot(ledger)
    assert set(checks.draft_screens(ledger, hashes)) == set(hashes)
    hashes["bc-2-mcq-a-q06"] = "0" * 64
    assert checks.draft_screens(ledger, hashes) == {}


def test_draft_assembly_cannot_rewrite_credits_or_solutions() -> None:
    ledger = load_yaml(checks.LEDGER)
    ledger = draft_snapshot(ledger)
    for key, value, reason in (
        ("author", {"model": "other"}, "original author"),
        ("solves", [{"answer": "sample"}], "solve evidence"),
        ("adjudication", {"decision": "sample"}, "solve evidence"),
        ("points", [{"solvers": [True]}], "solve evidence"),
    ):
        row = deepcopy(ledger["rows"][0])
        row[key] = value
        with pytest.raises(ValueError, match=reason):
            checks.draft_screens({"rows": [row]}, {})


def test_draft_review_is_bound_to_the_full_inventory(tmp_path, monkeypatch) -> None:
    ledger = load_yaml(checks.LEDGER)
    reports = (checks.LEDGER.parent / "editorial").glob("*.md")
    evidence = "\n".join(report.read_text(encoding="utf-8") for report in reports)
    assert all(row["item_hash"] in evidence for row in ledger["rows"])
    events = [event for event in ledger["events"] if event["phase"] == "draft"]
    assert {event["author"]["model"] for event in events} == {
        row["author"]["model"] for row in ledger["rows"]
    }
    events[0]["source_sha256"] = "0" * 64
    path = tmp_path / "stale.yaml"
    path.write_text(yaml.safe_dump(ledger), encoding="utf-8")
    monkeypatch.setattr(checks, "LEDGER", path)
    with pytest.raises(ValueError, match="stale review"):
        checks.assemble(checks._records())
