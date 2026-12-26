r"""Variants for Calculus BC, ``bc-u6-ftc-evaluate``.

``t1`` is typed: a polynomial or a power (easy), a function in two pieces or an absolute value
(medium), an unknown limit or a value of f from f' (hard). ``t2``: the value of a sine, cosine,
exponential or 1/x integral, chosen (easy), an antiderivative of a trigonometric derivative, chosen,
or a value with a^x and x^b, typed (medium), f back past a corner of f', typed, or which integrals
the theorem applies to, chosen (hard).

``draw`` works with antiderivatives. ``solve`` uses none: it integrates numerically what is
printed, brackets an unknown limit, and differentiates options.
"""

from __future__ import annotations

import re
from dataclasses import replace
from fractions import Fraction
from math import log
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc import _deep as deep
from apcy.trainer.templates.bc._shared import decimal, frac, nonzero, typed, work
from apcy.trainer.templates.bc._u6 import (
    INTEGRAL_IS,
    by_level,
    definite,
    graph_area,
    options,
    read_graph,
    solve_antiderivative,
    value_typed,
    when_asked,
)

SKILL = "bc-u6-ftc-evaluate"
AUTHOR = "sonnet-5.6"

ORDER = "limit-order"
RULE = "wrong-antiderivative"
LOWER = "lower-value"
PLUG = "no-antiderivative"
COND = "no-antiderivative"

VALUE = "What is the value of this integral?"
THREE = "What is the value of this integral? Give a decimal to three places."


def _num(value) -> str:
    return mathwrite.number(Fraction(value))


def _neg(value) -> str:
    """A number that stands after a minus sign, bracketed if it is negative."""
    return rf"\left({_num(value)}\right)" if value < 0 else _num(value)


def _typed(tex: str, key, mistakes, steps) -> Draft:
    return value_typed([math(tex, display=True), VALUE], key, mistakes, steps, printed=tex)


# -- t1 easy ----------------------------------------------------------------


def _polynomial(rng: Random) -> Draft:
    """A quadratic whose antiderivative has whole coefficients."""
    a3, a2, a1 = nonzero(rng, -2, 2), rng.randint(-3, 3), rng.randint(-5, 5)
    a = rng.choice((-2, -1, 1, 1, 2))
    b = a + rng.choice((1, 2, 3))
    if not a2 and not a1:
        raise Reject("a single term")

    def big(x):
        return a3 * x**3 + a2 * x**2 + a1 * x

    def small(x):
        return 3 * a3 * x**2 + 2 * a2 * x + a1

    integrand = mathwrite.polynomial({2: 3 * a3, 1: 2 * a2, 0: a1})
    body = rf"\left({integrand}\right)"
    key = big(b) - big(a)
    mistakes = [
        (big(b), rf"The value of the antiderivative at {a} was not subtracted.", LOWER),
        (-key, "The order is the value at the top limit minus the value at the bottom.", ORDER),
        (
            small(b) - small(a),
            "The integrand was put in at the limits, not an antiderivative.",
            PLUG,
        ),
        (big(b) + big(a), "The value at the lower limit is subtracted, not added.", LOWER),
    ]
    anti = mathwrite.polynomial({3: a3, 2: a2, 1: a1})
    return _typed(
        definite(a, b, body),
        key,
        mistakes,
        work(
            "Take an antiderivative, then top limit minus bottom limit.",
            rf"F(x) = {anti}",
            rf"F({b}) - F({a}) = {_num(big(b))} - {_neg(big(a))} = {_num(key)}",
        ),
    )


