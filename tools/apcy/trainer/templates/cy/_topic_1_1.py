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
    """The first colour of the printed rule that names something the quoted message holds."""
    message = re.findall(r"“([^”]*)”", _text(q))[-1]
    held = {
        "password": re.search(r"\bpassword\b", message),
        "code": re.search(r"\bcode\b", message),
        "link": re.search(r"\.example/", message),
        "file": re.search(r"attached", message),
        "personal detail": re.search(r"date of birth|home address|phone number", message),
    }
    (rules,) = _lists(q)
    for rule in rules:
        colour, _, what = rule.partition(":")
        # "not red, but ..." names an earlier colour, which has already been tried
        what = re.sub(r"not \w+, but", "", what)
        named = [name for name in held if re.search(rf"\b{name}\b", what)]
        if any(held[name] for name in named) or "none of these" in what:
            return _option(q, rf"^{colour}\b")
    raise ValueError("no colour fits")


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
    inside = "@hollowreed.test account" in message  # the shop's own address

    def fits(rule: str) -> bool:
        if ".exe" in rule:
            return not inside and ".exe" in message
        if "from @" in rule:
            return inside
        return "link to" in message

    for number, rule in enumerate(rules, 1):
        if fits(rule):
            return _option(q, rf"^Rule {number}\b")
    return _option(q, r"^No rule fits")


def _s30(q) -> str:
    message = re.findall(r"“([^”]*)”", _text(q))[-1]
    marks = {
        "password or a code": r"\b(password|code)\b",
        "a link or a file": r"\.example/|attached",
        "threatens a bad result": r"\b(cancel\w*|suspend\w*|lose|lost|dropped|blocked|closed)\b",
        "sets a time limit": r"\b(tonight|today|now|noon|midnight|minutes?|hours?)\b",
    }
    total = 0
    for rule in _lists(q)[0]:
        points = int(rule.split()[0])
        (pattern,) = [marks[name] for name in marks if name in rule]
        total += points if re.search(pattern, message, re.IGNORECASE) else 0
    return str(total)


def _s39(q) -> str:
    (table,) = [block for block in q.passage if block["type"] == "table"]
    rows = {row[0]: row[1:] for row in table["rows"]}
    asked = re.search(r"the (\w+) account", plain_text(q.stem))[1]
    needs, money = rows[asked.capitalize()]
    told = _text(q).rsplit("A worker", 1)[1]
    given = set()
    if "password both accounts share" in told:
        given.add("password")
    if re.search(r"code just texted for the (\w+)", told)[1] == asked:
        given.add("code")
    likelihood = "High" if set(needs.split(", ")) <= given else "Low"
    impact = "High" if money == "yes" else "Low"
    return _option(q, rf"^{likelihood} likelihood, {impact.lower()} impact")


def _s41(q) -> str:
    wrong = re.search(r"runs (\d+) minutes (fast|slow)", _text(q))
    ahead = int(wrong[1]) if wrong[2] == "fast" else -int(wrong[1])
    (log,) = [block for block in q.passage if block["type"] == "log"]
    events = []
    for line in log["rows"]:
        source, clock, rest = line["text"].split(None, 2)
        hours, minutes = map(int, clock.split(":"))
        name = "Delivery" if "delivered" in rest else "opening" if "opened" in rest else "sign-in"
        events.append((hours * 60 + minutes - (ahead if source == "desk" else 0), name))
    order = ", ".join(name for _, name in sorted(events))
    order = order[0].upper() + order[1:]
    return _option(q, rf"(?i)^{order}$")


def _s21(q) -> str:
    """Each event can come only after the one it needs; the code's place is read from the page."""
    if "texts a code once the right password has been entered" not in _text(q):
        raise ValueError("another rule for sending the code")
    (events,) = _lists(q)
    steps = [
        "types their password",
        "enters that password",
        "texts the assistant",
        "reads a texted",
    ]
    order = []
    for words in steps:
        (number,) = [n for n, event in enumerate(events, 1) if words in event]
        order.append(str(number))
    return _option(q, rf"^{', '.join(order)}$")


def _s33(q) -> str:
    """Click rates, so that groups of different sizes can be compared."""
    (table,) = [block for block in q.passage if block["type"] == "table"]
    rate = {row[0]: int(row[2]) / int(row[1]) for row in table["rows"]}
    threat = rate["Threat added"] > rate["Plain notice"]
    deadline = rate["Deadline added"] > rate["Plain notice"]
    if threat and deadline:
        pattern = r"^Each kind"
    elif threat:
        pattern = r"^The threat raised"
    elif deadline:
        pattern = r"^The deadline raised"
    else:
        pattern = r"^Neither"
    return _option(q, pattern)


def _s37(q) -> str:
    """What comes from outside with a link that dies before the hold ends."""
    text = _text(q)
    if "for one hour" not in text or "outside email" not in text:
        raise ValueError("another hold")
    minutes = {"a day": 1440, "a week": 10080}

    def life(kind: str) -> int:
        span = re.search(rf"{kind} links that work for (a day|a week|\d+ minutes)", text)[1]
        return minutes.get(span) or int(span.split()[0])

    broken = []
    if life("reset") < 60:
        broken.append(r"^Password resets")
    if life("order") < 60:
        broken.append(r"^The order links")
    if "notice with no link" not in text:
        broken.append(r"notice")
    (pattern,) = broken
    return _option(q, pattern)


CHECKS = {
    "s18": _s18,
    "s19": _s19,
    "s21": _s21,
    "s29": _s29,
    "s30": _s30,
    "s33": _s33,
    "s37": _s37,
    "s39": _s39,
    "s40": _s40,
    "s41": _s41,
}
