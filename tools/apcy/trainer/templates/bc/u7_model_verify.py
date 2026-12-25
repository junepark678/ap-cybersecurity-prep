r"""Variants for Calculus BC, ``bc-u7-model-verify``.

``t1`` chooses among four answers to four related questions on the same numbers, so that the
options alone point nowhere: the solution of an equation with an exponential, or the equation of
a family of functions (easy), a solution with a line beside the exponential, or a relation
between x and y (medium), a second derivative with two conditions, or a square root with its
sign (hard). ``t2`` types the constant that makes a given function a solution: a rate or a power
(easy), a frequency or a power from a second derivative (medium), the size of an exponential or
the constant of a line under a forced equation (hard).

``draw`` differentiates by rule. ``solve`` puts each printed function into the printed equation
numerically, or looks for the constant that makes the two sides equal.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import nonzero, typed, work
from apcy.trainer.templates.bc._u6 import by_level, joined, options, unread, when_asked
from apcy.trainer.templates.bc._u7 import function_of, rate_of, solves

SKILL = "bc-u7-model-verify"
AUTHOR = "sonnet-5.6"

FACTOR = "lost-factor"
SIGN = "sign-check"
CONSTANT = "constant-role"

SOLUTION = r"Which of these is a solution for every value of the constant \(C\)?"
EQUATION = r"Which equation do these functions satisfy, for every value of the constant \(C\)?"
RELATION = r"Which equation defines solutions, for every value of the constant \(C\)?"
CONDITIONS = r"Which function is the solution?"
K_EXP = r"For which value of \(k\) is \(y = e^{kx}\) a solution?"
K_POWER = r"For which value of \(k\) is \(y = x^{k}\) a solution for \(x > 0\)?"
K_SINE = r"For which positive value of \(k\) is \(y = \sin kx\) a solution?"
K_BIG = r"For which positive value of \(k\) is \(y = x^{k}\) a solution for \(x > 0\)?"
_A = r"For which value of \(A\) is \(y = Ae^{%sx}\) a solution?"
B_ASKED = r"The line \(y = Ax + B\) is a solution. What is \(B\)?"

_WHY = "Put the function and its derivative into both sides and compare them."


def _ode(right: str) -> str:
    return rf"\frac{{dy}}{{dx}} = {right}"


def _exp(k: int) -> str:
    return "e^{%s}" % mathwrite.term(k, "x")


def _four(rng: Random, stem, cases: list, question: str, trap: str) -> Draft:
    """``cases`` holds four (what the stem shows, the answer to it): one is shown, and the other
    three answers are the wrong options."""
    at = rng.randrange(4)
    shown, key = cases[at]
    wrong = [
        (answer, rf"That one goes with \({other}\), not with what is given here.", trap)
        for n, (other, answer) in enumerate(cases)
        if n != at
    ]
    blocks = stem(shown, question)
    return options(
        blocks,
        key,
        wrong,
        _WHY,
        [paragraph(_WHY), math(key, display=True)],
        identity=f"{question} {shown} {sorted(answer for _, answer in cases)}",
    )


def _equation_first(shown: str, question: str) -> list:
    return [math(shown, display=True), paragraph(question)]


def _exponential_cases(rng: Random) -> list:
    """(equation, function) for y' = ±ky and y' = ±k(y - m)."""
    k, m = rng.choice((2, 3, 4, 5, 6)), rng.randint(1, 9)
    return [
        (_ode(f"{k}y"), f"y = C{_exp(k)}"),
        (_ode(f"-{k}y"), f"y = C{_exp(-k)}"),
        (_ode(rf"{k}\left(y - {m}\right)"), f"y = {m} + C{_exp(k)}"),
        (_ode(rf"{k}\left({m} - y\right)"), f"y = {m} + C{_exp(-k)}"),
    ]


# -- t1 easy ----------------------------------------------------------------


def _solution_of(rng: Random) -> Draft:
    return _four(rng, _equation_first, _exponential_cases(rng), SOLUTION, SIGN)


def _equation_of(rng: Random) -> Draft:
    cases = [(function, equation) for equation, function in _exponential_cases(rng)]
    return _four(rng, _equation_first, cases, EQUATION, CONSTANT)


# -- t1 medium --------------------------------------------------------------


def _with_line(rng: Random) -> Draft:
    """y' = sy + ax with s = ±1 has the solutions Ce^(sx) - sax - a."""
    a = rng.randint(1, 9)
    cases = []
    for s, slope in ((1, a), (1, -a), (-1, a), (-1, -a)):
        right = joined("y" if s == 1 else "-y", mathwrite.term(slope, "x"))
        line = joined(mathwrite.term(-s * slope, "x"), mathwrite.number(-slope))
        cases.append((_ode(right), "y = " + joined("Ce^{x}" if s == 1 else "Ce^{-x}", *_two(line))))
    return _four(rng, _equation_first, cases, SOLUTION, SIGN)


