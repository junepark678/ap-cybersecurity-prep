r"""Unit 10 Taylor polynomials: coefficients, and estimates made with them.

``t1`` is typed: one coefficient from derivative values, or one derivative from the polynomial
(easy); an estimate from the polynomial, a coefficient from a formula for the nth derivative, or a
second derivative found from an estimate (medium); the estimate for the solution of a differential
equation, or a coefficient for a product made from f (hard). ``t2`` is a choice: the polynomial
from derivative values, or the estimate left unevaluated (easy); the polynomial of a named
function, or from a formula for the nth derivative (medium); the third-degree polynomial for a
differential equation's solution, or the polynomial for a composition with f (hard). No question
asks how good an estimate is, which the error-bound strands do, and none asks a known Maclaurin
series.

``draw`` builds each polynomial from derivative values it chose or worked out by the rules. The
solvers go other ways: they differentiate every printed polynomial, named function and composition
numerically, take the nth derivative's formula at its word, and solve a differential equation by
matching power-series coefficients, not by differentiating it again.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from math import factorial
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import (
    bracket,
    decimal,
    drawn,
    frac,
    nonzero,
    terminates,
    tidy,
    typed,
    work,
)
from apcy.trainer.templates.bc._u10 import asked, finish, when_asked

SKILL = "bc-u10-taylor-polynomial"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

FACTORIAL = "no-factorial"
CENTER = "wrong-center"
CHAIN = "chain-lost"
BACK = "coefficient-as-derivative"

NAMES = {2: "second-degree", 3: "third-degree"}
NEVER = "The function \\(f\\) has derivatives of all orders"


def _mark(order: int) -> str:
    return "f" + "'" * order


def _values(a: int, values: list) -> str:
    """f(a) = 3, f'(a) = -4 and so on, as a sentence's list."""
    said = [rf"\({_mark(k)}({a}) = {mathwrite.number(v)}\)" for k, v in enumerate(values)]
    return ", ".join(said[:-1]) + " and " + said[-1]


def _given(a: int, values: list) -> str:
    return f"{NEVER}, with {_values(a, values)}."


def _step(a: int, power: int) -> str:
    """(x - a)^power."""
    if not power:
        return ""
    base = bracket(mathwrite.shift("x", a)) if a else "x"
    return mathwrite.power(base, power)


def _polynomial(a: int, coefficients: list) -> str:
    """The polynomial in powers of x - a, from the constant up."""
    return tidy(
        mathwrite.signed_sum((c, _step(a, k)) for k, c in enumerate(coefficients) if c or not k)
    )


def _coefficients(values: list) -> list[Fraction]:
    return [Fraction(v, factorial(k)) for k, v in enumerate(values)]


def _at_step(coefficients: list, h: Fraction) -> str:
    """The polynomial with the step put in, as working."""
    step = bracket(decimal(h))
    return mathwrite.signed_sum(
        (c, mathwrite.power(step, k) if k else "") for k, c in enumerate(coefficients)
    )


def _about(a: int) -> str:
    return rf"about \(x = {a}\)"


# -- t1 easy ----------------------------------------------------------------


def _one_coefficient(rng: Random) -> Draft:
    a = rng.randint(-5, 5)
    values = [nonzero(rng, -12, 12) for _ in range(4)]
    k = rng.choice((2, 3, 3))
    values[k] = nonzero(rng, -30, 30)
    key = Fraction(values[k], factorial(k))
    mistakes = [
        (
            values[k],
            rf"That is the derivative itself. The coefficient divides it by \({k}!\).",
            FACTORIAL,
        ),
        (
            Fraction(values[k], factorial(k - 1)),
            rf"The derivative was divided by \({k - 1}!\). Order {k} takes \({k}!\).",
            FACTORIAL,
        ),
        (
            Fraction(values[k], factorial(k + 1)),
            rf"The derivative was divided by \({k + 1}!\). Order {k} takes \({k}!\).",
            FACTORIAL,
        ),
        (
            Fraction(values[k - 1], factorial(k - 1)),
            f"That is the coefficient one power lower, from the derivative of order {k - 1}.",
        ),
    ]
    if k == 3:
        mistakes.insert(1, (Fraction(values[k], 3), r"\(3!\) is 6, not 3.", FACTORIAL))
    power = _step(a, k)
    stem = [
        _given(a, values),
        rf"What is the coefficient of \({power}\) in the third-degree Taylor polynomial for "
        rf"\(f\) {_about(a)}?",
    ]
    return typed(
        stem,
        key,
        mistakes,
        work(
            rf"The coefficient of \({power}\) is the derivative of order {k} at {a} over \({k}!\).",
            rf"{frac(f'{_mark(k)}({a})', f'{k}!')} = {frac(str(values[k]), str(factorial(k)))}"
            rf" = {mathwrite.number(key)}",
        ),
    )


def _one_derivative(rng: Random) -> Draft:
    a = rng.randint(-5, 5)
    degree = 3
    coefficients = [Fraction(nonzero(rng, -12, 12), rng.choice((1, 1, 2, 3))) for _ in range(4)]
    k = rng.choice((2, 3, 3))
    c = coefficients[k]
    key = c * factorial(k)
    mistakes = [
        (c, rf"That is the coefficient. The derivative is \({k}!\) times it.", BACK),
        (
            c / factorial(k),
            rf"The coefficient was divided by \({k}!\) instead of multiplied.",
            BACK,
        ),
        (
            coefficients[k - 1] * factorial(k - 1),
            f"That is the derivative of order {k - 1}, from the power one lower.",
        ),
    ]
    if k == 3:
        mistakes.insert(1, (c * 3, r"\(3!\) is 6, not 3.", BACK))
    return typed(
        [
            rf"The third-degree Taylor polynomial for \(f\) {_about(a)} is given below.",
            math(f"P(x) = {_polynomial(a, coefficients[: degree + 1])}", display=True),
            rf"What is \({_mark(k)}({a})\)?",
        ],
        key,
        mistakes,
        work(
            rf"The coefficient of \({_step(a, k)}\) is the derivative of order {k} over \({k}!\).",
            rf"{_mark(k)}({a}) = {k}! \cdot {bracket(mathwrite.number(c))} = "
            + mathwrite.number(key),
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _estimate(rng: Random) -> Draft:
    a = rng.randint(-4, 6)
    degree = rng.choice((2, 2, 3))
    h = Fraction(rng.choice((1, -1, 2, -2, 5, -5)), 10)
    values = [nonzero(rng, -6, 9), nonzero(rng, -8, 8), 2 * nonzero(rng, -7, 7)]
    if degree == 3:
        values.append(6 * nonzero(rng, -5, 5))
        if abs(h) == Fraction(1, 2):
            values[-1] = 48 * nonzero(rng, -1, 1)
    coefficients = _coefficients(values)

    def total(cs: list, step: Fraction) -> Fraction:
        return sum(c * step**k for k, c in enumerate(cs))

    key = total(coefficients, h)
    at = decimal(a + h)
    raw = total([Fraction(v) for v in values], h)
    linear = total(coefficients[:2], h)
    mistakes = [
        (
            raw,
            "The derivatives were used as coefficients. Divide each by its factorial.",
            FACTORIAL,
        ),
        (
            total(coefficients, -h),
            rf"The step is \({at} - {bracket(str(a)) if a < 0 else a}\), with that sign.",
            CENTER,
        ),
        (linear, f"This stops at the linear term. The degree asked for is {degree}."),
    ]
    if degree == 3:
        mistakes.append(
            (total(coefficients[:3], h), "The cubic term is missing from the polynomial.")
        )
    # A key cut or rounded to two places must not be read as a slip.
    if any(
        (v * 100).denominator == 1 != (key * 100).denominator and abs(v - key) < Fraction(1, 100)
        for v, *_ in mistakes
    ):
        raise Reject("a slip that is the key rounded")
    shown = [
        rf"f({at}) \approx {_at_step(coefficients, h)}",
        rf"f({at}) \approx {decimal(key)}",
    ]
    return typed(
        [
            _given(a, values),
            rf"What is the estimate of \(f({at})\) from the {NAMES[degree]} Taylor polynomial "
            rf"for \(f\) {_about(a)}?",
        ],
        key,
        mistakes,
        work(
            "Build the polynomial, each derivative over its factorial, then put in the step "
            f"{decimal(h)} from the center.",
            *shown,
        ),
    )


FORMULAS = {
    # name: the nth derivative at a, and the nth coefficient, each from n and b
    "rising": (
        r"\frac{(-1)^{n} (n + 1)!}{B^{n}}",
        lambda n, b: Fraction((-1) ** n * factorial(n + 1), b**n),
    ),
    "shifted": (
        r"\frac{(-1)^{n} n!}{B^{n} (n + 2)}",
        lambda n, b: Fraction((-1) ** n * factorial(n), b**n * (n + 2)),
    ),
    "times-n": (
        r"\frac{n \cdot n!}{B^{n}}",
        lambda n, b: Fraction(n * factorial(n), b**n),
    ),
    "squared": (
        r"\frac{(-1)^{n+1} n!}{B^{n} n^{2}}",
        lambda n, b: Fraction((-1) ** (n + 1) * factorial(n), b**n * n * n),
    ),
}


def _formula_stem(a: int, name: str, b: int, constant: int) -> list:
    tex = FORMULAS[name][0].replace("B", str(b))
    return [
        rf"{NEVER}, with \(f({a}) = {constant}\) and, for \(n \geq 1\),",
        math(f"f^{{(n)}}({a}) = {tidy(tex)}", display=True),
    ]


def _from_formula(rng: Random) -> Draft:
    a, b = rng.randint(-4, 6), rng.randint(2, 5)
    name = rng.choice(tuple(FORMULAS))
    n = rng.choice((2, 3))
    derivative = FORMULAS[name][1](n, b)
    key = derivative / factorial(n)
    if terminates(key) and (key * 1000).denominator != 1:
        raise Reject("more than three decimals to type")
    mistakes = [
        (
            derivative,
            rf"That is the derivative itself. The coefficient divides it by \({n}!\).",
            FACTORIAL,
        ),
        (derivative / n, rf"The derivative was divided by {n}, not by \({n}!\).", FACTORIAL),
        (
            derivative / factorial(n - 1),
            rf"The derivative was divided by \({n - 1}!\), not by \({n}!\).",
            FACTORIAL,
        ),
        (
            FORMULAS[name][1](n - 1, b) / factorial(n - 1),
            f"That is the coefficient of the power one lower: n is {n} here.",
        ),
    ]
    if "(-1)" in FORMULAS[name][0]:
        mistakes.append((-key, "The sign that the power of -1 gives is wrong."))
    power = _step(a, n)
    return typed(
        [
            *_formula_stem(a, name, b, nonzero(rng, -9, 9)),
            rf"What is the coefficient of \({power}\) in the third-degree Taylor polynomial for "
            rf"\(f\) {_about(a)}?",
        ],
        key,
        mistakes,
        work(
            rf"Put \(n = {n}\) into the formula, then divide by \({n}!\).",
            rf"f^{{({n})}}({a}) = {mathwrite.number(derivative)}",
            rf"{frac(f'f^{{({n})}}({a})', f'{n}!')} = {mathwrite.number(key)}",
        ),
        identity=f"{a} {name} {b} {n}",
    )


# -- t1 hard ----------------------------------------------------------------

# name: the right side, y'' from the values, y'' with the chain rule's factor left out
ODES = {
    "sum": (
        lambda p, q: mathwrite.signed_sum([(p, "x"), (q, "y")]),
        lambda p, q, x, y: p * x + q * y,
        lambda p, q, x, y, d: p + q * d,
        lambda p, q, x, y: p + q,
    ),
    "square": (
        lambda p, q: mathwrite.signed_sum([(1, "y^{2}"), (p, "x")]),
        lambda p, q, x, y: y * y + p * x,
        lambda p, q, x, y, d: 2 * y * d + p,
        lambda p, q, x, y: 2 * y + p,
    ),
    "product": (
        lambda p, q: mathwrite.signed_sum([(1, "xy"), (p, "")]),
        lambda p, q, x, y: x * y + p,
        lambda p, q, x, y, d: y + x * d,
        lambda p, q, x, y: y + x,
    ),
    "squares": (
        lambda p, q: mathwrite.signed_sum([(p, "x^{2}"), (q, "y")]),
        lambda p, q, x, y: p * x * x + q * y,
        lambda p, q, x, y, d: 2 * p * x + q * d,
        lambda p, q, x, y: 2 * p * x + q,
    ),
}


def _ode_stem(a: int, y0: int, rhs: str) -> list:
    return [
        rf"The function \(y = f(x)\) solves the differential equation below, with "
        rf"\(f({a}) = {y0}\).",
        math(rf"\frac{{dy}}{{dx}} = {rhs}", display=True),
    ]


def _ode_estimate(rng: Random) -> Draft:
    name = rng.choice(tuple(ODES))
    rhs, first, second, lost = ODES[name]
    a = rng.choice((0, 0, 1, -1, 2))
    y0, p, q = nonzero(rng, -3, 4), nonzero(rng, -4, 4), nonzero(rng, -3, 3)
    h = Fraction(rng.choice((1, 2)), 10)
    d1 = first(p, q, a, y0)
    d2 = second(p, q, a, y0, d1)
    if not d1 or not d2:
        raise Reject("a term vanishes")
    linear = y0 + d1 * h
    key = linear + Fraction(d2, 2) * h**2
    mistakes = [
        (
            linear + d2 * h**2,
            r"The second derivative was not divided by \(2!\).",
            FACTORIAL,
        ),
        (
            linear + Fraction(lost(p, q, a, y0), 2) * h**2,
            r"Differentiating the right side, each y gives a factor \(\frac{dy}{dx}\).",
            CHAIN,
        ),
        (linear, "This is the linear estimate. The second-degree term is missing."),
        (
            y0 + d1 * h + d1 * h**2 / 2,
            "The first derivative was used again where the second belongs.",
        ),
    ]
    at = decimal(a + h)
    return typed(
        [
            *_ode_stem(a, y0, tidy(rhs(p, q))),
            rf"What is the estimate of \(f({at})\) from the second-degree Taylor polynomial "
            rf"for \(f\) {_about(a)}?",
        ],
        key,
        mistakes,
        work(
            rf"At \(x = {a}\) the equation gives the first derivative. Differentiate it once "
            "more for the second, then build the polynomial.",
            rf"f'({a}) = {d1}",
            rf"f''({a}) = {d2}",
            rf"f({at}) \approx {_at_step([y0, d1, Fraction(d2, 2)], h)} = {decimal(key)}",
        ),
    )


def _second_from_estimate(rng: Random) -> Draft:
    a = rng.randint(-4, 6)
    h = Fraction(rng.choice((1, 2, -1, -2, 5)), 10)
    y0, d1, d2 = nonzero(rng, -8, 9), nonzero(rng, -7, 7), nonzero(rng, -12, 12)
    estimate = y0 + d1 * h + Fraction(d2, 2) * h**2
    rest = estimate - y0 - d1 * h
    key = Fraction(d2)
    mistakes = [
        (rest / h**2, r"The \(2!\) under the second derivative was left out.", FACTORIAL),
        (
            rest / (2 * h**2),
            r"The \(2!\) was divided out. It has to be multiplied back.",
            BACK,
        ),
        (
            -d2,
            "The difference was taken the wrong way round: take the first two terms from the "
            "estimate.",
        ),
        (2 * rest / h, r"The step is squared in the second-degree term."),
        (2 * (estimate - y0) / h**2, "The linear term was not taken off first."),
    ]
    at = decimal(a + h)
    return typed(
        [
            rf"{NEVER}, with \(f({a}) = {y0}\) and \(f'({a}) = {d1}\). Its second-degree Taylor "
            rf"polynomial {_about(a)} gives the estimate \(f({at}) \approx {decimal(estimate)}\).",
            rf"What is \(f''({a})\)?",
        ],
        key,
        mistakes,
        work(
            "Write the polynomial at the point, with the second derivative unknown, and solve.",
            rf"{decimal(estimate)} = {_at_step([y0, d1], h)} + "
            rf"\frac{{f''({a})}}{{2}}\left({decimal(h)}\right)^{{2}}",
            rf"f''({a}) = {d2}",
        ),
        identity=f"{a} {y0} {d1} {d2} {h}",
    )


def _product_coefficient(rng: Random) -> Draft:
    """The x^2 coefficient of a product made from f, which needs the product rule twice."""
    f0, f1, f2 = nonzero(rng, -6, 6), nonzero(rng, -6, 6), nonzero(rng, -12, 12)
    exponential = rng.random() < 0.6
    if exponential:
        k = rng.choice((-3, -2, -1, 2, 3))
        rule = rf"g(x) = e^{{{mathwrite.term(k, 'x')}}} f(x)"
        second = f2 + 2 * k * f1 + k * k * f0
        mistakes = [
            (
                second,
                r"That is \(g''(0)\). The coefficient divides it by \(2!\).",
                FACTORIAL,
            ),
            (
                Fraction(f2 + k * k * f0, 2),
                r"The product rule gives a middle term: twice the two first derivatives.",
                CHAIN,
            ),
            (
                Fraction(f2 + k * f1 + k * k * f0, 2),
                "The middle term of the second derivative of a product counts twice.",
                CHAIN,
            ),
            (Fraction(f2, 2), r"The factor \(e^{kx}\) changes the derivatives."),
        ]
        working = (
            rf"g''(0) = f''(0) + 2 \cdot {bracket(str(k))} f'(0) + {bracket(str(k))}^{{2}} f(0)"
            rf" = {second}"
        )
    else:
        rule = r"g(x) = \left(f(x)\right)^{2}"
        second = 2 * (f1 * f1 + f0 * f2)
        mistakes = [
            (
                second,
                r"That is \(g''(0)\). The coefficient divides it by \(2!\).",
                FACTORIAL,
            ),
            (f0 * f2, r"The term with \(f'(0)^{2}\) is missing from \(g''\).", CHAIN),
            (
                Fraction(f2 * f2, 4),
                r"The coefficient of \(g\) is not the square of that of \(f\).",
            ),
            (Fraction(f2, 2), r"That is the coefficient for \(f\) itself.", CHAIN),
        ]
        working = rf"g''(0) = 2 f'(0)^{{2}} + 2 f(0) f''(0) = {second}"
    key = Fraction(second, 2)
    if not key:
        raise Reject("the coefficient vanishes")
    return typed(
        [
            _given(0, [f0, f1, f2]),
            math(rule, display=True),
            r"What is the coefficient of \(x^{2}\) in the second-degree Taylor polynomial for "
            r"\(g\) about \(x = 0\)?",
        ],
        key,
        mistakes,
        work(
            r"Differentiate \(g\) twice, put in 0 and divide by \(2!\).",
            working,
            rf"{frac("g''(0)", '2!')} = {mathwrite.number(key)}",
        ),
        identity=f"{rule} {f0} {f1} {f2}",
    )


# -- t2: polynomials from values -----------------------------------------------


def _options(rng: Random, key: str, mistakes: list, why: str) -> Choices:
    return distract.choices(key, mistakes, why=why, show=math, rng=rng)


def _from_values(rng: Random) -> Draft:
    a = nonzero(rng, -5, 5)
    degree = 2  # a third derivative over 3! is for the harder levels
    # The factorial slip is none at all or one too many, and the numbers are drawn so that the
    # key of one is the slip of the other: the pair of coefficient lists is the same either way,
    # so neither the larger nor the smaller of two lists marks the key.
    twice = rng.random() < 0.5
    values = [nonzero(rng, -9, 9), nonzero(rng, -9, 9), 2 * nonzero(rng, -6, 6)]
    if twice:
        values = [v * factorial(k) for k, v in enumerate(values)]
    right = _coefficients(values)
    off = (
        (
            [c / factorial(k) for k, c in enumerate(right)],
            r"The derivative of order k is divided by \(k!\) once, not twice.",
        )
        if twice
        else ([Fraction(v) for v in values], "The derivatives were not divided by factorials.")
    )
    # The wrong center is the mirror image or, less often, 0: a polynomial in powers of x. It is
    # one of the two in all of a question, so that the four options are two centers by two lists.
    center, wrong_center = a, 0 if rng.random() < 0.3 else -a
    powers = (
        rf"Each power is of \(x\) minus the center, \({mathwrite.shift('x', a)}\)."
        if wrong_center
        else rf"This is centered at 0. The powers are of \({mathwrite.shift('x', a)}\)."
    )
    mistakes = [
        (_polynomial(center, off[0]), off[1], *(() if twice else (FACTORIAL,))),
        (_polynomial(wrong_center, right), powers, CENTER),
        (
            _polynomial(wrong_center, off[0]),
            rf"{off[1]} The powers are also of \({mathwrite.shift('x', a)}\).",
            CENTER,
        ),
    ]
    answer = _options(
        rng,
        _polynomial(a, right),
        mistakes,
        "Each derivative is over its factorial, in powers of x minus the center.",
    )
    return Draft(
        stem=[
            paragraph(_given(a, values)),
            paragraph(
                rf"Which of these is the {NAMES[degree]} Taylor polynomial for \(f\) {_about(a)}?"
            ),
        ],
        answer=answer,
        explanation=work(
            rf"The coefficient of \({_step(a, 1)}\) to the power k is the derivative of order k "
            r"over \(k!\).",
            f"P(x) = {_polynomial(a, right)}",
        ),
    )


def _estimate_expression(rng: Random) -> Draft:
    a = nonzero(rng, -5, 5)
    h = Fraction(rng.choice((1, 2, 3, -1, -2, -3)), 10)
    c0, c1 = nonzero(rng, -9, 9), nonzero(rng, -8, 8)
    # The factorial slip is none at all or one too many, and the numbers are drawn so that the
    # coefficient of one is the slip of the other: the two coefficients offered are the same pair
    # of sizes either way.
    half = nonzero(rng, -6, 6)
    twice = rng.random() < 0.5
    c2 = 2 * half if twice else half
    other = half if twice else 2 * half
    values = [c0, c1, 2 * c2]
    at = decimal(a + h)

    def said(coefficient: int, step: Fraction) -> str:
        return tidy(_at_step([c0, c1, coefficient], step))

    factorials = (
        r"The second derivative is divided by \(2!\) once, not twice."
        if twice
        else r"The second derivative was not divided by \(2!\)."
    )
    sign = rf"The step is from the center to the point: {at} minus {a}, with its sign."
    trap = () if twice else (FACTORIAL,)
    options = [
        Option(
            math(said(c2, h)), "Value, first derivative and half the second, at the step.", True
        ),
        Option(math(said(other, h)), factorials, False, *trap),
        Option(math(said(c2, -h)), sign, False, CENTER),
        Option(math(said(other, -h)), f"{sign} {factorials}", False, CENTER),
    ]
    if len({plain_text([option.content]) for option in options}) != 4:
        raise Reject("two options alike")
    return Draft(
        stem=[
            paragraph(_given(a, values)),
            paragraph(
                rf"Which of these is the estimate of \(f({at})\) from the second-degree Taylor "
                rf"polynomial for \(f\) {_about(a)}?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            f"Build the polynomial, then put in the step {decimal(h)} from the center.",
            rf"f({at}) \approx {said(c2, h)}",
        ),
        identity=f"{a} {h} {values}",
    )


# -- t2 medium --------------------------------------------------------------


def _named(rng: Random) -> tuple:
    """A function, a center, and its value and first two derivatives there, as (TeX constant,
    fractions)."""
    kind = rng.choice(("root", "root", "over", "over", "log", "power"))
    if kind == "root":
        r = rng.randint(1, 8)
        k = rng.randint(-6, 6)
        a = r * r - k
        tex = rf"\sqrt{{{mathwrite.shift('x', -k)}}}"
        return tex, a, str(r), Fraction(1, 2 * r), Fraction(-1, 4 * r**3)
    if kind == "over":
        r = nonzero(rng, -4, 4)
        k = rng.randint(-5, 5)
        a = r - k
        tex = frac("1", mathwrite.shift("x", -k))
        return tex, a, mathwrite.number(Fraction(1, r)), Fraction(-1, r * r), Fraction(2, r**3)
    if kind == "log":
        a = rng.randint(2, 9)
        tex = r"\ln x"
        return tex, a, rf"\ln {a}", Fraction(1, a), Fraction(-1, a * a)
    r = rng.randint(1, 5)
    a = r * r
    return r"x\sqrt{x}", a, str(r**3), Fraction(3 * r, 2), Fraction(3, 4 * r)


def _series_about(a: int, constant: str, terms: list) -> str:
    """constant + c1 (x - a) + c2 (x - a)^2, where the constant may be a logarithm."""
    text = constant
    for k, c in enumerate(terms, 1):
        part = mathwrite.term(c, _step(a, k))
        text += f" - {part[1:]}" if part.startswith("-") else f" + {part}"
    return tidy(text)


def _function_polynomial(rng: Random) -> Draft:
    tex, a, value, d1, d2 = _named(rng)
    if a == 0:
        raise Reject("a Maclaurin polynomial")
    half = d2 / 2
    # A slip on the factorial: none, or one too many. Both change the coefficient by the same
    # factor, 2, so neither the larger nor the smaller of two sizes marks the key.
    twice = rng.random() < 0.5
    other, why = (
        (d2 / 4, r"The second derivative is divided by \(2!\) once, not twice.")
        if twice
        else (d2, r"The second derivative was not divided by \(2!\).")
    )
    trap = () if twice else (FACTORIAL,)
    sign = "The sign of the second derivative is wrong."
    mistakes = [
        (_series_about(a, value, [d1, other]), why, *trap),
        (_series_about(a, value, [d1, -half]), sign),
        (_series_about(a, value, [d1, -other]), f"{sign} {why}", *trap),
    ]
    key = _series_about(a, value, [d1, half])
    return Draft(
        stem=[
            math(f"f(x) = {tidy(tex)}", display=True),
            paragraph(
                rf"Which of these is the second-degree Taylor polynomial for \(f\) {_about(a)}?"
            ),
        ],
        answer=_options(
            rng, key, mistakes, "The value, the first derivative, and half the second derivative."
        ),
        explanation=work(
            rf"Find \(f\), \(f'\) and \(f''\) at {a}, then divide the last by \(2!\).",
            rf"f({a}) = {value}",
            rf"f'({a}) = {mathwrite.number(d1)}",
            rf"f''({a}) = {mathwrite.number(d2)}",
        ),
        identity=f"{tex} {a}",
    )


# -- t2 hard ----------------------------------------------------------------


def _ode_polynomial(rng: Random) -> Draft:
    # The options are two sets of derivatives by two centers, the right one and its mirror image.
    name = rng.choice(("sum", "square"))
    a, y0 = nonzero(rng, -3, 3), nonzero(rng, -3, 3)
    p, q = nonzero(rng, -4, 4), nonzero(rng, -3, 3)
    rhs = ODES[name][0](p, q)

    def later(d2: int) -> tuple[int, int]:
        """The second derivative and the third that follows from it."""
        return (d2, q * d2) if name == "sum" else (d2, 2 * d1 * d1 + 2 * y0 * d2)

    # The second derivative is q y' + p or 2 y y' + p: the slip either has the x term's derivative
    # with the wrong sign, or puts y where y' belongs.
    if name == "sum":
        d1 = p * a + q * y0
        factor, first = q, y0
    else:
        d1 = y0 * y0 + p * a
        factor, first = 2 * y0, 1
    right = later(factor * d1 + p)
    if rng.random() < 0.5:
        wrong = later(factor * d1 - p)
        missed = rf"The derivative of the x term in the right side is {p}, with that sign."
        trap = None
    else:
        wrong = later(factor * first + p)
        missed = r"Differentiating the right side, each y gives a factor \(\frac{dy}{dx}\)."
        trap = CHAIN
    if not d1 or wrong == right or 0 in (*right, *wrong):
        raise Reject("a term vanishes")
    centre = rf"Each power is of \(x\) minus the center, \({mathwrite.shift('x', a)}\)."

    def said(center: int, later_ones: tuple) -> str:
        return _polynomial(center, _coefficients([y0, d1, *later_ones]))

    options = [
        Option(math(said(a, right)), "Each derivative over its factorial, at the center.", True),
        Option(math(said(a, wrong)), missed, False, trap),
        Option(math(said(-a, right)), centre, False, CENTER),
        Option(math(said(-a, wrong)), f"{missed} {centre}", False, CENTER),
    ]
    if len({plain_text([option.content]) for option in options}) != 4:
        raise Reject("two options alike")
    d2, d3 = right
    return Draft(
        stem=[
            *[
                paragraph(part) if isinstance(part, str) else part
                for part in _ode_stem(a, y0, tidy(rhs))
            ],
            paragraph(
                rf"Which of these is the third-degree Taylor polynomial for \(f\) {_about(a)}?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "Put the point into the equation, then differentiate the equation twice more.",
            rf"f'({a}) = {d1}",
            rf"f''({a}) = {d2}",
            rf"f'''({a}) = {d3}",
            f"P(x) = {said(a, right)}",
        ),
        identity=f"{rhs} {a} {y0}",
    )


def _formula_polynomial(rng: Random) -> Draft:
    a, b = nonzero(rng, -4, 6), rng.randint(2, 4)
    name = rng.choice(tuple(FORMULAS))
    constant = nonzero(rng, -9, 9)
    derivatives = [Fraction(constant), *(FORMULAS[name][1](n, b) for n in (1, 2, 3))]
    right = _coefficients(derivatives)

    # A slip changes the list of coefficients or the center. The options are the key, two slips
    # and both at once, so no option stands closer to the others than the key.
    slips = {
        "center": (
            lambda center, coefficients: (-center, coefficients),
            rf"Each power is of \(x\) minus the center, \({mathwrite.shift('x', a)}\).",
            CENTER,
        ),
        "factorial": (
            lambda center, coefficients: (
                center,
                [c * factorial(n) for n, c in enumerate(coefficients)],
            ),
            r"The nth coefficient is the nth derivative divided by \(n!\).",
            FACTORIAL,
        ),
        "signs": (
            lambda center, coefficients: (
                center,
                [coefficients[0], *(-c for c in coefficients[1:])],
            ),
            "Every sign after the constant is the wrong way round.",
            None,
        ),
    }
    if rng.random() < 0.5:  # as often too many factorials in the denominator as too few
        slips["factorial"] = (
            lambda center, coefficients: (
                center,
                [c / factorial(n) for n, c in enumerate(coefficients)],
            ),
            r"The formula is divided by \(n!\) once, not twice.",
            None,
        )
    if name == "times-n":  # no (-1)^n here, so turned signs are no slip anyone makes
        del slips["signs"]
    first, second = rng.sample(tuple(slips), 2)
    options = []
    for chosen_slips in ((), (first,), (second,), (first, second)):
        center, coefficients = a, right
        for slip in chosen_slips:
            center, coefficients = slips[slip][0](center, coefficients)
        said = " ".join(slips[slip][1] for slip in chosen_slips)
        trap = slips[chosen_slips[0]][2] if chosen_slips else None
        options.append(
            Option(
                math(_polynomial(center, coefficients)),
                said or "Its coefficients are the derivatives over their factorials.",
                not chosen_slips,
                trap,
            )
        )
    if len({plain_text([option.content]) for option in options}) != 4:
        raise Reject("two options alike")
    key = _polynomial(a, right)
    stem = _formula_stem(a, name, b, constant)
    return Draft(
        stem=[
            paragraph(stem[0]),
            stem[1],
            paragraph(
                rf"Which of these is the third-degree Taylor polynomial for \(f\) {_about(a)}?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            r"Put n = 1, 2 and 3 into the formula and divide each by \(n!\).",
            f"P(x) = {key}",
        ),
        identity=f"{a} {name} {b} {constant}",
    )


# name: how g is made from f, f(a), and g's value and first two derivatives from f', f''
# name: how g is made from f, f(a), then from f' = d and g'' = 2c: g(a), g'(a), f'' and the g'' that
# comes out where the square of f' is left out
COMPOSED = {
    "exp": (r"g(x) = e^{f(x)}", 0, lambda d, c: (1, d, 2 * c - d * d, 2 * c - d * d)),
    "ln": (r"g(x) = \ln\left(f(x)\right)", 1, lambda d, c: (0, d, 2 * c + d * d, 2 * c + d * d)),
    "over": (
        r"g(x) = \dfrac{1}{f(x)}",
        1,
        lambda d, c: (1, -d, 2 * d * d - 2 * c, 2 * c - 2 * d * d),
    ),
}


def _composed_polynomial(rng: Random) -> Draft:
    # The square of f' adds to g'' for two of these and takes from it for the logarithm, which is
    # drawn as often as the two together.
    name = rng.choice(("exp", "over", "ln", "ln"))
    rule, f0, parts = COMPOSED[name]
    a = rng.randint(-5, 5)
    d1 = 2 * nonzero(rng, -3, 3)
    # The factorial slip is none at all or one too many, and the coefficient is drawn so that the
    # key of one is the slip of the other: the pair offered is h and 2h either way.
    h = nonzero(rng, -9, 9)
    twice = rng.random() < 0.5
    key = 2 * h if twice else h
    g0, g1, d2, lost = parts(d1, key)
    g2 = 2 * key
    if not d2 or not lost:
        raise Reject("a term vanishes")

    def slipped(second: int) -> Fraction:
        return Fraction(second, 4) if twice else Fraction(second)

    factorials = (
        r"The second derivative is divided by \(2!\) once, not twice."
        if twice
        else r"The second derivative was not divided by \(2!\)."
    )
    chain = r"The second derivative of \(g\) also has a term with the square of \(f'\)."
    trap = () if twice else (FACTORIAL,)
    rows = [
        (Fraction(key), "Value, first derivative and half the second derivative of g.", None),
        (slipped(g2), factorials, trap),
        (Fraction(lost, 2), chain, (CHAIN,)),
        (slipped(lost), f"{chain} {factorials}", (CHAIN,)),
    ]
    if len({c for c, _, _ in rows}) != 4:
        raise Reject("two options alike")
    options = [
        Option(math(_polynomial(a, [g0, g1, c])), why, place == 0, *(tags or ()))
        for place, (c, why, tags) in enumerate(rows)
    ]
    return Draft(
        stem=[
            paragraph(_given(a, [f0, d1, d2])),
            math(rule, display=True),
            paragraph(
                rf"Which of these is the second-degree Taylor polynomial for \(g\) {_about(a)}?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            rf"Differentiate \(g\) twice by the chain rule and put in \(x = {a}\).",
            rf"g({a}) = {g0}, \quad g'({a}) = {g1}, \quad g''({a}) = {g2}",
            f"P(x) = {_polynomial(a, [g0, g1, Fraction(key)])}",
        ),
        identity=f"{name} {a} {d1} {d2}",
    )


# -- solvers ------------------------------------------------------------------


def _displayed(q: Printed) -> list[str]:
    return [block["tex"] for block in q.stem if block["type"] == "math-display"]


def _polynomial_of(tex: str):
    """A printed polynomial as a function of x."""
    expr = mathread.read_expr(tex)
    return lambda x: expr(x=x)


def _derivatives(function, a: int, top: int) -> list:
    return [
        mathread.derivative(function, a, k) if k else function(mpmath.mpf(a))
        for k in range(top + 1)
    ]


def _listed(text: str) -> tuple[int, list[Fraction]]:
    """The center and the values f(a), f'(a), ... a sentence states."""
    found = re.findall(r"\\\(f('*)\((-?\d+)\) = ([^=]*?)\\\)", text)
    if [len(marks) for marks, *_ in found] != list(range(len(found))):
        raise ValueError("the derivatives are not listed from the value up")
    (a,) = {int(point) for _, point, _ in found}
    return a, [mathread.read_expr(value).exact() for *_, value in found]


