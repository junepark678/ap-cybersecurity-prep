"""Machine checks of the written questions of bc-u2-tangent-line (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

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
    p, v = page(
        q,
        r"\\\(P\\\)\ is\ the\ point\ \\\(\((.+?),\ (.+?)\)\\\),\ below\ the\ parabola\ \\\(y\ =\ x\^\{2\}\\\)\.\ What\ is\ the\ sum\ of\ the\ slopes\ of\ the\ two\ tangent\ lines\ through\ \\\(P\\\)\?",
    )
    return answer(
        q,
        frac(
            sum(
                2 * bisect(lambda a: a * a - 2 * a * int(p) + int(v), lo, hi)
                for lo, hi in ((-9, int(p)), (int(p), 11))
            )
        ),
    )


CHECKS = {"s07": _s07, "s09": _s09, "s10": _s10, "s12": _s12, "s13": _s13, "s14": _s14, "s15": _s15}
