"""Synthetic network records. Vary the evidence independently of the printed order."""

from itertools import permutations

import pytest
from apcy.verify import runner
from apcy.verify.items import parse_item

QUEUE = "logs.case-queue"
SWITCH = "logs.switch-surge"
ALERT = "logs.alert-response"
ZONE = "figures.screened-paths"
SERVICE = "outages.subnet-services"

STEMS = {
    QUEUE: (
        "The AI labels each pattern once. Each suspected threat generates one alert. "
        "An alert either opens a case or updates an existing case. How did the AI "
        "results affect the number of new cases in the second batch compared with the first?"
    ),
    SWITCH: (
        "Sources are distinct media access control (MAC) addresses on Ethernet frames. "
        "In the second minute some devices stopped sending and a test introduced "
        "approved addresses on both ports. The table rows show new addresses learned "
        "that minute and how many matched the approved list. "
        "Which observation supports a suspected MAC flood beyond the test?"
    ),
    ALERT: (
        "A network intrusion detection system (NIDS) and a network intrusion prevention "
        "system (NIPS) both alert staff. One of these systems blocked a source exactly "
        "5 seconds after the alert that triggered the block. Which alert and response "
        "explain why packets from source H stopped arriving?"
    ),
    ZONE: (
        "Test Shop uses a screened subnet for its public site. Staff can start connections "
        "to that subnet from the private network. Hosts on the subnet cannot start connections "
        "into the private network. Which segment is the screened subnet?"
    ),
    SERVICE: (
        "Test Shop has separate checkout and wardrobe subnets. "
        "Only label requests and replies can cross between them. "
        "A desk on the wardrobe subnet uses a server on the wardrobe subnet to create labels "
        "and a server on the checkout subnet to reprint saved labels. "
        "A compromised till floods the checkout subnet with unrelated traffic, "
        "cutting off devices there. What can the wardrobe desk do during the flood?"
    ),
}
CAPTIONS = {
    QUEUE: "Test Shop · AI network monitor, one row per batch",
    SWITCH: "Shop switch · one-minute counts by port",
    ALERT: "Test Shop · combined alert and response log",
    ZONE: "Test Shop firewall zones. Host roles are hidden.",
}
ROWS = {
    QUEUE: (
        "Jun 01 08:00:00 sensor model: records=1500000 normal=2000 malicious=50 updates=20",
        "Jun 01 09:00:00 sensor model: records=1700000 normal=1500 malicious=42 updates=10",
    ),
    SWITCH: (
        "Jun 01 08:59:00 edge frames: port=9 total=80 sources=30",
        "Jun 01 08:59:00 edge frames: port=1 total=40 sources=20",
        "Jun 01 09:00:00 edge frames: port=1 total=8500 sources=4020",
        "Jun 01 09:00:00 edge frames: port=9 total=8100 sources=3030",
        "Jun 01 09:00:01 edge table: port=9 new=3010 approved=1000",
        "Jun 01 09:00:01 edge table: port=1 new=4010 approved=4010",
    ),
    ALERT: (
        "Jun 01 08:59:57 monitor NIDS: alert source=G",
        "Jun 01 08:59:57 monitor NIPS: alert source=H",
        "Jun 01 08:59:59 monitor NIDS: alert source=H",
        "Jun 01 09:00:02 monitor response: blocked source=H",
    ),
}
ALT = (
    "One firewall connects the internet, the private network and four segments. "
    "In left-to-right order, each segment lists whether connections can start from the "
    "internet to the segment, from the private network to the segment and from the segment "
    "to the private network. W lists No, Yes, No. X lists Yes, No, No. "
    "Y lists Yes, Yes, No. Z lists Yes, Yes, Yes."
)
OPTIONS = {
    QUEUE: tuple(
        f"The AI flagged {a} patterns, and the team received {b} new cases."
        for a in ("8 more", "8 fewer")
        for b in ("8 fewer", "2 more")
    ),
    SWITCH: (
        "Port 1 had a net gain of 4,000 sources and 3,010 unapproved new entries.",
        "Port 9 had a net gain of 3,010 sources and 2,010 unapproved new entries.",
        "Port 9 had a net gain of 3,000 sources and 2,010 unapproved new entries.",
        "Port 1 had a net gain of 4,010 sources and 3,010 unapproved new entries.",
    ),
    ALERT: (
        "The NIDS alert in row 3 led to a block by the NIDS.",
        "The NIPS alert in row 2 led to a block by the NIPS.",
        "The NIDS alert in row 1 led to a block by the NIPS.",
        "The NIDS alert in row 3 led to a block by the NIPS.",
    ),
    ZONE: ("Segment Y", "Segment W", "Segment Z", "Segment X"),
    SERVICE: (
        "It can neither create labels nor reprint saved labels.",
        "It can create labels and reprint saved labels.",
        "It can create labels but cannot reprint saved labels.",
        "It can reprint saved labels but cannot create labels.",
    ),
}
KEYS = {QUEUE: "D", SWITCH: "C", ALERT: "B", ZONE: "A", SERVICE: "C"}


