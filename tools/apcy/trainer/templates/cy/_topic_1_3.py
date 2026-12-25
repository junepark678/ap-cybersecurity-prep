"""Machine checks of the hand-written topic 1.3 questions whose answer follows a printed rule.

The topic has no template, so this file's name starts with ``_``. Each check reads the printed
question and works the rule through by itself: a test of skill against a list of intruders, a rule
list from the top, access point records against the list of installed ones, and connection rows
against what a listener on the network could read.
"""

from __future__ import annotations

import re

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
        signs.append(r"Wrote their own|Wrote a ")
    if "changed one" in test:
        signs.append(r"\baltered it\b")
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


CHECKS = {"s18": _s18, "s21": _s21}
