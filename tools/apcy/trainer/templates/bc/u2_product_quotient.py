"""The product and quotient rules: the templates of ``bc-u2-product-quotient``.

A formula answer is solved by differentiating the printed function numerically and comparing each
option with it at points where the function is defined. A typed value is solved the same way: a
table or a list of values is turned into straight lines with those heights and slopes, whose
product or quotient has the same derivative at the point as any functions that fit.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from math import isqrt
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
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
    table,
)
from apcy.trainer.templates.bc._shared import (
    agree,
    drawn,
    frac,
    function_of_x,
    graph_side,
    graph_value,
    match,
    nonzero,
    poly,
    segments,
    tidy,
    typed,
    unprinted,
    work,
)

SKILL = "bc-u2-product-quotient"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

PRODUCTS = "derivative-of-each"
ORDER = "quotient-order"
SQUARE = "bottom-not-squared"
FACTOR = "factor-derivative"

GIVEN = r"The functions \(f\) and \(g\) are differentiable, with the values in the table."
ONE = r"The function \(f\) is differentiable, with \(f({a}) = {v}\) and \(f'({a}) = {s}\)."
ONE_READ = (
    r"The function \\\(f\\\) is differentiable, with \\\(f\((-?\d+)\) = (-?\d+)\\\) and "
    r"\\\(f'\(\1\) = (-?\d+)\\\)\."
)
WHICH = "Which of these is the derivative of this function?"
TANGENT_SUM = (
    r"The graph of \(f\) has two horizontal tangent lines. What is the sum of the "
    r"\(x\)-coordinates of the points where they touch?"
)
TANGENT_AT = "At which value of \\(x\\) does the graph of this function have a horizontal tangent?"
VALUE_AT = r"What is \(h'({})\)?"
TWO_TANGENTS = (
    r"At which two values of \(x\) does the graph of this function have a horizontal tangent?"
)


# -- t1: values at a point ----------------------------------------------------


def _numbers(rng: Random) -> tuple:
    return (
        nonzero(rng, -7, 7),
        nonzero(rng, -7, 7),
        nonzero(rng, -7, 7),
        nonzero(rng, -7, 7),
    )


def _rows(rng: Random, a: int, values: tuple) -> dict:
    """The values at ``a``, and a second row that a student must pass over."""
    other = a + rng.choice((-1, 1, 2))
    rows = [(a, values), (other, _numbers(rng))]
    rows.sort()
    return table(
        ["x", "f(x)", "f'(x)", "g(x)", "g'(x)"],
        [[str(x), *map(str, row)] for x, row in rows],
    )


def _table_product(rng: Random) -> Draft:
    a = rng.randint(1, 6)
    f, df, g, dg = values = _numbers(rng)
    key = df * g + f * dg
    mistakes = [
        (df * dg, "The derivative of a product is not the product of the derivatives.", PRODUCTS),
        (df * g - f * dg, "The product rule adds its two terms.", ORDER),
        (f * g, r"That is \(h\) itself at the point, not its derivative.", PRODUCTS),
        (df + dg, "That is the rule for a sum.", PRODUCTS),
    ]
    stem = [
        GIVEN,
        _rows(rng, a, values),
        math(r"h(x) = f(x) g(x)", display=True),
        VALUE_AT.format(a),
    ]
    return typed(
        stem,
        key,
        mistakes,
        work(
            r"\(h' = f'g + fg'\).",
            rf"({df})({g}) + ({f})({dg}) = {key}",
        ),
    )


def _times_power(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3, -1, -2))
    n = rng.choice((2, 2, 3))
    v, s = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    key = n * a ** (n - 1) * v + a**n * s
    mistakes = [
        (
            n * a ** (n - 1) * s,
            "The derivative of a product is not the product of the derivatives.",
            PRODUCTS,
        ),
        (a**n * s, rf"The factor \(x^{{{n}}}\) also changes: its term is missing.", FACTOR),
        (n * a ** (n - 1) * v, "Only one of the two terms is here.", PRODUCTS),
        (n * a ** (n - 1) * v - a**n * s, "The product rule adds its two terms.", ORDER),
        (a ** (n - 1) * v + a**n * s, rf"The derivative of \(x^{{{n}}}\) keeps the {n}.", FACTOR),
    ]
    stem = [
        ONE.format(a=a, v=v, s=s),
        math(rf"h(x) = x^{{{n}}} f(x)", display=True),
        VALUE_AT.format(a),
    ]
    return typed(
        stem,
        key,
        mistakes,
        work(
            rf"\(h'(x) = {mathwrite.term(n, mathwrite.power('x', n - 1))} f(x) "
            rf"+ x^{{{n}}} f'(x)\).",
            rf"= {key}",
        ),
    )


def _table_quotient(rng: Random) -> Draft:
    a = rng.randint(1, 6)
    f, df, g, dg = values = _numbers(rng)
    if abs(g) == 1:
        raise Reject("the square would not show")
    key = Fraction(df * g - f * dg, g * g)
    mistakes = [
        (Fraction(f * dg - df * g, g * g), "The top starts with the derivative of the top.", ORDER),
        (
            Fraction(df, dg),
            "The derivative of a quotient is not the quotient of derivatives.",
            PRODUCTS,
        ),
        (Fraction(df * g - f * dg, g), "The bottom is squared.", SQUARE),
        (Fraction(df * g + f * dg, g * g), "The quotient rule subtracts its two terms.", ORDER),
    ]
    stem = [
        GIVEN,
        _rows(rng, a, values),
        math(r"h(x) = \frac{f(x)}{g(x)}", display=True),
        VALUE_AT.format(a),
    ]
    return typed(
        stem,
        key,
        mistakes,
        work(
            r"\(h' = \frac{f'g - fg'}{g^{2}}\).",
            rf"\frac{{({df})({g}) - ({f})({dg})}}{{{g * g}}} = {mathwrite.number(key)}",
        ),
    )


def _over_power(rng: Random) -> Draft:
    a = rng.choice((2, 3, -2))
    n = rng.choice((1, 2))
    v, s = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    power = a**n
    key = Fraction(s * power - v * n * a ** (n - 1), power * power)
    mistakes = [
        (
            Fraction(v * n * a ** (n - 1) - s * power, power * power),
            "The order in the top is swapped.",
            ORDER,
        ),
        (
            Fraction(s, n * a ** (n - 1)),
            "The derivative of a quotient is not the quotient of derivatives.",
            PRODUCTS,
        ),
        (Fraction(s * power - v * n * a ** (n - 1), power), "The bottom is squared.", SQUARE),
        (Fraction(s, power), "The bottom also changes: a term is missing.", FACTOR),
    ]
    shown = "x" if n == 1 else f"x^{{{n}}}"
    stem = [
        ONE.format(a=a, v=v, s=s),
        math(rf"h(x) = \frac{{f(x)}}{{{shown}}}", display=True),
        VALUE_AT.format(a),
    ]
    return typed(
        stem,
        key,
        mistakes,
        work(
            r"Use the quotient rule.",
            rf"h'({a}) = {mathwrite.number(key)}",
        ),
    )


def _unknown_slope(rng: Random) -> Draft:
    """The product or quotient's slope is given, and one factor's slope is asked."""
    a = rng.randint(1, 6)
    f, df, g, dg = _numbers(rng)
    over = rng.random() < 0.5
    if over:
        if abs(g) == 1:
            raise Reject("the square would not show")
        total = Fraction(df * g - f * dg, g * g)
        if total.denominator != 1:
            raise Reject("a given slope that is not whole")
        total = int(total)
        given = (
            rf"Let \(h(x) = \frac{{f(x)}}{{g(x)}}\), where \(f({a}) = {f}\), \(g({a}) = {g}\), "
            rf"\(g'({a}) = {dg}\) and \(h'({a}) = {total}\)."
        )
        mistakes = [
            (
                Fraction(total * g - f * dg, g),
                "The top subtracts, so the term comes over with a plus.",
                ORDER,
            ),
            (
                Fraction(total * dg),
                "A quotient's slope is not the quotient of the slopes.",
                PRODUCTS,
            ),
            (
                Fraction(total * g + f * dg, g),
                "The bottom of the quotient rule is squared.",
                SQUARE,
            ),
        ]
        key = Fraction(df)
        steps = rf"\frac{{f'({a})({g}) - ({f})({dg})}}{{{g * g}}} = {total}"
    else:
        total = df * g + f * dg
        given = (
            rf"Let \(h(x) = f(x) g(x)\), where \(f({a}) = {f}\), \(g({a}) = {g}\), "
            rf"\(g'({a}) = {dg}\) and \(h'({a}) = {total}\)."
        )
        mistakes = [
            (Fraction(total, dg), "A product's slope is not the product of the slopes.", PRODUCTS),
            (Fraction(total + f * dg, g), "Subtract the known term; do not add it.", ORDER),
            (Fraction(total - dg, g), r"The known term is \(f\) times \(g'\).", FACTOR),
            (Fraction(total, g), r"The term \(f g'\) has been left out.", PRODUCTS),
        ]
        key = Fraction(df)
        steps = rf"f'({a})({g}) + ({f})({dg}) = {total}"
    stem = [given, rf"What is \(f'({a})\)?"]
    return typed(
        stem,
        key,
        mistakes,
        work("Write the rule at the point and solve for the missing slope.", steps),
    )


def _tangent_sum(rng: Random) -> Draft:
    """The horizontal tangents of a quadratic times e^x."""
    first, second = rng.sample([n for n in range(-6, 7) if n], 2)
    b = -(first + second) - 2
    c = first * second - b
    if b == 0 or c == 0:
        raise Reject("a term that vanishes")
    key = first + second
    mistakes = [
        (-b, "Those are the zeros of the quadratic factor, not where the slope is 0.", PRODUCTS),
        (
            Fraction(-b, 2),
            r"Setting only \((2x + b)e^{x}\) to 0 drops the term from \(e^{x}\).",
            PRODUCTS,
        ),
        (-key, "Check the signs of the two solutions.", FACTOR),
        (b + c, "That is the constant term of the equation, not the sum of its solutions.", FACTOR),
    ]
    formula = rf"f(x) = ({poly(1, b, c)}) e^{{x}}"
    return typed(
        [math(tidy(formula), display=True), TANGENT_SUM],
        key,
        mistakes,
        work(
            r"\(f'(x) = e^{x}\) times the quadratic below, and \(e^{x}\) is never 0.",
            rf"{poly(1, b + 2, b + c)} = 0 \quad \Rightarrow \quad x = {first}, {second}",
        ),
    )


# -- t2: formulas -------------------------------------------------------------


def _square(first: tuple, second: tuple, build: Callable, why: str) -> Choices:
    """Four formulas from two decisions, each ``(right, wrong, feedback, trap)``."""
    options = []
    for i, one in enumerate(first[:2]):
        for j, other in enumerate(second[:2]):
            said, traps = [], []
            for wrong, decision in ((i, first), (j, second)):
                if wrong:
                    said.append(decision[2])
                    traps.append(decision[3])
            options.append(
                Option(
                    math(tidy(build(one, other))),
                    " ".join(said) or why,
                    not said,
                    (traps or [None])[0],
                )
            )
    values = [function_of_x(option.content["tex"]) for option in options]
    for i, one in enumerate(values):
        if any(agree(one, other) for other in values[i + 1 :]):
            raise Reject("two options alike")
    return Choices(tuple(options))


def _ask(formula: str, answer: Choices, explanation: list, question: str = WHICH) -> Draft:
    return Draft(
        stem=[math(tidy(formula), display=True), paragraph(question)],
        answer=answer,
        explanation=explanation,
        identity=formula,
    )


def _product(rng: Random) -> Draft:
    n = rng.choice((2, 3, 4, 5))
    k = rng.choice((1, 2, 3, 4, 5))
    wave = rng.choice(("sin", "cos", "exp", "log"))
    factor = mathwrite.term(k, mathwrite.power("x", n))
    name, right, wrong, said = {
        "sin": (r"\sin x", r"\cos x", r"-\cos x", r"The derivative of \(\sin x\) is \(\cos x\)."),
        "cos": (r"\cos x", r"-\sin x", r"\sin x", r"The derivative of \(\cos x\) is \(-\sin x\)."),
        "exp": ("e^{x}", "e^{x}", "x e^{x - 1}", r"\(e^{x}\) is its own derivative."),
        "log": (
            r"\ln x",
            r"\frac{1}{x}",
            r"\ln x",
            r"The derivative of \(\ln x\) is \(\frac{1}{x}\).",
        ),
    }[wave]
    good_power = mathwrite.term(k * n, mathwrite.power("x", n - 1))
    # Either half of the power rule is missed, so that the larger coefficient is not the key's.
    if rng.random() < 0.5:
        bad_power = mathwrite.term(k, mathwrite.power("x", n - 1))
        slip = "The power rule brings the exponent down."
    else:
        bad_power = mathwrite.term(k * n, mathwrite.power("x", n))
        slip = "The power rule also lowers the exponent by 1."

    def build(power: str, trig: str) -> str:
        first = rf"{power} {name}"
        sign, rest = ("-", trig[1:]) if trig.startswith("-") else ("+", trig)
        joint = r" \cdot " if rest.startswith("x ") else " "  # not x^{3} x
        return rf"{first} {sign} {factor}{joint}{rest}"

    why = r"Differentiate one factor at a time and add: \(u'v + uv'\)."
    answer = _square(
        (good_power, bad_power, slip, FACTOR),
        (right, wrong, said, FACTOR),
        build,
        why,
    )
    return _ask(rf"f(x) = {factor} {name}", answer, work(why))


def _bad_square(rng: Random, slope: int, height: int) -> tuple:
    """A wrong bottom for a quotient over ``slope``x + ``height``: longer or shorter than the
    right one, so that its length tells nothing."""
    if rng.random() < 0.5:
        return mathwrite.linear(slope, height), "The bottom is squared.", SQUARE
    return (
        mathwrite.polynomial({2: slope * slope, 1: slope * height, 0: height * height}),
        "The middle term of a square is doubled: keep the bottom in brackets.",
        SQUARE,
    )


def _linear_quotient(rng: Random) -> Draft:
    p, q = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    r, s = rng.choice((1, 2, 3, 4)), nonzero(rng, -7, 7)
    top = p * s - q * r
    if top == 0:
        raise Reject("a constant")
    bottom = mathwrite.linear(r, s)
    why = rf"\(\frac{{u'v - uv'}}{{v^{{2}}}}\) with \(u' = {p}\) and \(v' = {r}\)."

    def build(number: int, under: str) -> str:
        sign = "-" if number < 0 else ""
        return sign + frac(str(abs(number)), under)

    answer = _square(
        (top, -top, "The top begins with the derivative of the top.", ORDER),
        (rf"({bottom})^{{2}}", *_bad_square(rng, r, s)),
        build,
        why,
    )
    return _ask(
        rf"f(x) = {frac(mathwrite.linear(p, q), bottom)}",
        answer,
        work(why, rf"f'(x) = {build(top, rf'({bottom})^{{2}}')}"),
    )


TRIG = {
    "tan": (r"\sec^{2} x", r"\sec x \tan x", r"The derivative of \(\tan x\) is \(\sec^{2} x\)."),
    "cot": (r"-\csc^{2} x", r"\csc^{2} x", r"The derivative of \(\cot x\) is \(-\csc^{2} x\)."),
    "sec": (
        r"\sec x \tan x",
        r"\tan^{2} x",
        r"The derivative of \(\sec x\) is \(\sec x \tan x\).",
    ),
    "csc": (
        r"-\csc x \cot x",
        r"\csc x \cot x",
        r"The derivative of \(\csc x\) is \(-\csc x \cot x\).",
    ),
}


def _signed(coefficient: int, tex: str, lead: bool = False) -> str:
    """A term of a sum whose own sign folds into the coefficient's."""
    if tex.startswith("-"):
        coefficient, tex = -coefficient, tex[1:]
    size = "" if abs(coefficient) == 1 else str(abs(coefficient))
    sign = "-" if coefficient < 0 else "" if lead else "+"
    return f"{sign}{size}{tex}" if lead else f"{sign} {size}{tex}"


