"""Synthetic shared exhibits for the review, path and service recipes."""

from dataclasses import replace
from itertools import permutations

import pytest
from apcy.verify.hooks.set1 import reviewed_misses, service_addition, unfiltered_route
from apcy.verify.items import Option, ParsedItem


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
        "Does the 80% alert cutoff miss attacks?",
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
        "Which route has no limit?",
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
        "We accept new image deliveries from 192.0.2.9. Which rule?",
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
