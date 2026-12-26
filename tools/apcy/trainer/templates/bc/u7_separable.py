r"""Variants for Calculus BC, ``bc-u7-separable``.

``t1`` chooses a particular solution: x over y or a multiple of y (easy), y squared or y times a
wave (medium), a right side that must be factored or the square of a gap (hard). ``t2``: a
value of a solution, typed (easy), an implicit solution, a general one or a value that takes a
logarithm or an exponential, typed to three places (medium), the sign after ln of an absolute
value, or a shifted general solution (hard).

``draw`` separates and integrates. ``solve`` separates nothing: it tries each printed function in
the printed equation and at the printed point, and integrates a typed value numerically.
"""

from __future__ import annotations

import re
from dataclasses import replace
from fractions import Fraction
from math import exp, log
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
from apcy.trainer.templates.bc._shared import decimal, nonzero, typed, work
from apcy.trainer.templates.bc._u6 import (
    by_level,
    graph_area,
    joined,
    options,
    read_graph,
    scaled,
    two_by_two,
    value_typed,
    when_asked,
)
from apcy.trainer.templates.bc._u7 import function_of, near, rate_of, solves

SKILL = "bc-u7-separable"
AUTHOR = "sonnet-5.6"

CONSTANT = "constant-place"
SEPARATE = "bad-separation"
SIGN = "branch-sign"

SOLUTION = "Which is the solution?"
GENERAL = "Which is the general solution?"
IMPLICIT = "Which equation does the solution satisfy?"
VALUE = "What is this value?"
DECIMAL = "What is this value? Give a decimal to three places."


def _ode(right: str) -> str:
    return rf"\frac{{dy}}{{dx}} = {right}"


def _start(value: int, at: int = 0) -> str:
    return rf"y({at}) = {value}"


def _given(right: str, value=None, at: int = 0, ask: str = SOLUTION) -> list:
    stem = [math(_ode(right), display=True)]
    if value is not None:
        stem.append(paragraph(rf"The solution has \({_start(value, at)}\)."))
    return [*stem, paragraph(ask)]


def _finish(stem: list, key: str, wrong: list, words: str) -> Draft:
    given = "" if stem[-1]["text"] == GENERAL else " and the given value"
    return options(
        stem,
        key,
        wrong,
        f"It satisfies the equation{given}.",
        work(words, key),
    )


def _exp(exponent: str) -> str:
    return f"e^{{{exponent}}}"


def _times(front: int, factor: str) -> str:
    """front times a factor that is a power of e."""
    if front == 1:
        return factor
    if front == -1:
        return f"-{factor}"
    return f"{front}{factor}"


# -- t1 easy ----------------------------------------------------------------


def _x_over_y(rng: Random) -> Draft:
    k, b = 2 * nonzero(rng, -3, 3), nonzero(rng, -7, 7)
    other = k // 2 if rng.random() < 0.5 else 2 * k

    def form(sign: int, factor: int) -> str:
        head = "-" if sign < 0 else ""
        inside = joined(mathwrite.term(factor, "x^{2}"), str(b * b))
        return rf"y = {head}\sqrt{{{inside}}}"

    sign = 1 if b > 0 else -1
    key, wrong = two_by_two(
        form,
        (sign, -sign, f"The branch must give y = {b}, so its sign is that of {b}.", SIGN),
        (k, other, "Both antiderivatives have a half, and it cancels.", SEPARATE),
    )
    stem = _given(rf"\frac{{{mathwrite.term(k, 'x')}}}{{y}}", b)
    return _finish(stem, key, wrong, "Separate: y dy = kx dx, then use the point.")


def _multiple_of_y(rng: Random) -> Draft:
    n, b = rng.choice((2, 3, 4, 5)), nonzero(rng, -9, 9)
    sign = rng.choice((1, -1))
    k, turned = Fraction(sign * n), Fraction(sign, n)
    if rng.random() < 0.5:
        k, turned = turned, k

    def form(front: int, factor: Fraction) -> str:
        return rf"y = {_times(front, _exp(scaled(factor, 'x')))}"

    key, wrong = two_by_two(
        form,
        (b, -b, f"At x = 0 the formula must give {b}, sign included.", SIGN),
        (k, turned, rf"ln of y grows at the rate \({mathwrite.number(k)}\).", SEPARATE),
    )
    stem = _given(scaled(k, "y"), b)
    return _finish(stem, key, wrong, "Separate: dy over y = k dx.")