def _trig_sum(rng: Random) -> Draft:
    one, other = rng.choice(("tan", "cot")), rng.choice(("sec", "csc"))
    p, q = nonzero(rng, -7, 7), nonzero(rng, -7, 7)

    def build(first: str, second: str) -> str:
        return f"{_signed(p, first, True)} {_signed(q, second)}"

    why = "Differentiate each term and keep its coefficient."
    answer = _square(
        (TRIG[one][0], TRIG[one][1], TRIG[one][2], FACTOR),
        (TRIG[other][0], TRIG[other][1], TRIG[other][2], FACTOR),
        build,
        why,
    )
    formula = rf"f(x) = {_signed(p, rf'\{one} x', True)} {_signed(q, rf'\{other} x')}"
    return _ask(formula, answer, work(why, rf"f'(x) = {build(TRIG[one][0], TRIG[other][0])}"))


def _exp_quotient(rng: Random) -> Draft:
    a = rng.choice((-7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7))
    k = rng.choice((1, 2, 3, 5))
    bottom = mathwrite.linear(1, a)
    good = mathwrite.linear(1, a - 1)
    bad = mathwrite.linear(1, a + 1)
    top_factor = mathwrite.term(k, "e^{x}")
    why = r"\(\frac{u'v - uv'}{v^{2}}\), and \(e^{x}\) comes out of both terms of the top."

    def build(inner: str, under: str) -> str:
        return frac(rf"{top_factor}({inner})", under)

    answer = _square(
        (good, bad, "The quotient rule subtracts its second term.", ORDER),
        (rf"({bottom})^{{2}}", *_bad_square(rng, 1, a)),
        build,
        why,
    )
    return _ask(
        rf"f(x) = {frac(top_factor, bottom)}",
        answer,
        work(why, rf"f'(x) = {build(good, rf'({bottom})^{{2}}')}"),
    )