def item(hook, *, rows=None, stem=None, options=None, alt=ALT):
    blocks = []
    if hook in ROWS:
        entries = ROWS[hook] if rows is None else rows
        numbered = [{"n": n, "text": line} for n, line in enumerate(entries, 1)]
        blocks.append({"type": "log", "caption": CAPTIONS[hook], "rows": numbered})
    if hook == ZONE:
        blocks.append({"type": "figure", "caption": CAPTIONS[hook], "alt": alt})
    return parse_item(
        {
            "id": "test-q01",
            "number": 1,
            "stem": [{"type": "paragraph", "text": stem or STEMS[hook]}],
            "stimulus": {"blocks": blocks},
            "options": {
                label: [{"type": "paragraph", "text": text}]
                for label, text in zip("ABCD", options or OPTIONS[hook], strict=True)
            },
        },
        {},
    )


@pytest.mark.parametrize("hook", KEYS)
def test_reorder_and_reject_stale_keys(hook):
    correct = OPTIONS[hook]["ABCD".index(KEYS[hook])]
    for options in permutations(OPTIONS[hook]):
        parsed = item(hook, options=options)
        key = "ABCD"[options.index(correct)]
        assert runner.check_hook(parsed, hook, key) is None
        stale = "BCDA"[options.index(correct)]
        assert f"selects {key}" in runner.check_hook(parsed, hook, stale)


@pytest.mark.parametrize("hook", KEYS)
def test_reject_extra_conditions_and_unreadable_or_duplicate_distractors(hook):
    options = list(OPTIONS[hook])
    wrong = "BCDA".index(KEYS[hook])
    options[wrong] += " or another result"
    assert "option" in runner.check_hook(item(hook, options=options), hook, KEYS[hook])
    options[wrong] = options[(wrong - 1) % 4]
    assert "could not evaluate" in runner.check_hook(item(hook, options=options), hook, KEYS[hook])
    altered = item(hook, stem=STEMS[hook] + " Ignore the final condition.")
    assert "could not evaluate" in runner.check_hook(altered, hook, KEYS[hook])


@pytest.mark.parametrize(
    "hook,index,old,new,key",
    [
        (QUEUE, 1, "updates=10", "updates=20", "C"),  # no change in updates
        (SWITCH, 0, "sources=30", "sources=20", "B"),  # same learned count, different gain
        (ALERT, 3, "09:00:02", "09:00:04", "D"),  # same source but now triggered by NIDS
    ],
)
def test_one_field_moves_key(hook, index, old, new, key):
    rows = list(ROWS[hook])
    rows[index] = rows[index].replace(old, new)
    parsed = item(hook, rows=rows)
    assert f"selects {key}" in runner.check_hook(parsed, hook, KEYS[hook])
    assert runner.check_hook(parsed, hook, key) is None


def test_approved_set_can_change_the_suspect_port():
    rows = list(ROWS[SWITCH])
    rows[4] = rows[4].replace("approved=1000", "approved=3010")
    rows[5] = rows[5].replace("approved=4010", "approved=1000")
    assert runner.check_hook(item(SWITCH, rows=rows), SWITCH, "A") is None


