"""Machine checks of the hand-written questions on motion in the plane.

Each check works from the printed velocity by numbers.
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
    vector,
    when_asked,
)

LEAD = r"A particle moves in the xy-plane with velocity \\\(v\(t\) = (.*)\\\)"


def _parts(tex: str) -> list:
    return [
        (lambda t, e=mathread.read_expr(part): e(t=t) if e.variables else e())
        for part in vector(tex)
    ]


def _simple(value, tolerance: str = "1e-10") -> Fraction:
    exact = Fraction(mpmath.nstr(value, 20)).limit_denominator(100)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, tolerance):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _s01(q) -> Fraction:
    f, g = _parts(fit(LEAD + r"\.", texts(q)[0])[1])
    at = int(fit(r"What is the speed of the particle at \\\(t = (\d+)\\\)\?", texts(q)[1])[1])
    with mpmath.workdps(30):
        return _simple(mpmath.hypot(f(at), g(at)))


def _s02(q) -> str:
    """Each option time is put into both components."""
    f, g = _parts(fit(LEAD + r"\.", texts(q)[0])[1])
    right = []
    for identifier, content in options(q):
        t = mathread.read_expr(formula(content))()
        if abs(f(t)) < 1e-9 and abs(g(t)) < 1e-9:
            right.append(identifier)
    return one(right)


def _s03(q) -> Fraction:
    lead = fit(
        LEAD + r", and at \\\(t = 0\\\) it is at \\\(\\left\((-?\d+), (-?\d+)\\right\)\\\)\.",
        texts(q)[0],
    )
    at = int(fit(r"How far is it from its starting point at \\\(t = (\d+)\\\)\?", texts(q)[1])[1])
    with mpmath.workdps(30):
        moved = [mpmath.quad(h, [0, at]) for h in _parts(lead[1])]
        return _simple(mpmath.hypot(*moved))


def _s04(q) -> Fraction:
    """A polyline through many of the printed positions."""
    found = fit(
        r"A particle is at \\\(\\left\((.*), (.*)\\right\)\\\) in the xy-plane at time "
        r"\\\(t\\\)\.",
        texts(q)[0],
    )
    x, y = (mathread.read_expr(found[i]) for i in (1, 2))
    with mpmath.workdps(20):
        steps = 20000
        places = [(x(t=t), y(t=t)) for t in mpmath.linspace(0, 2 * mpmath.pi, steps + 1)]
        total = mpmath.fsum(
            mpmath.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(places, places[1:])
        )
        return _simple(total, "1e-6")


def _s05(q) -> Fraction:
    f, g = _parts(fit(LEAD + r" for \\\(t \\ge 0\\\)\.", texts(q)[0])[1])
    with mpmath.workdps(40):
        low, high = mpmath.mpf(0), mpmath.mpf(100)
        for _ in range(160):
            left, right = low + (high - low) / 3, high - (high - low) / 3
            if mpmath.hypot(f(left), g(left)) < mpmath.hypot(f(right), g(right)):
                high = right
            else:
                low = left
        return _simple(low, "1e-8")


CHECKS = {
    "s01": when_asked(
        [LEAD + r"\.", r"What is the speed of the particle at \\\(t = \d+\\\)\?"], _s01
    ),
    "s02": when_asked([LEAD + r"\.", r"At which of these times is the particle at rest\?"], _s02),
    "s03": when_asked(
        [
            LEAD + r", and at \\\(t = 0\\\) it is at \\\(\\left\(-?\d+, -?\d+\\right\)\\\)\.",
            r"How far is it from its starting point at \\\(t = \d+\\\)\?",
        ],
        _s03,
    ),
    "s04": when_asked(
        [
            r"A particle is at \\\(\\left\(.*, .*\\right\)\\\) in the xy-plane at time "
            r"\\\(t\\\)\.",
            r"What is the total distance it travels for \\\(0 \\le t \\le 2\\pi\\\)\?",
        ],
        _s04,
    ),
    "s05": when_asked(
        [LEAD + r" for \\\(t \\ge 0\\\)\.", r"At what time is its speed least\?"], _s05
    ),
}
