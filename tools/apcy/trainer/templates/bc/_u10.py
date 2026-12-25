r"""What the unit 10 modules share: how a series prints, and how a solver judges one.

A solver here reads the printed term and nothing else. It does not use the rules that wrote the
question:

``ratio_limit`` takes exact values of the quotient of two terms and finds the rational function of
n that gives them all, then reads the limit from its leading terms. The terms of these templates
are built from factorials, exponentials and powers of n, whose quotient is rational in n, so the
limit is exact and the ratio test settles the series. A quotient that no rational function fits is
refused. ``confirm_by_sums`` then holds the verdict against exact partial sums.

``converges_at`` judges one end of an interval from the terms there: their signs, how fast their
size falls (measured, then compared with that power of 1/n) and, for alternating terms, whether
they decrease. The theorem used is limit comparison with a p-series, or the alternating series
test. It refuses terms of any other kind.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction

import mpmath

from apcy.trainer.template import plain_text

SUM = r"\sum_{n=1}^{\infty}"


def series(body: str) -> str:
    """The series from n = 1 with this term."""
    return f"{SUM} {body}"


def body_of(tex: str) -> str:
    """The term of a printed series."""
    found = re.fullmatch(r"\\sum_\{n=1\}\^\{\\infty\} (.*)", tex)
    if found is None:
        raise ValueError(f"not a series from n = 1: {tex!r}")
    return found[1]


def when_asked(wording: str, check: Callable) -> Callable:
    """``check``, refused when the paragraphs of the question do not fit ``wording``.

    A check of a hand-written question reads a few numbers and a displayed formula. Without this
    it answers a question whose words were changed as if it were still the one it was written for.
    ``wording`` is a pattern for the paragraphs of the stem, one line each, with only the numbers
    the check reads left open.
    """

    def read(q):
        said = plain_text([block for block in q.stem if block["type"] == "paragraph"])
        if re.fullmatch(wording, said) is None:
            raise ValueError(f"a question this check does not know: {said!r}")
        return check(q)

    return read


# -- the quotient of two terms ------------------------------------------------


def _solution(rows: list[list[Fraction]]) -> list[Fraction] | None:
    """A solution other than zero of the homogeneous system, or None."""
    rows = [list(row) for row in rows]
    width = len(rows[0])
    pivots: list[int] = []
    for column in range(width):
        found = next((r for r in range(len(pivots), len(rows)) if rows[r][column]), None)
        if found is None:
            continue
        top = len(pivots)
        rows[top], rows[found] = rows[found], rows[top]
        rows[top] = [value / rows[top][column] for value in rows[top]]
        for r, row in enumerate(rows):
            if r != top and row[column]:
                rows[r] = [a - row[column] * b for a, b in zip(row, rows[top])]
        pivots.append(column)
    free = next((column for column in range(width) if column not in pivots), None)
    if free is None:
        return None
    values = [Fraction(0)] * width
    values[free] = Fraction(1)
    for row, column in zip(rows, pivots):
        values[column] = -row[free]
    return values


def ratio_limit(quotient: Callable[[int], Fraction], start: int = 2) -> Fraction | None:
    """The limit of an exact quotient that is a rational function of n; None if it is infinite."""
    known: dict[int, Fraction] = {}

    def at(n: int) -> Fraction:
        if n not in known:
            known[n] = quotient(n)
        return known[n]

    for degree in range(24):
        points = range(start, start + 2 * degree + 1)
        rows = [
            [
                *(Fraction(n) ** i for i in range(degree + 1)),
                *(-at(n) * n**i for i in range(degree + 1)),
            ]
            for n in points
        ]
        found = _solution(rows)
        if found is None:
            continue
        top, bottom = found[: degree + 1], found[degree + 1 :]

        def value(coefficients: list[Fraction], n: int) -> Fraction:
            return sum(c * n**i for i, c in enumerate(coefficients))

        beyond = range(points.stop, points.stop + 6)
        if any(value(top, n) != at(n) * value(bottom, n) for n in beyond):
            continue
        high = max(i for i, c in enumerate(bottom) if c)
        over = max((i for i, c in enumerate(top) if c), default=-1)
        if over > high:
            return None
        return top[over] / bottom[high] if over == high else Fraction(0)
    raise ValueError("the quotient is not a rational function this finds")


def quotient_of(term: Callable[[int], Fraction]) -> Callable[[int], Fraction]:
    """|a_{n+1} / a_n| for exact terms."""
    return lambda n: abs(term(n + 1) / term(n))


def confirm_by_sums(term: Callable[[int], Fraction], limit: Fraction | None) -> None:
    """Hold the ratio test's verdict against exact partial sums. A limit within 0.05 of 1 is left
    to the theorem: there the sums that a build can take say nothing."""
    if limit is not None and abs(limit - 1) < Fraction(1, 20):
        return
    quotient = quotient_of(term)
    if limit is None or limit > 1:
        n = next(n for n in range(2, 400, 7) if all(quotient(m) > 1 for m in range(n, n + 8)))
        if abs(term(n + 8)) <= abs(term(n)):
            raise ValueError("the terms do not grow")
        return
    bound = (1 + limit) / 2
    n = next(n for n in range(2, 420, 7) if all(quotient(m) <= bound for m in range(n, n + 20)))
    tail = sum(abs(term(m)) for m in range(n + 1, n + 21))
    if tail > abs(term(n)) * bound / (1 - bound):
        raise ValueError("the partial sums pass the bound of the tail")


# -- one end of an interval ----------------------------------------------------


def extrapolate(value: Callable[[int], mpmath.mpf], base: int = 300, count: int = 9):
    """The limit of a quantity that is a series in 1/n, by Neville's scheme at h = 0."""
    ns = [base + base * i // 2 for i in range(count)]
    steps = [mpmath.mpf(1) / n for n in ns]
    row = [value(n) for n in ns]
    for level in range(1, count):
        row = [
            (steps[i + level] * row[i] - steps[i] * row[i + 1]) / (steps[i + level] - steps[i])
            for i in range(count - level)
        ]
    return row[0]


def converges_at(term: Callable[[int], mpmath.mpf]) -> bool:
    """Whether the series converges, for terms of one sign or of signs that alternate."""
    with mpmath.workdps(60):
        signs = [mpmath.sign(term(n)) for n in range(1, 41)]
        if all(a == b != 0 for a, b in zip(signs, signs[1:])):
            alternating = False
        elif all(a == -b != 0 for a, b in zip(signs, signs[1:])):
            alternating = True
        else:
            raise ValueError("the signs follow no pattern this knows")

        def size(n: int):
            return abs(term(n))

        power = -extrapolate(lambda n: mpmath.log(size(2 * n) / size(n)) / mpmath.log(2))
        half = mpmath.nint(2 * power) / 2
        if abs(power - half) > mpmath.mpf("1e-9"):
            raise ValueError(f"the terms do not fall like a power of n: {power}")
        constant = extrapolate(lambda n: size(n) * mpmath.mpf(n) ** half)
        if not mpmath.mpf("1e-6") < constant < mpmath.mpf("1e6"):
            raise ValueError("no p-series to compare with")
        if half <= 0:
            return False
        total = mpmath.fsum(term(n) for n in range(201, 801))
        if alternating:
            if any(size(n + 1) >= size(n) for n in range(2, 300)):
                raise ValueError("the terms do not decrease")
            if abs(total) > size(201):
                raise ValueError("the partial sums pass the alternating bound")
            return True
        if half > 1:
            if abs(total) > size(200) * 200 / (half - 1) * mpmath.mpf("1.01"):
                raise ValueError("the partial sums pass the integral bound")
            return True
        if abs(total) < 200 * size(800):
            raise ValueError("the partial sums stay below those of the harmonic kind")
        return False
