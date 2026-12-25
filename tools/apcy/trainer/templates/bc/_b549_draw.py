r"""What the draws of the unit 3 and unit 9 modules share.

The solvers and the machine checks use ``_b549_read.py`` and nothing from here, so that no answer
is reached by the code that wrote the question.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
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


def asked(rng: Random, rows: Sequence[Asked], why: str, identity: str | None = None) -> Draft:
    """Like ``square`` for four questions that do not differ by two yes-or-no traits."""
    if len(rows) != 4 or len({str(row.option) for row in rows}) != 4:
        raise Reject("two options alike")
    key = rows[rng.randrange(4)]
    options = []
    for row in rows:
        content = math(row.option) if isinstance(row.option, str) else row.option
        if row is key:
            options.append(Option(content, why, True))
        else:
            options.append(Option(content, row.said, False, row.trap))
    stem = blocks(key.stem)
    return Draft(
        stem=stem,
        answer=Choices(tuple(options)),
        explanation=blocks(key.work),
        identity=identity or plain_text(stem),
    )
