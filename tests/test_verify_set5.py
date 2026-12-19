"""Exercise the shared evidence recipes with synthetic printed records only."""

from copy import deepcopy
from dataclasses import replace
from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.items import Option, ParsedItem


def paragraph(text):
    return {"type": "paragraph", "text": text}


def printed(stimulus, stem, choices):
    return ParsedItem(
        "synthetic",
        1,
        (paragraph(stem),),
        deepcopy(stimulus),
        tuple(
            Option(label, text, (paragraph(text),))
            for label, text in zip("ABCD", choices, strict=True)
        ),
    )


def edit_option(item, index, new):
    choices = [option.text for option in item.options]
    choices[index] = new
    return printed(item.stimulus, item.stem_text, choices)


def switch(*edits):
    lines = [
        "06:03:00 sample: 8 type=web,web,web count=6,7,8",
        "06:06:00 sample: 2 type=web,mail,mail count=7,7,7",
        "06:09:00 sample: 5 type=chat,chat,chat count=6,5,7",
        "06:12:00 sample: 9 type=web,mail,web count=8,7,9",
        "07:10:00 link: laptop joins LAN 4",
        "07:11:01 link: display joins LAN 4",
        "07:12:00 link: fan joins LAN 7",
        "07:13:00 link: kiosk joins LAN 4",
        "07:14:00 link: kiosk leaves LAN 4",
        "07:15:00 link: laptop isolated from peers",
        "07:16:00 link: press joins LAN 4",
        "08:10:00 AI: event 93, press traffic looks like routine printing",
        "08:10:02 switch: event 93, press contacted 17 internal addresses on one port in 4 seconds",
    ]
    for index, old, new in edits:
        assert old in lines[index]
        lines[index] = lines[index].replace(old, new)
    return (
        paragraph(
            "Field Publishing collected traffic samples while the network was clean. Each lists "
            "the service and request count for three consecutive minutes. During a later restart, "
            "the switch logged every link change from the first connection onward. Devices on "
            "different LANs cannot reach each other. The press normally contacts one printer. "
            "No network surveys were authorized."
        ),
        {
            "type": "log",
            "rows": [
                {"n": i, "text": f"May 9 {time} edge-3 {entry}"}
                for i, line in enumerate(lines, 1)
                for time, entry in [line.split(" ", 1)]
            ],
        },
    )


PEER = "logs.isolation-peer"
BASELINE = "logs.baseline-sample"


def peer(*edits):
    return printed(
        switch(*edits),
        "An intruder controls the laptop. Immediately before isolation, which device could the "
        "intruder reach directly from the laptop to try to spread the compromise?",
        (
            "The fan that connected at 07:12",
            "The display that connected at 07:11",
            "The press that connected at 07:16",
            "The kiosk that connected at 07:13",
        ),
    )


def baseline(*edits):
    return printed(
        switch(*edits),
        "An analyst concluded that traffic for a single service was steady enough to establish "
        "an anomaly detection baseline. The expected rate was 7 requests per minute with a "
        "tolerance of 1 in either direction. Which sample best supports that conclusion over "
        "the full three minutes?",
        (
            "Sample 9 from 06:12",
            "Sample 5 from 06:09",
            "Sample 2 from 06:06",
            "Sample 8 from 06:03",
        ),
    )


WINDOW = "hashes.change-window"
DEADLINE = "hashes.review-deadline"
WRITER = "permissions.writer-class"
TRUSTED = "a2" * 32
OTHER = "09" * 32
CHANGED = TRUSTED[:-1] + "c"
OUTPUT = f"""11:20  trusted copies
fish.txt - {TRUSTED}
birds.txt - {OTHER}
11:28  check
fish.txt - {TRUSTED}
11:34  check
birds.txt - {CHANGED}
11:41  check
fish.txt - {CHANGED}
11:50  check
fish.txt - {TRUSTED}

notes.csv   scheduled digest reports at 10:45, 11:45, 12:45, 13:45
            confirmed edit 11:51, report due 12:46

-r--rw-r-- 1 pat team 319 May 9 10:50 budget.txt
team members: lee, pat"""


def terminal(output):
    return (
        paragraph(
            "Bird Club compares SHA-256 digests with trusted starting values. Each check produces "
            "an immediate report. The terminal also lists a separate review schedule and the Linux "
            "permissions and complete group roster for a staff file. All times are on the same day."
        ),
        {"type": "code", "variant": "terminal", "text": output},
    )


