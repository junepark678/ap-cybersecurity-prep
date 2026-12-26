"""Machine checks of the written questions of bc-u2-average-vs-instant (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    bisect,
    d,
    frac,
    graph_value,
    graphs,
    mpmath,
    need,
    options_where,
    page,
    points,
    row,
    slope_at,
)


def _s05(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"Which\ of\ these\ rates\ of\ change\ of\ \\\(f\\\)\ is\ greatest\?",
    )
    need(
        (lambda s: s == sorted(set(s)))(
            [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(points(g), points(g)[1:])]
        )
        and points(g)[0][0] == 0
    )
    return answer(
        q,
        options_where(q, lambda o: False)
        if False
        else (r"At the instant \(x = 4\)" if "ever more steeply" in g and "(4, 4)" in g else "no"),
    )


def _s07(q) -> str:
    (t,) = page(
        q,
        r"The\ table\ gives\ average\ rates\ of\ change\ of\ \\\(f\\\)\ on\ intervals\ from\ 2\ to\ \\\(2\ \+\ h\\\)\.",
        r"(TABLE .*)",
        r"What\ is\ the\ best\ estimate\ of\ the\ instantaneous\ rate\ of\ change\ at\ 2\?",
    )
    need((lambda r: abs(r[-1] - r[-2]) < Fraction(1, 10))(list(row(t, "rate").values())))
    return answer(
        q,
        str(
            round(float(list(row(t, "rate").values())[-1] + list(row(t, "rate").values())[-2]) / 2)
        ),
    )


def _s08(q) -> str:
    (g,) = page(
        q,
        r"The\ graphs\ show\ the\ distances\ of\ two\ printers'\ heads\ from\ their\ starts,\ \\\(p\(t\)\\\)\ and\ \\\(q\(t\)\\\),\ in\ centimeters,\ \\\(t\\\)\ seconds\ after\ they\ start\.",
        r"FIGURE (.*)",
        r"Both\ have\ the\ same\ average\ rate\ on\ \\\(0\ \\le\ t\ \\le\ 4\\\)\.\ Which\ head\ is\ moving\ faster\ at\ \\\(t\ =\ 3\\\)\?",
    )
    need(all(graph_value(graphs(g)["p"], x) == graph_value(graphs(g)["q"], x) for x in (0, 4)))
    return answer(
        q,
        (
            r"\(p\), since its graph is steeper there."
            if slope_at(graphs(g)["p"], 3) > slope_at(graphs(g)["q"], 3)
            else "no"
        ),
    )


def _s09(q) -> str:
    c, a, r = page(
        q,
        r"Let\ \\\(f\(x\)\ =\ x\^\{2\}\ \-\ (.+?)x\\\)\.\ For\ which\ \\\(b\ >\ (.+?)\\\)\ is\ the\ average\ rate\ of\ change\ of\ \\\(f\\\)\ on\ \\\(\[1,\ b\]\\\)\ equal\ to\ (.+?)\?",
    )
    return answer(
        q,
        frac(
            bisect(
                lambda b: (
                    (b * b - int(c) * b) - (int(a) ** 2 - int(c) * int(a)) - int(r) * (b - int(a))
                ),
                int(c),
                3 * int(c),
            )
        ),
    )


def _s11(q) -> str:
    v, m, r, e = page(
        q,
        r"A\ parabola\ is\ the\ graph\ of\ \\\(f\\\)\.\ At\ \\\(x\ =\ 1\\\)\ its\ height\ is\ (.+?),\ and\ at\ \\\(x\ =\ (.+?)\\\)\ its\ slope\ is\ (.+?)\.\ What\ is\ \\\(f\((.+?)\)\\\)\?",
    )
    return answer(q, str(int(v) + int(r) * (int(e) - 1)) if 2 * int(m) == int(e) + 1 else "no")


def _s12(q) -> str:
    a, c, e = page(
        q,
        r"The\ secant\ line\ to\ \\\(y\ =\ \\frac\{1\}\{x\^\{2\}\}\\\)\ through\ the\ points\ with\ \\\(x\ =\ (.+?)\\\)\ and\ \\\(x\ =\ b\\\),\ where\ \\\(b\ >\ 0\\\),\ has\ slope\ \\\(\-\\frac\{(.+?)\}\{(.+?)\}\\\)\.",
        r"What\ is\ \\\(b\\\)\?",
    )
    return answer(
        q,
        frac(
            bisect(
                lambda b: (
                    (1 / b**2 - mpmath.mpf(1) / int(a) ** 2) / (b - int(a))
                    + mpmath.mpf(int(c)) / int(e)
                ),
                int(a) + mpmath.mpf("0.001"),
                100,
            )
        ),
    )


def _s13(q) -> str:
    a, b, e = page(
        q,
        r"For\ every\ \\\(h\ \\neq\ 0\\\),\ the\ average\ rate\ of\ change\ of\ \\\(f\\\)\ on\ the\ interval\ from\ 2\ to\ \\\(2\ \+\ h\\\)\ is\ \\\(h\^\{2\}\ \+\ (.+?)h\ \+\ (.+?)\\\)\.\ What\ is\ \\\(f\((.+?)\)\ \-\ f\(2\)\\\)\?",
    )
    return answer(q, str((int(e) - 2) * ((int(e) - 2) ** 2 + int(a) * (int(e) - 2) + int(b))))


def _s14(q) -> str:
    (a,) = page(
        q,
        r"The\ average\ rate\ of\ change\ of\ \\\(f\\\)\ on\ \\\(\[0,\ 4\]\\\)\ is\ (.+?)\.\ Let\ \\\(g\(x\)\ =\ f\(2x\)\ \+\ x\\\)\.\ What\ is\ the\ average\ rate\ of\ change\ of\ \\\(g\\\)\ on\ \\\(\[0,\ 2\]\\\)\?",
    )
    return answer(q, str((int(a) * 4 + 2) // 2))


def _s15(q) -> str:
    a, b, c = page(
        q,
        r"For\ every\ \\\(t\ >\ 0\\\),\ the\ average\ rate\ of\ change\ of\ \\\(f\\\)\ on\ \\\(\[0,\ t\]\\\)\ is\ \\\((.+?)t\ \+\ (.+?)\\\)\.\ What\ is\ the\ instantaneous\ rate\ of\ change\ of\ \\\(f\\\)\ at\ \\\(t\ =\ (.+?)\\\)\?",
    )
    return answer(q, frac(d(lambda t: t * (int(a) * t + int(b)), int(c))))


CHECKS = {
    "s05": _s05,
    "s07": _s07,
    "s08": _s08,
    "s09": _s09,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
}
