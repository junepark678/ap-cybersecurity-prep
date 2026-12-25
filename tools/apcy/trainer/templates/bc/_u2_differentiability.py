"""Machine checks of the hand-written questions of ``bc-u2-differentiability``.

Each reads the printed question and finds the answer numerically: one-sided difference quotients at
a tiny step for slopes, and nearby values for continuity. That shows what the values do close to the
point; it does not prove a limit, and these formulas have no hidden oscillation.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import formulas, plain_text
from apcy.trainer.templates.bc._shared import (
    function_of_x,
    graph_side,
    graph_value,
    match,
    read_cases,
    segments,
)

STEP = mpmath.mpf("1e-25")
CLOSE = mpmath.mpf("1e-12")


def _fraction(value: mpmath.mpf) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _slopes(function, a) -> tuple:
    """The left and right difference quotients of a function at a."""
    return (
        (function(a) - function(a - STEP)) / STEP,
        (function(a + STEP) - function(a)) / STEP,
    )


def _s02(q) -> str:
    match(
        r"At how many values of \\\(x\\\) with \\\(0 < x < 8\\\) is \\\(f\\\) not "
        r"differentiable\?",
        plain_text([q.stem[-1]]),
    )
    pieces = segments(q.stem[0]["long_description"])
    half = Fraction(1, 2)
    count = 0
    for x in sorted({end for piece in pieces for end in (piece[0], piece[2]) if 0 < end < 8}):
        value = graph_value(pieces, x)
        left, right = (graph_side(pieces, x, side) for side in (-1, 1))
        if value is None or not value == left == right:
            count += 1
        elif value - graph_value(pieces, x - half) != graph_value(pieces, x + half) - value:
            count += 1
    return str(count)


def _s04(q) -> str:
    _, rows = read_cases(formulas([q.stem[0]])[0])
    at = int(
        match(
            r"For what value of \\\(b\\\) is \\\(f\\\) differentiable at \\\(x = (\d+)\\\)\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    left, right = (mathread.read_expr(formula) for formula, _ in rows)
    with mpmath.workdps(60):
        # the left piece is linear in a and b, so both conditions are a linear system
        def gaps(a, b):
            piece = lambda x: left(x=x, a=a, b=b)  # noqa: E731
            return (
                piece(at) - right(x=at),
                _slopes(piece, at)[0] - mpmath.diff(lambda x: right(x=x), at),
            )

        base = gaps(0, 0)
        by_a, by_b = gaps(1, 0), gaps(0, 1)
        matrix = mpmath.matrix([[by_a[i] - base[i], by_b[i] - base[i]] for i in (0, 1)])
        _, b = mpmath.lu_solve(matrix, mpmath.matrix([-base[0], -base[1]]))
        return _fraction(b)


def _s05(q) -> str:
    _, rows = read_cases(formulas([q.stem[0]])[0])
    match(
        r"The function \\\(f\\\) is differentiable at \\\(x = c\\\)\. What is \\\(m\\\)\?",
        plain_text([q.stem[-1]]),
    )
    left, right = (mathread.read_expr(formula) for formula, _ in rows)
    with mpmath.workdps(60):

        def gaps(c, m):
            return [
                left(x=c) - right(x=c, m=m),
                mpmath.diff(lambda x: left(x=x), c) - mpmath.diff(lambda x: right(x=x, m=m), c),
            ]

        _, m = mpmath.findroot(gaps, (mpmath.mpf(1), mpmath.mpf(1)))
        return _fraction(m)


def _s08(q) -> str:
    inside = match(r"Let \\\(h\(x\) = \|(.*)\|\\\)\.", plain_text([q.stem[0]]))[1]
    points = [
        int(point)
        for point in match(
            r"At which of \\\(x = (-?\d+)\\\) and \\\(x = (-?\d+)\\\) is \\\(h\\\) not "
            r"differentiable\?",
            plain_text([q.stem[-1]]),
        ).groups()
    ]
    function = function_of_x(inside)
    with mpmath.workdps(60):
        sharp = []
        for point in points:
            left, right = _slopes(lambda x: abs(function(x)), point)
            if abs(left - right) > CLOSE:
                sharp.append(point)
    said = {
        (): "At neither of them",
        (points[0],): rf"At \(x = {points[0]}\) only",
        (points[1],): rf"At \(x = {points[1]}\) only",
        tuple(points): "At both of them",
    }[tuple(sharp)]
    (found,) = (i for i, content in q.options.items() if plain_text(content) == said)
    return found


def _s09(q) -> str:
    asked = match(
        r"For what value of \\\(c\\\) is \\\(f\(x\) = \(x \+ c\)\|x - (\d+)\|\\\) "
        r"differentiable at \\\(x = (\d+)\\\)\?",
        plain_text([q.stem[-1]]),
    )
    root, at = map(int, asked.groups())
    with mpmath.workdps(60):

        def gap(c):
            left, right = _slopes(lambda x: (x + c) * abs(x - root), at)
            return right - left

        zero, one = gap(0), gap(1)
        return _fraction(mpmath.nint(-zero / (one - zero)))


def _s11(q) -> str:
    formula = match(
        r"At what value of \\\(x\\\) is \\\(f\(x\) = (.*)\\\) not differentiable\?",
        plain_text([q.stem[-1]]),
    )[1]
    function = function_of_x(formula)
    with mpmath.workdps(60):
        sharp = []
        for tenth in range(-200, 201):
            x = mpmath.mpf(tenth) / 10
            left, right = _slopes(function, x)
            if abs(left - right) > CLOSE:
                sharp.append(x)
        (only,) = sharp
        return _fraction(only)


def _s12(q) -> str:
    at, value, slope = match(
        r"The function \\\(f\\\) is differentiable at \\\(x = (\d+)\\\), with "
        r"\\\(f\(\d+\) = (-?\d+)\\\) and \\\(f'\(\d+\) = (-?\d+)\\\)\.",
        plain_text([q.stem[0]]),
    ).groups()
    match(rf"What is \\\(\\lim_\{{x \\to {at}\}} f\(x\)\\\)\?", plain_text([q.stem[-1]]))
    with mpmath.workdps(60):
        # one differentiable function with these facts and a bend
        def f(x):
            return int(value) + int(slope) * (x - int(at)) + mpmath.sin(x - int(at)) ** 2

        return _fraction(mpmath.nint(f(int(at) + STEP)))


CHECKS = {
    "s02": _s02,
    "s04": _s04,
    "s05": _s05,
    "s08": _s08,
    "s09": _s09,
    "s11": _s11,
    "s12": _s12,
}