# -- t1 medium --------------------------------------------------------------


def _y_squared(rng: Random) -> Draft:
    half, n = nonzero(rng, -4, 4), rng.choice((2, 3, 4, 5, 6, 7)) * rng.choice((1, -1))
    # The start is n or 1 over n, so the constant is as often whole as not.
    b = Fraction(n) if rng.random() < 0.5 else Fraction(1, n)

    def form(sign: int, constant: Fraction) -> str:
        rows = [(constant, mathwrite.number), (sign * half, lambda v: mathwrite.term(v, "x^{2}"))]
        # A bottom with two negative terms puts its sign in front of the fraction.
        head = "-" if all(value < 0 for value, _ in rows) else ""
        flip = -1 if head else 1
        rows.sort(key=lambda row: flip * row[0] < 0)
        bottom = joined(*(write(flip * value) for value, write in rows))
        return rf"y = {head}\frac{{1}}{{{bottom}}}"

    key, wrong = two_by_two(
        form,
        (-1, 1, r"An antiderivative of \(y^{-2}\) is \(-y^{-1}\).", SIGN),
        (1 / b, b, "Put the point into the equation for 1 over y.", CONSTANT),
    )
    stem = [
        math(_ode(rf"{mathwrite.term(2 * half, 'x')}y^{{2}}"), display=True),
        paragraph(rf"The solution has \(y(0) = {mathwrite.number(b)}\)."),
        paragraph(SOLUTION),
    ]
    return _finish(stem, key, wrong, "Separate: dy over y squared = kx dx.")


def _y_wave(rng: Random) -> Draft:
    b, k = nonzero(rng, -7, 7), nonzero(rng, -4, 4)
    name = rng.choice(("cos", "sin"))
    rate = mathwrite.term(k, rf"y\{name} x")

    def form(front: int, sign: int) -> str:
        # The exponent is k sin x, or k - k cos x.
        inside = (
            mathwrite.term(sign * k, r"\sin x")
            if name == "cos"
            else joined(str(sign * k), mathwrite.term(-sign * k, r"\cos x"))
        )
        return rf"y = {_times(front, _exp(inside))}"

    key, wrong = two_by_two(
        form,
        (b, -b, f"At x = 0 the formula must give {b}, sign included.", SIGN),
        (1, -1, "Check the antiderivative of the wave by differentiating it.", SEPARATE),
    )
    stem = _given(rate, b)
    return _finish(stem, key, wrong, "Separate: dy over y = the wave dx.")


# -- t1 hard ----------------------------------------------------------------


def _factor_first(rng: Random) -> Draft:
    """Every option passes through the given point, so that the point alone does not choose, and
    the coefficient in the exponent is now the smaller of the two and now the larger."""
    a, b = nonzero(rng, -6, 6), nonzero(rng, -7, 7)
    if {b + a, b - a} & {0, 1}:
        raise Reject("a factor of 0 or 1")
    n = rng.choice((1, 2, 3))
    right, other = rng.sample((n, 2 * n), 2)
    k = 2 * right

    def form(shift: int, size: int) -> str:
        front = _times(b - shift, _exp(mathwrite.term(size, "x^{2}")))
        return rf"y = {joined(front, str(shift))}"

    whole = mathwrite.term(right, "x^{2}")
    half = rf"An antiderivative of \({mathwrite.term(k, 'x')}\) is \({whole}\)."
    key, wrong = two_by_two(
        form,
        (-a, a, "The number moves back with the opposite sign.", SIGN),
        (right, other, half, SEPARATE),
    )
    rate = joined(mathwrite.term(k, "xy"), mathwrite.term(k * a, "x"))
    stem = _given(rate, b)
    return _finish(stem, key, wrong, "Factor out of the right side, then separate.")


