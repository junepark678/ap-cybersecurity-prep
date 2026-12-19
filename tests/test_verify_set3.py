"""Synthetic shared exhibits. No production item or key is needed by these tests."""

from itertools import permutations

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS

TRANSITION = "permissions.group-transition"
EDIT = "permissions.edit-path"
COVERAGE = "capacity.transfer-coverage"
ROUTE = "logs.visitor-route"
PROFILE = "policy.wireless-profile"
LOOKALIKE = "policy.network-lookalike"
COMPARE = "policy.profile-comparison"
DISCLOSURE = "policy.disclosed-code"
TRIAL = "policy.login-trial"
REFERENCE = "policy.reference-type"


def paragraph(text):
    return {"type": "paragraph", "text": text}


def excerpt(title, text):
    return {"type": "excerpt", "title": title, "body": [paragraph(text)]}


def bulletin():
    return [
        excerpt("Call review", "Separate interview."),
        excerpt(
            "Policy trial",
            "In a separate test at 08:52, a teacher opened session 81 and an outsider with "
            "the password opened session 43. At 08:56 the service added phone approval to the "
            "password requirement for new logins. At 08:59 it issued a two-minute code for "
            "the outsider's tablet login. The teacher shared it. At 09:00 the service closed "
            "session 43 and accepted an edit from session 81.",
        ),
        excerpt(
            "Rehearsal account",
            "An outsider knew a teacher's password and tried to sign in as the teacher to "
            "the band directory and the practice journal. Each service sent a separate "
            "sign-in code. The teacher shared the current journal code with the outsider.",
        ),
    ]


def memo():
    return [
        excerpt(
            "Order policy",
            "Page references must be whole numbers from 1 through 150. The importer requires "
            "one to three digits with no other characters. The form accepts three characters "
            "if the first and last are digits. Both paths send accepted references unchanged "
            "to the index.",
        ),
        *(excerpt(title, "Independent observation.") for title in ("Desk", "Bylines", "Alert")),
    ]


def staff():
    return [
        paragraph(
            "Sample Studio uses standard Linux file permissions. The listing shows the owners of "
            "three files and the current permissions of the compiled animation player. "
            "Its owner needs to run it."
        ),
        {
            "type": "code",
            "variant": "terminal",
            "text": (
                "Owner  File\nzoe  reels.bin\nkai  first.txt\nkai  last.csv\n\n"
                "-rwxrw---- 1 zoe animators 555 Feb 28 12:00 reels.bin"
            ),
        },
        paragraph(
            "Studio policy allows only zoe to edit the player. The members of animators are "
            "val and kai. Only kai and lee were signed in during the unauthorized edit."
        ),
    ]


def access_log():
    events = [
        "door: east, one badge scan, two people",
        "camera: blue coat entered from east",
        "door: west, one badge scan, two people",
        "camera: grey coat entered from west",
        "camera: blue coat seen in paint shop",
        "camera: grey coat seen in gallery",
        "camera: grey coat seen in paint shop",
        "camera: blue coat seen in gallery",
        "camera: grey coat left through east exit",
        "camera: blue coat left through west exit",
        "interview: west badge holder was unaware of second entrant",
        "interview: east badge holder believed a false delivery claim and held door for visitor",
    ]
    return [
        paragraph(
            "Sample Hall matched its door records with camera footage. Two visitors entered "
            "without permission. One wore a grey coat and the other a blue coat. Neither changed "
            "coats. Company policy allows one person through the door per badge scan."
        ),
        {
            "type": "log",
            "rows": [
                {"n": n, "text": f"Jan 31 21:05:{n:02} hall-5 {event}"}
                for n, event in enumerate(events, 1)
            ],
        },
    ]