def _taylor(values: list, step: Fraction) -> Fraction:
    return sum(v / factorial(k) * step**k for k, v in enumerate(values))


def _number(text: str) -> Fraction:
    return mathread.read_expr(text).exact()


def _nth_formula(tex: str):
    found = re.fullmatch(r"f\^\{\(n\)\}\((-?\d+)\) = (.*)", tex)
    if found is None:
        raise ValueError("not a formula for the nth derivative")
    expr = mathread.read_expr(found[2])
    return int(found[1]), lambda n: expr.exact(n=n)


def _series_solution(rhs: str, a: int, y0: Fraction, order: int) -> list:
    """The coefficients of y in powers of x - a, matched one power at a time: the coefficient of
    (x - a)^k in the right side, taken with the terms of y found so far, is (k + 1) times the next.
    """
    expr = mathread.read_expr(rhs)

    def right(x, y):
        return expr(
            **{name: value for name, value in (("x", x), ("y", y)) if name in expr.variables}
        )

    found = [mpmath.mpf(y0.numerator) / y0.denominator]
    for k in range(order):

        def composed(x, terms=tuple(found)):
            return right(x, sum(c * (x - a) ** i for i, c in enumerate(terms)))

        value = (
            composed(mpmath.mpf(a)) if not k else mathread.derivative(composed, a, k) / factorial(k)
        )
        found.append(value / (k + 1))
    return found


