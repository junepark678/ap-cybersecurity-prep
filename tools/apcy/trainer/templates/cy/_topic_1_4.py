"""Machine checks of the hand-written topic 1.4 questions whose answer follows a printed rule.

The topic has no template, so this file's name starts with ``_``. Each check reads the printed
question and works it through by itself: tables of where facts are held or what an account asks
for, dated records, and rule lists read from the top.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text


def _text(q) -> str:
    return plain_text(q.passage)


def _lists(q) -> list[list[str]]:
    return [block["items"] for block in q.passage if block["type"] == "list"]


def _table(q) -> list[list[str]]:
    (block,) = [b for b in q.passage if b["type"] == "table"]
    return block["rows"]


def _option(q, text: str) -> str:
    found = [i for i, c in q.options.items() if plain_text(c) == text]
    if len(found) != 1:
        raise ValueError(f"{len(found)} options read {text!r}")
    return found[0]


def _s17(q) -> str:
    """How many details sit where anyone can read them."""
    if "what anyone on the internet can read" not in _text(q):
        raise ValueError("the passage no longer says what the tool gathers")
    return str(sum(bool(re.search(r"\b(public|open)\b", where)) for _, where in _table(q)))


def _s22(q) -> str:
    """The three records in date order."""
    (records,) = _lists(q)
    names = {
        "a caller with": "copied-voice call",
        "a tool reads": "staff look-up",
        "a “survey” caller": "voice sample",
    }
    dated = []
    for record in records:
        day = int(re.match(r"June (\d+):", record)[1])
        (name,) = [name for opening, name in names.items() if opening in record]
        dated.append((day, name))
    order = ", ".join(name for _, name in sorted(dated))
    return _option(q, order[0].upper() + order[1:])


def _label(q, label: str) -> str:
    return _option(q, label)


def _s23(q) -> str:
    """The first rule of the list that the event meets."""
    case = _text(q).split("correct what is wrong.")[-1]
    held = {
        "voice or face": bool(re.search(r"\b(voice|video|face)\b", case)),
        "written message": bool(re.search(r"\b(email|text message|message)\b", case)),
        "private detail": bool(re.search(r"\b(address|number|record)\b", case)),
    }
    (rules,) = _lists(q)
    for number, rule in enumerate(rules, 1):
        named = [value for name, value in held.items() if name in rule]
        if (named and all(named)) or rule.startswith("Anything else"):
            return _label(q, f"Rule {number}")
    raise ValueError("no rule fits")


def _s30(q) -> str:
    """Drafts that hold a kind of thing the club's rule keeps out."""
    rule = _text(q).split("A helper wants")[0]
    kinds = {
        "named person": r"\bnamed\b",
        "password": r"\bpassword\b",
        "code": r"\bcode\b",
        "card number": r"\bcard number\b",
    }
    wanted = [pattern for name, pattern in kinds.items() if name in rule]
    return str(sum(any(re.search(w, held) for w in wanted) for _, held in _table(q)))


def _s32(q) -> str:
    """Accounts whose every item the adversary has."""
    start = _text(q).split("These accounts")[0]
    have = {"voice match"} if re.search(r"a copy of a [\w ]+’s voice", start) else set()
    if "birth date on an open profile" in start:
        have.add("birth date")
    return str(sum(set(needs.split(", then ")) <= have for _, needs in _table(q)))


def _s38(q) -> str:
    """The first of the family's rules that the call meets."""
    case = _text(q).split("nothing of value is asked.")[-1]
    asked = bool(re.search(r"asks for \$|asks for a code", case))
    right = "gives the right word" in case
    travelled = re.search(r"\b(typed|wrote|sent|texted) (the|the family’s) word", case)
    written = bool(travelled) and "agreed a new one" not in case
    (rules,) = _lists(q)
    for rule in rules:
        label, _, condition = rule.partition(":")
        if "wrong or missing" in condition:
            fits = asked and not right
        elif "written or sent" in condition:
            fits = right and written
        elif "the word is right" in condition:
            fits = asked and right
        else:
            fits = "nothing of value" in condition
        if fits:
            return _option(q, label)
    raise ValueError("no rule fits")


def _s39(q) -> str:
    """The rating on the first of the optician's lines that the draft meets."""
    draft = re.search(r"The draft reads: “(.*?)”", _text(q))[1]
    named = bool(re.search(r"\b(Mr|Mrs|Ms)\.", draft))
    details = bool(re.search(r"\$|\bowes\b|\btest\b|\bprescription\b", draft))
    secret = bool(re.search(r"\b(password|card number)\b", draft))
    (rules,) = _lists(q)
    for rule in rules:
        if "password or card number" in rule:
            fits = secret
        elif "names a person" in rule:
            fits = named and details
        elif "already public" in rule:
            fits = not named and not secret and not details
        else:
            fits = "anything else" in rule
        if fits:
            return _label(q, rule.partition(":")[0])
    raise ValueError("no line fits")


CHECKS = {
    "s17": _s17,
    "s22": _s22,
    "s23": _s23,
    "s30": _s30,
    "s32": _s32,
    "s38": _s38,
    "s39": _s39,
}
