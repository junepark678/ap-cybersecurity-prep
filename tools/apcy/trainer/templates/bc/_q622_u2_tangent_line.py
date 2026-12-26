"""Machine checks of the written questions of bc-u2-tangent-line (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

import re

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    bisect,
    frac,
    need,
    options_where,
    page,
    points,
    row,
)


def _s07(q) -> str:
    a, g, asked = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ and\ its\ tangent\ line\ at\ \\\(x\ =\ (.+?)\\\),\ dashed,\ are\ shown\.",
        r"FIGURE (.*)",
        r"What\ is\ \\\(f'\((.+?)\)\\\)\?",
    )
    curve, line = g.split(" The tangent line, drawn dashed, passes through ")
    on = [(Fraction(str(x)), Fraction(str(y))) for x, y in points(line)]
    (x0, y0), (x1, y1) = on[0], on[-1]
    slope = (y1 - y0) / (x1 - x0)
    # The named points lie on one line, and it meets the curve at the point asked about.
    need(a == asked and len(on) >= 2 and all(y == y0 + slope * (x - x0) for x, y in on))
    need(any(x == int(a) and (float(x), float(y)) in points(curve) for x, y in on))
    return answer(q, frac(slope))


def _s09(q) -> str:
    (t,) = page(
        q,
        r"The\ table\ gives\ values\ of\ a\ differentiable\ function\ \\\(f\\\)\.",
        r"(TABLE .*)",
        r"At\ which\ of\ these\ points\ of\ the\ graph\ of\ \\\(f\\\)\ does\ the\ tangent\ line\ pass\ through\ the\ origin\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda o: (lambda a: row(t, "f(a)")[a] == a * row(t, "f'(a)")[a])(
                int(o.split(",")[0].strip("( "))
            ),
        ),
    )


def _s10(q) -> str:
    a, b = page(
        q,
        r"The\ tangent\ lines\ to\ \\\(y\ =\ x\^\{2\}\ \+\ x\\\)\ at\ \\\(x\ =\ (.+?)\\\)\ and\ at\ \\\(x\ =\ (.+?)\\\)\ meet\ at\ one\ point\.\ What\ is\ its\ \\\(y\\\)\-coordinate\?",
    )
    return answer(
        q,
        frac(
            (2 * int(a) + 1)
            * bisect(
                lambda x: (
                    ((2 * int(a) + 1) * x - int(a) ** 2) - ((2 * int(b) + 1) * x - int(b) ** 2)
                ),
                int(a),
                int(b),
            )
            - int(a) ** 2
        ),
    )


def _s12(q) -> str:
    a, b = page(
        q,
        r"The\ tangent\ line\ to\ the\ graph\ of\ \\\(f\\\)\ at\ \\\(x\ =\ 1\\\)\ is\ \\\(y\ =\ (.+?)x\ \+\ (.+?)\\\)\.\ Which\ is\ the\ tangent\ line\ to\ \\\(g\(x\)\ =\ f\(x\)\ \+\ x\^\{2\}\\\)\ at\ \\\(x\ =\ 1\\\)\?",
    )
    return answer(
        q, (lambda v, s: rf"\(y = {s}x\)" if v == s else "no")(int(a) + int(b) + 1, int(a) + 2)
    )


def _s13(q) -> str:
    (a,) = page(
        q,
        r"The\ tangent\ line\ to\ \\\(y\ =\ \\frac\{1\}\{x\^\{2\}\}\\\)\ at\ \\\(x\ =\ (.+?)\\\)\ forms\ a\ triangle\ with\ the\ two\ axes\.\ What\ is\ its\ area\?",
    )
    return answer(
        q,
        (lambda v, s: frac((int(a) - v / s) * (v - s * int(a)) / 2))(
            1 / Fraction(int(a)) ** 2, Fraction(-2, int(a) ** 3)
        ),
    )


def _s14(q) -> str:
    b, c = page(
        q,
        r"Two\ lines\ are\ tangent\ to\ both\ \\\(y\ =\ x\^\{2\}\\\)\ and\ \\\(y\ =\ \-x\^\{2\}\ \+\ (.+?)x\ \-\ (.+?)\\\)\.\ What\ is\ the\ product\ of\ their\ slopes\?",
    )
    return answer(
        q,
        frac(
            (lambda s: 4 * s[0] * s[1])(
                [a for a in range(-20, 21) if (2 * a - int(b)) ** 2 - 4 * (int(c) - a * a) == 0]
            )
        ),
    )


def _s15(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ a\ parabola\.",
        r"FIGURE (.*)",
        r"Through\ which\ marked\ point\ do\ exactly\ two\ tangent\ lines\ of\ the\ graph\ pass\?",
    )
    n = r"(−?\d+)"
    (vx, vy), (px, py) = [
        (int(a.replace("−", "-")), int(b.replace("−", "-")))
        for a, b in (
            re.search(rf"lowest point \({n}, {n}\)", g).groups(),
            re.search(rf"through \({n}, {n}\)", g).groups(),
        )
    ]
    k = Fraction(py - vy, (px - vx) ** 2)
    marks = {name: (int(x), int(y)) for name, x, y in re.findall(r"([PQRS])\((\d), (\d)\)", g)}
    need(len(marks) == 4)

    def good(name: str) -> bool:
        x, y = marks[name]
        # tangents at a through (x, y): a quadratic in a with discriminant 4k(k(x-vx)^2 + vy - y)
        return k * (x - vx) ** 2 + vy - y > 0

    return answer(q, options_where(q, good))


CHECKS = {"s07": _s07, "s09": _s09, "s10": _s10, "s12": _s12, "s13": _s13, "s14": _s14, "s15": _s15}
