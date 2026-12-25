"""Machine checks of the hand-written topic 1.1 questions whose answer follows a printed rule.

The topic has no template, so this file's name starts with ``_``. Each check reads the printed
question and works the rule through by itself: a rating or score rule against the message, a rule
list from the top against the request, a table of accounts against what was given away, and a set
of times against a clock that runs fast.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text


def _lists(q) -> list[list[str]]:
    return [block["items"] for block in q.passage if block["type"] == "list"]


def _text(q) -> str:
    return plain_text(q.passage)


def _option(q, pattern: str) -> str:
    """The one option whose text matches."""
    found = [i for i, content in q.options.items() if re.search(pattern, plain_text(content))]
    if len(found) != 1:
        raise ValueError(f"{len(found)} options match {pattern!r}")
    return found[0]


def _s18(q) -> str:
    """Red before amber before green, read from what the quoted message holds."""
    message = re.findall(r"“([^”]*)”", _text(q))[-1]
    if re.search(r"\b(password|code)\b", message):
        colour = "Red"
    elif re.search(r"\.example/|attached|date of birth|address", message):
        colour = "Amber"
    else:
        colour = "Green"
    return _option(q, rf"^{colour}\b")


def _rule(rules: list[str], fits) -> str:
    """The number of the first rule that fits; the last rule fits anything."""
    for number, rule in enumerate(rules[:-1], 1):
        if fits(rule):
            return str(number)
    return str(len(rules))


def _s19(q) -> str:
    (rules,) = _lists(q)
    message = _text(q).rsplit("A message", 1)[1]
    subject = re.search(r"subject “([^”]*)”", message)[1]

    def fits(rule: str) -> bool:
        if ".exe" in rule:
            return ".exe" in message
        if found := re.search(r"from (@[\w.]+\w)", rule):
            return "outside address" not in message and found[1] in message
        word = re.search(r"mail with (\w+) in the subject", rule)[1]
        return word in subject

    return _option(q, rf"^Rule {_rule(rules, fits)}\b")


def _s29(q) -> str:
    (rules,) = _lists(q)
    (link,) = [block["text"] for block in q.passage if block["type"] == "code"]
    host, _, path = link.partition("/")

    def fits(rule: str) -> bool:
        if found := re.search(r"addresses at ([\w.-]+\w)\.$", rule):
            return host == found[1]
        if found := re.search(r"addresses ending in (\.\w+)", rule):
            return host.endswith(found[1])
        return path.endswith(re.search(r"downloads ending in (\.\w+)", rule)[1])

    return _option(q, rf"^Rule {_rule(rules, fits)}\b")


def _s40(q) -> str:
    (rules,) = _lists(q)
    message = _text(q).rsplit("A stranger", 1)[1]
    inside = "account" in message  # a taken-over account sends from the shop's own address

    def fits(rule: str) -> bool:
        if ".exe" in rule:
            return not inside and ".exe" in message
        if "from @" in rule:
            return inside
        return "link to" in message

    return _option(q, rf"^Rule {_rule(rules, fits)}\b")


def _s30(q) -> str:
    message = re.findall(r"“([^”]*)”", _text(q))[-1]
    marks = {
        "password or a code": r"\b(password|code)\b",
        "a link or a file": r"\.example/|attached",
        "threatens a bad result": r"\bcanceled\b",
        "sets a time limit": r"\btonight\b",
    }
    total = 0
    for rule in _lists(q)[0]:
        points = int(rule.split()[0])
        (pattern,) = [marks[name] for name in marks if name in rule]
        total += points if re.search(pattern, message) else 0
    return str(total)


def _s39(q) -> str:
    (table,) = [block for block in q.passage if block["type"] == "table"]
    rows = {row[0]: row[1:] for row in table["rows"]}
    needs, money = rows[re.search(r"the (\w+) account", plain_text(q.stem))[1].capitalize()]
    told = _text(q).rsplit("A worker", 1)[1]
    given = set()
    if "password both accounts share" in told:
        given.add("password")
    if re.search(r"code just texted for the (\w+)", told)[1] == "refunds":
        given.add("code")
    likelihood = "High" if set(needs.split(", ")) <= given else "Low"
    impact = "High" if money == "yes" else "Low"
    return _option(q, rf"^{likelihood} likelihood, {impact.lower()} impact")


def _s41(q) -> str:
    fast = int(re.search(r"runs (\d+) minutes fast", _text(q))[1])
    (log,) = [block for block in q.passage if block["type"] == "log"]
    events = []
    for line in log["rows"]:
        source, clock, rest = line["text"].split(None, 2)
        hours, minutes = map(int, clock.split(":"))
        name = "Delivery" if "delivered" in rest else "opening" if "opened" in rest else "sign-in"
        events.append((hours * 60 + minutes - (fast if source == "desk" else 0), name))
    order = ", ".join(name for _, name in sorted(events))
    order = order[0].upper() + order[1:]
    return _option(q, rf"(?i)^{order}$")


CHECKS = {
    "s18": _s18,
    "s19": _s19,
    "s29": _s29,
    "s30": _s30,
    "s39": _s39,
    "s40": _s40,
    "s41": _s41,
}