def _two(line: str) -> list:
    """The terms of a two-term line, for ``joined``."""
    found = re.fullmatch(r"(-?[^ ]+) ([+-]) (.+)", line)
    first, sign, second = found.groups()
    return [first, second if sign == "+" else f"-{second}"]


def _relation(rng: Random) -> Draft:
    n = rng.choice((2, 3, 4, 5))
    cases = [
        (_ode(rf"\frac{{{n}x}}{{y}}"), f"y^{{2}} - {n}x^{{2}} = C"),
        (_ode(rf"-\frac{{{n}x}}{{y}}"), f"y^{{2}} + {n}x^{{2}} = C"),
        (_ode(rf"\frac{{{n}y}}{{x}}"), f"y = Cx^{{{n}}}"),
        (_ode(rf"-\frac{{{n}y}}{{x}}"), f"x^{{{n}}}y = C"),
    ]
    return _four(rng, _equation_first, cases, RELATION, FACTOR)


# -- t1 hard ----------------------------------------------------------------


def _second_order(rng: Random) -> Draft:
    """All four options have the same value at 0, so the slope there and the equation decide."""
    k, a = rng.choice((2, 3, 4, 5)), rng.randint(2, 7)
    turn = k * k

    def shown(sign: str, slope: int) -> str:
        return rf"y'' {sign} {turn}y = 0, \quad y(0) = {a}, \quad y'(0) = {slope}"

    cases = [
        (shown("+", 0), rf"y = {a}\cos {k}x"),
        (shown("+", a * k), rf"y = {a}\cos {k}x + {a}\sin {k}x"),
        (shown("-", a * k), f"y = {a}{_exp(k)}"),
        (shown("-", -a * k), f"y = {a}{_exp(-k)}"),
    ]
    return _four(rng, _equation_first, cases, CONDITIONS, FACTOR)


def _with_sign(rng: Random) -> Draft:
    n, a = rng.choice((1, 2, 3, 4, 5)), rng.randint(2, 9)
    top = mathwrite.term(n, "x")
    inside = mathwrite.term(n, "x^{2}")

    def shown(sign: str, start: int) -> str:
        return rf"{_ode(sign + rf'\frac{{{top}}}{{y}}')}, \quad y(0) = {start}"

    cases = [
        (shown("", a), rf"y = \sqrt{{{inside} + {a * a}}}"),
        (shown("", -a), rf"y = -\sqrt{{{inside} + {a * a}}}"),
        (shown("-", a), rf"y = \sqrt{{{a * a} - {inside}}}"),
        (shown("-", -a), rf"y = -\sqrt{{{a * a} - {inside}}}"),
    ]
    return _four(rng, _equation_first, cases, CONDITIONS, SIGN)


T1 = {
    "easy": (_solution_of, _equation_of),
    "medium": (_with_line, _relation),
    "hard": (_second_order, _with_sign),
}


# -- t2 ---------------------------------------------------------------------


def _short(value) -> str:
    value = Fraction(value)
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    if Fraction(text) != value:
        raise Reject("no short decimal")
    return text


def _typed(tex: str, question: str, key, mistakes: list, words: str, line: str) -> Draft:
    key = Fraction(key)
    text = _short(key)
    stem = [math(tex, display=True), paragraph(question)]
    unread(key, tex, mistakes)
    draft = typed(stem, key, mistakes, work(words, line), identity=f"{tex} {question}")
    return replace(draft, answer=replace(draft.answer, accept=text))


