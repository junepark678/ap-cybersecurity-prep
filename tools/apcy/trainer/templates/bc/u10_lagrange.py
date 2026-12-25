r"""Unit 10 Lagrange error bound.

A key is a whole number or a decimal of at most four places, or it is picked among expressions left
unworked. ``t1`` is typed: the bound from a given M, or M from the bound (easy); M read from a
table, or from a rule for the derivatives (medium); the least degree that brings the bound below a
tolerance, or the bound for a sine or cosine whose derivatives the solver must bound (hard). ``t2``
is a choice: the expression for the bound of an exponential, or from a given M (easy); which
derivative at which point serves as M, or the bound for a sine (medium); the least degree, listed,
or the bound where the derivatives grow toward the center (hard). No question asks which way the
estimate misses, which this bound cannot say.

``draw`` takes M from the way it builds the function. The solvers take derivatives of the printed
function numerically and search the interval for the largest size.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import e as math_e
from math import factorial, gcd
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    math,
    paragraph,
    plain_text,
    table,
)
from apcy.trainer.templates.bc._shared import decimal, typed, work
from apcy.trainer.templates.bc._u10 import apart, asked, known, templates, when_asked

SKILL = "bc-u10-lagrange"

FACTORIAL = "factorial"
MAXIMUM = "max-m"
DEGREE = "degree"

GIVEN = (
    r"For every \(x\) from \({low}\) to \({high}\), \(\left|f^{{({order})}}(x)\right| \le {m}\). "
    r"The Taylor polynomial of degree {degree} for \(f\) about \(x = {center}\) is used at "
    r"\(x = {point}\). "
)
BOUND_ASK = "What bound does the Lagrange error bound give for the error?"


def _four_places(value: Fraction) -> bool:
    """Whether ``decimal`` writes the value exactly: it keeps six significant digits."""
    return (value * 10000).denominator == 1 and abs(value) < 100


def _value(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    if _four_places(value):
        return decimal(value)
    return mathwrite.number(value)


def _bound(m: Fraction, h: Fraction, degree: int) -> Fraction:
    return m * h ** (degree + 1) / factorial(degree + 1)


def _short(value: Fraction) -> bool:
    return value > 0 and _four_places(value)


def _setup(rng: Random) -> tuple[int, Fraction, Fraction, Fraction]:
    """A degree, a center, the point and their distance."""
    degree = rng.randint(1, 4)
    center = Fraction(rng.choice((-2, -1, 0, 1, 2, 3)))
    h = Fraction(rng.choice(("0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "1", "2")))
    point = center + h * rng.choice((1, -1))
    return degree, center, point, h


def _given(degree: int, center: Fraction, point: Fraction, m: str, order: int | None = None) -> str:
    low, high = sorted((center, point))
    return GIVEN.format(
        low=_value(low),
        high=_value(high),
        order=order or degree + 1,
        m=m,
        degree=degree,
        center=_value(center),
        point=_value(point),
    )


# -- t1 easy ----------------------------------------------------------------


def _from_given(rng: Random) -> Draft:
    degree, center, point, h = _setup(rng)
    m = rng.choice((1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 24, 30, 36, 48, 60, 72, 90, 120))
    key = _bound(Fraction(m), h, degree)
    if not _short(key):
        raise Reject("no short decimal")
    mistakes = [
        (m * h ** (degree + 1) / factorial(degree), "The factorial is one too small.", FACTORIAL),
        (m * h**degree / factorial(degree), "That is the bound for one degree less.", DEGREE),
        (m * h ** (degree + 1), "The division by the factorial is missing.", FACTORIAL),
    ]
    return typed(
        [_given(degree, center, point, str(m)) + BOUND_ASK],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Take the largest size of the next derivative, the next power of the distance and the "
            "next factorial.",
            rf"\frac{{{m} \cdot ({_value(h)})^{{{degree + 1}}}}}{{{degree + 1}!}} = {decimal(key)}",
        ),
        identity=f"{degree} {center} {point} {m}",
    )


def _m_from_bound(rng: Random) -> Draft:
    degree, center, point, h = _setup(rng)
    m = rng.randint(1, 120)
    bound = _bound(Fraction(m), h, degree)
    if not _short(bound):
        raise Reject("no short decimal")
    mistakes = [
        (
            bound * factorial(degree) / h ** (degree + 1),
            "The factorial is one too small.",
            FACTORIAL,
        ),
        (bound * factorial(degree) / h**degree, "The degree used is one too small.", DEGREE),
        (bound / h ** (degree + 1), "The factorial was left out.", FACTORIAL),
    ]
    return typed(
        [
            rf"The Lagrange error bound for the Taylor polynomial of degree {degree} for \(f\) "
            rf"about \(x = {_value(center)}\), used at \(x = {_value(point)}\), is "
            rf"\({decimal(bound)}\). What greatest size of \(f^{{({degree + 1})}}\) was used?"
        ],
        m,
        [row for row in mistakes if row[0] != m and row[0].denominator < 100],
        work(
            "Set the bound equal to M times the power over the factorial and solve for M.",
            rf"M = \frac{{{decimal(bound)} \cdot {degree + 1}!}}"
            rf"{{({_value(h)})^{{{degree + 1}}}}} = {m}",
        ),
        identity=f"{degree} {center} {point} {m}",
    )


# -- t1 medium --------------------------------------------------------------


def _from_table(rng: Random) -> Draft:
    degree, center, point, h = _setup(rng)
    low, high = sorted((center, point))
    values = [rng.choice((1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 24, 30, 36, 48)) for _ in range(5)]
    if len(set(values)) < 4:
        raise Reject("too alike")
    m = values[degree]
    key = _bound(Fraction(m), h, degree)
    wrong = values[degree - 1]
    if not _short(key):
        raise Reject("no short decimal")
    mistakes = [
        (
            _bound(Fraction(wrong), h, degree),
            "M belongs to the derivative one past the degree.",
            MAXIMUM,
        ),
        (key * (degree + 1), "The factorial is one too small.", FACTORIAL),
        (wrong * h**degree / factorial(degree), "That is the bound for one degree less.", DEGREE),
    ]
    rows, seen = [], {key}
    for row in mistakes:
        if row[0] not in seen:
            rows.append(row)
            seen.add(row[0])
    return typed(
        [
            rf"The table gives the greatest size of each derivative of \(f\) for \(x\) from "
            rf"\({_value(low)}\) to \({_value(high)}\).",
            table(
                [r"\(k\)", r"Greatest \(\left|f^{(k)}(x)\right|\)"],
                [[str(k), str(value)] for k, value in enumerate(values, start=1)],
            ),
            rf"The Taylor polynomial of degree {degree} for \(f\) about \(x = {_value(center)}\) "
            rf"is used at \(x = {_value(point)}\). " + BOUND_ASK,
        ],
        key,
        rows,
        work(
            f"The bound uses derivative number {degree + 1}.",
            rf"\frac{{{m} \cdot ({_value(h)})^{{{degree + 1}}}}}{{{degree + 1}!}} = {decimal(key)}",
        ),
        identity=f"{degree} {center} {point} {values}",
    )


def _from_rule(rng: Random) -> Draft:
    degree, c = rng.randint(1, 5), rng.choice((2, 4, 5, 8, 10))
    center = Fraction(rng.choice((0, 1, 2, 3)))
    h = Fraction(rng.choice(("0.1", "0.2", "0.4", "0.5", "1", "2")))
    if h >= c:
        raise Reject("no smaller")
    point = center + h
    # |f^(k)| <= (k + 1)! / c^k, and with k = degree + 1 the factorials leave degree + 2.
    key = (degree + 2) * (h / c) ** (degree + 1)
    if not _short(key):
        raise Reject("no short decimal")
    mistakes = [
        ((degree + 1) * (h / c) ** degree, "That is the bound for one degree less.", DEGREE),
        (
            (h / c) ** (degree + 1),
            "The factorials do not cancel wholly: one factor is left.",
            FACTORIAL,
        ),
        (
            factorial(degree + 2) * (h / c) ** (degree + 1),
            "The factorial under the power was left out.",
            FACTORIAL,
        ),
    ]
    return typed(
        [
            rf"For every \(k\) and every \(x\) from \({_value(center)}\) to \({_value(point)}\), "
            r"the inequality below holds.",
            math(rf"\left|f^{{(k)}}(x)\right| \le \frac{{(k+1)!}}{{{c}^{{k}}}}", display=True),
            rf"The Taylor polynomial of degree {degree} for \(f\) about \(x = {_value(center)}\) "
            rf"is used at \(x = {_value(point)}\). " + BOUND_ASK,
        ],
        key,
        [row for row in mistakes if row[0] != key and row[0] < 1000],
        work(
            f"Here k is {degree + 1}, and the two factorials cancel except for one factor.",
            rf"\frac{{{degree + 2}!}}{{{c}^{{{degree + 1}}}}} \cdot "
            rf"\frac{{({_value(h)})^{{{degree + 1}}}}}{{{degree + 1}!}} = {decimal(key)}",
        ),
        identity=f"{degree} {c} {center} {h}",
    )


# -- t1 hard ----------------------------------------------------------------


def _least_degree(rng: Random) -> Draft:
    m = rng.choice((1, 2, 3, 4, 5, 6, 8, 10, 12))
    center = Fraction(rng.choice((0, 1, 2, 3)))
    h = Fraction(rng.choice(("0.2", "0.3", "0.4", "0.5", "0.8", "1", "1.5", "2")))
    tolerance = Fraction(1, rng.choice((100, 200, 500, 1000, 5000, 10**4, 10**5)))
    key = next(n for n in range(1, 30) if _bound(Fraction(m), h, n) < tolerance)
    if _bound(Fraction(m), h, key - 1) == tolerance:
        raise Reject("a bound equal to the tolerance")
    if not 3 <= key <= 9 or (key > 5 and h.numerator > 2):
        raise Reject("out of range, or a long power by hand")
    point = center + h
    mistakes = [
        (key + 1, "That is the order of the derivative, not the degree.", DEGREE),
        (key - 1, "At that degree the bound is not yet below the tolerance.", FACTORIAL),
    ]
    return typed(
        [
            rf"For every \(k\) and every \(x\) from \({_value(center)}\) to \({_value(point)}\), "
            rf"\(\left|f^{{(k)}}(x)\right| \le {m}\). The Taylor polynomial of degree \(n\) for "
            rf"\(f\) about \(x = {_value(center)}\) is used at \(x = {_value(point)}\). What is "
            rf"the least \(n\) for which the Lagrange error bound is less than "
            rf"\({_value(tolerance)}\)?"
        ],
        key,
        mistakes,
        work(
            "Try degrees in turn: M times the distance to the power n + 1, over n + 1 factorial.",
            rf"\frac{{{m} \cdot ({_value(h)})^{{{key + 1}}}}}{{{key + 1}!}} < {_value(tolerance)}",
        ),
        identity=f"{m} {center} {h} {tolerance}",
    )


def _sine_text(wave: str, k: Fraction, amplitude: int) -> str:
    inside = (
        "x"
        if k == 1
        else (f"{k.numerator}x" if k.denominator == 1 else rf"\frac{{x}}{{{k.denominator}}}")
    )
    lead = "" if amplitude == 1 else f"{amplitude} "
    return rf"f(x) = {lead}\{wave} \left({inside}\right)"


def _sine_bound(rng: Random) -> Draft:
    wave = rng.choice(("sin", "cos"))
    k = Fraction(rng.choice(("2", "3", "4", "5", "1/2", "1/4", "1", "10")))
    amplitude = rng.choice((1, 2, 3, 4, 5, 6, 8, 10, 12, 24))
    degree = rng.randint(1, 4)
    h = Fraction(rng.choice(("0.1", "0.2", "0.3", "0.4", "0.5", "1", "2")))
    m = amplitude * k ** (degree + 1)
    key = _bound(m, h, degree)
    if not _short(key):
        raise Reject("no short decimal")
    mistakes = [
        (
            _bound(Fraction(amplitude), h, degree),
            "Each derivative brings out the factor inside.",
            MAXIMUM,
        ),
        (
            _bound(amplitude * k**degree, h, degree),
            "One factor from the chain rule is missing.",
            MAXIMUM,
        ),
        (key * (degree + 1), "The factorial is one too small.", FACTORIAL),
    ]
    rows, seen = [], {key}
    for row in mistakes:
        if row[0] not in seen and row[0].denominator < 10**6:
            rows.append(row)
            seen.add(row[0])
    return typed(
        [
            math(_sine_text(wave, k, amplitude), display=True),
            rf"The Maclaurin polynomial of degree {degree} for \(f\) is used at "
            rf"\(x = {_value(h)}\). What is the Lagrange error bound, if M is the greatest size "
            rf"that \(f^{{({degree + 1})}}\) takes anywhere?",
        ],
        key,
        rows,
        work(
            "The derivatives of this sine or cosine grow by the factor inside, and their greatest "
            "size is that factor's power times the number in front.",
            rf"M = {mathwrite.number(m)}, \quad \frac{{M ({_value(h)})^{{{degree + 1}}}}}"
            rf"{{{degree + 1}!}} = {decimal(key)}",
        ),
        identity=f"{wave} {k} {amplitude} {degree} {h}",
    )


# -- t2 easy ----------------------------------------------------------------

EXPONENTIALS = (
    (r"e^{x}", "x", Fraction(1)),
    (r"e^{-x}", "-x", Fraction(-1)),
    (r"e^{2x}", "2x", Fraction(2)),
    (r"e^{3x}", "3x", Fraction(3)),
    (r"e^{-2x}", "-2x", Fraction(-2)),
    (r"e^{\frac{x}{2}}", r"\frac{x}{2}", Fraction(1, 2)),
)


def _expression(m: str, h: Fraction, power: int, under: str) -> str:
    """The bound left unworked."""
    top = rf"({_value(h)})^{{{power}}}"
    return rf"\dfrac{{{m} {top}}}{{{under}}}" if m else rf"\dfrac{{{top}}}{{{under}}}"


def _which_exponential(rng: Random) -> Draft:
    text, _, k = rng.choice(EXPONENTIALS)
    degree, center, point, h = _setup(rng)
    if h == 1:
        raise Reject("the power hides")
    order = degree + 1

    def magnitude(at: Fraction) -> str:
        exponent = _value(k * at)
        base = "e" if k * at == 1 else "1" if k * at == 0 else rf"e^{{{exponent}}}"
        if abs(k) == 1:
            return rf"{base} \cdot " if base != "1" else ""
        lead = rf"\left({mathwrite.number(abs(k))}\right)^{{{order}}}"
        return lead + (rf" \cdot {base} \cdot " if base != "1" else r" \cdot ")

    # The derivative's size is largest at the end where k x is largest.
    best, other = (center, point) if k * center > k * point else (point, center)
    wrong = rng.choice((degree, degree + 2))
    # The wrong point gives a smaller M (the other end) or a larger one (past the best end).
    off = other if rng.random() < 0.5 else 2 * best - other
    options = []
    for at in (best, off):
        for under in (order, wrong):
            right = at == best and under == order
            trap = None
            if not right:
                trap = MAXIMUM if at != best else FACTORIAL
            options.append(
                Option(
                    math(rf"\dfrac{{{magnitude(at)}({_value(h)})^{{{order}}}}}{{{under}!}}"),
                    "M is the derivative's size where it is largest, over the factorial of its "
                    "order."
                    if right
                    else (
                        "M is the largest size between the center and the point, and no other."
                        if at != best
                        else "The factorial is that of the derivative's order."
                    ),
                    right,
                    trap,
                )
            )
    sizes = sorted(
        abs(k) ** order * math_e ** float(k * at) / factorial(under)
        for at in (best, off)
        for under in (order, wrong)
    )
    if any(b < a * 1.001 for a, b in zip(sizes, sizes[1:])):
        raise Reject("two options of one size")
    return Draft(
        stem=[
            math(f"f(x) = {text}", display=True),
            paragraph(
                rf"The Taylor polynomial of degree {degree} for \(f\) about "
                rf"\(x = {_value(center)}\) is used at \(x = {_value(point)}\). Which expression "
                "is the Lagrange error bound, with the least M on the interval between them?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                rf"\(\left|f^{{({order})}}(x)\right|\) is largest at \(x = {_value(best)}\). The "
                rf"distance is {_value(h)}, raised to the power {order}, over {order}!."
            )
        ],
        identity=f"{text} {degree} {center} {point} {wrong} {off}",
    )


def _which_form(rng: Random) -> Draft:
    degree, center, point, h = _setup(rng)
    if h == 1 or degree < 2:
        raise Reject("the power hides")
    order = degree + 1
    slip = rng.choice((degree, degree + 2))
    bounds = dict(zip((degree, order, degree + 2), rng.sample(range(2, 31), 3)))
    apart([_bound(Fraction(bounds[d]), h, p - 1) for d in (order, slip) for p in (order, slip)])
    low, high = sorted((center, point))
    options = []
    for derivative in (order, slip):
        for power in (order, slip):
            right = derivative == order and power == order
            trap = None
            if not right:
                trap = MAXIMUM if derivative != order else DEGREE
            options.append(
                Option(
                    math(_expression(rf"{bounds[derivative]} \cdot ", h, power, f"{power}!")),
                    "M, the power and the factorial all belong to the degree plus 1."
                    if right
                    else "M, the power and the factorial must all belong to the degree plus 1.",
                    right,
                    trap,
                )
            )
    return Draft(
        stem=[
            paragraph(
                rf"The table gives a bound for each derivative of \(f\) for \(x\) from "
                rf"\({_value(low)}\) to \({_value(high)}\)."
            ),
            table(
                [r"\(k\)", r"Bound for \(\left|f^{(k)}(x)\right|\)"],
                [[str(k), str(value)] for k, value in bounds.items()],
            ),
            paragraph(
                rf"The Taylor polynomial of degree {degree} for \(f\) about "
                rf"\(x = {_value(center)}\) is used at \(x = {_value(point)}\). Which "
                "expression is the Lagrange error bound?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            f"Everything in the bound belongs to derivative number {order}.",
            _expression(rf"{bounds[order]} \cdot ", h, order, f"{order}!"),
        ),
        identity=f"{degree} {center} {point} {bounds} {slip}",
    )


# -- t2 medium --------------------------------------------------------------


def _which_m(rng: Random) -> Draft:
    degree = rng.randint(1, 5)
    low = rng.randint(-2, 3)
    center, point = rng.sample(range(low, low + 5), 2)
    end = rng.randint(max(center, point), low + 6)
    start = rng.randint(low - 2, min(center, point))
    rising = rng.random() < 0.5
    order = degree + 1
    near, far = sorted((center, point))
    best, other = (far, near) if rising else (near, far)
    slip = rng.choice((degree, degree + 2))
    options = []
    for derivative in (order, slip):
        for at in (best, other):
            right = derivative == order and at == best
            trap = None
            if not right:
                trap = DEGREE if derivative != order else MAXIMUM
            options.append(
                Option(
                    paragraph(rf"The value \(\left|f^{{({derivative})}}({at})\right|\)"),
                    "It is the largest size of the right derivative between the center and the "
                    "point."
                    if right
                    else (
                        "The bound takes the derivative one past the degree."
                        if derivative != order
                        else "The derivative is larger at the other end of the interval used."
                    ),
                    right,
                    trap,
                )
            )
    word = "increasing" if rising else "decreasing"
    return Draft(
        stem=[
            paragraph(
                rf"On the interval from \({start}\) to \({end}\), \(f^{{({order})}}\) is positive "
                rf"and {word}. The Taylor polynomial of degree {degree} for \(f\) about "
                rf"\(x = {center}\) is used at \(x = {point}\). Which is the least value that may "
                "be used as M in the Lagrange error bound?"
            )
        ],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                rf"Only the values between the center and the point matter, from {near} to {far}. "
                rf"A positive {word} derivative is largest at \(x = {best}\)."
            )
        ],
        identity=f"{degree} {center} {point} {start} {end} {rising} {slip}",
    )


def _which_sine(rng: Random) -> Draft:
    wave = rng.choice(("sin", "cos"))
    k = rng.choice((2, 3, 4, 5))
    degree = rng.randint(2, 4)
    h = Fraction(rng.choice(("0.1", "0.2", "0.3", "0.4", "0.5", "2")))
    order = degree + 1
    m_slip = rng.choice((degree, degree + 2))
    power_slip = rng.choice((degree, degree + 2))
    sizes = {
        Fraction(k**m, factorial(p)) * h**p for m in (order, m_slip) for p in (order, power_slip)
    }
    if len(sizes) != 4:
        raise Reject("two options of one size")
    options = []
    for m_power in (order, m_slip):
        for power in (order, power_slip):
            right = m_power == order and power == order
            trap = None
            if not right:
                trap = MAXIMUM if m_power != order else DEGREE
            options.append(
                Option(
                    math(_expression(rf"{k**m_power} \cdot ", h, power, f"{power}!")),
                    "M is the factor inside to the order of the derivative, and the power and "
                    "factorial take that order."
                    if right
                    else (
                        "M grows by the factor inside at each derivative: count them."
                        if m_power != order
                        else "The power and the factorial take the degree plus 1."
                    ),
                    right,
                    trap,
                )
            )
    return Draft(
        stem=[
            math(_sine_text(wave, Fraction(k), 1), display=True),
            paragraph(
                rf"The Maclaurin polynomial of degree {degree} for \(f\) is used at "
                rf"\(x = {_value(h)}\). Which expression is the Lagrange error bound, with M the "
                rf"greatest size that \(f^{{({order})}}\) takes anywhere?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            rf"The derivative of order {order} is {k} to that power times a sine or cosine.",
            _expression(rf"{k**order} \cdot ", h, order, f"{order}!"),
        ),
        identity=f"{wave} {k} {degree} {h} {m_slip} {power_slip}",
    )


# -- t2 hard ----------------------------------------------------------------


def _listed_degree(rng: Random) -> Draft:
    m = rng.randint(1, 40)
    h = Fraction(rng.choice(("0.5", "0.8", "1", "1.5", "2", "2.5", "3")))
    tolerance = Fraction(1, rng.choice((10, 20, 50, 100, 200, 500, 1000, 5000, 10**4, 10**5)))
    key = next(n for n in range(1, 40) if _bound(Fraction(m), h, n) < tolerance)
    if _bound(Fraction(m), h, key - 1) == tolerance:
        raise Reject("a bound equal to the tolerance")
    if not 4 <= key <= 12:
        raise Reject("out of range")
    below = rng.choice((1, 2, 3))
    values = [key - i for i in range(below, 0, -1)] + [key + i for i in range(4 - below)]
    options = []
    for value in values:
        if value < key:
            why = "At that degree the bound is still too large."
        else:
            why = (
                "It is the first degree whose bound is small enough."
                if value == key
                else "It works, but a lower degree does too."
            )
        options.append(
            Option(math(str(value)), why, value == key, None if value == key else DEGREE)
        )
    return Draft(
        stem=[
            paragraph(
                rf"Every derivative of \(f\) has size at most \({m}\) for every \(x\) from 0 to "
                rf"\({_value(h)}\). The Maclaurin polynomial of degree \(n\) is used at "
                rf"\(x = {_value(h)}\). Which is the least of these values of n for which the "
                rf"Lagrange error bound is less than \({_value(tolerance)}\)?"
            )
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "Compare the bound with the tolerance degree by degree.",
            rf"\frac{{{m} \cdot ({_value(h)})^{{{key + 1}}}}}{{{key + 1}!}} < {_value(tolerance)}",
        ),
        identity=f"{m} {h} {tolerance} {below}",
    )


def _which_growing(rng: Random) -> Draft:
    """ln x or 1/x, whose derivatives are largest at the left end."""
    look = rng.choice(("ln", "over"))
    degree = rng.randint(1, 4)
    center = rng.randint(3, 8)
    step = rng.randint(2, center - 1)
    side = rng.choice((1, -1))
    point = center + side * step
    low = min(center, point)
    far = max(center, point)
    # The wrong point is the other end, or one short of the interval.
    off = far if rng.random() < 0.5 else low - step
    order = degree + 1
    # Every fraction offered is in lowest terms.
    if off < 2 or low < 2 or gcd(step, low) > 1 or gcd(step, order) > 1 or gcd(step, off) > 1:
        raise Reject("reduces")
    # For ln x the factorials leave one over the order, so the bound is over order * x^order;
    # for 1/x they cancel wholly and it is over x^(order + 1). Both forms are offered for either
    # function, so only the function says which is meant.
    forms = {"ln": (rf"{order} \cdot ", order), "over": ("", order + 1)}
    if len({order * low**order, low ** (order + 1), order * off**order, off ** (order + 1)}) < 4:
        raise Reject("two options of one size")
    options = []
    for at in (low, off):
        for name, (lead, power) in forms.items():
            right = at == low and name == look
            trap = None
            if not right:
                trap = MAXIMUM if at != low else FACTORIAL
            options.append(
                Option(
                    math(rf"\dfrac{{{step}^{{{order}}}}}{{{lead}{at}^{{{power}}}}}"),
                    "M is taken at the left end, where the derivative is largest."
                    if right
                    else (
                        "M is the largest size between the center and the point, and no other."
                        if at != low
                        else "Work out this function's derivative and cancel the factorials again."
                    ),
                    right,
                    trap,
                )
            )
    text = r"\ln x" if look == "ln" else r"\frac{1}{x}"
    return Draft(
        stem=[
            math(f"f(x) = {text}", display=True),
            paragraph(
                rf"The Taylor polynomial of degree {degree} for \(f\) about \(x = {center}\) is "
                rf"used at \(x = {point}\). Which expression is the Lagrange error bound, with the "
                "least M on the interval between them?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                rf"The size of \(f^{{({order})}}\) falls as x grows, so M is taken at "
                rf"\(x = {low}\). Then the factorials cancel as far as they go."
            )
        ],
        identity=f"{look} {degree} {center} {point} {off}",
    )


# -- solvers ------------------------------------------------------------------


def _number(tex: str) -> Fraction:
    return mathread.read_expr(tex).exact()


def _rounded(value) -> Fraction:
    return Fraction(mpmath.nstr(value, 40)).limit_denominator(10**8)


def _real(value: Fraction):
    return mpmath.mpf(value.numerator) / value.denominator


def _lagrange(m, h: Fraction, degree: int):
    return m * _real(h) ** (degree + 1) / mpmath.factorial(degree + 1)


def _function(q: Printed):
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    expr = mathread.read_expr(tex.removeprefix("f(x) = "))
    return lambda x: expr(x=x)


def _amplitude(function, order: int):
    """The largest size of a derivative of a sine or cosine wave, from three derivatives at one
    point: with u'' = -w^2 u the largest size of u is the root of u^2 + (u'/w)^2."""
    at = mpmath.mpf("0.3")
    value, slope, bend = (mpmath.diff(function, at, order + i) for i in range(3))
    return mpmath.sqrt(value**2 + slope**2 / (-bend / value))


def _largest(function, order: int, low, high):
    """The largest size of a derivative, sampled over the interval, ends included."""
    return max(abs(mpmath.diff(function, low + (high - low) * i / 8, order)) for i in range(9))


def _words(q: Printed) -> str:
    return " ".join(plain_text([b]) for b in q.stem if b["type"] == "paragraph")


def _degree_and_points(said: str) -> tuple[int, Fraction, Fraction]:
    degree = int(re.search(r"of degree (\d+)", said)[1])
    center = _number(re.search(r"about \\\(x = (.*?)\\\)", said)[1])
    point = _number(re.search(r"used at \\\(x = (.*?)\\\)", said)[1])
    return degree, center, point


_AT = r"The Taylor polynomial of degree # for \(f\) about \(x = #\) is used at \(x = #\). "
_EVERY = r"For every \(k\) and every \(x\) from \(#\) to \(#\), "
_SIZE = r"\(\left|f^{(k)}(x)\right| \le #\). "
_MACLAURIN = r"The Maclaurin polynomial of degree # for \(f\) is used at \(x = #\). "
_WHICH = "Which expression is the Lagrange error bound"
_TYPED_ASKS = (
    r"For every \(x\) from \(#\) to \(#\), \(\left|f^{(#)}(x)\right| \le #\). " + _AT + BOUND_ASK,
    r"The Lagrange error bound for the Taylor polynomial of degree # for \(f\) about \(x = #\), "
    r"used at \(x = #\), is \(#\). What greatest size of \(f^{(#)}\) was used?",
    r"The table gives the greatest size of each derivative of \(f\) for \(x\) from \(#\) to "
    r"\(#\). " + _AT + BOUND_ASK,
    _EVERY + "the inequality below holds. " + _AT + BOUND_ASK,
    _EVERY + _SIZE + r"The Taylor polynomial of degree \(n\) for \(f\) about \(x = #\) is used "
    r"at \(x = #\). What is the least \(n\) for which the Lagrange error bound is less than "
    r"\(#\)?",
    _MACLAURIN + r"What is the Lagrange error bound, if M is the greatest size that "
    r"\(f^{(#)}\) takes anywhere?",
)
_CHOICE_ASKS = (
    _AT + _WHICH + ", with the least M on the interval between them?",
    r"The table gives a bound for each derivative of \(f\) for \(x\) from \(#\) to \(#\). "
    + _AT
    + _WHICH
    + "?",
    *(
        r"On the interval from \(#\) to \(#\), \(f^{(#)}\) is positive and "
        + way
        + ". "
        + _AT
        + "Which is the least value that may be used as M in the Lagrange error bound?"
        for way in ("increasing", "decreasing")
    ),
    _MACLAURIN + _WHICH + r", with M the greatest size that \(f^{(#)}\) takes anywhere?",
    r"Every derivative of \(f\) has size at most \(#\) for every \(x\) from 0 to \(#\). The "
    r"Maclaurin polynomial of degree \(n\) is used at \(x = #\). Which is the least of these "
    r"values of n for which the Lagrange error bound is less than \(#\)?",
)


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    said = known(q, _TYPED_ASKS)
    with mpmath.workdps(50):
        if said.startswith("The Lagrange error bound for"):
            degree, center, point = _degree_and_points(said)
            bound = _number(re.search(r"is \\\(([\d.]+)\\\)\. What greatest size", said)[1])
            return _rounded(_real(bound) / _lagrange(1, abs(point - center), degree))
        if said.startswith("The table gives"):
            degree, center, point = _degree_and_points(said)
            (block,) = [b for b in q.stem if b["type"] == "table"]
            values = {int(row[0]): int(row[1]) for row in block["rows"]}
            return _rounded(_lagrange(values[degree + 1], abs(point - center), degree))
        if "the inequality below holds" in said:
            degree, center, point = _degree_and_points(said)
            (tex,) = [b["tex"] for b in q.stem if b["type"] == "math-display"]
            rule = mathread.read_expr(tex.split(r"\le ", 1)[1])
            return _rounded(_lagrange(rule(k=degree + 1), abs(point - center), degree))
        if r"of degree \(n\)" in said:
            m = int(re.search(r"\\right\| \\le (\d+)\\\)", said)[1])
            center = _number(re.search(r"about \\\(x = (.*?)\\\)", said)[1])
            point = _number(re.search(r"used at \\\(x = (.*?)\\\)", said)[1])
            tolerance = _number(re.search(r"less than \\\((.*?)\\\)\?", said)[1])
            h = abs(point - center)
            return Fraction(next(n for n in range(1, 40) if _lagrange(m, h, n) < _real(tolerance)))
        if "takes anywhere" in said:
            degree = int(re.search(r"of degree (\d+)", said)[1])
            point = _number(re.search(r"used at \\\(x = (.*?)\\\)", said)[1])
            function = _function(q)
            m = _amplitude(function, degree + 1)
            return _rounded(mpmath.mpf(mpmath.nstr(_lagrange(m, abs(point), degree), 20)))
        if "greatest size" not in said and said.endswith(BOUND_ASK):
            degree, center, point = _degree_and_points(said)
            m = int(re.search(r"\\right\| \\le (\d+)\\\)", said)[1])
            return _rounded(_lagrange(m, abs(point - center), degree))
    raise ValueError("a question this does not know")


def _values_of(q: Printed) -> dict:
    return {
        i: mathread.read_expr(block["tex"].replace(r"\dfrac", r"\frac"))()
        for i, (block,) in q.options
    }


def _matching(q: Printed, size) -> list[str]:
    return [
        i for i, value in _values_of(q).items() if abs(value - size) < size * mpmath.mpf("1e-12")
    ]


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    said = known(q, _CHOICE_ASKS)
    with mpmath.workdps(60):
        if "least of these values of n" in said:
            m = int(re.search(r"at most \\\((\d+)\\\)", said)[1])
            point = _number(re.search(r"used at \\\(x = (.*?)\\\)", said)[1])
            tolerance = _number(re.search(r"less than \\\((.*?)\\\)\?", said)[1])
            counts = {i: int(block["tex"]) for i, (block,) in q.options}
            enough = [
                i for i, n in counts.items() if _lagrange(m, abs(point), n) < _real(tolerance)
            ]
            return [min(enough, key=counts.get)]
        degree = int(re.search(r"of degree (\d+)", said)[1])
        point = _number(re.search(r"used at \\\(x = (.*?)\\\)", said)[1])
        if "Which is the least value that may be used as M" in said:
            start = int(re.search(r"from \\\((-?\d+)\\\) to", said)[1])
            center = _number(re.search(r"about \\\(x = (.*?)\\\)", said)[1])
            rising = "and increasing" in said

            # A positive derivative with the stated direction, sampled between center and point.
            def sample(x):
                return mpmath.exp(x - start if rising else start - x)

            used = [center + (point - center) * Fraction(i, 8) for i in range(9)]
            best = max(used, key=lambda x: sample(_real(x)))
            wanted = rf"The value \(\left|f^{{({degree + 1})}}({best})\right|\)"
            return [i for i, content in q.options if plain_text(content) == wanted]
        if "takes anywhere" in said:
            m = _amplitude(_function(q), degree + 1)
            return _matching(q, _lagrange(m, abs(point), degree))
        center = _number(re.search(r"about \\\(x = (.*?)\\\)", said)[1])
        h = abs(point - center)
        if said.startswith("The table gives a bound"):
            (block,) = [b for b in q.stem if b["type"] == "table"]
            m = {int(row[0]): int(row[1]) for row in block["rows"]}[degree + 1]
            return _matching(q, _lagrange(m, h, degree))
        low, high = sorted((_real(center), _real(point)))
        m = _largest(_function(q), degree + 1, low, high)
        size = _lagrange(m, h, degree)
        return [
            i for i, value in _values_of(q).items() if abs(value - size) < size * mpmath.mpf("1e-9")
        ]


TYPED = {
    "easy": (_from_given, _m_from_bound),
    "medium": (_from_table, _from_rule),
    "hard": (_least_degree, _sine_bound),
}
CHOICE = {
    "easy": (_which_exponential, _which_form),
    "medium": (_which_m, _which_sine),
    "hard": (_listed_degree, _which_growing),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 60, "medium": 90, "hard": 120},
    places=4,
)


