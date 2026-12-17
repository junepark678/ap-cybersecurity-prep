"""Synthetic printed access logs, exercised through the production registry and runner."""

from itertools import permutations
from typing import Any

import pytest
from apcy.verify import registry, runner
from apcy.verify.items import parse_item

Record = dict[str, Any]


def record(
    hook: str, stem: str, caption: str, rows: list[str], options: list[str], key: str
) -> Record:
    log = {
        "type": "log",
        "caption": caption,
        "rows": [{"n": n, "text": f"Mar 28 {row}"} for n, row in enumerate(rows, 1)],
    }
    return {
        "id": "test-q01",
        "number": 1,
        "verification": {"kind": "computed", "hook": hook},
        "stimulus": {"blocks": [log]},
        "stem": [{"type": "paragraph", "text": stem}],
        "options": {
            letter: [{"type": "paragraph", "text": option}]
            for letter, option in zip("ABCD", options, strict=True)
        },
        "key": key,
    }


def doors() -> Record:
    return record(
        "logs.door-duration",
        "The amber door of the kiln room normally stays open for 9 to 14 seconds. "
        "The blue door normally stays open for 2 to 6 seconds. Which finding warrants "
        "investigation for a possible second person entering on one scan?",
        "Clay Works records one opening per badge scan. Times in seconds show how long "
        "the door stayed open.",
        [
            "07:12:08 reader door: blue badge=17 open=2s",
            "07:13:30 reader door: amber badge=17 open=14s",
            "07:18:20 reader door: amber badge=93 open=8s",
            "07:19:42 reader door: blue badge=93 open=7s",
        ],
        [
            "The blue door event for badge 93",
            "The amber door event for badge 17",
            "The blue door event for badge 17",
            "The amber door event for badge 93",
        ],
        "A",
    )


def clips() -> Record:
    return record(
        "logs.camera-clip",
        "Security confirmed an unauthorized entry into the north zone of the pottery room. "
        "To document the motion alert at 14:00:02, staff need footage of that entry within "
        "four seconds before or after the alert. Which camera clip meets the rule?",
        "Clay Works camera log. Times are synchronized with the motion detectors.",
        [
            "13:59:57 hub-2 camera: reed, north zone, person enters",
            "14:00:01 hub-2 camera: arch, south zone, person enters",
            "14:00:02 hub-2 camera: loft, north zone, person leaves",
            "14:00:06 hub-2 camera: bench, north zone, person enters",
        ],
        [f"The clip from the {name} camera" for name in ("loft", "reed", "arch", "bench")],
        "D",
    )


def flags(item: Record) -> list[bool]:
    hook = registry.lookup(item["verification"]["hook"])
    return registry.normalize_result(hook(parse_item(item, {})))


def fails(item: Record, reason: str) -> None:
    status, message = runner.check_item(item, {})
    assert status == runner.FAILED and reason in message, message


def replace(block: Record, old: str, new: str) -> None:
    assert old in block["text"]
    block["text"] = block["text"].replace(old, new)


@pytest.mark.parametrize("build", [doors, clips])
def test_rows_and_choices_can_move_independently_of_the_key(build) -> None:
    item = build()
    original, key = item["options"], item["key"]
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    item["stimulus"]["blocks"][0]["rows"].reverse()
    for order in permutations("ABCD"):
        item["options"] = dict(zip("ABCD", (original[letter] for letter in order), strict=True))
        assert flags(item) == [letter == key for letter in order]
        item["key"] = "ABCD"[order.index(key)]
        assert runner.check_item(item, {}) == (runner.VERIFIED, "")
        item["key"] = "ABCD"[(order.index(key) + 1) % 4]
        fails(item, "wrong key letter")


def test_only_openings_above_their_own_upper_bound_count() -> None:
    item = doors()
    # A exceeds its range by one. B is at the maximum, C at the minimum, D below it.
    assert flags(item) == [True, False, False, False]
    replace(item["stem"][0], "9 to 14", "9 to 13")
    fails(item, "not unique: options A, B")
    replace(item["stem"][0], "2 to 6", "2 to 7")
    fails(item, "selects B")
    replace(item["stimulus"]["blocks"][0]["rows"][1], "14s", "13s")
    fails(item, "no option satisfies")


@pytest.mark.parametrize("stamp", ["13:59:58", "14:00:02", "14:00:06"])
def test_camera_includes_both_ends_and_the_alert_itself(stamp: str) -> None:
    item = clips()
    replace(item["stimulus"]["blocks"][0]["rows"][3], "14:00:06", stamp)
    assert flags(item) == [False, False, False, True]
    replace(item["stimulus"]["blocks"][0]["rows"][3], stamp, "14:00:07")
    fails(item, "no option satisfies")


