"""Printed classification rules, recorded ratings and independent plan constraints."""

from __future__ import annotations

from itertools import permutations
from pathlib import Path
from typing import Any

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml

Record = dict[str, Any]


@pytest.fixture
def register() -> Record:
    return load_yaml(Path("tests/fixtures/verify/risk-register.yaml"))


@pytest.fixture
def table(register: Record) -> Record:
    return register["stimulus"]["blocks"][0]


@pytest.fixture
def upload() -> Record:
    return load_yaml(Path("tests/fixtures/verify/risk-upload.yaml"))


def finding(record: Record) -> str:
    status, message = runner.check_item(record, {})
    assert status == runner.FAILED
    return message


@pytest.mark.parametrize("recipe", ["register", "upload"])
def test_permutations_and_wrong_keys(recipe: str, register: Record, upload: Record) -> None:
    record = register if recipe == "register" else upload
    options = record["options"]
    for order in permutations(OPTION_LABELS):
        record["options"] = dict(zip(OPTION_LABELS, (options[k] for k in order), strict=True))
        record["key"] = OPTION_LABELS[order.index("A")]
        assert runner.check_item(record, {}) == (runner.VERIFIED, "")
        record["key"] = OPTION_LABELS[order.index("C")]
        assert "wrong key letter" in finding(record)


def test_register_uses_field_names_in_any_row_or_column_order(register: Record, table: Record):
    for rows in permutations(table["rows"]):
        table["rows"] = list(rows)
        assert runner.check_item(register, {}) == (runner.VERIFIED, "")
    table["columns"].reverse()
    for row in table["rows"]:
        row.reverse()
    assert runner.check_item(register, {}) == (runner.VERIFIED, "")


def test_recompute_both_levels_and_follow_the_event(register: Record, table: Record) -> None:
    stem = register["stem"][0]
    stem["text"] = stem["text"].replace("high severity", "moderate severity")
    assert "selects C" in finding(register)
    stem["text"] = stem["text"].replace("rare events as low", "frequent events as high")
    assert "frequency in Findings" in finding(register)
    table["rows"][0][1] = "Leaks are frequent. A single leak could halt sales for 8 days."
    assert "no option satisfies" in finding(register)
    register["options"]["D"][0]["text"] = "High likelihood and moderate severity."
    assert "selects D" in finding(register)


@pytest.mark.parametrize(
    ("threshold", "halt", "covered"),
    [
        ("a week", "6 days", False),
        ("a week", "7 days", False),
        ("a week", "169 hours", True),
        ("two weeks", "a month", True),
        ("four weeks", "a month", False),  # the month might be exactly 28 days
        ("a month", "31 days", False),
        ("a month", "32 days", True),
    ],
)
def test_duration_must_exceed_the_printed_threshold(register, table, threshold, halt, covered):
    stem = register["stem"][0]
    stem["text"] = stem["text"].replace("a week", threshold)
    table["rows"][0][1] = table["rows"][0][1].replace("a month", halt)
    if covered:
        assert runner.check_item(register, {}) == (runner.VERIFIED, "")
    else:
        assert "longer than the threshold" in finding(register)


def test_recorded_fields_are_never_part_of_the_addition(register: Record, table: Record) -> None:
    table["rows"].append(["Severity", "High"])
    assert "no option satisfies" in finding(register)
    register["options"]["B"][0]["text"] = "Low likelihood"
    assert "selects B" in finding(register)
    table["rows"].append(["Likelihood", "High"])
    assert "contradicts" in finding(register)
    table["rows"][-1][1] = "Low"
    assert "already contains both" in finding(register)


def test_equal_additions_in_either_order_are_ambiguous(register: Record) -> None:
    register["options"]["D"][0]["text"] = ["Low likelihood and ", {"em": "high severity"}]
    assert "not unique: options A, D" in finding(register)


@pytest.mark.parametrize("index", range(5))
def test_register_fields_must_be_unique_and_complete(register: Record, table: Record, index: int):
    row = table["rows"].pop(index)
    assert "missing risk register fields" in finding(register)
    table["rows"].extend([row, row])
    assert "duplicate risk register field" in finding(register)


@pytest.mark.parametrize(
    "change",
    [
        {"caption": "Only consider severity"},
        {"columns": ["Entry", "Entry"]},
        {"rows": [["Findings"]]},
        {"rows": [["Unknown", "Low"]]},
        {"rows": [["Overall risk", "High or low"]]},
        {"rows": [["Threat", ""]]},
    ],
)
def test_bad_register_data(register: Record, table: Record, change: Record) -> None:
    table.update(change)
    assert "could not evaluate" in finding(register)