def _rational(value) -> Fraction:
    found = Fraction(mpmath.nstr(value, 30)).limit_denominator(10**6)
    if not mathread.close(value, mpmath.mpf(found.numerator) / found.denominator):
        raise ValueError(f"not a simple number: {value}")
    return found


def _one_center(q: Printed, a: int) -> None:
    """Every place the stem names a point of f, or the center, must name the same one."""
    text = plain_text(q.stem)
    named = re.findall(r"f'*\((-?\d+)\) =|about \\\(x = (-?\d+)\\\)", text)
    if any(int(first or second) != a for first, second in named):
        raise ValueError("the stem names two centers")


def _quadratic(a: int, values: list) -> Callable:
    """The quadratic with these value and derivatives at a, as a function."""
    c0, c1, c2 = (mpmath.mpf(v.numerator) / v.denominator for v in values)
    return lambda x: c0 + c1 * (x - a) + c2 / 2 * (x - a) ** 2


def _composed(q: Printed) -> tuple[int, Callable]:
    """The function g a stem makes from the f it lists."""
    a, values = _listed(plain_text(q.stem[:1]))
    f = _quadratic(a, values)
    (rule,) = _displayed(q)
    made = re.fullmatch(r"g\(x\) = (.*)", rule)
    text = made[1].replace(r"\left(f(x)\right)", r"\left(y\right)").replace("f(x)", "y")
    expr = mathread.read_expr(text)

    def g(x):
        given = {name: value for name, value in (("x", x), ("y", f(x))) if name in expr.variables}
        return expr(**given)

    return a, g


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    intro = plain_text(q.stem[:1])

    if question == (
        r"What is the coefficient of \(x^{2}\) in the second-degree Taylor polynomial for "
        r"\(g\) about \(x = 0\)?"
    ):
        a, g = _composed(q)
        if a != 0:
            raise ValueError("another center")
        return _rational(mathread.derivative(g, 0, 2) / 2)

    found = re.fullmatch(
        r"What is the coefficient of \\\((.*)\\\) in the third-degree Taylor polynomial for "
        r"\\\(f\\\) about \\\(x = (-?\d+)\\\)\?",
        question,
    )
    if found:
        shown = _displayed(q)
        a, given = _nth_formula(shown[0]) if shown else _listed(intro)
        power = mathread.read_expr(found[1])
        order = next(k for k in (2, 3) if mathread.close(power(x=a + 2), mpmath.mpf(2) ** k))
        _one_center(q, int(found[2]))
        if int(found[2]) != a:
            raise ValueError("another center")
        if shown:
            value = given(order)
            for step in range(order, 0, -1):
                value /= step
            return value

        def polynomial(x):
            return sum(
                mpmath.mpf(v.numerator) / v.denominator / factorial(k) * (x - a) ** k
                for k, v in enumerate(given)
            )

        # The coefficient as the difference the polynomial makes of that order.
        return _rational(mathread.derivative(polynomial, a, order) / factorial(order))

    found = re.fullmatch(
        r"What is the estimate of \\\(f\((-?[\d.]+)\)\\\) from the (second|third)-degree Taylor "
        r"polynomial for \\\(f\\\) about \\\(x = (-?\d+)\\\)\?",
        question,
    )
    if found:
        x = Fraction(found[1])
        degree, a = {"second": 2, "third": 3}[found[2]], int(found[3])
        _one_center(q, a)
        equation = _displayed(q)
        if not equation:
            center, values = _listed(intro)
            if center != a or len(values) != degree + 1:
                raise ValueError("the values do not fit the polynomial asked for")
            return _taylor(values, x - a)
        rhs = equation[0].removeprefix(r"\frac{dy}{dx} = ")
        start = re.search(r"\\\(f\((-?\d+)\) = (-?\d+)\\\)", intro)
        if int(start[1]) != a or degree != 2:
            raise ValueError("another center or degree")
        coefficients = _series_solution(rhs, a, Fraction(int(start[2])), degree)
        step = x - a
        return _rational(
            sum(
                c * (mpmath.mpf(step.numerator) / step.denominator) ** k
                for k, c in enumerate(coefficients)
            )
        )

    found = re.fullmatch(r"What is \\\(f('+)\((-?\d+)\)\\\)\?", question)
    if not found:
        raise ValueError("a question this does not know")
    order, a = len(found[1]), int(found[2])
    _one_center(q, a)
    shown = _displayed(q)
    if shown:
        function = _polynomial_of(shown[0].removeprefix("P(x) = "))
        return _rational(mathread.derivative(function, a, order))
    story = re.fullmatch(
        r"The function \\\(f\\\) has derivatives of all orders, with \\\(f\((-?\d+)\) = "
        r"(-?\d+)\\\) and \\\(f'\(-?\d+\) = (-?\d+)\\\)\. Its second-degree Taylor polynomial "
        r"about \\\(x = -?\d+\\\) gives the estimate \\\(f\((-?[\d.]+)\) \\approx "
        r"(-?[\d.]+)\\\)\.",
        intro,
    )
    center, y0, d1 = int(story[1]), Fraction(story[2]), Fraction(story[3])
    x, estimate = Fraction(story[4]), Fraction(story[5])
    if center != a or order != 2:
        raise ValueError("another derivative asked")
    low, high = (_taylor([y0, d1, Fraction(s)], x - a) for s in (0, 1))
    return (estimate - low) / (high - low)


