"""Machine checks of the written questions of bc-u3-higher-order (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    answer,
    d,
    frac,
    graph_value,
    graphs,
    need,
    page,
    re,
    slope_at,
)


def _s06(q) -> str:
    g, a = page(
        q,
        r"The\ graph\ shows\ \\\(f'\\\),\ the\ derivative\ of\ \\\(f\\\)\.",
        r"FIGURE (.*)",
        r"What\ is\ \\\(f''\((.+?)\)\\\)\?",
    )
    return answer(q, frac(slope_at(graphs(g)["f'"], int(a))))


def _s08(q) -> str:
    (n,) = page(
        q,
        r"What\ is\ the\ least\ \\\(n\\\)\ for\ which\ the\ \\\(n\\\)th\ derivative\ of\ \\\(x\^\{(.+?)\}\ \-\ x\^\{2\}\\\)\ is\ zero\ for\ every\ \\\(x\\\)\?",
    )
    return answer(q, str(int(n) + 1))


def _s10(q) -> str:
    (n,) = page(
        q,
        r"What\ is\ the\ (.+?)th\ derivative\ of\ \\\(\\cos\ x\\\)\?",
    )
    return answer(
        q,
        {0: "cos", 1: "-sin", 2: "-cos", 3: "sin"}[int(n) % 4] + " x"
        if False
        else {0: r"\(\cos x\)", 1: r"\(-\sin x\)", 2: r"\(-\cos x\)", 3: r"\(\sin x\)"}[int(n) % 4],
    )


def _s12(q) -> str:
    page(
        q,
        r"Let\ \\\(f\(x\)\ =\ \\frac\{1\}\{1\ \-\ x\}\\\)\.\ What\ is\ the\ fourth\ derivative\ of\ \\\(f\\\)\ at\ \\\(0\\\)\?",
    )
    return answer(q, frac(d(lambda x: 1 / (1 - x), 0, 4)))


def _s13(q) -> str:
    g, a = page(
        q,
        r"The\ graph\ shows\ \\\(f'\\\),\ the\ derivative\ of\ \\\(f\\\)\.",
        r"FIGURE (.*)",
        r"Let\ \\\(h\(x\)\ =\ x\ f'\(x\)\\\)\.\ Find\ \\\(h'\((.+?)\)\\\)\.",
    )
    return answer(
        q, frac(graph_value(graphs(g)["f'"], int(a)) + int(a) * slope_at(graphs(g)["f'"], int(a)))
    )


def _s14(q) -> str:
    g, o = page(
        q,
        r"The\ graph\ shows\ \\\(f\(x\)\ =\ a\ \\sin\(bx\)\\\)\ with\ \\\(b\ >\ 0\\\)\.",
        r"FIGURE (.*)",
        r"What\ is\ the\ (.+?)\ derivative\ of\ \\\(f\\\)\ at\ \\\(x\ =\ 0\\\)\?",
    )
    need(
        re.findall(r"-?[0-9]+|π", g.replace("−", "-"))
        == ["0", "0", "3", "π", "4", "0", "π", "2", "-3", "3", "π", "4", "0", "π", "π", "4", "3"]
    )
    return answer(q, str(3 * 2**5) if "maximum of 3 at x = π/4" in g and o == "fifth" else "no")


def _s15(q) -> str:
    (c,) = page(
        q,
        r"\\\(f\(x\)\ =\ x\^\{2\}\ g\(x\)\\\),\ where\ \\\(g\\\)\ has\ derivatives\ of\ all\ orders\ and\ \\\(g'\(0\)\ =\ (.+?)\\\)\.\ What\ is\ \\\(f'''\(0\)\\\)\?",
    )
    return answer(q, str(6 * int(c)))


CHECKS = {"s06": _s06, "s08": _s08, "s10": _s10, "s12": _s12, "s13": _s13, "s14": _s14, "s15": _s15}