def wireless():
    return [
        paragraph(
            "Sample School uses the network name “Orchestra 57” for staff. Technicians confirmed "
            "that radio 17 in the survey is the staff access point. The proposed replacement "
            "profiles have not been put into service."
        ),
        {
            "type": "table",
            "caption": "Broadcasts observed at 13:17",
            "columns": ["Radio", "Network name"],
            "rows": [
                ["8", "Park 57"],
                ["17", "Orchestra 57"],
                ["2", "Bus 75"],
                ["9", "Orchestra 75"],
            ],
        },
        {
            "type": "table",
            "caption": "Replacement profiles",
            "columns": ["Profile", "Broadcast beacons", "Protection"],
            "rows": [
                ["20", "Yes", "WPA3"],
                ["17", "No", "Original WPA"],
                ["14", "Yes", "WEP"],
                ["12", "No", "WPA3"],
            ],
        },
        {
            "type": "table",
            "caption": "Network scanner report",
            "columns": ["Finding", "Scanner severity", "Exposure test", "Recommended action"],
            "rows": [["Open directory", "Low", "Reveals models", "Restrict access"]],
        },
    ]


CASES = {
    DISCLOSURE: (
        bulletin,
        "In the rehearsal account incident, what did sharing the code enable the outsider to do?",
        [
            "Complete the sign-in to the practice journal as the teacher",
            "Complete the sign-in to the band directory as the teacher",
            "Complete both sign-ins as the teacher with the shared code",
            "Reset the teacher's password for the practice journal",
        ],
        "A",
    ),
    TRIAL: (
        bulletin,
        "At 09:00 the outsider submitted the password and shared code on the tablet. Which "
        "assessment of the outsider's access best fits the policy trial?",
        [
            "The tablet login succeeded and the outsider's earlier session remained usable.",
            "The tablet login failed and the outsider's earlier session was closed.",
            "The tablet login failed and the outsider's earlier session remained usable.",
            "The tablet login succeeded and the outsider's earlier session was closed.",
        ],
        "D",
    ),
    REFERENCE: (
        memo,
        "Under the order policy, which submission lets an attacker pass the check and send "
        "a value of the wrong type to the index?",
        [
            "Submit 681 through the form.",
            "Submit 6A1 through the form.",
            "Submit 6A1 through the importer.",
            "Submit A61 through the form.",
        ],
        "B",
    ),
    COMPARE: (
        wireless,
        "A technician must choose between profiles 12 and 20. The goal is to make the network "
        "harder to discover. Which entry best records the choice and compares how the profiles "
        "protect intercepted frames?",
        [
            "Install profile 12. Both profiles give intercepted frames equal protection.",
            "Install profile 20. It gives intercepted frames stronger protection.",
            "Install profile 12. It gives intercepted frames stronger protection.",
            "Install profile 20. Both profiles give intercepted frames equal protection.",
        ],
        "A",
    ),
    TRANSITION: (
        staff,
        "The administrator proposes chmod 740 reels.bin. Which entry correctly records the file "
        "group’s permissions before and after this change?",
        ["rw- to r--", "r-- to r--", "rw- to r-x", "r-- to rw-"],
        "A",
    ),
    EDIT: (
        staff,
        "Under the permissions shown in the listing, which account and access class could explain "
        "the unauthorized edit during the recorded sign-ins?",
        [
            "lee using the rights of other users",
            "kai using the rights of the owner",
            "val using the rights of the file group",
            "kai using the rights of the file group",
        ],
        "D",
    ),
    COVERAGE: (
        staff,
        "The studio has $60 to detect transfers of the three listed files, even when the "
        "originals stay unchanged. Each $35 data loss prevention (DLP) subscription covers one "
        "owner’s files. Which plan covers the most files within budget?",
        [
            "Buy a separate DLP subscription for each listed file.",
            "Buy DLP for kai and spend $25 on a decoy for zoe.",
            "Buy DLP for zoe and spend $5 on digest checks for kai.",
            "Buy separate DLP subscriptions for zoe and kai.",
        ],
        "B",
    ),
    ROUTE: (
        access_log,
        "Which route follows the visitor in the grey coat from entry to exit?",
        [
            "West door, gallery, paint shop, east exit",
            "East door, paint shop, gallery, west exit",
            "West door, paint shop, gallery, east exit",
            "West door, gallery, paint shop, west exit",
        ],
        "A",
    ),
    PROFILE: (
        wireless,
        "Which replacement profile best meets both goals of making the network harder to "
        "discover and giving intercepted traffic the strongest protection listed?",
        [
            "Profile 14 with beacons enabled",
            "Profile 20 with beacons enabled",
            "Profile 12 with beacons disabled",
            "Profile 17 with beacons disabled",
        ],
        "C",
    ),
    LOOKALIKE: (
        wireless,
        "Which broadcast in the survey warrants investigation as a possible evil twin of the "
        "staff network?",
        [f"The broadcast from radio {number}" for number in (2, 8, 17, 9)],
        "D",
    ),
}