def _solve_choice(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    intro = plain_text(q.stem[:1])
    shown = _displayed(q)

    estimate = re.fullmatch(
        r"Which of these is the estimate of \\\(f\((-?[\d.]+)\)\\\) from the second-degree Taylor "
        r"polynomial for \\\(f\\\) about \\\(x = (-?\d+)\\\)\?",
        question,
    )
    if estimate:
        x, a = Fraction(estimate[1]), int(estimate[2])
        _one_center(q, a)
        center, values = _listed(intro)
        if center != a or len(values) != 3:
            raise ValueError("the values do not fit the polynomial asked for")
        wanted = _taylor(values, x - a)
        return [
            identifier
            for identifier, (block,) in q.options
            if mathread.read_expr(block["tex"]).exact() == wanted
        ]

    composed = re.fullmatch(
        r"Which of these is the second-degree Taylor polynomial for \\\(g\\\) about "
        r"\\\(x = (-?\d+)\\\)\?",
        question,
    )
    if composed:
        a, g = _composed(q)
        _one_center(q, a)
        if a != int(composed[1]):
            raise ValueError("another center")
        wanted = _derivatives(g, a, 2)
        return [
            identifier
            for identifier, (block,) in q.options
            if all(
                mathread.close(got, want)
                for got, want in zip(
                    _derivatives(_polynomial_of(block["tex"]), a, 2), wanted, strict=True
                )
            )
        ]

    found = re.fullmatch(
        r"Which of these is the (second|third)-degree Taylor polynomial for \\\(f\\\) about "
        r"\\\(x = (-?\d+)\\\)\?",
        question,
    )
    if found is None:
        raise ValueError("a question this does not know")
    degree, a = {"second": 2, "third": 3}[found[1]], int(found[2])
    _one_center(q, a)

    if not shown:
        center, wanted = _listed(intro)
        if center != a or len(wanted) != degree + 1:
            raise ValueError("the values do not fit the polynomial asked for")
    elif shown[0].startswith("f(x) = "):
        function = _polynomial_of(shown[0].removeprefix("f(x) = "))
        wanted = _derivatives(function, a, degree)
    elif shown[0].startswith(r"\frac{dy}{dx} = "):
        start = re.search(r"\\\(f\((-?\d+)\) = (-?\d+)\\\)", intro)
        coefficients = _series_solution(
            shown[0].removeprefix(r"\frac{dy}{dx} = "), a, Fraction(int(start[2])), degree
        )
        wanted = [c * factorial(k) for k, c in enumerate(coefficients)]
    else:
        center, nth = _nth_formula(shown[0])
        constant = re.search(rf"\\\(f\({center}\) = (-?\d+)\\\)", intro)
        if center != a:
            raise ValueError("another center")
        wanted = [Fraction(int(constant[1])), *(nth(n) for n in range(1, degree + 1))]

    right = []
    for identifier, content in q.options:
        (block,) = content
        option = _polynomial_of(block["tex"])
        # The same value and derivatives at the center, and nothing of a higher degree.
        got = _derivatives(option, a, degree)
        target = [
            mpmath.mpf(v.numerator) / v.denominator if isinstance(v, Fraction) else v
            for v in wanted
        ]
        no_more = all(
            mathread.close(
                option(mpmath.mpf(a + step)),
                sum(g / factorial(k) * mpmath.mpf(step) ** k for k, g in enumerate(got)),
            )
            for step in (3, 7)
        )
        if no_more and all(mathread.close(g, t) for g, t in zip(got, target)):
            right.append(identifier)
    return right


TYPED = {
    "easy": (_one_coefficient, _one_derivative),
    "medium": (_estimate, _from_formula, _second_from_estimate),
    "hard": (_ode_estimate, _product_coefficient),
}
CHOICE = {
    "easy": (_from_values, _estimate_expression),
    "medium": (_function_polynomial, _formula_polynomial),
    "hard": (_ode_polynomial, _composed_polynomial),
}


def _draw_typed(rng: Random, level: str) -> Draft:
    return finish(drawn(TYPED[level], rng, level), places=4)


def _draw_choice(rng: Random, level: str) -> Draft:
    return drawn(CHOICE[level], rng, level)


TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 50, "medium": 90, "hard": 130},
        author=AUTHOR,
    )
    for key, draw, solve in (
        ("t1", _draw_typed, _solve_typed),
        ("t2", _draw_choice, _solve_choice),
    )
]