def _power(rng: Random) -> Draft:
    """c/x^2, c times a root, or c over a root, with limits that keep the value rational."""
    kind = rng.choice(("square", "root", "over"))
    if kind == "square":
        a, b = sorted(rng.sample((1, 2, 3, 4, 6), 2))
        c = rng.choice((2, 3, 4, 6, 12))
        key = c * (Fraction(1, a) - Fraction(1, b))
        integrand = frac(str(c), "x^{2}")
        cube = c * (Fraction(1, 3 * a**3) - Fraction(1, 3 * b**3))
        mistakes = [
            (-key, r"An antiderivative of \(x^{-2}\) is \(-x^{-1}\), with the minus.", RULE),
            (Fraction(-c, b), "Only the value at the top limit was taken.", LOWER),
            (cube, "The power was lowered to -3. Integrating raises it to -1.", RULE),
        ]
        anti = rf"F(x) = -\frac{{{c}}}{{x}}"
    else:
        ra, rb = sorted(rng.sample((0, 1, 2, 3), 2))
        a, b = ra * ra, rb * rb
        if kind == "root":
            c = rng.choice((3, 6, 9, 1))
            span = rb**3 - ra**3
            key = Fraction(2 * c * span, 3)
            integrand = mathwrite.term(c, r"\sqrt{x}")
            mistakes = [
                (c * span, r"Dividing by the new power \(\frac{3}{2}\) was left out.", RULE),
                (Fraction(3 * c * span, 2), "The new power divides. It does not multiply.", RULE),
                (c * (rb - ra), "The integrand was put in at the limits.", PLUG),
            ]
            anti = rf"F(x) = {mathwrite.term(Fraction(2 * c, 3), r'x^{{\frac{{3}}{{2}}}}')}"
        else:
            c = rng.choice((1, 2, 3, 4, 5))
            key = Fraction(2 * c * (rb - ra))
            integrand = frac(str(c), r"\sqrt{x}")
            mistakes = [
                (key / 2, r"Dividing by the new power \(\frac{1}{2}\) doubles the number.", RULE),
                (key / 4, "The new power divides. It does not multiply.", RULE),
                (
                    2 * c * (rb + ra),
                    "The value at the lower limit is subtracted, not added.",
                    LOWER,
                ),
                (2 * c * rb, "Only the value at the top limit was taken.", LOWER),
            ]
            anti = rf"F(x) = {mathwrite.term(2 * c, r'\sqrt{x}')}"
    return _typed(
        definite(a, b, integrand),
        key,
        mistakes,
        work(
            "Write the integrand as a power, raise it by 1 and divide by the new power.",
            anti,
            rf"F({b}) - F({a}) = {_num(key)}",
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _piecewise(rng: Random) -> Draft:
    """A line left of a point and a constant from it on."""
    slope, shift = rng.choice((2, 4, -2)), rng.randint(-3, 4)
    a = rng.randint(-2, 1)
    m = a + rng.choice((1, 2, 3))
    b = m + rng.choice((1, 2, 3))
    level = nonzero(rng, -4, 6)

    def big(x):
        return Fraction(slope * x * x, 2) + shift * x

    line = mathwrite.linear(slope, shift)
    first = big(m) - big(a)
    key = first + level * (b - m)
    stem = [
        paragraph(
            rf"The function \(f\) is given by \(f(x) = {line}\) for \(x < {m}\), and "
            rf"\(f(x) = {level}\) for \(x \ge {m}\)."
        ),
        math(definite(a, b, "f(x)"), display=True),
        paragraph(VALUE),
    ]
    mistakes = [
        (big(b) - big(a), rf"The first formula holds only left of {m}.", None),
        (level * (b - a), rf"The second formula holds only from {m} on.", None),
        (
            level * (m - a) + big(b) - big(m),
            "The two formulas were used on each other's intervals.",
            None,
        ),
        (big(m) + level * (b - m), "The value at the lower limit was not subtracted.", LOWER),
        (-first + level * (b - m), "The order is top limit minus bottom limit.", ORDER),
    ]
    return value_typed(
        stem,
        key,
        mistakes,
        work(
            f"Split the integral at {m}, where the formula changes.",
            rf"\int_{{{a}}}^{{{m}}} \left({line}\right)dx = {_num(first)}",
            rf"{definite(a, b, 'f(x)')} = {_num(first)} + {_neg(level * (b - m))} = {_num(key)}",
        ),
    )


def _absolute(rng: Random) -> Draft:
    """|kx - kc| with c inside the interval."""
    k = rng.choice((1, 2, 3, 4))
    c = rng.randint(-2, 4)
    left, right = rng.sample((1, 2, 3, 4, 5), 2)
    a, b = c - left, c + right
    body = rf"\left|{mathwrite.linear(k, -k * c)}\right|"
    one, two = Fraction(k * left**2, 2), Fraction(k * right**2, 2)
    key = one + two
    mistakes = [
        (two - one, "Without the bars the part below the axis takes away.", None),
        (abs(two - one), "The bars act inside the integral, not on the result.", None),
        (2 * key, "Each part is a triangle: half of base times height.", RULE),
        (
            Fraction(k * (left + right) ** 2, 2),
            "This takes one triangle over the whole interval. The bars make two.",
            PLUG,
        ),
    ]
    return _typed(
        definite(a, b, body),
        key,
        mistakes,
        work(
            f"The expression inside the bars changes sign at x = {c}: split there.",
            rf"{definite(a, c, rf'\left({mathwrite.linear(-k, k * c)}\right)')} = {_num(one)}",
            rf"{definite(c, b, rf'\left({mathwrite.linear(k, -k * c)}\right)')} = {_num(two)}",
            rf"{_num(one)} + {_num(two)} = {_num(key)}",
        ),
    )


# -- t1 hard ----------------------------------------------------------------


def _find_k(rng: Random) -> Draft:
    """The upper limit that gives a value; the quadratic has a second root below the lower."""
    a = rng.randint(-2, 3)
    k = a + rng.randint(1, 5)
    s = a - rng.randint(1, 5)
    p = -(k + s)
    total = -(a - k) * (a - s)
    line = mathwrite.linear(2, p)
    body = rf"\left({line}\right)"
    tex = rf"{definite(a, 'k', body)} = {total}"
    stem = [
        math(tex, display=True),
        paragraph(rf"What is \(k\), given that \(k > {a}\)?"),
    ]
    mistakes = [(s, rf"This root is below {a}, and \(k > {a}\).", None)]
    # The value at the lower limit left out, or added.
    for sign, words in (
        (0, "The value at the lower limit was not subtracted."),
        (1, "The value at the lower limit is subtracted, not added."),
    ):
        constant = total - sign * (a * a + p * a)
        inside = p * p + 4 * constant
        if inside > 0 and mpmath.sqrt(inside) == int(mpmath.sqrt(inside)):
            mistakes.append((Fraction(-p + int(mpmath.sqrt(inside)), 2), words, LOWER))
    if 2 * a + p:
        words = "The integrand is not constant, so the integral is not height times width."
        mistakes.append((Fraction(total, 2 * a + p) + a, words, PLUG))
    words = "The integrand was set equal to the value, not the integral."
    mistakes.append((Fraction(total - p, 2), words, PLUG))
    mistakes = [row for row in mistakes if Fraction(row[0]).denominator <= 2]
    mistakes = [row for row in mistakes if Fraction(row[0]).denominator <= 2]
    return value_typed(
        stem,
        k,
        mistakes,
        work(
            "Evaluate with k as the top limit, then solve for k.",
            rf"{mathwrite.polynomial({2: 1, 1: p, 0: -(a * a + p * a)}, 'k')} = {total}",
            rf"k = {k} \quad (k = {s} \text{{ is below }} {a})",
        ),
        printed=tex,
    )


def _from_derivative(rng: Random) -> Draft:
    """f(b) from f(a) and a formula for f'."""
    kind = rng.choice(("square", "root", "over"))
    start = nonzero(rng, -8, 9)
    if kind == "square":
        a = rng.choice((-1, 1, 2))
        b = a + rng.choice((1, 2, 3))
        c3, c1 = nonzero(rng, -2, 2), nonzero(rng, -6, 6)
        rate = mathwrite.polynomial({2: 3 * c3, 0: c1})

        def big(x):
            return c3 * x**3 + c1 * x

        def small(x):
            return 3 * c3 * x * x + c1

    else:
        ra, rb = sorted(rng.sample((1, 2, 3, 4), 2))
        a, b = ra * ra, rb * rb
        c = rng.choice((1, 2, 3))
        if kind == "root":
            rate = mathwrite.term(3 * c, r"\sqrt{x}")

            def big(x, c=c):
                return 2 * c * int(mpmath.sqrt(x)) ** 3

            def small(x, c=c):
                return 3 * c * int(mpmath.sqrt(x))

        else:
            rate = frac(str(c), r"\sqrt{x}")

            def big(x, c=c):
                return 2 * c * int(mpmath.sqrt(x))

            def small(x, c=c):
                return Fraction(c, int(mpmath.sqrt(x)))

    if rng.random() < 0.4:
        a, b = b, a
    change = big(b) - big(a)
    key = start + change
    said = rf"The function \(f\) has \(f({a}) = {start}\) and \(f'(x) = {rate}\)."
    mistakes = [
        (change, rf"This is only the change of f. Add \(f({a})\).", LOWER),
        (
            start - change,
            rf"\(f({b}) = f({a}) + \int_{{{a}}}^{{{b}}} f'(x)\,dx\), in that order.",
            ORDER,
        ),
        (start + small(b) - small(a), r"\(f'\) was put in at the limits, not integrated.", PLUG),
        (start + big(b), rf"The value of the antiderivative at {a} was not subtracted.", LOWER),
    ]
    return value_typed(
        [paragraph(said), paragraph(rf"What is \(f({b})\)?")],
        key,
        mistakes,
        work(
            "The new value is the old value plus the integral of the rate.",
            rf"f({b}) = f({a}) + \int_{{{a}}}^{{{b}}} {rate}\,dx",
            rf"f({b}) = {start} + {_neg(change)} = {_num(key)}",
        ),
        printed="",
    )


# -- t2 easy ----------------------------------------------------------------


def _exact_value(rng: Random) -> Draft:
    """e^x up to a logarithm, or 1/x between powers of e."""
    kind = rng.choice(("exp", "log"))
    p = rng.choice((1, 2, 3, 4, 5))
    if kind == "exp":
        low, high = sorted(rng.sample((1, 2, 3, 4, 5, 6, 7, 8), 2))
        lo_tex = "0" if low == 1 else rf"\ln {low}"
        tex = definite(lo_tex, rf"\ln {high}", mathwrite.term(p, "e^{x}"))
        key = p * (high - low)
        mistakes = [
            (p * high, "The value at the lower limit was not subtracted.", LOWER),
            (
                str(p * (high + low)),
                "The value at the lower limit is subtracted, not added.",
                LOWER,
            ),
            (p * (low - high), "The order is top limit minus bottom limit.", ORDER),
            (p * high - low, "The constant multiplies both values.", RULE),
            (high - low, "The constant in front was lost.", RULE),
        ]
        steps = work(
            r"\(e^{x}\) is its own antiderivative, and \(e^{\ln a} = a\).",
            rf"{mathwrite.term(p, '(' + str(high) + ' - ' + str(low) + ')')} = {key}",
        )
    else:
        low, high = sorted(rng.sample((0, 1, 2, 3, 4, 5), 2))
        power = {0: "1", 1: "e"}
        lo_tex = power.get(low, f"e^{{{low}}}")
        hi_tex = power.get(high, f"e^{{{high}}}")
        tex = definite(lo_tex, hi_tex, frac(str(p), "x"))
        key = p * (high - low)
        mistakes = [
            (p * high, "The value at the lower limit was not subtracted.", LOWER),
            (
                str(p * (high + low)),
                "The value at the lower limit is subtracted, not added.",
                LOWER,
            ),
            (p * (low - high), "The order is top limit minus bottom limit.", ORDER),
            (high - low, "The constant in front was lost.", RULE),
            (p * high - low, "The constant multiplies both values.", RULE),
        ]
        steps = work(
            r"An antiderivative of \(\frac{1}{x}\) is \(\ln x\), and \(\ln e^{a} = a\).",
            rf"{mathwrite.term(p, '(' + str(high) + ' - ' + str(low) + ')')} = {key}",
        )
    return _typed(tex, key, mistakes, steps)


def _sum_two(first: str, second: str) -> str:
    """``first`` and ``second`` with the sign of the second joined."""
    if second.startswith("-"):
        return f"{first} - {second[1:]}"
    return f"{first} + {second}"


def _wave_sum(rng: Random) -> Draft:
    """p sin x + q cos x: each term's sign can go wrong on its own."""
    p, q = nonzero(rng, -6, 6), nonzero(rng, -6, 6)

    def form(one: int, two: int) -> str:
        return _sum_two(mathwrite.term(one, r"\cos x"), mathwrite.term(two, r"\sin x"))

    sine = r"An antiderivative of \(\sin x\) is \(-\cos x\)."
    cosine = r"An antiderivative of \(\cos x\) is \(\sin x\)."
    integrand = _sum_two(mathwrite.term(p, r"\sin x"), mathwrite.term(q, r"\cos x"))
    wrong = [
        (form(p, q) + " + C", sine, RULE),
        (form(-p, -q) + " + C", cosine, RULE),
        (form(p, -q) + " + C", "Both signs are turned: these are the derivatives.", RULE),
    ]
    return options(
        [math(rf"\int \left({integrand}\right)dx", display=True), INTEGRAL_IS],
        form(-p, q) + " + C",
        wrong,
        "Differentiate it to get the integrand back.",
        work(
            "Integrate term by term: sine gives minus cosine, cosine gives sine.",
            rf"\int \left({integrand}\right)dx = {form(-p, q)} + C",
        ),
    )


# -- t2 medium --------------------------------------------------------------

# integrand: (key sign, key function, other function)
TRIG = {
    r"\sec^{2} x": (1, "tan", "cot"),
    r"\csc^{2} x": (-1, "cot", "tan"),
    r"\sec x \tan x": (1, "sec", "csc"),
    r"\csc x \cot x": (-1, "csc", "sec"),
    r"\frac{1}{1 + x^{2}}": (1, "arctan", "arcsin"),
    r"\frac{1}{\sqrt{1 - x^{2}}}": (1, "arcsin", "arctan"),
}
RATE = {
    "tan": r"\sec^{2} x",
    "cot": r"-\csc^{2} x",
    "sec": r"\sec x \tan x",
    "csc": r"-\csc x \cot x",
    "arctan": r"\frac{1}{1 + x^{2}}",
    "arcsin": r"\frac{1}{\sqrt{1 - x^{2}}}",
}


def _trig_form(rng: Random) -> Draft:
    """The four antiderivatives that come from the derivatives of tan, cot, sec and csc."""
    integrand = rng.choice(tuple(TRIG))
    sign, name, other = TRIG[integrand]
    c = nonzero(rng, -7, 7)

    def form(value: int, function: str) -> str:
        return mathwrite.term(value, rf"\{function} x") + " + C"

    body = mathwrite.term(c, integrand)
    if integrand.startswith(r"\frac"):
        body = frac(str(c), integrand[len(r"\frac{1}{") : -1])
    key = form(sign * c, name)
    wrong = [
        (
            form(-sign * c, name),
            rf"The sign: the derivative of \(\{name} x\) is \({RATE[name]}\).",
            RULE,
        ),
        (form(sign * c, other), rf"The derivative of \(\{other} x\) is \({RATE[other]}\).", RULE),
        (form(-sign * c, other), rf"The derivative of \(\{other} x\) is \({RATE[other]}\).", RULE),
    ]
    return options(
        [math(rf"\int {body}\,dx", display=True), INTEGRAL_IS],
        key,
        wrong,
        "Its derivative is the integrand.",
        work(
            rf"The derivative of {name} x gives this integrand.",
            rf"\frac{{d}}{{dx}}\{name} x = {RATE[name]}",
            rf"\int {body}\,dx = {key}",
        ),
    )


def _base_form(rng: Random) -> Draft:
    """a^x beside x^b from 0 to 1: each takes its own rule. Typed to three places."""
    a, b = rng.sample((2, 3, 4, 5, 6), 2)
    c = rng.choice((2, 3, 5, 7))
    # Which term the factor stands on.
    first, second = (c, 1) if rng.random() < 0.5 else (1, c)
    exp_term = f"{a}^{{x}}" if first == 1 else mathwrite.term(first, f"{a}^{{x}}")
    power_term = f"x^{{{b}}}" if second == 1 else mathwrite.term(second, f"x^{{{b}}}")
    terms = [exp_term, power_term]
    rng.shuffle(terms)
    tex = definite(0, 1, rf"\left({terms[0]} + {terms[1]}\right)")
    part = second / (b + 1)
    value = first * (a - 1) / log(a) + part
    key = Fraction(f"{value:.4f}")
    wrong = [
        (
            first * (a - 1) * log(a) + part,
            r"The logarithm divides: it multiplies in the derivative.",
            RULE,
        ),
        (first * a / log(a) + part, r"The value of the exponential at 0 is not 0.", LOWER),
        (second * (a - 1) / log(a) + first / (b + 1), "Each factor stays with its own term.", RULE),
        (
            first * (a - 1) + part,
            rf"An antiderivative of \({a}^{{x}}\) divides by \(\ln {a}\).",
            RULE,
        ),
        (first * (a - 1) / log(a) + second, "A power also divides by the new exponent.", RULE),
    ]
    near = [(Fraction(f"{found:.4f}"), said, trap) for found, said, trap in wrong]
    near = [row for row in near if abs(row[0] - key) > Fraction(1, 50)]
    stem = [math(tex, display=True), paragraph(THREE)]
    draft = typed(
        stem,
        key,
        near,
        work(
            rf"An exponential keeps its form and is divided by \(\ln {a}\); a power goes up by 1.",
            rf"{tex} = \frac{{{first * (a - 1)}}}{{\ln {a}}} + \frac{{{second}}}{{{b + 1}}} "
            rf"\approx {value:.3f}",
        ),
        identity=tex,
    )
    answer = replace(draft.answer, accept=decimal(key), tolerance="0.001")
    return replace(draft, answer=answer)


# -- t2 hard ----------------------------------------------------------------


def _back_through(rng: Random) -> Draft:
    """f at an earlier point from f at a later one, where f' has a corner between them."""
    k = rng.choice((1, 2, 3, 4))
    c = rng.randint(-2, 4)
    low, high = c - rng.choice((1, 2, 3, 4, 5)), c + rng.choice((1, 2, 3, 4, 5))
    value = nonzero(rng, -9, 15)
    one, two = Fraction(k * (c - low) ** 2, 2), Fraction(k * (high - c) ** 2, 2)
    key = value - (one + two)
    rate = rf"\left|{mathwrite.linear(k, -k * c)}\right|"
    given = rf"The function \(f\) has \(f({high}) = {value}\) and \(f'(x) = {rate}\)."
    wrong = [
        (
            value + one + two,
            rf"From {high} to {low} is backwards: the integral is taken away.",
            ORDER,
        ),
        (
            value - (two - one),
            r"Split at the corner: the bars keep \(f'\) from going below 0.",
            None,
        ),
        (value - abs(two - one), "The bars act inside the integral, not on the result.", None),
        (one + two, rf"This is the change in f. Take it from \(f({high})\).", LOWER),
        (value - 2 * (one + two), "Each part is a triangle: half of base times height.", RULE),
    ]
    question = rf"What is \(f({low})\)?"
    return value_typed(
        [paragraph(given), paragraph(question)],
        key,
        [row for row in wrong if row[0] != key],
        work(
            rf"Take the integral of f' from {low} to {high}, split at x = {c}, away from "
            rf"\(f({high})\).",
            rf"f({low}) = {value} - \left({_num(one)} + {_num(two)}\right) = {_num(key)}",
        ),
        printed=f"{given} {question}",
    )


def _applies(rng: Random) -> Draft:
    """Which integral the theorem handles: the integrand's gaps against the interval."""
    fails = rng.random() < 0.5
    rows, seen = [], set()
    for inside in [True, False, False, False] if fails else [False, True, True, True]:
        for _ in range(50):
            a = rng.randint(-4, 3)
            b = a + rng.randint(2, 5)
            p, q = sorted(rng.sample(range(-6, 9), 2))
            within = [r for r in (p, q) if a <= r <= b]
            if bool(within) == inside and (p, q) not in seen:
                break
        else:
            raise Reject("no such interval")
        seen.add((p, q))
        bottom = mathwrite.polynomial({2: 1, 1: -(p + q), 0: p * q})
        where = rf"\(x = {p}\) and \(x = {q}\)"
        note = (
            rf"The denominator is 0 at {where}; {'one of these is' if inside else 'neither is'} "
            f"in the interval from {a} to {b}."
        )
        rows.append((definite(a, b, frac("1", bottom)), note, COND))
    key, wrong = rows[0][0], rows[1:]
    ask = (
        "For which of these integrals can the Fundamental Theorem not be used directly?"
        if fails
        else "For which of these integrals can the Fundamental Theorem be used directly?"
    )
    return options(
        [ask],
        rf"The integral \({key}\)",
        [(rf"The integral \({text}\)", note, trap) for text, note, trap in wrong],
        rows[0][1],
        work(
            "The theorem needs an integrand that is continuous on the whole closed interval.",
            key,
        ),
        identity=f"{fails} {[row[0] for row in rows]}",
        words=True,
    )


# -- levels -----------------------------------------------------------------

T1 = {
    "easy": (_polynomial, _power),
    "medium": (_piecewise, _absolute),
    "hard": (_find_k, _from_derivative),
}
T2 = {
    "easy": (_exact_value, _wave_sum),
    "medium": (_trig_form, _base_form),
    "hard": (_back_through, _applies),
}


def draw_typed(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_choice(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------


def _bounds(tex: str) -> tuple:
    """A printed definite integral as (low, high, integrand), the limits as text."""
    found = re.fullmatch(r"\\int_\{(.*?)\}\^\{(.*?)\} (.*)\\,dx", tex)
    if found is None:
        raise ValueError(f"an integral this does not know: {tex!r}")
    return found[1], found[2], found[3]


def _function(tex: str):
    expr = mathread.read_expr(tex)
    if expr.variables != ("x",):
        raise ValueError(f"a formula in x: {tex!r}")
    return lambda x: expr(x=x)


def _constant(tex: str) -> mpmath.mpf:
    return mathread.read_expr(tex)()


def _area(tex: str, cuts: tuple = ()) -> mpmath.mpf:
    """The printed integral by quadrature, split at the points where the integrand turns."""
    low, high, body = _bounds(tex)
    a, b = _constant(low), _constant(high)
    inner = sorted((mpmath.mpf(c) for c in cuts if min(a, b) < c < max(a, b)), reverse=a > b)
    return mpmath.quad(_function(body), [a, *inner, b])


def _solve_pieces(q: Printed) -> mpmath.mpf:
    said = plain_text(q.stem[:1])
    found = re.fullmatch(
        r"The function \\\(f\\\) is given by \\\(f\(x\) = (.*?)\\\) for \\\(x < (-?\d+)\\\), "
        r"and \\\(f\(x\) = (-?\d+)\\\) for \\\(x \\ge (-?\d+)\\\)\.",
        said,
    )
    line, at, level, again = found.groups()
    low, high, body = _bounds(q.stem[1]["tex"])
    if at != again or body != "f(x)":
        raise ValueError("pieces that do not meet")
    at, level, first = int(at), int(level), _function(line)
    return mpmath.quad(
        lambda x: first(x) if x < at else mpmath.mpf(level), [int(low), at, int(high)]
    )


def _solve_limit(q: Printed) -> mpmath.mpf:
    """k by halving an interval above the lower limit."""
    tex, total = q.stem[0]["tex"].rsplit(" = ", 1)
    low, high, body = _bounds(tex)
    above = re.fullmatch(
        r"What is \\\(k\\\), given that \\\(k > (-?\d+)\\\)\?", plain_text(q.stem[-1:])
    )
    if high != "k" or above[1] != low:
        raise ValueError("a limit this does not know")
    a, total, function = mpmath.mpf(int(low)), mpmath.mpf(int(total)), _function(body)

    def over(k):
        return mpmath.quad(function, [a, k]) - total

    left, right = a, a + 100
    if not over(right) > 0 > over(left + mpmath.mpf("1e-9")):
        raise ValueError("no single crossing above the lower limit")
    for _ in range(60):
        middle = (left + right) / 2
        if over(middle) > 0:
            right = middle
        else:
            left = middle
    return mpmath.nint(middle * 10**8) / 10**8


def _solve_from(q: Printed) -> mpmath.mpf:
    said = plain_text(q.stem[:1])
    found = re.fullmatch(
        r"The function \\\(f\\\) has \\\(f\((-?\d+)\) = (-?\d+)\\\) and \\\(f'\(x\) = (.*)\\\)\.",
        said,
    )
    asked = re.fullmatch(r"What is \\\(f\((-?\d+)\)\\\)\?", plain_text(q.stem[-1:]))
    at, value, rate = found.groups()
    start, end = int(at), int(asked[1])
    turns = []
    if inside := re.fullmatch(r"\\left\|(.*)\\right\|", rate):
        line = _function(inside[1])
        turn = -line(mpmath.mpf(0)) / (line(mpmath.mpf(1)) - line(mpmath.mpf(0)))
        turns = [turn] if min(start, end) < turn < max(start, end) else []
        turns.sort(reverse=start > end)
    return (
        mpmath.nint((int(value) + mpmath.quad(_function(rate), [start, *turns, end])) * 10**8)
        / 10**8
    )


def solve_typed(q: Printed) -> mpmath.mpf:
    question = plain_text(q.stem[-1:])
    if question == VALUE:
        if len(q.stem) == 3:
            return _solve_pieces(q)
        (tex,) = formulas(q.stem[:-1])
        low, _, body = _bounds(tex)
        cuts = ()
        if found := re.fullmatch(r"\\left\|(.*)\\right\|", body):
            inside = _function(found[1])
            cuts = (-inside(mpmath.mpf(0)) / (inside(mpmath.mpf(1)) - inside(mpmath.mpf(0))),)
        return _area(tex, cuts)
    if question.startswith(r"What is \(k\)"):
        return _solve_limit(q)
    return _solve_from(q)


def _solve_applies(q: Printed) -> list[str]:
    """Looks for a sign change or a near zero of each denominator on the closed interval."""
    fails = plain_text(q.stem[-1:]).endswith("not be used directly?")
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        low, high, body = _bounds(tex)
        bottom = _function(re.fullmatch(r"\\frac\{1\}\{(.*)\}", body)[1])
        a, b = _constant(low), _constant(high)
        values = [bottom(a + (b - a) * mpmath.mpf(i) / 2000) for i in range(2001)]
        gap = min(values) <= mpmath.mpf("1e-9") and max(values) >= -mpmath.mpf("1e-9")
        if gap == fails:
            right.append(name)
    return right


def solve_choice(q: Printed):
    question = plain_text(q.stem[-1:])
    if question == INTEGRAL_IS:
        return solve_antiderivative(q)
    if question in (VALUE, THREE):
        (tex,) = formulas(q.stem[:-1])
        return _area(tex)
    if not q.options:
        return _solve_from(q)
    if question.startswith("For which of these integrals"):
        return _solve_applies(q)
    raise ValueError("a question this does not know")


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_typed,
        solve=solve_typed,
        est_seconds={"easy": 60, "medium": 90, "hard": 120},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_choice,
        solve=solve_choice,
        est_seconds={"easy": 50, "medium": 70, "hard": 100},
        author=AUTHOR,
    ),
]

# -- hand-written -----------------------------------------------------------


def _from_table(q) -> int:
    """The change in the row of F between the two ends."""
    table_block = q.stem[1]
    xs = [int(cell.removeprefix(r"\(").removesuffix(r"\)")) for cell in table_block["columns"][1:]]
    rows = {
        row[0]: [int(cell.removeprefix(r"\(").removesuffix(r"\)")) for cell in row[1:]]
        for row in table_block["rows"]
    }
    values = dict(zip(xs, rows[r"\(F(x)\)"]))
    return values[6] - values[1]


def _known(q) -> tuple:
    """The graph of f', and the one value of f that the question states."""
    f, xs = read_graph(SKILL, q.stem[0])
    said = re.fullmatch(
        r"The graph shows \\\(f'\\\), and \\\(f\((\d+)\) = (-?\d+)\\\)\.", plain_text(q.stem[1:2])
    )
    return f, xs, int(said[1]), int(said[2])


def _end_value(q) -> mpmath.mpf:
    f, xs, at, value = _known(q)
    return value + graph_area(f, xs, at, 7)


def _least(q) -> mpmath.mpf:
    """f at the corners and where the graph of f' crosses the axis."""
    f, xs, at, value = _known(q)
    points = list(xs)
    for left, right in zip(xs, xs[1:]):
        if f(left) * f(right) < 0:
            points.append(left - f(left) * (right - left) / (f(right) - f(left)))
    return min(value + graph_area(f, xs, at, x) for x in points)


def _written_as_g(q) -> str:
    """Each option in numbers, with g as its integral."""
    said = re.fullmatch(
        r"Let \\\(g\(x\) = \\int_\{0\}\^\{x\} (.*)\\,dt\\\)\.", plain_text(q.stem[:1])
    )
    body = mathread.read_expr(said[1].replace("t^", "x^"))

    def at(match):
        x = int(match[2])
        value = body(x=x) if match[1] else mpmath.quad(lambda t: body(x=t), [0, x])
        return rf"\left({mpmath.nstr(value, 30)}\right)"

    wanted = re.search(r"\\int_\{1\}\^\{2\} (.*)\\,dx", plain_text(q.stem[1:]))
    target = mathread.read_expr(wanted[1])
    truth = mpmath.quad(lambda t: target(x=t), [1, 2])
    right = []
    for name, content in q.options.items():
        value = mathread.read_expr(re.sub(r"g(')?\((\d+)\)", at, content[0]["tex"]))()
        if abs(value - truth) < mpmath.mpf("1e-12"):
            right.append(name)
    (name,) = right
    return name


def _end_values(q) -> mpmath.mpf:
    """F is drawn: its values at the two limits, read from the figure."""
    big, _ = read_graph(SKILL, q.stem[0])
    low, high, _, _ = deep.integral(deep.tex(q)[-1])
    return big(deep.number(high)) - big(deep.number(low))


def _by_quadrature(q) -> mpmath.mpf:
    return deep.definite(deep.tex(q)[-1])


def _rate_from_start(q) -> mpmath.mpf:
    rate, xs = read_graph(SKILL, q.stem[0])
    (start,) = deep.shown(q, r"holds (\d+) visitors")
    (end,) = deep.shown(q, r"at minute (\d+)\?")
    return int(start) + graph_area(rate, xs, 0, int(end))


def _of_a_derivative(q) -> mpmath.mpf:
    low, high, body, _ = deep.integral(deep.tex(q)[0])
    inner = re.fullmatch(r"\\frac\{d\}\{dx\}\\left\((.*)\\right\)", body)[1]
    f = deep.function(inner)
    return deep.area(lambda x: mpmath.diff(f, x), deep.number(low), deep.number(high))


def _line_from_two_integrals(q) -> mpmath.mpf:
    """The straight line with both integrals, at 0."""
    found = re.findall(r"\\int_\{0\}\^\{(\d+)\} f\(x\)\\,dx = (\d+)", deep.said(q))
    if len(found) != 2 or "is linear" not in deep.said(q):
        raise ValueError("another function")
    matrix = mpmath.matrix([[mpmath.mpf(int(h)) ** 2 / 2, int(h)] for h, _ in found])
    _, start = mpmath.lu_solve(matrix, mpmath.matrix([int(v) for _, v in found]))
    return mpmath.nint(start * 10**8) / 10**8


def _half_change(q) -> mpmath.mpf:
    values = deep.table(q)["F(x)"]
    (scale,) = deep.shown(q, r"F'\(x\) = (\d+)f\(x\)")
    at, start = deep.shown(q, r"G\((\d+)\) = (\d+)\\\)")
    (end,) = deep.shown(q, r"What is \\\(G\((\d+)\)\\\)")
    a, b = int(at), int(end)
    rate = (values[b] - values[a]) / (b - a) / int(scale)
    return int(start) + deep.area(lambda x: rate, a, b)


def _with_a_term(q) -> mpmath.mpf:
    b, a, change = deep.shown(q, r"F\((\d+)\) - F\((\d+)\) = (-?\d+)")
    (extra,) = deep.shown(q, r"G'\(x\) = f\(x\) \+ ([^\\]+)\\\)")
    at, start = deep.shown(q, r"G\((\d+)\) = (-?\d+)\\\)\.")
    (end,) = deep.shown(q, r"What is \\\(G\((\d+)\)\\\)")
    if (at, end) != (a, b):
        raise ValueError("the change of F is over another interval")
    return int(start) + int(change) + deep.area(deep.function(extra), int(at), int(end))


CHECKS = {
    "s01": when_asked(
        r"What is \(\int_{1}^{6} f(x)\,dx\)?",
        _from_table,
        r"The function \(F\) is an antiderivative of \(f\), and \(f\) is continuous.",
    ),
    "s02": when_asked(r"What is \(f(7)\)?", _end_value),
    "s03": when_asked(r"What is the least value of \(f(x)\) for \(0 \le x \le 8\)?", _least),
    "s05": when_asked(
        r"Which of these is equal to \(\int_{1}^{2} \sin\left(x^{2}\right)\,dx\)?", _written_as_g
    ),
    "s06": when_asked(
        r"What is \(\int_{1}^{5} f(x)\,dx\)?",
        _end_values,
        r"The graph of the continuous function \(F\) is shown, and \(F'(x) = f(x)\) except at the "
        "corners of the graph.",
    ),
    "s07": when_asked(
        r"What is \(\int_{1}^{e^{2}} \left(\ln x + 1\right)\,dx\)? Give a decimal to three places.",
        _by_quadrature,
    ),
    "s11": when_asked(
        r"How many visitors does it hold at minute 7? Give the number.",
        _rate_from_start,
        r"A planetarium holds 40 visitors at \(t = 0\). The graph shows the net rate "
        r"\(r(t)\), in visitors per minute, at which the number of visitors "
        r"changes.",
    ),
    "s12": when_asked(
        r"What is \(\int_{1}^{2} \frac{d}{dx}\left(x^{2} \cdot 2^{x}\right)\,dx\)?",
        _of_a_derivative,
    ),
    "s13": when_asked(r"What is \(f(0)\)?", _line_from_two_integrals),
    "s14": when_asked(r"What is \(G(5)\)? Give a fraction or a decimal.", _half_change),
    "s15": when_asked(r"What is \(G(3)\)?", _with_a_term),
}