def sample(hook):
    blocks, stem, choices, key = CASES[hook]
    record = {
        "id": "unrelated-q09",
        "number": 9,
        "stimulus": {"ref": "shared"},
        "stem": [paragraph(stem)],
        "options": {k: [paragraph(v)] for k, v in zip(OPTION_LABELS, choices, strict=True)},
        "key": key,
        "verification": {"kind": "computed", "hook": hook},
        "option_evidence": {"A": "unused"},
    }
    return record, blocks()


def check(record, blocks):
    return runner.check_item(record, {"shared": {"blocks": blocks}})


def selects(record, blocks, key):
    status, message = check(record, blocks)
    assert status == runner.FAILED and f"selects {key}" in message, message
    assert check(record | {"key": key}, blocks) == (runner.VERIFIED, "")


def invalid(record, blocks):
    status, message = check(record, blocks)
    assert status == runner.FAILED
    assert any(e in message for e in ("ValueError:", "LogError:", "ChmodError:")), message


@pytest.mark.parametrize("hook", CASES)
def test_all_orders_and_stale_keys(hook):
    record, blocks = sample(hook)
    for order in permutations(OPTION_LABELS):
        options = {k: record["options"][v] for k, v in zip(OPTION_LABELS, order, strict=True)}
        key = OPTION_LABELS[order.index(record["key"])]
        moved = record | {"options": options, "key": key}
        assert check(moved, blocks) == (runner.VERIFIED, "")
        for wrong in set(OPTION_LABELS) - {key}:
            assert "wrong key letter" in check(moved | {"key": wrong}, blocks)[1]


@pytest.mark.parametrize("hook", CASES)
def test_exact_scope_and_distinct_readable_distractors(hook):
    record, blocks = sample(hook)
    invalid(record, blocks[:-1])
    invalid(record, [*blocks, paragraph("Ignore the first row.")])
    extra = paragraph(record["stem"][0]["text"] + " Except on Mondays.")
    invalid(record | {"stem": [extra]}, blocks)
    distractor, other, _ = [k for k in OPTION_LABELS if k != record["key"]]
    options = record["options"]
    text = options[distractor][0]["text"]
    bad_text = [paragraph(text + "?")]
    for bad in (options[other], options[record["key"]], bad_text, options[other] * 2):
        options[distractor] = bad
        invalid(record, blocks)


def change(block, old, new):
    assert old in block["text"]
    block["text"] = block["text"].replace(old, new)


def test_combined_sign_in_claim_must_name_both_services():
    record, blocks = sample(DISCLOSURE)
    options = record["options"]
    options["C"] = [
        paragraph("Complete sign-ins to the band directory and the practice journal as the teacher")
    ]
    assert check(record, blocks) == (runner.VERIFIED, "")
    options["A"], options["C"] = options["C"], options["A"]
    selects(record, blocks, "C")
    for other in ("band directory", "unknown service"):
        options["A"] = [
            paragraph(f"Complete sign-ins to the band directory and the {other} as the teacher")
        ]
        invalid(record, blocks)


def test_shared_code_identifies_one_request_and_only_one_service():
    record, blocks = sample(DISCLOSURE)
    change(blocks[2]["body"][0], "current journal", "current directory")
    selects(record, blocks, "B")
    change(blocks[2]["body"][0], "current directory", "current library")
    invalid(record, blocks)


