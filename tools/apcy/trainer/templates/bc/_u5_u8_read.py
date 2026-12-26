"""Reading print back, shared by the solve side of the unit 5 and unit 8 templates. No draw
imports this."""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import formulas, plain_text
from apcy.trainer.templates.bc._shared import match

_PIECE = r"\((-\\infty|[^(),]+), (\\infty|[^(),]+)\)"


def settled(value) -> Fraction:
    """A number found by numbers, as the simplest fraction near it. It is never rounded to a
    whole number, so that a changed question does not fall back on the old key."""
    return Fraction(float(value)).limit_denominator(1000)


def function(tex: str, var: str = "x"):
    expr = mathread.read_expr(tex)
    return lambda value: expr(**{var: value})


def _end(tex: str):
    if tex == r"\infty":
        return mpmath.inf
    if tex == r"-\infty":
        return -mpmath.inf
    return mathread.read_expr(tex)()


def spans(content) -> list[tuple]:
    """A union of open intervals as printed in an option, as pairs of ends."""
    piece = r"\\\(\((?:(?!\\\)).)*\)\\\)"
    match(rf"{piece}(?: and {piece})?", plain_text(content))
    return [tuple(_end(part) for part in match(_PIECE, tex).groups()) for tex in formulas(content)]


def exactly(options, holds, points) -> list[str]:
    """The options whose intervals are the set of points where ``holds`` is true. Each printed
    end is also probed from both sides."""
    printed = [(identifier, spans(content)) for identifier, content in options]
    ends = {end for _, found in printed for pair in found for end in pair if mpmath.isfinite(end)}
    low, high = min(points), max(points)
    near = [end + side for end in sorted(ends) for side in (-0.002, 0.002)]
    truth = [(x, holds(x)) for x in (*points, *(x for x in near if low <= x <= high))]
    return [
        identifier
        for identifier, found in printed
        if all(any(a < x < b for a, b in found) == value for x, value in truth)
    ]


def grid(low, high, count: int) -> list:
    """``count`` points from ``low`` to ``high``, off the whole numbers."""
    step = (mpmath.mpf(high) - low) / count
    return [low + step * (i + mpmath.mpf("0.3719")) for i in range(count)]


def sign_changes(f, points) -> list[tuple]:
    """Where ``f`` passes from one sign to the other: (x, 1 upward or -1 downward), refined by
    bisection."""
    found, before = [], None
    for x in points:
        value = f(x)
        if abs(value) < mpmath.mpf("1e-12"):
            continue
        way = 1 if value > 0 else -1
        if before and before[1] != way:
            low, high = before[0], x
            for _ in range(50):
                middle = (low + high) / 2
                if (f(middle) > 0) == (way > 0):
                    high = middle
                else:
                    low = middle
            found.append(((low + high) / 2, way))
        before = (x, way)
    return found


def corner_table(q) -> list[tuple]:
    """The points (x, f'(x)) of the printed table."""
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    return [(int(x), int(v)) for x, v in rows]