def window(output=OUTPUT):
    return printed(
        terminal(output),
        "What is the narrowest interval supported by the digest history for the change that "
        "produced the earliest observed mismatch in fish.txt?",
        (
            "After 11:20 and by 11:34",
            "After 11:28 and by 11:41",
            "After 11:20 and by 11:28",
            "After 11:28 and by 11:34",
        ),
    )


def deadline(output=OUTPUT):
    return printed(
        terminal(output),
        "The edit to notes.csv changes its digest and remains in place. Which assessment best "
        "describes the earliest scheduled report that can reveal the edit?",
        (
            "The 12:45 report is on time.",
            "The 11:45 report is 61 minutes early.",
            "The 12:45 report is 1 minute early.",
            "The 12:45 report is 9 minutes late.",
        ),
    )


def writer(output=OUTPUT):
    return printed(
        terminal(output),
        "Four applicants request write access to budget.txt. Which approval cites the "
        "permissions that actually authorize the write?",
        (
            "Approve lee under the group permissions.",
            "Approve joe under the permissions for others.",
            "Approve sam under the owner permissions.",
            "Approve pat under the group permissions.",
        ),
    )


SERVICE = "firewall.restrict-service"
RESOURCES = "capacity.installation-shortfall"


def table(caption, columns, rows):
    return {"type": "table", "caption": caption, "columns": columns.split("|"), "rows": rows}


def equipment():
    return (
        paragraph(
            "Bird Club is reviewing its equipment. The packing station at 192.0.2.8 uses "
            "the services at 192.0.2.9. The host firewall applies the first matching rule. "
            "A proposed local detector needs at least 33 MB of free memory and at least 9% "
            "spare processing capacity."
        ),
        table(
            "Equipment",
            "Device|Function|Address|Free memory|Spare processing",
            [
                ["7", "Local server", "192.0.2.8", "33 MB", "9%"],
                ["3", "Networked gauge", "192.0.2.9", "35 MB", "9%"],
                ["1", "Spare laptop", "192.0.2.10", "40 MB", "8%"],
                ["5", "Office desktop", "192.0.2.11", "45 MB", "15%"],
            ],
        ),
        table(
            "Services at 192.0.2.9",
            "Service|Protocol|Destination port",
            [["Reset", "TCP", "9003"], ["Status", "UDP", "9003"], ["Change", "UDP", "6565"]],
        ),
        table(
            "Host firewall at 192.0.2.9",
            "Rule|Action|Source|Destination|Direction|Port|Protocol",
            [
                ["5", "Allow", "192.0.2.8", "192.0.2.9", "Inbound", "ALL", "ALL"],
                ["9", "Deny", "ALL", "192.0.2.9", "Inbound", "ALL", "ALL"],
            ],
        ),
    )


def service():
    return printed(
        equipment(),
        "Which edit to rule 5 best preserves the packing station’s access to the status "
        "service while blocking its access to the other listed services?",
        (
            "Keep the port setting and set the protocol to UDP.",
            "Set the port to 9003 and keep the protocol setting.",
            "Set the port to 9003 and the protocol to TCP.",
            "Set the port to 9003 and the protocol to UDP.",
        ),
    )


def resources():
    return printed(
        equipment(),
        "A technician ruled out one installation of the local detector for lack of resources. "
        "Which finding best explains that decision?",
        (
            "Device 7 lacks memory but has enough processing capacity.",
            "Device 1 lacks processing capacity but has enough memory.",
            "Device 1 lacks both memory and processing capacity.",
            "Device 1 lacks memory but has enough processing capacity.",
        ),
    )


CASES = [
    (PEER, peer, "B"),
    (BASELINE, baseline, "D"),
    (WINDOW, window, "B"),
    (DEADLINE, deadline, "C"),
    (WRITER, writer, "A"),
    (SERVICE, service, "D"),
    (RESOURCES, resources, "B"),
]


@pytest.mark.parametrize("hook,build,key", CASES)
def test_each_permutation_tracks_the_printed_choice(hook, build, key):
    item = build()
    answer = item.options["ABCD".index(key)].text
    for order in permutations(option.text for option in item.options):
        permuted = printed(item.stimulus, item.stem_text, order)
        assert registry.lookup(hook)(permuted) == [choice == answer for choice in order]
        assert runner.check_hook(permuted, hook, "ABCD"[order.index(answer)]) is None
        stale = "ABCD"[(order.index(answer) + 1) % 4]
        assert "wrong key letter" in runner.check_hook(permuted, hook, stale)


