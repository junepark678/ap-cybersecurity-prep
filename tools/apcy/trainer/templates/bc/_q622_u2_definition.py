"""Machine checks of the written questions of bc-u2-definition (#622), each reading the whole page."""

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
    need,
    page,
    points,
    row,
    slope_at,
)


def _s09(q) -> str:
    a, b, c = page(
        q,
        r"For\ small\ \\\(h\ \\neq\ 0\\\),\ \\\(f\((.+?)\ \+\ h\)\ \-\ f\(2\)\ =\ h\ \+\ \\frac\{(.+?)h\ \+\ h\^\{2\}\}\{(.+?)\ \+\ h\}\\\)\.\ What\ is\ \\\(f'\(2\)\\\)\?",
    )
    need(int(a) == 2)
    return answer(q, frac(lim(lambda h: (h + (int(b) * h + h * h) / (int(c) + h)) / h, 0)))


def _s11(q) -> str:
    g, a, b = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"What\ is\ \\\(\\lim_\{h\ \\to\ 0\}\ \\frac\{f\((.+?)\ \+\ h\)\ \-\ f\((.+?)\ \+\ h\)\}\{h\}\\\)\?",
    )
    return answer(
        q,
        frac(slope_at(graphs(g)["f"], int(a)) - slope_at(graphs(g)["f"], int(b)))
        if graph_value(graphs(g)["f"], int(a)) == graph_value(graphs(g)["f"], int(b))
        else "no",
    )


def _s12(q) -> str:
    (t,) = page(
        q,
        r"\\\(f\\\)\ and\ \\\(g\\\)\ are\ differentiable\.\ The\ table\ gives\ values\ of\ their\ derivatives\.",
        r"(TABLE .*)",
        r"What\ is\ \\\(\\lim_\{h\ \\to\ 0\}\ \\frac\{f\(1\ \+\ 2h\)\ \-\ f\(1\)\}\{g\(1\ \+\ h\)\ \-\ g\(1\)\}\\\)\?",
    )
    return answer(q, frac(Fraction(2 * int(row(t, "f'(x)")[1]), int(row(t, "g'(x)")[1]))))


def _s13(q) -> str:
    a, g, b = page(
        q,
        r"The\ line\ tangent\ to\ the\ graph\ of\ \\\(f\\\)\ at\ \\\(x\ =\ (.+?)\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"What\ is\ \\\(\\lim_\{x\ \\to\ 3\}\ \\frac\{x\ f\(3\)\ \-\ (.+?)\ f\(x\)\}\{x\ \-\ 3\}\\\)\?",
    )
    (x1, y1), (x2, y2) = (
        (Fraction(str(x)), Fraction(str(y))) for x, y in points(g)
    )  # two points of the tangent line
    need(int(a) == 3 == int(b) and x1 == 3 and x2 != 3)
    return answer(q, frac(y1 - int(b) * (y2 - y1) / (x2 - x1)))


def _s14(q) -> str:
    a, p, v = page(
        q,
        r"\\lim_\{n\ \\to\ \\infty\}\ \\frac\{\\left\((.+?)\ \+\ \\frac\{1\}\{n\}\\right\)\^\{(.+?)\}\ \-\ (.+?)\}\{\\frac\{1\}\{n\}\}",
        r"What\ is\ this\ limit\?",
    )
    return answer(q, frac(lim(lambda h: ((int(a) + h) ** int(p) - int(v)) / h, 0)))


CHECKS = {"s09": _s09, "s11": _s11, "s12": _s12, "s13": _s13, "s14": _s14}
