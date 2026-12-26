"""Machine checks of the hand-written questions on derivatives of inverse functions.

Each check inverts a function numerically and differentiates the inverse, without using the
reciprocal rule.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import plain_text
from apcy.trainer.templates.bc._b549_read import fit, near, one, texts, when_asked


def _inverse(f, y, start):
    return mpmath.findroot(lambda t: f(t) - y, mpmath.mpf(start))


def _exact(value) -> Fraction:
    return Fraction(mpmath.nstr(value, 20)).limit_denominator(1000)


def _s01(q) -> str:
    """Each option is worked out for f = x^3 + x and compared with the slope of its inverse."""

    def f(t):
        return t**3 + t

    def slope(t):
        return 3 * t**2 + 1

    right = []
    with mpmath.workdps(30):
        x = mpmath.mpf("2.7")
        g = _inverse(f, x, "1")
        truth = mpmath.diff(lambda y: _inverse(f, y, "1"), x)
        for identifier, content in q.options.items():
            (block,) = content
            tex = (
                block["tex"]
                .replace(r"f'\left(g(x)\right)", rf"\left({mpmath.nstr(slope(g), 30)}\right)")
                .replace(r"f'\left(x\right)", rf"\left({mpmath.nstr(slope(x), 30)}\right)")
                .replace("f(x)", rf"\left({mpmath.nstr(f(x), 30)}\right)")
            )
            if near(mathread.read_expr(tex)(), truth, "1e-12"):
                right.append(identifier)
    return one(right)


def _formula(q):
    expr = mathread.read_expr(q.stem[1]["tex"].partition(" = ")[2])
    return lambda t: expr(x=t)


def _s02(q) -> Fraction:
    f = _formula(q)
    b = int(fit(r"What is \\\(g'\((-?\d+)\)\\\)\?", texts(q)[-1])[1])
    with mpmath.workdps(30):
        return _exact(mpmath.diff(lambda y: _inverse(f, y, "0.5"), mpmath.mpf(b)))


def _s03(q) -> Fraction:
    """A function g with the printed tangent line is inverted and differentiated."""
    line = mathread.read_expr(q.stem[1]["tex"].partition(" = ")[2])
    point = fit(r".*at the point \\\(\((-?\d+), (-?\d+)\)\\\) is shown below\.", texts(q)[0])
    x0, y0 = int(point[1]), int(point[2])
    at = int(fit(r"What is \\\(f'\((-?\d+)\)\\\)\?", texts(q)[-1])[1])
    if at != y0 or line(x=x0) != y0:
        raise ValueError("the point is not where the question looks")

    def g(t):
        return line(x=t) + (t - x0) ** 2 / 9

    with mpmath.workdps(30):
        return _exact(mpmath.diff(lambda y: _inverse(g, y, x0), mpmath.mpf(at)))


def _s05(q) -> str:
    """The point where the printed f is level is found, and the graph of its inverse is read
    there."""
    f = _formula(q)
    with mpmath.workdps(30):
        # f increases, so its derivative is least, and 0, where the second derivative is 0.
        x = mpmath.findroot(lambda t: mpmath.diff(f, t, 2), mpmath.mpf("0.3"))
        if abs(mpmath.diff(f, x)) > mpmath.mpf("1e-10"):
            raise ValueError("f is level nowhere")
        point = (_exact(f(x)), _exact(x))
    right = []
    for identifier, content in q.options.items():
        found = fit(
            r"It has a (vertical|horizontal) tangent line at \\\(\((-?\d+), (-?\d+)\)\\\)\.",
            plain_text(content),
        )
        if found[1] == "vertical" and (int(found[2]), int(found[3])) == point:
            right.append(identifier)
    return one(right)


def _s06(q) -> Fraction:
    """The graph is read from its description, inverted by bisection and differentiated."""
    ends = fit(
        r".* starts at \((\d+), (\d+)\), rises in a straight segment to \((\d+), (\d+)\), and "
        r"then rises less steeply in a straight segment to \((\d+), (\d+)\)\.",
        q.stem[0]["long_description"],
    )
    x0, y0, x1, y1, x2, y2 = (int(ends[i]) for i in range(1, 7))

    def f(t):
        if t <= x1:
            return y0 + (t - x0) * (y1 - y0) / mpmath.mpf(x1 - x0)
        return y1 + (t - x1) * (y2 - y1) / mpmath.mpf(x2 - x1)

    def g(value):
        low, high = mpmath.mpf(x0), mpmath.mpf(x2)
        for _ in range(120):
            middle = (low + high) / 2
            low, high = (middle, high) if f(middle) < value else (low, middle)
        return low

    b = int(fit(r".*What is \\\(g'\((-?\d+)\)\\\)\?", texts(q)[-1])[1])
    with mpmath.workdps(30):
        step = mpmath.mpf("1e-8")
        return _exact((g(b + step) - g(b - step)) / (2 * step))


def _s04(q) -> Fraction:
    f = _formula(q)
    b = int(fit(r"What is \\\(h'\((-?\d+)\)\\\)\?", texts(q)[-1])[1])
    with mpmath.workdps(30):
        return _exact(mpmath.diff(lambda y: _inverse(f, y, "0.5") ** 3, mpmath.mpf(b)))


CHECKS = {
    "s01": when_asked(
        [
            r"The function \\\(f\\\) is differentiable, with \\\(f'\(x\) > 0\\\) for every "
            r"\\\(x\\\), and \\\(g\\\) is its inverse\.",
            r"Which of these is \\\(g'\(x\)\\\)\?",
        ],
        _s01,
    ),
    "s02": when_asked(
        [
            r"Let \\\(g\\\) be the inverse of the function below\.",
            r"f\(x\) = .*",
            r"What is \\\(g'\(-?\d+\)\\\)\?",
        ],
        _s02,
    ),
    "s03": when_asked(
        [
            r"The function \\\(f\\\) is increasing and differentiable, and \\\(g\\\) is its "
            r"inverse\. The line tangent to the graph of \\\(g\\\) at the point "
            r"\\\(\(-?\d+, -?\d+\)\\\) is shown below\.",
            r"y = .*",
            r"What is \\\(f'\(-?\d+\)\\\)\?",
        ],
        _s03,
    ),
    "s04": when_asked(
        [
            r"Let \\\(g\\\) be the inverse of the function below, and let "
            r"\\\(h\(x\) = \\left\(g\(x\)\\right\)\^\{3\}\\\)\.",
            r"f\(x\) = .*",
            r"What is \\\(h'\(-?\d+\)\\\)\?",
        ],
        _s04,
    ),
    "s05": when_asked(
        [
            r"The function below is increasing, and \\\(g\\\) is its inverse\.",
            r"f\(x\) = .*",
            r"Which of these is true of the graph of \\\(g\\\)\?",
        ],
        _s05,
    ),
    "s06": when_asked(
        [
            r"Graph of an increasing function f made of two straight segments, .*",
            r"The graph of \\\(f\\\) is shown, and \\\(g\\\) is the inverse of "
            r"\\\(f\\\)\. What is \\\(g'\(-?\d+\)\\\)\?",
        ],
        _s06,
    ),
}
