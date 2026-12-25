"""Machine checks of the hand-written Intermediate Value Theorem questions.

The strand has no template, so this file's name starts with ``_``: the engine takes every other
module here for a template. Each check reads the printed question, what it asks included, and finds
the answer from the values at the ends or in the table. That is the theorem's own test, so it
shows what is guaranteed for a function taken to be continuous, as the question says it is.
"""

from __future__ import annotations

import re
from fractions import Fraction

from apcy.trainer import mathread
from apcy.trainer.template import formulas, plain_text


def _table(q) -> dict[str, list[Fraction]]:
    """The rows of a sideways table, its x row first."""
    (table,) = [block for block in q.stem if block["type"] == "table"]
    rows = {"x": [Fraction(cell) for cell in table["columns"][1:]]}
    for row in table["rows"]:
        rows[re.fullmatch(r"\\\((\w)\(x\)\\\)", row[0])[1]] = [Fraction(c) for c in row[1:]]
    return rows


def _asked(q, pattern: str) -> re.Match:
    found = re.search(pattern, plain_text([q.stem[-1]]))
    if found is None:
        raise ValueError("another question")
    return found


def _ends(q) -> list[tuple[int, str]]:
    """Each "f(a) = value" the stem states, with the value as printed."""
    return [
        (int(a), value)
        for a, value in re.findall(
            r"[fg]\((\d+)\) = ([-\d ]*[k\d](?: [-+] \d+)?)", plain_text(q.stem[:1])
        )
    ]


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _least(differences: list[Fraction]) -> int:
    """Solutions a continuous function with these values must have: rows at 0 and sign changes."""
    zeros = sum(value == 0 for value in differences)
    changes = sum(a * b < 0 for a, b in zip(differences, differences[1:]))
    return zeros + changes


def _s03(q) -> str:
    level = int(_asked(q, r"guarantee a solution of \\\(f\(x\) = (-?\d+)\\\)")[1])
    rows = _table(q)
    value = dict(zip(rows["x"], rows["f"]))
    right = []
    for identifier, content in q.options.items():
        a, b = (Fraction(n) for n in re.findall(r"-?\d+", plain_text(content)))
        if (value[a] - level) * (value[b] - level) < 0:
            right.append(identifier)
    return _only(right)


def _s04(q) -> int:
    _asked(q, r"For how many integers .*with \\\(f\(c\) = k\\\)")
    (_, first), (_, second) = _ends(q)
    low, high = sorted((int(first), int(second)))
    return sum(low < k < high for k in range(-100, 101))


def _s05(q) -> int:
    level = int(_asked(q, r"least number of solutions that \\\(f\(x\) = (-?\d+)\\\)")[1])
    return _least([value - level for value in _table(q)["f"]])


def _s07(q) -> int:
    equation = formulas(q.stem[:1])[0]
    if plain_text([q.stem[-1]]) != r"What is \(n\)?":
        raise ValueError("another question")
    left, right = mathread.read_equation(equation)
    target = right.exact()
    return _only(
        [
            n
            for n in range(-20, 20)
            if (left.exact(x=n) - target) * (left.exact(x=n + 1) - target) < 0
        ]
    )


def _s10(q) -> int:
    _asked(q, r"least number of solutions that \\\(f\(x\) = g\(x\)\\\)")
    rows = _table(q)
    return _least([a - b for a, b in zip(rows["f"], rows["g"], strict=True)])


def _s11(q) -> int:
    _asked(q, r"For how many values of \\\(k\\\).*zero of \\\(g\\\)")
    found = [value.replace(" ", "") for _, value in _ends(q)]
    shifts = [int(re.fullmatch(r"k([-+]\d+)", value)[1]) for value in found]
    first, second = shifts
    return sum((k + first) * (k + second) < 0 for k in range(-100, 101))


def _s13(q) -> str:
    _asked(q, r"Which equation must have a solution in")
    ends = [(a, int(value)) for a, value in _ends(q)]
    right = []
    for identifier, content in q.options.items():
        (block,) = content
        head, _, side = block["tex"].partition(" = ")
        if head != "f(x)":
            raise ValueError("an equation this does not read")
        other = mathread.read_expr(side)
        first, last = (
            value - (other.exact(x=a) if other.variables else other.exact()) for a, value in ends
        )
        if first * last < 0:
            right.append(identifier)
    return _only(right)


CHECKS = {
    "s03": _s03,
    "s04": _s04,
    "s05": _s05,
    "s07": _s07,
    "s10": _s10,
    "s11": _s11,
    "s13": _s13,
}