def _squared_gap(rng: Random) -> Draft:
    """dy/dx = k(2x + m)(y - a)^2, started just off the level a."""
    a, k, m = nonzero(rng, -5, 5), nonzero(rng, -2, 2), nonzero(rng, -5, 5)
    n = rng.choice((2, 3, 4, 5)) * rng.choice((1, -1))
    b = a - Fraction(1, n)
    # -1/(y - a) = k(x^2 + mx) + n, written with x^2 counted positively.
    lead = 1 if k > 0 else -1

    def form(front: int, constant: int) -> str:
        bottom = joined(
            mathwrite.term(abs(k), "x^{2}"), mathwrite.term(abs(k) * m, "x"), str(constant)
        )
        sign = "-" if front > 0 else "+"
        return rf"y = {a} {sign} \frac{{1}}{{{bottom}}}"

    key, wrong = two_by_two(
        form,
        (lead, -lead, r"An antiderivative of \((y - a)^{-2}\) is \(-(y - a)^{-1}\).", SIGN),
        (lead * n, -lead * n, "Put the point into the formula and see that it fits.", CONSTANT),
    )
    bracket = mathwrite.linear(2 * k, k * m)
    rate = rf"\left({bracket}\right)\left({mathwrite.shift('y', a)}\right)^{{2}}"
    stem = [
        math(_ode(rate), display=True),
        paragraph(rf"The solution has \(y(0) = {mathwrite.number(b)}\)."),
        paragraph(SOLUTION),
    ]
    return _finish(stem, key, wrong, "Separate with the whole square below dy.")


# -- t2 easy ----------------------------------------------------------------

TRIPLES = (
    (3, 4, 5),
    (4, 3, 5),
    (6, 8, 10),
    (8, 6, 10),
    (5, 12, 13),
    (12, 5, 13),
    (8, 15, 17),
    (15, 8, 17),
)


def _value_root(rng: Random) -> Draft:
    a, b, c = rng.choice(TRIPLES)
    sign = rng.choice((1, -1))
    start = sign * b
    stem = [
        math(_ode(r"\frac{x}{y}"), display=True),
        paragraph(rf"The solution has \({_start(start)}\), and \(y({a})\) is wanted."),
        paragraph(VALUE),
    ]
    wrong = [
        (-sign * c, "The solution keeps the sign it starts with.", SIGN),
        (start + a, "y does not rise at the rate 1: separate first.", SEPARATE),
        (sign * (a * a + b * b), "The square root is still to be taken.", CONSTANT),
        (
            Fraction(start) + Fraction(a * a, 2 * start),
            "This integrates x and keeps y at its first value. y changes too: separate first.",
            SEPARATE,
        ),
    ]
    return value_typed(
        stem,
        sign * c,
        wrong,
        work(
            "Separate and use the point.",
            rf"y^{{2}} = x^{{2}} + {b * b}, \quad y({a}) = {sign * c}",
        ),
        printed=f"{a} {start}",
    )


def _value_square(rng: Random) -> Draft:
    k, b = nonzero(rng, -4, 4), nonzero(rng, -5, 5)
    a = rng.choice((1, 2, 3))
    bottom = Fraction(1, b) - k * a
    # The solution must not blow up between 0 and a.
    if bottom == 0 or (bottom > 0) != (b > 0) or b == k * a or bottom == -2 * k * a:
        raise Reject("no solution on the interval")
    key = 1 / bottom
    stem = [
        math(_ode(mathwrite.term(k, "y^{2}")), display=True),
        paragraph(rf"The solution has \({_start(b)}\), and \(y({a})\) is wanted."),
        paragraph(VALUE),
    ]
    wrong = [
        (bottom, "Turn 1 over y back into y.", SEPARATE),
        (b + k * b * b * a, "This follows the first slope all the way.", SEPARATE),
        (
            Fraction(1, 1) / (Fraction(1, b) + k * a),
            r"An antiderivative of \(y^{-2}\) is \(-y^{-1}\).",
            SIGN,
        ),
        (Fraction(1) / (b - k * a), "Put the point into the equation for 1 over y.", CONSTANT),
    ]
    wrong = [row for row in wrong if row[0] != 0]
    from_start = mathwrite.number(-Fraction(1, b))
    return value_typed(
        stem,
        key,
        wrong,
        work(
            "Separate: dy over y squared = k dx.",
            rf"-\frac{{1}}{{y}} = {joined(mathwrite.term(k, 'x'), from_start)}",
            rf"y({a}) = {mathwrite.number(key)}",
        ),
        printed=f"{a} {b}",
    )


# -- t2 medium --------------------------------------------------------------