def test_camera_reads_the_printed_radius_alert_direction_and_zone() -> None:
    item = clips()
    stem = item["stem"][0]
    replace(stem, "four", "five")
    fails(item, "not unique: options B, D")
    replace(stem, "five", "3")
    fails(item, "no option satisfies")
    replace(stem, "14:00:02", "13:59:59")
    fails(item, "selects B")
    replace(stem, "north", "south")
    fails(item, "selects C")
    replace(stem, "south", "north")
    replace(stem, "entry into", "exit from")
    replace(stem, "that entry", "that exit")
    fails(item, "selects A")


@pytest.mark.parametrize(
    "build, old, new",
    [
        (doors, "9 to 14", "15 to 14"),
        (doors, "2 to 6 seconds", "2 to 6 minutes"),
        (doors, "blue door", "amber door"),
        (doors, "blue door", "yellow door"),
        (doors, "Which", "The red door normally stays open for 1 to 5 seconds. Which"),
        (doors, "kiln room", "kiln room never"),
        (doors, "warrants", "does not warrant"),
        (clips, "entry into", "exit from"),
        (clips, "that entry", "that exit"),
        (clips, "north zone", "north zone or the south zone"),
        (clips, "pottery room", "pottery room after midnight"),
        (clips, "14:00:02", "25:00:02"),
        (clips, "14:00:02", "14:00:02 or 14:00:05"),
        (clips, "14:00:02", "23:59:59"),
        (clips, "four seconds", "-4 seconds"),
        (clips, "four seconds", "a few seconds"),
        (clips, "before or after", "after"),
        (clips, "meets", "does not meet"),
    ],
)
def test_unsupported_or_contradictory_stems_fail(build, old: str, new: str) -> None:
    item = build()
    replace(item["stem"][0], old, new)
    fails(item, "could not evaluate")


@pytest.mark.parametrize(
    "build, old, new",
    [
        (doors, "badge=17", "badge=93"),
        (doors, "badge=17", "badge=13"),
        (doors, "blue", "unlisted"),
        (doors, "open=2s", "open=2s open=9s"),
        (doors, "open=2s", "open=2ms"),
        (doors, "open=2s", "open=-2s"),
        (doors, "door:", "camera:"),
        (clips, "reed", "LOFT"),
        (clips, "reed", "extra"),
        (clips, "Mar 28", "Mar 29"),
        (clips, "Mar 28", "Feb 30"),
        (clips, "13:59:57", "13:60:00"),
        (clips, "north zone", "north and south zones"),
        (clips, "enters", "waits"),
        (clips, "enters", "enters and leaves"),
        (clips, "camera:", "door:"),
    ],
)
def test_bad_evidence_fails_even_on_a_distractor(build, old: str, new: str) -> None:
    item = build()
    replace(item["stimulus"]["blocks"][0]["rows"][0], old, new)
    fails(item, "could not evaluate")


@pytest.mark.parametrize(
    "build, bad, reason",
    [
        (doors, "The amber door event for badge 93", "option D repeats"),
        (doors, "The amber door event for badge 29", "option B refers to unknown"),
        (doors, "The red door event for badge 17", "option B refers to unknown"),
        (doors, "The amber door event for badge 17 or 93", "option B: expected"),
        (clips, "The clip from the ARCH camera", "option C repeats"),
        (clips, "The clip from the upper camera", "option B refers to unknown"),
        (clips, "The clip from the reed camera and the loft camera", "option B: expected"),
    ],
)
def test_bad_references_name_the_option(build, bad: str, reason: str) -> None:
    item = build()
    item["options"]["B"][0]["text"] = bad
    fails(item, reason)


@pytest.mark.parametrize("build", [doors, clips])
def test_ambiguous_log_structure_is_a_finding(build) -> None:
    item = build()
    log = item["stimulus"]["blocks"][0]
    log["rows"][1]["n"] = 1
    fails(item, "unique row numbers")
    log["rows"][1]["n"] = 2
    log["caption"] += " Ignore the first row."
    fails(item, "caption")
    item["stimulus"]["blocks"].append(log)
    fails(item, "exactly one log")


@pytest.mark.parametrize(
    "build, extra",
    [
        (doors, "Mar 28 07:35:12 reader door: blue badge=23 open=3s"),
        (clips, "Mar 28 14:00:12 hub-2 camera: hall, south zone, person leaves"),
    ],
)
def test_an_unreferenced_event_is_a_finding(build, extra: str) -> None:
    item = build()
    item["stimulus"]["blocks"][0]["rows"].append({"n": 5, "text": extra})
    fails(item, "missing options")
