"""Machine checks of the written questions of bc-u3-inverse-trig (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    answer,
    bisect,
    d,
    fn,
    frac,
    mpmath,
    options_where,
    page,
    tables,
)


def _s07(q) -> str:
    (c,) = page(
        q,
        r"Let\ \\\(f\(x\)\ =\ \\arcsin\(x\ \-\ (.+?)\)\\\)\.\ What\ is\ \\\(f'\(2\)\\\)\?",
    )
    return answer(q, frac(d(lambda x: mpmath.asin(x - int(c)), 2)))


def _s10(q) -> str:
    c, v = page(
        q,
        r"Let\ \\\(f\(x\)\ =\ \\arccos\\left\(\\frac\{x\}\{(.+?)\}\\right\)\\\)\.\ What\ is\ \\\(f'\(\\sqrt\{(.+?)\}\)\\\)\?",
    )
    return answer(q, frac(d(lambda x: mpmath.acos(x / int(c)), mpmath.sqrt(int(v)))))


def _s11(q) -> str:
    page(
        q,
        r"Which\ is\ the\ derivative\ of\ \\\(\\arctan\(e\^\{x\}\)\\\)\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                "arcsin" not in t
                and "sqrt" not in t
                and abs(fn(t)(1) - d(lambda x: mpmath.atan(mpmath.e**x), 1)) < 1e-9
            ),
        ),
    )


def _s13(q) -> str:
    (a,) = page(
        q,
        r"Let\ \\\(f\(x\)\ =\ \\arctan\\left\(\\frac\{1\ \+\ x\}\{1\ \-\ x\}\\right\)\\\)\.\ What\ is\ \\\(f'\((.+?)\)\\\)\?",
    )
    return answer(q, frac(d(lambda x: mpmath.atan((1 + x) / (1 - x)), int(a))))


def _s15(q) -> str:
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


def _s16(q) -> str:
    (c,) = page(
        q,
        r"At\ which\ positive\ \\\(x\\\)\ does\ \\\(g\(x\)\ =\ \\arctan\ x\ \-\ \\frac\{x\}\{(.+?)\}\\\)\ have\ a\ horizontal\ tangent\ line\?",
    )
    return answer(q, frac(bisect(lambda x: d(lambda t: mpmath.atan(t) - t / int(c), x), 0, 50)))


CHECKS = {"s07": _s07, "s10": _s10, "s11": _s11, "s13": _s13, "s15": _s15, "s16": _s16}
