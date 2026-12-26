"""Machine checks of the hand-written questions on areas between polar curves.

Each check finds the region on every ray from the pole and integrates, or tries angles.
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


def _curve(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(theta=t) if expr.variables else expr()


def _area(low, high, start, end) -> mpmath.mpf:
    """The sectors between two radii, both taken as 0 where negative."""
    return (
        mpmath.quad(
            lambda t: max(high(t), 0) ** 2 - max(low(t), 0) ** 2,
            mpmath.linspace(start, end, 13),
        )
        / 2
    )


def _simple(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 20)).limit_denominator(100)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-10"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _s01(q) -> str:
    """Each formula is worked out for one pair of curves and compared with the area found by
    triangles from the pole."""
    with mpmath.workdps(20):
        f, g = (lambda t: 3 + mpmath.sin(t)), (lambda t: mpmath.mpf(1))
        a, b = mpmath.mpf(0), mpmath.mpf(2)

        def fan(r, pieces=4000):
            step = (b - a) / pieces
            return mpmath.fsum(
                r(a + i * step) * r(a + (i + 1) * step) * mpmath.sin(step) / 2
                for i in range(pieces)
            )

        truth = fan(f) - fan(g)
        right = []
        for identifier, content in options(q):
            found = fit(
                r"(\\frac\{1\}\{2\})?\\int_\{\\alpha\}\^\{\\beta\} (.*) \\, d\\theta",
                formula(content),
            )
            half = mpmath.mpf("0.5") if found[1] else 1
            body = {
                r"\left(f(\theta)^{2} - g(\theta)^{2}\right)": lambda t: f(t) ** 2 - g(t) ** 2,
                r"\left(f(\theta) - g(\theta)\right)^{2}": lambda t: (f(t) - g(t)) ** 2,
            }[found[2]]
            if near(half * mpmath.quad(body, [a, b]), truth, "1e-5"):
                right.append(identifier)
    return one(right)


def _s02(q) -> Fraction:
    found = fit(
        r"A region lies outside \\\(r = (.*)\\\) and inside \\\(r = (.*)\\\), for "
        r"\\\((.*) \\le \\theta \\le (.*)\\\)\. Its area is \\\(k\\pi\\\)\. What is k\?",
        texts(q)[0],
    )
    with mpmath.workdps(30):
        start, end = (mathread.read_expr(found[i])() for i in (3, 4))
        return _simple(_area(_curve(found[1]), _curve(found[2]), start, end) / mpmath.pi)


def _s03(q) -> str:
    """The figure's two curves, as its caption names them."""
    block = q.stem[0]
    fit(r"The graphs of r = 3 cos θ \(dashed\) and r = 1 \+ cos θ \(solid\)\.", block["caption"])
    with mpmath.workdps(30):
        circle = _curve(r"3\cos\theta")
        heart = _curve(r"1 + \cos\theta")
        # Inside the circle and outside the cardioid: where the circle reaches farther.
        area = (
            mpmath.quad(
                lambda t: max(max(circle(t), 0) ** 2 - heart(t) ** 2, 0),
                mpmath.linspace(-mpmath.pi, mpmath.pi, 13),
            )
            / 2
        )
        right = [
            identifier
            for identifier, content in options(q)
            if near(mathread.read_expr(formula(content))(), area, "1e-8")
        ]
    return one(right)


def _s04(q) -> int:
    """Every point of the rose on the circle, told apart by where it is."""
    found = fit(
        r"How many points do the curves \\\(r = (.*)\\\) and \\\(r = (.*)\\\) have in common\?",
        texts(q)[0],
    )
    with mpmath.workdps(30):
        circle, rose = _curve(found[1])(0), _curve(found[2])
        places = []
        steps = 2880
        for i in range(steps):
            a, b = 2 * mpmath.pi * i / steps, 2 * mpmath.pi * (i + 1) / steps
            for side in (circle, -circle):
                if (rose(a) - side) * (rose(b) - side) <= 0:
                    t = mpmath.findroot(lambda t: rose(t) - side, (a, b), solver="anderson")
                    point = (rose(t) * mpmath.cos(t), rose(t) * mpmath.sin(t))
                    if not any(
                        mpmath.hypot(point[0] - p, point[1] - q_) < 1e-6 for p, q_ in places
                    ):
                        places.append(point)
        return len(places)


def _s05(q) -> str:
    found = fit(
        r"What is the area of the region inside both \\\(r = (.*)\\\) and \\\(r = (.*)\\\)\?",
        texts(q)[0],
    )
    first, second = _curve(found[1]), _curve(found[2])
    with mpmath.workdps(30):
        area = (
            mpmath.quad(
                lambda t: min(first(t), second(t)) ** 2, mpmath.linspace(0, 2 * mpmath.pi, 13)
            )
            / 2
        )
        return one(
            [
                i
                for i, content in options(q)
                if near(mathread.read_expr(formula(content))(), area, "1e-9")
            ]
        )


CHECKS = {
    "s01": when_asked(
        [
            r"For \\\(\\alpha \\le \\theta \\le \\beta\\\), with \\\(\\beta - \\alpha \\le "
            r"2\\pi\\\), a region lies outside \\\(r = g\(\\theta\)\\\) and inside "
            r"\\\(r = f\(\\theta\)\\\), where \\\(f\(\\theta\) > g\(\\theta\) > 0\\\)\. Which "
            r"expression is its area\?"
        ],
        _s01,
    ),
    "s02": when_asked(
        [
            r"A region lies outside \\\(r = .*\\\) and inside \\\(r = .*\\\), for "
            r"\\\(.* \\le \\theta \\le .*\\\)\. Its area is \\\(k\\pi\\\)\. What is k\?"
        ],
        _s02,
    ),
    "s03": when_asked(
        [
            r"Polar graphs of the circle r = 3 cos θ, drawn dashed, and the cardioid "
            r"r = 1 \+ cos θ, drawn solid\. The part inside the circle and outside the cardioid "
            r"is shaded\.",
            r"Which expression gives the area of the shaded region\?",
        ],
        _s03,
    ),
    "s04": when_asked(
        [r"How many points do the curves \\\(r = .*\\\) and \\\(r = .*\\\) have in common\?"],
        _s04,
    ),
    "s05": when_asked(
        [r"What is the area of the region inside both \\\(r = .*\\\) and \\\(r = .*\\\)\?"],
        _s05,
    ),
}
