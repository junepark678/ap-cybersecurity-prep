"""Synthetic coverage, resource, budget and disclosure checks through the hook runner."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml

LICENCES = "licence-cost"
RESERVES = "detector-reserves"
PAIRS = "detector-pairs"
QUOTES = "console-budget"
COVERAGE = "console-coverage"
ORDERS = "unsent-orders"
RECIPES = (LICENCES, RESERVES, PAIRS, QUOTES, COVERAGE, ORDERS)


def record(recipe):
    return load_yaml(Path("tests/fixtures/verify", f"{recipe}.yaml"))


def change(item, field, old, new):
    blocks = item["stem"] if field == "stem" else item["options"][field]
    text = blocks[0]["text"]
    assert text.count(old) == 1
    blocks[0]["text"] = text.replace(old, new)


def fails(item, reason):
    status, message = runner.check_item(item, {})
    assert status == runner.FAILED
    assert reason in message


def selects(item, key):
    if key != item["key"]:
        fails(item, f"selects {key} (wrong key letter)")
    assert runner.check_item(dict(item, key=key), {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize("recipe", RECIPES)
def test_all_permutations_and_stale_keys(recipe):
    item = record(recipe)
    options = item["options"]
    for order in permutations(OPTION_LABELS):
        item["options"] = dict(zip(OPTION_LABELS, (options[k] for k in order), strict=True))
        correct = order.index(item["key"])
        selects(item, OPTION_LABELS[correct])
        fails(dict(item, key=OPTION_LABELS[correct - 1]), "wrong key letter")


@pytest.mark.parametrize("recipe", RECIPES)
def test_reject_extra_evidence_and_unreadable_distractors(recipe):
    item = record(recipe)
    extra = {"type": "paragraph", "text": "Ignore the last number."}
    fails(dict(item, stem=[*item["stem"], extra]), "one paragraph")
    stimulus = item["stimulus"] or {"blocks": []}
    fails(dict(item, stimulus={"blocks": [*stimulus["blocks"], extra]}), "could not evaluate")
    for label, blocks in item["options"].items():
        for bad in ([*blocks, extra], [dict(blocks[0], text=blocks[0]["text"] + " Or twice.")]):
            options = dict(item["options"], **{label: bad})
            fails(dict(item, options=options), f"option {label}")


@pytest.mark.parametrize(
    "recipe, old, new",
    [
        (LICENCES, "$8", "$-8"),
        (LICENCES, "$69", "$6,9"),
        (LICENCES, "10-device", "0-device"),
        (LICENCES, "lowest", "highest"),
        (RESERVES, "37%", "101%"),
        (RESERVES, "14%", "51%"),
        (RESERVES, "250 MB", "751 MB"),
        (RESERVES, "500 MB", "500 GB"),
        (RESERVES, "both reserves", "memory only"),
        (PAIRS, "31%", "101%"),
        (PAIRS, "500 MB", "500 GB"),
        (PAIRS, "one at a time", "together"),
        (QUOTES, "$1,000", "$1,00"),
        (QUOTES, "once", "per computer"),
        (QUOTES, "one console", "separate consoles"),
        (COVERAGE, "desks", "servers"),
        (COVERAGE, "most computers", "fewest computers"),
        (COVERAGE, "one plan per group", "two plans per group"),
        (COVERAGE, "local alerts", "no alerts"),
        (COVERAGE, "$111", "$11.10"),
        (ORDERS, "four computers", "three computers"),
        (ORDERS, "one transfer", "two transfers"),
        (ORDERS, "equal value", "unequal value"),
        (ORDERS, "do not overlap", "may overlap"),
    ],
)
def test_reject_invalid_quantities_or_changed_scope(recipe, old, new):
    item = record(recipe)
    change(item, "stem", old, new)
    fails(item, "could not evaluate")


def test_licence_prices_and_equal_costs():
    item = record(LICENCES)
    change(item, "stem", "$69", "$72")
    fails(item, "not unique: options A, C")
    change(item, "stem", "$72", "$73")
    selects(item, "A")
    change(item, "stem", "$8", "$9")
    selects(item, "C")
    change(item, "C", "10 devices", "11 devices")
    fails(item, "no option satisfies")


def test_pack_must_cover_every_tablet_and_computer():
    item = record(LICENCES)
    change(item, "stem", "10-device", "9-device")
    change(item, "C", "10 devices", "9 devices")
    selects(item, "C")
    change(item, "stem", "3 desk", "4 desk")
    fails(item, "no option satisfies")
    change(item, "A", "9 devices", "10 devices")
    selects(item, "A")
    change(item, "stem", "14 guides", "10 guides")
    change(item, "D", "14 guides", "10 guides")
    fails(item, "not unique: options A, D")


def test_extra_licences_can_tie_at_a_zero_rate():
    item = record(LICENCES)
    change(item, "stem", "$8", "$0")
    fails(item, "not unique: options A, D")


def test_detector_needs_both_reserves_and_accurate_remaining_resources():
    item = record(RESERVES)
    selects(item, "B")  # Both reserves met exactly, even though only memory is cited.
    change(item, "stem", "36%", "37%")
    fails(item, "no option satisfies")
    change(item, "stem", "14%", "13%")
    fails(item, "not unique: options B, C, D")
    change(item, "stem", "250 MB", "251 MB")
    selects(item, "D")
    change(item, "D", "13%", "14%")
    fails(item, "no option satisfies")
    change(item, "D", "14% and 320", "13% and 321")
    fails(item, "no option satisfies")


def test_neither_requires_a_memory_threshold_that_excludes_both():
    item = record(RESERVES)
    change(item, "stem", "250 MB", "350 MB")
    fails(item, "no option satisfies")  # Both consume over 250 MB, but 400 MB is usable.
    change(item, "A", "250 MB", "400 MB")
    selects(item, "A")
    change(item, "stem", "430 MB", "400 MB")
    fails(item, "no option satisfies")


@pytest.mark.parametrize(
    "old, new, key",
    [
        ("45%", "46%", "C"),
        ("700 MB", "701 MB", "D"),
        ("15%", "14%", "C"),
        ("200 MB", "199 MB", "D"),
        ("30%", "31%", None),
        ("501 MB", "500 MB", "D"),
        ("31%", "30%", "C"),
        ("500 MB", "501 MB", None),
    ],
)
def test_paired_assessment_uses_each_quantity_at_the_boundary(old, new, key):
    # Signature meets CPU exactly and misses memory by one. Anomaly is the reverse.
    item = record(PAIRS)
    change(item, "stem", old, new)
    if key:
        selects(item, key)
    else:
        fails(item, "no option satisfies")


def test_paired_assessment_requires_both_claims_and_a_unique_match():
    item = record(PAIRS)
    change(item, "stem", "501 MB", "500 MB")
    change(item, "stem", "31%", "30%")
    selects(item, "B")
    change(item, "C", "one reserve (processor)", "both reserves")
    fails(item, "not unique: options B, C")
    item = record(PAIRS)
    change(item, "A", "(memory)", "(processor)")
    fails(item, "no option satisfies")


@pytest.mark.parametrize(
    "old, new",
    [
        ("Signature matching", "Anomaly analysis"),
        ("one reserve (processor)", "one reserve (disk)"),
        (". Signature matching meets one reserve (processor)", ""),
        ("both reserves", "one reserve"),
    ],
)
def test_paired_assessment_rejects_incomplete_or_invalid_distractors(old, new):
    item = record(PAIRS)
    change(item, "C", old, new)
    fails(item, "option C")


@pytest.mark.parametrize("target, source", [(PAIRS, RESERVES), (RESERVES, PAIRS)])
def test_detector_question_determines_which_claims_are_required(target, source):
    item = record(target)
    item["options"]["B"] = record(source)["options"]["B"]
    fails(item, "option B")


@pytest.mark.parametrize("recipe", [QUOTES, COVERAGE])
def test_quotes_follow_labels_and_fields_in_any_order(recipe):
    item = record(recipe)
    table = item["stimulus"]["blocks"][0]
    for rows in permutations(table["rows"]):
        table["rows"] = rows
        selects(item, "D")
    columns, rows = table["columns"], table["rows"]
    for order in permutations(range(4)):
        table["columns"] = [columns[i] for i in order]
        table["rows"] = [[row[i] for i in order] for row in rows]
        selects(item, "D")


def test_console_location_fixed_fee_and_inclusive_limit():
    item = record(QUOTES)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[0][3] = "Central console"
    selects(item, "C")
    rows[0][3] = "Individual devices"
    rows[2][1] = "$30"
    selects(item, "B")  # Exactly at the annual limit.
    change(item, "stem", "$1,000", "$999")
    fails(item, "no option satisfies")
    rows[3][2] = "$0"
    fails(item, "no option satisfies")  # The printed $190 is now off by one.
    change(item, "A", "$190", "$189")
    selects(item, "A")


def test_incorrect_claim_cannot_hide_a_tie_or_promote_a_costlier_offer():
    item = record(QUOTES)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[3][2] = "$150"  # W ties P while still claiming the wrong amount.
    fails(item, "not unique")
    rows[3][2] = "$149"
    fails(item, "no option satisfies")
    change(item, "A", "$190", "$41")
    selects(item, "A")


def test_malformed_quotes_and_missing_offers():
    item = record(QUOTES)
    table = item["stimulus"]["blocks"][0]
    for row in (
        ["P", "$10", "$0", "Individual devices"],
        ["F", "10", "$0", "Individual devices"],
        ["F", "$10", "$-1", "Individual devices"],
        ["F", "$10", "$0", "Other"],
        ["F", "$10", "$0"],
    ):
        table["rows"][0] = row
        fails(item, "could not evaluate")
    for field, value in (
        ("caption", "Monthly quotes"),
        ("columns", ["Offer", "Per device", "Per device", "Alert location"]),
        ("rows", table["rows"][1:]),
    ):
        bad = record(QUOTES)
        bad["stimulus"]["blocks"][0][field] = value
        fails(bad, "could not evaluate")
    for name, label in (("P", "D"), ("X", "A")):
        bad = record(QUOTES)
        change(bad, "A", "Offer W", f"Offer {name}")
        fails(bad, f"option {label}: unknown or repeated offer")


def test_console_coverage_includes_local_costs_and_budget_endpoints():
    item = record(COVERAGE)
    # $99 for desks plus local coverage, $107 with offices, $111 with booths,
    # $119 to centralize all three. Offices add more computers than booths.
    for budget, expected in [
        (98, None),
        (99, "B"),
        (106, "B"),
        (107, "D"),
        (111, "D"),
        (118, "D"),
        (119, None),
    ]:
        changed = record(COVERAGE)
        change(changed, "stem", "$111", f"${budget}")
        if expected:
            selects(changed, expected)
        else:
            fails(changed, "no option satisfies")
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[2][3] = "$10"
    selects(item, "A")  # The $111 assignment is now the largest that fits.
    rows[2][2] = "$7"
    selects(item, "B")  # Local office monitoring pushed A over budget too.


def test_console_coverage_rechecks_required_group_and_hidden_ties():
    item = record(COVERAGE)
    change(item, "stem", "desks need", "booths need")
    selects(item, "A")
    change(item, "stem", "$111", "$110")
    selects(item, "C")
    item = record(COVERAGE)
    change(item, "stem", "$111", "$110")
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[2][1] = "3"  # Equal coverage, different costs. Neither wins on savings.
    fails(item, "not unique")
    change(item, "A", "desks and booths", "offices alone")
    fails(item, "not unique")


@pytest.mark.parametrize(
    "row",
    [
        ["Desks", "3", "$10", "$14"],
        ["Booths", "0", "$10", "$14"],
        ["Booths", "2.5", "$10", "$14"],
        ["Booths", "3", "$10", "$-14"],
        ["Booths", "3", "$10"],
    ],
)
def test_console_coverage_checks_the_entire_table(row):
    item = record(COVERAGE)
    item["stimulus"]["blocks"][0]["rows"][0] = row
    fails(item, "could not evaluate")


def test_console_coverage_rejects_changed_units_and_unknown_or_duplicate_choices():
    item = record(COVERAGE)
    item["stimulus"]["blocks"][0]["caption"] = "Price per group"
    fails(item, "caption")
    for replacement in ("desks and offices", "desks and servers", "desks and desks"):
        item = record(COVERAGE)
        change(item, "D", "offices and desks", replacement)
        if replacement == "desks and offices":
            selects(item, "D")
        else:
            fails(item, "option D")
    item = record(COVERAGE)
    change(item, "D", "offices and desks", "booths and desks")
    fails(item, "option D")


def test_transfer_priority_can_change_on_either_count():
    item = record(ORDERS)
    change(item, "D", "51 of", "50 of")
    fails(item, "not unique: options A, D")
    change(item, "D", "50 of", "49 of")
    selects(item, "D")
    change(item, "C", "45 orders", "84 orders")
    selects(item, "C")
    change(item, "B", "180 of", "0 of")
    selects(item, "B")


@pytest.mark.parametrize("counts", ["46 of 45", "-2 of 45", "0 of 0", "02 of 45", "2 of 4.5"])
def test_impossible_or_malformed_transfer_even_on_a_distractor(counts):
    item = record(ORDERS)
    change(item, "C", "2 of 45", counts)
    fails(item, "option C")


def test_each_computer_must_be_distinct():
    item = record(ORDERS)
    change(item, "C", "front-hall", "billing")
    fails(item, "option C: repeated computer")
