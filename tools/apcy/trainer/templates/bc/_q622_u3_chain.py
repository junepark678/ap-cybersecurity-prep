"""Machine checks of the written questions of bc-u3-chain (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    covers,
    d,
    fn,
    frac,
    graph_value,
    graphs,
    lies,
    mpmath,
    need,
    options_where,
    page,
    points,
    slope_at,
)


def _s05(q) -> str:
    page(
        q,
        r"Which\ function\ has\ the\ derivative\ \\\(2x\ \\cos\(x\^\{2\}\)\\\)\?",
    )
    return answer(
        q,
        options_where(
            q, lambda t: abs((fn(t)(0.501) - fn(t)(0.499)) / 0.002 - mpmath.cos(0.25)) < 1e-4
        ),
    )


def _s06(q) -> str:
    g, a = page(
        q,
        r"The\ graphs\ of\ \\\(f\\\)\ and\ \\\(g\\\)\ are\ shown\.",
        r"FIGURE (.*)",
        r"What\ is\ the\ derivative\ of\ \\\(f\(g\(x\)\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
    )
    return answer(
        q,
        frac(
            slope_at(graphs(g)["f"], graph_value(graphs(g)["g"], Fraction(a)))
            * slope_at(graphs(g)["g"], Fraction(a))
        ),
    )


def _s08(q) -> str:
    page(
        q,
        r"Which\ is\ the\ derivative\ of\ \\\(2\^\{3x\}\\\)\?",
    )
    return answer(
        q,
        options_where(q, lambda t: abs(fn(t)(1) - d(lambda x: mpmath.mpf(2) ** (3 * x), 1)) < 1e-9),
    )


def _s10(q) -> str:
    c, a = page(
        q,
        r"\\\(f'\(x\)\ =\ \\sqrt\{x\^\{3\}\ \+\ (.+?)\}\\\)\.\ What\ is\ the\ derivative\ of\ \\\(f\(x\^\{2\}\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                abs(fn(t)(0) - mpmath.sqrt(mpmath.mpf(int(a) ** 2) ** 3 + int(c)) * 2 * int(a))
                < 1e-9
            ),
        ),
    )


def _s11(q) -> str:
    a, b, c = page(
        q,
        r"\\\(f\((.+?)\)\ =\ 2\\\)\ and\ \\\(f'\((.+?)\)\ =\ (.+?)\\\)\.\ What\ is\ the\ derivative\ of\ \\\(f\(f\(f\(x\)\)\)\\\)\ at\ \\\(x\ =\ 2\\\)\?",
    )
    return answer(q, str(int(c) ** 3) if a == b == "2" else "no")


def _s12(q) -> str:
    n, m, v = page(
        q,
        r"\\\(f\(x\^\{(.+?)\}\)\ =\ x\^\{(.+?)\}\\\)\ for\ \\\(x\ >\ 0\\\)\.\ What\ is\ \\\(f'\((.+?)\)\\\)\?",
    )
    return answer(q, frac(d(lambda u: u ** (mpmath.mpf(int(m)) / int(n)), int(v))))


def _s13(q) -> str:
    p, m, a, g = page(
        q,
        r"\\\(f\\\)\ has\ period\ (.+?),\ so\ \\\(f\(x\ \+\ 4\)\ =\ f\(x\)\\\)\.\ The\ graph\ shows\ one\ period\.\ What\ is\ the\ derivative\ of\ \\\(f\((.+?)x\)\\\)\ at\ \\\(x\ =\ (.+?)\\\)\?",
        r"FIGURE (.*)",
    )
    need(
        covers(graphs(g)["f"], 0, int(p))
        and graph_value(graphs(g)["f"], 0) == graph_value(graphs(g)["f"], int(p))
    )
    return answer(q, frac(int(m) * slope_at(graphs(g)["f"], (int(m) * int(a)) % int(p))))


def _s14(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"On\ which\ of\ these\ intervals\ is\ \\\(f\(x\)\^\{2\}\\\)\ increasing\ throughout\?",
    )
    need(lies(points(g), lambda x: (x - 2) ** 2 / 2 - 2))
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                (
                    lambda lo, hi: all(
                        ((x - 2) ** 2 / 2 - 2) * (x - 2) > 0
                        for x in [lo + (hi - lo) * (k + 0.5) / 200 for k in range(200)]
                    )
                )(float(t.split("<")[0]), float(t.split("<")[2]))
                if "lowest point (2, −2)" in g
                else False
            ),
        ),
    )


CHECKS = {
    "s05": _s05,
    "s06": _s06,
    "s08": _s08,
    "s10": _s10,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
}
