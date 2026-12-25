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
    """Outputs that change what the reviewer named in the question checks."""
    checks = re.findall(
        r"[Aa] (programmer|security technician) checks each change to ([\w ]+)", _text(q)
    )
    what = dict(checks)[re.search(r"go to the (.*?)\?", plain_text(q.stem))[1]]
    signs = {
        "program code": r"\b(code|function)\b",
        "a setting": r"\b(firewall|port|folder|remote login|permission)\b",
    }
    (outputs,) = _lists(q)
    return str(sum(bool(re.search(signs[what], output)) for output in outputs))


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
        "a setting": bool(re.search(r"^(Close|Open|Turn|Block|Allow|Let|Restrict)\b", output)),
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


def _minutes(clock: str) -> int:
    hours, minutes = map(int, clock.split(":"))
    return hours * 60 + minutes


def _s29(q) -> str:
    """Events left after the hours of reading."""
    text = _text(q)
    total = int(re.search(r"log ([\d,]+) events", text)[1].replace(",", ""))
    each = int(re.search(r"can read (\d+) an hour", text)[1])
    hours = int(re.search(r"can give (\d+) hours", text)[1])
    return str(total - each * hours)


def _s36(q) -> str:
    """Minutes between the account being disabled and the copying."""
    text = _text(q)
    copying = _minutes(re.search(r"copying records at (\d\d:\d\d)", text)[1])
    alert = _minutes(re.search(r"alerts at (\d\d:\d\d)", text)[1])
    read = int(re.search(r"reads the alert (\d+) minutes later", text)[1])
    act = int(re.search(r"account (\d+) minutes after reading", text)[1])
    return str(copying - (alert + read + act))


def _s37(q) -> str:
    """The first line of the policy that the finding meets."""
    case = _text(q).split("anything else.")[-1]
    sure = int(re.search(r"(\d+)% sure", case)[1])
    stops = "only checkout computer" in case
    (lines,) = _lists(q)
    for line in lines:
        label, _, condition = line.partition(":")
        least = re.search(r"at least (\d+)% sure", condition)
        fits = not least or sure >= int(least[1])
        if "stops no one’s work" in condition:
            fits = fits and not stops
        if fits:
            starts = {
                "Block": "Block the computer",
                "Alert": "Alert the person on call",
                "Log": "Log it and do no more",
            }
            return _option(q, starts[label])
    raise ValueError("no line fits")


def _s40(q) -> str:
    """The three records in order after the fast clock is put right."""
    fast = int(re.search(r"tool’s clock runs (\d+) minutes fast", _text(q))[1])
    names = {"sign-in": "sign-in", "copying": "copying", "alert": "alert"}
    events = []
    for record, shown in _table(q):
        (name,) = [value for key, value in names.items() if key in record]
        events.append((_minutes(shown) - (fast if record.startswith("AI tool") else 0), name))
    order = ", ".join(name for _, name in sorted(events))
    return _option(q, order[0].upper() + order[1:])


def _s43(q) -> str:
    """Flags left after the shift."""
    text = _text(q)
    total = int(re.search(r"record ([\d,]+) events", text)[1].replace(",", ""))
    rate = re.search(r"flags (\d+) in every ([\d,]+)", text)
    flags = total // int(rate[2].replace(",", "")) * int(rate[1])
    each = int(re.search(r"checks (\d+) flags an hour", text)[1])
    hours = int(re.search(r"works (\d+) hours", text)[1])
    return str(max(flags - each * hours, 0))


CHECKS = {
    "s13": _s13,
    "s16": _s16,
    "s19": _s19,
    "s22": _s22,
    "s29": _s29,
    "s36": _s36,
    "s37": _s37,
    "s40": _s40,
    "s43": _s43,
}