# (m, n) with m * n a square: how far below (or above) the pole the two zeros of a top lie
SPLITS = ((1, 4), (1, 9), (2, 8), (1, 16), (2, 18), (3, 12), (4, 9))


def _both(one, other) -> dict:
    low, high = sorted((Fraction(one), Fraction(other)))
    return paragraph(rf"\(x = {mathwrite.number(low)}\) and \(x = {mathwrite.number(high)}\)")


def _quotient_tangents(rng: Random) -> Draft:
    """Both horizontal tangents of a quadratic over a linear function, x = pole +- root."""
    m, n = rng.choice(SPLITS)
    side, root = rng.choice((1, -1)), isqrt(m * n)
    pole = rng.choice((-1, 1)) * (root + rng.randint(2, 7))  # so both answers lie well off 0
    first, second = pole - side * m, pole - side * n  # the zeros of the top
    low, high = pole - root, pole + root
    top = poly(1, -(first + second), first * second)
    under = mathwrite.linear(1, -pole)
    formula = tidy(rf"f(x) = {frac(top, under)}")
    middle = Fraction(first + second, 2)
    zeros = (
        (first, second),
        r"Those are the zeros of \(f\). A horizontal tangent needs \(f'(x) = 0\).",
        None,
    )
    slips = [
        zeros,
        (
            (middle, pole),
            r"That sets only \(u'v\) to 0. The rule also subtracts \(uv'\), and \(f\) has "
            "no value where the bottom is 0.",
            PRODUCTS,
        ),
        (
            (pole - root * root, pole + root * root),
            rf"Take the square root: \(({under})^{{2}} = {root * root}\).",
            None,
        ),
        (
            (-root, root),
            rf"From \(({under})^{{2}} = {root * root}\), add back \({pole}\): these are the "
            "values of the bracket.",
            None,
        ),
    ]
    if rng.random() < 0.3:
        # Two pairs of opposites, so that a pair and its opposite do not point at the key.
        chosen = [
            ((-low, -high), "Check the signs of the two solutions.", None),
            zeros,
            (
                (-first, -second),
                r"Those are the zeros of \(f\) with their signs changed. A horizontal tangent "
                r"needs \(f'(x) = 0\).",
                None,
            ),
        ]
    else:
        chosen = rng.sample(slips, 3)
    options = [Option(_both(low, high), "Both make the derivative 0.", True, None)]
    for pair, feedback, trap in chosen:
        options.append(Option(_both(*pair), feedback, False, trap))
    if len({option.content["text"] for option in options}) != 4:
        raise Reject("two options alike")
    bend = poly(1, -2 * pole, pole * pole - root * root)
    return Draft(
        stem=[math(formula, display=True), paragraph(TWO_TANGENTS)],
        answer=Choices(tuple(options)),
        explanation=work(
            "By the quotient rule, the top of the derivative is the quadratic below.",
            rf"f'(x) = {frac(bend, rf'({under})^{{2}}')}",
            rf"{bend} = 0 \quad \Rightarrow \quad x = {low}, \; {high}",
        ),
        identity=formula,
    )


