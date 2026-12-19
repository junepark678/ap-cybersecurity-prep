"""Synthetic shared exhibits for the review, path and service recipes."""

from dataclasses import replace
from itertools import permutations

import pytest
from apcy.verify import runner
from apcy.verify.hooks.set1 import (
    image_move,
    outbound_request,
    reviewed_misses,
    service_addition,
    unfiltered_route,
)
from apcy.verify.items import OPTION_LABELS, Option, ParsedItem


def table(headers, *rows):
    return {"type": "table", "columns": headers.split("|"), "rows": list(rows)}


def question(stem, policy, tables, options):
    return ParsedItem(
        "",
        0,
        ({"type": "paragraph", "text": stem},),
        ({"type": "paragraph", "text": policy}, *tables),
        tuple(Option("", text, ()) for text in options),
    )


def check_orders(recipe, item, index):
    for order in permutations(item.options):
        assert recipe(replace(item, options=order)) == [o == item.options[index] for o in order]


def events(second="Malicious", flag="Yes"):
    return question(
        "A manager asks whether the 80% alert cutoff is letting attacks go unnoticed. "
        "Taking the staff review results as correct, which assessment does the table best support?",
        "A model raises an alert when a score is 80% or higher.",
        [
            table(
                "Event|Controller observation|Model score|Alert raised|Staff review result",
                ["ev-5", "Check", "80%", flag, "Malicious"],
                ["ev-8", "Request", "79%", "No", "Malicious"],
                ["ev-1", "Retry", "71%", "No", second],
                ["ev-6", "Login", "90%", "Yes", "Malicious"],
            )
        ],
        [
            "Yes. Exactly one confirmed attack, ev-8, scored below the cutoff and raised no alert.",
            "No. Both alerts the model raised were confirmed as malicious, so nothing was missed.",
            "Yes. Two confirmed attacks, ev-1 and ev-8, scored below 80% and raised no alert.",
            "No. The cutoff is too low, because a benign event scored 71%; raising it would help.",
        ],
    )


def test_misses():
    check_orders(reviewed_misses, events(), 2)
    check_orders(reviewed_misses, events("Benign"), 0)
    with pytest.raises(ValueError, match="contradicts"):
        reviewed_misses(events(flag="No"))
    with pytest.raises(ValueError, match="review"):
        reviewed_misses(events("Unknown"))


def paths(first="No", last="Yes"):
    return question(
        "An incoming flood interrupts catalog access without encountering a traffic limit. "
        "Which path to the catalog explains the disruption?",
        "A firewall at either end of a route limits incoming floods.",
        [
            table(
                "Route|Firewall at entrance|Firewall at catalog link",
                ["East", first, "No"],
                ["Main", "Yes", "Yes"],
                ["West", "No", last],
                ["South", "Yes", "No"],
            )
        ],
        [
            "The connection through south",
            "The link through the west",
            "The main network connection",
            "The link through the east",
        ],
    )


def test_paths():
    check_orders(unfiltered_route, paths(), 3)
    check_orders(unfiltered_route, paths("Yes", "No"), 1)
    assert sum(unfiltered_route(paths(last="No"))) == 2
    with pytest.raises(ValueError):
        unfiltered_route(paths("Unknown"))


def services(protocol="UDP", existing="443", other="443"):
    return question(
        "The archive will accept new image deliveries from 192.0.2.9. Which addition to the "
        "main firewall best meets that requirement while preserving the restrictions on other "
        "services?",
        "Ports are destination ports. Unmatched traffic is denied.",
        [
            table(
                "Rule|Action|Direction|Protocol|Port|Source",
                ["1", "Deny", "Inbound", "UDP", existing, "192.0.2.9"],
            ),
            table(
                "Service|Protocol|Server port|Client port",
                ["New image delivery", protocol, "7010", "50100"],
                ["Catalog", "UDP", other, "52222"],
            ),
        ],
        [
            "Allow Inbound UDP port 7010 from 192.0.2.9",
            "Allow Inbound TCP port 7010 from 192.0.2.9",
            "Allow Outbound UDP port 7010 from 192.0.2.9",
            "Allow Inbound UDP port 50100 from 192.0.2.9",
        ],
    )


def test_services():
    check_orders(service_addition, services(), 0)
    check_orders(service_addition, services("TCP"), 1)
    for item in (services(existing="7010"), services(other="7010"), services(other="65536")):
        with pytest.raises(ValueError):
            service_addition(item)


def outbound():
    return question(
        "Which packet does the main firewall allow for an outbound service request from 10.0.0.3?",
        "Ports are destination ports. Unmatched traffic is denied.",
        [
            table(
                "Rule|Action|Direction|Protocol|Port|Source",
                ["1", "Allow", "Outbound", "TCP", "443", "10.0.0.3"],
                ["2", "Allow", "Inbound", "TCP", "443", "10.0.0.3"],
                ["3", "Allow", "Outbound", "TCP", "443", "10.0.0.4"],
            )
        ],
        [
            "Outbound TCP port 443 from 10.0.0.3",
            "Inbound TCP port 443 from 10.0.0.3",
            "Outbound TCP port 443 from 10.0.0.4",
            "Outbound TCP port 80 from 10.0.0.3",
        ],
    )


