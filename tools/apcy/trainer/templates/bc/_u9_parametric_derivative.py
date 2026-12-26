"""Machine checks of the hand-written questions on derivatives of parametric curves.

Each check differentiates numerically.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.templates.bc._b549_read import (
    fit,
    formula,
    near,
    number,
    one,
    options,
    texts,
    when_asked,
)

CURVE = r"A curve is given by the parametric equations below\."


def _curve(tex: str) -> tuple:
    found = fit(r"x = (.*), \\quad y = (.*)", tex)
    x, y = mathread.read_expr(found[1]), mathread.read_expr(found[2])
    return (lambda t: x(t=t)), (lambda t: y(t=t))


def _exact(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 25)).limit_denominator(1000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-15"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _s01(q) -> str:
    """Each option is put into both derivatives."""
    x, y = _curve(texts(q)[1])
    right = []
    with mpmath.workdps(40):
        for identifier, content in options(q):
            t = number(formula(content))
            if abs(mpmath.diff(x, t)) < mpmath.mpf("1e-20") and abs(mpmath.diff(y, t)) > 1e-10:
                right.append(identifier)
    return one(right)


def _s02(q) -> Fraction:
    x, y = _curve(texts(q)[1])
    at = int(fit(r"What is \\\(\\frac\{dy\}\{dx\}\\\) at \\\(t = (-?\d+)\\\)\?", texts(q)[2])[1])
    with mpmath.workdps(40):
        return _exact(mpmath.diff(y, at) / mpmath.diff(x, at))


def _s03(q) -> str:
    """Each printed line is tried at the point and at one step from it."""
    given = fit(
        r"A curve has \\\(x = (.*?)\\\) and \\\(y = g\(t\)\\\), where \\\(g\\\) is differentiable, "
        r"\\\(g\((\d+)\) = (-?\d+)\\\) and \\\(g'\(\d+\) = (-?\d+)\\\)\.",
        texts(q)[0],
    )
    at = int(fit(r".*tangent to the curve at \\\(t = (\d+)\\\)\?", texts(q)[1])[1])
    if at != int(given[2]):
        raise ValueError("another time than the values of g are for")
    x = mathread.read_expr(given[1])
    right = []
    with mpmath.workdps(40):
        x0 = x(t=mpmath.mpf(at))
        y0, slope = int(given[3]), int(given[4]) / mpmath.diff(lambda t: x(t=t), at)
        for identifier, content in options(q):
            left, rhs = mathread.read_equation(formula(content))
            height = lambda v, left=left, rhs=rhs: rhs(x=v) - left(y=0)  # noqa: E731
            if near(height(x0), y0) and near(height(x0 + 1) - height(x0), slope):
                right.append(identifier)
    return one(right)


def _s04(q) -> Fraction:
    """The two times are searched for among whole numbers, and the later one is used."""
    x, y = _curve(texts(q)[1])
    with mpmath.workdps(40):
        pairs = [
            (a, b)
            for a in range(-12, 13)
            for b in range(a + 1, 13)
            if near(x(mpmath.mpf(a)), x(mpmath.mpf(b))) and near(y(mpmath.mpf(a)), y(mpmath.mpf(b)))
        ]
        (_, later) = one(pairs)
        return _exact(mpmath.diff(y, later) / mpmath.diff(x, later))


def _s05(q) -> Fraction:
    """The time at which the line's height on the axis is the given one, found by bisection."""
    x, y = _curve(texts(q)[1])
    height = int(fit(r".*at \\\(\(0, (-?\d+)\)\\\)\?", texts(q)[2])[1])
    with mpmath.workdps(40):

        def miss(a):
            slope = mpmath.diff(y, a) / mpmath.diff(x, a)
            return y(a) - slope * x(a) - height

        low, high = mpmath.mpf("0.01"), mpmath.mpf(100)
        if miss(low) * miss(high) > 0:
            raise ValueError("no time between the ends")
        for _ in range(120):
            middle = (low + high) / 2
            low, high = (middle, high) if miss(low) * miss(middle) > 0 else (low, middle)
        return _exact(mpmath.mpf(mpmath.nstr(low, 20)))


CHECKS = {
    "s01": when_asked(
        [
            CURVE,
            r"x = .*, \\quad y = .*",
            r"At which of these values of \\\(t\\\) is the line tangent to the curve vertical\?",
        ],
        _s01,
    ),
    "s02": when_asked(
        [
            CURVE,
            r"x = .*, \\quad y = .*",
            r"What is \\\(\\frac\{dy\}\{dx\}\\\) at \\\(t = -?\d+\\\)\?",
        ],
        _s02,
    ),
    "s03": when_asked(
        [
            r"A curve has \\\(x = .*?\\\) and \\\(y = g\(t\)\\\), where \\\(g\\\) is "
            r"differentiable, \\\(g\(\d+\) = -?\d+\\\) and \\\(g'\(\d+\) = -?\d+\\\)\.",
            r"Which is an equation of the line tangent to the curve at \\\(t = \d+\\\)\?",
        ],
        _s03,
    ),
    "s04": when_asked(
        [
            CURVE,
            r"x = .*, \\quad y = .*",
            r"The curve passes through one point at two different times\. What is the slope of the "
            r"line tangent to the curve there at the later time\?",
        ],
        _s04,
    ),
    "s05": when_asked(
        [
            CURVE,
            r"x = .*, \\quad y = .*",
            r"For which \\\(a > 0\\\) does the line tangent to the curve at \\\(t = a\\\) meet "
            r"the \\\(y\\\)-axis at \\\(\(0, -?\d+\)\\\)\?",
        ],
        _s05,
    ),
}
