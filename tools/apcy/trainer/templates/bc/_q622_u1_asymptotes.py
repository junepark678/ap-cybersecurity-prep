"""Machine checks of the written questions of bc-u1-asymptotes (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    blows,
    fn,
    frac,
    mpmath,
    options_where,
    page,
    row,
)


def _s08(q) -> str:
    (t,) = page(
        q,
        r"The\ table\ gives\ values\ of\ \\\(g\\\)\.\ \\\(g\\\)\ keeps\ the\ trend\ shown\ at\ each\ end\.",
        r"(TABLE .*)",
        r"Which\ number\ is\ \\\(\\lim_\{x\ \\to\ \\infty\}\ g\(x\)\\\),\ judging\ by\ the\ table\?",
    )
    return answer(q, str(round(float(list(row(t, "g(x)").values())[-1]))))


def _s10(q) -> str:
    a, b = page(
        q,
        r"Which\ function\ has\ both\ the\ vertical\ asymptote\ \\\(x\ =\ (.+?)\\\)\ and\ the\ horizontal\ asymptote\ \\\(y\ =\ (.+?)\\\)\?",
    )
    return answer(
        q,
        options_where(
            q, lambda t: blows(fn(t), int(a), 1) and abs(fn(t)(mpmath.mpf("1e15")) - int(b)) < 1e-6
        ),
    )


def _s12(q) -> str:
    (c,) = page(
        q,
        r"How\ many\ vertical\ asymptotes\ does\ the\ graph\ of\ \\\(y\ =\ \\frac\{1\}\{\\ln\(x\^\{2\}\ \-\ (.+?)\)\}\\\)\ have\?",
    )
    return answer(
        q,
        str(
            sum(
                1
                for x in (
                    mpmath.sqrt(int(c) + 1),
                    -mpmath.sqrt(int(c) + 1),
                    mpmath.sqrt(int(c)),
                    -mpmath.sqrt(int(c)),
                )
                if any(
                    x * x + side * x * 1e-9 > int(c)
                    and blows(lambda z: 1 / mpmath.log(z * z - int(c)), x, side)
                    for side in (-1, 1)
                )
            )
        ),
    )


def _s13(q) -> str:
    g, px, py, at = page(
        q,
        r"The\ function\ \\\(f\(x\)\ =\ \\frac\{ax\ \+\ b\}\{x\ \+\ d\}\\\)\ has\ the\ graph\ shown,\ with\ its\ asymptotes\ dashed\.",
        r"FIGURE (.*)",
        r"The\ graph\ passes\ through\ \\\(\((.+?),\ (.+?)\)\\\)\.\ What\ is\ \\\(f\((.+?)\)\\\)\?",
    )
    return answer(
        q,
        frac(3 + (int(py) - 3) * (int(px) - 2) / Fraction(int(at) - 2))
        if "as x comes to 2" in g and "y = 3" in g
        else "unknown",
    )


def _s15(q) -> str:
    (v,) = page(
        q,
        r"\\\(f\\\)\ is\ continuous\ and\ \\\(\\lim_\{x\ \\to\ \\infty\}\ f\(x\)\ =\ (.+?)\\\)\.\ Let\ \\\(g\(x\)\ =\ f\\left\(\\frac\{1\}\{x\}\\right\)\\\)\ for\ \\\(x\ >\ 0\\\)\.\ What\ happens\ to\ \\\(g\(x\)\\\)\ as\ \\\(x\\\)\ comes\ to\ 0\ from\ the\ right\?",
    )
    return answer(q, rf"It approaches {v}.")


CHECKS = {"s08": _s08, "s10": _s10, "s12": _s12, "s13": _s13, "s15": _s15}
