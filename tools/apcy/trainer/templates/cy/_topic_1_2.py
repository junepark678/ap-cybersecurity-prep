"""Machine checks of the hand-written topic 1.2 questions whose answer follows a printed rule.

The topic has no template, so this file's name starts with ``_``. Each check reads the printed
question and works the rule through by itself: an alarm or rating rule against the sign-in rows,
a rule list from the top, and a table or set of facts against what a tool or a plan asks about.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text

_COUNTS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


def _text(q) -> str:
    return plain_text(q.passage)


def _lists(q) -> list[list[str]]:
    return [block["items"] for block in q.passage if block["type"] == "list"]


def _rows(q) -> list[tuple[int, str, str, str]]:
    """Sign-in rows as (seconds, account, result, source)."""
    (block,) = [b for b in q.passage if b["type"] == "log"]
    rows = []
    for row in block["rows"]:
        clock, account, result, source = row["text"].split()
        hours, minutes, seconds = map(int, clock.split(":"))
        rows.append((hours * 3600 + minutes * 60 + seconds, account, result, source))
    return rows


def _listed(q) -> set[str]:
    found = re.search(r"listed (?:staff )?devices are ([^.]*?)\.(?:\s|$)", _text(q))
    return set(re.findall(r"[a-z0-9]+-[a-z0-9]+", found[1]))


def _label(q, label: str) -> str:
    found = [i for i, c in q.options.items() if re.match(rf"{label}\b", plain_text(c))]
    if len(found) != 1:
        raise ValueError(f"{len(found)} options are called {label!r}")
    return found[0]


def _burst(rows, source: str, at: int, window: int) -> int:
    return sum(r[2] == "FAIL" and r[3] == source and 0 <= at - r[0] <= window for r in rows)


def _s14(q) -> str:
    """The first row that completes the printed count of failures within the printed window."""
    rule = re.search(r"makes (\w+) failures from one device within (\w+) minute", _text(q))
    count, window = _COUNTS[rule[1]], _COUNTS[rule[2]] * 60
    rows = _rows(q)
    for number, (at, _, result, source) in enumerate(rows, 1):
        if result == "FAIL" and _burst(rows, source, at, window) >= count:
            return str(number)
    raise ValueError("no row raises the alarm")


def _s17(q) -> str:
    """The first rule of the printed list whose condition the rows meet."""
    rows, listed = _rows(q), _listed(q)
    fails = [r for r in rows if r[2] == "FAIL"]
    (rules,) = _lists(q)
    for number, rule in enumerate(rules, 1):
        condition = rule.partition(":")[0].lower()
        wanted = "listed" if re.search(r"\ba listed\b", condition) else None
        wanted = "unlisted" if "unlisted" in condition else wanted
        hits = [r for r in rows if wanted is None or (r[3] in listed) == (wanted == "listed")]
        if many := re.match(r"(\w+) or more failures within a minute", condition):
            fits = any(_burst(hits, r[3], r[0], 60) >= _COUNTS[many[1]] for r in hits)
        elif condition.startswith("a success"):
            fits = any(r[2] == "OK" for r in hits)
        elif condition.startswith("failures"):
            fits = bool(hits) and all(r[2] == "FAIL" for r in hits)
        elif condition.startswith("any other failure"):
            fits = bool(fails)
        else:
            raise ValueError(f"unread rule {condition!r}")
        if fits:
            return _label(q, f"Rule {number}")
    raise ValueError("no rule fits")


def _s21(q) -> str:
    """The first line of the printed scheme that the rows meet."""
    rows, listed = _rows(q), _listed(q)
    unlisted = [(n, r) for n, r in enumerate(rows) if r[3] not in listed]

    def failed_before(n, r):
        return any(x[2] == "FAIL" and x[3] == r[3] and x[1] == r[1] for x in rows[:n])

    successes = [(n, r) for n, r in unlisted if r[2] == "OK"]
    (lines,) = _lists(q)
    for line in lines:
        label, _, condition = line.partition(":")
        if "just failed" in condition:
            fits = any(failed_before(n, r) for n, r in successes)
        elif "got no success" in condition:
            won = {r[3] for _, r in successes}
            fits = any(r[2] == "FAIL" and r[3] not in won for _, r in unlisted)
        elif "no failure before" in condition:
            fits = any(not failed_before(n, r) for n, r in successes)
        else:
            fits = "anything else" in condition
        if fits:
            return _label(q, label)
    raise ValueError("no line fits")


def _s22(q) -> str:
    """The first rating whose printed conditions all hold for the account described."""
    facts = _text(q).split("Low: a code is asked.")[-1]
    held = {
        "leaked list": "on no leaked list" not in facts,
        "shared with another account": "used nowhere else" not in facts,
        "no sign-in code is asked": "asks for no code" in facts,
        "no code is asked": "asks for no code" in facts,
        "a code is asked": "asks for no code" not in facts,
    }
    (lines,) = _lists(q)
    for line in lines:
        label, _, condition = line.partition(":")
        named = [value for name, value in held.items() if name in condition]
        if named and all(named):
            return _label(q, label)
    raise ValueError("no rating fits")


def _tables(q) -> list[list[list[str]]]:
    return [block["rows"] for block in q.passage if block["type"] == "table"]


def _s24(q) -> str:
    """Count the names the printed rule takes, times the years it takes."""
    rule = _text(q).split("Research turns up")[0]
    kinds = [rows for rows in _tables(q)][0]
    names = [
        found
        for found, what in kinds
        if what.startswith("the owner’s ")
        and re.search(rf"\b{what.split()[-1].replace('dog', 'pet').replace('cat', 'pet')}\b", rule)
    ]
    years = []
    for found, what in kinds:
        if "owner married" in what and "wedding" in rule:
            years.append(found)
        if re.search(r"Theo was born", what) and "child’s birth" in rule:
            years.append(found)
    return str(len(names) * len(years))


def _s30(q) -> str:
    """The person whose own line of the page holds both pieces of their password."""
    page, passwords = _tables(q)
    shown = {who: (pet.split()[-1], year) for who, pet, year in page}
    found = [who for who, password in passwords if password.rstrip("!") == "".join(shown[who])]
    if len(found) != 1:
        raise ValueError(f"{len(found)} passwords are on show")
    return _label(q, found[0])


def _s31(q) -> str:
    """The accounts in the order of the first stage that holds each password."""
    plan = re.search(r"stages in turn: (.*?)\.(?:\s|$)", _text(q))[1].split("; ")
    stages = []
    for stage in plan:
        if "common" in stage:
            stages.append(lambda password: "very common" in password)
        elif "leaked" in stage:
            stages.append(lambda password: "forum" in password)
        elif "pet names" in stage:
            stages.append(lambda password: "dog, born" in password)
        else:
            longest = _COUNTS[re.search(r"up to (\w+) characters", stage)[1]]
            stages.append(
                lambda password, longest=longest: (
                    len(password.split()[0]) <= longest and "random" in password
                )
            )
    (rows,) = _tables(q)
    falls = {}
    for account, password in rows:
        holding = [n for n, holds in enumerate(stages) if holds(password)]
        if holding:
            falls[account] = holding[0]
    order = ", ".join(sorted(falls, key=falls.get))
    found = [i for i, c in q.options.items() if plain_text(c) == order]
    if len(found) != 1:
        raise ValueError(f"no option reads {order!r}")
    return found[0]


def _s36(q) -> str:
    """The first rule of the printed list that fits the password asked for."""
    asked = re.search(r"The user (\w+) asks for (\S+?)\.", _text(q))
    user, password = asked[1], asked[2]
    reused = "they have it on no login at the garage" not in _text(q)
    (rules,) = _lists(q)
    for rule in rules:
        if short := re.search(r"fewer than (\d+) characters", rule):
            fits = len(password) < int(short[1])
        elif name := re.search(r"garage’s name, (\w+)", rule):
            fits = name[1].lower() in password.lower()
        elif "own username" in rule:
            fits = user in password.lower()
        elif "another login" in rule:
            fits = reused
        else:
            fits = rule.startswith("Otherwise")
        if fits:
            return _label(q, f"Rule {rules.index(rule) + 1}")
    raise ValueError("no rule fits")


def _s40(q) -> str:
    """How many passwords are the leaked one, give or take a case, a digit or an added symbol."""
    leaked = re.search(r"The password (\S+) has turned up", _text(q))[1]
    allowed = re.search(r"that one, or that one with (.*?) changed", _text(q))[1]

    def related(password):
        if password == leaked:
            return True
        if "symbol" in allowed:
            password = password.rstrip("!?.#$")
        if "case" in allowed:
            password, base = password.lower(), leaked.lower()
        else:
            base = leaked
        if len(password) != len(base):
            return False
        differ = [(a, b) for a, b in zip(password, base, strict=True) if a != b]
        digit = "digit" in allowed and len(differ) == 1 and all(c.isdigit() for c in differ[0])
        return not differ or digit

    (rows,) = _tables(q)
    return str(sum(related(password) for _, password in rows))


CHECKS = {
    "s14": _s14,
    "s17": _s17,
    "s21": _s21,
    "s22": _s22,
    "s24": _s24,
    "s30": _s30,
    "s31": _s31,
    "s36": _s36,
    "s40": _s40,
}
