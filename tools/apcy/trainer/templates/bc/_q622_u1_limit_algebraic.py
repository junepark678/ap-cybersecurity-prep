"""Machine checks of the written questions of bc-u1-limit-algebraic (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    answer,
    fn,
    frac,
    lim,
    mpmath,
    options_where,
    page,
    re,
    row,
)


def _s04(q) -> str:
    a, b, c, e = page(
        q,
        r"\\lim_\{x\ \\to\ (.+?)\^\{\-\}\}\ \\left\((.+?)\\right\)\ \\frac\{\|x\ \-\ (.+?)\|\}\{x\ \-\ (.+?)\}",
        r"What\ is\ this\ limit\?",
    )
    return answer(q, lim(fn(rf"\left({b}\right) \frac{{|x - {c}|}}{{x - {e}}}"), int(a), -1))


def _s06(q) -> str:
    page(
        q,
        r"Which\ of\ these\ limits\ has\ the\ form\ \\\(\\frac\{0\}\{0\}\\\)\ when\ \\\(x\ =\ 2\\\)\ is\ substituted\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda t: all(
                abs(fn(part)(2)) < 1e-30
                for part in re.fullmatch(r"\\lim_\{x \\to 2\} \\frac\{(.+)\}\{(.+)\}", t).groups()
            ),
        ),
    )


def _s07(q) -> str:
    a, b, c = page(
        q,
        r"\\lim_\{x\ \\to\ (.+?)\}\ \\frac\{(.+?)\}\{(.+?)\}",
        r"What\ is\ this\ limit\?",
    )
    return answer(q, lim(fn(rf"\frac{{{b}}}{{{c}}}"), int(a)))


def _s10(q) -> str:
    (a,) = page(
        q,
        r"Suppose\ that\ \\\(\\lim_\{x\ \\to\ 0\}\ \\frac\{f\(x\)\}\{x\}\ =\ (.+?)\\\)\.",
        r"\\lim_\{x\ \\to\ 0\}\ \\frac\{x\^\{2\}\ \+\ f\(x\)\}\{f\(x\)\ \-\ x\}",
        r"What\ is\ this\ limit\?",
    )
    return answer(q, lim(lambda x: (x**2 + int(a) * x) / (int(a) * x - x), 0))


def _s11(q) -> str:
    t, a = page(
        q,
        r"\\\(p\(x\)\ =\ \(x\ \-\ 2\)\ A\(x\)\\\)\ and\ \\\(q\(x\)\ =\ \(x\ \-\ 2\)\ B\(x\)\\\),\ where\ \\\(A\\\)\ and\ \\\(B\\\)\ are\ continuous\.\ The\ table\ gives\ some\ of\ their\ values\.",
        r"(TABLE .*)",
        r"What\ is\ \\\(\\lim_\{x\ \\to\ (.+?)\}\ \\frac\{x\ p\(x\)\}\{q\(x\)\}\\\)\?",
    )
    return answer(q, frac(int(a) * row(t, "A(x)")[int(a)] / row(t, "B(x)")[int(a)]))


def _s12(q) -> str:
    (a,) = page(
        q,
        r"\\lim_\{x\ \\to\ 0\^\{\-\}\}\ \\frac\{\\sqrt\{x\^\{4\}\ \+\ (.+?)x\^\{2\}\}\}\{x\}",
        r"What\ is\ this\ limit\?",
    )
    return answer(q, lim(lambda x: mpmath.sqrt(x**4 + int(a) * x**2) / x, 0, -1))


def _s13(q) -> str:
    a, b, c, e = page(
        q,
        r"\\lim_\{x\ \\to\ (.+?)\}\ \\frac\{\\sqrt\{x\ \+\ (.+?)\}\ \-\ (.+?)\}\{\\sqrt\[3\]\{x\}\ \-\ (.+?)\}",
        r"What\ is\ this\ limit\?",
    )
    return answer(
        q, lim(lambda x: (mpmath.sqrt(x + int(b)) - int(c)) / (mpmath.cbrt(x) - int(e)), int(a))
    )


def _s14(q) -> str:
    r, s = page(
        q,
        r"The\ constants\ \\\(a\\\)\ and\ \\\(b\\\)\ are\ such\ that\ \\\(\\lim_\{x\ \\to\ (.+?)\}\ \\frac\{x\^\{2\}\ \+\ ax\ \+\ b\}\{\(x\ \-\ (.+?)\)\^\{2\}\}\\\)\ is\ a\ finite\ number\.\ What\ is\ \\\(a\\\)\?",
    )
    return answer(q, str(-2 * int(r)) if r == s else "no")


CHECKS = {
    "s04": _s04,
    "s06": _s06,
    "s07": _s07,
    "s10": _s10,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
}
