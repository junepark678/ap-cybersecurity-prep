r"""What the draws of the unit 3 and unit 9 modules share.

The solvers and the machine checks use ``_b549_read.py`` and nothing from here, so that no answer
is reached by the code that wrote the question.
"""

from __future__ import annotations

import itertools
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Reject,
    math,
    paragraph,
    plain_text,
)


@dataclass(frozen=True)
class Row:
    """One of four confusable questions: how it differs, how it prints and what answers it."""

    traits: tuple
    stem: list  # blocks, or strings for paragraphs
    option: object  # a formula as TeX, or one block
    work: list = field(default_factory=list)


def blocks(parts: Sequence) -> list:
    return [paragraph(part) if isinstance(part, str) else part for part in parts]


def shown(tex: str) -> dict:
    """A display formula."""
    return math(tex, display=True)


def square(
    rng: Random, rows: Sequence[Row], words: Sequence[tuple], why: str, identity: str | None = None
) -> Draft:
    """A choice among the answers to four confusable questions, one of which is asked.

    The asked one is drawn evenly, after the set, so no look at the options alone can tell which it
    is. ``words[t]`` is ``(said when the asked row has value 0 of trait t and the option has 1,
    said for the reverse, trap)``; a wrong option says every trait that it got wrong.
    """
    if len(rows) != 4 or len({str(row.option) for row in rows}) != 4:
        raise Reject("two options alike")
    key = rows[rng.randrange(4)]
    options = []
    for row in rows:
        content = math(row.option) if isinstance(row.option, str) else row.option
        if row is key:
            options.append(Option(content, why, True))
            continue
        changed = [t for t in range(len(words)) if row.traits[t] != key.traits[t]]
        said = " ".join(words[t][key.traits[t]] for t in changed)
        options.append(Option(content, said, False, words[changed[0]][2]))
    stem = blocks(key.stem)
    return Draft(
        stem=stem,
        answer=Choices(tuple(options)),
        explanation=blocks(key.work),
        identity=identity or plain_text(stem),
    )


def apart(texts: Sequence[str], places: Sequence[dict]) -> None:
    """Refuse a set in which two formulas take the same values: ``places`` are points, as
    ``{name: value}``."""
    seen = []
    for text in texts:
        expr = mathread.read_expr(text)
        found = []
        for place in places:
            try:
                found.append(expr(**{n: mpmath.mpf(str(place[n])) for n in expr.variables}))
            except (mathread.ReadError, ZeroDivisionError, ValueError):
                found.append(None)
        for other in seen:
            pairs = [(a, b) for a, b in zip(found, other) if a is not None and b is not None]
            if len(pairs) < 2 or all(abs(a - b) <= 1e-9 * max(1, abs(a), abs(b)) for a, b in pairs):
                raise Reject("two options take the same values")
        seen.append(found)


def along(name: str = "x") -> list:
    """Points for ``apart``."""
    return [{name: value} for value in ("0.13", "0.29", "0.47", "0.71")]


def xp(power: int, var: str = "x") -> str:
    """A power of a variable as a factor: nothing for the power 0."""
    return mathwrite.power(var, power) if power else ""


def terms(*rows: tuple) -> str:
    """A signed sum of ``(coefficient, factor)``, the positive ones first."""
    kept = [(c, f) for c, f in rows if c]
    if not kept:
        raise Reject("nothing left")
    return mathwrite.signed_sum(sorted(kept, key=lambda row: row[0] < 0))


def over(top: str, bottom: str) -> str:
    return rf"\frac{{{top}}}{{{bottom}}}"


def group(tex: str) -> str:
    return rf"\left({tex}\right)"


def plain_squares(tex: str) -> str:
    """A positive whole number raised to a power without brackets, unless something multiplies or
    applies to what the brackets hold."""
    return re.sub(r"(?<![\w}\)'])\\left\((\d+)\\right\)(?=\^)", r"\1", tex)