def _log_tangent(rng: Random) -> Draft:
    """Where a formula with a logarithm is level: a product, a quotient, or a product less a
    line. Each has two places to go wrong: the sign of the exponent and its size."""
    n = rng.choice((2, 3, 4, 5, 6))
    k = rng.choice((1, 2, 3, 4, 5))
    shape = rng.choice(("product", "quotient", "line"))
    if shape == "line":
        n = max(n, 3)  # e to the first power is written e
        formula = rf"f(x) = {mathwrite.term(k, 'x')} \ln x - {mathwrite.term(k * n, 'x')}"
        inside = rf"\ln x + 1 - {n}"
        factored = inside if k == 1 else f"{k}({inside})"
        why = rf"\(f'(x) = {factored}\), by the product rule."
        step = rf"\ln x = {n - 1}"
        signs = (("", ""), ("-", "Check the sign: solve for \\(\\ln x\\)."))
        sizes = (str(n - 1), str(n))
        size_said = r"The product rule gives \(\ln x + 1\): the 1 counts."
    else:
        power = mathwrite.power("x", n)
        if shape == "product":
            formula = rf"f(x) = {mathwrite.term(k, power)} \ln x"
            why = (
                rf"\(f'(x) = {mathwrite.term(k, mathwrite.power('x', n - 1))}"
                rf"({n}\ln x + 1)\), and \(x > 0\)."
            )
            step = rf"\ln x = -\frac{{1}}{{{n}}}"
            signs = (("-", ""), ("", r"\(\ln x\) must be negative here."))
        else:
            formula = rf"f(x) = \frac{{{mathwrite.term(k, r'\ln x')}}}{{{power}}}"
            why = rf"The top of \(f'\) is a multiple of \(1 - {n}\ln x\)."
            step = rf"\ln x = \frac{{1}}{{{n}}}"
            signs = (("", ""), ("-", r"\(\ln x\) must be positive here."))
        sizes = (rf"\frac{{1}}{{{n}}}", str(n))
        size_said = rf"Divide by {n}; do not multiply."
    options = []
    for i, (sign, sign_said) in enumerate(signs):
        for j, size in enumerate(sizes):
            said, traps = [], []
            if i:
                said.append(sign_said)
                traps.append(FACTOR)
            if j:
                said.append(size_said)
                traps.append(FACTOR)
            tex = rf"x = e^{{{sign}{size}}}"
            options.append(Option(math(tex), " ".join(said) or why, not said, (traps or [None])[0]))
    return Draft(
        stem=[math(formula, display=True), paragraph(TANGENT_AT)],
        answer=Choices(tuple(options)),
        explanation=work(why, step),
        identity=formula,
    )