def _rate(rng: Random) -> Draft:
    front = rng.choice((2, 4, 5))
    k = Fraction(nonzero(rng, -18, 18), rng.choice((1, 2)))
    other = front * k
    if other.denominator != 1:
        raise Reject("a whole coefficient")
    if rng.random() < 0.5:
        tex = rf"{front}y' = {mathwrite.term(other, 'y')}"
    else:
        tex = rf"{front}y' {'-' if other > 0 else '+'} {mathwrite.term(abs(other), 'y')} = 0"
    wrong = [
        (-k, "Move the y term across with its sign.", SIGN),
        (other, "The number in front of y' divides too.", FACTOR),
        (Fraction(front) / k if k else 0, "Divide the other way round.", FACTOR),
    ]
    return _typed(
        tex,
        K_EXP,
        k,
        wrong,
        "Each derivative of the exponential brings down k.",
        rf"{front}k = {mathwrite.number(other)}",
    )


def _power(rng: Random) -> Draft:
    front = rng.choice((2, 4, 5))
    k = Fraction(nonzero(rng, -15, 15), rng.choice((1, 2)))
    other = front * k
    if other.denominator != 1 or abs(k) == 1:
        raise Reject("a whole coefficient")
    tex = rf"{front}xy' {'-' if other > 0 else '+'} {mathwrite.term(abs(other), 'y')} = 0"
    wrong = [
        (-k, "Move the y term across with its sign.", SIGN),
        (other, "The number in front divides too.", FACTOR),
        (k + 1, "x times the derivative has the same power as y.", FACTOR),
    ]
    return _typed(
        tex,
        K_POWER,
        k,
        wrong,
        "x times the derivative of x^k is k x^k.",
        rf"{front}k = {mathwrite.number(other)}",
    )


def _frequency(rng: Random) -> Draft:
    front = rng.choice((1, 4, 9, 16, 25))
    k = Fraction(rng.randint(1, 12), int(front**0.5) or 1)
    other = front * k * k
    if other.denominator != 1:
        raise Reject("a whole coefficient")
    lead = "" if front == 1 else str(front)
    tex = rf"{lead}y'' + {mathwrite.term(other, 'y')} = 0"
    wrong = [
        (k * k, "Differentiating sin kx twice brings down k squared: take the root.", FACTOR),
        (other, "Divide by the number in front, then take the root.", FACTOR),
        (other / front / 2, "The square root is wanted, not half.", FACTOR),
        (-k, "The question asks for the positive value.", SIGN),
    ]
    return _typed(
        tex,
        K_SINE,
        k,
        wrong,
        "The second derivative of sin kx is -k^2 sin kx.",
        rf"k^{{2}} = {mathwrite.number(k * k)}",
    )


def _big_power(rng: Random) -> Draft:
    k = rng.randint(2, 15)
    front = rng.choice((1, 2, 3, 4))
    other = front * k * (k - 1)
    lead = "" if front == 1 else str(front)
    tex = rf"{lead}x^{{2}}y'' = {mathwrite.term(other, 'y')}"
    wrong = [
        (k - 1, "This is the other factor. k(k - 1) is the number.", FACTOR),
        (k * (k - 1), "That is k(k - 1) itself. Solve for k.", FACTOR),
        (1 - k, "The question asks for the positive value.", SIGN),
    ]
    return _typed(
        tex,
        K_BIG,
        k,
        wrong,
        "x squared times the second derivative of x^k is k(k - 1)x^k.",
        rf"k(k - 1) = {k * (k - 1)}",
    )


def _size(rng: Random) -> Draft:
    r = rng.choice((2, 3, 4, -2, -3, -4))
    p = nonzero(rng, -8, 8)
    if p + r == 0:
        raise Reject("the exponential solves the unforced equation")
    a = Fraction(nonzero(rng, -12, 12), rng.choice((1, 2, 4)))
    q = a * (r + p)
    if q.denominator != 1:
        raise Reject("a whole right side")
    sign = "+" if p > 0 else "-"
    right = mathwrite.term(q, "e^{%s}" % mathwrite.term(r, "x"))
    tex = rf"y' {sign} {mathwrite.term(abs(p), 'y')} = {right}"
    wrong = [
        (q / p, "The derivative of the exponential counts too.", FACTOR),
        (q / r, "The y term counts too.", FACTOR),
        (q / (r - p) if r != p else q / (2 * r), "Keep the sign of the y term.", SIGN),
    ]
    return _typed(
        tex,
        _A % ("" if r == 1 else r),
        a,
        wrong,
        "Put the function in and divide out the exponential.",
        rf"A\left({r} {sign} {abs(p)}\right) = {mathwrite.number(q)}",
    )


