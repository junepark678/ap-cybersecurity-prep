"""Join Form 3's calculator checks, worked answers and keyed review to the draft inventory."""

from __future__ import annotations

import hashlib

import assemble_bc3_checks as checks
import yaml
from apcy.yamlio import load_yaml


def test_bc3_all_answers_and_original_authors_reproduce() -> None:
    ledger = load_yaml(checks.LEDGER)
    assert len(ledger["inventory"]) == 48
    assert len(ledger["rows"]) == 64
    assert sum(len(row.get("points", [])) for row in ledger["rows"]) == 54
    assert {row["item"] for row in ledger["rows"] if row["author"]["model"] == "gpt-6.2-sol"} == {
        f"bc-3-mcq-a-q{i:02d}" for i in range(5, 9)
    }
    assert checks.assemble(checks._records()) == ledger


def test_bc3_current_reviews_cover_each_part_and_the_same_inventory() -> None:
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
    assert {event["reviewer"]["model"] for event in events} == {"gpt-6.1-terra"}
    assert {event["source_sha256"] for event in events} == {
        hashlib.sha256(yaml.safe_dump(hashes).encode()).hexdigest()
    }
    assert set(checks.draft_screens(ledger, hashes)) == set(hashes)
    hashes["bc-3-frq-b-q04/c"] = "0" * 64
    assert checks.draft_screens(ledger, hashes) == {}
