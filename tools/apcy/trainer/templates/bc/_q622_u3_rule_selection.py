"""Machine checks of the written questions of bc-u3-rule-selection (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    d,
    fn,
    frac,
    graph_value,
    graphs,
    mpmath,
    options_where,
    page,
    row,
    slope_at,
)


def _s06(q) -> str:
    page(
        q,
        r"Which\ rewriting\ lets\ \\\(\\frac\{x\^\{3\}\ \+\ 2\}\{x\}\\\)\ be\ differentiated\ with\ the\ power\ rule\ alone\?",
    )
    return answer(
        q, options_where(q, lambda t: abs(fn(t)(3) - (27 + 2) / 3) < 1e-9 and t.count("(") == 0)
    )


def _s09(q) -> str:
    (a,) = page(
        q,
        r"Let\ \\\(f\(x\)\ =\ \\ln\(x\ e\^\{x\}\)\\\)\.\ What\ is\ \\\(f'\((.+?)\)\\\)\?",
    )
    return answer(q, frac(Fraction(1, int(a)) + 1))


def _s11(q) -> str:
    g, a = page(
        q,
        r"The\ graphs\ of\ \\\(f\\\)\ and\ \\\(g\\\)\ are\ shown\.",
        r"FIGURE (.*)",
        r"At\ \\\(x\ =\ (.+?)\\\),\ which\ of\ \\\(\(f\ \+\ g\)'\\\),\ \\\(\(f\ g\)'\\\)\ and\ \\\(\(f\(g\)\)'\\\)\ is\ zero\?",
    )
    return answer(
        q,
        (
            lambda f, h, x: (
                r"Only \((f(g))'\)"
                if slope_at(f, x) + slope_at(h, x) != 0
                and slope_at(f, x) * graph_value(h, x) + graph_value(f, x) * slope_at(h, x) != 0
                and slope_at(f, graph_value(h, x)) * slope_at(h, x) == 0
                else "no"
            )
        )(graphs(g)["f"], graphs(g)["g"], int(a)),
    )


def _s12(q) -> str:
    (a,) = page(
        q,
        r"What\ is\ the\ derivative\ of\ \\\(\\arcsin\(\\sin\ x\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
    )
    return answer(q, frac(d(lambda x: mpmath.asin(mpmath.sin(x)), int(a))))


def _s14(q) -> str:
    a, b, e, t = page(
        q,
        r"Let\ \\\(h\(x\)\ =\ f\(x\ g\(x\)\)\\\),\ with\ \\\(g\((.+?)\)\ =\ (.+?)\\\)\ and\ \\\(g'\(2\)\ =\ (.+?)\\\)\.",
        r"(TABLE .*)",
        r"What\ is\ \\\(h'\(2\)\\\)\?",
    )
    return answer(q, frac(int(row(t, "f'(x)")[int(a) * int(b)]) * (int(b) + int(a) * int(e))))


CHECKS = {"s06": _s06, "s09": _s09, "s11": _s11, "s12": _s12, "s14": _s14}
