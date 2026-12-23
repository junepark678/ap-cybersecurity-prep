"""Reproduce each additional SAT form and trace every decision to its reading packet."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_drafts, sat_items
from apcy.yamlio import load_yaml


def _check_packet(
    report: Path, events: list[dict[str, Any]], rows: dict[str, Any], findings: dict[str, Any]
) -> None:
    tag = report.name.removesuffix("-cross.md")
    assert tag != report.name and report.read_text(encoding="utf-8").strip()
    first = json.loads(report.with_name(f"{tag}-first.json").read_bytes())
    final = json.loads(report.with_name(f"{tag}-final.json").read_bytes())
    assert set(first) == {r["item"] for r in final}
    assert len(events) == len(first) == len(final)
    for event, review in zip(events, final, strict=True):
        item = review["item"]
        assert event["items"] == [item]
        assert isinstance(first[item], str | dict) and first[item]
        assert review["slot_hash"] == rows[item]["slot_hash"]
        assert review["revision"][:8] == tag.rsplit("-", 1)[1]
        assert event["date"] == review["date"]
        assert event["reviewer"] == {
            "model": review["reviewer_model"],
            "family": review["provider"],
            "line": review["line"],
        }
        assert event["author_lines"] == [rows[item]["author"]["line"]]
        assert event["source_sha256"] == sat_drafts.source_hash({item: review["item_hash"]}, [item])
        assert event["verdict"] == review["verdict"]
        assert review["note"].strip()
        assert (
            bool(event["findings"]) == bool(review["findings"]) == (review["verdict"] == "revise")
        )
        for fid in event["findings"]:
            finding = findings.pop(fid)
            assert finding["item"] == item and finding["status"] == "fixed"
            assert finding["summary"].startswith(review["note"])


def _review_history(ledger: dict[str, Any], directory: Path) -> None:
    rows = {row["item"]: row for row in ledger["rows"]}
    findings = {finding["id"]: finding for finding in ledger["findings"]}
    assert len(findings) == len(ledger["findings"])
    packets = defaultdict(list)
    latest = {}
    for event in ledger["editorial"]:
        (item,) = event["items"]
        latest[item] = event
        report = Path(event["report"])
        assert report.parent == directory
        packets[report].append(event)
    assert set(packets) == set(directory.glob("*-cross.md"))
    for report, events in packets.items():
        _check_packet(report, events, rows, findings)
    assert not findings
    assert latest.keys() == rows.keys()
    for item, event in latest.items():
        assert event["verdict"] == "pass", item
        assert event["source_sha256"] == sat_drafts.source_hash(
            {item: rows[item]["item_hash"]}, [item]
        ), item


@pytest.mark.parametrize("form", ["sat-2", "sat-3", "sat-4", "sat-5"])
def test_current_draft_and_review_history(form: str) -> None:
    base = Path("reviews/sat") / form
    ledger = load_yaml(base / "drafts.yaml")
    plan = load_yaml(Path("blueprints/sat") / f"{form}.yaml")
    items, errors = sat_items.load_form_items(checks.ITEMS_ROOT, form)
    assert not errors
    assert len(ledger["rows"]) == len(items) == 147
    assert ledger["protocol"] == sat_drafts.MODEL_LINE_PROTOCOL
    fresh = checks.ledger(form)
    assert ledger == fresh
    assert not sat_drafts.check_drafts(plan, ledger, items, checks.ITEMS_ROOT / form, fresh["rows"])
    _review_history(ledger, base / "editorial")


@pytest.mark.parametrize("form", ["sat-2", "sat-3", "sat-4", "sat-5"])
def test_checked_form_is_complete_and_current(form: str) -> None:
    from sat_checked_forms import checked_drafts

    ledger = checked_drafts(form)
    items, errors = sat_items.load_form_items(checks.ITEMS_ROOT, form)
    assert not errors
    assert {row["item"] for row in ledger["rows"]} == set(items)
    assert {row["status"] for row in ledger["rows"]} == {"checked"}
    for row in ledger["rows"]:
        assert len(row["solves"]) == 2
        assert len({solve["solver"]["line"] for solve in row["solves"]}) == 2
        assert all(solve["blind"] and solve["sealed_sha256"] for solve in row["solves"])