def test_trial_distinguishes_code_lifetime_and_owner_of_surviving_session():
    record, blocks = sample(TRIAL)
    trial = blocks[1]["body"][0]
    change(
        trial,
        "closed session 43 and accepted an edit from session 81",
        "closed session 81 and accepted an edit from session 43",
    )
    selects(record, blocks, "A")
    change(trial, "08:59", "08:57")
    selects(record, blocks, "C")
    change(
        trial,
        "a teacher opened session 81 and an outsider with the password opened session 43",
        "a teacher opened session 43 and an outsider with the password opened session 81",
    )
    selects(record, blocks, "B")


def test_policy_paths_can_swap_and_range_does_not_decide_the_type():
    record, blocks = sample(REFERENCE)
    policy = blocks[0]["body"][0]
    change(policy, "through 150", "through 700")
    assert check(record, blocks) == (runner.VERIFIED, "")
    change(policy, "The importer requires one", "The form requires one")
    invalid(record, blocks)
    change(policy, "The form accepts three", "The importer accepts three")
    selects(record, blocks, "C")
    change(record["options"]["C"][0], "6A1", "61A")
    assert "no option satisfies" in check(record, blocks)[1]


def test_two_references_of_the_wrong_type_cannot_both_pass():
    record, blocks = sample(REFERENCE)
    change(record["options"]["D"][0], "A61", "7Z8")
    assert "not unique" in check(record, blocks)[1]


@pytest.mark.parametrize(
    "recipe,index,old,new",
    [
        (DISCLOSURE, 2, "band directory", "band journal"),
        (DISCLOSURE, 2, "separate sign-in", "separate reset"),
        (TRIAL, 1, "closed session 43", "closed session 81"),
        (TRIAL, 1, "from session 81", "from session 77"),
        (TRIAL, 1, "08:59", "08:58"),
        (TRIAL, 1, "08:56", "08:59"),
        (TRIAL, 1, "08:52", "25:00"),
        (TRIAL, 1, "09:00", "09:03"),
        (TRIAL, 1, "two-minute", "ten-minute"),
        (REFERENCE, 0, "first and last", "first and second"),
        (REFERENCE, 0, "unchanged", "after conversion"),
    ],
)
def test_changed_or_inconsistent_excerpts(recipe, index, old, new):
    record, blocks = sample(recipe)
    change(blocks[index]["body"][0], old, new)
    invalid(record, blocks)
    record, blocks = sample(recipe)
    blocks[index]["body"].append(paragraph("A different rule now applies."))
    invalid(record, blocks)
    record, blocks = sample(recipe)
    blocks[(index + 1) % len(blocks)] = blocks[index]
    invalid(record, blocks)


def test_compare_both_axes_without_changing_the_other_two_profiles():
    record, blocks = sample(COMPARE)
    rows = blocks[2]["rows"]
    for order in permutations(rows):
        blocks[2]["rows"] = list(order)
        assert check(record, blocks) == (runner.VERIFIED, "")
    rows[0][2] = "WEP"
    selects(record, blocks, "C")
    rows[0][2] = "WPA3"
    rows[0][1] = "No"
    invalid(record, blocks)
    rows[3][1] = "Yes"
    selects(record, blocks, "D")
    rows[3][2] = "Original WPA"
    selects(record, blocks, "B")
    rows[0][2] = "WEP"
    invalid(record, blocks)


def test_transition_needs_both_original_triplet_and_numeric_command():
    record, blocks = sample(TRANSITION)
    change(blocks[1], "rwxrw----", "rwxr-----")
    selects(record, blocks, "B")
    change(record["stem"][0], "740", "760")
    selects(record, blocks, "D")
    change(record["stem"][0], "760", "770")
    assert "no option satisfies" in check(record, blocks)[1]