# -- machine checks of the hand-written questions ----------------------------


def _s01(q) -> Fraction:
    """The second derivative at 0 of the printed polynomial."""
    (tex,) = _displayed(q)
    head, _, side = tex.partition(" = ")
    if head != "P(x)":
        raise ValueError("a polynomial this does not read")
    return _rational(_derivatives(_polynomial_of(side), 0, 2)[2])


def _s03(q) -> str:
    """The option with the value, slope and second derivative of the solved equation at 0."""
    (tex,) = _displayed(q)
    left, right = mathread.read_equation(tex)

    def solved(x):
        return mpmath.findroot(lambda y: left(y=y) - right(x=x), mpmath.mpf(0))

    with mpmath.workdps(40):
        wanted = [solved(mpmath.mpf(0)), mpmath.diff(solved, 0, 1), mpmath.diff(solved, 0, 2)]
        right_ones = []
        for identifier, content in q.options.items():
            ((option,),) = [formulas(content)]
            found = _derivatives(_polynomial_of(option), 0, 2)
            if all(abs(a - b) < mpmath.mpf("1e-12") for a, b in zip(found, wanted)):
                right_ones.append(identifier)
    (only,) = right_ones
    return only


def _s04(q) -> Fraction:
    """f(5) from the three coefficients of c0 + c1 x + c2 x^2 that give the printed values."""
    text = plain_text(q.stem[:1])
    at, value = re.search(r"f\((\d+)\) = (-?\d+)", text).groups()
    slope = re.search(r"f'\(\d+\) = (-?\d+)", text)[1]
    bend = re.search(r"f''\(\d+\) = (-?\d+)", text)[1]
    a = Fraction(at)
    c2 = Fraction(bend) / 2
    c1 = Fraction(slope) - 2 * c2 * a
    c0 = Fraction(value) - c1 * a - c2 * a * a
    x = Fraction(re.search(r"f\((\d+)\)", plain_text(q.stem[1:]))[1])
    return c0 + c1 * x + c2 * x * x


