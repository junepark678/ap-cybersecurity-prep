"""Machine checks of the written questions of bc-u1-squeeze (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    answer,
    frac,
    graph_value,
    graphs,
    lim,
    mpmath,
    page,
    row,
    tables,
)


def _s06(q) -> str:
    g, a = page(
        q,
        r"The\ graphs\ of\ \\\(g\\\)\ and\ \\\(h\\\)\ are\ shown,\ and\ \\\(g\(x\)\ \\le\ f\(x\)\ \\le\ h\(x\)\\\)\ for\ all\ \\\(x\\\)\.",
        r"FIGURE (.*)",
        r"What\ is\ \\\(\\lim_\{x\ \\to\ (.+?)\}\ f\(x\)\\\)\?",
    )
    return answer(
        q,
        frac(graph_value(graphs(g)["g"], int(a)))
        if graph_value(graphs(g)["g"], int(a)) == graph_value(graphs(g)["h"], int(a))
        else "no",
    )


def _s07(q) -> str:
    (t,) = page(
        q,
        r"\\\(g\(x\)\ \\le\ f\(x\)\ \\le\ h\(x\)\\\)\ near\ each\ of\ the\ points\ 1,\ 2\ and\ 3\.\ The\ table\ gives\ limits\.",
        r"(TABLE .*)",
        r"At\ which\ point\ does\ this\ force\ the\ limit\ of\ \\\(f\\\)\?",
    )
    return answer(
        q,
        (lambda s: rf"\(a = {s[0]}\) only" if len(s) == 1 else "At none of them")(
            [
                a
                for a in (1, 2, 3)
                if row(
                    t, r"\lim g at a".replace("\\lim g at a", "x") if False else list(tables(t))[1]
                )[a]
                == row(t, list(tables(t))[2])[a]
            ]
        ),
    )


def _s10(q) -> str:
    a, b = page(
        q,
        r"\\lim_\{x\ \\to\ 0\}\ \\frac\{x\ \+\ \\arcsin\((.+?)x\)\}\{(.+?)x\}",
        r"What\ is\ this\ limit\?",
    )
    return answer(q, lim(lambda x: (x + mpmath.asin(int(a) * x)) / (int(b) * x), 0))


def _s11(q) -> str:
    c, g = page(
        q,
        r"The\ graph\ of\ \\\(g\\\)\ is\ shown,\ and\ \\\(\|f\(x\)\ \-\ (.+?)\|\ \\le\ g\(x\)\\\)\ for\ all\ \\\(x\\\)\.",
        r"FIGURE (.*)",
        r"What\ follows\ from\ this\?",
    )
    return answer(q, (rf"\(\lim_{{x \to 1}} f(x) = {int(c)}\)" if "to (1, 0)" in g else "unknown"))


def _s14(q) -> str:
    page(
        q,
        r"Let\ \\\(f\(x\)\ =\ x\ \\arctan\\left\(\\frac\{1\}\{x\}\\right\)\\\)\ for\ \\\(x\ \\neq\ 0\\\)\.\ Which\ describes\ \\\(\\lim_\{x\ \\to\ 0\}\ f\(x\)\\\)\?",
    )
    return answer(
        q,
        "It is 0."
        if max(
            abs(float(x * mpmath.atan(1 / x))) for x in (mpmath.mpf("1e-12"), mpmath.mpf("-1e-12"))
        )
        < 1e-9
        else "unknown",
    )


def _s15(q) -> str:
    a, b = page(
        q,
        r"\\lim_\{x\ \\to\ \\infty\}\ \\frac\{(.+?)x\ \+\ \\sin\ x\}\{\\sqrt\{(.+?)x\^\{2\}\ \+\ \\cos\ x\}\}",
        r"What\ is\ this\ limit\?",
    )
    return answer(
        q,
        lim(
            lambda x: (int(a) * x + mpmath.sin(x)) / mpmath.sqrt(int(b) * x**2 + mpmath.cos(x)),
            mpmath.inf,
        ),
    )


CHECKS = {"s06": _s06, "s07": _s07, "s10": _s10, "s11": _s11, "s14": _s14, "s15": _s15}