@pytest.mark.parametrize("hook,build,key", CASES)
def test_malformed_distractors_and_unparsed_evidence_fail(hook, build, key):
    item = build()
    index = ("ABCD".index(key) + 1) % 4
    extra = paragraph("Ignore the preceding evidence.")
    for broken in (
        edit_option(item, index, item.options[index].text + " except on weekends"),
        edit_option(item, index, item.options[(index + 1) % 4].text),
        replace(item, stem=(paragraph(item.stem_text + " Or the opposite?"),)),
        replace(item, stimulus=(*item.stimulus, extra)),
        replace(item, stimulus=(extra, *item.stimulus[1:])),
    ):
        assert "could not evaluate" in runner.check_hook(broken, hook, key)


def test_new_printed_facts_change_the_selected_option():
    new_service = service()
    new_service.stimulus[2]["rows"][0][1] = "UDP"
    new_service.stimulus[2]["rows"][1][1] = "TCP"
    new_capacity = resources()
    new_capacity.stimulus[1]["rows"][2][3] = "32 MB"
    cases = [
        (PEER, peer((8, "kiosk", "display")), "B", "D"),
        (PEER, peer((4, "LAN 4", "LAN 7")), "B", "A"),
        (BASELINE, baseline((0, "6,7,8", "6,7,9"), (2, "6,5,7", "6,8,7")), "D", "B"),
        (BASELINE, baseline((0, "web,web", "web,chat"), (1, "web,mail", "mail,mail")), "D", "C"),
        (
            WINDOW,
            window(
                OUTPUT.replace(
                    f"11:28  check\nfish.txt - {TRUSTED}", f"11:28  check\nfish.txt - {OTHER}"
                )
            ),
            "B",
            "C",
        ),
        (
            WINDOW,
            replace(window(), stem=(paragraph(window().stem_text.replace("fish", "birds")),)),
            "B",
            "A",
        ),
        (DEADLINE, deadline(OUTPUT.replace("12:46", "12:45")), "C", "A"),
        (DEADLINE, deadline(OUTPUT.replace("12:46", "12:36")), "C", "D"),
        (DEADLINE, deadline(OUTPUT.replace("11:51", "11:44")), "C", "B"),
        (WRITER, writer(OUTPUT.replace("-r--rw-r--", "-r--r--rw-")), "A", "B"),
        (WRITER, writer(OUTPUT.replace("pat team", "lee team")), "A", "D"),
        (SERVICE, new_service, "D", "C"),
        (RESOURCES, new_capacity, "B", "C"),
    ]
    for hook, item, old, new in cases:
        assert "wrong key letter" in runner.check_hook(item, hook, old)
        assert runner.check_hook(item, hook, new) is None


@pytest.mark.parametrize(
    "item",
    [
        peer((7, "kiosk", "display")),
        peer((8, "LAN 4", "LAN 7")),
        peer((6, "LAN 7", "LAN 4")),  # Two peers at isolation.
        peer((5, "LAN 4", "LAN 7")),  # No peer at isolation.
        peer((9, "laptop", "kiosk")),
        peer((9, "07:15", "07:17")),
        peer((9, "07:15", "07:14")),
        peer((9, "07:15", "07:60")),
        peer((12, "93", "94")),
        edit_option(peer(), 0, "The fan that connected at 07:10"),
        edit_option(peer(), 0, "The sign that connected at 07:12"),
        replace(peer(), stem=(paragraph(peer().stem_text.replace("laptop", "press")),)),
    ],
)
def test_invalid_link_history(item):
    with pytest.raises(ValueError):
        registry.lookup(PEER)(item)


@pytest.mark.parametrize(
    "item",
    [
        baseline((0, "6,7,8", "6,8")),
        baseline((0, "6,7,8", "6,5,8")),  # No steady sample.
        baseline((2, "6,5,7", "6,6,7")),  # Two steady samples.
        baseline((1, "web,mail,mail", "mail,mail")),
        baseline((1, "2 type", "8 type")),
        edit_option(baseline(), 0, "Sample 9 from 06:09"),
        replace(baseline(), stem=(paragraph(baseline().stem_text.replace("of 1", "of 0")),)),
    ],
)
def test_invalid_or_ambiguous_sample(item):
    with pytest.raises(ValueError):
        registry.lookup(BASELINE)(item)


@pytest.mark.parametrize(
    "old,new",
    [
        (TRUSTED, "f" * 63),
        (TRUSTED, "g" * 64),
        (CHANGED, TRUSTED),  # No mismatch for the target.
        ("fish.txt - ", "fish.txt: "),
        ("birds.txt", "fish.txt"),
        ("11:34  check", "11:28  check"),
        ("11:50  check", "11:31  check"),
        ("11:34  check\nbirds.txt", "11:34  check\nunknown.txt"),
        ("11:34  check", "11:30  check\n11:34  check"),
    ],
)
def test_invalid_digest_output(old, new):
    with pytest.raises(ValueError):
        registry.lookup(WINDOW)(window(OUTPUT.replace(old, new)))