# -- the hand-written questions ------------------------------------------------


def _picked(q, true: dict[str, bool]) -> str:
    """The one option whose statement holds, each option found by its own words."""
    stated = {identifier: plain_text(content) for identifier, content in q.options.items()}
    if set(stated.values()) != set(true):
        raise ValueError("options this check does not know")
    (only,) = [identifier for identifier, said in stated.items() if true[said]]
    return only


def _s01(q) -> str:
    # e^-x and e^x about 0, degree 1, at 1: where the mean value point's size is largest differs.
    with mpmath.workdps(30):
        holds = {}
        for name, f in (("down", lambda x: mpmath.exp(-x)), ("up", mpmath.exp)):
            sizes = [abs(mpmath.diff(f, mpmath.mpf(i) / 8, 2)) for i in range(9)]
            error = abs(f(1) - f(0) - mpmath.diff(f, 0))
            holds[name] = (
                max(sizes) / 2 >= error,
                sizes.index(max(sizes)) == 8,
                sizes[0] == 0,
                sizes[0] / 2 >= error,
            )
    covers = all(h[0] for h in holds.values())
    at_b = all(h[1] for h in holds.values())
    zero = all(h[2] for h in holds.values())
    at_a_is_enough = all(h[3] for h in holds.values())
    return _picked(
        q,
        {
            r"The error depends on \(f^{(n+1)}\) at an unknown point between \(a\) and \(b\).": (
                covers and not at_a_is_enough
            ),
            r"The derivative is always largest at \(b\).": at_b,
            r"At \(x = a\) the derivative of order \(n+1\) is 0.": zero,
            r"The value at \(a\) already belongs to the term of degree \(n\).": False,
        },
    )


