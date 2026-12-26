"""Machine checks of the written questions of bc-u2-basic-rules (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    bisect,
    covers,
    d,
    fn,
    frac,
    graph_value,
    graphs,
    mpmath,
    need,
    options_where,
    page,
    points,
    slope_at,
)


def _s07(q) -> str:
    (g,) = page(
        q,
        r"The\ graphs\ of\ \\\(f\\\)\ and\ \\\(g\\\)\ are\ shown\.\ They\ are\ a\ fixed\ distance\ apart\.",
        r"FIGURE (.*)",
        r"What\ is\ \\\(f'\(x\)\ \-\ g'\(x\)\\\)\?",
    )
    need(
        len(points(g)) == 6
        and all(
            a[0] == b[0] and abs(a[1] - b[1] - 2) < 1e-9
            for a, b in zip(points(g)[:3], points(g)[3:])
        )
    )
    return answer(q, (r"0 at every \(x\)" if "the same parabola 2 units lower" in g else "no"))


def _s08(q) -> str:
    page(
        q,
        r"Which\ is\ the\ derivative\ of\ \\\(e\^\{x\ \+\ 2\}\\\)\?",
    )
    return answer(
        q, options_where(q, lambda t: abs(fn(t)(1) - d(lambda x: mpmath.e ** (x + 2), 1)) < 1e-10)
    )


def _s09(q) -> str:
    c, g = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown,\ and\ \\\(h\(x\)\ =\ (.+?)\ \-\ f\(x\)\\\)\.",
        r"FIGURE (.*)",
        r"On\ which\ interval\ is\ \\\(h'\(x\)\ =\ 2\\\)\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                "<" in t
                and -slope_at(
                    graphs(g)["f"],
                    (Fraction(t.split("<")[0].strip()) + Fraction(t.split("<")[2].strip())) / 2,
                )
                == 2
            ),
        ),
    )


def _s11(q) -> str:
    (a,) = page(
        q,
        r"At\ which\ \\\(x\\\)\ is\ the\ slope\ of\ \\\(y\ =\ e\^\{x\}\\\)\ equal\ to\ (.+?)\?",
    )
    return answer(q, options_where(q, lambda t: t == rf"x = \ln {a}"))


def _s12(q) -> str:
    a, b = page(
        q,
        r"At\ which\ \\\(x\\\)\ do\ \\\(y\ =\ (.+?)\^\{x\}\\\)\ and\ \\\(y\ =\ (.+?)\^\{x\}\\\)\ have\ the\ same\ slope\?",
    )
    return answer(
        q, frac(bisect(lambda x: d(lambda t: int(a) ** t, x) - d(lambda t: int(b) ** t, x), -3, 1))
    )


def _s13(q) -> str:
    a, v = page(
        q,
        r"\\\(f\(x\)\ =\ x\^\{k\}\\\)\ with\ a\ constant\ \\\(k\ >\ 1\\\),\ and\ \\\(f'\((.+?)\)\ =\ (.+?)\\\)\.\ What\ is\ \\\(k\\\)\?",
    )
    return answer(q, frac(bisect(lambda k: k * int(a) ** (k - 1) - int(v), 2, 12)))


def _s14(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f'\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"At\ how\ many\ points\ of\ \\\(0\ <\ x\ <\ 6\\\)\ does\ \\\(f\(x\)\ \-\ \\frac\{x\^\{2\}\}\{2\}\\\)\ have\ a\ horizontal\ tangent\?",
    )
    need(covers(graphs(g)["f'"], 0, 6))
    return answer(
        q,
        str(
            len(
                {
                    x
                    for x in (Fraction(k, 60) for k in range(1, 360))
                    if graph_value(graphs(g)["f'"], x) == x
                }
            )
        ),
    )


def _s15(q) -> str:
    (n,) = page(
        q,
        r"\\\(p\(x\)\ =\ 1\ \+\ x\ \+\ x\^\{2\}\ \+\ \\cdots\ \+\ x\^\{(.+?)\}\\\)\.\ What\ is\ \\\(p'\(1\)\\\)\?",
    )
    return answer(q, frac(d(lambda x: sum(x**k for k in range(int(n) + 1)), 1)))


CHECKS = {
    "s07": _s07,
    "s08": _s08,
    "s09": _s09,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
}
