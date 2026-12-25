"""Machine checks of the hand-written polar area questions.

The checks do not use half the integral of r squared to judge an area: they sample points of the
curve and take the area of the polygon those points make with the pole. The template module of the
strand has its own solvers; this file holds only the checks, so its name starts with ``_``.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import plain_text

SAMPLES = 4000


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _points(r, low: float, high: float, n: int = SAMPLES) -> list[tuple]:
    angles = (low + (high - low) * i / n for i in range(n + 1))
    return [(r(t) * math.cos(t), r(t) * math.sin(t)) for t in angles]


def _enclosed(points: list[tuple]) -> float:
    """The area of the polygon from the pole through the points and back."""
    ring = [(0.0, 0.0), *points]
    return abs(sum(a * d - c * b for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]))) / 2


def _close(a: float, b: float) -> bool:
    return abs(a - b) < 5e-3


def _cosine(tex: str):
    """A printed r as a function of a float angle."""
    expr = mathread.read_expr(tex)
    return lambda t: float(expr(theta=mpmath.mpf(t)))


def _runs(r, keep) -> list[list[tuple]]:
    """The runs of the curve, over one turn, where ``keep(r, x, y)`` holds with one sign of r."""
    found, current, sign = [], [], 0
    for i in range(SAMPLES * 4 + 1):
        t = 2 * math.pi * i / (SAMPLES * 4)
        value = r(t)
        x, y = value * math.cos(t), value * math.sin(t)
        here = (1 if value > 0 else -1) if keep(value, x, y) else 0
        if here != sign:
            if current:
                found.append(current)
            current, sign = [], here
        if here:
            current.append((x, y))
    if current:
        found.append(current)
    return found


def _check_s01(q) -> str:
    """Each option is an interval of theta: the right one draws points only below the pole, within
    45 degrees of straight down, and ends at the pole."""
    if plain_text([q.stem[-1]]) != (
        r"The area of the shaded petal is found from \(\frac{1}{2}\int r^{2} \, d\theta\). Which "
        r"values of \(\theta\) trace that petal exactly once?"
    ):
        raise ValueError("another question")
    figure = q.stem[0]
    if "r = 3 cos 2θ" not in figure["caption"] or "negative y-axis" not in figure["alt"]:
        raise ValueError("another figure")
    right = []
    for identifier, content in q.options.items():
        low, high = re.fullmatch(
            r"\\\((.*) \\le \\theta \\le (.*)\\\)", plain_text(content)
        ).groups()
        low, high = (float(mathread.read_expr(end)()) for end in (low, high))
        points = _points(lambda t: 3 * math.cos(2 * t), low, high, 200)
        if all(math.hypot(*p) < 1e-9 for p in (points[0], points[-1])) and all(
            y < 1e-9 and abs(x) <= -y + 1e-9 for x, y in points
        ):
            right.append(identifier)
    return _only(right)


def _check_s02(q) -> str:
    """The shaded area as the upper part under the outer loop less that under the inner loop."""
    if plain_text([q.stem[-1]]) != (
        r"For the curve shown, \(r = 1 + 2\cos\theta\). Which expression gives the area of the "
        "shaded region?"
    ):
        raise ValueError("another question")
    r = _cosine(r"1 + 2\cos\theta")
    upper = _runs(r, lambda value, x, y: y > 0)
    sizes = sorted(_enclosed(run) for run in upper)
    if len(sizes) != 2:
        raise ValueError("not two loops above the axis")
    shaded = sizes[1] - sizes[0]
    right = []
    for identifier, content in q.options.items():
        (block,) = content
        tex = block["tex"].replace("r^{2}", r"\left(1 + 2\cos\theta\right)^{2}")
        if _close(float(mathread.read_expr(tex)()), shaded):
            right.append(identifier)
    return _only(right)


def _check_s03(q) -> str:
    if plain_text([q.stem[-1]]) != "Which of these is equal to the integral shown?":
        raise ValueError("another question")
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    curve = re.match(
        r"The curve \\\(r = (.*?)\\\) has an outer loop and an inner loop\.", plain_text(q.stem[:1])
    )
    if curve is None:
        raise ValueError("another curve")
    r = _cosine(curve[1])
    loops = sorted(_enclosed(run) for run in _runs(r, lambda value, x, y: value != 0))
    # The outer loop is met in two runs, one at each end of the turn.
    negative = _enclosed(next(run for run in _runs(r, lambda v, x, y: v < 0)))
    outer = sum(loops) - negative
    value = float(mathread.read_expr(tex)())
    right = []
    for identifier, content in q.options.items():
        (block,) = content
        said = mathread.read_expr(block["tex"])
        number = float(said(**{n: {"A": outer, "B": negative}[n] for n in said.variables}))
        if _close(number, value):
            right.append(identifier)
    return _only(right)


def _check_s04(q) -> int:
    """Builds a positive function with the two printed integrals and measures its region."""
    text = plain_text(q.stem[:1])
    (block,) = [b for b in q.stem if b["type"] == "math-display"]
    first, second = (int(n) for n in re.findall(r"d\\theta = (\d+)", block["tex"]))
    asked = (
        r"What is the area of the region bounded by \(r = f(\theta)\) and the rays "
        r"\(\theta = 0\) and \(\theta = \frac{\pi}{2}\)?"
    )
    if plain_text([q.stem[-1]]) != asked or r"f(\theta) \ge 0" not in text:
        raise ValueError("another question")
    end = math.pi / 2
    mean = first / end
    swing = math.sqrt(2 * (second / end - mean**2))
    if swing >= mean:
        raise ValueError("no positive function has these integrals")

    def f(t: float) -> float:
        return mean + swing * math.cos(4 * t)

    area = _enclosed(_points(f, 0, end))
    return Fraction(area).limit_denominator(100)


def _check_s05(q) -> Fraction:
    if (
        plain_text(q.stem[:1])
        != (
            r"A region is bounded by the curve \(r = \theta\) and the rays \(\theta = 0\) and "
            r"\(\theta = k\), where \(0 < k < 2\pi\)."
        )
        or plain_text([q.stem[-1]]) != r"The area of the region is 36. What is \(k\)?"
    ):
        raise ValueError("another question")
    low, high = 0.1, 2 * math.pi
    for _ in range(40):
        middle = (low + high) / 2
        if _enclosed(_points(lambda t: t, 0, middle)) < 36:
            low = middle
        else:
            high = middle
    return Fraction(low).limit_denominator(100)


CHECKS = {
    "s01": _check_s01,
    "s02": _check_s02,
    "s03": _check_s03,
    "s04": _check_s04,
    "s05": _check_s05,
}
