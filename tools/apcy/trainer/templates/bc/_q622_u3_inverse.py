"""Machine checks of the written questions of bc-u3-inverse (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import Fraction, answer, d, frac, mpmath, page, row


def _s08(q) -> str:
    (v,) = page(
        q,
        r"\\\(f\\\)\ is\ differentiable\ and\ one\-to\-one,\ with\ inverse\ \\\(g\\\)\.\ Which\ fact\ guarantees\ that\ \\\(g'\((.+?)\)\\\)\ exists\?",
    )
    return answer(q, rf"\(f(3) = {v}\) and \(f'(3) \neq 0\).")


def _s09(q) -> str:
    a, t = page(
        q,
        r"\\\(g\\\)\ is\ the\ inverse\ of\ \\\(f\\\)\.\ The\ table\ gives\ values\ of\ \\\(g\\\)\ and\ \\\(g'\\\)\.\ What\ is\ \\\(f'\((.+?)\)\\\)\?",
        r"(TABLE .*)",
    )
    return answer(
        q, frac(1 / next(row(t, "g'(y)")[y] for y in row(t, "g(y)") if row(t, "g(y)")[y] == int(a)))
    )


def _s13(q) -> str:
    a, b = page(
        q,
        r"\\\(g\\\)\ is\ the\ inverse\ of\ \\\(f\(x\)\ =\ (.+?)x\ \+\ e\^\{(.+?)x\}\\\)\.\ What\ is\ \\\(g'\(1\)\\\)\?",
    )
    return answer(q, frac(1 / d(lambda x: int(a) * x + mpmath.e ** (int(b) * x), 0)))


def _s14(q) -> str:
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


def _s15(q) -> str:
    a, b, c, m = page(
        q,
        r"\\\(f\\\)\ is\ increasing,\ \\\(f\((.+?)\)\ =\ (.+?)\\\)\ and\ \\\(f'\(6\)\ =\ (.+?)\\\)\.\ Let\ \\\(h\(x\)\ =\ f\((.+?)x\)\\\)\ and\ let\ \\\(k\\\)\ be\ the\ inverse\ of\ \\\(h\\\)\.\ What\ is\ \\\(k'\(7\)\\\)\?",
    )
    return answer(q, frac(Fraction(1, int(m) * int(c))) if b == "7" else "no")


def _s16(q) -> str:
    g, a = page(
        q,
        r"The\ graph\ of\ the\ decreasing\ function\ \\\(f\\\)\ and\ its\ tangent\ line\ at\ \\\(\(2,\ 3\)\\\),\ dashed,\ are\ shown\.",
        r"FIGURE (.*)",
        r"\\\(g\\\)\ is\ the\ inverse\ of\ \\\(f\\\)\.\ What\ is\ the\ derivative\ of\ \\\(x\ g\(x\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
    )
    return answer(
        q, frac(2 + int(a) * Fraction(1, -2)) if "(1, 5), (2, 3) and (3, 1)" in g else "no"
    )


def _s17(q) -> str:
    a, b, c, e = page(
        q,
        r"\\\(f\\\)\ is\ increasing\ with\ inverse\ \\\(g\\\),\ \\\(f\((.+?)\)\ =\ (.+?)\\\)\ and\ \\\(f'\(1\)\ =\ (.+?)\\\)\.\ What\ is\ the\ derivative\ of\ \\\(g\(x\^\{2\}\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
    )
    return answer(q, frac(Fraction(2 * int(e), int(c))) if int(e) ** 2 == int(b) else "no")


CHECKS = {"s08": _s08, "s09": _s09, "s13": _s13, "s14": _s14, "s15": _s15, "s16": _s16, "s17": _s17}
