"""Synthetic figure evidence, checked through the registered hooks and runner."""

from itertools import permutations
from pathlib import Path
from typing import Any

import pytest
from apcy.verify import registry, runner
from apcy.verify.items import OPTION_LABELS, parse_item
from apcy.yamlio import load_yaml

Record = dict[str, Any]
PLACEMENT, POWER, VIDEO = "camera-placement", "strip-outage", "live-replay"
EGRESS, MOTION, POST = "egress-outage", "motion-change", "vestibule-post"
RECIPES = (PLACEMENT, POWER, VIDEO, EGRESS, MOTION, POST)


def record(recipe: str) -> Record:
    return load_yaml(Path("tests/fixtures/verify", f"{recipe}.yaml"))


def figure(item: Record) -> Record:
    return item["stimulus"]["blocks"][0]


def replace(block: Record, field: str, old: str, new: str) -> None:
    assert old in block[field]
    block[field] = block[field].replace(old, new)


def fails(item: Record, reason: str) -> None:
    status, message = runner.check_item(item, {})
    assert status == runner.FAILED and reason in message, message


@pytest.mark.parametrize("recipe", RECIPES)
def test_choices_move_independently_of_key_and_metadata(recipe: str) -> None:
    item = record(recipe)
    options, answer = item["options"], item["key"]
    hook = registry.lookup(item["verification"]["hook"])
    item.update(id="unrelated-q99", number=99, explanation="No answer", option_evidence={})
    figure(item)["src"] = "figures/unrelated.svg"
    for order in permutations(OPTION_LABELS):
        item["options"] = dict(zip(OPTION_LABELS, (options[k] for k in order), strict=True))
        item["key"] = OPTION_LABELS[(order.index(answer) + 1) % 4]
        assert registry.normalize_result(hook(parse_item(item, {}))) == [k == answer for k in order]
        fails(item, "wrong key letter")
        item["key"] = OPTION_LABELS[order.index(answer)]
        assert runner.check_item(item, {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize("recipe", RECIPES)
def test_evidence_order_and_resolved_figure(recipe: str) -> None:
    item = record(recipe)
    block = figure(item)
    item["stimulus"] = {"ref": "shared"}
    sentences = block["alt"].removesuffix(".").split(". ")
    intro = [sentences.pop(0)] if recipe == PLACEMENT else []
    for order in permutations(sentences):
        block["alt"] = ". ".join([*intro, *order]) + "."
        assert runner.check_item(item, {"shared": {"blocks": [block]}}) == (runner.VERIFIED, "")


def test_motion_change_compares_rates_and_checks_which_door_was_lost() -> None:
    item = record(MOTION)
    block = figure(item)
    replace(block, "alt", "36 passes", "9 passes")
    fails(item, "selects D")
    replace(block, "alt", "the west door", "both doors")
    fails(item, "selects A")
    replace(block, "alt", "9 passes", "13 passes")
    fails(item, "selects B")
    replace(block, "alt", "proposed field covers both doors", "proposed field covers the east door")
    fails(item, "no option satisfies")
    replace(item["options"]["D"][0], "text", "decrease", "increase")
    replace(item["options"]["D"][0], "text", "east door", "west door")
    fails(item, "selects D")


def test_motion_field_follows_the_path_name_independently_of_the_rate() -> None:
    item = record(MOTION)
    block = figure(item)
    replace(block, "alt", "and the eastbound path", "and the northbound path")
    fails(item, "two paths")
    replace(block, "alt", "and the westbound path", "and the eastbound path")
    replace(block, "alt", "and the northbound path", "and the westbound path")
    fails(item, "selects D")


def test_closed_doors_bound_the_visible_posts() -> None:
    item = record(POST)
    block = figure(item)
    inside = "the north window, the locked inner door"
    outside = "the locked inner door, the north window"
    replace(block, "alt", inside, outside)
    fails(item, "no option satisfies")
    replace(
        block,
        "alt",
        "the west window, the locked outer door",
        "the locked outer door, the west window",
    )
    fails(item, "selects D")
    replace(block, "alt", outside, inside)
    fails(item, "not unique: options B, D")


def test_reach_boundary_and_ambiguity() -> None:
    item = record(PLACEMENT)
    stem = item["stem"][0]
    replace(stem, "text", "2.3 m", "2.0 m")
    fails(item, "not unique: options A, C")
    replace(stem, "text", "2.0 m", "2.1 m")
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")  # 3.6 - 1.5 is reachable
    replace(stem, "text", "2.1 m", "2.8 m")
    fails(item, "no option satisfies")  # both higher mounts miss a doorway


def test_exact_decimal_clearance_and_clear_floor() -> None:
    item = record(PLACEMENT)
    block = figure(item)
    replace(block, "alt", "3.6 m high and a 1.5 m", "3.7 m high and a 1.4 m")
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")  # 3.7 - 1.4 == 2.3
    replace(block, "alt", "1.4 m", "1.39 m")
    fails(item, "not unique: options A, C")
    replace(block, "alt", "2.8 m", "2.3 m")
    fails(item, "selects A")
    replace(block, "alt", "3.7 m", "3.6 m")
    fails(item, "no option satisfies")
    replace(block, "alt", "a 1.39 m platform is beneath it", "the floor is clear")
    fails(item, "selects A")


@pytest.mark.parametrize("side, selected", [("left", "D"), ("right", "B")])
def test_visibility_changes_the_answer(side: str, selected: str) -> None:
    item = record(PLACEMENT)
    block = figure(item)
    replace(block, "alt", "both dots are inside", "both dots are outside")
    fails(item, "no option satisfies")
    replace(block, "alt", f"the {side} dot is outside", "both are inside")
    fails(item, f"selects {selected}")


def test_only_loss_downstream_of_the_strip_counts() -> None:
    item = record(POWER)
    block = figure(item)
    replace(block, "alt", "the clock and the route display", "the ticket terminal and the radio")
    fails(item, "duplicate power connection")
    replace(
        block, "alt", "both the ticket terminal and the radio", "the route display and the clock"
    )
    fails(item, "selects C")
    item["key"] = "C"
    item["options"]["C"][0]["text"] = "Showing the time and displaying routes"
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize(
    "device, replacement, result",
    [
        ("radio", "clock", "selects A"),
        ("ticket terminal", "lamp", "selects B"),
        ("radio", "route display", "no option satisfies"),
    ],
)
def test_swapping_one_strip_device_recomputes_the_pair(
    device: str, replacement: str, result: str
) -> None:
    item = record(POWER)
    block = figure(item)
    replace(block, "alt", f"the {replacement}", "the placeholder")
    replace(block, "alt", f"the {device}", f"the {replacement}")
    replace(block, "alt", "the placeholder", f"the {device}")
    fails(item, result)


@pytest.mark.parametrize(
    "area, destination, selected",
    [
        ("ticket counter", "a live monitor", "A"),
        ("waiting area", "a recorder", "C"),
        ("ramp", "a recorder", "D"),
    ],
)
def test_replay_requires_both_feeds_from_the_same_camera(
    area: str, destination: str, selected: str
) -> None:
    item = record(VIDEO)
    block = figure(item)
    replace(
        block,
        "alt",
        f"{area} camera feeds {destination}",
        f"{area} camera feeds a live monitor and a recorder",
    )
    fails(item, "not unique")
    replace(block, "alt", "a recorder and a live monitor", destination)
    fails(item, f"selects {selected}")
    replace(block, "alt", "a live monitor and a recorder", "a live monitor")
    fails(item, "no option satisfies")


def test_retention_and_boarding_ramp_alias() -> None:
    item = record(VIDEO)
    replace(figure(item), "alt", "three days", "2 days")
    replace(figure(item), "alt", "ramp camera", "boarding ramp camera")
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")


def test_backup_merge_and_primary_link_both_determine_egress() -> None:
    item = record(EGRESS)
    block = figure(item)
    replace(block, "alt", "after F3", "before F3")
    fails(item, "no option satisfies")
    replace(block, "alt", "before F8", "after F8")
    fails(item, "selects D")
    replace(block, "alt", "before F3", "after F3")
    fails(item, "not unique: options C, D")
    replace(block, "alt", "after F8", "before F8")
    # Change the originating junctions while keeping both exits in place.
    replace(block, "alt", "reaches P", "reaches T")
    replace(block, "alt", "reaches R", "reaches P")
    replace(block, "alt", "reaches T", "reaches R")
    fails(item, "selects A")


@pytest.mark.parametrize("recipe", RECIPES)
def test_missing_or_extra_evidence_fails(recipe: str) -> None:
    item = record(recipe)
    block = figure(item)
    for blocks in ([], [block, block], [block, {"type": "paragraph", "text": "Except at night."}]):
        item["stimulus"]["blocks"] = blocks
        fails(item, "exactly one figure")
    item["stimulus"]["blocks"] = [block]
    original = block["alt"]
    for text in ("", original + " Disregard this diagram.", original.split(". ", 1)[1]):
        block["alt"] = text
        fails(item, "could not evaluate")
    del block["alt"]
    fails(item, "alternative description")
    block["alt"] = original
    block["caption"] += " Ignore the last connection."
    fails(item, "caption")


@pytest.mark.parametrize(
    "recipe, old, new",
    [
        (PLACEMENT, "both paint lab doors", "either paint lab door"),
        (PLACEMENT, "can reach", "cannot reach"),
        (PLACEMENT, "2.3 m", "2.3 feet"),
        (PLACEMENT, "2.3 m", "2.3 m or 2.4 m"),
        (PLACEMENT, "2.3 m", "0 m"),
        (PLACEMENT, "surface directly beneath the camera", "floor"),
        (POWER, "outlet strip", "radio"),
        (POWER, "sole", "backup"),
        (POWER, "unavailable", "available"),
        (VIDEO, "yesterday’s", "last week's"),
        (VIDEO, "throughout", "after"),
        (VIDEO, "could also", "could never"),
        (VIDEO, "replay", "ignore"),
        (EGRESS, "one outage", "two outages"),
        (EGRESS, "do not apply", "apply"),
        (EGRESS, "bypassing", "passing through"),
        (MOTION, "Each pass", "Each second pass"),
        (MOTION, "bypasses", "uses"),
        (POST, "closed", "open"),
        (POST, "opaque", "transparent"),
    ],
)
def test_rule_changes_are_findings(recipe: str, old: str, new: str) -> None:
    item = record(recipe)
    replace(item["stem"][0], "text", old, new)
    fails(item, "could not evaluate")


@pytest.mark.parametrize(
    "recipe, old, new",
    [
        (PLACEMENT, "south wall", "north wall"),
        (PLACEMENT, "the left dot is outside", "the right dot is inside"),
        (PLACEMENT, "both are inside", "one dot is hidden"),
        (PLACEMENT, "4.2 m", "4.2 ft"),
        (PLACEMENT, "4.2 m", "-4.2 m"),
        (PLACEMENT, "1.5 m", "3.6 m"),
        (PLACEMENT, "0.4 m", "zero m"),
        (PLACEMENT, "the floor is clear", "a stool is nearby"),
        (POWER, "south panel", "north panel"),
        (POWER, "the route display", "the clock"),
        (POWER, "the route display", "a shared outlet strip"),
        (POWER, "the lamp", "the fan"),
        (POWER, "the lamp", "the lamp and the clock"),
        (POWER, "the radio", "the outlet strip"),
        (POWER, "The strip supplies", "The panel supplies"),
        (VIDEO, "ticket counter camera", "boarding ramp camera"),
        (VIDEO, "a live monitor", "a recorder and a recorder"),
        (VIDEO, "a recorder", "a screen"),
        (VIDEO, "a recorder and", "a recorder or"),
        (VIDEO, "three days", "one day"),
        (VIDEO, "three days", "0 days"),
        (VIDEO, "three days", "three hours"),
        (VIDEO, "for three days.", "for three days. The recorder keeps video for 5 days."),
        (EGRESS, "reaches R", "reaches P"),
        (EGRESS, "after F3", "after F8"),
        (EGRESS, "after F3", "beside F3"),
        (EGRESS, "to the satellite link", "to the radio link"),
        (EGRESS, "radio route before F8", "satellite route before F3"),
        (EGRESS, "solid route from R", "solid route from P"),
        (EGRESS, "dashed route from P", "dashed route from T"),
        (EGRESS, "through an internal firewall", "without a firewall"),
        (VIDEO, "The recorder keeps video for three days.", ""),
        (MOTION, "36 passes", "12 passes"),
        (MOTION, "36 passes", "-1 passes"),
        (MOTION, "per hour", "per day"),
        (MOTION, "current field", "proposed field"),
        (MOTION, "both doors", "the east door"),
        (MOTION, "eastbound path carries", "westbound path carries"),
        (POST, "the north window", "the west window"),
        (POST, "the north window", "the freight window"),
        (POST, "locked inner door", "unlocked inner door"),
        (POST, "locked outer door", "locked inner door"),
        (POST, "the west window, ", ""),
        (
            POST,
            "locked outer door, the north window, the locked inner door",
            "locked inner door, the north window, the locked outer door",
        ),
    ],
)
def test_bad_description_fails(recipe: str, old: str, new: str) -> None:
    item = record(recipe)
    replace(figure(item), "alt", old, new)
    fails(item, "could not evaluate")


@pytest.mark.parametrize(
    "recipe, invalid",
    [
        (PLACEMENT, "On the west wall"),
        (PLACEMENT, "On the front beam or the rear beam"),
        (PLACEMENT, "On the REAR beam"),
        (POWER, "Showing the time"),
        (POWER, "Issuing tickets and issuing tickets"),
        (POWER, "Reading emails and showing the time"),
        (POWER, "Sending radio calls and lighting the office"),
        (VIDEO, "At the ramp and pier"),
        (VIDEO, "In the parking lot"),
        (VIDEO, "IN THE WAITING AREA"),
        (EGRESS, "Loading dock during a satellite outage"),
        (EGRESS, "Ticket booth during a fiber outage"),
        (MOTION, "Routine alerts increase, and entries through the east door can go undetected."),
        (MOTION, "Routine alerts decrease, and entries through a door can go undetected."),
        (POST, "At the freight window"),
        (POST, "At the south window"),
    ],
)
def test_unknown_or_duplicate_distractors_name_the_option(recipe: str, invalid: str) -> None:
    item = record(recipe)
    item["options"]["A"][0]["text"] = invalid
    fails(item, "option A")


@pytest.mark.parametrize("recipe", RECIPES)
def test_invisible_extra_blocks_cannot_supply_or_hide_conditions(recipe: str) -> None:
    item = record(recipe)
    item["stem"].append(figure(item))
    fails(item, "could not evaluate")
    item["stem"].pop()
    item["options"]["A"].append(figure(item))
    fails(item, "option A")