def _line_constant(rng: Random) -> Draft:
    p = rng.choice((2, 4, 5, -2, -4, -5))
    slope, constant = nonzero(rng, -6, 6), Fraction(rng.randint(-20, 20), rng.choice((1, 2)))
    q, r = p * slope, p * constant + slope
    if r.denominator != 1 or not r:
        raise Reject("a whole right side")
    sign = "+" if p > 0 else "-"
    right = joined(mathwrite.term(q, "x"), mathwrite.number(r))
    tex = rf"y' {sign} {mathwrite.term(abs(p), 'y')} = {right}"
    wrong = [
        (Fraction(r) / p, "The slope of the line is part of the left side too.", FACTOR),
        (Fraction(r + slope) / p, "The slope is added on the left, so it is subtracted.", SIGN),
        (Fraction(slope), "This is A, the slope of the line.", FACTOR),
        (Fraction(r - slope), "Divide by the number in front of y.", FACTOR),
    ]
    return _typed(
        tex,
        B_ASKED,
        constant,
        wrong,
        "Match the x terms for A, then the constants for B.",
        rf"A = {slope}, \quad {joined(mathwrite.term(p, 'B'), mathwrite.number(slope))} "
        rf"= {mathwrite.number(r)}",
    )


T2 = {
    "easy": (_rate, _power),
    "medium": (_frequency, _big_power),
    "hard": (_size, _line_constant),
}


