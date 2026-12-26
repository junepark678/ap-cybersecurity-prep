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
    need,
    options_where,
    page,
    row,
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
    (t,) = page(
        q,
        r"\\\(f\\\)\ and\ \\\(g\\\)\ are\ differentiable\ with\ continuous\ derivatives\.\ The\ table\ gives\ some\ of\ their\ values\.",
        r"(TABLE .*)",
        r"What\ is\ \\\(\\lim_\{x\ \\to\ 1\}\ \\frac\{f\(x\)\}\{g\(x\)\}\ \+\ \\lim_\{x\ \\to\ 2\}\ \\frac\{f\(x\)\}\{g\(x\)\}\\\)\?",
    )
    f, g, df, dg = (row(t, name) for name in ("f(x)", "g(x)", "f'(x)", "g'(x)"))
    need(g[1] != 0 and f[2] == g[2] == 0 and dg[2] != 0)
    return answer(q, str(Fraction(f[1], g[1]) + Fraction(df[2], dg[2])))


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
    page(
        q,
        r"A\ student\ uses\ L'Hospital's\ rule\ on\ \\\(\\lim_\{x\ \\to\ \\infty\}\ \\frac\{x\}\{\\sqrt\{16x\^\{2\}\ \+\ 9\}\}\\\)\ and\ after\ two\ uses\ has\ the\ first\ quotient\ again\.\ Which\ is\ true\ of\ the\ limit\?",
    )
    return answer(
        q,
        r"It is \(\frac{1}{4}\)."
        if abs(mpmath.mpf(10) ** 9 / mpmath.sqrt(16 * mpmath.mpf(10) ** 18 + 9) - 0.25) < 1e-12
        else "unknown",
    )


CHECKS = {"s07": _s07, "s09": _s09, "s10": _s10, "s12": _s12, "s13": _s13, "s14": _s14}
