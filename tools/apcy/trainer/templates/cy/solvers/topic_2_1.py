"""The printed rating rule and tables read back into numbers, and every option judged on its own.

A rating is looked up by the words of a row, a yearly loss is money over a span of years, and a
fix or a change is tried on each option in turn.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re
from fractions import Fraction

from apcy.trainer.template import Printed, plain_text

RANK = {"Low": 1, "Moderate": 2, "High": 3}
LIKELIHOOD = ("Unlikely", "Possible", "Likely")
IMPACT = ("Minor", "Substantial", "Severe")
WORD = "(Low|Moderate|High)"
LINE = re.compile(rf"(Unlikely|Possible|Likely): minor {WORD}, substantial {WORD}, severe {WORD}")
LEFT = {"half as often": Fraction(1, 2), "half the cost": Fraction(1, 2), "stops it": 0}


def _match(pattern: str, text: str) -> re.Match:
    found = re.fullmatch(pattern, text)
    if not found:
        raise ValueError(f"cannot read: {text!r}")
    return found


def _paragraphs(q: Printed) -> list[str]:
    return [block["text"] for block in q.stem if block["type"] == "paragraph"]


def _tables(q: Printed, *headers: tuple[str, ...]) -> list[dict[str, list[str]]]:
    """Each table as name to the other cells, in the order of the headers expected."""
    tables = [block for block in q.stem if block["type"] == "table"]
    if [tuple(t["columns"]) for t in tables] != list(headers):
        raise ValueError("unexpected tables")
    found = []
    for block in tables:
        rows = {name: cells for name, *cells in block["rows"]}
        if len(rows) != len(block["rows"]):
            raise ValueError("a risk is listed twice")
        found.append(rows)
    return found


def _rule(q: Printed) -> dict[tuple[str, str], int]:
    (lines,) = [block["items"] for block in q.stem if block["type"] == "list"]
    rule = {}
    for line in lines:
        likelihood, *ratings = _match(LINE.pattern, line).groups()
        for impact, rating in zip(IMPACT, ratings):
            rule[likelihood, impact] = RANK[rating]
    if len(lines) != 3 or len(rule) != 9:
        raise ValueError("the rule needs one line for each likelihood")
    for likelihood in LIKELIHOOD:
        row = [rule[likelihood, impact] for impact in IMPACT]
        if row != sorted(row):
            raise ValueError("more impact must not lower a rating")
    for impact in IMPACT:
        column = [rule[likelihood, impact] for likelihood in LIKELIHOOD]
        if column != sorted(column):
            raise ValueError("more likelihood must not lower a rating")
    return rule


def _rated(q: Printed) -> tuple[dict, dict[str, tuple[str, str]]]:
    rule = _rule(q)
    (rows,) = _tables(q, ("Risk", "Likelihood", "Impact"))
    cells = {name: (likelihood, impact) for name, (likelihood, impact) in rows.items()}
    if any(cell not in rule for cell in cells.values()):
        raise ValueError("a row has words the rule does not use")
    return rule, cells


def _money(text: str) -> int:
    return int(_match(r"\$(\d{1,3}(?:,\d{3})*)", text)[1].replace(",", ""))


def _yearly(often: str, cost: str) -> Fraction:
    count, years = _match(r"(\d+)(?: a year| in (\d+) years)", often).groups()
    return Fraction(int(count), int(years or 1)) * _money(cost)


def _options(q: Printed) -> list[tuple[str, str]]:
    return [(identifier, plain_text(content)) for identifier, content in q.options]


def _single(q: Printed, name: str) -> list[str]:
    return [identifier for identifier, words in _options(q) if words == name]


def _highest(values: dict) -> str | None:
    ranked = sorted(values, key=values.get, reverse=True)
    return ranked[0] if values[ranked[0]] > values[ranked[1]] else None


def risk(q: Printed) -> list[str] | Fraction:
    *before, question = _paragraphs(q)
    (intro,) = before
    if found := re.fullmatch(r"Which risk does this rule rate (High|Low)\?", question):
        _match(r".+ rates its risks with this rule, by likelihood and then impact\.", intro)
        rule, cells = _rated(q)
        names = [name for name, cell in cells.items() if rule[cell] == RANK[found[1]]]
        return [i for i, words in _options(q) if words in names] if len(names) == 1 else []
    if question == "Which list runs from the highest rating to the lowest?":
        _match(r".+ rates its risks with this rule, by likelihood and then impact\.", intro)
        rule, cells = _rated(q)
        by_word = {name.lower(): rule[cell] for name, cell in cells.items()}
        right = []
        for identifier, words in _options(q):
            ratings = [by_word[name.lower()] for name in words.split(", ")]
            descending = sorted(set(by_word.values()), reverse=True)
            if len(ratings) == len(by_word) and ratings == descending:
                right.append(identifier)
        return right
    if question == "What is the expected yearly loss from this risk, in dollars?":
        _match(r".+ estimates one risk\.", intro)
        (rows,) = _tables(q, ("Risk", "How often", "Cost each time"))
        (cells,) = rows.values()
        return _yearly(*cells)
    if question == "Which risk has the largest expected yearly loss?":
        _match(r".+ estimates four risks\.", intro)
        (rows,) = _tables(q, ("Risk", "How often", "Cost each time"))
        name = _highest({name: _yearly(*cells) for name, cells in rows.items()})
        return _single(q, name)
    if question == "Which fix, if any, leaves the business furthest ahead over a year?":
        _match(r".+ can buy one fix\.", intro)
        risks, fixes = _tables(
            q,
            ("Risk", "How often", "Cost each time"),
            ("Fix for", "Price a year", "Effect on risk"),
        )
        if set(risks) != set(fixes):
            raise ValueError("each risk has one fix")
        net = {}
        for name, (price, effect) in fixes.items():
            loss = _yearly(*risks[name])
            net[name] = loss - loss * LEFT[effect] - _money(price)
        right = []
        for identifier, words in _options(q):
            if words == "No fix here pays for itself":
                if all(value < 0 for value in net.values()):
                    right.append(identifier)
                continue
            fix = _match(r"The (.+) fix", words)[1]
            (name,) = [name for name in net if name.lower() == fix]
            if net[name] > 0 and all(net[name] > net[other] for other in net if other != name):
                right.append(identifier)
        return right
    if question == "Which change, if any, lowers the rating of the risk it names?":
        _match(r".+ rates its risks with this rule, by likelihood and then impact\.", intro)
        rule, cells = _rated(q)
        claims = {}
        for identifier, words in _options(q):
            if words == "No change here lowers a rating":
                claims[identifier] = None
                continue
            name, factor = _match(r"(.+): one step less (likely|severe)", words).groups()
            likelihood, impact = cells[name]
            if factor == "likely":
                step = LIKELIHOOD.index(likelihood) - 1, impact
                lower = (LIKELIHOOD[step[0]], step[1]) if step[0] >= 0 else None
            else:
                step = IMPACT.index(impact) - 1
                lower = (likelihood, IMPACT[step]) if step >= 0 else None
            if lower is None:
                raise ValueError(f"{name} has no lower step")
            claims[identifier] = rule[lower] < rule[cells[name]]
        works = [identifier for identifier, lowers in claims.items() if lowers]
        if works:
            return works
        return [identifier for identifier, lowers in claims.items() if lowers is None]
    raise ValueError(f"unknown question: {question}")
