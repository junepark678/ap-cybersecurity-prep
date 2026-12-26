"""Machine checks of the hand-written questions on second derivatives of parametric curves.

Each check takes the second divided difference of y against x at three neighbouring points.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.templates.bc._b549_read import (
    fit,
    formula,
    near,
    one,
    options,
    said,
    texts,
    when_asked,
)


def _of_t(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(t=t) if expr.variables else expr()


def _second(x, y, t) -> mpmath.mpf:
    h = mpmath.mpf("1e-15")
    xs, ys = [x(t - h), x(t), x(t + h)], [y(t - h), y(t), y(t + h)]
    first = (ys[1] - ys[0]) / (xs[1] - xs[0])
    second = (ys[2] - ys[1]) / (xs[2] - xs[1])
    return 2 * (second - first) / (xs[2] - xs[0])


def _simple(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 20)).limit_denominator(100)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-10"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _curve(tex: str) -> tuple:
    found = fit(r"x = (.*), \\quad y = (.*)", tex)
    return _of_t(found[1]), _of_t(found[2])


def _at_time(q) -> Fraction:
    x, y = _curve(texts(q)[1])
    found = fit(
        r"What is \\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\) at \\\(t = (.*)\\\)\?", texts(q)[2]
    )
    with mpmath.workdps(60):
        return _simple(_second(x, y, mathread.read_expr(found[1])()))


def _s02(q) -> str:
    """Each option is compared with the divided difference at three times."""
    given = fit(
        r"A curve has \\\(x = (.*)\\\) and \\\(y = (.*)\\\) for \\\(t > 0\\\)\.", texts(q)[0]
    )
    x, y = _of_t(given[1]), _of_t(given[2])
    right = []
    with mpmath.workdps(60):
        points = [mpmath.mpf(p) for p in ("0.7", "1.3", "2.1")]
        truths = [_second(x, y, t) for t in points]
        for identifier, content in options(q):
            option = _of_t(formula(content))
            if all(near(option(t), v, "1e-10") for t, v in zip(points, truths)):
                right.append(identifier)
    return one(right)


def _s05(q) -> str:
    """The sign at times on both sides of 0."""
    given = fit(r"A curve has \\\(x = (.*)\\\) and \\\(y = (.*)\\\)\.", texts(q)[0])
    x, y = _of_t(given[1]), _of_t(given[2])
    with mpmath.workdps(60):
        signs = {t: _second(x, y, mpmath.mpf(t)) > 0 for t in ("-3", "-1", "-0.2", "0.2", "1", "3")}
    holds = {
        "It is concave up for every t.": all(signs.values()),
        "It is concave down for every t.": not any(signs.values()),
        "It is concave up only for t > 0.": all(v == (float(t) > 0) for t, v in signs.items()),
        "It is concave down only for t > 0.": all(v != (float(t) > 0) for t, v in signs.items()),
    }
    return one([i for i, content in options(q) if holds[said(content)]])


ASKED_AT = r"What is \\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\) at \\\(t = .*\\\)\?"
BELOW = r"A curve is given by the parametric equations below\."
EQUATIONS = r"x = .*, \\quad y = .*"

CHECKS = {
    "s01": when_asked([BELOW, EQUATIONS, ASKED_AT], _at_time),
    "s02": when_asked(
        [
            r"A curve has \\\(x = .*\\\) and \\\(y = .*\\\) for \\\(t > 0\\\)\.",
            r"Which of these is \\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\)\?",
        ],
        _s02,
    ),
    "s03": when_asked([BELOW, EQUATIONS, ASKED_AT], _at_time),
    "s04": when_asked([BELOW, EQUATIONS, ASKED_AT], _at_time),
    "s05": when_asked(
        [r"A curve has \\\(x = .*\\\) and \\\(y = .*\\\)\.", r"Which describes its concavity\?"],
        _s05,
    ),
}