def _at_center(q) -> list:
    """The first three derivatives of the printed polynomial at its center."""
    (tex,) = _displayed(q)
    head, _, side = tex.partition(" = ")
    if head != "P(x)":
        raise ValueError("a polynomial this does not read")
    a = int(re.search(r"about \\\(x = (-?\d+)\\\)", plain_text(q.stem[:1]))[1])
    function = _polynomial_of(side)
    return [_rational(mathread.derivative(function, a, k)) for k in (1, 2, 3)]


def _s05(q) -> str:
    """The two signs at the center against each option's words."""
    d1, d2, _ = _at_center(q)
    wanted = f"{'Rising' if d1 > 0 else 'Falling'} and concave {'up' if d2 > 0 else 'down'}"
    (only,) = [i for i, content in q.options.items() if plain_text(content) == wanted]
    return only


def _s06(q) -> str:
    d1, d2, d3 = _at_center(q)
    truth = {
        "has a relative maximum at": d1 == 0 and d2 < 0,
        "has a relative minimum at": d1 == 0 and d2 > 0,
        "is not level at": d1 != 0,
        "with no relative extremum there": d1 == 0 and d2 == 0 and d3 != 0,
    }
    right = []
    for identifier, content in q.options.items():
        text = plain_text(content)
        (claim,) = [words for words in truth if words in text]
        if truth[claim]:
            right.append(identifier)
    (only,) = right
    return only