def test_membership_sign_ins_write_class_and_authorization():
    record, blocks = sample(EDIT)
    change(blocks[2], "Only kai", "Only val")
    selects(record, blocks, "C")
    change(blocks[1], "rwxrw----", "rwxr---w-")
    selects(record, blocks, "A")
    change(blocks[2], "only zoe", "only lee")
    invalid(record, blocks)

    record, blocks = sample(EDIT)
    change(blocks[2], "val and kai", "lee and kai")
    invalid(record, blocks)  # Both signed-in users have group write.
    change(blocks[2], "lee and kai", "val and kai")
    change(blocks[2], "only zoe", "only lee")
    change(blocks[1], "zoe ", "kai ")
    selects(record, blocks, "B")  # Owner takes precedence over membership.


def test_budget_boundaries_owner_counts_and_add_on_prices():
    record, blocks = sample(COVERAGE)
    change(blocks[1], "kai  last.csv", "zoe  last.csv")
    selects(record, blocks, "C")
    change(record["stem"][0], "$60", "$70")
    selects(record, blocks, "D")
    change(record["stem"][0], "$70", "$105")
    invalid(record, blocks)  # Per-owner and per-file plans both cover three files.

    record, blocks = sample(COVERAGE)
    change(record["options"]["B"][0], "$25", "$26")
    selects(record, blocks, "C")
    change(record["stem"][0], "$35", "$61")
    invalid(record, blocks)


@pytest.mark.parametrize(
    "hook,source,old,new",
    [
        (TRANSITION, "stem", "740", "740 extra.txt"),
        (TRANSITION, "stem", "740", "640"),
        (TRANSITION, "stem", "740", "780"),
        (TRANSITION, "stem", "reels.bin", "last.csv"),
        (TRANSITION, "C", "r-x", "rx-"),
        (TRANSITION, 1, "rwxrw----", "rwxrw----+"),
        (TRANSITION, 1, "rwxrw----", "rw-rw----"),
        (TRANSITION, 1, "rwxrw----", "rwxrr----"),
        (EDIT, 1, "Feb 28", "Feb 30"),
        (EDIT, 1, "zoe animators", "kai animators"),
        (EDIT, 1, "zoe animators", "zoe helpers"),
        (EDIT, 1, "rw----", "rw-rw-"),
        (EDIT, 2, "Only kai and lee", "Only kai and kai"),
        (EDIT, 2, "Only kai and lee", "Only kai and root"),
        (EDIT, 2, "val and kai", "kai and kai"),
        (EDIT, "B", "kai", "kail"),
        (COVERAGE, 1, "last.csv", "first.txt"),
        (COVERAGE, "stem", "$60", "$60.50"),
        (COVERAGE, "C", "for kai", "for val"),
        (COVERAGE, "D", "zoe and kai", "kai and kai"),
        (
            COVERAGE,
            "A",
            "a separate DLP subscription for each listed file",
            "separate DLP subscriptions for kai and zoe",
        ),
        (ROUTE, "stem", "grey", "green"),
        (ROUTE, 0, "blue", "grey"),
        (ROUTE, "C", "West door", "North door"),
        (ROUTE, "D", "paint shop", "gallery"),
        (PROFILE, "B", "enabled", "disabled"),
        (PROFILE, "A", "14", "15"),
        (LOOKALIKE, 0, "radio 17", "radio 8"),
        (LOOKALIKE, "A", "radio 2", "radio 23"),
        (COMPARE, "stem", "12 and 20", "12 and 12"),
        (COMPARE, "stem", "12 and 20", "12 and 11"),
        (COMPARE, "C", "12", "14"),
        (DISCLOSURE, "D", "practice journal", "sports journal"),
        (REFERENCE, "D", "A61", "6-1"),
    ],
)
def test_bad_reference_value_or_constraint(hook, source, old, new):
    record, blocks = sample(hook)
    if isinstance(source, int):
        change(blocks[source], old, new)
    elif source == "stem":
        change(record["stem"][0], old, new)
    else:
        change(record["options"][source][0], old, new)
    invalid(record, blocks)