def pi_times(value: Fraction, power: int = 1) -> str:
    """``value`` times pi to the ``power``, as TeX."""
    value = Fraction(value)
    head = r"\pi" if power == 1 else rf"\pi^{{{power}}}"
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    top = head if abs(value.numerator) == 1 else f"{abs(value.numerator)}{head}"
    return sign + (top if value.denominator == 1 else over(top, str(value.denominator)))


def vector(first: str, second: str) -> str:
    return rf"\left\langle {first}, {second} \right\rangle"


@dataclass(frozen=True)
class Asked:
    """One of four questions about one set-up, with what its answer is mistaken for."""

    stem: list
    option: object
    said: str  # what a student who gives this answer to another of the questions has found
    trap: str | None = None
    work: list = field(default_factory=list)
    right: str = ""  # what is said of the answer when it is the one asked, in place of ``why``


def asked(rng: Random, rows: Sequence[Asked], why: str, identity: str | None = None) -> Draft:
    """Like ``square`` for four questions that do not differ by two yes-or-no traits."""
    if len(rows) != 4 or len({str(row.option) for row in rows}) != 4:
        raise Reject("two options alike")
    key = rows[rng.randrange(4)]
    options = []
    for row in rows:
        content = math(row.option) if isinstance(row.option, str) else row.option
        if row is key:
            options.append(Option(content, row.right or why, True))
        else:
            options.append(Option(content, row.said, False, row.trap))
    stem = blocks(key.stem)
    return Draft(
        stem=stem,
        answer=Choices(tuple(options)),
        explanation=blocks(key.work),
        identity=identity or plain_text(stem),
    )


def offered(
    stem: list,
    key,
    why: str,
    wrong: Sequence[tuple],
    explanation: list,
    identity: str | None = None,
) -> Draft:
    """The key and three options that are each a slip on the printed question, as
    ``(option, feedback, trap)``. The form chooses the three, so that the key is not the one
    option that the other three have most in common."""
    if len(wrong) != 3 or len({str(option) for option, *_ in wrong} | {str(key)}) != 4:
        raise Reject("two options alike")
    options = [Option(math(key) if isinstance(key, str) else key, why, True)]
    for option, said, trap in wrong:
        content = math(option) if isinstance(option, str) else option
        options.append(Option(content, said, False, trap))
    shown_stem = blocks(stem)
    return Draft(
        stem=shown_stem,
        answer=Choices(tuple(options)),
        explanation=blocks(explanation),
        identity=identity or plain_text(shown_stem),
    )


def _digits(options: list) -> list[int]:
    return [sum(int(d) for d in re.findall(r"\d", plain_text(option))) for option in options]


def _powers(options: list) -> list[int]:
    return [
        max((int(n) for n in re.findall(r"\^\{(\d+)", plain_text(option))), default=0)
        for option in options
    ]


ORDERS = (distract.lengths, distract.largest_numbers, distract.sharing, _digits, _powers)


def placed(
    rng: Random, key: str, pool: Sequence[tuple], orders: Sequence[Callable] = ORDERS
) -> list[tuple]:
    """Three of ``pool``, rows that start with an option as TeX, chosen so that the key's place
    among the four is, by each of ``orders``, near one drawn evenly. An order named twice weighs
    double. ``pool`` is read in a
    drawn order, so among equally near threes any is taken."""
    found = {row[0]: row for row in pool if row[0] != key}
    rows = rng.sample(list(found.values()), min(len(found), 11))
    if len(rows) < 3:
        raise Reject("fewer than three slips")
    drawn_places = {order: rng.randrange(4) for order in orders}
    best, chosen = None, None
    for three in itertools.combinations(rows, 3):
        options = [[math(key)], *([math(row[0])] for row in three)]
        miss = 0.0
        for order in orders:
            target = drawn_places[order]
            scores = order(options)
            above = sum(score > scores[0] for score in scores[1:])
            tied = sum(score == scores[0] for score in scores[1:])
            miss += max(0, above - target, target - above - tied)
        if best is None or miss < best:
            best, chosen = miss, three
    return list(chosen)
