"""Recompute the three Exam 5 access decisions from the printed records."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml


def record(number):
    return load_yaml(Path(f"exams/exam-5/items/q{number:02}.yaml"))


def breach_drill():
    """The earlier Q8 drill, kept to test the piggybacking and tailgating report form."""
    return load_yaml(Path("tests/fixtures/verify/breach-drill.yaml"))


def discarded_papers():
    """The round 2 Q8, kept to test the closed-zone form with its paper and code actions."""
    return load_yaml(Path("tests/fixtures/verify/discarded-papers.yaml"))


# Number 0 is the breach drill and -8 the discarded-papers fixture. Others are live records.
def load(number):
    return {0: breach_drill, -8: discarded_papers}.get(number, lambda: record(number))()


# The live Q8 and the discarded-papers fixture share the closed-zone stem and window.
CLOSED_ZONE = {
    8: ("person switches off panel breakers", "person smashes a ticket machine", "C"),
    -8: ("person searches discarded papers", "person watches a door code being entered", "C"),
}


def exhibit(item):
    return item["stimulus"]["blocks"][0]


def edit(block, old, new, field="text"):
    assert block[field].count(old) == 1
    block[field] = block[field].replace(old, new)


def fails(item, reason):
    status, message = runner.check_item(item, {})
    assert status == runner.FAILED and reason in message, message


@pytest.mark.parametrize("number,answer", [(8, "B"), (12, "A"), (16, "A"), (0, "B"), (-8, "B")])
def test_access_permutations_and_stale_keys(number, answer):
    item = load(number)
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


@pytest.mark.parametrize("stamp", ["19:07:04", "19:07:10", "19:07:16"])
def test_attack_needs_two_entries_on_one_approval_even_at_the_window_edges(stamp):
    item = breach_drill()
    ceiling = exhibit(item)["rows"][2]
    edit(ceiling, "19:07:14", stamp)
    edit(ceiling, "out=1", "out=2")
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    edit(ceiling, "approvals=1", "approvals=2")
    fails(item, "no option satisfies")
    edit(ceiling, "approvals=2", "approvals=1")
    edit(ceiling, "in=2", "in=1")
    fails(item, "no option satisfies")


def test_camera_report_binds_zone_window_and_approvals_to_one_opening():
    item = breach_drill()
    stem = item["stem"][0]
    edit(stem, "east zone", "west zone")
    fails(item, "selects A")
    edit(stem, "west zone", "east zone")
    shelf, _, ceiling = exhibit(item)["rows"]
    edit(shelf, "approvals=2", "approvals=1")
    fails(item, "not unique: options B, D")
    edit(ceiling, "approvals=1", "approvals=2")
    fails(item, "selects D")
    edit(stem, "six seconds", "3 seconds")
    fails(item, "no option satisfies")


@pytest.mark.parametrize(
    "old,new",
    [("Two seconds before", "Four seconds after"), ("19:07:10", "19:07:16")],
)
def test_moving_the_deception_to_the_ceiling_clip_changes_the_attack(old, new):
    item = breach_drill()
    edit(item["stem"][0], old, new)
    fails(item, "selects C")
    item["key"] = "C"
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize(
    "index,old,new", [(0, "19:07:04", "19:07:08"), (1, "19:07:08", "19:07:09")]
)
def test_assisted_opening_must_be_identifiable_even_outside_the_reported_zone(index, old, new):
    item = breach_drill()
    edit(exhibit(item)["rows"][index], old, new)
    fails(item, "exactly one opening")


def test_legacy_camera_report_still_classifies_approvals_without_an_attack_account():
    item = breach_drill()
    item["stem"][0]["text"] = (
        "A guard confirmed that two people entered the east zone together no more than five "
        "seconds before or after the 19:07:10 motion alert. Each entrant needs a separate "
        "badge approval. People can leave freely. Which clip corroborates the report, and "
        "what does it show about access?"
    )
    for label, camera in zip(OPTION_LABELS, ("wall", "ceiling", "ceiling", "shelf"), strict=True):
        claim = "an unauthorized entry" if label in "AB" else "enough approvals for both entrants"
        item["options"][label][0]["text"] = f"The {camera} clip shows {claim}."
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    edit(item["stem"][0], "five seconds", "six seconds")
    fails(item, "not unique: options B, D")
    edit(item["stem"][0], "six seconds", "five seconds")
    edit(exhibit(item)["rows"][2], "approvals=1", "approvals=2")
    fails(item, "selects C")


def test_firewall_must_cover_a_previously_unfiltered_backup():
    item = record(12)
    routes = exhibit(item)
    edit(routes, "after F1", "before F1", "alt")
    fails(item, "no option satisfies")
    edit(routes, "before F2", "after F2", "alt")
    fails(item, "selects D")
    edit(routes, "before F1", "after F1", "alt")
    fails(item, "not unique: options A, D")


def full_work_order():
    item = record(12)
    item["stem"][0]["text"] = (
        "Each junction uses its solid route unless that link fails. It then uses its dashed "
        "route. Which work order identifies traffic that bypasses both internet firewalls "
        "during a single link outage and places a new one on a solid line in its path?"
    )
    for label, blocks in item["options"].items():
        if label in "AC":
            origin, failed, link = "Parts counter", "cable", "fiber"
        else:
            origin, failed, link = "Packing station", "fiber", "cable"
        side = "after" if label in "AD" else "before"
        blocks[0]["text"] = (
            f"{origin} during a {failed} outage. Install on the {link} route just {side} the merge."
        )
    return item


@pytest.mark.parametrize("legacy", [False, True])
def test_firewall_order_needs_the_right_origin_outage_link_and_side_of_the_merge(legacy):
    item = full_work_order() if legacy else record(12)
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    options = item["options"]
    for old, new in [
        ("Parts counter", "Packing station"),
        ("cable outage", "fiber outage"),
        ("the fiber", "the cable"),
    ]:
        edit(options["A"][0], old, new)
        fails(item, "no option satisfies")
        edit(options["A"][0], new, old)
    edit(options["A"][0], "after", "before")
    edit(options["C"][0], "before", "after")
    fails(item, "selects C")


def test_work_order_format_must_match_the_stem_even_on_distractors():
    short, full = record(12), full_work_order()
    for item, other in [(short, full), (full, short)]:
        mixed = {**item["options"], "D": other["options"]["D"]}
        fails(dict(item, options=mixed), "option D")
        fails(dict(item, options=other["options"]), "option A")
    edit(full["options"]["D"][0], "cable route", "radio route")
    fails(full, "option D")


@pytest.mark.parametrize("patrol", ["B", "D"])
def test_guard_assignment_needs_continuous_cover_at_the_correct_window(patrol):
    item = record(16)
    assignment = item["options"][patrol][0]
    assert "parcel" in assignment["text"] and assignment["text"].startswith("Patrol")
    edit(item["options"]["A"][0], "parcel", "sorting")
    fails(item, "no option satisfies")
    assignment["text"] = "Stand guard at the parcel window."
    fails(item, f"selects {patrol}")


def test_guard_timing_must_establish_that_a_walk_can_miss_the_entire_check():
    item = record(16)
    stem = item["stem"][0]
    edit(stem, "10 seconds", "6 seconds")
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    edit(stem, "5 seconds", "6 seconds")
    fails(item, "minimum walk")
    edit(stem, "at least 6 seconds", "at least 4 seconds")
    fails(item, "minimum walk")


def test_legacy_guard_assignment_without_numeric_times_still_requires_a_fixed_post():
    item = record(16)
    item["stem"][0]["text"] = (
        "At Rivermint Dispatch, each badge scan opens the outer door for one person. "
        "When it shuts, a guard has seconds to spot any extra entrants and stop the inner "
        "door from unlocking. People arrive from either approach without warning. Which "
        "assignment lets one guard check each opening in time?"
    )
    edit(item["options"]["D"][0], "lobby and parcel", "lane and lobby")
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    edit(item["options"]["A"][0], "parcel", "sorting")
    fails(item, "no option satisfies")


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
        (0, "stem", "admits one person", "admits two people"),
        (0, "stem", "unnoticed", "with permission"),
        (0, "stem", "tricked", "failed to trick"),
        (0, "stem", "Two seconds", "One seconds"),
        (0, "caption", "synchronized", "unrelated"),
        (0, "row", "out=0", "out=-1"),
        (0, "row", "approvals=2", "approvals=2 or 3"),
        (0, "row", "shelf", "ceiling"),
        (0, "A", "wall", "unknown"),
        (0, "A", "wall", "ceiling"),
        (0, "C", "piggybacking", "card cloning"),
        (0, "C", "supports", "contradicts"),
        (0, "D", "supports the report and indicates", "shows"),
        (8, "stem", "closed to everyone", "open to staff"),
        (8, "stem", "genuine breach", "possible breach"),
        (8, "stem", "yard zone", "yard area"),
        (8, "caption", "synchronized", "unrelated"),
        (8, "row", "animal crosses", "animal crosses twice"),
        (8, "B", "power being cut", "tailgating"),
        (8, "B", "confirms a breach", "suggests a breach"),
        (8, "C", "equipment being destroyed", "card cloning"),
        (-8, "stem", "closed to everyone", "open to staff"),
        (-8, "B", "dumpster diving", "tailgating"),
        (12, "stem", "single link outage", "double outage"),
        (12, "stem", "solid line", "dashed line"),
        (12, "alt", "before F2", "before F1"),
        (12, "D", "cable merge", "radio merge"),
        (12, "D", "fiber outage", "radio outage"),
        (12, "D", "just after", "near"),
        (12, "D", "(fiber outage), ", ""),
        (12, "D", "after", "before"),
        (16, "stem", "without warning", "on a schedule"),
        (16, "stem", "at least", "at most"),
        (16, "caption", "opaque", "transparent"),
        (16, "alt", "locked outer door", "open arch"),
        (16, "B", "sorting", "parcel"),
        (16, "B", "sorting", "unknown"),
        (16, "B", "parcel and sorting", "parcel and lobby"),
    ],
)
def test_unrecognized_premises_and_malformed_distractors_fail_closed(number, field, old, new):
    item = load(number)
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


def test_worker_account_requires_an_extra_entrant_even_outside_reported_zone():
    item = breach_drill()
    edit(exhibit(item)["rows"][1], "approvals=1", "approvals=2")
    fails(item, "extra entrant")


def test_camera_report_cannot_imply_a_breach_at_a_fully_approved_opening():
    item = breach_drill()
    edit(
        item["stem"][0],
        "Every other extra entrant followed a badge",
        "At each other opening, a second person followed the badge",
    )
    fails(item, "expected one direction")


@pytest.mark.parametrize("number", [8, -8])
@pytest.mark.parametrize("stamp", ["19:07:04", "19:07:16"])
def test_closed_zone_breach_counts_a_person_at_the_window_edges(number, stamp):
    item = load(number)
    edit(exhibit(item)["rows"][2], "19:07:14", stamp)
    edit(exhibit(item)["rows"][0], "19:07:04", "19:07:15")
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    edit(item["stem"][0], "six seconds", "3 seconds")
    fails(item, "no option satisfies")


@pytest.mark.parametrize("number", [8, -8])
def test_closed_zone_needs_a_person_in_the_alerted_zone(number):
    item = load(number)
    key_action, _, _ = CLOSED_ZONE[number]
    _, lot, yard = exhibit(item)["rows"]
    edit(yard, key_action, "animal crosses")
    fails(item, "no option satisfies")
    edit(lot, "lot zone", "yard zone")
    fails(item, "selects A")
    edit(yard, "animal crosses", key_action)
    fails(item, "not unique: options A, B")


@pytest.mark.parametrize("number", [8, -8])
def test_closed_zone_attack_follows_the_recorded_action(number):
    item = load(number)
    key_action, lot_action, swapped = CLOSED_ZONE[number]
    edit(exhibit(item)["rows"][2], key_action, lot_action)
    fails(item, f"selects {swapped}")
    edit(exhibit(item)["rows"][0], "animal crosses", key_action)
    fails(item, "not unique: options C, D")


def test_breaker_tampering_cuts_power_and_never_destroys_equipment():
    item = record(8)
    assert item["key"] == "B"
    for label, finding in [("B", "power being cut"), ("C", "equipment being destroyed")]:
        assert finding in item["options"][label][0]["text"]
    # Neither our own labels nor another attack's name describes the live clip.
    for label in "ABCD":
        text = item["options"][label][0]["text"]
        assert "power disruption" not in text and "physical destruction" not in text
    edit(item["options"]["B"][0], "power being cut", "dumpster diving")
    fails(item, "no option satisfies")
    edit(item["options"]["B"][0], "dumpster diving", "power disruption")
    fails(item, "could not evaluate")


@pytest.mark.parametrize(
    "old,new,reason",
    [
        ("person switches off panel breakers", "person enters", "distinct camera, zone and action"),
        ("person switches off panel breakers", "person cuts the cables", "distinct camera, zone"),
        ("shed, yard", "lamp, yard", "distinct camera, zone and action"),
    ],
)
def test_closed_zone_rows_must_name_one_camera_and_a_known_action(old, new, reason):
    item = record(8)
    edit(exhibit(item)["rows"][2], old, new)
    fails(item, reason)


@pytest.mark.parametrize("number,lot", [(8, "booth"), (-8, "gate")])
def test_closed_zone_options_must_cover_every_clip(number, lot):
    item = load(number)
    edit(item["options"]["D"][0], "lamp clip", f"{lot} clip")
    fails(item, "missing options for camera clips")
