"""Machine checks of the written questions of bc-u4-linearization (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import Fraction, answer, frac, graph_value, graphs, page, row


def _s09(q) -> str:
    (n,) = page(
        q,
        r"To\ estimate\ \\\(\\sqrt\[4\]\{(.+?)\}\\\)\ with\ a\ tangent\ line,\ at\ which\ \\\(a\\\)\ is\ the\ line\ best\ taken\?",
    )
    return answer(q, rf"\(a = {min((k**4 for k in range(1, 6)), key=lambda v: abs(v - int(n)))}\)")


def _s10(q) -> str:
    a, b = page(
        q,
        r"\\\(f\(2\)\ =\ (.+?)\\\),\ and\ the\ tangent\ line\ at\ 2\ gives\ \\\(f\(2\.1\)\ \\approx\ (.+?)\\\)\.\ What\ is\ \\\(f'\(2\)\\\)\?",
    )
    return answer(
        q,
        frac(Fraction(str(b)) - int(a))
        if False
        else frac((Fraction(b) - int(a)) / Fraction(1, 10)),
    )


def _s13(q) -> str:
    c, g, v = page(
        q,
        r"The\ graph\ shows\ \\\(f'\\\),\ the\ derivative\ of\ \\\(f\\\),\ and\ \\\(f\(2\)\ =\ (.+?)\\\)\.",
        r"FIGURE (.*)",
        r"Using\ the\ tangent\ line\ to\ the\ graph\ of\ \\\(f\\\)\ at\ 2,\ at\ which\ \\\(x\\\)\ does\ the\ estimate\ of\ \\\(f\\\)\ equal\ (.+?)\?",
    )
    return answer(q, frac(2 + Fraction(int(v) - int(c)) / graph_value(graphs(g)["f'"], 2)))


def _s14(q) -> str:
    (t,) = page(
        q,
        r"\\\(h\(x\)\ =\ f\(x\^\{2\}\)\\\)\.\ The\ table\ gives\ values\ of\ \\\(f\\\)\ and\ \\\(f'\\\)\.",
        r"(TABLE .*)",
        r"Using\ the\ tangent\ line\ at\ \\\(x\ =\ 2\\\),\ what\ is\ \\\(h\(2\.1\)\\\)\?",
    )
    return answer(q, frac(int(row(t, "f(x)")[4]) + Fraction(4 * int(row(t, "f'(x)")[4]), 10)))


def _s15(q) -> str:
    a, b, c, y = page(
        q,
        r"\\\(f\((.+?)\)\ =\ (.+?)\\\)\ and\ \\\(f'\(3\)\ =\ (.+?)\\\)\.\ Let\ \\\(g\\\)\ be\ the\ inverse\ of\ \\\(f\\\)\.\ Using\ a\ tangent\ line,\ what\ is\ \\\(g\((.+?)\)\\\)\?",
    )
    return answer(q, frac(int(a) + (Fraction(y) - int(b)) / int(c)))


CHECKS = {"s09": _s09, "s10": _s10, "s13": _s13, "s14": _s14, "s15": _s15}