# -- solvers ------------------------------------------------------------------


def _line(height, slope, a) -> Callable:
    return lambda x: height + slope * (x - a)


def _derivative(function: Callable, a):
    return mpmath.diff(function, a)


def _solve_t1(q: Printed) -> mpmath.mpf:
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(mathread.DPS):
        if question == TANGENT_SUM:
            _, _, expr = mathread.read_function(formulas([q.stem[0]])[0])

            def slope(x):
                return mpmath.diff(lambda t: expr(x=t), x)

            roots = []
            for start in range(-12, 13):
                try:
                    root = mpmath.findroot(slope, mpmath.mpf(start) + mpmath.mpf("0.3"))
                except (ValueError, ZeroDivisionError):
                    continue
                if abs(root) < 20 and not any(mathread.close(root, other) for other in roots):
                    roots.append(root)
            if len(roots) != 2:
                raise ValueError("not two horizontal tangents")
            return mpmath.nint(sum(roots) * 1000) / 1000
        if question.startswith(r"What is \(f'("):
            a = int(match(r"What is \\\(f'\((\d+)\)\\\)\?", question)[1])
            intro = plain_text([q.stem[0]])
            found = match(
                rf"Let \\\(h\(x\) = (.*?)\\\), where \\\(f\({a}\) = (-?\d+)\\\), "
                rf"\\\(g\({a}\) = (-?\d+)\\\), \\\(g'\({a}\) = (-?\d+)\\\) and "
                rf"\\\(h'\({a}\) = (-?\d+)\\\)\.",
                intro,
            )
            body, f, g, dg, total = found.groups()
            f, g, dg, total = map(int, (f, g, dg, total))
            if body not in (r"f(x) g(x)", r"\frac{f(x)}{g(x)}"):
                raise ValueError("another combination")

            def slope_of(df):
                first, second = _line(f, df, a), _line(g, dg, a)
                if body.startswith(r"\frac"):
                    return _derivative(lambda x: first(x) / second(x), a)
                return _derivative(lambda x: first(x) * second(x), a)

            at_zero, at_one = slope_of(0), slope_of(1)
            return (total - at_zero) / (at_one - at_zero)
        a = int(match(r"What is \\\(h'\((-?\d+)\)\\\)\?", question)[1])
        intro = plain_text([q.stem[0]])
        definition = formulas([q.stem[-2]])[0]
        if intro == GIVEN:
            sheet = q.stem[1]
            (row,) = [r for r in sheet["rows"] if int(r[0]) == a]
            _, fv, dfv, gv, dgv = map(int, row)
            first, second = _line(fv, dfv, a), _line(gv, dgv, a)
            if definition == "h(x) = f(x) g(x)":
                return _derivative(lambda x: first(x) * second(x), a)
            if definition == r"h(x) = \frac{f(x)}{g(x)}":
                return _derivative(lambda x: first(x) / second(x), a)
            raise ValueError("another combination")
        found = match(ONE_READ, intro)
        point, height, slope = map(int, found.groups())
        if point != a:
            raise ValueError("values at another point")
        first = _line(height, slope, a)
        times = re.fullmatch(r"h\(x\) = x\^\{(\d+)\} f\(x\)", definition)
        if times:
            return _derivative(lambda x: x ** int(times[1]) * first(x), a)
        over = match(r"h\(x\) = \\frac\{f\(x\)\}\{(x|x\^\{(\d+)\})\}", definition)
        n = int(over[2] or 1)
        return _derivative(lambda x: first(x) / x**n, a)


