"""Machine checks of the written questions of bc-u3-implicit (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    d,
    frac,
    mpmath,
    options_where,
    page,
    row,
    tex,
)


def _s09(q) -> str:
    (c,) = page(
        q,
        r"A\ student\ finds\ \\\(\\frac\{dy\}\{dx\}\ =\ \-\\frac\{x\}\{3y\}\\\)\ for\ \\\(x\^\{2\}\ \+\ 3y\^\{2\}\ =\ (.+?)\\\)\.\ At\ which\ of\ these\ points\ may\ the\ student\ use\ it\ for\ the\ slope\ of\ the\ curve\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                sum(k * int(v) ** 2 for k, v in zip((1, 3), t.strip("()").split(","))) == int(c)
            ),
        ),
    )


def _s10(q) -> str:
    (c,) = page(
        q,
        r"At\ which\ of\ these\ points\ does\ the\ curve\ \\\(x\^\{2\}\ \-\ xy\ \+\ y\^\{2\}\ =\ (.+?)\\\)\ have\ a\ vertical\ tangent\ line\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                "," in t
                and "sqrt" not in t
                and (lambda x, y: x * x - x * y + y * y == int(c) and 2 * y == x)(
                    *map(int, t.strip("()").split(","))
                )
            ),
        ),
    )


def _s11(q) -> str:
    a, b = page(
        q,
        r"The\ curves\ \\\(x\^\{2\}\ \+\ y\^\{2\}\ =\ 5\\\)\ and\ \\\(x\ y\ =\ 2\\\)\ both\ pass\ through\ \\\(\((.+?),\ (.+?)\)\\\)\.\ What\ are\ their\ slopes\ there,\ in\ that\ order\?",
    )
    return answer(q, rf"\({frac(Fraction(-int(a), int(b)))}\) and {tex(Fraction(-int(b), int(a)))}")


def _s14(q) -> str:
    c, a, b, t = page(
        q,
        r"\\\(y\\\)\ satisfies\ \\\(x\ y\ \+\ g\(y\)\ =\ (.+?)\\\)\ near\ \\\(\((.+?),\ (.+?)\)\\\),\ where\ \\\(g\\\)\ is\ differentiable\.",
        r"(TABLE .*)",
        r"What\ is\ \\\(\\frac\{dy\}\{dx\}\\\)\ at\ that\ point\?",
    )
    return answer(
        q, frac(Fraction(-int(b)) / (int(a) + int(list(row(t, "g'(u)").values())[int(b) - 1])))
    )


def _s15(q) -> str:
    (a,) = page(
        q,
        r"\\\(y\\\)\ satisfies\ \\\(\\sin\(x\ \+\ y\)\ =\ (.+?)x\\\)\ near\ the\ point\ \\\(\(0,\ \\pi\)\\\)\.\ What\ is\ \\\(\\frac\{dy\}\{dx\}\\\)\ there\?",
    )
    return answer(q, frac(d(lambda x: mpmath.pi - mpmath.asin(int(a) * x) - x, 0)))


CHECKS = {"s09": _s09, "s10": _s10, "s11": _s11, "s14": _s14, "s15": _s15}
