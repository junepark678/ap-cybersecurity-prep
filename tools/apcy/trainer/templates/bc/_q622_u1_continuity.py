"""Machine checks of the written questions of bc-u1-continuity (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    answer,
    graph_side,
    graph_value,
    graphs,
    lim,
    mpmath,
    options_where,
    page,
    re,
    row,
)


def _s05(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"On\ which\ of\ these\ intervals\ is\ \\\(f\\\)\ continuous\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                lambda lo, one, two, hi, f: (
                    all(graph_side(f, x, s) is not None for x, s in ((lo, 1), (hi, -1)))
                    and all(
                        graph_side(f, c, -1) == graph_value(f, c) == graph_side(f, c, 1)
                        for c in range(lo + 1, hi)
                    )
                    and (one == "<" or graph_side(f, lo, 1) == graph_value(f, lo))
                    and (two == "<" or graph_side(f, hi, -1) == graph_value(f, hi))
                )
            )(
                *(lambda m: (int(m[1]), m[2], m[3], int(m[4])))(
                    re.fullmatch(r"(-?[0-9]+) (<|\\le) x (<|\\le) (-?[0-9]+)", t)
                ),
                graphs(g)["f"],
            ),
        ),
    )


def _s08(q) -> str:
    (t,) = page(
        q,
        r"The\ table\ gives\ limits\ and\ values\ of\ \\\(f\\\)\ at\ three\ points\.",
        r"(TABLE .*)",
        r"At\ which\ point\ can\ \\\(f\\\)\ be\ made\ continuous\ by\ changing\ its\ value\ to\ 4\?",
    )
    return answer(
        q,
        options_where(q, lambda o: False)
        if False
        else next(
            rf"\(x = {a}\)"
            for a in (1, 2, 3)
            if row(t, r"\lim_{x \to a^{-}} f(x)")[a]
            == 4
            == row(t, r"\lim_{x \to a^{+}} f(x)")[a]
            != row(t, "f(a)")[a]
        ),
    )


def _s09(q) -> str:
    p, a, b = page(
        q,
        r"f\(x\)\ =\ \\begin\{cases\}\ x\^\{(.+?)\}\ \&\ x\ \\le\ k\ \\\\\ (.+?)x\ \-\ (.+?)\ \&\ x\ >\ k\ \\end\{cases\}",
        r"What\ is\ the\ sum\ of\ the\ squares\ of\ all\ values\ of\ \\\(k\\\)\ for\ which\ \\\(f\\\)\ is\ continuous\ for\ all\ \\\(x\\\)\?",
    )
    return answer(q, str(sum(k * k for k in range(-20, 21) if k ** int(p) == int(a) * k - int(b))))


def _s11(q) -> str:
    k, g = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\.\ Let\ \\\(g\(x\)\ =\ \\frac\{1\}\{f\(x\)\ \-\ (.+?)\}\\\)\.",
        r"FIGURE (.*)",
        r"At\ how\ many\ points\ of\ \\\(0\ <\ x\ <\ 6\\\)\ is\ \\\(g\\\)\ discontinuous\?",
    )
    return answer(
        q,
        str(
            len(
                {
                    x
                    for x in (__import__("fractions").Fraction(i, 2) for i in range(1, 12))
                    if graph_side(graphs(g)["f"], x, -1) != graph_side(graphs(g)["f"], x, 1)
                    or graph_value(graphs(g)["f"], x) == int(k)
                }
            )
        ),
    )


def _s13(q) -> str:
    (c,) = page(
        q,
        r"For\ how\ many\ integers\ \\\(k\\\)\ is\ \\\(f\(x\)\ =\ \\frac\{1\}\{x\^\{2\}\ \+\ kx\ \+\ (.+?)\}\\\)\ continuous\ for\ all\ real\ \\\(x\\\)\?",
    )
    return answer(
        q,
        str(
            sum(
                1
                for k in range(-99, 100)
                if min(mpmath.mpf(x * x + k * x * 10 + int(c) * 100) for x in range(-600, 601)) > 0
            )
        ),
    )


def _s15(q) -> str:
    a, v, b, s, c, t = page(
        q,
        r"The\ function\ \\\(f\\\)\ is\ continuous\ for\ all\ real\ \\\(x\\\),\ and\ \\\(f\((.+?)\)\ =\ (.+?)\\\)\.",
        r"\\lim_\{x\ \\to\ (.+?)\}\ \\left\(x\ f\\left\(\\frac\{x\^\{2\}\ \-\ (.+?)\}\{x\ \-\ (.+?)\}\ \-\ (.+?)\\right\)\ \+\ x\\right\)",
        r"What\ is\ this\ limit\?",
    )
    return answer(
        q,
        str(int(b) * int(v) + int(b))
        if lim(lambda x: (x**2 - int(s)) / (x - int(c)) - int(t), int(b)) == int(a)
        or abs(lim(lambda x: (x**2 - int(s)) / (x - int(c)) - int(t), int(b)) - int(a)) < 1e-9
        else "unknown",
    )


CHECKS = {"s05": _s05, "s08": _s08, "s09": _s09, "s11": _s11, "s13": _s13, "s15": _s15}