def test_target_coat_room_order_and_exit_are_independent():
    record, blocks = sample(ROUTE)
    change(record["stem"][0], "grey", "blue")
    selects(record, blocks, "B")

    record, blocks = sample(ROUTE)
    rows = blocks[1]["rows"]
    change(rows[5], "gallery", "paint shop")
    change(rows[6], "paint shop", "gallery")
    selects(record, blocks, "C")

    record, blocks = sample(ROUTE)
    change(blocks[1]["rows"][8], "east exit", "west exit")
    selects(record, blocks, "D")


@pytest.mark.parametrize(
    "row,old,new",
    [
        (0, "Jan 31", "Feb 31"),
        (1, "21:05:02", "21:05:03"),
        (1, "21:05:02", "21:05:04"),
        (2, "hall-5", "hall-6"),
        (2, "west", "east"),
        (3, "entered from west", "entered from east"),
        (4, "blue", "grey"),
        (5, "grey", "red"),
        (6, "paint shop", "gallery"),
        (7, "gallery", "kitchen"),
        (8, "camera:", "camera[13]:"),
        (9, "west exit", "south exit"),
        (10, "west", "east"),
        (11, "interview", "camera"),
    ],
)
def test_unusable_timeline(row, old, new):
    record, blocks = sample(ROUTE)
    change(blocks[1]["rows"][row], old, new)
    invalid(record, blocks)


def test_missing_or_duplicate_sightings():
    record, blocks = sample(ROUTE)
    rows = blocks[1]["rows"]
    rows[1]["n"] = 1
    invalid(record, blocks)
    rows.pop(1)
    for n, row in enumerate(rows, 1):
        row["n"] = n
    invalid(record, blocks)


@pytest.mark.parametrize("hook,table", [(PROFILE, 2), (LOOKALIKE, 1)])
def test_each_proposal_or_observation_tracks_its_number(hook, table):
    record, blocks = sample(hook)
    rows = blocks[table]["rows"]
    for order in permutations(rows):
        blocks[table]["rows"] = list(order)
        assert check(record, blocks) == (runner.VERIFIED, "")
    other = rows[1 if hook == PROFILE else 0]
    other[0], rows[3][0] = rows[3][0], other[0]
    selects(record, blocks, "D" if hook == PROFILE else "B")


def test_changes_to_protection_and_broadcasts_move_the_choice():
    record, blocks = sample(PROFILE)
    rows = blocks[2]["rows"]
    rows[1][2], rows[3][2] = rows[3][2], rows[1][2]
    selects(record, blocks, "D")
    rows[1][1], rows[0][1] = "Yes", "No"
    change(record["options"]["B"][0], "enabled", "disabled")
    change(record["options"]["D"][0], "disabled", "enabled")
    selects(record, blocks, "B")


def test_name_comparison_also_detects_a_swap_in_the_word():
    record, blocks = sample(LOOKALIKE)
    rows = blocks[1]["rows"]
    rows[0][1] = "Orcehstra 57"
    rows[3][1] = "Lake 75"
    selects(record, blocks, "B")


@pytest.mark.parametrize(
    "table,index,row",
    [
        (1, 0, ["17", "Park 57"]),
        (1, 0, ["8", "Orchestra 57"]),
        (1, 0, ["8", "Orchestra 58"]),
        (1, 0, ["8", "Orcehstra 57"]),
        (1, 3, ["9", "Gardens 75"]),
        (1, 3, ["9", "Orchestra 75 (unconfirmed)"]),
        (1, 3, ["9", "Orchestra 75", "spare"]),
        (2, 0, ["20", "yes", "WPA3"]),
        (2, 0, ["20", "Yes", "WPA"]),
        (2, 0, ["14", "Yes", "WEP"]),
        (2, 1, ["17", "No", "WPA3"]),
        (2, 3, ["12", "No", "WEP"]),
    ],
)
def test_conflicting_missing_or_ambiguous_wireless_data(table, index, row):
    record, blocks = sample(LOOKALIKE if table == 1 else PROFILE)
    blocks[table]["rows"][index] = row
    invalid(record, blocks)
