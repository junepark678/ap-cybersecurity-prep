"""Checks for the hand-written cy-2-2 questions whose key follows from what is printed."""

from __future__ import annotations

import re


def _block(printed, kind):
    return next(block for block in printed.passage if block["type"] == kind)


def _option(printed, text):
    """The id of the option that reads `text`."""
    return next(key for key, content in printed.options.items() if content[0]["text"] == text)


def _cloned_rows(printed):
    """The two log rows that read one badge in two buildings sooner than a drive allows."""
    drive = int(re.search(r"(\d+)-minute drive", printed.passage[0]["text"]).group(1))
    reads = []
    for row in _block(printed, "log")["rows"]:
        clock, door, badge, _ = row["text"].split()
        hours, minutes = clock.split(":")
        reads.append((row["n"], 60 * int(hours) + int(minutes), door == "annex-door", badge))
    pairs = [
        (first[0], second[0])
        for index, first in enumerate(reads)
        for second in reads[index + 1 :]
        if first[3] == second[3] and first[2] != second[2] and second[1] - first[1] < drive
    ]
    ((first, second),) = pairs
    return _option(printed, f"Rows {first} and {second}")


def _first_rule(printed):
    """The first door rule that fits the request."""
    asked = printed.passage[-1]["text"]
    hour = int(re.search(r"At (\d+):", asked).group(1))
    request = {
        "group": re.search(r"a (\w+)’s badge", asked).group(1),
        "door": re.search(r"the (\w+) door", asked).group(1),
    }
    for line in _block(printed, "code")["text"].splitlines():
        number, *conditions, action = line.split()
        fits = True
        for condition in conditions:
            if condition == "any":
                continue
            if condition.startswith("hours="):
                start, end = map(int, condition[len("hours=") :].split("-"))
                fits &= start <= hour < end
            elif "!=" in condition:
                name, value = condition.split("!=")
                fits &= request[name] != value
            else:
                name, value = condition.split("=")
                fits &= request[name] == value
        if fits:
            verb = "It opens" if action == "allow" else "It is refused"
            return _option(printed, f"{verb}, under rule {number}")
    raise ValueError("no rule fits")


def _stop_order(printed):
    """The order in which items stop: each when its battery or what it needs runs out."""
    rows = _block(printed, "table")["rows"]
    lasts = {item: 0 if own == "none" else int(own.split()[0]) for item, own, _ in rows}
    needs = {item: other for item, _, other in rows}

    def stops(item):
        other = needs[item]
        return lasts[item] if other == "nothing" else min(lasts[item], stops(other))

    listed = next(iter(printed.options.values()))[0]["text"].lower().split(", ")
    names = {word: item for item in lasts for word in item.lower().split() if word in listed}
    ordered = sorted(listed, key=lambda word: stops(names[word]))
    assert len({stops(names[word]) for word in listed}) == len(listed), "a tie in the order"
    return _option(printed, ", ".join(ordered).capitalize())


def _exposed_findings(printed):
    """How many findings are high or moderate: something that matters, reached by anyone."""
    rows = _block(printed, "table")["rows"]
    return sum(reach == "anyone" and holds != "neither" for _, holds, reach in rows)


CHECKS = {"s16": _cloned_rows, "s21": _first_rule, "s27": _stop_order, "s40": _exposed_findings}
