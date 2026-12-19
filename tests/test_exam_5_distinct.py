"""Recompute the Exam 5 Q30 unused-rule and Q45 writer-class decisions from the printed records."""

from copy import deepcopy
from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml


def record(number):
    return load_yaml(Path(f"exams/exam-5/items/q{number:02}.yaml"))


STIMULI = {"exam-5-s04": load_yaml(Path("exams/exam-5/stimuli/exam-5-s04.yaml"))}


def check(item, stimuli=STIMULI):
    return runner.check_item(item, stimuli)


def selects(item, label, stimuli=STIMULI):
    status, message = check(item, stimuli)
    if label is None:
        assert status == runner.FAILED and "no option" in message, message
    elif item["key"] == label:
        assert (status, message) == (runner.VERIFIED, ""), message
    else:
        assert status == runner.FAILED and f"selects {label} (wrong key letter)" in message, message


@pytest.mark.parametrize("number,answer", [(30, "A"), (45, "B")])
def test_permutations_and_stale_keys(number, answer):
    item = record(number)
    assert item["key"] == answer
    assert check(item) == (runner.VERIFIED, "")
    original = item["options"]
    for order in permutations(OPTION_LABELS):
        item["options"] = dict(zip(OPTION_LABELS, (original[k] for k in order), strict=True))
        selected = OPTION_LABELS[order.index(answer)]
        for key in OPTION_LABELS:
            item["key"] = key
            selects(item, selected)


def acl(base=None, **cells):
    """The earlier Q30 table, whose rule 6 was a host denial under rule 4, with printed cells
    replaced: {"r6": {5: "10.55.3.68"}} sets rule 6's source."""
    item = base or load_yaml(Path("tests/fixtures/verify/shadowed-host-rule.yaml"))
    rows = item["stimulus"]["blocks"][0]["rows"]
    for name, edits in cells.items():
        row = rows[int(name[1:]) - 1]
        for column, value in edits.items():
            row[column] = value
    return item


@pytest.mark.parametrize(
    "cells,label",
    [
        ({}, "A"),
        # Rule 5 stops at .57 and rule 6 moves past every range: rule 5 is the unused rule.
        ({"r5": {5: "10.55.3.39 - 10.55.3.57"}, "r6": {5: "10.55.3.68"}}, "B"),
        # Rule 7 moves to port 443 inside rule 4's range.
        ({"r7": {4: "443"}, "r6": {5: "10.55.3.68"}}, "C"),
        # Rule 2 turns inbound, so it covers rule 4.
        ({"r2": {2: "Inbound"}, "r6": {5: "10.55.3.68"}}, "D"),
        # Rule 6 is unused but rule 5 covers it, which no option names.
        ({"r6": {5: "10.55.3.58"}}, None),
    ],
)
def test_q30_controls_move_the_unused_rule(cells, label):
    selects(acl(**cells), label)


@pytest.mark.parametrize(
    "cells,reason",
    [
        # Rule 6 moves past every range, so no rule is unused.
        ({"r6": {5: "10.55.3.68"}}, "exactly one rule that decides no packet"),
        # Rules 5 and 6 are both unused.
        ({"r5": {5: "10.55.3.39 - 10.55.3.57"}}, "exactly one rule that decides no packet"),
        # Rule 3 also covers rule 6.
        ({"r3": {5: "10.55.3.18 - 10.55.3.38"}}, "exactly one earlier rule"),
        # Rule 4 covers rule 6, but rules 3 and 1 win on .37 and .38 respectively.
        (
            {
                "r1": {3: "TCP"},
                "r4": {5: "10.55.3.37 - 10.55.3.57"},
                "r6": {5: "10.55.3.37 - 10.55.3.38"},
            },
            "covering rule must match every packet first",
        ),
    ],
)
def test_q30_requires_one_unused_rule_with_one_cover(cells, reason):
    status, message = check(acl(**cells))
    assert status == runner.FAILED and reason in message, message


@pytest.mark.parametrize("port", ["443", "0 - 65535"])
def test_q30_rejects_icmp_rules_with_numeric_ports(port):
    item = acl(r4={3: "ICMP", 4: "ALL"}, r6={3: "ICMP", 4: port})
    status, message = check(item)
    assert status == runner.FAILED and "ICMP-only rules require a wildcard port" in message


@pytest.mark.parametrize("protocol", ["TCP", "UDP", "ICMP"])
def test_q30_covers_wildcard_ports_by_protocol(protocol):
    other_protocol = "UDP" if protocol == "TCP" else "TCP"
    cover_port = "ALL" if protocol == "ICMP" else "0 - 65535"
    item = acl(
        r1={3: other_protocol},
        r4={3: protocol, 4: cover_port},
        r6={3: protocol, 4: "ALL"},
        r7={3: other_protocol},
    )
    selects(item, "A")


@pytest.mark.parametrize(
    "cells,outcome",
    [
        ({}, "A"),
        # A one-way rule 3 no longer covers outbound traffic, so every rule decides something.
        ({"r3": {2: "Inbound"}}, "exactly one rule that decides no packet"),
        # Rule 6 reaches .38, which rule 2 decides first, so no single rule covers it.
        ({"r6": {5: "10.55.3.20 - 10.55.3.38"}}, "exactly one earlier rule"),
        # Rule 2 turns two-way and covers rule 4 instead, while rule 6 moves past every range.
        ({"r2": {2: "Both"}, "r6": {2: "Inbound", 5: "10.55.3.68"}}, "D"),
    ],
)
def test_q30_two_way_cover_makes_the_outbound_denial_unused(cells, outcome):
    item = acl(record(30), **cells)
    if outcome in (None, *OPTION_LABELS):
        selects(item, outcome)
    else:
        status, message = check(item)
        assert status == runner.FAILED and outcome in message, message


def test_q46_own_alert_accepts_the_nips_row_with_a_simultaneous_nids_alert():
    item = record(46)
    rows = item["stimulus"]["blocks"][0]["rows"]
    assert any("13:50:03" in row["text"] and "NIDS: alert source=P" in row["text"] for row in rows)
    assert item["options"]["C"][0]["text"] == "The NIPS alert in row 3"
    selects(item, "C")


def listing(mode):
    stimuli = deepcopy(STIMULI)
    block = stimuli["exam-5-s04"]["blocks"][1]
    assert block["text"].count("-r--rw---- 1 ejin") == 1
    block["text"] = block["text"].replace("-r--rw---- 1 ejin", f"{mode} 1 ejin")
    return stimuli


@pytest.mark.parametrize(
    "mode,label",
    [
        ("-r--rw----", "B"),
        ("-rw-r-----", "A"),
        ("-rw-rw----", "C"),
        ("-r--r--rw-", "D"),
        ("-r--r-----", None),
        ("-rw-r--rw-", None),
    ],
)
def test_q45_controls_follow_the_write_bits(mode, label):
    selects(record(45), label, listing(mode))


def test_q45_ignores_the_roster_and_the_owner():
    stimuli = listing("-r--rw----")
    block = stimuli["exam-5-s04"]["blocks"][1]
    block["text"] = block["text"].replace("members: tnovik, ejin", "members: tnovik")
    assert check(record(45), stimuli) == (runner.VERIFIED, "")
