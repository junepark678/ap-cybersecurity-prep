"""Machine checks of the written questions of bc-u2-product-quotient (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    d,
    frac,
    graph_side,
    graph_value,
    graphs,
    lies,
    need,
    options_where,
    page,
    points,
    slope_at,
)


def _s05(q) -> str:
    (g,) = page(
        q,
        r"The\ graphs\ of\ \\\(f\\\)\ and\ \\\(g\\\)\ are\ shown\.",
        r"FIGURE (.*)",
        r"At\ which\ of\ these\ values\ of\ \\\(x\\\)\ is\ it\ certain\ that\ the\ derivative\ of\ \\\(f\(x\)\ g\(x\)\\\)\ is\ 0\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                lambda x: (
                    __import__("fractions").Fraction(0)
                    == (graph_side(graphs(g)["f"], x, 1) - graph_side(graphs(g)["f"], x, -1))
                    and slope_at(graphs(g)["f"], x) * graph_value(graphs(g)["g"], x)
                    + graph_value(graphs(g)["f"], x) * slope_at(graphs(g)["g"], x)
                    == 0
                )
            )(Fraction(t.split("=")[1].strip())),
        ),
    )


def _s08(q) -> str:
    a, v, b, w, at = page(
        q,
        r"\\\(f\((.+?)\)\ =\ (.+?)\\\)\ and\ \\\(f'\((.+?)\)\ =\ (.+?)\\\)\.\ What\ is\ the\ derivative\ of\ \\\(f\(x\)\ \\cdot\ f\(x\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
    )
    need(a == b == at)
    return answer(q, str(2 * int(v) * int(w)))


def _s09(q) -> str:
    a, b, c, e = page(
        q,
        r"Let\ \\\(p\(x\)\ =\ \(x\ \-\ (.+?)\)\(x\ \-\ (.+?)\)\(x\ \-\ (.+?)\)\(x\ \-\ (.+?)\)\\\)\.\ What\ is\ \\\(p'\(1\)\\\)\?",
    )
    return answer(
        q, frac(d(lambda x: (x - int(a)) * (x - int(b)) * (x - int(c)) * (x - int(e)), 1))
    )


def _s12(q) -> str:
    (g,) = page(
        q,
        r"\\\(f\\\)\ and\ \\\(g\\\)\ are\ linear,\ and\ their\ graphs\ are\ shown\.",
        r"FIGURE (.*)",
        r"At\ which\ \\\(x\\\)\ is\ the\ derivative\ of\ \\\(f\(x\)\ g\(x\)\\\)\ equal\ to\ 0\?",
    )
    return answer(
        q,
        frac(
            (lambda m, n, f0, g0: -(m * g0 + f0 * n) / (2 * m * n))(
                slope_at(graphs(g)["f"], 2),
                slope_at(graphs(g)["g"], 2),
                graph_value(graphs(g)["f"], 0),
                graph_value(graphs(g)["g"], 0),
            )
        ),
    )


def _s13(q) -> str:
    a, b, over, c, e = page(
        q,
        r"Let\ \\\(h\ =\ \\frac\{f\}\{g\}\\\)\.\ It\ is\ known\ that\ \\\(h\(1\)\ =\ (.+?)\\\),\ \\\(h'\(1\)\ =\ \\frac\{(.+?)\}\{(.+?)\}\\\),\ \\\(f'\(1\)\ =\ (.+?)\\\)\ and\ \\\(g'\(1\)\ =\ (.+?)\\\)\.\ What\ is\ \\\(g\(1\)\\\)\?",
    )
    return answer(q, frac((Fraction(c) - Fraction(a) * Fraction(e)) / Fraction(int(b), int(over))))


def _s14(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\ with\ four\ marked\ points\.",
        r"FIGURE (.*)",
        r"At\ which\ marked\ point\ is\ the\ derivative\ of\ \\\(\\frac\{f\(x\)\}\{x\}\\\)\ positive\?",
    )
    need(lies(points(g), lambda x: (x - 2) ** 2 / 4 + 2))
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                (lambda x, y: x * d(lambda z: (z - 2) ** 2 / 4 + 2, x) - y > 0)(
                    *[float(v) for v in t.strip("()").split(",")]
                )
                if "lowest point (2, 2)" in g
                else False
            ),
        ),
    )


def _s15(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"On\ which\ of\ these\ intervals\ is\ \\\(\\frac\{1\}\{f\(x\)\}\\\)\ increasing\ throughout\?",
    )
    need(lies(points(g), lambda x: (x - 3) ** 2 / 2 - 3))
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                (
                    lambda lo, hi: all(
                        (0.5 * (x - 3) ** 2 - 3) * (0.5 * (lo - 3) ** 2 - 3) > 0 and x <= 3
                        for x in [lo + (hi - lo) * k / 500 for k in range(501)]
                    )
                )(float(t.split("<")[0]), float(t.split("<")[2]))
                if "lowest point (3, −3)" in g
                else False
            ),
        ),
    )


CHECKS = {"s05": _s05, "s08": _s08, "s09": _s09, "s12": _s12, "s13": _s13, "s14": _s14, "s15": _s15}