def audit_log(action, extra):
    rows = [
        {"n": n, "text": f"May 15 12:00:0{n} box sshd[3]: file audit user={entry}"}
        for n, entry in enumerate(["oak open chart.png", f"elm {action}", f"ash {extra}"], start=1)
    ]
    return {"type": "log", "rows": rows}


def audit(action="move chart.png to archive", extra="copy chart.png to desk"):
    return question(
        "Which account does the audit log associate with the move operation on the image?",
        "Recorded activity.",
        [audit_log(action, extra)],
        ["oak", "elm", "ash", "fir"],
    )


def attribution(action="move chart.png to archive", extra="copy chart.png to desk"):
    return question(
        "The original image must stay in its folder. "
        "Which account broke this rule, and how can staff tell?",
        "The remote file service logs staff actions. A separate monitor alerts when the "
        "digest of an original file differs from its approved value.",
        [audit_log(action, extra)],
        [
            "The file digest check identifies ash.",
            "The file activity log identifies elm.",
            "The file digest check identifies elm.",
            "The file activity log identifies ash.",
        ],
    )


@pytest.mark.parametrize(
    "item, correct",
    [
        (attribution(), 1),
        (attribution("open chart.png", "move chart.png to desk"), 3),
    ],
)
def test_image_attribution_requires_both_the_method_and_the_mover(item, correct):
    for order in permutations(item.options):
        printed = replace(item, options=order)
        key = OPTION_LABELS[order.index(item.options[correct])]
        assert runner.check_hook(printed, "logs.image-move", key) is None
        for stale in set(OPTION_LABELS) - {key}:
            error = runner.check_hook(printed, "logs.image-move", stale)
            assert f"selects {key} (wrong key letter)" in error


@pytest.mark.parametrize(
    "text",
    [
        "ash",
        "The sign-in log identifies ash.",
        "The file digest check identifies fir.",
        "The file digest check identifies oak.",
        "The file activity log identifies ash.",
    ],
)
def test_image_attribution_rejects_incomplete_or_unbalanced_pairs(text):
    item = attribution()
    changed = replace(item.options[0], text=text)
    with pytest.raises(ValueError):
        image_move(replace(item, options=(changed, *item.options[1:])))


def test_image_attribution_needs_the_printed_monitoring_rules_and_a_move():
    item = attribution()
    intro, log = item.stimulus
    changed = intro | {"text": intro["text"].replace("staff actions", "session lengths")}
    with pytest.raises(ValueError, match="activity logging"):
        image_move(replace(item, stimulus=(changed, log)))
    with pytest.raises(ValueError, match="account moving"):
        image_move(attribution("copy chart.png to archive"))


def test_permitted_packets_must_also_match_the_request():
    item = outbound()
    check_orders(outbound_request, item, 0)
    assert not any(outbound_request(replace(item, options=item.options[1:])))


def test_only_the_image_mover_qualifies():
    check_orders(image_move, audit(), 1)
    check_orders(image_move, audit("move data.csv to archive", "move chart.png to desk"), 2)


@pytest.mark.parametrize(
    "action",
    ["remove data.csv", "move data.csv to archive", "move chart.png", "move other.png to desk"],
)
def test_invalid_moves(action):
    with pytest.raises(ValueError):
        image_move(audit(action))


def test_multiple_actors():
    with pytest.raises(ValueError):
        image_move(audit(extra="move chart.png to desk"))


@pytest.mark.parametrize("suffix", ["bmp", "webp", "tiff", "unknown"])
def test_unclassified_file_cannot_hide_another_image(suffix):
    with pytest.raises(ValueError, match="file type"):
        image_move(audit(extra=f"move palette.{suffix} to desk"))


def test_port_required_even_for_a_distractor():
    item = outbound()
    missing = Option("", "Outbound TCP from 10.0.0.3", ())
    with pytest.raises(ValueError, match="destination port"):
        outbound_request(replace(item, options=(*item.options[:3], missing)))


@pytest.mark.parametrize("limit,valid", [(79, False), (80, True), (81, True)])
def test_below_claim_uses_both_actual_scores(limit, valid):
    item = events()
    option = item.options[2]
    claim = replace(option, text=option.text.replace("80%", f"{limit}%"))
    changed = replace(item, options=(*item.options[:2], claim, item.options[3]))
    assert reviewed_misses(changed)[2] is valid


@pytest.mark.parametrize(
    "recipe,item,old,new",
    [
        (reviewed_misses, events(), "letting attacks go unnoticed", "raising benign alerts"),
        (unfiltered_route, paths(), "without encountering", "despite encountering"),
        (service_addition, services(), "best meets", "instead blocks"),
        (outbound_request, outbound(), "outbound", "inbound"),
        (image_move, audit(), "move", "copy"),
        (image_move, attribution(), "stay in", "leave"),
    ],
)
def test_changed_question(recipe, item, old, new):
    with pytest.raises(ValueError):
        stem = {"type": "paragraph", "text": item.stem_text.replace(old, new)}
        recipe(replace(item, stem=(stem,)))


@pytest.mark.parametrize("index,score", [(2, "80%"), (3, "71%")])
def test_bad_percentages_in_false_claims(index, score):
    item = events("Benign")
    options = list(item.options)
    option = options[index]
    options[index] = replace(option, text=option.text.replace(score, "999%"))
    with pytest.raises(ValueError, match="percentage"):
        reviewed_misses(replace(item, options=tuple(options)))