def draw_choice(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_value(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------

_POINTS = [mpmath.mpf(n) / 13 for n in (2, 3, 5, 7, 8, 11, 12)]
_CONSTANTS = (mpmath.mpf(2), mpmath.mpf(7) / 3)


def _function(tex: str, c) -> Callable:
    return function_of(tex, C=c)


def _fits(function: str, equation: str) -> bool:
    """Whether y = ... solves dy/dx = ... for two values of C."""
    rate = rate_of(equation)
    return all(solves(_function(function, c), rate, _POINTS) for c in _CONSTANTS)


def _holds(relation: str, equation: str) -> bool:
    """Whether the relation's slope, -F_x / F_y, is the right side of the equation."""
    rate = rate_of(equation)
    left, _, right = relation.partition(" = ")
    if left == "y":
        return _fits(relation, equation)
    expr = mathread.read_expr(left)

    def whole(x, y):
        return expr(**{name: {"x": x, "y": y}[name] for name in expr.variables})

    for x, y in zip(_POINTS, reversed(_POINTS)):
        across = mathread.derivative(lambda t: whole(t, y), x)
        up = mathread.derivative(lambda t: whole(x, t), y)
        if abs(-across / up - rate(x, y)) > mpmath.mpf("1e-8") * max(1, abs(rate(x, y))):
            return False
    return True


def _meets(function: str, stated: str) -> bool:
    """Whether y = ... solves the equation in ``stated`` and its conditions."""
    equation, *conditions = stated.split(r", \quad ")
    y = function_of(function)
    for condition in conditions:
        prime, value = re.fullmatch(r"y('?)\(0\) = (-?\d+)", condition).groups()
        found = mathread.derivative(y, 0) if prime else y(0)
        if abs(found - int(value)) > mpmath.mpf("1e-8"):
            return False
    points = [point / 5 for point in _POINTS]
    if equation.startswith("y''"):
        sign, turn = re.fullmatch(r"y'' ([+-]) (\d+)y = 0", equation).groups()
        turn = int(turn) if sign == "+" else -int(turn)
        return all(
            abs(mathread.derivative(y, x, 2) + turn * y(x)) < mpmath.mpf("1e-6") * (1 + abs(y(x)))
            for x in points
        )
    return solves(y, rate_of(equation), points)


def solve_choice_form(q: Printed) -> list[str]:
    (shown,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    question = plain_text(q.stem[-1:])
    texts = {name: content[0]["tex"] for name, content in q.options}
    with mpmath.workdps(30):
        if question == SOLUTION:
            right = [name for name, text in texts.items() if _fits(text, shown)]
        elif question == EQUATION:
            right = [name for name, text in texts.items() if _fits(shown, text)]
        elif question == RELATION:
            right = [name for name, text in texts.items() if _holds(text, shown)]
        elif question == CONDITIONS:
            right = [name for name, text in texts.items() if _meets(text, shown)]
        else:
            raise ValueError("a question this does not know")
    if len(right) != 1:
        raise ValueError("not one right option")
    return right


def _sides(tex: str) -> Callable:
    """The equation as left minus right, in x, y, its derivative v and its second derivative w."""
    written = tex.replace("y''", "w").replace("y'", "v")
    left, right = mathread.read_equation(written)

    def gap(**given):
        return left(**{n: given[n] for n in left.variables}) - right(
            **{n: given[n] for n in right.variables}
        )

    return gap


def _round(value) -> mpmath.mpf:
    return mpmath.nint(value * 10**7) / 10**7


def solve_value_form(q: Printed):
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    question = plain_text(q.stem[-1:])
    with mpmath.workdps(40):
        gap = _sides(tex)
        x = mpmath.mpf(1) / 100
        given = None
        if question == K_EXP:

            def given(k):
                y = mpmath.exp(k * x)
                return gap(x=x, y=y, v=k * y, w=k * k * y)

        elif question in (K_POWER, K_BIG):

            def given(k):
                x_ = mpmath.mpf(1)
                return gap(x=x_, y=x_, v=k, w=k * (k - 1))

        elif question == K_SINE:

            def given(k):
                return gap(
                    x=x,
                    y=mpmath.sin(k * x),
                    v=k * mpmath.cos(k * x),
                    w=-k * k * mpmath.sin(k * x),
                )

        if given is not None:
            low = -40 if question in (K_EXP, K_POWER) else mpmath.mpf("0.1")
            found = mathread.roots(given, low + mpmath.mpf("0.0123"), 40, samples=400)
            (root,) = found
            return _round(root)
        asked = re.fullmatch(
            r"For which value of \\\(A\\\) is \\\(y = Ae\^\{(-?\d*)x\}\\\) a solution\?", question
        )
        if asked:
            r = int(asked[1] or 1)

            def forced(a):
                y = a * mpmath.exp(r * x)
                return gap(x=x, y=y, v=r * y, w=r * r * y)

            zero, one = forced(0), forced(1)
            return _round(-zero / (one - zero))
        if question == B_ASKED:

            def line(a, b, at):
                return gap(x=at, y=a * at + b, v=a, w=0)

            rows, rest = [], []
            for at in (1, 2):
                base = line(0, 0, at)
                rows.append([line(1, 0, at) - base, line(0, 1, at) - base])
                rest.append(-base)
            return _round(mpmath.lu_solve(mpmath.matrix(rows), mpmath.matrix(rest))[1])
    raise ValueError("a question this does not know")


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_choice,
        solve=solve_choice_form,
        count=24,  # four questions on each family: more variants change only the numbers
        est_seconds={"easy": 60, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_value,
        solve=solve_value_form,
        est_seconds={"easy": 60, "medium": 80, "hard": 110},
        author=AUTHOR,
    ),
]


def _value_of_c(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"For every constant \\\(c\\\), the function \\\(y = x \+ \\frac\{c\}\{x\}\\\) satisfies "
        r"\\\(x\\frac\{dy\}\{dx\} \+ y = (\d+)x\\\)\.",
        plain_text(q.stem[:1]),
    )
    right = int(said[1])
    asked = re.fullmatch(
        r"For which value of \\\(c\\\) is \\\(y\((\d+)\) = (\d+)\\\)\?", plain_text(q.stem[-1:])
    )
    at, value = int(asked[1]), int(asked[2])
    c = mpmath.findroot(lambda c: at + c / at - value, mpmath.mpf(1))

    def y(x):
        return x + c / x

    if any(abs(x * mathread.derivative(y, x) + y(x) - right * x) > 1e-8 for x in (1, 3, 5)):
        raise ValueError("the function does not satisfy the equation")
    return _round(c)


def _sine_part(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"For all constants \\\(A\\\) and \\\(B\\\), \\\(y = A\\cos (\d+)x \+ B\\sin (\d+)x\\\) "
        r"satisfies \\\(y'' \+ (\d+)y = 0\\\)\. One solution has \\\(y\(0\) = (\d+)\\\) and "
        r"\\\(y'\(0\) = (\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    k, other, square, start, slope = map(int, said.groups())
    if other != k or square != k * k:
        raise ValueError("the function does not satisfy the equation")
    # y(0) = A, and the slope at 0 is that of B sin kx alone.
    b = mpmath.findroot(
        lambda b: (
            mathread.derivative(lambda x: start * mpmath.cos(k * x) + b * mpmath.sin(k * x), 0)
            - slope
        ),
        mpmath.mpf(1),
    )
    return _round(b)


CHECKS = {
    "s05": _value_of_c,
    "s06": when_asked(r"What is \(B\) for that solution?", _sine_part),
}
