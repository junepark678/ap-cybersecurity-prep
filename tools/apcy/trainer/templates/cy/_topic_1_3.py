"""Machine checks of the hand-written topic 1.3 questions whose answer follows a printed rule.

The topic has no template, so this file's name starts with ``_``. Each check reads the printed
question and works the rule through by itself: a test of skill against a list of intruders, a rule
list from the top, access point records against the list of installed ones, and connection rows
against what a listener on the network could read.
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher

from apcy.trainer.template import plain_text


def _text(q) -> str:
    return plain_text(q.passage)


def _lists(q) -> list[list[str]]:
    return [block["items"] for block in q.passage if block["type"] == "list"]


def _label(q, label: str) -> str:
    found = [i for i, c in q.options.items() if re.match(rf"{label}\b", plain_text(c))]
    if len(found) != 1:
        raise ValueError(f"{len(found)} options are called {label!r}")
    return found[0]


def _s18(q) -> str:
    """How many of the listed intruders pass one of the printed tests of high skill."""
    test = re.search(r"high-skilled if they (.*?)\.", _text(q))[1]
    signs = []
    if "wrote a tool" in test:
        signs.append(r"Wrote their own|Wrote a |Built a new tool")
    if "changed one" in test:
        signs.append(r"\b(altered|edited|changed)\b.*\bfilter\b")
    if "nobody had recorded" in test:
        signs.append(r"Found a flaw nobody had recorded")
    (intruders,) = _lists(q)
    return str(sum(any(re.search(s, intruder) for s in signs) for intruder in intruders))


def _s21(q) -> str:
    """The first response rule that fits what the intruder did."""
    case = _text(q).split("for the director.")[-1]
    held = {
        "program": bool(re.search(r"\bwrote\b", case)),
        "altered": bool(re.search(r"\b(altered|rewrote|changed)\b", case)),
        "bought": bool(re.search(r"\bbought\b", case)) and "published" in case,
    }
    (rules,) = _lists(q)
    for number, rule in enumerate(rules, 1):
        condition = rule.partition(":")[0]
        if "program written" in condition:
            fits = held["program"] and "unrecorded" in case
        elif "altered" in condition:
            fits = held["altered"]
        elif "bought tool" in condition:
            fits = held["bought"]
        else:
            fits = condition == "Anything else"
        if fits:
            return _label(q, f"Rule {number}")
    raise ValueError("no rule fits")


def _rows(q) -> list[str]:
    (block,) = [b for b in q.passage if b["type"] == "log"]
    return [row["text"] for row in block["rows"]]


def _table(q) -> list[list[str]]:
    (block,) = [b for b in q.passage if b["type"] == "table"]
    return block["rows"]


def _numbers(found: str) -> set[str]:
    return set(re.findall(r"\d+", found))


def _s24(q) -> str:
    """The spots in order of reading, the one nearest zero first."""
    if "closer to zero is stronger" not in _text(q):
        raise ValueError("the passage no longer says which reading is stronger")
    short = {
        "parking lot bench": "bench",
        "back alley": "alley",
        "bus stop": "bus stop",
        "café across the street": "café",
    }
    spots = sorted(_table(q), key=lambda row: abs(int(row[2])))
    order = ", ".join(short[row[0]] for row in spots)
    order = order[0].upper() + order[1:]
    found = [i for i, c in q.options.items() if plain_text(c) == order]
    if len(found) != 1:
        raise ValueError(f"no option reads {order!r}")
    return found[0]


def _s27(q) -> str:
    """The row where something readable is sent through the café’s name on other hardware."""
    own, name = re.search(r"hardware number (\d+), named (\S+?)\.", _text(q)).groups()
    on_twin, found = False, []
    for number, row in enumerate(_rows(q), 1):
        words = row.split()
        if words[1] == "joined":
            on_twin = words[2] == name and words[3] != own
        elif on_twin and words[1].startswith("http://"):
            found.append(number)
    (only,) = found
    return str(only)


def _s29(q) -> str:
    """The first line of the card that the case meets."""
    case = _text(q).split("log an equipment fault.")[-1]
    held = {
        "we did not install": "usual two networks" not in case,
        "failing together": "Other devices stay" not in case,
        "recording our signal": "Nobody outside" not in case and "outside" in case,
    }
    (rules,) = _lists(q)
    for number, rule in enumerate(rules, 1):
        named = [value for name, value in held.items() if name in rule]
        if (named and all(named)) or rule.startswith("Anything else"):
            return _label(q, f"Line {number}")
    raise ValueError("no line fits")


def _s32(q) -> str:
    """Networks with the library’s name or a near copy on hardware it did not install."""
    text = _text(q)
    own = re.search(r"numbered ([\d, and]+), all named (\S+?)\.", text)
    numbers, name = _numbers(own[1]), own[2]
    close = "close copy" in text

    def copies(other: str) -> bool:
        if other == name:
            return True
        ratio = SequenceMatcher(None, other.lower(), name.lower()).ratio()
        return close and ratio > 0.9

    return str(sum(number not in numbers and copies(other) for other, number in _table(q)))


def _s36(q) -> str:
    """The first line of the card that the visit meets."""
    text = _text(q)
    case = text.split("none of the above.")[-1]
    sign = re.search(r"The sign (?:and the network both read (\S+?)\.|reads (\S+?) )", case)
    held = {
        "differs from the sign": not (sign and sign[1]),
        "travel unencrypted": "uses HTTPS" not in case,
        "site’s name alone": not re.search(r"a forum for any subject", case),
    }
    (rules,) = _lists(q)
    for rule in rules:
        label, _, condition = rule.partition(":")
        named = [value for name, value in held.items() if name in condition]
        if (named and all(named)) or "none of the above" in condition:
            found = [i for i, c in q.options.items() if plain_text(c) == label]
            return found[0]
    raise ValueError("no line fits")


def _s37(q) -> str:
    """Lookups made while the VPN was off."""
    covers = "lookups included" in _text(q)
    on, seen = False, 0
    for row in _rows(q):
        if row.endswith("VPN on"):
            on = True
        elif row.endswith("VPN off"):
            on = False
        elif " lookup " in row:
            seen += not (on and covers)
    return str(seen)


def _s39(q) -> str:
    """The row whose site is not encrypted."""
    marked = re.search(r"Sites marked (\w+) are encrypted and sites marked (\w+) are not", _text(q))
    (number,) = [n for n, row in enumerate(_rows(q), 1) if f" {marked[2]}://" in row]
    return str(number)


CHECKS = {
    "s18": _s18,
    "s21": _s21,
    "s24": _s24,
    "s27": _s27,
    "s29": _s29,
    "s32": _s32,
    "s36": _s36,
    "s37": _s37,
    "s39": _s39,
}
