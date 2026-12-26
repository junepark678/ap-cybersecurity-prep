r"""Unit 10 new series from old ones: substitution, products with a power, d/dx and the integral.

``t1`` is typed: a coefficient or a derivative at 0 after a substitution (easy); a coefficient
after differentiating, integrating or multiplying by a power (medium); a definite integral
estimated from two terms, or a limit found by series (hard). ``t2`` is a choice: the series of a
substituted function (easy); the series of a fraction that must be rewritten first, or of a
derivative or integral (medium); the interval of a differentiated or integrated series, or the
first terms of a known series with a quadratic put into it (hard). ln(1 + x) and arctan x count as
results of integration and live here.

The solvers take Taylor coefficients of the printed function numerically, add the printed terms,
differentiate or integrate them numerically, or judge each end of an interval from the terms
there.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import factorial
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    math,
    plain_text,
)
from apcy.trainer.templates.bc._shared import typed, work
from apcy.trainer.templates.bc._u10 import (
    asked,
    four,
    named,
    read_named,
    read_series,
    series,
    settle,
    templates,
    when_asked,
)

SKILL = "bc-u10-series-operations"

CHAIN = "chain"
POWER = "power"
CONSTANT = "constant"
ENDS = "ends"


def _times(k: int, body: str) -> str:
    """k times a variable part, with 1 and -1 not written."""
    if k == 1:
        return body
    return f"-{body}" if k == -1 else f"{k}{body}"


def _x(p: int) -> str:
    return "x" if p == 1 else f"x^{{{p}}}"


# The known series: the exponent of u in the nth nonzero term, and its coefficient.
def _known(kind: str, power: int) -> Fraction:
    """The coefficient of u^power in the series of the named function of u."""
    if power < 0:
        return Fraction(0)
    if kind == "e":
        return Fraction(1, factorial(power))
    if kind == "sin":
        return Fraction((-1) ** (power // 2), factorial(power)) if power % 2 else Fraction(0)
    if kind == "cos":
        return Fraction(0) if power % 2 else Fraction((-1) ** (power // 2), factorial(power))
    if kind == "geometric":  # 1/(1 - u)
        return Fraction(1)
    if kind == "log":  # ln(1 + u)
        return Fraction((-1) ** (power + 1), power) if power else Fraction(0)
    if kind == "arctan":
        return Fraction((-1) ** (power // 2), power) if power % 2 else Fraction(0)
    raise ValueError(kind)


def _written(kind: str, k: int, p: int) -> str:
    """The named function at u = k x^p."""
    u = _times(k, _x(p))
    if kind == "e":
        return f"e^{{{u}}}"
    if kind in ("sin", "cos", "arctan"):
        name = {"sin": r"\sin", "cos": r"\cos", "arctan": r"\arctan"}[kind]
        return rf"{name}\left({u}\right)"
    if kind == "geometric":
        return rf"\frac{{1}}{{1 {'-' if k > 0 else '+'} {_times(abs(k), _x(p))}}}"
    return rf"\ln\left(1 {'+' if k > 0 else '-'} {_times(abs(k), _x(p))}\right)"


def _of(kind: str, k: int, p: int, degree: int) -> Fraction:
    """The coefficient of x^degree in the named function at k x^p."""
    if degree % p:
        return Fraction(0)
    return _known(kind, degree // p) * Fraction(k) ** (degree // p)


def _substitution(rng: Random, kinds, powers=(1, 2, 3)):
    kind, p = rng.choice(kinds), rng.choice(powers)
    k = rng.choice((-4, -3, -2, -1, 2, 3, 4, 5))
    if kind in ("sin", "cos", "arctan") and k < 0:
        k = -k
    return kind, k, p


def _degree(rng: Random, kind: str, p: int, high: int = 8) -> int:
    found = [d for d in range(2, high + 1) if _of(kind, 2, p, d)]
    if not found:
        raise Reject("no term")
    return rng.choice(found)


def _slips(kind: str, k: int, p: int, degree: int, key: Fraction) -> list:
    """The slips of a substitution."""
    n = degree // p
    base = _known(kind, n)
    rows = [
        (base * k, rf"The whole of \({_times(k, _x(p))}\) takes the power {n}, so {k} does too.",
         CHAIN),
        (base, "The number inside the function is missing.", CHAIN),
    ]  # fmt: skip
    if p > 1:
        rows.append(
            (_known(kind, degree) * Fraction(k) ** degree,
             rf"\(x^{{{degree}}}\) is the term with power {n} of \({_times(k, _x(p))}\), not "
             rf"power {degree}.", POWER)
        )  # fmt: skip
    rows.append((-key, "Check the sign of the term.", CHAIN))
    return [row for row in rows if row[0] != 0 and row[0] != key]


# -- typed: easy --------------------------------------------------------------------


def _substituted_coefficient(rng: Random) -> Draft:
    kind, k, p = _substitution(rng, ("e", "sin", "cos", "geometric"))
    degree = _degree(rng, kind, p)
    key = _of(kind, k, p, degree)
    if abs(key.numerator) > 1000 or key.denominator > 1000:
        raise Reject("too long by hand")
    n = degree // p
    return typed(
        [
            rf"What is the coefficient of \(x^{{{degree}}}\) in the Maclaurin series for this "
            "function?",
            math(f"f(x) = {_written(kind, k, p)}", display=True),
        ],
        key,
        _slips(kind, k, p, degree, key),
        work(
            rf"Put \({_times(k, _x(p))}\) into the known series. The power \(x^{{{degree}}}\) "
            rf"comes from its term with power {n}.",
            rf"\left({mathwrite.number(_known(kind, n))}\right) \left({k}\right)^{{{n}}} = "
            f"{mathwrite.number(key)}",
        ),
    )


def _substituted_derivative(rng: Random) -> Draft:
    kind, k, p = _substitution(rng, ("e", "sin", "cos"), (2, 3, 4))
    order = _degree(rng, kind, p, 9)
    coefficient = _of(kind, k, p, order)
    key = factorial(order) * coefficient
    if key.denominator != 1 or abs(key) > 10**5:
        raise Reject("too large")
    rows = [
        (coefficient, rf"That is the coefficient of \(x^{{{order}}}\). The derivative is "
         rf"\({order}!\) times it.", POWER),
        (-key, "Check the sign of the term.", CHAIN),
        (factorial(order) * _known(kind, order // p) * k,
         rf"The whole of \({_times(k, _x(p))}\) takes the power {order // p}.", CHAIN),
    ]  # fmt: skip
    return typed(
        [
            rf"What is \(f^{{({order})}}(0)\)?",
            math(f"f(x) = {_written(kind, k, p)}", display=True),
        ],
        key,
        [row for row in rows if row[0] != key],
        work(
            rf"Find the coefficient of \(x^{{{order}}}\) from the known series, then multiply "
            rf"by \({order}!\).",
            rf"{order}! \cdot \left({mathwrite.number(coefficient)}\right) = "
            f"{mathwrite.number(key)}",
        ),
    )


# -- typed: medium --------------------------------------------------------------------


def _after_calculus(rng: Random) -> Draft:
    kind, k, p = _substitution(rng, ("e", "sin", "cos", "geometric", "log", "arctan"), (1, 1, 2))
    if kind in ("log", "arctan") and p == 2 and rng.random() < 0.5:
        p = 1
    how = rng.choice(("integral", "itself", "derivative"))
    if how == "itself" and kind not in ("log", "arctan"):
        how = "integral"
    inner = _written(kind, k, p)
    if how == "integral":
        degree = rng.randint(3, 7)
        base = _of(kind, k, p, degree - 1)
        key = base / degree
        stem_text = rf"g(x) = \int_0^x f(t) \, dt, \quad f(x) = {inner}"
        rows = [
            (base, rf"Integrating \(x^{{{degree - 1}}}\) also divides by {degree}.", POWER),
            (_of(kind, k, p, degree), rf"Integrating raises the power, so \(x^{{{degree}}}\) "
             rf"comes from the term in \(x^{{{degree - 1}}}\).", POWER),
        ]  # fmt: skip
        if degree > 2:
            rows.append((base / (degree - 1), rf"Divide by the new power, {degree}.", POWER))
    elif how == "derivative":
        if kind in ("log", "arctan") and p == 1:
            degree = rng.randint(2, 4)
        else:
            degree = rng.randint(2, 5)
        base = _of(kind, k, p, degree + 1)
        key = base * (degree + 1)
        stem_text = rf"g(x) = f'(x), \quad f(x) = {inner}"
        rows = [
            (base, rf"Differentiating also multiplies by {degree + 1}.", POWER),
            (_of(kind, k, p, degree), rf"Differentiating lowers the power, so \(x^{{{degree}}}\) "
             rf"comes from the term in \(x^{{{degree + 1}}}\).", POWER),
            (base * degree, rf"Multiply by the old power, {degree + 1}.", POWER),
        ]  # fmt: skip
    else:
        degree = rng.randint(2, 7)
        key = _of(kind, k, p, degree)
        stem_text = f"g(x) = {inner}"
        rows = _slips(kind, k, p, degree, key)
    if key == 0:
        raise Reject("no term")
    if abs(key.numerator) > 1000 or key.denominator > 1000:
        raise Reject("too long by hand")
    return typed(
        [
            rf"What is the coefficient of \(x^{{{degree}}}\) in the Maclaurin series for "
            r"\(g\)?",
            math(stem_text, display=True),
        ],
        key,
        [row for row in rows if row[0] != 0 and row[0] != key],
        work(
            "Write the series for the known function, then differentiate or integrate it term "
            "by term.",
            rf"\text{{coefficient}} = {mathwrite.number(key)}",
        ),
    )


def _times_power(rng: Random) -> Draft:
    kind, k, p = _substitution(rng, ("e", "sin", "cos", "geometric"), (1, 1, 2))
    m = rng.choice((1, 2, 3))
    inner_degree = _degree(rng, kind, p, 6)
    degree = inner_degree + m
    key = _of(kind, k, p, inner_degree)
    body = _written(kind, k, p)
    if kind == "geometric":
        body = body.replace(r"\frac{1}", rf"\frac{{{_x(m)}}}", 1)
    else:
        body = rf"{_x(m)} {body}"
    rows = [
        (_of(kind, k, p, degree), rf"The factor \({_x(m)}\) raises every power. \(x^{{{degree}}}\) "
         rf"comes from the term in \(x^{{{inner_degree}}}\).", POWER),
        *_slips(kind, k, p, inner_degree, key),
    ]  # fmt: skip
    return typed(
        [
            rf"What is the coefficient of \(x^{{{degree}}}\) in the Maclaurin series for this "
            "function?",
            math(f"f(x) = {body}", display=True),
        ],
        key,
        [row for row in rows if row[0] != 0 and row[0] != key],
        work(
            rf"Take the term in \(x^{{{inner_degree}}}\) of the other factor; \({_x(m)}\) raises "
            "it to the power asked.",
            rf"\text{{coefficient}} = {mathwrite.number(key)}",
        ),
    )


# -- typed: hard ------------------------------------------------------------------------


def _estimate_integral(rng: Random) -> Draft:
    kind = rng.choice(("e", "sin", "cos"))
    k = rng.choice((-3, -2, -1, 1, 2, 3) if kind == "e" else (1, 2, 3))
    p = rng.choice((2, 3, 4) if kind != "sin" else (2, 3))
    upper = rng.choice((Fraction(1), Fraction(1, 2)))
    # Two terms estimate the integral only while what is put into the series stays small.
    if abs(k) * upper**p > 1:
        raise Reject("the series has not settled after two terms")
    m = rng.choice((0, 0, 1, 2))
    degrees = [d for d in range(0, 30) if _of(kind, k, p, d)][:3]
    terms = [_of(kind, k, p, d) * upper ** (d + m + 1) / (d + m + 1) for d in degrees]
    key = terms[0] + terms[1]
    if key.denominator > 1000 or abs(key) > 100:
        raise Reject("awkward")
    rows = [
        (sum(_of(kind, k, p, d) * upper ** (d + m) for d in degrees[:2]),
         "That adds the terms at the upper limit without integrating them.", POWER),
        (terms[0], "Use two terms.", POWER),
        (sum(terms), "That uses three terms.", POWER),
        (terms[0] - terms[1], "Check the sign of the second term.", CHAIN),
    ]  # fmt: skip
    shown = mathwrite.number(upper)
    integrand = _written(kind, k, p)
    if m:
        integrand = rf"{_x(m)} {integrand}"
    return typed(
        [
            "Use the first two nonzero terms of the Maclaurin series of the function under the "
            "integral sign to estimate this integral.",
            math(rf"\int_0^{{{shown}}} {integrand} \, dx", display=True),
        ],
        key,
        [row for row in rows if abs(row[0] - key) > Fraction(1, 100)],
        work(
            "Integrate the two terms from 0 to the upper limit and add them.",
            f"{mathwrite.number(terms[0])} + \\left({mathwrite.number(terms[1])}\\right) = "
            f"{mathwrite.number(key)}",
        ),
    )


# For each limit: the function, the part of its series that the numerator takes away, the power
# that is left first, its coefficient at u = kx, and the number that power is divided by.
LIMITS = {
    "sin": (lambda u, k: rf"\sin\left({u}\right) - {u}", 3, lambda k: Fraction(-(k**3), 6), 6),
    "arctan": (
        lambda u, k: rf"\arctan\left({u}\right) - {u}",
        3,
        lambda k: Fraction(-(k**3), 3),
        3,
    ),
    "cos4": (
        lambda u, k: rf"\cos\left({u}\right) - 1 + \frac{{{k * k}x^{{2}}}}{{2}}",
        4,
        lambda k: Fraction(k**4, 24),
        24,
    ),
    "e3": (
        lambda u, k: rf"e^{{{u}}} - 1 - {u} - \frac{{{k * k}x^{{2}}}}{{2}}",
        3,
        lambda k: Fraction(k**3, 6),
        6,
    ),
    "log3": (
        lambda u, k: rf"\ln\left(1 + {u}\right) - {u} + \frac{{{k * k}x^{{2}}}}{{2}}",
        3,
        lambda k: Fraction(k**3, 3),
        3,
    ),
}


def _limit_by_series(rng: Random) -> Draft:
    name = rng.choice(list(LIMITS))
    top, power, value, under = LIMITS[name]
    k = rng.randint(2, 6)
    c = rng.choice((1, 1, 2, 3, 4))
    key = value(k) / c
    if name in ("cos4", "e3", "log3") and k % 2 == 0:
        raise Reject("an unreduced fraction in the numerator")
    rows = [
        (-key, "Check the sign of the first term left.", CHAIN),
        (value(1) / c, f"The factor {k} is raised to the power {power}.", CHAIN),
        (value(k) / k ** (power - 1) / c, f"The factor {k} is raised to the power {power}.", CHAIN),
        (key * under, f"The first term left is divided by {under} in its series.", POWER),
    ]  # fmt: skip
    return typed(
        [
            "Find this limit.",
            math(
                rf"\lim_{{x \to 0}} \frac{{{top(f'{k}x', k)}}}{{{_times(c, _x(power))}}}",
                display=True,
            ),
        ],
        key,
        [row for row in rows if row[0] != key],
        work(
            "Replace the function by its series. The terms taken away cancel, and one term is "
            "left over the power below.",
            rf"\text{{limit}} = {mathwrite.number(key)}",
        ),
    )


# -- choice: easy --------------------------------------------------------------------------


def _general(kind: str, k: int, raised: str, exponent: str, alternate: bool) -> str:
    top = []
    if alternate:
        top.append("(-1)^{n}")
    top.append(rf"{k}^{{{raised}}}" if not top else rf"\cdot {k}^{{{raised}}}")
    top.append(f"x^{{{exponent}}}")
    body = " ".join(top)
    return rf"\frac{{{body}}}{{n!}}" if kind == "e" else body


def _substituted(rng: Random) -> Draft:
    kind = rng.choice(("e", "geometric"))
    k, p = rng.randint(2, 6), rng.choice((2, 3, 4))
    inside, down = rng.random() < 0.5, rng.random() < 0.5
    # f((kx)^p) or f(k x^p), with either sign.
    u = rf"\left({k}x\right)^{{{p}}}" if inside else f"{k}x^{{{p}}}"
    if kind == "e":
        function = f"e^{{{'-' if down else ''}{u}}}"
    else:
        function = rf"\frac{{1}}{{1 {'+' if down else '-'} {u}}}"
    raised = f"{p}n" if inside else "n"
    rows = []
    for power in (f"{p}n", "n"):
        for alternate in (down, not down):
            right = power == raised and alternate == down
            wrong = []
            if power != raised:
                wrong.append(
                    rf"The power of {k} is \({raised}\): "
                    + (
                        "it is inside the bracket with \\(x\\)."
                        if inside
                        else "it is not raised with \\(x\\)."
                    )
                )
            if alternate != down:
                wrong.append("Check the sign of the term with \\(n = 1\\).")
            rows.append(
                (
                    named(_general(kind, k, power, f"{p}n", alternate), 0),
                    "This is the series." if right else " ".join(wrong),
                    right,
                    CHAIN,
                )
            )
    return Draft(
        [
            "Which of these is the Maclaurin series for this function?",
            math(f"f(x) = {function}", display=True),
        ],
        four(rows),
        work(
            r"Take the whole expression that replaces \(x\) in the known series and raise all of "
            r"it to the nth power.",
            series(_general(kind, k, raised, f"{p}n", down), 0),
        ),
    )


def _rewritten_term(alternate: bool, c: int, under: str, p: int) -> str:
    top = f"x^{{{'n' if p == 1 else f'{p}n'}}}"
    if alternate:
        top = f"(-1)^{{n}} {top}"
    return rf"\frac{{{top}}}{{{c}^{{{under}}}}}"


def _rewritten(rng: Random) -> Draft:
    c, p = rng.randint(2, 7), rng.choice((1, 1, 2, 3))
    down = rng.random() < 0.5
    # c/(c -+ x^p) has c^n below; 1/(c -+ x^p) has c^(n+1).
    scaled = rng.random() < 0.5
    top = str(c) if scaled else "1"
    function = rf"\frac{{{top}}}{{{c} {'+' if down else '-'} {_x(p)}}}"
    under = "n" if scaled else "n+1"
    rows = []
    for power in ("n", "n+1"):
        for alternate in (down, not down):
            right = power == under and alternate == down
            wrong = []
            if power != under:
                at_zero = "1" if scaled else rf"\dfrac{{1}}{{{c}}}"
                wrong.append(
                    rf"At \(x = 0\) the function is \({at_zero}\), and the term with "
                    r"\(n = 0\) must be that."
                )
            if alternate != down:
                wrong.append("Check the sign of the term with \\(n = 1\\).")
            rows.append(
                (
                    named(_rewritten_term(alternate, c, power, p), 0),
                    "This is the series." if right else " ".join(wrong),
                    right,
                    CONSTANT if power != under else CHAIN,
                )
            )
    return Draft(
        [
            "Which of these is the Maclaurin series for this function?",
            math(f"f(x) = {function}", display=True),
        ],
        four(rows),
        work(
            rf"Divide the top and bottom by {c} to get the form \(\dfrac{{1}}{{1-u}}\), then use "
            "the geometric series.",
            series(_rewritten_term(down, c, under, p), 0),
        ),
    )


# -- choice: medium ----------------------------------------------------------------------------


def _term_pieces(base: str, step: int, b: int) -> str:
    """step n + b."""
    head = "n" if step == 1 else f"{step}n"
    return head if b == 0 else f"{head} {'+' if b > 0 else '-'} {abs(b)}"


def _calculated(rng: Random) -> Draft:
    step = rng.choice((2, 3, 4))
    # From 2: with b = 1 one slip would print a bare 2n, which no key does.
    b = rng.choice((2, 3, 4, 5))
    derivative = rng.random() < 0.5
    under = rng.choice(("n!", "(2n)!", "(n+1)!", ""))
    new = b - 1 if derivative else b + 1
    factor = b if derivative else b + 1
    # Both slips the same way: a second option then has factor and power in step, so that the rule
    # for powers alone, without the series asked about, does not find the key.
    d_factor = d_power = rng.choice((-1, 1))
    exponent = _term_pieces("n", step, b)
    printed = rf"\frac{{x^{{{exponent}}}}}{{{under}}}" if under else f"x^{{{exponent}}}"

    def written(f: int, e: int) -> str:
        times = _term_pieces("n", step, f)
        top = f"x^{{{_term_pieces('n', step, e)}}}"
        if derivative:
            head = times if f == 0 else rf"\left({times}\right)"
            whole = rf"{head} {top}"
            return rf"\frac{{{whole}}}{{{under}}}" if under else whole
        below = times
        if under:
            below = rf"\left({times}\right) {under}" if f else rf"{times} \cdot {under}"
        return rf"\frac{{{top}}}{{{below}}}"

    rows = []
    for f in (factor, factor + d_factor):
        for e in (new, new + d_power):
            right = f == factor and e == new
            wrong = []
            if e != new:
                wrong.append(
                    "Differentiating lowers each power by 1."
                    if derivative
                    else "Integrating raises each power by 1."
                )
            if f != factor:
                wrong.append(
                    "The factor that comes down is the old power."
                    if derivative
                    else "Divide by the new power."
                )
            rows.append(
                (
                    named(written(f, e)),
                    "Each term is right." if right else " ".join(wrong),
                    right,
                    POWER,
                )
            )
    what = r"f'(x)" if derivative else r"\int_0^x f(t) \, dt"
    return Draft(
        [
            rf"Which of these is the series for \({what}\)?",
            math(f"f(x) = {series(printed)}", display=True),
        ],
        four(rows),
        work(
            "Differentiate each term." if derivative else "Integrate each term from 0.",
            series(written(factor, new)),
        ),
    )


def _with_factor(rng: Random) -> Draft:
    """A power times, or under, a substituted exponential less 1."""
    k, p = rng.randint(2, 6), rng.choice((2, 3, 4))
    m = rng.randint(1, p - 1)
    down, divided = rng.random() < 0.5, rng.random() < 0.5
    inner = f"e^{{{'-' if down else ''}{k}x^{{{p}}}}} - 1"
    function = rf"\frac{{{inner}}}{{{_x(m)}}}" if divided else rf"{_x(m)} \left({inner}\right)"
    key = f"{p}n {'-' if divided else '+'} {m}"
    rows = []
    for exponent in (f"{p}n + {m}", f"{p}n - {m}"):
        for alternate in (down, not down):
            right = exponent == key and alternate == down
            wrong = []
            if exponent != key:
                verb = "Dividing by" if divided else "Multiplying by"
                wrong.append(
                    rf"{verb} \({_x(m)}\) {'lowers' if divided else 'raises'} each power by {m}."
                )
            if alternate != down:
                wrong.append("Check the sign of the term with \\(n = 1\\).")
            rows.append(
                (
                    named(_general("e", k, "n", exponent, alternate)),
                    "This is the series." if right else " ".join(wrong),
                    right,
                    POWER if exponent != key else CHAIN,
                )
            )
    return Draft(
        [
            "Which of these is the Maclaurin series for this function?",
            math(f"f(x) = {function}", display=True),
        ],
        four(rows),
        work(
            "Write the series for the exponential, take away the term 1, then shift every power.",
            series(_general("e", k, "n", key, down)),
        ),
    )


# -- choice: hard -------------------------------------------------------------------------------


def _bracket(low: str, high: str, left: bool, right: bool) -> str:
    return rf"\left{'[' if left else '('} {low}, {high} \right{']' if right else ')'}"


def _derived_interval(rng: Random) -> Draft:
    a = rng.choice((-3, -2, -1, 0, 1, 2, 4))
    r = rng.randint(2, 6)
    derivative = rng.random() < 0.5
    # The power of 1/n at the ends of the new series: 0, 1 (two signs) or 2.
    after = rng.choice((0, 1, 1, 2))
    p = after + 1 if derivative else after - 1
    alternate = rng.random() < 0.5
    shift = mathwrite.shift("x", a)
    power = rf"\left({shift}\right)^{{n}}" if a else "x^{n}"
    top = power
    if p == -1:
        top = f"n {power}"
    if alternate:
        top = rf"(-1)^{{n}} {top}"
    bottom = rf"{r}^{{n}}"
    if p >= 1:
        bottom = rf"{'n' if p == 1 else f'n^{{{p}}}'} \cdot {bottom}"
    term = rf"\frac{{{top}}}{{{bottom}}}"
    low, high = str(a - r), str(a + r)
    if after == 0:
        ends = (False, False)
    elif after == 2:
        ends = (True, True)
    else:
        # The end where the terms alternate converges.
        ends = (not alternate, alternate)
    rows = []
    for left in (True, False):
        for right in (True, False):
            correct = (left, right) == ends
            wrong = []
            for given, true, x, side in ((left, ends[0], low, "left"), (right, ends[1], high,
                                                                       "right")):  # fmt: skip
                if given != true:
                    wrong.append(
                        rf"At \(x = {x}\) the new series " + ("converges." if true else "diverges.")
                    )
            rows.append(
                (
                    math(_bracket(low, high, left, right)),
                    "Both ends are right." if correct else " ".join(wrong),
                    correct,
                    ENDS,
                )
            )
    what = r"f'(x)" if derivative else r"\int_{" + str(a) + r"}^x f(t) \, dt"
    return Draft(
        [
            rf"What is the interval of convergence of the series for \({what}\)?",
            math(f"f(x) = {series(term)}", display=True),
        ],
        four(rows),
        work(
            "The radius stays the same. Differentiate or integrate term by term, and test each "
            "end of the new series by itself.",
            _bracket(low, high, *ends),
        ),
    )


def _cubic(c1: Fraction, c2: Fraction, c3: Fraction, constant: int = 1) -> str:
    text = str(constant) if constant else ""
    for coefficient, factor in ((c1, "x"), (c2, "x^{2}"), (c3, "x^{3}")):
        if coefficient:
            piece = mathwrite.term(abs(coefficient), factor)
            if text:
                text += f" {'-' if coefficient < 0 else '+'} {piece}"
            else:
                text = f"-{piece}" if coefficient < 0 else piece
    return text


def _inside(a: int, b: int) -> str:
    """ax + bx^2."""
    return f"{_times(a, 'x')} {'+' if b > 0 else '-'} {_times(abs(b), 'x^{2}')}"


_NO_SQUARE = r"The square of the inside also gives a term in \(x^{2}\)."
_NO_INSIDE = r"The inside has its own \(x^{2}\) term, and it belongs in the coefficient."
_NO_CROSS = r"The square of the inside also gives a term in \(x^{3}\)."
_NO_CUBE = r"The cube of the inside also gives a term in \(x^{3}\)."


def _composed_terms(kind: str, a: int, b: int) -> tuple:
    """The function, its constant term, the coefficients of x, x^2 and x^3, and the likely slips in
    the last two."""
    half, cube = Fraction(a * a, 2), a**3
    # The coefficients of x, x^2 and x^3, then the likely slips in the last two.
    if kind == "e":
        function, constant = f"e^{{{_inside(a, b)}}}", 1
        c1, c2, c3 = a, half + b, Fraction(cube, 6) + a * b
        halved = r"The series of \(e^{u}\) divides \(u^{2}\) by 2."
        seconds = [(half, _NO_INSIDE), (b, _NO_SQUARE), (a * a + b, halved)]
        thirds = [
            (Fraction(cube, 6), _NO_CROSS),
            (Fraction(cube, 6) + 2 * a * b, halved),
            (cube + a * b, r"The series of \(e^{u}\) divides \(u^{3}\) by 6."),
            (a * b, _NO_CUBE),
        ]
    elif kind == "geometric":
        bottom = (
            f"1 {'-' if a > 0 else '+'} {_times(abs(a), 'x')} "
            f"{'-' if b > 0 else '+'} {_times(abs(b), 'x^{2}')}"
        )
        function, constant = rf"\frac{{1}}{{{bottom}}}", 1
        c1, c2, c3 = a, a * a + b, cube + 2 * a * b
        seconds = [(a * a, _NO_INSIDE), (b, _NO_SQUARE)]
        thirds = [
            (cube, _NO_CROSS),
            (cube + a * b, "The square of the inside has its cross term twice."),
            (2 * a * b, _NO_CUBE),
        ]
    else:
        first = f"{'+' if a > 0 else '-'} {_times(abs(a), 'x')}"
        second = f"{'+' if b > 0 else '-'} {_times(abs(b), 'x^{2}')}"
        function, constant = rf"\ln\left(1 {first} {second}\right)", 0
        c1, c2, c3 = a, b - half, Fraction(cube, 3) - a * b
        halved = r"The series of \(\ln(1 + u)\) divides \(u^{2}\) by 2."
        taken = r"In the series of \(\ln(1 + u)\) the \(u^{2}\) term is taken away."
        seconds = [(-half, _NO_INSIDE), (b, _NO_SQUARE), (b - a * a, halved), (b + half, taken)]
        thirds = [
            (Fraction(cube, 3), _NO_CROSS),
            (Fraction(cube, 3) - 2 * a * b, halved),
            (Fraction(cube, 3) + a * b, taken),
            (Fraction(-a * b), _NO_CUBE),
        ]
    return function, constant, (c1, c2, c3), seconds, thirds


def _composed(rng: Random) -> Draft:
    """A known series with ax + bx^2 put into it: two places give each of the later terms."""
    kind = rng.choice(("e", "geometric", "log"))
    # Whether each slip is above or below the key is settled first, so neither size marks the key.
    up = rng.random() < 0.5, rng.random() < 0.5
    for _ in range(60):
        a = rng.choice((-4, -3, -2, -1, 1, 2, 3, 4))
        b = rng.choice((-4, -3, -2, -1, 1, 2, 3, 4))
        function, constant, (c1, c2, c3), seconds, thirds = _composed_terms(kind, a, b)
        # A slip has the key's denominator, so that the odd fraction out does not mark the key.
        fits = [
            [
                (value, why)
                for value, why in slips
                if value not in (0, right)
                and value.denominator == right.denominator
                and (value > right) == above
            ]
            for slips, right, above in zip((seconds, thirds), (c2, c3), up)
        ]
        if c2 and c3 and all(fits):
            break
    else:
        raise Reject("no slip on the drawn side of the key")
    (d2, why2), (d3, why3) = (rng.choice(slips) for slips in fits)
    rows = []
    for second in (c2, d2):
        for third in (c3, d3):
            right = second == c2 and third == c3
            wrong = [why for bad, why in ((second != c2, why2), (third != c3, why3)) if bad]
            rows.append(
                (
                    math(_cubic(c1, second, third, constant)),
                    "These are the terms." if right else " ".join(wrong),
                    right,
                    POWER,
                )
            )
    return Draft(
        [
            r"Which of these gives the terms through \(x^{3}\) of the Maclaurin series for this "
            "function?",
            math(rf"f(x) = {function}", display=True),
        ],
        four(rows),
        work(
            rf"Put \(u = {_inside(a, b)}\) into the known series, expand \(u^{{2}}\) and "
            r"\(u^{3}\), and collect each power.",
            _cubic(c1, c2, c3, constant),
        ),
    )


# -- reading a question ----------------------------------------------------------------------


def _words(q: Printed) -> str:
    return plain_text([b for b in q.stem if b["type"] == "paragraph"])


def _formula(q: Printed) -> str:
    (tex,) = [b["tex"] for b in q.stem if b["type"] == "math-display"]
    return tex


def _coefficients(tex: str, count: int) -> list:
    """The Maclaurin coefficients of a printed function of x."""
    expr = mathread.read_expr(tex)
    return mpmath.taylor(lambda x: expr(x=x), 0, count, singular=True)


def _fraction(value, limit: int = 10**7) -> Fraction:
    found = Fraction(mpmath.nstr(value, 40)).limit_denominator(limit)
    if abs(mpmath.mpf(found.numerator) / found.denominator - value) > mpmath.mpf("1e-15") * max(
        1, abs(value)
    ):
        raise ValueError(f"not a fraction: {value}")
    return found


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    said = _words(q)
    tex = _formula(q)
    with mpmath.workdps(80):
        if said.startswith("What is the coefficient of"):
            degree = int(re.search(r"\\\(x\^\{(\d+)\}\\\)", said)[1])
            if said.endswith(r"for this function?"):
                return _fraction(_coefficients(tex.removeprefix("f(x) = "), degree)[degree])
            if tex.startswith(r"g(x) = \int_0^x"):
                inner = tex.split("f(x) = ", 1)[1]
                return _fraction(_coefficients(inner, degree)[degree - 1] / degree)
            if tex.startswith("g(x) = f'(x)"):
                inner = tex.split("f(x) = ", 1)[1]
                return _fraction(_coefficients(inner, degree + 1)[degree + 1] * (degree + 1))
            return _fraction(_coefficients(tex.removeprefix("g(x) = "), degree)[degree])
        if said.startswith(r"What is \(f^{("):
            order = int(re.search(r"f\^\{\((\d+)\)\}", said)[1])
            found = _coefficients(tex.removeprefix("f(x) = "), order)[order]
            return _fraction(found * mpmath.factorial(order))
        if said.startswith("Use the first two nonzero terms"):
            found = re.fullmatch(r"\\int_0\^\{(.*?)\} (.*) \\, dx", tex)
            upper = _fraction(mathread.read_expr(found[1])())
            coefficients = _coefficients(found[2], 14)
            terms = [
                (k, _fraction(c, 10**12)) for k, c in enumerate(coefficients) if abs(c) > 1e-20
            ]
            return sum((c * upper ** (k + 1) / (k + 1) for k, c in terms[:2]), Fraction(0))
        if said == "Find this limit.":
            found = re.fullmatch(r"\\lim_\{x \\to 0\} (\\frac.*)", tex)
            quotient = mathread.read_expr(found[1])
            with mpmath.workdps(200):
                return _fraction(quotient(x=mpmath.mpf("1e-30")), 10**4)
    raise ValueError(f"not a question this solver knows: {said!r}")


def _sum_at(body: str, first: int, x, count: int = 60):
    expr = mathread.read_expr(body)
    return mpmath.fsum(
        expr(**{k: v for k, v in (("n", n), ("x", x)) if k in expr.variables})
        for n in range(first, first + count)
    )


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    said = _words(q)
    tex = _formula(q)
    with mpmath.workdps(60):
        x = mpmath.mpf(1) / 100
        if said == "Which of these is the Maclaurin series for this function?":
            expr = mathread.read_expr(tex.removeprefix("f(x) = "))
            want = expr(x=x)
            found = []
            for i, (block,) in q.options:
                first, body = read_named([block])
                if abs(_sum_at(body, first, x) - want) < mpmath.mpf("1e-25"):
                    found.append(i)
            return found
        if said.startswith("Which of these is the series for"):
            first, body = read_series(tex.removeprefix("f(x) = "))
            at = mpmath.mpf(3) / 10

            def function(t):
                return _sum_at(body, first, t, 40)

            if "f'(x)" in said:
                want = mpmath.diff(function, at)
            else:
                want = mpmath.quad(function, [0, at])
            found = []
            for i, (block,) in q.options:
                start, option = read_named([block])
                if abs(_sum_at(option, start, at, 40) - want) < mpmath.mpf("1e-20"):
                    found.append(i)
            return found
        if said.startswith("What is the interval of convergence"):
            first, body = read_series(tex.removeprefix("f(x) = "))
            expr = mathread.read_expr(body)
            derivative = "f'(x)" in said
            out = []
            for i, (block,) in q.options:
                found = re.fullmatch(r"\\left([\[(]) (-?\d+), (-?\d+) \\right([\])])", block["tex"])
                low, high = int(found[2]), int(found[3])
                center, radius = Fraction(low + high, 2), Fraction(high - low, 2)
                good = True
                for end, closed in ((low, found[1] == "["), (high, found[4] == "]")):
                    step = end - int(center)

                    def term(n, end=end, step=step):
                        value = expr(n=n, x=end)
                        return n * value / step if derivative else value * step / (n + 1)

                    good = good and (settle(term, first) != "diverges") == closed
                if good and center.denominator == 1 and radius > 0:
                    out.append(i)
            return out
        if said.startswith("Which of these gives the terms through"):
            want = _coefficients(tex.removeprefix("f(x) = "), 3)
            # Two points, since two different cubics can meet at one.
            points = (mpmath.mpf(1) / 3, mpmath.mpf(1) / 7)
            totals = [mpmath.fsum(c * at**k for k, c in enumerate(want)) for at in points]
            found = []
            for i, (block,) in q.options:
                option = mathread.read_expr(block["tex"])
                if all(
                    abs(option(x=at) - t) < mpmath.mpf("1e-12") for at, t in zip(points, totals)
                ):
                    found.append(i)
            return found
    raise ValueError(f"not a question this solver knows: {said!r}")


TYPED = {
    "easy": (_substituted_coefficient, _substituted_derivative),
    "medium": (_after_calculus, _times_power),
    "hard": (_estimate_integral, _limit_by_series),
}

CHOICE = {
    "easy": (_substituted, _rewritten),
    "medium": (_calculated, _with_factor),
    "hard": (_derived_interval, _composed),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 60, "medium": 90, "hard": 120},
)


# -- the hand-written questions ----------------------------------------------------------------


def _inline_of(content) -> str:
    """The one formula of an option written in words and formula."""
    found = re.fullmatch(r"(?:The series )?\\\((.*)\\\)", plain_text(content))
    return found[1].replace(r"\dfrac", r"\frac")


def _stem_formula(q) -> str:
    (tex,) = [b["tex"] for b in q.stem if b["type"] == "math-display"]
    return tex


def _only(found: list) -> str:
    (one,) = found
    return one


def _s01(q) -> Fraction:
    degree = int(re.search(r"\\\(x\^\{(\d+)\}\\\)", plain_text(q.stem))[1])
    with mpmath.workdps(60):
        return _fraction(_coefficients(_stem_formula(q).removeprefix("f(x) = "), degree)[degree])


def _s02(q) -> Fraction:
    said = plain_text([b for b in q.stem if b["type"] == "paragraph"])
    start = int(re.search(r"\\\(f\(0\) = (-?\d+)\\\)", said)[1])
    above, below = re.search(r"at \\\(x = \\frac\{(\d+)\}\{(\d+)\}\\\)", said).groups()
    x = Fraction(int(above), int(below))
    with mpmath.workdps(60):
        slope = _coefficients(_stem_formula(q).removeprefix("f'(x) = "), 8)
        terms = [Fraction(start)] + [_fraction(c) / (k + 1) for k, c in enumerate(slope)]
    first = [(k, c) for k, c in enumerate(terms) if c][:2]
    return sum((c * x**k for k, c in first), Fraction(0))


def _s03(q) -> Fraction:
    found = re.fullmatch(r"\\lim_\{x \\to 0\} (\\frac.*)", _stem_formula(q))
    with mpmath.workdps(200):
        return _fraction(mathread.read_expr(found[1])(x=mpmath.mpf("1e-30")), 10**4)


def _s04(q) -> str:
    """Each series added up against the function named."""
    name = re.search(r"series for \\\((.*?)\\\)\?", plain_text(q.stem))[1]
    function = mathread.read_expr(name)
    with mpmath.workdps(40):
        x = mpmath.mpf(1) / 4
        found = []
        for identifier, content in q.options.items():
            first, body = read_series(_inline_of(content))
            if abs(_sum_at(body, first, x, 40) - function(x=x)) < mpmath.mpf("1e-20"):
                found.append(identifier)
    return _only(found)


def _s05(q) -> Fraction:
    found = re.fullmatch(r"\\int_0\^\{(\d+)\} (.*) \\, dx", _stem_formula(q))
    upper = Fraction(int(found[1]))
    function = mathread.read_expr(found[2])
    with mpmath.workdps(60):
        # From the right of 0 only: the root of a negative number has no value.
        coefficients = mpmath.taylor(lambda x: function(x=x), 0, 6, direction=1)
        terms = [(k, _fraction(c, 10**6)) for k, c in enumerate(coefficients) if abs(c) > 1e-6]
    return sum((c * upper ** (k + 1) / (k + 1) for k, c in terms[:2]), Fraction(0))


def _s06(q) -> str:
    """The option that starts at f(0) and whose derivative follows f' near 0."""
    said = plain_text(q.stem)
    slope = mathread.read_expr(re.search(r"\\\(f'\(x\) = (.*?)\\\) and", said)[1])
    start = int(re.search(r"\\\(f\(0\) = (-?\d+)\\\)", said)[1])
    with mpmath.workdps(40):
        x = mpmath.mpf(1) / 100
        true = start + mpmath.quad(lambda t: slope(x=t), [0, x])
        found = []
        for identifier, content in q.options.items():
            value = mathread.read_expr(_inline_of(content))(x=x)
            if abs(value - true) < mpmath.mpf("1e-9"):
                found.append(identifier)
    return _only(found)