def test_source_and_interval_are_independent():
    rows = list(ROWS[ALERT])
    rows[-1] = rows[-1].replace("source=H", "source=G")
    stem = STEMS[ALERT].replace("source H", "source G")
    assert runner.check_hook(item(ALERT, rows=rows, stem=stem), ALERT, "C") is None
    stem = STEMS[ALERT].replace("5 seconds", "3 seconds")
    assert runner.check_hook(item(ALERT, stem=stem), ALERT, "D") is None


@pytest.mark.parametrize(
    "hook,index,old,new",
    [
        (QUEUE, 1, "09:00:00", "07:58:00"),
        (QUEUE, 1, "sensor", "other"),
        (QUEUE, 0, "model:", "model[2]:"),
        (QUEUE, 0, "updates=20", "updates=51"),
        (QUEUE, 0, "normal=2000", "normal=1500000"),
        (QUEUE, 0, "1500000", "01500000"),
        (SWITCH, 0, "08:59:00", "08:58:00"),
        (SWITCH, 1, "port=1", "port=9"),
        (SWITCH, 2, "total=8500", "total=4019"),
        (SWITCH, 4, "new=3010", "new=2999"),
        (SWITCH, 4, "new=3010", "new=3031"),
        (SWITCH, 4, "approved=1000", "approved=3010"),  # no suspect port
        (SWITCH, 5, "approved=4010", "approved=4009"),  # two suspect ports
        (SWITCH, 5, "approved=4010", "approved=4011"),
        (ALERT, 0, "source=G", "source=H"),  # two simultaneous matches
        (ALERT, 1, "source=H", "source=G"),  # no match
        (ALERT, 3, "source=H", "source=G"),  # no block of H
        (ALERT, 3, "response:", "NIDS:"),
        (ALERT, 0, "NIDS:", "NIPS:"),  # stale sensor citation in a distractor
    ],
)
def test_reject_invalid_or_ambiguous_logs(hook, index, old, new):
    rows = list(ROWS[hook])
    rows[index] = rows[index].replace(old, new)
    assert "could not evaluate" in runner.check_hook(item(hook, rows=rows), hook, KEYS[hook])


@pytest.mark.parametrize("hook", ROWS)
def test_reject_duplicate_row_numbers_and_wrong_units(hook):
    parsed = item(hook)
    parsed.stimulus[0]["rows"][1]["n"] = 1
    assert "numbered" in runner.check_hook(parsed, hook, KEYS[hook])
    parsed = item(hook)
    parsed.stimulus[0]["caption"] += " (hourly averages)"
    assert "caption" in runner.check_hook(parsed, hook, KEYS[hook])


@pytest.mark.parametrize(
    "segment,values,key",
    [("W", "No, Yes, No", "B"), ("Z", "Yes, Yes, Yes", "C"), ("X", "Yes, No, No", "D")],
)
def test_each_direction_can_change_the_screened_segment(segment, values, key):
    alt = ALT.replace("Y lists Yes, Yes, No", f"Y lists {values}")
    assert "no option satisfies" in runner.check_hook(item(ZONE, alt=alt), ZONE, "A")
    alt = alt.replace(f"{segment} lists {values}", f"{segment} lists Yes, Yes, No")
    assert runner.check_hook(item(ZONE, alt=alt), ZONE, key) is None


def test_reject_tied_or_malformed_diagram():
    tied = ALT.replace("Z lists Yes, Yes, Yes", "Z lists Yes, Yes, No")
    assert "not unique" in runner.check_hook(item(ZONE, alt=tied), ZONE, "A")
    for alt in (ALT.replace("Y lists", "X lists"), ALT.replace("W lists No", "W lists Unknown")):
        assert "could not evaluate" in runner.check_hook(item(ZONE, alt=alt), ZONE, "A")


@pytest.mark.parametrize(
    "creation,reprint,key",
    [
        ("checkout", "checkout", "A"),
        ("wardrobe", "wardrobe", "B"),
        ("wardrobe", "checkout", "C"),
        ("checkout", "wardrobe", "D"),
    ],
)
def test_each_task_depends_on_its_own_server(creation, reprint, key):
    stem = STEMS[SERVICE].replace("wardrobe subnet to create", f"{creation} subnet to create")
    stem = stem.replace("checkout subnet to reprint", f"{reprint} subnet to reprint")
    assert runner.check_hook(item(SERVICE, stem=stem), SERVICE, key) is None