def _stand_in(tex: str) -> str:
    """A formula in f, g and their derivatives, with particular functions written in."""
    for name, value in (
        ("f'(x)", "(2x)"),
        ("g'(x)", "(3x^{2})"),
        ("f(x)", "(x^{2} + 3)"),
        ("g(x)", "(x^{3} + 5)"),
    ):
        tex = tex.replace(name, value)
    return tex


POSITIVE = (0.37, 0.81, 1.23, 1.9, 2.6, 3.4, 4.7, 5.3, 6.1, 7.7)


def _level_pairs(q: Printed, body: str) -> list[str]:
    """The options that name two places where the printed function is level."""
    expr = mathread.read_expr(body)
    right = []
    with mpmath.workdps(80):
        for identifier, content in q.options:
            found = match(r"\\\(x = (.*)\\\) and \\\(x = (.*)\\\)", plain_text(content))
            places = [mathread.read_expr(tex)() for tex in found.groups()]
            try:
                slopes = [mpmath.diff(lambda x: expr(x=x), place) for place in places]
            except (ZeroDivisionError, ValueError):
                continue
            level = all(abs(slope) < mpmath.mpf(10) ** -40 for slope in slopes)
            if level and places[0] != places[1]:
                right.append(identifier)
    return right


def _solve_t2(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    definition = formulas([q.stem[-2]])[0]
    name, _, body = definition.partition(" = ")
    if name not in ("f(x)", "h(x)"):
        raise ValueError("a definition this does not know")
    if question == TWO_TANGENTS:
        return _level_pairs(q, body)
    if question == TANGENT_AT:
        expr = mathread.read_expr(body)
        right = []
        with mpmath.workdps(80):
            for identifier, content in q.options:
                (block,) = content
                value = mathread.read_expr(match(r"x = (.*)", block["tex"])[1])()
                if abs(mpmath.diff(lambda x: expr(x=x), value)) < mpmath.mpf(10) ** -40:
                    right.append(identifier)
        return right
    if question != WHICH:
        raise ValueError("a question this does not know")
    function = function_of_x(_stand_in(body))
    right = []
    with mpmath.workdps(mathread.DPS):

        def truth(x):
            return mpmath.diff(lambda t: function(t), x)

        for identifier, content in q.options:
            (block,) = content
            other = function_of_x(_stand_in(block["tex"]))
            if all(mathread.close(truth(x), other(x)) for x in map(mpmath.mpf, POSITIVE)):
                right.append(identifier)
    return right


FAMILIES = {
    "t1": {
        "easy": (_table_product, _times_power),
        "medium": (_table_quotient, _over_power),
        "hard": (_unknown_slope, _tangent_sum),
    },
    "t2": {
        "easy": (_product, _linear_quotient),
        "medium": (_trig_sum, _exp_quotient),
        "hard": (_quotient_tangents, _log_tangent),
    },
}


def _draw_t1(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t1"][level]], rng, level)


def _draw_t2(rng: Random, level: str) -> Draft:
    return drawn(FAMILIES["t2"][level], rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_t1,
        _solve_t1,
        est_seconds={"easy": 40, "medium": 60, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 45, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _s01(q) -> str:
    found = match(
        r"Let \\\(h\(x\) = \\frac\{f\(x\)\}\{g\(x\)\}\\\)\. What is \\\(h'\((\d+)\)\\\)\?",
        plain_text([q.stem[-1]]),
    )
    a = int(found[1])
    text = q.stem[0]["long_description"]
    values = []
    for name in ("f", "g"):
        graph = rf"(The graph of {name} is made of straight segments: [^\n]*?\.)"
        part = match(rf"(?s).*{graph}(?: The graph.*|)", text)[1]
        pieces = segments(part)
        left, right = (graph_side(pieces, a, side) for side in (-1, 1))
        slope = graph_value(pieces, Fraction(a) + Fraction(1, 2)) - graph_value(pieces, a)
        before = graph_value(pieces, a) - graph_value(pieces, Fraction(a) - Fraction(1, 2))
        if left != right or slope != before:
            raise ValueError("not a smooth point")
        values.append((graph_value(pieces, a), 2 * slope))
    (f, df), (g, dg) = values
    return str(Fraction(df * g - f * dg, g * g))


def _s03(q) -> str:
    found = match(
        r"The line tangent to the graph of \\\(f\\\) at \\\(x = (\d+)\\\) is "
        r"\\\(y = (\d+)x - (\d+)\\\)\.",
        plain_text([q.stem[0]]),
    )
    a, slope, down = map(int, found.groups())
    match(
        r"Let \\\(h\(x\) = \\frac\{f\(x\)\}\{x\}\\\)\. What is \\\(h'\(\d+\)\\\)\?",
        plain_text([q.stem[-1]]),
    )
    with mpmath.workdps(mathread.DPS):
        value = mpmath.diff(lambda x: (slope * x - down) / x, a)
    return str(Fraction(float(value)).limit_denominator(1000))


def _s04(q) -> str:
    found = match(
        r"The function \\\(g\\\) is differentiable, \\\(g\((\d+)\) = (\d+)\\\), and "
        r"\\\(f\(x\) = \((\d+)x - (\d+)\) g\(x\)\\\)\.",
        plain_text([q.stem[0]]),
    )
    a, value, slope, down = map(int, found.groups())
    asked = match(r"What is \\\(f'\((\d+)\)\\\)\?", plain_text([q.stem[-1]]))
    if not a == int(asked[1]) or slope * a != down:
        raise ValueError("another point")
    with mpmath.workdps(mathread.DPS):
        seen = {
            int(
                mpmath.nint(
                    mpmath.diff(lambda x, k=k: (slope * x - down) * (value + k * (x - a)), a)
                )
            )
            for k in (-3, 0, 5)
        }
    (only,) = seen
    return str(only)


CHECKS = {"s01": _s01, "s03": _s03, "s04": _s04}
