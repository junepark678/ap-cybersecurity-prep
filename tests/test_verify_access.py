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


def scans() -> Record:
    return record(
        "logs.badge-travel",
        "Travel between the sites takes 20 minutes. Clay Works issued one card with this "
        "number. Which attack would explain both successful scans?",
        "Clay Works badge log. The readers share a clock and require a physical card.",
        [
            "08:24:10 hall reader: site=kiln-2 badge=418 granted",
            "08:24:13 mill reader: site=loft badge=418 granted",
        ],
        [
            "Someone used a duplicate card at the kiln-2 site.",
            "A visitor persuaded a worker to hold the loft door open.",
            "A stranger followed a worker through the kiln-2 door.",
            "Someone stole the card and carried it between sites.",
        ],
        "A",
    )


def visits() -> Record:
    return record(
        "logs.visitor-escort",
        "A visitor may enter the tree nursery only with a staff escort. The camera covers "
        "the entire room and its one doorway. What does the footage establish about the "
        "activity around the alert?",
        "Fern Hill security log with camera observations",
        [
            "09:59:57 hub entry: tree nursery staff badge accepted",
            "09:59:59 hub camera: staff member leaves nursery",
            "10:00:01 hub sensor: tree nursery motion alert",
            "10:00:03 hub camera: visitor enters empty nursery alone",
        ],
        [
            "The staff member left and the visitor remained outside the nursery.",
            "The visitor came in with an escort who then left the room.",
            "The visitor had permission because a staff badge was accepted.",
            "The visitor entered without permission after the staff member left.",
        ],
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


@pytest.mark.parametrize("build", [doors, clips, scans, visits])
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


@pytest.mark.parametrize("build", [doors, clips, scans, visits])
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


@pytest.mark.parametrize(
    "stamp, feasible",
    [
        ("08:24:10", False),  # simultaneous, at different sites
        ("08:44:09", False),
        ("08:44:10", True),
        ("08:44:13", True),
        ("08:04:10", True),  # the first printed row is later
        ("08:04:11", False),
    ],
)
def test_feasible_travel_adds_theft_without_excluding_a_copy(stamp: str, feasible: bool) -> None:
    item = scans()
    replace(item["stimulus"]["blocks"][0]["rows"][1], "08:24:13", stamp)
    assert flags(item) == [True, False, False, feasible]
    if feasible:
        fails(item, "not unique: options A, D")


def test_either_site_can_have_the_copy_and_the_threshold_is_printed() -> None:
    item = scans()
    replace(item["options"]["A"][0], "kiln-2", "loft")
    replace(item["stem"][0], "20 minutes", "4 seconds")
    assert flags(item) == [True, False, False, False]
    replace(item["stem"][0], "4 seconds", "3 seconds")
    fails(item, "not unique: options A, D")
    item["options"]["A"][0]["text"] = "A stranger followed a worker through the loft door."
    fails(item, "selects D")
    replace(item["stem"][0], "3 seconds", "1 hour")
    fails(item, "no option satisfies")
    replace(item["stimulus"]["blocks"][0]["rows"][0], "08:24:10", "07:24:13")
    assert flags(item) == [False, False, False, True]


def test_outside_observation_changes_the_result_in_any_row_order() -> None:
    item = visits()
    log = item["stimulus"]["blocks"][0]
    replace(log["rows"][3], "enters empty nursery alone", "remains outside the nursery")
    fails(item, "selects A")
    for rows in permutations(log["rows"]):
        log["rows"] = list(rows)
        assert flags(item) == [True, False, False, False]


def test_camera_must_show_an_escort_before_the_staff_departure() -> None:
    item = visits()
    rows = item["stimulus"]["blocks"][0]["rows"]
    replace(
        rows[3], "enters empty nursery alone", "enters tree nursery with the staff member as escort"
    )
    fails(item, "no option satisfies")
    replace(rows[1], "09:59:59", "10:00:04")
    assert flags(item) == [False, True, False, False]
    replace(rows[1], "10:00:04", "10:00:03")
    fails(item, "which event came first")


def test_an_unescorted_entry_does_not_prove_departure_was_earlier() -> None:
    item = visits()
    rows = item["stimulus"]["blocks"][0]["rows"]
    replace(rows[1], "09:59:59", "10:00:04")
    fails(item, "no option satisfies")
    replace(item["options"]["D"][0], "after", "before")
    assert flags(item) == [False, False, False, True]
    replace(rows[1], "10:00:04", "10:00:03")
    fails(item, "which event came first")


def test_room_names_are_bound_to_the_policy_and_the_whole_log() -> None:
    item = visits()
    log = item["stimulus"]["blocks"][0]
    for block in [*item["stem"], *log["rows"], item["options"]["A"][0]]:
        block["text"] = block["text"].replace("tree nursery", "vault").replace("nursery", "vault")
    assert flags(item) == [False, False, False, True]
    replace(log["rows"][3], "enters empty vault alone", "remains outside the vault")
    assert flags(item) == [True, False, False, False]


@pytest.mark.parametrize(
    "build, old, new",
    [
        (scans, "20 minutes", "0 minutes"),
        (scans, "20 minutes", "1 minutes"),
        (scans, "20 minutes", "20 minutes or 3 seconds"),
        (scans, "Clay Works", "Maple Works"),
        (scans, "one card", "two cards"),
        (scans, "would explain", "would not explain"),
        (visits, "only with", "with or without"),
        (visits, "only with", "without"),
        (visits, "one doorway", "two doorways"),
        (visits, "entire room", "entry area"),
        (visits, "establish", "fail to establish"),
    ],
)
def test_attack_and_visitor_premises_are_required(build, old: str, new: str) -> None:
    item = build()
    replace(item["stem"][0], old, new)
    fails(item, "could not evaluate")


@pytest.mark.parametrize(
    "old, new",
    [
        ("share a clock", "use separate clocks"),
        ("require a physical card", "accept a number without a card"),
        ("Clay Works", "Fern Hill"),
    ],
)
def test_badge_caption_is_part_of_the_evidence(old: str, new: str) -> None:
    item = scans()
    log = item["stimulus"]["blocks"][0]
    log["caption"] = log["caption"].replace(old, new)
    fails(item, "could not evaluate")
    log.pop("caption")
    fails(item, "caption")


@pytest.mark.parametrize(
    "build, index, old, new",
    [
        (scans, 0, "418", "419"),
        (scans, 0, "418", "0418"),
        (scans, 1, "loft", "KILN-2"),
        (scans, 1, "granted", "denied"),
        (scans, 0, "reader:", "entry:"),
        (scans, 0, "granted", "granted denied"),
        (scans, 1, "Mar 28", "Mar 29"),
        (scans, 0, "08:24:10", "08:60:10"),
        (visits, 0, "accepted", "denied"),
        (visits, 0, "tree", "plant"),
        (visits, 1, "camera:", "sensor:"),
        (visits, 1, "leaves", "enters"),
        (visits, 1, "nursery", "lobby"),
        (visits, 2, "motion alert", "motion alert cleared"),
        (visits, 2, "hub", "other"),
        (visits, 2, "Mar 28", "Mar 27"),
        (visits, 3, "camera:", "entry:"),
        (visits, 3, "visitor", "staff member"),
        (visits, 3, "alone", "with a friend"),
        (visits, 3, "alone", "alone and leaves with an escort"),
        (visits, 3, "10:00:03", "10:00:61"),
    ],
)
def test_all_evidence_must_match_the_scenario(build, index: int, old: str, new: str) -> None:
    item = build()
    replace(item["stimulus"]["blocks"][0]["rows"][index], old, new)
    fails(item, "could not evaluate")


@pytest.mark.parametrize("build", [scans, visits])
def test_missing_repeated_and_conflicting_events_fail(build) -> None:
    item = build()
    rows = item["stimulus"]["blocks"][0]["rows"]
    original = rows.copy()
    for index, row in enumerate(original):
        rows[:] = original[:index] + original[index + 1 :]
        fails(item, "could not evaluate")
        rows[:] = [*original, dict(row, n=99)]
        fails(item, "could not evaluate")
    extra = original[-1]["text"].replace(
        "enters empty nursery alone", "remains outside the nursery"
    )
    rows[:] = [*original, {"n": 99, "text": extra.replace("loft", "shed")}]
    fails(item, "could not evaluate")


@pytest.mark.parametrize(
    "build, bad",
    [
        (scans, "Someone used a duplicate card at the south site."),
        (scans, "Someone did not use a duplicate card at the loft site."),
        (scans, "A stranger followed a worker through the loft door and scanned a card."),
        (visits, "The staff member left and the visitor remained outside the lobby."),
        (visits, "The visitor entered with permission after the staff member left."),
        (visits, "The visitor came in with an escort who stayed in the room."),
    ],
)
def test_unreadable_claims_name_the_option_even_on_distractors(build, bad: str) -> None:
    item = build()
    item["options"]["B"][0]["text"] = bad
    fails(item, "option B")


@pytest.mark.parametrize("build", [scans, visits])
def test_no_tiebreak_or_hidden_extra_claims(build) -> None:
    item = build()
    item["options"]["B"] = item["options"][item["key"]]
    fails(item, "not unique")
    item["options"]["B"] = [*item["options"]["B"], {"type": "paragraph", "text": "Or not."}]
    fails(item, "option B")
