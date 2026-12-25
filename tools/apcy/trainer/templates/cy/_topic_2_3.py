"""Checks for the hand-written cy-2-3 questions whose key follows from what is printed."""

from __future__ import annotations

import re


def _block(printed, kind):
    return next(block for block in printed.passage if block["type"] == kind)


def _option(printed, text):
    """The id of the option that reads `text`."""
    return next(key for key, content in printed.options.items() if content[0]["text"] == text)


def _runs_out_first(printed):
    """The station whose battery, at its own load, ends before the generator starts."""
    wait = int(re.search(r"takes (\d+) minutes", printed.passage[0]["text"]).group(1))
    short = []
    for station, times, draws in _block(printed, "table")["rows"]:
        full, half = map(int, re.findall(r"\d+", times))
        if (full if draws == "full load" else half) < wait:
            short.append(station)
    (station,) = short
    return _option(printed, station)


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


CHECKS = {"s32": _runs_out_first, "s35": _first_rule}
