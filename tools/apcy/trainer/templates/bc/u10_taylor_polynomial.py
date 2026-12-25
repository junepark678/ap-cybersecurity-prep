r"""Unit 10 Taylor polynomials: coefficients, and estimates made with them.

``t1`` is typed: one coefficient from derivative values, or one derivative from the polynomial
(easy); an estimate from the polynomial, or a coefficient from a formula for the nth derivative
(medium); the estimate for the solution of a differential equation, or a second derivative found
from an estimate (hard). ``t2`` is a choice: the polynomial from derivative values, or how the
graph runs (easy); the polynomial of a named function, or extremum or not (medium); the
third-degree polynomial for a differential equation's solution, or from a formula for the nth
derivative (hard). No question asks how good an estimate is, which the error-bound strands do,
and none asks a known Maclaurin series.

``draw`` builds each polynomial from derivative values it chose or worked out by the rules. The
solvers go other ways: they differentiate every printed polynomial and named function
numerically, take the nth derivative's formula at its word, and solve a differential equation by
matching power-series coefficients, not by differentiating it again.
"""

from __future__ import annotations

import re
from dataclasses import replace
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
from apcy.trainer.templates.bc._u10 import when_asked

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


def _as_decimal(draft: Draft) -> Draft:
    """The draft with a key that has an exact decimal written as that decimal.

    An estimate is asked for as a number near a decimal point and its key is shown to the student
    as the right answer, where 1.745 reads as the estimate and 349/200 does not."""
    key = Fraction(draft.answer.accept)
    if key.denominator == 1 or not terminates(key):
        return draft
    places = next(k for k in range(1, 40) if (key * 10**k).denominator == 1)
    whole, part = divmod(abs(key * 10**places).numerator, 10**places)
    shown = f"{'-' if key < 0 else ''}{whole}.{part:0{places}d}"
    return replace(draft, answer=replace(draft.answer, accept=shown))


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
    shown = [
        rf"f({at}) \approx {_at_step(coefficients, h)}",
        rf"f({at}) \approx {decimal(key)}",
    ]
    return _as_decimal(
        typed(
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
    if abs(key) < Fraction(1, 40) and not terminates(key):
        raise Reject("too small to type as a decimal")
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
    return _as_decimal(
        typed(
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


# -- t2: polynomials from values -----------------------------------------------


def _options(rng: Random, key: str, mistakes: list, why: str) -> Choices:
    return distract.choices(key, mistakes, why=why, show=math, rng=rng)


def _from_values(rng: Random) -> Draft:
    a = nonzero(rng, -5, 5)
    degree = rng.choice((2, 2, 3))
    # The factorial slip is none at all or one too many, and the numbers are drawn so that the
    # key of one is the slip of the other: the pair of coefficient lists is the same either way,
    # so neither the larger nor the smaller of two lists marks the key.
    twice = rng.random() < 0.5
    values = [nonzero(rng, -9, 9), nonzero(rng, -9, 9), 2 * nonzero(rng, -6, 6)]
    if degree == 3:
        values.append(6 * nonzero(rng, -2, 2))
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


RUNS = {
    (True, True): "rising and concave up",
    (True, False): "rising and concave down",
    (False, True): "falling and concave up",
    (False, False): "falling and concave down",
}


def _behaviour(rng: Random) -> Draft:
    a = nonzero(rng, -6, 6)
    c0 = nonzero(rng, -9, 9)
    up, cup = rng.random() < 0.5, rng.random() < 0.5
    c1 = Fraction(rng.randint(1, 9), rng.choice((1, 1, 2, 3))) * (1 if up else -1)
    c2 = Fraction(rng.randint(1, 9), rng.choice((1, 1, 2, 4))) * (1 if cup else -1)
    polynomial = _polynomial(a, [c0, c1, c2])

    def said(pair: tuple) -> str:
        return rf"At \(x = {a}\) the graph of \(f\) is {RUNS[pair]}."

    options = []
    for pair in RUNS:
        wrong = []
        if pair[0] != up:
            wrong.append(
                rf"The sign of \(f'({a})\) is that of the coefficient of \({_step(a, 1)}\)."
            )
        if pair[1] != cup:
            wrong.append(
                rf"The sign of \(f''({a})\) is that of the coefficient of \({_step(a, 2)}\)."
            )
        options.append(
            Option(
                said(pair),
                " ".join(wrong) or "Both signs are read from the two coefficients.",
                not wrong,
            )
        )
    return Draft(
        stem=[
            paragraph(rf"The second-degree Taylor polynomial for \(f\) {_about(a)} is below."),
            math(f"P(x) = {polynomial}", display=True),
            paragraph("Which of these must be true?"),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            rf"The polynomial has the same value and first two derivatives as \(f\) at "
            rf"\(x = {a}\).",
            rf"f'({a}) = {mathwrite.number(c1)}",
            rf"f''({a}) = 2 \cdot {bracket(mathwrite.number(c2))} = {mathwrite.number(2 * c2)}",
        ),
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


MAXIMUM = r"\(f\) has a relative maximum at \(x = {a}\)."
MINIMUM = r"\(f\) has a relative minimum at \(x = {a}\)."
FLAT = r"The graph of \(f\) is level at \(x = {a}\), but \(f\) has no relative extremum there."
SLOPED = r"The graph of \(f\) is not level at \(x = {a}\)."


def _extremum(rng: Random) -> Draft:
    a = nonzero(rng, -6, 6)
    case = rng.choice((MAXIMUM, MINIMUM, FLAT, SLOPED))
    c0, c3 = nonzero(rng, -9, 9), nonzero(rng, -6, 6)
    c1 = nonzero(rng, -7, 7) if case == SLOPED else 0
    c2 = {
        MAXIMUM: -rng.randint(1, 8),
        MINIMUM: rng.randint(1, 8),
        FLAT: 0,
        SLOPED: rng.choice((-1, 1)) * rng.randint(1, 8),
    }[case]
    polynomial = _polynomial(a, [c0, c1, c2, c3])
    level = rf"The coefficient of \({_step(a, 1)}\) is \(f'({a})\)"
    second = rf"the coefficient of \({_step(a, 2)}\) has the sign of \(f''({a})\)"
    why = {
        MAXIMUM: rf"\(f'({a}) = 0\) and \(f''({a}) < 0\).",
        MINIMUM: rf"\(f'({a}) = 0\) and \(f''({a}) > 0\).",
        FLAT: rf"\(f'({a}) = 0\) and \(f''({a}) = 0\), and the cubic term changes sign at {a}.",
        SLOPED: rf"\(f'({a})\) is not 0.",
    }[case]
    options = []
    for other in (MAXIMUM, MINIMUM, FLAT, SLOPED):
        if other == case:
            feedback, trap = why, None
        elif other == SLOPED:
            feedback, trap = f"{level}, and here it is 0.", None
        elif case == SLOPED and other == FLAT:
            feedback, trap = f"{level}, which is not 0, so the graph is not level there.", None
        elif case == SLOPED:
            feedback, trap = f"{level}, which is not 0, so there is no extremum here.", None
        elif case == FLAT:
            feedback, trap = (
                (
                    rf"There is no \({_step(a, 2)}\) term, so \(f''({a}) = 0\) "
                    "and the cubic decides."
                ),
                None,
            )
        else:
            feedback, trap = f"With \\(f'({a}) = 0\\), {second}.", None
        options.append(Option(other.format(a=a), feedback, other == case, trap))
    return Draft(
        stem=[
            paragraph(rf"The third-degree Taylor polynomial for \(f\) {_about(a)} is below."),
            math(f"P(x) = {polynomial}", display=True),
            paragraph("Which of these must be true?"),
        ],
        answer=Choices(tuple(options)),
        explanation=[paragraph(f"Read the derivatives from the coefficients. {why}")],
    )


# -- t2 hard ----------------------------------------------------------------


def _ode_polynomial(rng: Random) -> Draft:
    name = rng.choice(("sum", "square", "product"))
    y0, p, q = nonzero(rng, -3, 3), nonzero(rng, -4, 4), nonzero(rng, -3, 3)
    rhs = ODES[name][0](p, q)
    if name == "sum":
        d1, d2 = q * y0, p + q * q * y0
        d3 = q * d2
        lost2, lost3 = p + q, q
    elif name == "square":
        d1 = y0 * y0
        d2 = 2 * y0 * d1 + p
        d3 = 2 * d1 * d1 + 2 * y0 * d2
        lost2, lost3 = 2 * y0 + p, 2
    else:
        d1, d2, d3 = p, y0, 2 * p
        lost2, lost3 = y0, p
    if not d1 or not d2 or not d3 or (lost2, lost3) == (d2, d3):
        raise Reject("a term vanishes")
    right = _coefficients([y0, d1, d2, d3])
    chain = _coefficients([y0, d1, lost2, lost3])
    # The options are the key, a slip in the derivatives, a slip on the factorials and both. The
    # factorial slip is none at all or one too many, as often one as the other: with only the
    # first, the two options that another option is the factorial multiple of hold the key.
    twice = rng.random() < 0.5

    def slipped(coefficients: list) -> list:
        return [c / factorial(k) if twice else c * factorial(k) for k, c in enumerate(coefficients)]

    factorials = (
        r"Each derivative is divided by its factorial once, not twice."
        if twice
        else "The derivatives were not divided by factorials."
    )
    trap = () if twice else (FACTORIAL,)
    if name == "product":
        # Here the second derivative is y + x y', and no chain-rule factor can go missing from it.
        missed = (
            r"The second derivative is \(y + x \frac{dy}{dx}\). Differentiating it gives "
            r"\(\frac{dy}{dx}\) twice: once from \(y\) and once from the product."
        )
    else:
        missed = r"Differentiating the right side, each y gives a factor \(\frac{dy}{dx}\)."
    mistakes = [
        (_polynomial(0, slipped(right)), factorials, *trap),
        (_polynomial(0, chain), missed, CHAIN),
        (_polynomial(0, slipped(chain)), f"{missed} {factorials}", CHAIN),
    ]
    key = _polynomial(0, right)
    return Draft(
        stem=[
            *[
                paragraph(part) if isinstance(part, str) else part
                for part in _ode_stem(0, y0, tidy(rhs))
            ],
            paragraph(
                r"Which of these is the third-degree Taylor polynomial for \(f\) about \(x = 0\)?"
            ),
        ],
        answer=_options(
            rng,
            key,
            mistakes,
            "Each derivative comes from differentiating the equation, over its factorial.",
        ),
        explanation=work(
            "Put the point into the equation, then differentiate the equation twice more.",
            rf"f'(0) = {d1}",
            rf"f''(0) = {d2}",
            rf"f'''(0) = {d3}",
            f"P(x) = {key}",
        ),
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


def _solve_typed(q: Printed) -> Fraction:
    question = plain_text([q.stem[-1]])
    intro = plain_text(q.stem[:1])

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

    if question == "Which of these must be true?":
        function = _polynomial_of(shown[0].removeprefix("P(x) = "))
        a = int(re.search(r"about \\\(x = (-?\d+)\\\)", intro)[1])
        d1, d2, d3 = (mathread.derivative(function, a, k) for k in (1, 2, 3))
        d1, d2, d3 = (0 if abs(v) < mpmath.mpf("1e-12") else v for v in (d1, d2, d3))
        found = []
        for identifier, content in q.options:
            text = plain_text(content)
            runs = re.fullmatch(
                rf"At \\\(x = {a}\\\) the graph of \\\(f\\\) is (rising|falling) and concave "
                r"(up|down)\.",
                text,
            )
            if runs:
                holds = (d1 > 0 if runs[1] == "rising" else d1 < 0) and (
                    d2 > 0 if runs[2] == "up" else d2 < 0
                )
            elif text == MAXIMUM.format(a=a):
                holds = not d1 and d2 < 0
            elif text == MINIMUM.format(a=a):
                holds = not d1 and d2 > 0
            elif text == FLAT.format(a=a):
                holds = not d1 and not d2 and d3 != 0
            elif text == SLOPED.format(a=a):
                holds = d1 != 0
            else:
                raise ValueError(f"a statement this does not know: {text!r}")
            if holds:
                found.append(identifier)
        return found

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
    "medium": (_estimate, _from_formula),
    "hard": (_ode_estimate, _second_from_estimate),
}
CHOICE = {
    "easy": (_from_values, _behaviour),
    "medium": (_function_polynomial, _extremum),
    "hard": (_ode_polynomial, _formula_polynomial),
}


def _draw_typed(rng: Random, level: str) -> Draft:
    draft = drawn(TYPED[level], rng, level)
    # A key with no exact decimal is marked to within 0.001, far too wide for a small one.
    if draft.answer.tolerance and abs(Fraction(draft.answer.accept)) < Fraction(1, 20):
        raise Reject("too small to mark")
    return draft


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


CHECKS = {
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
