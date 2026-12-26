"""Shared tools of the machine checks of the written questions of #622.

Every check matches each block of the page against a pattern that leaves open only what it
computes with, then works the answer out numerically.
"""

from __future__ import annotations

import re
from fractions import Fraction

import mpmath

from apcy.trainer.template import plain_text
from apcy.trainer.templates.bc._depth622 import graphs, page, table
from apcy.trainer.templates.bc._shared import function_of_x, graph_side, graph_value

__all__ = [
    "Fraction", "answer", "bisect", "blows", "covers", "d", "fn", "frac", "graph_side", "graph_value", "graphs",  # noqa: E501
    "lies", "lim", "mpmath", "need", "options_where", "page", "points", "re", "row", "slope_at", "table", "tables", "tex",  # noqa: E501
]  # fmt: skip


def need(holds: bool) -> None:
    """Refuse a page whose parts no longer agree with each other."""
    if not holds:
        raise ValueError("the parts of the question disagree")


def points(said: str) -> list[tuple[float, float]]:
    """Every point that a figure description names, in order."""
    number = r"(-?\d+(?:\.\d+)?)"
    return [
        (float(x), float(y))
        for x, y in re.findall(rf"\({number}, {number}\)", said.replace("\u2212", "-"))
    ]


def lies(found: list, curve) -> bool:
    """Whether every named point is on the curve."""
    return bool(found) and all(abs(curve(x) - y) < 1e-9 for x, y in found)


def covers(pieces: list, low, high) -> bool:
    """Whether a graph without holes runs from one end to the other."""
    return min(piece[0] for piece in pieces) == low and max(piece[2] for piece in pieces) == high


def fn(tex: str, variable: str = "x"):
    """A printed formula as a function of its variable."""
    if variable != "x":
        tex = re.sub(rf"(?<![A-Za-z\\]){variable}(?![A-Za-z])", "x", tex)
    function = function_of_x(tex)

    def at(x):
        with mpmath.workdps(60):
            return function(x)

    return at


def lim(function, target, side: int = 0):
    """The value approached, from one side or from both, which then have to agree."""
    with mpmath.workdps(60):
        found = []
        for direction in (side,) if side else (-1, 1):
            if target in (mpmath.inf, -mpmath.inf):
                found.append(function(mpmath.sign(target) * mpmath.mpf("1e18")))
            else:
                found.append(function(mpmath.mpf(target) + direction * mpmath.mpf("1e-18")))
        if len(found) == 2 and abs(found[0] - found[1]) > mpmath.mpf("1e-6"):
            raise ValueError("the sides differ")
        return found[0]


def d(function, x, n: int = 1):
    with mpmath.workdps(60):
        return mpmath.diff(function, mpmath.mpf(x), n)


def bisect(function, low, high):
    """A zero between two points at which the signs differ."""
    with mpmath.workdps(40):
        low, high = mpmath.mpf(low), mpmath.mpf(high)
        sign = mpmath.sign(function(low))
        if sign * function(high) > 0:
            raise ValueError("no change of sign")
        for _ in range(130):
            middle = (low + high) / 2
            if mpmath.sign(function(middle)) == sign:
                low = middle
            else:
                high = middle
        return low


def frac(value) -> str:
    """A computed number as a whole number or a fraction with a small denominator."""
    if isinstance(value, (int, Fraction)):
        return str(value)
    with mpmath.workdps(60):
        near = Fraction(mpmath.nstr(value, 30)).limit_denominator(2000)
        if abs(mpmath.mpf(near.numerator) / near.denominator - value) > mpmath.mpf("1e-9"):
            raise ValueError(f"not a small fraction: {value}")
    return str(near)


def tables(said: str) -> dict[str, list]:
    """A table with named rows, as name -> values in order."""
    return {cells[0]: cells[1:] for cells in table(said)}


def row(said: str, name: str) -> dict[Fraction, Fraction]:
    """One row of a table with named rows, by the entry of the first row."""
    rows = table(said)
    (only,) = (cells for cells in rows[1:] if cells[0] == name)
    return {Fraction(a): Fraction(b) for a, b in zip(rows[0][1:], only[1:], strict=True)}


def slope_at(pieces: list, x) -> Fraction:
    (only,) = {
        (piece[3] - piece[1]) / (piece[2] - piece[0]) for piece in pieces if piece[0] < x < piece[2]
    }
    return only


def answer(q, found) -> str:
    """A typed value, or the id of the option that says exactly what was found."""
    if not q.options:
        return found if isinstance(found, str) else frac(found)
    (only,) = (name for name, content in q.options.items() if plain_text(content) == found)
    return only


def tex(value) -> str:
    """A small fraction as an option prints it."""
    near = Fraction(frac(value))
    if near.denominator == 1:
        return rf"\({near.numerator}\)"
    sign = "-" if near < 0 else ""
    return rf"\({sign}\frac{{{abs(near.numerator)}}}{{{near.denominator}}}\)"


def options_where(q, holds) -> str:
    """The text of the one option of which the test is true. The formula stands between marks."""
    (only,) = (
        plain_text(content) for content in q.options.values() if holds(plain_text(content)[2:-2])
    )
    return only


def blows(function, x, side: int) -> bool:
    """Whether the values grow without bound as x is approached from one side."""
    with mpmath.workdps(60):
        return abs(function(mpmath.mpf(x) + side * mpmath.mpf("1e-12"))) > mpmath.mpf("1e8")
