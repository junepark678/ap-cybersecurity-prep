"""What the SAT algebra templates share. Not a template: the name starts with an underscore.

Drawing within a family, typed answers, counting questions, and the solvers' way of reading a
printed line: every side is evaluated exactly at chosen points, so nothing here reuses what a
``draw`` computed.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import Choices, Draft, Numeric, Option, Printed, Reject, math, plain_text

RELATIONS = (r"\le", r"\ge", "<", ">", "=")
COUNTS = {"none": "Zero", "one": "Exactly one", "two": "Exactly two", "many": "Infinitely many"}


# -- drawing -----------------------------------------------------------------------


def drawn(families: Sequence[Callable], rng: Random) -> Draft:
    """One family, drawn until it gives a question. Rejecting the whole draw instead would pick
    the family again and starve the ones that reject most."""
    family = rng.choice(families)
    for _ in range(500):
        try:
            draft = family(rng)
        except Reject:
            continue
        if not prints_key(draft):
            return draft
    raise Reject(f"{family} gives nothing")


def prints_key(draft: Draft) -> bool:
    """Whether a typed key stands in the question, so that copying a number would answer it."""
    if not isinstance(draft.answer, Numeric):
        return False
    text = " ".join(plain_text([block]) for block in [*(draft.passage or []), *draft.stem])
    return Fraction(draft.answer.accept) in {
        Fraction(n) for n in re.findall(r"\d+(?:\.\d+)?", text)
    }


def in_turn(turns: dict, name: str, choices: Sequence):
    """The next of ``choices``, so that each status or verdict is the key about as often as the
    others instead of by chance. ``turns`` belongs to a template module, which the build loads
    afresh for each template."""
    turns[name] = turns.get(name, -1) + 1
    return choices[turns[name] % len(choices)]


def nonzero(rng: Random, low: int, high: int) -> int:
    return rng.choice([n for n in range(low, high + 1) if n])


def paren(number) -> str:
    """A number that stands after a sign or a factor."""
    text = mathwrite.number(number)
    if number >= 0:
        return text
    return rf"\left({text}\right)" if "frac" in text else f"({text})"


def equation(left: str, right: str, relation: str = "="):
    return math(f"{left} {relation} {right}", display=True)


def typed(key, mistakes) -> Numeric:
    return Numeric(key, distract.near(key, mistakes, minimum=2), entry="sat")


def shown(tex: str) -> list:
    """Option content that is one formula."""
    return [math(tex)]


def how_many(status: str, feedback: dict[str, str], trap: str) -> Choices:
    """The four counts in order. ``feedback`` speaks to "none", "one" and "many" for this status;
    taking equal slopes for one line, or the reverse, carries ``trap``."""
    said = dict(feedback, two="A linear equation or pair of lines never has exactly two.")
    return Choices(
        tuple(
            Option(
                words,
                said[name],
                name == status,
                trap if {name, status} == {"none", "many"} else None,
            )
            for name, words in COUNTS.items()
        ),
        "fixed",
    )


# -- reading -----------------------------------------------------------------------


def value(side, **at) -> Fraction:
    return side.exact(**{name: at[name] for name in side.variables})


def linear_form(left, right, names: Sequence[str] = ("x",), **fixed) -> tuple[Fraction, ...]:
    """(c1, ..., k) such that left - right = c1 * v1 + ... + k, refused if it is not linear."""

    def gap(point: Sequence[int]) -> Fraction:
        at = dict(zip(names, point), **fixed)
        return value(left, **at) - value(right, **at)

    count = len(names)
    base = gap([0] * count)
    found = [gap([int(i == j) for j in range(count)]) - base for i in range(count)]
    for probe in ((2, 3, 5), (-3, 5, -7)):
        if gap(probe[:count]) != base + sum(c * p for c, p in zip(found, probe)):
            raise ValueError(f"{left.tex!r} is not linear in {', '.join(names)}")
    return (*found, base)


def line(tex: str, names: Sequence[str] = ("x",), **fixed) -> tuple[Fraction, ...]:
    return linear_form(*mathread.read_equation(tex), names, **fixed)


def solve_one(tex: str, **fixed) -> Fraction | str:
    """The solution of one linear equation in x, or "none" or "many"."""
    a, b = line(tex, **fixed)
    if a:
        return -b / a
    return "none" if b else "many"


def only(found) -> Fraction:
    (answer,) = found
    if not isinstance(answer, Fraction):
        raise ValueError(f"no single number: {answer}")
    return answer


def root(function: Callable[[Fraction], Fraction]) -> Fraction | None:
    """Where a linear function of one number is zero, or None when it is constant."""
    low, high = function(Fraction(0)), function(Fraction(1))
    if function(Fraction(7)) != low + 7 * (high - low):
        raise ValueError("not linear in the constant")
    return None if high == low else -low / (high - low)


def relations(tex: str) -> list[tuple]:
    """``a < b <= c`` as [(a, "<", b), (b, "<=", c)], each part read on its own."""
    parts = re.split(r"(\\le(?![a-z])|\\ge(?![a-z])|<|>)", tex)
    if len(parts) < 3 or len(parts) % 2 == 0:
        raise ValueError(f"{tex!r} is not an inequality")
    names = {r"\le": "<=", r"\ge": ">=", "<": "<", ">": ">"}
    sides = [mathread.read_expr(part.strip()) for part in parts[::2]]
    return [(sides[i], names[parts[2 * i + 1]], sides[i + 1]) for i in range(len(sides) - 1)]


def holds(tex: str, **at) -> bool:
    """Whether a printed inequality, single or double, is true at a point."""
    compare = {
        "<": lambda a, b: a < b,
        "<=": lambda a, b: a <= b,
        ">": lambda a, b: a > b,
        ">=": lambda a, b: a >= b,
    }
    return all(
        compare[name](value(left, **at), value(right, **at)) for left, name, right in relations(tex)
    )


def question(q: Printed) -> str:
    return plain_text(q.stem[-1:])


def whole_question(q: Printed, lines: Sequence[str]) -> None:
    """Refuse a last paragraph that is not one of ``lines`` from end to end. In a line, ``#`` stands
    for a number and ``~`` for the coefficient of a letter, which may be left out."""
    text = q.stem[-1].get("text", "")
    for line in lines:
        pattern = re.escape(line).replace(r"\#", r"-?\d+").replace(r"\~", r"-?\d*")
        if re.fullmatch(pattern, text):
            return
    raise ValueError(f"unknown question: {text!r}")


def words(q: Printed, index: int, pattern: str) -> tuple[str, ...]:
    """The groups of a paragraph that must match the pattern whole."""
    found = re.fullmatch(pattern, q.stem[index]["text"])
    if not found:
        raise ValueError(f"unexpected text: {q.stem[index]['text']!r}")
    return found.groups()


def page(q, *patterns: str) -> list[re.Match]:
    """For a machine check of a hand-written item: each paragraph of the stem, whole, against its
    pattern. A pattern leaves open only the numbers the check reads, so a question that asks
    something else is refused."""
    texts = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    found = [re.fullmatch(pattern, text) for pattern, text in zip(patterns, texts)]
    if len(texts) != len(patterns) or not all(found):
        raise ValueError(f"unknown question: {texts}")
    return found


def drawn_points(q) -> list[tuple[Fraction, Fraction]]:
    """The points a figure's long description names, in its order."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"].replace("\u2212", "-")
    return [(Fraction(x), Fraction(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", words)]


def cells(q) -> list[list[str]]:
    """A table's rows, each cell without its \\( and \\)."""
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    return [[cell[2:-2] for cell in row] for row in rows]
