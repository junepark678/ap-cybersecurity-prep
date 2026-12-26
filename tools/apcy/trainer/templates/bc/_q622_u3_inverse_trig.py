"""Machine checks of the written questions of bc-u3-inverse-trig (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

import re

from apcy.trainer.templates.bc._q622 import (
    answer,
    bisect,
    d,
    fn,
    frac,
    mpmath,
    need,
    options_where,
    page,
    tables,
)


def _s07(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown,\ and\ \\\(f\\\)\ is\ one\ of\ \\\(\\arcsin\ x\\\),\ \\\(\\arccos\ x\\\)\ and\ \\\(\\arctan\ x\\\)\.",
        r"FIGURE (.*)",
        r"Which\ is\ \\\(f'\(x\)\\\)\?",
    )
    return answer(
        q,
        options_where(q, lambda t: t == r"-\frac{1}{\sqrt{1 - x^{2}}}")
        if "falls" in g and "(−1, 3.14)" in g
        else "unknown",
    )


def _s10(q) -> str:
    (g,) = page(
        q,
        r"Three\ curves,\ A,\ B\ and\ C,\ are\ shown\.",
        r"FIGURE (.*)",
        r"Which\ curve\ is\ the\ graph\ of\ the\ derivative\ of\ \\\(\\arctan\ x\\\)\?",
    )
    heights = {
        name: (float(a), float(b))
        for name, a, b in re.findall(
            r"Curve ([ABC])(?:, dashed,)? has height ([\d.]+) at x = 0, ([\d.]+) at x = 1", g
        )
    }
    need(len(heights) == 3)

    (key,) = (
        k for k, (at_0, at_1) in heights.items() if abs(at_0 - 1) < 0.01 and abs(at_1 - 0.5) < 0.01
    )
    return answer(q, f"Curve {key}")


def _s12(q) -> str:
    (a,) = page(
        q,
        r"Let\ \\\(f\(x\)\ =\ \\arctan\\left\(\\frac\{1\ \+\ x\}\{1\ \-\ x\}\\right\)\\\)\.\ What\ is\ \\\(f'\((.+?)\)\\\)\?",
    )
    return answer(q, frac(d(lambda x: mpmath.atan((1 + x) / (1 - x)), int(a))))


def _s14(q) -> str:
    (t,) = page(
        q,
        r"Let\ \\\(h\(x\)\ =\ f\(\\arcsin\ x\)\\\)\.",
        r"(TABLE .*)",
        r"What\ is\ \\\(h'\\left\(\\frac\{1\}\{2\}\\right\)\\\)\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda o: (
                abs(fn(o)(0) - int(tables(t)["f'(u)"][1]) / mpmath.sqrt(1 - mpmath.mpf(1) / 4))
                < 1e-9
            ),
        ),
    )


def _s15(q) -> str:
    (c,) = page(
        q,
        r"At\ which\ positive\ \\\(x\\\)\ does\ \\\(g\(x\)\ =\ \\arctan\ x\ \-\ \\frac\{x\}\{(.+?)\}\\\)\ have\ a\ horizontal\ tangent\ line\?",
    )
    return answer(q, frac(bisect(lambda x: d(lambda t: mpmath.atan(t) - t / int(c), x), 0, 50)))


CHECKS = {"s07": _s07, "s10": _s10, "s12": _s12, "s14": _s14, "s15": _s15}
