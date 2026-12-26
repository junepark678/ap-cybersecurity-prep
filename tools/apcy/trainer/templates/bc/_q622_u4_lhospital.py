"""Machine checks of the written questions of bc-u4-lhospital (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    frac,
    graph_value,
    graphs,
    lim,
    mpmath,
    options_where,
    page,
)


def _s07(q) -> str:
    (g,) = page(
        q,
        r"The\ graphs\ of\ \\\(f\\\)\ and\ \\\(g\\\)\ are\ shown\.",
        r"FIGURE (.*)",
        r"At\ which\ \\\(x\\\)\ may\ L'Hospital's\ rule\ be\ tried\ for\ \\\(\\lim\ \\frac\{f\(x\)\}\{g\(x\)\}\\\)\?",
    )
    return answer(
        q,
        (
            lambda f, h: (
                rf"At \(x = {[x for x in (0, 2, 4, 6) if graph_value(f, x) == 0 == graph_value(h, x)][0]}\)"
            )
        )(graphs(g)["f"], graphs(g)["g"]),
    )


def _s09(q) -> str:
    page(
        q,
        r"What\ is\ \\\(\\lim_\{x\ \\to\ 0\^\{\+\}\}\ \\frac\{\\ln\ x\}\{1/x\}\\\)\?",
    )
    return answer(
        q,
        options_where(q, lambda t: t == "0" and abs(lim(lambda x: mpmath.log(x) * x, 0, 1)) < 1e-9),
    )


def _s10(q) -> str:
    a, b = page(
        q,
        r"What\ is\ \\\(\\lim_\{x\ \\to\ \\infty\}\ \\frac\{\\ln\ \\sqrt\{x\^\{(.+?)\}\ \+\ 1\}\}\{\\ln\(x\^\{(.+?)\}\)\}\\\)\?",
    )
    return answer(
        q,
        frac(
            Fraction(
                int(
                    mpmath.nint(
                        1000
                        * mpmath.log(mpmath.mpf(10) ** (100000 * int(a)) + 1)
                        / 2
                        / mpmath.log(mpmath.mpf(10) ** (100000 * int(b)))
                    )
                ),
                1000,
            )
        ),
    )


def _s12(q) -> str:
    (a,) = page(
        q,
        r"What\ is\ \\\(\\lim_\{x\ \\to\ \\infty\}\ \\frac\{\\ln\(x\^\{(.+?)\}\ \+\ e\^\{x\}\)\}\{x\}\\\)\?",
    )
    return answer(
        q,
        frac(mpmath.log(mpmath.mpf(10) ** 4 ** int(a) + mpmath.e**10000) / 10000)
        if False
        else frac(
            round(float(mpmath.log(mpmath.mpf(10000) ** int(a) + mpmath.e**10000) / 10000), 3)
        ),
    )


def _s13(q) -> str:
    page(
        q,
        r"For\ which\ whole\ number\ \\\(n\\\)\ is\ \\\(\\lim_\{x\ \\to\ 0\}\ \\frac\{e\^\{x\}\ \-\ 1\ \-\ x\}\{x\^\{n\}\}\\\)\ a\ number\ that\ is\ not\ 0\?",
    )
    return answer(
        q,
        frac(
            next(
                n
                for n in range(1, 6)
                if 0.1 < abs(lim(lambda x: (mpmath.e**x - 1 - x) / x**n, 0, 1)) < 10
            )
        ),
    )


def _s14(q) -> str:
    a, b = page(
        q,
        r"\\\(f\\\)\ is\ differentiable,\ \\\(f'\\\)\ is\ continuous,\ \\\(f\(2\)\ =\ (.+?)\\\)\ and\ \\\(f'\(2\)\ =\ (.+?)\\\)\.\ What\ is\ \\\(\\lim_\{x\ \\to\ 2\}\ \\frac\{x\ f\(2\)\ \-\ 2\ f\(x\)\}\{x\ \-\ 2\}\\\)\?",
    )
    return answer(q, frac(int(a) - 2 * int(b)))


CHECKS = {"s07": _s07, "s09": _s09, "s10": _s10, "s12": _s12, "s13": _s13, "s14": _s14}
