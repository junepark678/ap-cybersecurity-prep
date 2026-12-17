"""The annual outage recipe reads complete, independent claims from the printed record."""

from __future__ import annotations

from itertools import permutations
from pathlib import Path
from typing import Any

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml


@pytest.fixture
def record() -> dict[str, Any]:
    return load_yaml(Path("tests/fixtures/verify/outages.yaml"))


@pytest.fixture
def table(record: dict[str, Any]) -> dict[str, Any]:
    return record["stimulus"]["blocks"][0]


def finding(record: dict[str, Any]) -> str:
    status, message = runner.check_item(record, {})
    assert status == runner.FAILED
    return message


def test_all_option_orders_and_wrong_keys(record: dict[str, Any]) -> None:
    options = record["options"]
    for order in permutations(OPTION_LABELS):
        record["options"] = dict(zip(OPTION_LABELS, (options[k] for k in order), strict=True))
        record["key"] = OPTION_LABELS[order.index("D")]
        assert runner.check_item(record, {}) == (runner.VERIFIED, "")
        record["key"] = OPTION_LABELS[order.index("A")]
        assert "wrong key letter" in finding(record)


def test_estimates_follow_measures_and_ignore_asset_value(
    record: dict[str, Any], table: dict[str, Any]
) -> None:
    rows = table["rows"]
    rows[3][1] = "$84,000"
    for order in permutations(rows):
        table["rows"] = list(order)
        assert runner.check_item(record, {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize(
    ("row", "estimate", "answer"),
    [
        (0, "1", "One outage a year with $400 in combined annual losses"),
        (1, "$1,025", "4 outages a year with $4600 in combined annual losses"),
        (2, "$225", "Four outages a year with $2,000 in combined annual losses"),
    ],
)
def test_mutated_estimates_recompute_both_fields(
    record: dict[str, Any], table: dict[str, Any], row: int, estimate: str, answer: str
) -> None:
    table["rows"][row][1] = estimate
    assert "no option satisfies" in finding(record)
    record["options"]["C"][0]["text"] = answer
    assert "selects C" in finding(record)
    record["key"] = "C"
    assert runner.check_item(record, {}) == (runner.VERIFIED, "")


def test_duplicate_matching_claims_fail(record: dict[str, Any]) -> None:
    record["options"]["A"][0]["text"] = "4 outages a year with $1600 in combined annual losses."
    assert "not unique" in finding(record)


@pytest.mark.parametrize("row", range(4))
def test_missing_and_duplicate_measures_fail(
    table: dict[str, Any], record: dict[str, Any], row: int
) -> None:
    removed = table["rows"].pop(row)
    assert "missing outage measures" in finding(record)
    table["rows"].extend([removed, removed])
    assert "duplicate outage measure" in finding(record)


@pytest.mark.parametrize(
    ("row", "value"),
    [(0, "0"), (0, "4 or 5"), (0, "4.5"), (1, "$-275"), (2, "125"), (3, "$1,60")],
)
def test_malformed_estimates_fail(
    record: dict[str, Any], table: dict[str, Any], row: int, value: str
) -> None:
    table["rows"][row][1] = value
    assert "could not evaluate" in finding(record)


def test_unsupported_evidence_fails(record: dict[str, Any], table: dict[str, Any]) -> None:
    table["rows"].append(["Overtime per outage", "$20"])
    assert "unsupported outage measure" in finding(record)
    table["rows"][-1].pop()
    assert "two cells" in finding(record)
    table["columns"].reverse()
    assert "Measure and Estimate" in finding(record)


def test_one_unambiguous_table(record: dict[str, Any], table: dict[str, Any]) -> None:
    for blocks in ([], [table, table], [table, {"type": "paragraph", "text": "Add $100."}]):
        record["stimulus"]["blocks"] = blocks
        assert "exactly one" in finding(record)


def test_scope_must_match(record: dict[str, Any], table: dict[str, Any]) -> None:
    table["caption"] = "Estimates for a different company"
    assert "caption" in finding(record)
    del table["caption"]
    stem = record["stem"][0]["text"]
    for word in ("monthly", "per-outage", "annual replacement"):
        record["stem"][0]["text"] = stem.replace("annual", word)
        assert "ask for both" in finding(record)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "Four outages a year",
        "$1,600 in combined annual losses",
        "Four outages a month with $1,600 in combined annual losses",
        "Four outages a year with $1,60 in equipment replacement costs",
        "Four outages a year with $1,600 in annual profits",
        "Four outages a year with $1,600 in combined annual losses or $500 in refunds",
        "Several outages a year with $1,600 in combined annual losses",
        "One outages a year with $1,600 in combined annual losses",
    ],
)
def test_unreadable_distractors_are_findings(record: dict[str, Any], text: str) -> None:
    record["options"]["A"][0]["text"] = text
    assert "option A" in finding(record)
