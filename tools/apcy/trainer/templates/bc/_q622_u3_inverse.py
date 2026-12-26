"""Machine checks of the written questions of bc-u3-inverse (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

import re

from apcy.trainer.templates.bc._q622 import Fraction, answer, frac, need, page, points, row


def _s08(q) -> str:
    (v,) = page(
        q,
        r"\\\(f\\\)\ is\ differentiable\ and\ one\-to\-one,\ with\ inverse\ \\\(g\\\)\.\ Which\ fact\ guarantees\ that\ \\\(g'\((.+?)\)\\\)\ exists\?",
    )
    return answer(q, rf"\(f(3) = {v}\) and \(f'(3) \neq 0\).")


def _s12(q) -> str:
    (v,) = page(
        q,
        r"\\\(g\\\)\ is\ the\ inverse\ of\ \\\(f\(x\)\ =\ x\^\{3\}\ \+\ x\\\)\.\ What\ is\ \\\(g''\((.+?)\)\\\)\?",
    )
    return answer(
        q,
        frac(
            (lambda x: -6 * x / (3 * x * x + 1) ** 3)(
                Fraction(next(x for x in range(-9, 10) if x**3 + x == int(v)))
            )
        ),
    )


def _s13(q) -> str:
    a, b, c, m = page(
        q,
        r"\\\(f\\\)\ is\ increasing,\ \\\(f\((.+?)\)\ =\ (.+?)\\\)\ and\ \\\(f'\(6\)\ =\ (.+?)\\\)\.\ Let\ \\\(h\(x\)\ =\ f\((.+?)x\)\\\)\ and\ let\ \\\(k\\\)\ be\ the\ inverse\ of\ \\\(h\\\)\.\ What\ is\ \\\(k'\(7\)\\\)\?",
    )
    need(int(a) == 6)
    return answer(q, frac(Fraction(1, int(m) * int(c))) if b == "7" else "no")


def _s14(q) -> str:
    g, a = page(
        q,
        r"The\ graph\ of\ the\ decreasing\ function\ \\\(f\\\)\ and\ its\ tangent\ line\ at\ \\\(\(2,\ 3\)\\\),\ dashed,\ are\ shown\.",
        r"FIGURE (.*)",
        r"\\\(g\\\)\ is\ the\ inverse\ of\ \\\(f\\\)\.\ What\ is\ the\ derivative\ of\ \\\(x\^\{2\}\ g\(x\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
    )
    need(
        (2, 3) in points(g)[:3]
        and [y for _, y in points(g)[:3]] == sorted((y for _, y in points(g)[:3]), reverse=True)
        and [x for x, _ in points(g)[:3]] == sorted({x for x, _ in points(g)[:3]})
    )
    return answer(
        q,
        frac(2 * int(a) * 2 + int(a) ** 2 * Fraction(1, -2))
        if "(1, 5), (2, 3) and (3, 1)" in g
        else "no",
    )


def _s15(q) -> str:
    t,a = page(
        q,
        r"The\ function\ \\\(f\\\)\ is\ increasing\ and\ differentiable,\ and\ \\\(g\\\)\ is\ its\ inverse\.\ The\ table\ gives\ values\ of\ \\\(f\\\)\ and\ \\\(f'\\\)\.",
        r"(TABLE .*)",
        r"What\ is\ the\ derivative\ of\ \\\(g\(g\(x\)\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
    )
    slope, value = row(t, "f'(x)"), row(t, "f(x)")
    back = {out: at for at, out in value.items()}
    return answer(q, str(Fraction(1, slope[back[back[int(a)]]] * slope[back[int(a)]])))


CHECKS = {"s08": _s08, "s12": _s12, "s13": _s13, "s14": _s14, "s15": _s15}