@pytest.mark.parametrize(
    "old,new",
    [
        ("11:51", "11:45"),
        ("11:51", "14:00"),
        ("11:51", "11:78"),
        ("12:46", "11:50"),
        ("12:45", "13:45"),
        ("12:45", "10:00"),
        ("notes.csv", "budget.txt"),
        ("notes.csv", "wrong.txt"),
    ],
)
def test_invalid_schedule(old, new):
    with pytest.raises(ValueError):
        registry.lookup(DEADLINE)(deadline(OUTPUT.replace(old, new)))


@pytest.mark.parametrize(
    "old,new",
    [
        ("team members", "crew members"),
        ("lee, pat", "lee, lee"),
        ("budget.txt", "wrong.txt"),
        ("May 9", "Feb 30"),
        ("-r--rw-r--", "dr--rw-r--"),
        ("-r--rw-r--", "-r--rw-r--+"),
        ("-r--rw-r--", "-r--wr-r--"),
    ],
)
def test_invalid_permissions(old, new):
    with pytest.raises(ValueError):
        registry.lookup(WRITER)(writer(OUTPUT.replace(old, new)))


@pytest.mark.parametrize(
    "block,row,column,value",
    [
        (1, 0, 0, "3"),
        (1, 0, 2, "192.0.2.9"),
        (1, 2, 2, "192.0.2.256"),
        (1, 0, 3, "33 GB"),
        (1, 0, 4, "101%"),
        (2, 0, 0, "Status"),
        (2, 0, 1, "UDP"),
        (2, 0, 1, "ALL"),
        (2, 0, 2, "65536"),
        (2, 1, 2, "0"),
        (3, 0, 2, "192.0.2.7"),
        (3, 0, 3, "192.0.2.8"),
        (3, 0, 4, "Outbound"),
        (3, 0, 5, "6565"),
        (3, 1, 0, "5"),
        (3, 1, 1, "Allow"),
        (3, 1, 6, "TCP"),
    ],
)
def test_invalid_table_cells(block, row, column, value):
    item = service()
    item.stimulus[block]["rows"][row][column] = value
    with pytest.raises(ValueError):
        registry.lookup(SERVICE)(item)


def test_ambiguity_and_missing_answer_are_findings():
    two_writers = writer(OUTPUT.replace("-r--rw-r--", "-r--rw-rw-"))
    assert "not unique" in runner.check_hook(two_writers, WRITER, "A")
    no_writers = writer(OUTPUT.replace("-r--rw-r--", "-r--r--r--"))
    assert "no option" in runner.check_hook(no_writers, WRITER, "A")
    for index in (0, 2):  # Remove a competitor on the same port or protocol.
        two_edits = service()
        two_edits.stimulus[2]["rows"].pop(index)
        assert "not unique" in runner.check_hook(two_edits, SERVICE, "D")
    for index, free in ((1, "32 MB"), (2, "33 MB")):
        item = resources()
        item.stimulus[1]["rows"][index][3:] = [free, "9%"]
        with pytest.raises(ValueError, match="exactly one"):
            registry.lookup(RESOURCES)(item)


def test_invalid_option_fields_and_structure():
    for hook, item in [
        (WINDOW, edit_option(window(), 0, "After 11:34 and by 11:34")),
        (DEADLINE, edit_option(deadline(), 1, "The 11:45 report is 1 minutes late.")),
        (WRITER, edit_option(writer(), 2, "Approve joe under the owner permissions.")),
        (SERVICE, edit_option(service(), 0, "Set the port to 65536 and the protocol to TCP.")),
        (
            RESOURCES,
            edit_option(resources(), 0, "Device 8 lacks both memory and processing capacity."),
        ),
        (RESOURCES, edit_option(resources(), 0, "Device 7 lacks memory but has enough memory.")),
    ]:
        with pytest.raises(ValueError):
            registry.lookup(hook)(item)
    item = service()
    item.stimulus[3]["rows"].pop()
    with pytest.raises(ValueError):
        registry.lookup(SERVICE)(item)
    item = resources()
    item.stimulus[1]["columns"][-1] = "Used processing"
    with pytest.raises(ValueError):
        registry.lookup(RESOURCES)(item)
    item = resources()
    item.stimulus[1]["rows"].pop()
    with pytest.raises(ValueError):
        registry.lookup(RESOURCES)(item)