def _implicit(rng: Random) -> Draft:
    """Two options pass through the given point, so that the point alone does not choose."""
    m, b = nonzero(rng, -7, 7), nonzero(rng, -3, 3)
    at = nonzero(rng, -3, 3)
    # What a slip with the point leaves: a sign on either side, or b not cubed. It is now above
    # the right constant and now below.
    slip = rng.choice(
        (lambda used: b**3 + used, lambda used: -(b**3) - used, lambda used: b - used)
    )
    rate = rf"\frac{{{mathwrite.linear(2, m)}}}{{3y^{{2}}}}"

    def form(sign: int, fitted: bool) -> str:
        used = at * at + sign * m * at
        number = b**3 - used if fitted else slip(used)
        if not number or number == b**3 - used and not fitted:
            raise Reject("a term missing, or a slip that changes nothing")
        return rf"y^{{3}} = {joined('x^{2}', mathwrite.term(sign * m, 'x'), str(number))}"

    key, wrong = two_by_two(
        form,
        (1, -1, "Differentiate the right side and compare it with the equation.", SEPARATE),
        (True, False, "Put both numbers of the point into the integrated equation.", CONSTANT),
    )
    stem = _given(rate, b, at=at, ask=IMPLICIT)
    return _finish(stem, key, wrong, "Move the y factor over and integrate both sides.")


def _general(rng: Random) -> Draft:
    n, sign = rng.choice((1, 2, 3, 4)), rng.choice((1, -1))
    # The coefficient in the exponent is n or 2n, and the rate is twice it.
    right, other = rng.sample((n, 2 * n), 2)

    def form(direction: int, size: int) -> str:
        return rf"y = C{_exp(mathwrite.term(direction * size, 'x^{2}'))}"

    key, wrong = two_by_two(
        form,
        (sign, -sign, "ln of y rises where the rate over y is positive.", SIGN),
        (right, other, "An antiderivative of x has a half.", SEPARATE),
    )
    stem = _given(mathwrite.term(2 * sign * right, "xy"), ask=GENERAL)
    return _finish(stem, key, wrong, "Separate: dy over y = kx dx.")


def _rounded(stem: list, value: float, mistakes: list, steps: list) -> Draft:
    """A typed value to three places. The answer is stored to four."""
    key = Fraction(f"{value:.4f}")
    near_values = [(Fraction(f"{found:.4f}"), said, trap) for found, said, trap in mistakes]
    if any(abs(found - key) <= Fraction(1, 50) for found, _, _ in near_values):
        raise Reject("a slip too near the key")
    if not Fraction(1, 20) <= abs(key) <= 200:
        raise Reject("an awkward size")
    draft = typed(stem, key, near_values, steps, identity=plain_text(stem))
    answer = replace(draft.answer, accept=decimal(key), tolerance="0.001")
    return replace(draft, answer=answer)


def _value_later(rng: Random) -> Draft:
    """y at a second x, where the solution needs an exponential or a logarithm."""
    return rng.choice((_value_grown, _value_logged))(rng)


def _value_grown(rng: Random) -> Draft:
    k = rng.choice((Fraction(1, 2), Fraction(-1, 2), Fraction(1, 4), Fraction(-1, 4), 2, -1))
    a, b = nonzero(rng, -8, 8), nonzero(rng, -9, 9)
    end = rng.choice((1, 2, 3, 4))
    power = k * end
    if a == b or abs(power) > 3:
        raise Reject("no change, or a large one")
    grown = exp(power)
    value = a + (b - a) * grown
    rate = mathwrite.term(k, rf"\left({mathwrite.shift('y', a)}\right)")
    stem = [
        math(_ode(rate), display=True),
        paragraph(rf"The solution has \({_start(b)}\), and \(y({end})\) is wanted."),
        paragraph(DECIMAL),
    ]
    wrong = [
        (a + b * grown, "The constant is the start less the level, not the start.", CONSTANT),
        (b * grown, "It is the distance from the level that grows by the exponential.", SEPARATE),
        ((b - a) * grown, "This is the distance from the level. Add the level back.", CONSTANT),
        (a + (b - a) * exp(-power), "The exponent has the sign of the rate.", SIGN),
    ]
    return _rounded(
        stem,
        value,
        wrong,
        work(
            "Separate, integrate to a logarithm and use the point.",
            rf"y = {joined(str(a), _times(b - a, _exp(mathwrite.term(k, 'x'))))}, \quad "
            rf"y({end}) \approx {value:.3f}",
        ),
    )


