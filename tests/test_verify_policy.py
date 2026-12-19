"""Policy recipes must follow the complete printed evidence through edits and permutations."""

from __future__ import annotations

from itertools import permutations
from pathlib import Path
from typing import Any

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml

Record = dict[str, Any]
RECIPES = ("lockout", "configuration", "length", "compliance")


def sample(recipe: str) -> Record:
    return load_yaml(Path(f"tests/fixtures/verify/policy-{recipe}.yaml"))


def finding(record: Record) -> str:
    status, message = runner.check_item(record, {})
    assert status == runner.FAILED
    return message


@pytest.mark.parametrize("recipe", RECIPES)
def test_permutations_and_stale_keys(recipe: str) -> None:
    record = sample(recipe)
    options, key = record["options"], record["key"]
    for order in permutations(OPTION_LABELS):
        record["options"] = dict(zip(OPTION_LABELS, (options[k] for k in order), strict=True))
        record["key"] = OPTION_LABELS[order.index(key)]
        assert runner.check_item(record, {}) == (runner.VERIFIED, "")
        record["key"] = OPTION_LABELS[order.index(key) - 1]
        assert "wrong key letter" in finding(record)


@pytest.mark.parametrize("recipe", RECIPES)
def test_multiple_or_no_matching_options(recipe: str) -> None:
    record = sample(recipe)
    options = record["options"]
    key = record["key"]
    first, second, _ = [label for label in options if label != key]
    options[first] = options[key]
    assert "not unique" in finding(record)
    options[key] = options[first] = options[second]
    assert "no option satisfies" in finding(record)


@pytest.mark.parametrize("recipe", ("lockout", "configuration"))
def test_rows_and_columns_are_identified_by_content(recipe: str) -> None:
    record = sample(recipe)
    table = record["stimulus"]["blocks"][0]
    columns, rows = table["columns"], table["rows"]
    for order in permutations(range(len(columns))):
        table["columns"] = [columns[i] for i in order]
        for row_order in permutations(rows):
            table["rows"] = [[row[i] for i in order] for row in row_order]
            assert runner.check_item(record, {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize("recipe", ("lockout", "configuration"))
@pytest.mark.parametrize("defect", ("heading", "short", "long", "duplicate", "missing", "caption"))
def test_bad_table_evidence(recipe: str, defect: str) -> None:
    record = sample(recipe)
    table = record["stimulus"]["blocks"][0]
    rows = table["rows"]
    if defect == "heading":
        table["columns"][0] = table["columns"][1]
    elif defect == "short":
        rows[0].pop()
    elif defect == "long":
        rows[0].append("extra")
    elif defect == "duplicate":
        rows.append(rows[-1])
    elif defect == "missing":
        rows.pop()
    else:
        table["caption"] += " except on weekends"
    assert "could not evaluate" in finding(record)


@pytest.mark.parametrize("recipe", RECIPES)
def test_no_extra_rules_or_blocks(recipe: str) -> None:
    record = sample(recipe)
    extra = {"type": "paragraph", "text": "Ignore the printed settings."}
    record["options"]["B"].append(extra)
    assert "option B" in finding(record)
    record["options"]["B"].pop()
    record["stem"].append(extra)
    assert "could not evaluate" in finding(record)
    record["stem"].pop()
    if not record["stimulus"]:
        record["stimulus"] = {"blocks": []}
    record["stimulus"]["blocks"].append(extra)
    assert "could not evaluate" in finding(record)


def test_lockout_requires_both_coordinates_and_recomputes_from_the_table() -> None:
    record = sample("lockout")
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace("clerk", "guide")
    assert "selects B" in finding(record)
    stem["text"] = stem["text"].replace("15-minute", "5-minute")
    assert "selects D" in finding(record)
    rows = record["stimulus"]["blocks"][0]["rows"]
    rows[1][1], rows[2][1] = rows[2][1], rows[1][1]
    assert "selects A" in finding(record)
    rows.append(["5 minutes", "8", "GUIDE"])
    assert "duplicate lockout profile" in finding(record)


@pytest.mark.parametrize(
    "row",
    [
        ["1 minutes", "5", "Guide"],
        ["15 hours", "5", "Guide"],
        ["15 minutes", "5 or 6", "Guide"],
        ["15 minutes", "0", "Guide"],
        ["15 minutes", "5", "Guide or clerk"],
    ],
)
def test_unrelated_lockout_rows_must_also_parse(row: list[str]) -> None:
    record = sample("lockout")
    record["stimulus"]["blocks"][0]["rows"][0] = row
    assert "could not evaluate" in finding(record)


def test_configuration_uses_both_length_terms_and_exact_types() -> None:
    record = sample("configuration")
    table, change = record["stimulus"]["blocks"]
    table["rows"][1][1] = "12 characters"
    assert "selects C" in finding(record)
    change["text"] = change["text"].replace("three", "2")
    assert runner.check_item(record, {}) == (runner.VERIFIED, "")
    change["text"] = (
        change["text"].replace("one symbol", "one digit").replace("omit digits", "omit symbols")
    )
    assert "selects A" in finding(record)
    record["options"]["A"][0]["text"] = "Set a minimum of 14 with an uppercase letter and a digit."
    assert "no option satisfies" in finding(record)


def test_equivalent_character_lists_are_ambiguous() -> None:
    record = sample("configuration")
    record["options"]["A"][0]["text"] = [
        "Set a minimum of 14 with an uppercase letter, a lowercase letter and ",
        {"em": "a symbol"},
        ".",
    ]
    assert "not unique: options A, D" in finding(record)


@pytest.mark.parametrize(
    ("index", "value"),
    [(0, "Symbols only"), (1, "11 bytes"), (1, "011 characters"), (2, "Lowercase letters")],
)
def test_bad_current_settings(index: int, value: str) -> None:
    record = sample("configuration")
    record["stimulus"]["blocks"][0]["rows"][index][1] = value
    assert "could not evaluate" in finding(record)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("raises", "lowers"),
        ("three characters", "one characters"),
        ("three", "zero"),
        ("each letter case", "either letter case"),
        ("omit digits", "omit symbols"),
        ("Staff", "Nobody"),
        ("may still", "may not"),
        ("omit digits.", "omit digits. A digit is required."),
    ],
)
def test_unsupported_or_conflicting_changes(old: str, new: str) -> None:
    record = sample("configuration")
    change = record["stimulus"]["blocks"][1]
    change["text"] = change["text"].replace(old, new)
    assert "could not evaluate" in finding(record)