def _s02(q) -> Fraction:
    """From the points the description of the graph lists."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    points = [
        (Fraction(x), Fraction(y))
        for x, y in re.findall(r"\(([\d.]+), ([\d.]+)\)", figure["long_description"])
    ]
    said = _words(q)
    degree = {"first": 1, "second": 2, "third": 3}[re.search(r"The (\w+)-degree", said)[1]]
    at = _number(re.search(r"used at \\\(x = (.*?)\\\)", said)[1])
    largest = max(y for x, y in points if x <= at)
    return largest * at ** (degree + 1) / factorial(degree + 1)


def _s03(q) -> str:
    function = _function(q)
    degree = {"first": 1, "second": 2, "third": 3, "fourth": 4}[
        re.search(r"the (\w+)-degree", _words(q))[1]
    ]
    with mpmath.workdps(40):
        least = _amplitude(function, degree + 1)
        right = [
            identifier
            for identifier, content in q.options.items()
            if int(re.fullmatch(r"\\\(M = (\d+)\\\)", plain_text(content))[1])
            >= least * (1 - 1e-12)
        ]
    (only,) = right
    return only


def _s04(q) -> int:
    said = _words(q)
    m = int(re.search(r"With \\\(M = (\d+)\\\)", said)[1])
    at = _number(re.search(r"bound at \\\(x = (.*?)\\\)", said)[1])
    tolerance = _number(re.search(r"less than \\\((.*?)\\\)\?", said)[1])
    with mpmath.workdps(30):
        if max(mpmath.exp(at.numerator), 1) > m:
            raise ValueError("M does not bound the derivatives")
        return next(n for n in range(1, 30) if _lagrange(m, at, n) < _real(tolerance))


def _s05(q) -> str:
    said = _words(q)
    bounds = re.findall(r"\\le (\d+)\\\) for \\\(0 \\le x \\le (\d+)\\\)", said)
    at = int(re.search(r"used at \\\(x = (\d+)\\\)", said)[1])
    degree = int(re.search(r"\\\(P_\{(\d+)\}\\\)", said)[1])
    # A bound serves when its interval holds the one used.
    m = min(int(size) for size, end in bounds if int(end) >= at)
    with mpmath.workdps(30):
        least = _lagrange(m, Fraction(at), degree)
        right = []
        for identifier, content in q.options.items():
            tex = plain_text(content)[2:-2].replace(r"\dfrac", r"\frac")
            if abs(mathread.read_expr(tex)() - least) < mpmath.mpf("1e-20"):
                right.append(identifier)
    (only,) = right
    return only


def _s06(q) -> Fraction:
    said = _words(q)
    text = re.search(r"for \\\(f\(x\) = (.*?)\\\) about", said)[1]
    expr = mathread.read_expr(text)
    center = _number(re.search(r"about \\\(x = (.*?)\\\)", said)[1])
    point = _number(re.search(r"used at \\\(x = (.*?)\\\)", said)[1])
    degree = {"first": 1, "second": 2, "third": 3}[re.search(r"The (\w+)-degree", said)[1]]
    low, high = sorted((_real(center), _real(point)))
    with mpmath.workdps(60):
        m = _largest(lambda x: expr(x=x), degree + 1, low, high)
        return _rounded(_lagrange(m, abs(point - center), degree))


CHECKS = {
    "s01": when_asked(
        r"In the Lagrange error bound for \\\(P_\{n\}\\\) about \\\(x = a\\\), used at "
        r"\\\(x = b\\\), why is \\\(M\\\) taken as the greatest size of \\\(f\^\{\(n\+1\)\}\\\) "
        r"from \\\(a\\\) to \\\(b\\\), not just its size at \\\(a\\\)\?",
        _s01,
    ),
    "s02": when_asked(
        r"The graph shows \\\(\\left\|f'''\(x\)\\right\|\\\)\. The \w+-degree Maclaurin "
        r"polynomial for \\\(f\\\) is used at \\\(x = \d+\\\)\. What is the least bound that the "
        r"Lagrange error bound gives, using the graph\?",
        _s02,
    ),
    "s03": when_asked(
        r"Which of these is a value of \\\(M\\\) that is valid for the Lagrange bound of the "
        r"\w+-degree Maclaurin polynomial of \\\(f\\\) at every \\\(x\\\)\?",
        _s03,
    ),
    "s04": when_asked(
        r"\\\(P_\{n\}\\\) is the Maclaurin polynomial of degree \\\(n\\\) for \\\(e\^\{x\}\\\)\. "
        r"On the interval from 0 to \d+ every derivative of \\\(e\^\{x\}\\\) is less than \d+\. "
        r"With \\\(M = \d+\\\), what is the least \\\(n\\\) for which the Lagrange error bound at "
        r"\\\(x = \d+\\\) is less than \\\([\d.]+\\\)\?",
        _s04,
    ),
    "s05": when_asked(
        r"\\\(\\left\|f'''\(x\)\\right\| \\le \d+\\\) for \\\(0 \\le x \\le \d+\\\), and "
        r"\\\(\\left\|f'''\(x\)\\right\| \\le \d+\\\) for \\\(0 \\le x \\le \d+\\\)\. "
        r"\\\(P_\{\d+\}\\\) about \\\(x = 0\\\) is used at \\\(x = \d+\\\)\. Which is the least "
        r"bound that the Lagrange error bound gives\?",
        _s05,
    ),
    "s06": when_asked(
        r"The \w+-degree Taylor polynomial for \\\(f\(x\) = .*?\\\) about \\\(x = \d+\\\) is used "
        r"at \\\(x = \d+\\\)\. What is the least bound that the Lagrange error bound gives\? "
        r"Give an exact fraction\.",
        _s06,
    ),
}


def _s07(q) -> Fraction:
    said = plain_text(q.stem)
    most = int(re.search(r"\\le (\d+)", said)[1])
    point = Fraction(re.search(r"used at \\\(x = ([\d.]+)\\\)", said)[1])
    degree = {"first": 1, "second": 2, "third": 3}[re.search(r"The (\w+)-degree", said)[1]]
    assert re.search(rf"\\left\|f{chr(39) * (degree + 1)}\(x\)", said)
    product = Fraction(1)
    for step in range(1, degree + 2):
        product *= point / step
    return most * product


CHECKS["s07"] = when_asked(
    r"\\\(\\left\|f''\(x\)\\right\| \\le \d+\\\) for every \\\(x\\\)\. The \w+-degree Maclaurin "
    r"polynomial for \\\(f\\\) is used at \\\(x = [\d.]+\\\)\. What bound does the Lagrange "
    r"error bound give for the error\?",
    _s07,
)


def _s08(q) -> str:
    degree = int(re.search(r"of degree (\d+)", plain_text(q.stem))[1])
    names = ["zeroth", "first", "second", "third", "fourth", "fifth", "sixth", "seventh"]
    (one,) = [
        identifier
        for identifier, content in q.options.items()
        if plain_text(content) == f"The {names[degree + 1]}"
    ]
    return one


CHECKS["s08"] = when_asked(
    r"The Taylor polynomial of degree \d+ for \\\(f\\\) is used to estimate \\\(f\(x\)\\\)\. "
    r"In the Lagrange error bound, \\\(M\\\) is a bound for which derivative of \\\(f\\\)\?",
    _s08,
)