CHECKS = {
    "s01": when_asked(
        r"What is the coefficient of \\\(x\^\{\d+\}\\\) in the Maclaurin series for this "
        r"function\?",
        _s01,
    ),
    "s02": when_asked(
        r"\\\(f'\(x\)\\\) is given below and \\\(f\(0\) = -?\d+\\\)\. The first two nonzero "
        r"terms of the Maclaurin series for \\\(f\\\) make a polynomial\. What is its value at "
        r"\\\(x = \\frac\{\d+\}\{\d+\}\\\)\?",
        _s02,
    ),
    "s03": when_asked(
        r"Use series to find this limit\.\nGive a fraction or a decimal to three places\.", _s03
    ),
    "s04": when_asked(r"Which of these is the Maclaurin series for \\\(.*\\\)\?", _s04),
    "s05": when_asked(
        r"Use the first two nonzero terms of the Maclaurin series of the function under the "
        r"integral sign to estimate this integral\.",
        _s05,
    ),
    "s06": when_asked(
        r"\\\(f'\(x\) = .*\\\) and \\\(f\(0\) = -?\d+\\\)\. Which of these gives the first three "
        r"nonzero terms of the Maclaurin series for \\\(f\\\)\?",
        _s06,
    ),
}


def _s07(q) -> Fraction:
    degree = int(re.search(r"\\\(x\^\{(\d+)\}\\\)", plain_text(q.stem))[1])
    with mpmath.workdps(60):
        return _fraction(_coefficients(_stem_formula(q).removeprefix("f(x) = "), degree)[degree])


CHECKS["s07"] = when_asked(
    r"The function below has a Maclaurin series\. "
    r"What number multiplies \\\(x\^\{\d+\}\\\) in it\?",
    _s07,
)
