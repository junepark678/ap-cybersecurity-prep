"""Join Form 4's calculator checks, worked answers and keyed review to the draft inventory."""

from __future__ import annotations

import hashlib

import assemble_bc4_checks as checks
import pytest
import yaml
from apcy.yamlio import load_yaml
from bc_draft_checks import draft_snapshot


def test_bc4_all_answers_and_original_authors_reproduce(tmp_path, monkeypatch) -> None:
    ledger = load_yaml(checks.LEDGER)
    assert len(ledger["inventory"]) == 48
    assert len(ledger["rows"]) == 64
    assert sum(len(row.get("points", [])) for row in ledger["rows"]) == 54
    assert {row["author"]["model"] for row in ledger["rows"]} == {"gpt-6-luna"}
    with pytest.raises(ValueError, match="beyond the draft stage"):
        checks.assemble(checks._records())
    draft = draft_snapshot(ledger)
    path = tmp_path / "draft.yaml"
    path.write_text(yaml.safe_dump(draft), encoding="utf-8")
    monkeypatch.setattr(checks, "LEDGER", path)
    assert checks.assemble(checks._records()) == draft


def test_bc4_all_current_responses_and_calculator_paths_are_checked() -> None:
    ledger = load_yaml(checks.LEDGER)
    assert {slot["state"] for slot in ledger["inventory"]} == {"checked"}
    assert sum(r["machine"]["calc_path"] == "verified" for r in ledger["rows"]) == 16
    for row in ledger["rows"]:
        assert len(row["solves"]) == 2
        assert len({s["solver"]["model"] for s in row["solves"]}) == 2
        assert all(
            s["item_hash"] == row["item_hash"] and s["blind"] and s["agrees"] for s in row["solves"]
        )
        assert row["screens"]["time"]["result"] == "clear"
        assert all(point["solvers"] == [True, True] for point in row.get("points", []))


def test_bc4_current_reviews_cover_each_part_and_the_same_inventory() -> None:
    ledger = load_yaml(checks.LEDGER)
    hashes = {
        row["item"] + ("/" + row["part"] if "part" in row else ""): row["item_hash"]
        for row in ledger["rows"]
    }
    reports = (checks.LEDGER.parent / "editorial").glob("*.md")
    evidence = "\n".join(report.read_text(encoding="utf-8") for report in reports)
    assert all(digest in evidence for digest in hashes.values())
    events = [event for event in ledger["events"] if event["phase"] == "draft"]
    assert {event["author"]["model"] for event in events} == {
        row["author"]["model"] for row in ledger["rows"]
    }
    assert {event["reviewer"]["model"] for event in events} == {"gpt-6.1-terra", "gpt-6.2-sol"}
    assert {event["source_sha256"] for event in events} == {
        hashlib.sha256(yaml.safe_dump(hashes).encode()).hexdigest()
    }
    ledger = draft_snapshot(ledger)
    assert set(checks.draft_screens(ledger, hashes)) == set(hashes)
    hashes["bc-4-frq-b-q04/c"] = "0" * 64
    assert checks.draft_screens(ledger, hashes) == {}


def test_bc4_replacements_preserve_dissent_and_point_disposition() -> None:
    ledger = load_yaml(checks.LEDGER)
    expected = {
        "bc-4-frq-a-q01/a": [],
        "bc-4-frq-a-q01/b": ["gpt-terra"],
        "bc-4-frq-a-q01/c": [],
        "bc-4-mcq-a-q21": ["gpt-terra"],
        "bc-4-frq-b-q04/a": [],
    }
    decisions = {
        row["item"] + ("/" + row["part"] if "part" in row else ""): row
        for row in ledger["rows"]
        if row["adjudication"]
    }
    assert decisions.keys() == expected.keys()
    for identity, row in decisions.items():
        ruling = row["adjudication"]
        assert row["status"] == "adjudicated"
        assert ruling["outcome"] == "item-revised"
        assert ruling["supersedes_hash"] != row["item_hash"]
        assert ruling["superseded_dissenting_lines"] == expected[identity]
        assert ruling["by"] == ["gpt-6.2-sol"]
        report = "sol-final.md" if "frq-a" in identity else "sol-sector.md"
        evidence = (checks.LEDGER.parent / "editorial" / report).read_text(encoding="utf-8")
        assert ruling["supersedes_hash"] in evidence and row["item_hash"] in evidence
    assert {f["id"]: f["status"] for f in ledger["findings"]} == {
        "bc-4-F001": "fixed",
        "bc-4-F002": "fixed",
        "bc-4-F003": "fixed",
    }