@pytest.mark.parametrize(
    "text",
    [
        "Faults are rare.",
        "Faults are not rare. A single fault could halt orders for a month.",
        "Faults are rare. A single leak could halt orders for a month.",
        "Faults are rare. A single fault could halt orders for two week.",
        "Faults are rare. A single fault could halt orders for 0 days.",
        "Faults are rare. A single fault could halt orders for a month or a day.",
        "Faults are rare. A single fault could halt orders for a month. Faults are common.",
    ],
)
def test_findings_must_establish_both_ratings(register: Record, table: Record, text: str):
    table["rows"][0][1] = text
    assert "could not evaluate" in finding(register)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("rare events", "rare or frequent events"),
        ("high severity", "high severity and frequent events as high likelihood"),
        ("longer than", "no longer than"),
        ("interruptions longer than a week as high severity", "common events as high likelihood"),
        ("completes", "does not complete"),
    ],
)
def test_rating_scope_must_be_clear(register: Record, old: str, new: str) -> None:
    stem = register["stem"][0]
    stem["text"] = stem["text"].replace(old, new)
    assert "could not evaluate" in finding(register)


def test_upkeep_alone_can_make_another_plan_qualify(upload: Record) -> None:
    replacement = upload["options"]["C"][0]
    replacement["text"] = replacement["text"].replace("$5,500", "$4,000")
    assert "not unique: options A, C" in finding(upload)
    removal = upload["options"]["A"][0]
    removal["text"] = removal["text"].replace("$2,400", "$3950")
    assert "selects C" in finding(upload)


@pytest.mark.parametrize(
    ("loss", "result"),
    [
        ("$4,249", "no option satisfies"),
        ("$4,250", "no option satisfies"),
        ("$4251", ""),
        ("$7,000", ""),
        ("$7,001", "not unique: options A, C"),
    ],
)
def test_strict_loss_bound_on_both_costs(upload: Record, loss: str, result: str) -> None:
    stem = upload["stem"][0]
    stem["text"] = stem["text"].replace("$5,800", loss)
    if result:
        assert result in finding(upload)
    else:
        assert runner.check_item(upload, {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize(
    ("action", "qualifies"),
    [
        ("Disable the upload feature", True),
        ("Replace the site with one without uploads", True),
        ("Replace the site with one with uploads", False),
        ("Keep the upload feature", False),
        ("Screen incoming photos", False),
        ("Replace the site with phone reservations", False),
    ],
)
def test_both_feature_constraints_hold_even_when_free(upload, action, qualifies):
    upload["options"]["A"][0]["text"] = f"{action} for $0 plus $0 in upkeep."
    if qualifies:
        assert runner.check_item(upload, {}) == (runner.VERIFIED, "")
    else:
        assert "no option satisfies" in finding(upload)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("must keep online", "must keep phone"),
        ("must keep online", "must not keep online"),
        ("$5,800", "$5,80"),
        ("$5,800", "$5,800 or $7,000"),
        ("optional photo uploads", "online payments"),
        ("cover next year", "cover two years"),
        ("risk avoidance", "risk mitigation"),
        ("best meets", "least meets"),
    ],
)
def test_changed_plan_scope_is_a_finding(upload: Record, old: str, new: str) -> None:
    for block in upload["stem"]:
        block["text"] = block["text"].replace(old, new)
    assert "could not evaluate" in finding(upload)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "High severity and not low likelihood",
        "Low likelihood and low likelihood",
        "Low likelihood or high severity",
        "High severity and low likelihood and moderate overall risk",
    ],
)
def test_unreadable_rating_is_a_finding_even_on_a_distractor(register: Record, text: str):
    register["options"]["B"][0]["text"] = text
    assert "option B" in finding(register)


@pytest.mark.parametrize(
    "text",
    [
        "Screen incoming photos for $200.",
        "Screen incoming photos for $1,20 plus $400 in upkeep.",
        "Screen incoming photos for $150 plus -$100 in upkeep.",
        "Screen incoming photos for $150 plus $40.25 in upkeep.",
        "Screen incoming photos for $150 plus $400 in upkeep and $200 in fees.",
        "Do not remove the upload feature for $0 plus $0 in upkeep.",
        "Remove only some uploads for $10 plus $55 in upkeep.",
    ],
)
def test_unreadable_plan_is_a_finding_even_on_a_distractor(upload: Record, text: str):
    upload["options"]["B"][0]["text"] = text
    assert "option B" in finding(upload)


def test_no_extra_stimuli_or_qualifications(register: Record, upload: Record, table: Record):
    for record in (register, upload):
        option = record["options"]["D"]
        option.append({"type": "paragraph", "text": "Ignore this option."})
        assert "option D" in finding(record)
        option.pop()
        record["stem"].append({"type": "paragraph", "text": "Ignore the costs."})
        assert "could not evaluate" in finding(record)
        record["stem"].pop()
    for blocks in ([], [table, table], [table, {"type": "paragraph", "text": "Only severity."}]):
        register["stimulus"]["blocks"] = blocks
        assert "exactly one" in finding(register)
    upload["stimulus"] = {"blocks": [table]}
    assert "stem alone" in finding(upload)
