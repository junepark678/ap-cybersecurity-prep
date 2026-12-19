"""Recompute the three Exam 5 access decisions from the printed records."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml


def record(number):
    return load_yaml(Path(f"exams/exam-5/items/q{number:02}.yaml"))


def exhibit(item):
    return item["stimulus"]["blocks"][0]


def edit(block, old, new, field="text"):
    assert block[field].count(old) == 1
    block[field] = block[field].replace(old, new)


def fails(item, reason):
    status, message = runner.check_item(item, {})
    assert status == runner.FAILED and reason in message, message


@pytest.mark.parametrize("number,answer", [(8, "B"), (12, "D"), (16, "A")])
def test_access_permutations_and_stale_keys(number, answer):
    item = record(number)
    assert item["key"] == answer
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    original = item["options"]
    item.update(id="test-q99", number=99, explanation=[], option_evidence={})
    block = exhibit(item)
    if "rows" in block:
        block["rows"].reverse()
    else:
        block["alt"] = ". ".join(reversed(block["alt"].removesuffix(".").split(". "))) + "."
    for order in permutations(OPTION_LABELS):
        item["options"] = dict(zip(OPTION_LABELS, (original[k] for k in order), strict=True))
        selected = OPTION_LABELS[order.index(answer)]
        for key in OPTION_LABELS:
            item["key"] = key
            if key == selected:
                assert runner.check_item(item, {}) == (runner.VERIFIED, "")
            else:
                fails(item, f"selects {selected} (wrong key letter)")


@pytest.mark.parametrize("stamp", ["19:07:05", "19:07:10", "19:07:15"])
def test_camera_finding_depends_on_entry_approvals_at_both_ends_of_the_window(stamp):
    item = record(8)
    ceiling = exhibit(item)["rows"][2]
    edit(ceiling, "19:07:14", stamp)
    edit(ceiling, "out=1", "out=2")
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    edit(ceiling, "approvals=1", "approvals=2")
    fails(item, "selects C")
    edit(ceiling, "in=2", "in=1")
    fails(item, "no option satisfies")


def test_camera_report_binds_zone_and_clock_to_the_same_opening():
    item = record(8)
    stem = item["stem"][0]
    edit(stem, "east zone", "west zone")
    fails(item, "selects A")
    edit(stem, "west zone", "east zone")
    edit(stem, "five seconds", "six seconds")
    fails(item, "not unique: options B, D")
    edit(stem, "six seconds", "3 seconds")
    fails(item, "no option satisfies")
    edit(stem, "19:07:10", "19:07:04")
    fails(item, "selects D")


def test_firewall_must_cover_a_previously_unfiltered_backup():
    item = record(12)
    routes = exhibit(item)
    edit(routes, "after F1", "before F1", "alt")
    fails(item, "no option satisfies")
    edit(routes, "before F2", "after F2", "alt")
    fails(item, "selects A")
    edit(routes, "before F1", "after F1", "alt")
    fails(item, "not unique: options A, D")


def test_firewall_order_needs_the_right_origin_outage_link_and_side_of_the_merge():
    item = record(12)
    options = item["options"]
    for old, new in [
        ("Parts counter", "Packing station"),
        ("a cable outage", "a fiber outage"),
        ("fiber route", "cable route"),
    ]:
        edit(options["D"][0], old, new)
        fails(item, "no option satisfies")
        edit(options["D"][0], new, old)
    edit(options["D"][0], "after", "before")
    edit(options["B"][0], "before", "after")
    fails(item, "selects B")


def test_guard_assignment_needs_continuous_cover_at_the_correct_window():
    item = record(16)
    # Visiting the right window on patrol cannot cover an unannounced opening.
    edit(item["options"]["A"][0], "parcel", "sorting")
    fails(item, "no option satisfies")
    edit(item["options"]["C"][0], "lobby", "parcel")
    fails(item, "selects C")


def test_guard_view_changes_with_the_positions_of_both_doors():
    item = record(16)
    route = exhibit(item)
    edit(route, "lobby window, the locked outer door", "locked outer door, the lobby window", "alt")
    fails(item, "not unique: options A, C")
    edit(
        route, "parcel window, the locked inner door", "locked inner door, the parcel window", "alt"
    )
    fails(item, "selects C")


@pytest.mark.parametrize(
    "number,field,old,new",
    [
        (8, "stem", "separate", "shared"),
        (8, "caption", "synchronized", "unrelated"),
        (8, "row", "out=0", "out=-1"),
        (8, "row", "approvals=2", "approvals=2 or 3"),
        (8, "row", "shelf", "ceiling"),
        (8, "A", "wall", "unknown"),
        (8, "A", "wall", "ceiling"),
        (8, "C", "enough", "too few"),
        (12, "stem", "single link outage", "double outage"),
        (12, "stem", "solid line", "dashed line"),
        (12, "alt", "before F2", "before F1"),
        (12, "A", "cable route", "radio route"),
        (12, "A", "after", "before"),
        (16, "stem", "without warning", "on a schedule"),
        (16, "caption", "opaque", "transparent"),
        (16, "alt", "locked outer door", "open arch"),
        (16, "B", "sorting", "parcel"),
        (16, "B", "sorting", "unknown"),
        (16, "B", "parcel and sorting", "lobby and lane"),
    ],
)
def test_unrecognized_premises_and_malformed_distractors_fail_closed(number, field, old, new):
    item = record(number)
    block = exhibit(item)
    if field == "stem":
        edit(item["stem"][0], old, new)
    elif field == "row":
        edit(block["rows"][0], old, new)
    elif field in OPTION_LABELS:
        edit(item["options"][field][0], old, new)
    else:
        edit(block, old, new, field)
    fails(item, "could not evaluate")