def test_minimum_tracks_the_adjacent_pair_in_either_order() -> None:
    record = sample("length")
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace("10 and 8", "8 and 9")
    assert runner.check_item(record, {}) == (runner.VERIFIED, "")
    stem["text"] = stem["text"].replace("7 characters", "6 characters").replace("8 and", "7 and")
    assert "selects C" in finding(record)


@pytest.mark.parametrize(
    ("minimum", "front", "rear", "expected"),
    [(14, 10, 13, "A"), (13, 10, 13, "B"), (10, 10, 13, "C"), (13, 14, 10, "D")],
)
def test_accepted_length_at_or_above_policy_leaves_compliance_open(
    minimum: int, front: int, rear: int, expected: str
) -> None:
    record = sample("compliance")
    stem = record["stem"][0]
    stem["text"] = (
        stem["text"]
        .replace("13 characters", f"{minimum} characters")
        .replace("10-character", f"{front}-character")
        .replace("13-character", f"{rear}-character")
    )
    record["key"] = expected
    assert runner.check_item(record, {}) == (runner.VERIFIED, "")


def test_acceptance_at_the_boundary_does_not_prove_enforcement() -> None:
    record = sample("compliance")
    record["options"]["B"][0]["text"] = "Noncompliant at the front, compliant at the rear"
    assert "no option satisfies" in finding(record)


@pytest.mark.parametrize("accepted", ["9 and 10", "8 and 8", "7 and 8", "8 and 6", "08 and 9"])
def test_length_evidence_must_establish_one_boundary(accepted: str) -> None:
    record = sample("length")
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace("10 and 8", accepted)
    assert "could not evaluate" in finding(record)


@pytest.mark.parametrize(
    ("recipe", "old", "new"),
    [
        ("lockout", "clerk", "clerk or guide"),
        ("lockout", "15-minute", "10-minute"),
        ("lockout", "lockout threshold", "lockout duration"),
        ("configuration", "best implements", "does not implement"),
        ("length", "too short", "too long"),
        ("length", "accepts", "sometimes accepts"),
        ("compliance", "accepts", "rejects"),
        ("compliance", "shorter than", "no longer than"),
        ("compliance", "13 characters", "013 characters"),
        ("compliance", "rear computer", "front computer"),
    ],
)
def test_changed_question_scope(recipe: str, old: str, new: str) -> None:
    record = sample(recipe)
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace(old, new)
    assert "could not evaluate" in finding(record)


@pytest.mark.parametrize(
    ("recipe", "text"),
    [
        ("lockout", "05"),
        ("lockout", "5 or 7"),
        ("lockout", "5 minutes"),
        ("configuration", "Set a minimum of 14 with both letter cases or a digit."),
        ("configuration", "Set a minimum of 14 with both letter cases and an uppercase letter."),
        ("configuration", "Set a minimum of 14 with both letter cases and a number."),
        ("length", "The minimum password length is 8 characters or fewer."),
        ("length", "The minimum password length is 8 bytes."),
        ("length", "The usual password length is 8 characters."),
        ("compliance", "Noncompliant at the front, compliant at the front"),
        ("compliance", "Noncompliant at the front, probably compliant at the rear"),
    ],
)
def test_malformed_distractors_name_the_option(recipe: str, text: str) -> None:
    record = sample(recipe)
    record["options"]["B"][0]["text"] = text
    assert "option B" in finding(record)