def _value_logged(rng: Random) -> Draft:
    """y' = ky^2/x from a negative start, so that no solution runs away."""
    k, b = rng.choice((1, 2, 3)), -rng.choice((1, 2, 3, 4, 5))
    end = rng.choice((2, 3, 4, 5, 6, 8, 10))
    logged = k * log(end)
    value = 1 / (1 / b - logged)
    top = "y^{2}" if k == 1 else f"{k}y^{{2}}"
    stem = [
        math(_ode(rf"\frac{{{top}}}{{x}}"), display=True),
        paragraph(rf"The solution has \({_start(b, 1)}\), and \(y({end})\) is wanted."),
        paragraph(DECIMAL),
    ]
    wrong = [
        (b - logged, "Turn 1 over y back into y.", SEPARATE),
        (b + k * b * b * log(end), "y changes along the way: separate first.", SEPARATE),
        (1 / (1 / b - k * end), r"An antiderivative of \(\frac{1}{x}\) is \(\ln x\).", SEPARATE),
    ]
    if abs(1 / b + logged) > 0.05:
        wrong.append(
            (1 / (1 / b + logged), r"An antiderivative of \(y^{-2}\) is \(-y^{-1}\).", SIGN)
        )
    term = mathwrite.term(k, r"\ln x")
    return _rounded(
        stem,
        value,
        wrong,
        work(
            "Separate: dy over y squared = k dx over x, and use the point.",
            rf"-\frac{{1}}{{y}} = {joined(term, mathwrite.number(Fraction(-1, b)))}, \quad "
            rf"y({end}) \approx {value:.3f}",
        ),
    )


# -- t2 hard ----------------------------------------------------------------


def _absolute_sign(rng: Random) -> Draft:
    """y starts on one side of the level a, and stays there. The slip with the level is carried
    on to its constant, so that the given point leaves two options and not one."""
    k = nonzero(rng, -5, 5)
    a, b = nonzero(rng, -7, 7), nonzero(rng, -9, 9)
    gap = b - a
    if abs(k) == 1 or abs(gap) <= 1 or abs(b + a) <= 1:
        raise Reject("a factor of 1")
    exponent = mathwrite.term(k, "x")
    bracket = mathwrite.shift("y", a)

    def form(front: int, shift: int) -> str:
        return rf"y = {joined(str(shift), _times(front, _exp(exponent)))}"

    kept = rf"At x = 0 the formula must give {b}: the sign of \({bracket}\) is kept."
    level = "The level moves back with its own sign."
    wrong = [
        (form(-gap, a), kept, SIGN),
        (form(b + a, -a), level, CONSTANT),
        (form(-(b + a), -a), f"{level} {kept}", CONSTANT),
    ]
    rate = rf"{mathwrite.number(k)}\left({bracket}\right)"
    stem = _given(rate, b)
    return _finish(
        stem, form(gap, a), wrong, "Separate, then drop the bars with the sign at the start."
    )