def _s07(q) -> int:
    """The order of the third derivative value that is not 0, odd orders being 0."""
    text = plain_text(q.stem[:1])
    given = {0: re.search(r"f\(0\) = (-?\d+)", text)[1]}
    given[2] = re.search(r"f''\(0\) = (-?\d+)", text)[1]
    for order, value in re.findall(r"f\^\{\((\d+)\)\}\(0\) = (-?\d+)", text):
        given[int(order)] = value
    return sorted(k for k, value in given.items() if int(value))[2]


CHECKS = {
    "s05": when_asked(
        r"The second-degree Taylor polynomial for \\\(f\\\) about \\\(x = -?\d+\\\) is below\.\n"
        r"Which of these describes the graph of \\\(f\\\) at \\\(x = -?\d+\\\)\?",
        _s05,
    ),
    "s06": when_asked(
        r"The third-degree Taylor polynomial for \\\(f\\\) about \\\(x = -?\d+\\\) is below\.\n"
        r"Which of these must be true\?",
        _s06,
    ),
    "s07": when_asked(
        r"The derivatives of \\\(f\\\) of odd order are all 0 at \\\(x = 0\\\), and .*\.\n"
        r"The first three nonzero terms of the Taylor series for \\\(f\\\) about \\\(x = 0\\\) "
        r"make a Taylor polynomial\. What is its degree\?",
        _s07,
    ),
    "s01": when_asked(
        r"This is the third-degree Taylor polynomial for a function \\\(f\\\) about "
        r"\\\(x = 0\\\)\.\n"
        r"What is \\\(f''\(0\)\\\)\?",
        _s01,
    ),
    "s03": when_asked(
        r"A differentiable function \\\(y = f\(x\)\\\) satisfies this equation, with "
        r"\\\(f\(0\) = 0\\\)\.\n"
        r"What is the second-degree Taylor polynomial for \\\(f\\\) about \\\(x = 0\\\)\?",
        _s03,
    ),
    "s04": when_asked(
        r"The function \\\(f\\\) is a polynomial of degree 2, with \\\(f\((\d+)\) = -?\d+\\\), "
        r"\\\(f'\(\1\) = -?\d+\\\) and \\\(f''\(\1\) = -?\d+\\\)\.\n"
        r"What is \\\(f\(\d+\)\\\)\?",
        _s04,
    ),
}


def _s08(q) -> Fraction:
    """P at x squared, expanded about 1: it agrees with g to the second degree."""
    (tex,) = [b["tex"] for b in q.stem if b["type"] == "math-display"]
    polynomial = mathread.read_expr(tex.removeprefix("P(x) = "))
    with mpmath.workdps(40):
        found = mpmath.taylor(lambda x: polynomial(x=x**2), 1, 2)[2]
        return Fraction(mpmath.nstr(found, 30)).limit_denominator(10**6)


CHECKS["s08"] = when_asked(
    r"The second-degree Taylor polynomial for \\\(f\\\) about \\\(x = 1\\\) is below, and "
    r"\\\(g\(x\) = f\\left\(x\^\{2\}\\right\)\\\)\. What is the coefficient of "
    r"\\\(\(x-1\)\^\{2\}\\\) in the second-degree Taylor polynomial for \\\(g\\\) "
    r"about \\\(x = 1\\\)\?",
    _s08,
)
