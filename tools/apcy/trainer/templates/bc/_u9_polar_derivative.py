"""Machine checks of the hand-written questions on slopes of polar curves.

Each check differentiates r cos θ and r sin θ numerically.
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
    texts,
    when_asked,
)


def _radius(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(theta=t)


def _angle(tex: str):
    return mathread.read_expr(tex)()


def _simple(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 20)).limit_denominator(100)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-10"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _slope(r, at) -> mpmath.mpf:
    up = mpmath.diff(lambda t: r(t) * mpmath.sin(t), at)
    across = mpmath.diff(lambda t: r(t) * mpmath.cos(t), at)
    return up / across


def _s01(q) -> Fraction:
    r = _radius(fit(r".*polar curve \\\(r = (.*)\\\), \\\(x = r\\cos\\theta\\\)\.", texts(q)[0])[1])
    at = _angle(
        fit(r"What is \\\(\\frac\{dx\}\{d\\theta\}\\\) at \\\(\\theta = (.*)\\\)\?", texts(q)[1])[1]
    )
    with mpmath.workdps(40):
        return _simple(mpmath.diff(lambda t: r(t) * mpmath.cos(t), at))


def _s02(q) -> Fraction:
    """The distance |r| on the straight line through the data, differentiated numerically."""
    data = fit(
        r"A polar curve \\\(r = f\(\\theta\)\\\) has \\\(f\((\d+)\) = (-?\d+)\\\) and "
        r"\\\(f'\(\d+\) = (-?\d+)\\\)\.",
        texts(q)[0],
    )
    at, value, slope = int(data[1]), int(data[2]), int(data[3])
    asked = int(fit(r"At \\\(\\theta = (\d+)\\\), what is .*", texts(q)[1])[1])
    if asked != at:
        raise ValueError("another angle than the data are for")
    with mpmath.workdps(40):
        return _simple(mpmath.diff(lambda t: abs(value + slope * (t - at)), at))


def _s03(q) -> str:
    """Each option is compared with the numerical slope of the curve at three angles."""
    curve = fit(r"For the spiral \\\(r = (.*)\\\), which of these is .*", texts(q)[0])[1]
    r = _radius(curve)
    right = []
    with mpmath.workdps(40):
        points = [mpmath.mpf(p) for p in ("0.4", "1.3", "2.9")]
        truths = [_slope(r, t) for t in points]
        for identifier, content in options(q):
            option = _radius(formula(content))
            if all(near(option(t), v, "1e-10") for t, v in zip(points, truths)):
                right.append(identifier)
    return one(right)


def _s04(q) -> str:
    found = fit(
        r"The polar curve \\\(r = (.*)\\\) passes through the origin when \\\(\\theta = (.*)\\\)\.",
        texts(q)[0],
    )
    r, at = _radius(found[1]), _angle(found[2])
    with mpmath.workdps(40):
        if abs(r(at)) > mpmath.mpf("1e-20"):
            raise ValueError("not at the origin there")
        slope = _slope(r, at)
        return one(
            [
                i
                for i, content in options(q)
                if near(mathread.read_expr(formula(content))(), slope, "1e-9")
            ]
        )


def _s05(q) -> Fraction:
    lead = fit(
        r"A particle moves along the polar curve \\\(r = (.*)\\\) so that "
        r"\\\(\\frac\{d\\theta\}\{dt\} = (\d+)\\\)\.",
        texts(q)[0],
    )
    at = _angle(
        fit(r"What is \\\(\\frac\{dx\}\{dt\}\\\) when \\\(\\theta = (.*)\\\)\?", texts(q)[1])[1]
    )
    r, speed = _radius(lead[1]), int(lead[2])
    with mpmath.workdps(40):

        def x(t):
            angle = at + speed * t
            return r(angle) * mpmath.cos(angle)

        return _simple(mpmath.diff(x, 0))


def _s06(q) -> str:
    """The height is sampled along the printed part of the curve and the best place refined."""
    lead = fit(
        r"Consider the part of the curve \\\(r = (.*)\\\) with \\\(0 \\le \\theta \\le "
        r"\\pi\\\)\.",
        texts(q)[0],
    )
    r = _radius(lead[1])
    with mpmath.workdps(40):

        def height(t):
            return r(t) * mpmath.sin(t)

        start = max(mpmath.linspace(0, mpmath.pi, 721), key=height)
        top = height(mpmath.findroot(lambda t: mpmath.diff(height, t), start))
        right = [
            identifier
            for identifier, content in q.options.items()
            if near(mathread.read_expr(content[0]["tex"])(), top, "1e-12")
        ]
    return one(right)


CHECKS = {
    "s01": when_asked(
        [
            r"For the polar curve \\\(r = .*\\\), \\\(x = r\\cos\\theta\\\)\.",
            r"What is \\\(\\frac\{dx\}\{d\\theta\}\\\) at \\\(\\theta = .*\\\)\?",
        ],
        _s01,
    ),
    "s02": when_asked(
        [
            r"A polar curve \\\(r = f\(\\theta\)\\\) has \\\(f\(\d+\) = -?\d+\\\) and "
            r"\\\(f'\(\d+\) = -?\d+\\\)\.",
            r"At \\\(\\theta = \d+\\\), what is the rate of change, with respect to "
            r"\\\(\\theta\\\), "
            r"of the distance from the origin to the point on the curve\?",
        ],
        _s02,
    ),
    "s03": when_asked(
        [r"For the spiral \\\(r = .*\\\), which of these is \\\(\\frac\{dy\}\{dx\}\\\)\?"],
        _s03,
    ),
    "s04": when_asked(
        [
            r"The polar curve \\\(r = .*\\\) passes through the origin when \\\(\\theta = .*\\\)\.",
            r"What is the slope of the line tangent to the curve there\?",
        ],
        _s04,
    ),
    "s05": when_asked(
        [
            r"A particle moves along the polar curve \\\(r = .*\\\) so that "
            r"\\\(\\frac\{d\\theta\}\{dt\} = \d+\\\)\.",
            r"What is \\\(\\frac\{dx\}\{dt\}\\\) when \\\(\\theta = .*\\\)\?",
        ],
        _s05,
    ),
    "s06": when_asked(
        [
            r"Consider the part of the curve \\\(r = .*\\\) with \\\(0 \\le \\theta \\le "
            r"\\pi\\\)\.",
            r"What is the greatest \\\(y\\\)-coordinate of a point on it\?",
        ],
        _s06,
    ),
}
