"""Machine checks of the hand-written questions on arc length.

Each check takes the length of a polyline through many points of the printed curve.
"""

from __future__ import annotations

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


def _of_t(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(t=t) if expr.variables else expr()


def _polyline(x, y, a, b, pieces: int):
    places = [a + (b - a) * mpmath.mpf(i) / pieces for i in range(pieces + 1)]
    points = [(x(t), y(t)) for t in places]
    return mpmath.fsum(mpmath.hypot(u[0] - v[0], u[1] - v[1]) for u, v in zip(points, points[1:]))


def _length(x, y, a, b):
    coarse, fine = _polyline(x, y, a, b, 2048), _polyline(x, y, a, b, 4096)
    return fine + (fine - coarse) / 3


def _given(text: str, pattern: str) -> tuple:
    found = fit(pattern, text)
    x, y = _of_t(found[1]), _of_t(found[2])
    return x, y, mathread.read_expr(found[3])(), mathread.read_expr(found[4])()


def _whole(value, tolerance: str = "1e-6") -> int:
    if not near(value, mpmath.nint(value), tolerance):
        raise ValueError(f"not a whole number: {value}")
    return int(mpmath.nint(value))


CURVE = r"A curve has \\\(x = (.*)\\\) and \\\(y = (.*)\\\) for \\\((.*) \\le t \\le (.*)\\\)\."


def _s01(q) -> str:
    """The speed is taken from the printed coordinates and added up over the printed times."""
    found = fit(
        r"A point has \\\(x = (.*)\\\) and \\\(y = (.*)\\\) at time \\\(t\\\), for "
        r"\\\(0 \\le t \\le 2\\pi\\\)\.",
        texts(q)[0],
    )
    x, y = (mathread.read_expr(found[i]) for i in (1, 2))
    with mpmath.workdps(30):
        travelled = mpmath.quad(
            lambda t: mpmath.hypot(
                mpmath.diff(lambda u: x(t=u), t), mpmath.diff(lambda u: y(t=u), t)
            ),
            mpmath.linspace(0, 2 * mpmath.pi, 9),
        )
        return one(
            [
                identifier
                for identifier, content in options(q)
                if near(mathread.read_expr(formula(content))(), travelled, "1e-12")
            ]
        )


def _s02(q) -> int:
    with mpmath.workdps(20):
        x, y, a, b = _given(
            texts(q)[0],
            r"The curve \\\(x = (.*)\\\), \\\(y = (.*)\\\), for \\\((.*) \\le t \\le (.*)\\\), is "
            r"a circle traced once\.",
        )
        return _whole(_length(x, y, a, b) / mpmath.pi)


def _s04(q) -> str:
    with mpmath.workdps(20):
        x, y, a, b = _given(texts(q)[0], CURVE)
        length = _length(x, y, a, b)
        return one(
            [
                i
                for i, content in options(q)
                if near(mathread.read_expr(formula(content))(), length, "1e-6")
            ]
        )


def _s05(q) -> int:
    with mpmath.workdps(20):
        x, y, a, b = _given(texts(q)[0], CURVE)
        return _whole(_length(x, y, a, b))


LENGTH_LEAD = r"A curve has \\\(x = .*\\\) and \\\(y = .*\\\) for \\\(.* \\le t \\le .*\\\)\."

CHECKS = {
    "s01": when_asked(
        [
            r"A point has \\\(x = .*\\\) and \\\(y = .*\\\) at time \\\(t\\\), for "
            r"\\\(0 \\le t \\le 2\\pi\\\)\.",
            r"What is \\\(\\int_\{0\}\^\{2\\pi\} "
            r"\\sqrt\{x'\(t\)\^\{2\} \+ y'\(t\)\^\{2\}\}\\,dt\\\)\?",
        ],
        _s01,
    ),
    "s02": when_asked(
        [
            r"The curve \\\(x = .*\\\), \\\(y = .*\\\), for \\\(.* \\le t \\le .*\\\), is a circle "
            r"traced once\.",
            r"Its length is \\\(k\\pi\\\)\. What is k\?",
        ],
        _s02,
    ),
    "s03": when_asked([LENGTH_LEAD, r"Which of these is its length\?"], _s04),
    "s04": when_asked([LENGTH_LEAD, r"Which of these is its length\?"], _s04),
    "s05": when_asked([LENGTH_LEAD, r"What is its length\?"], _s05),
}
