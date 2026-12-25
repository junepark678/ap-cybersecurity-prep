"""Machine checks of the hand-written topic 1.5 questions whose answer follows a printed rule.

The topic has no template, so this file's name starts with ``_``. Each check reads the printed
question and works it through by itself: lists of AI output against who checks what, sign-in
records against a drafted rule, tables of rights and times, and policies read from the top.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text

_COUNTS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "ten": 10}


def _text(q) -> str:
    return plain_text(q.passage)


def _lists(q) -> list[list[str]]:
    return [block["items"] for block in q.passage if block["type"] == "list"]


def _table(q) -> list[list[str]]:
    (block,) = [b for b in q.passage if b["type"] == "table"]
    return block["rows"]


def _rows(q) -> list[str]:
    (block,) = [b for b in q.passage if b["type"] == "log"]
    return [row["text"] for row in block["rows"]]


def _option(q, text: str) -> str:
    found = [i for i, c in q.options.items() if plain_text(c) == text]
    if len(found) != 1:
        raise ValueError(f"{len(found)} options read {text!r}")
    return found[0]


def _s13(q) -> str:
    """Outputs that change what the printed reviewer checks."""
    what = re.search(r"A programmer checks each proposed change to (.*?)\.", _text(q))[1]
    if what != "program code":
        raise ValueError(f"unread duty {what!r}")
    (outputs,) = _lists(q)
    return str(sum(bool(re.search(r"\b(code|function)\b", output)) for output in outputs))


def _s16(q) -> str:
    """The first row that completes the drafted count of accounts within its window."""
    rule = re.search(r"signed in to (\w+) different accounts within (\w+) minutes", _text(q))
    count, window = _COUNTS[rule[1]], _COUNTS[rule[2]]
    rows = []
    for row in _rows(q):
        clock, account, result, device = row.split()
        hours, minutes = map(int, clock.split(":"))
        rows.append((hours * 60 + minutes, account, result, device))
    for number, (at, _, _, device) in enumerate(rows, 1):
        accounts = {r[1] for r in rows[:number] if r[3] == device and at - r[0] <= window}
        if len(accounts) >= count:
            return str(number)
    raise ValueError("the rule raises no alert")


def _s19(q) -> str:
    """The first rule of the list that the output meets."""
    output = re.search(r"The output reads: “(.*?)”", _text(q))[1]
    held = {
        "program code": bool(re.search(r"\b(code|function)\b", output)),
        "a setting": bool(re.search(r"^(Close|Open|Turn|Block|Allow|Let)\b", output)),
        "raises an alert": bool(re.search(r"\b(Alert|alert when)\b", output)),
    }
    (rules,) = _lists(q)
    for number, rule in enumerate(rules, 1):
        named = [value for name, value in held.items() if name in rule]
        if (named and all(named)) or rule.startswith("Anything else"):
            return _option(q, f"Rule {number}")
    raise ValueError("no rule fits")


def _s22(q) -> str:
    """People whose proposed folders miss one that the job needs."""
    def folders(cell):
        return {part.strip() for part in cell.split(",")}

    return str(sum(bool(folders(need) - folders(get)) for _, need, get in _table(q)))


CHECKS = {"s13": _s13, "s16": _s16, "s19": _s19, "s22": _s22}