def _general_shifted(rng: Random) -> Draft:
    a = nonzero(rng, -9, 9)
    k = 2 * rng.choice((1, 2, 3, -1, -2, -3))
    half = mathwrite.term(k // 2, "x^{2}")
    full = mathwrite.term(k, "x^{2}")

    def form(shift: int, inside: str) -> str:
        return rf"y = {joined(f'C{_exp(inside)}', str(shift))}"

    key, wrong = two_by_two(
        form,
        (-a, a, "The number moves back with the opposite sign.", SIGN),
        (half, full, "An antiderivative of x has a half.", SEPARATE),
    )
    rate = rf"{mathwrite.term(k, 'x')}\left({mathwrite.shift('y', -a)}\right)"
    stem = _given(rate, ask=GENERAL)
    return _finish(stem, key, wrong, "Separate with the whole bracket below dy.")


T1 = {
    "easy": (_x_over_y, _multiple_of_y),
    "medium": (_y_squared, _y_wave),
    "hard": (_factor_first, _squared_gap),
}
T2 = {
    "easy": (_value_root, _value_square),
    "medium": (_implicit, _implicit, _general, _value_later, _value_later),
    "hard": (_absolute_sign, _general_shifted),
}


def draw_solution(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_other(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------


def _stated(q: Printed) -> tuple:
    found = re.match(r"The solution has \\\(y\((-?\d+)\) = (.*?)\\\)", plain_text(q.stem[1:2]))
    return int(found[1]), mathread.read_expr(found[2])()


def solve_solution(q: Printed) -> list[str]:
    question = plain_text(q.stem[-1:])
    rate = rate_of(q.stem[0]["tex"])
    right = []
    if question == SOLUTION:
        at, value = _stated(q)
        for name, content in q.options:
            (tex,) = formulas(content)
            y = function_of(tex)
            try:
                there = y(mpmath.mpf(at))
            except (mathread.ReadError, ZeroDivisionError):
                continue
            if abs(there - value) < mpmath.mpf("1e-9") and solves(y, rate, near(at)):
                right.append(name)
        return right
    if question == GENERAL:
        for name, content in q.options:
            (tex,) = formulas(content)
            if all(
                solves(function_of(tex, C=constant), rate, near(0))
                for constant in (mpmath.mpf(2), mpmath.mpf(-3) / 5)
            ):
                right.append(name)
        return right
    if question == IMPLICIT:
        at, value = _stated(q)
        for name, content in q.options:
            (tex,) = formulas(content)
            left, right_side = (mathread.read_expr(side) for side in tex.split(" = "))

            def gap(x, y, left=left, right_side=right_side):
                return left(y=y) - right_side(x=x)

            x, y = mpmath.mpf(at), mpmath.mpf(value)
            on_curve = abs(gap(x, y)) < mpmath.mpf("1e-9")
            slope = -mathread.derivative(lambda t: gap(t, y), x + mpmath.mpf("0.37")) / (
                mathread.derivative(
                    lambda t: gap(x + mpmath.mpf("0.37"), t), y + mpmath.mpf("0.19")
                )
            )
            fits = abs(slope - rate(x + mpmath.mpf("0.37"), y + mpmath.mpf("0.19"))) < mpmath.mpf(
                "1e-6"
            )
            if on_curve and fits:
                right.append(name)
        return right
    raise ValueError("a question this does not know")


def solve_other(q: Printed):
    question = plain_text(q.stem[-1:])
    if question not in (VALUE, DECIMAL):
        return solve_solution(q)
    found = re.fullmatch(
        r"The solution has \\\(y\((\d+)\) = (-?\d+)\\\), and \\\(y\((\d+)\)\\\) is wanted\.",
        plain_text(q.stem[1:2]),
    )
    at, start, end = (int(n) for n in found.groups())
    rate = rate_of(q.stem[0]["tex"])
    with mpmath.workdps(20):
        value, steps = mpmath.mpf(start), 400 if question == VALUE else 1600
        h = mpmath.mpf(end - at) / steps
        for n in range(steps):
            x = at + n * h
            one = rate(x, value)
            two = rate(x + h / 2, value + h * one / 2)
            three = rate(x + h / 2, value + h * two / 2)
            four = rate(x + h, value + h * three)
            value += h * (one + 2 * two + 2 * three + four) / 6
    if question == DECIMAL:
        return value
    return Fraction(mpmath.nstr(value, 6)).limit_denominator(60)


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_solution,
        solve=solve_solution,
        est_seconds={"easy": 80, "medium": 100, "hard": 120},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_other,
        solve=solve_other,
        est_seconds={"easy": 90, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
]


def _separable(q) -> str:
    """The one right side f with f(a, b) f(c, d) = f(a, d) f(c, b): a product of x and y parts."""
    points = ((1, 2, 5, 7), (2, 3, 4, 9), (3, 1, 8, 5))
    right = []
    for name, content in q.options.items():
        f = rate_of(content[0]["tex"])
        crossed = (abs(f(a, b) * f(c, d) - f(a, d) * f(c, b)) for a, b, c, d in points)
        if all(gap < mpmath.mpf("1e-9") for gap in crossed):
            right.append(name)
    (name,) = right
    return name


def _lives_on(q) -> str:
    """y' = y^n from (x0, y0): x as a function of y says where y runs out of bounds."""
    said = re.fullmatch(
        r"The function \\\(y\\\) solves \\\(\\frac\{dy\}\{dx\} = y\^\{(\d+)\}\\\) with "
        r"\\\(y\((\d+)\) = (\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    power, start, value = map(int, said.groups())
    end = start + mpmath.quad(lambda y: y**-power, [value, mpmath.inf])
    samples = [mpmath.mpf(n) / 3 for n in range(-30, 31)]
    means = {
        "x < 2": lambda x: x < 2,
        r"x \ne 2": lambda x: x != 2,
        "x > 2": lambda x: x > 2,
        r"-\infty < x < \infty": lambda x: True,
    }
    right = [
        name
        for name, content in q.options.items()
        if all(means[content[0]["tex"]](x) == (x < end - mpmath.mpf("1e-9")) for x in samples)
    ]
    (name,) = right
    return name


def _left_end(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"The function \\\(y\\\) solves \\\(\\frac\{dy\}\{dx\} = (\d+)xe\^\{-y\}\\\) with "
        r"\\\(y\((\d+)\) = (\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    front, start, value = map(int, said.groups())
    # e^y - e^value = front (x^2 - start^2) / 2, and y runs out where e^y reaches 0.
    return mpmath.sqrt(start**2 - 2 * mpmath.exp(value) / front)


def _area_of_h(q) -> mpmath.mpf:
    h, xs = read_graph(SKILL, q.stem[0])
    top, bottom = deep.shown(q, r"\\frac\{y\((\d+)\)\}\{y\((\d+)\)\}")
    return graph_area(h, xs, int(bottom), int(top))


def _stepped(q, rate: str) -> tuple:
    """(the rate as a function of x and y, the start) of the printed equation."""
    f = deep.rate(rate)
    x0, y0 = deep.shown(q, r"y\((\d+)\) = (\d+)")
    return f, int(x0), int(y0)


def _followed(f, x0, y0, x1) -> mpmath.mpf:
    """The solution by many Runge-Kutta steps."""
    x, y, n = mpmath.mpf(x0), mpmath.mpf(y0), 600
    h = (x1 - x) / n
    for _ in range(n):
        a = f(x, y)
        b = f(x + h / 2, y + h * a / 2)
        c = f(x + h / 2, y + h * b / 2)
        d = f(x + h, y + h * c)
        x, y = x + h, y + h * (a + 2 * b + 2 * c + d) / 6
    return mpmath.nint(y * 10**6) / 10**6


def _value_later(q) -> mpmath.mpf:
    (rate,) = deep.shown(q, r"\\frac\{dy\}\{dx\} = (.*?)\\\)")
    f, x0, y0 = _stepped(q, rate)
    (at,) = deep.shown(q, r"What is \\\(y(?:\\left)?\((.*?)(?:\\right)?\)\\\)")
    return _followed(f, x0, y0, deep.number(at))


def _which_curve(q) -> str:
    """The option whose slopes the drawn curve has."""
    (curve,), _ = deep.drawn_points(SKILL, q.stem[0])
    steps = [
        ((x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / (x1 - x0))
        for (x0, y0), (x1, y1) in zip(curve[20:140], curve[30:150])
    ]

    def same(text):
        f = deep.rate(text.split(" = ", 1)[1])
        return all(
            abs(f(mpmath.mpf(x), mpmath.mpf(y)) - m) < 0.08 * (1 + abs(m))
            for x, y, m in steps[::20]
        )

    return deep.pick(q, same)


def _far_value(q) -> mpmath.mpf:
    (rate,) = deep.shown(q, r"\\frac\{dy\}\{dx\} = (.*?)\\\)")
    f, x0, y0 = _stepped(q, rate)

    # In t = 1/x the far end is t = 0.
    def turned(t, y):
        return -f(1 / t, y) / t**2

    return mpmath.nint(_followed(turned, 1 / mpmath.mpf(x0), y0, mpmath.mpf("1e-9")) * 1000) / 1000


def _from_antiderivative(q) -> mpmath.mpf:
    values = deep.table(q)["G(x)"]
    at, start = deep.shown(q, r"y\((\d+)\) = (\d+)")
    (end,) = deep.shown(q, r"What is \\\(y\((\d+)\)\\\)")
    change = values[int(end)] - values[int(at)]
    return mpmath.findroot(lambda y: (y**2 - int(start) ** 2) / 2 - change, int(start) + 1)


def _first_reaches_one(q) -> mpmath.mpf:
    """Near y = 1 the root spoils stepping, so x is integrated against the angle whose sine is y."""
    (rate,) = deep.shown(q, r"\\frac\{dy\}\{dx\} = (.*?)\\\)")
    if rate != r"2x\sqrt{1 - y^{2}}":
        raise ValueError("another equation")
    x2 = mpmath.quad(lambda y: 1 / mpmath.sqrt(1 - y**2), [0, 1])
    return mpmath.nint(mpmath.sqrt(x2) * 1000) / 1000


def _constant_of_square(q) -> mpmath.mpf:
    values = deep.table(q)["y"]
    (x0, y0), (x1, y1) = values.items()
    k = mpmath.quad(lambda y: 1 / y**2, [y0, y1]) / (x1 - x0)
    return mpmath.nint(k * 10**8) / 10**8


def _time_to_reach(q) -> mpmath.mpf:
    u, ys = read_graph(SKILL, q.stem[0])
    (start,) = deep.shown(q, r"y\(0\) = (\d+)")
    (end,) = deep.shown(q, r"is \\\(y = (\d+)\\\)")
    return graph_area(u, ys, int(start), int(end))


def _rest_value(q) -> mpmath.mpf:
    """The starting value at which the right side is 0 for every x."""
    f = deep.rate(deep.tex(q)[0].split("=", 1)[1])
    if "constant function" not in deep.said(q):
        raise ValueError("another question")
    return mpmath.findroot(lambda y: f(mpmath.mpf("0.3"), y), 1)


def _companion(q) -> mpmath.mpf:
    """Both solutions solved with the constant g that takes u to its given value."""
    a, b, c = (
        mpmath.mpf(v) for v in deep.shown(q, r"u\(0\) = (\d+).*v\(0\) = (\d+).*u\(2\) = (\d+)")
    )
    shift = int(deep.shown(q, r"g\(x\)\\left\(y \+ (\d+)\\right\)")[0])
    g = mpmath.findroot(lambda g: (a + shift) * mpmath.exp(2 * g) - shift - c, 0.5)
    return mpmath.nint(((b + shift) * mpmath.exp(2 * g) - shift) * 10**8) / 10**8


CHECKS = {
    "s01": when_asked("Which of these differential equations is separable?", _separable),
    "s03": when_asked(
        "What is the largest interval, containing 1, on which this solution is defined?", _lives_on
    ),
    "s04": when_asked(
        r"The largest interval, containing 2, on which the solution is defined is \(x > k\). "
        r"What is \(k\)? Give a decimal to three places.",
        _left_end,
    ),
    "s05": when_asked(r"What is \(\ln\frac{y(4)}{y(0)}\)?", _area_of_h),
    "s08": when_asked(r"What is \(v(2)\)?", _companion),
    "s09": when_asked(
        "Which one?", _which_curve, "The curve shown is a solution of one of these equations."
    ),
    "s10": when_asked(
        r"What is \(\lim_{x \to \infty} y\)? Give a decimal to three places.", _far_value
    ),
    "s11": when_asked(r"What is \(y(4)\)?", _from_antiderivative),
    "s13": when_asked(
        r"At what positive \(x\) does \(y\) first equal 1? Give a decimal to three places.",
        _first_reaches_one,
        r"\(y\) satisfies \(\frac{dy}{dx} = 2x\sqrt{1 - y^{2}}\) with \(y(0) = " r"0\).",
    ),
    "s14": when_asked(
        r"What is \(k\)? Give a fraction or a decimal.",
        _constant_of_square,
        r"\(y\) satisfies \(\frac{dy}{dx} = k y^{2}\) for a constant \(k\).",
    ),
    "s15": when_asked(
        r"For one value of \(y(0)\) the solution is a constant function. What is that value? "
        "Give a fraction or a decimal.",
        _rest_value,
    ),
    "s16": when_asked(
        r"At what value of \(x\) is \(y = 4\)?",
        _time_to_reach,
        r"\(y\) satisfies \(\frac{dy}{dx} = \frac{1}{u(y)}\) with \(y(0) = 1\), "
        r"where the graph of \(u\) is shown.",
    ),
}
