r"""Variants for Calculus BC, ``bc-u6-substitution``.

``t1`` is a choice of antiderivative: a linear inside (easy); an inside whose derivative stands
beside it (medium); a factor of x left over that must be written in u, or an inverse
trigonometric form (hard). ``t2`` is definite: a typed value or the same integral written in u
(easy and medium); an integral of an unknown function, or a leftover x between limits, typed (hard).

``draw`` substitutes by the rule. ``solve`` uses none of it: it differentiates each option
numerically and compares with the integrand (``_u6.antiderivatives``), or evaluates the printed
integrals by quadrature. For an unknown f it builds several functions that fit what is given and
requires the asked integral to come out the same for each.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from math import gcd, isqrt
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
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
from apcy.trainer.templates.bc._shared import drawn, frac, nonzero, operand, typed, work
from apcy.trainer.templates.bc import _deep as deep
from apcy.trainer.templates.bc._u6 import read_graph
from apcy.trainer.templates.bc._u6 import (
    EQUAL_TO,
    INTEGRAL_IS,
    antiderivatives,
    apart,
    linear_inside,
    over,
    plus_c,
    power_of,
    quadrature,
    scaled,
    solve_antiderivative,
    u_power,
    unread,
    when_asked,
)

SKILL = "bc-u6-substitution"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

DU = "du-factor"
LIMITS = "x-limits"
LEFT = "leftover-x"
RULE = "wrong-rule"
HALF = Fraction(1, 2)

VALUE = "What is the value of this integral?"

FORGOT = "The inside has its own derivative. Its constant must be divided out when dx becomes du."
MULTIPLIED = "This multiplies by the constant from du. Divide by it instead."
SIGN = "The sign of the constant is wrong."
OLD = "The constant divides by the old power, not by the new one."
NO_DIVIDE = "The constant does not divide by the new power."


def _indefinite(tex: str) -> list:
    return [math(rf"\int {tex}\,dx", display=True), paragraph(INTEGRAL_IS)]


def _choice(rng: Random, integrand: str, built: tuple, why: str, steps: list) -> Draft:
    """A choice among antiderivatives from ``square``'s key and three mistakes."""
    key, mistakes = built
    stem = _indefinite(integrand)
    return Draft(
        stem=stem,
        answer=distract.choices(
            plus_c(key),
            [(plus_c(tex), words, trap) for tex, words, trap in mistakes],
            why=why,
            show=math,
        ),
        explanation=steps,
        identity=plain_text(stem),
    )


def _slope(rng: Random, ks=(2, 3, 4, 5)) -> Fraction:
    """A constant k or 1/k, about half each, so that neither end of the order is the key."""
    k = rng.choice(ks)
    return Fraction(1, k) if rng.random() < 0.5 else Fraction(k)


ONCE = "The constant from du divides exactly once."


def _tops(rng: Random, unit: Fraction, s) -> tuple[int, list]:
    """The number in front of an integrand, and the three it is one of."""
    s = abs(Fraction(s))
    step = max(s.numerator, s.denominator)
    step = step if step > 1 else 2
    u = rng.choice((1, 2, 3))
    tops = [u * unit.denominator * step**n for n in range(3)]
    if tops[-1] > 150:
        raise Reject("a large constant in front")
    return rng.choice(tops), tops


def _from_du(ratio: Fraction, s, forgot: str = FORGOT) -> str:
    """What makes a constant ``ratio`` times the right one, where du = s dx."""
    s = abs(Fraction(s))
    return forgot if ratio == s else MULTIPLIED if ratio == s * s else ONCE


def _three(
    rng: Random, unit: Fraction, s, right: Callable, shapes: list, forgot: str = FORGOT
) -> tuple[int, str, list]:
    """(the number in front of the integrand, the key, three slips). ``unit`` times that number
    is the key's constant, and ``s`` is the constant from du.

    The stem's number is one of three, each a fixed factor times the one before, and two of the
    slips are the answers for the other two. So the options do not show which number the stem
    has, and no constant among them is more likely than another. The third slip is one of
    ``shapes`` for one of the three numbers.
    """
    top, tops = _tops(rng, unit, s)
    mistakes = [
        (right(other * unit), _from_du(Fraction(other, top), s, forgot), DU)
        for other in tops
        if other != top
    ]
    form, words, trap = rng.choice(shapes)
    other = rng.choice(tops)
    if other != top:
        words = f"{words} {_from_du(Fraction(other, top), s, forgot)}"
    mistakes.append((form(other * unit), words, trap))
    return top, right(top * unit), mistakes


# -- t1 easy ----------------------------------------------------------------


def _linear_power(rng: Random) -> Draft:
    s, c = _slope(rng), nonzero(rng, -7, 7)
    n = rng.choice((3, 4, 5, 6, -2, -3, HALF))
    inside = linear_inside(s, c)
    if n < 0 and s.denominator == 1 and gcd(int(s), c) > 1:
        raise Reject("the fraction would reduce")
    if n < 0 and s.denominator != 1:
        raise Reject("a fraction inside a fraction")
    if n == HALF and -c / s > 8:
        raise Reject("defined at too few of the points the solver looks at")
    up = n + 1
    unit = 1 / (s * up)

    def form(exponent):
        return lambda k: power_of(k, inside, exponent)

    shapes = [
        (form(n), "The power was not raised: integrating adds 1 to it.", RULE),
        (form(n - 1), "The power was lowered, as in a derivative. Integrating raises it.", RULE),
        (form(n + 2), "The power goes up by 1, not by 2.", RULE),
        (lambda k: form(up)(k * up / n), OLD, RULE),
        (lambda k: form(up)(k * up), NO_DIVIDE, RULE),
    ]
    if n == -2:
        shapes.pop(2)  # its power would be 0
    top, key, mistakes = _three(rng, unit, s, form(up), shapes)
    value = top * unit
    u_form = power_of(1, "u", n)
    return _choice(
        rng,
        power_of(top, inside, n),
        (key, mistakes),
        rf"With \(u = {inside}\), \({over(s)}\), then the power rule applies.",
        work(
            "Let u be the inside and change dx too.",
            rf"u = {inside}, \quad {over(s)}",
            rf"{mathwrite.term(top / s, r'\int ' + u_form)}\,du = "
            rf"{power_of(value, 'u', up)} + C",
        ),
    )


def _trig(name: str, argument: str) -> str:
    if " " in argument:
        return rf"\{name}\left({argument}\right)"
    return rf"\{name} {argument}"


def _under_inside(k: Fraction, body: str, slope: Fraction, constant: int) -> str:
    """``k`` times ``body`` over the inside, with one fraction bar and in lowest terms."""
    common = gcd(int(slope), constant)
    k = Fraction(k) / common
    slope, constant = slope / common, constant // common
    return frac(
        mathwrite.term(k.numerator, body),
        linear_inside(slope * k.denominator, constant * k.denominator),
    )


OTHER_FUNCTION = {
    "sin": "This is the integral of a cosine. A sine integrates to minus the cosine.",
    "cos": "This is the integral of a sine. A cosine integrates to the sine.",
}


def _wave(rng: Random) -> Draft:
    """A sine, a cosine, e^x or 1/x with a linear inside."""
    kind = rng.choice(("sin", "cos", "exp", "recip"))
    if kind == "recip":
        return _reciprocal(rng)
    s = _slope(rng, (2, 3, 4, 5, 6))
    c = rng.choice((0, nonzero(rng, -5, 5)))
    argument = linear_inside(s, c)

    def form(body: str):
        return lambda k: scaled(k, body)

    if kind == "exp":
        unit = 1 / s
        body = rf"e^{{{argument}}}"
        raised = rf"e^{{{linear_inside(s, c + 1)}}}"
        shapes = [
            (
                form(raised),
                r"The exponent does not change: \(e^{u}\) is its own antiderivative.",
                RULE,
            ),
        ]
        if s.denominator == 1:
            shapes.append(
                (
                    lambda k: _under_inside(k, body, s, c),
                    "Here x stands under the bar. Only the derivative of the inside, a "
                    "constant, divides.",
                    RULE,
                )
            )
        printed = body
        rule = r"\int e^{u}\,du = e^{u} + C"
    else:
        unit = (-1 if kind == "sin" else 1) / s
        turned = _trig("cos" if kind == "sin" else "sin", argument)
        same = _trig(kind, argument)
        body = turned
        # With its own sign, as the other integral has it: the sign then tells nothing.
        shapes = [
            (lambda k: scaled(-k, same), OTHER_FUNCTION[kind], RULE),
            (lambda k: scaled(-k, body), SIGN, RULE),
        ]
        printed = same
        rule = (
            r"\int \sin u\,du = -\cos u + C" if kind == "sin" else r"\int \cos u\,du = \sin u + C"
        )
    top, key, mistakes = _three(rng, unit, s, form(body), shapes)
    return _choice(
        rng,
        mathwrite.term(top, printed),
        (key, mistakes),
        rf"With \(u = {argument}\), \({over(s)}\).",
        work(
            "Let u be the inside and change dx too.",
            rf"u = {argument}, \quad {over(s)}",
            rule,
        ),
    )


def _reciprocal(rng: Random) -> Draft:
    k, c = rng.choice((2, 3, 4, 5, 6, 7)), nonzero(rng, -9, 9)
    if gcd(k, c) > 1:
        raise Reject("the fraction would reduce")
    inside = mathwrite.linear(k, c)

    def log(argument: str):
        return lambda q: scaled(q, rf"\ln\left|{argument}\right|")

    shapes = [
        (log("x"), "The whole bottom belongs inside the logarithm, not x alone.", RULE),
        (
            lambda q: power_of(q, inside, -2),
            "The integral of 1/u is a logarithm: the power rule does not apply to it.",
            RULE,
        ),
    ]
    top, key, mistakes = _three(rng, Fraction(1, k), k, log(inside), shapes)
    value = Fraction(top, k)
    return _choice(
        rng,
        frac(str(top), inside),
        (key, mistakes),
        rf"With \(u = {inside}\), \(dx = \frac{{du}}{{{k}}}\).",
        work(
            "Let u be the bottom and change dx too.",
            rf"u = {inside}, \quad dx = \frac{{du}}{{{k}}}",
            rf"{mathwrite.term(value, r'\int \frac{1}{u}\,du')} = "
            rf"{scaled(value, r'\ln\left|u\right|')} + C",
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _term_x(m: int) -> str:
    return "x" if m == 1 else rf"x^{{{m}}}"


def _inside_of(s: Fraction, m: int, c: int) -> str:
    """s x^m + c, printed with the positive part first."""
    if s < 0:
        return f"{c} - {mathwrite.term(-s, _term_x(m))}"
    head = scaled(s, _term_x(m))
    return head if not c else f"{head} {'+' if c > 0 else '-'} {abs(c)}"


def _inner_power(rng: Random) -> Draft:
    """x^(m-1) times a power of x^m + c: the derivative of the inside stands beside it."""
    m = rng.choice((2, 3))
    s = rng.choice(
        (1, 2, 3, Fraction(1, 4), Fraction(1, 6), -1, -1)
        if m == 2
        else (1, 2, Fraction(1, 6), Fraction(1, 9), -1)
    )
    s = Fraction(s)
    c = rng.choice((4, 9, 16, 25)) if s < 0 else nonzero(rng, -9, 9)
    n = rng.choice((3, 4, 5, 6, -2, -3, HALF, -HALF, -1))
    d = m * s
    if d == 1:
        raise Reject("nothing to divide out")
    if n < 0 and s.denominator != 1:
        raise Reject("a fraction inside a fraction")
    if n < 0 and gcd(int(s), c) > 1:
        raise Reject("the fraction would reduce")
    front = _term_x(m - 1)
    inside = _inside_of(s, m, c)
    part = _term_x(m)
    kept = "The factor beside the inside belongs to du, so it does not stay in the answer."
    put_back = "u came back as a power of x alone. Put back the whole inside."

    if n == -1:
        unit = 1 / d
        log = rf"\ln\left|{inside}\right|"

        def right(q):
            return scaled(q, log)

        shapes = [
            (
                lambda q: scaled(q, rf"\ln\left|{part}\right|"),
                put_back,
                RULE,
            ),
            (lambda q: scaled(q, part + log), kept, LEFT),
            (
                lambda q: power_of(q, inside, -2),
                "The integral of 1/u is a logarithm, not another power.",
                RULE,
            ),
        ]
    else:
        up = n + 1
        unit = 1 / (d * up)

        def right(q):
            return power_of(q, inside, up)

        shapes = [
            (
                lambda q: power_of(q, "x", m * up),
                put_back,
                RULE,
            ),
            (lambda q: power_of(q, inside, up, part), kept, LEFT),
            (lambda q: power_of(q, inside, n), "The power was not raised.", RULE),
            (
                lambda q: power_of(q, inside, up + 1),
                "The power goes up by 1, not by 2.",
                RULE,
            ),
        ]
        if n == -2:
            # Its power would be 0, and x^m over the inside is a right constant over the inside
            # less a constant: the same answer as another option.
            shapes = shapes[:1] + shapes[2:-1]
        shapes += [
            (lambda q: right(q * up / n), OLD, RULE),
            (lambda q: right(q * up), NO_DIVIDE, RULE),
        ]
    if d < 0:
        shapes.append((lambda q: right(-q), SIGN, RULE))
    top, key, mistakes = _three(rng, unit, d, right, shapes)
    value = top * unit
    if n == -1:
        integrand = frac(mathwrite.term(top, front), inside)
        u_part = r"\int \frac{1}{u}\,du"
        result = scaled(value, r"\ln\left|u\right|")
    else:
        integrand = power_of(top, inside, n, front)
        u_part = r"\int " + power_of(1, "u", n) + r"\,du"
        result = power_of(value, "u", up)
    du = rf"du = {mathwrite.term(d, front)}\,dx"
    return _choice(
        rng,
        integrand,
        (key, mistakes),
        rf"With \(u = {inside}\), \({du}\).",
        work(
            "The factor beside the inside is its derivative, up to a constant.",
            rf"u = {inside}, \quad {du}",
            rf"{mathwrite.term(top / d, u_part)} = {result} + C",
        ),
    )


def _chain(rng: Random) -> Draft:
    """An exponential, sine, cosine, power of a sine or cosine, or of a logarithm."""
    kind = rng.choice(("exp", "exp", "cos", "sin", "sinpow", "cospow", "sinpow", "lnpow", "frac"))
    if kind in ("exp", "cos", "sin"):
        return _outer_of_power(rng, kind)
    if kind in ("sinpow", "cospow"):
        return _trig_power(rng, kind == "sinpow")
    if kind == "lnpow":
        return _log_power(rng)
    return _exp_fraction(rng)


def _outer_of_power(rng: Random, kind: str) -> Draft:
    m = rng.choice((2, 3))
    s = Fraction(rng.choice((1, 2, Fraction(1, 4), -1) if m == 2 else (1, 2, Fraction(1, 6), -1)))
    if kind != "exp" and s < 0:
        raise Reject("a negative angle")
    d = m * s
    if d == 1:
        raise Reject("nothing to divide out")
    front = _term_x(m - 1)
    part = _term_x(m)
    inside = _inside_of(s, m, 0) if s > 0 else f"-{part}"
    higher = scaled(s / (m + 1), _term_x(m + 1))

    def outer(name: str, argument: str) -> str:
        return rf"e^{{{argument}}}" if name == "exp" else rf"\{name} {argument}"

    def form(name: str, argument: str = inside, beside: str = ""):
        body = outer(name, argument)
        if beside:
            body = f"{beside} {body}" if name == "exp" else f"{beside}{body}"
        return lambda q: scaled(q, body)

    anti, sign = {"exp": ("exp", 1), "sin": ("cos", -1), "cos": ("sin", 1)}[kind]
    inner = outer(kind, inside)
    shapes = [
        (
            form(anti, beside=part),
            "The factor outside belongs to du, so it does not stay in the answer.",
            LEFT,
        ),
        (
            form(anti, higher),
            "The inside was integrated too. It stays as it is: only du uses the outside factor.",
            RULE,
        ),
    ]
    plain = "x" if s == 1 else scaled(s, "x")
    shapes.append((form(anti, plain), rf"u was put back wrongly: it is \({inside}\).", RULE))
    if kind != "exp":
        shapes.append((lambda q: scaled(-q, rf"\{kind} {inside}"), OTHER_FUNCTION[kind], RULE))
    if kind != "exp" or d < 0:
        shapes.append((lambda q: form(anti)(-q), SIGN, RULE))
    top, key, mistakes = _three(rng, sign / d, d, form(anti), shapes)
    value = sign * top / d
    integrand = mathwrite.term(top, f"{front} {inner}" if kind == "exp" else rf"{front}{inner}")
    name = {"exp": "e^{u}", "cos": r"\cos u", "sin": r"\sin u"}[kind]
    result = {"exp": "e^{u}", "cos": r"\sin u", "sin": r"\cos u"}[kind]
    du = rf"du = {mathwrite.term(d, front)}\,dx"
    u_part = rf"\int {mathwrite.term(top, name)}\,du"
    return _choice(
        rng,
        integrand,
        (key, mistakes),
        rf"With \(u = {inside}\), \({du}\).",
        work(
            "The factor outside is the derivative of the inside, up to a constant.",
            rf"u = {inside}, \quad {du}",
            rf"{mathwrite.term(1 / d, u_part)} = {scaled(value, result)} + C",
        ),
    )


def _trig_power(rng: Random, sine: bool) -> Draft:
    s = _slope(rng)
    n = rng.choice((2, 3, 4, 5, 6))
    arg = linear_inside(s, 0)
    wrapped = rf"\left({arg}\right)" if s.denominator != 1 else f" {arg}"
    base, partner = ("sin", "cos") if sine else ("cos", "sin")
    sign = 1 if sine else -1
    up = n + 1

    def powered(name: str, exponent: int) -> str:
        return rf"\{name}^{{{exponent}}}{wrapped}"

    def form(body: str):
        return lambda q: scaled(q, body)

    unit = sign / (s * up)
    shapes = [
        (
            form(rf"{powered(base, up)}\{partner}{wrapped}"),
            "The other factor is part of du, so it does not stay in the answer.",
            LEFT,
        ),
        (form(powered(base, up + 1)), "Each factor was integrated: the other one is du.", LEFT),
        (form(powered(base, n)), "The power was not raised.", RULE),
        (
            form(rf"\{base}^{{{up}}} x"),
            rf"u was put back wrongly: it is \(\{base}{wrapped}\).",
            RULE,
        ),
    ]
    shapes += [
        (lambda q: scaled(q * up / n, powered(base, up)), OLD, RULE),
        (lambda q: scaled(q * up, powered(base, up)), NO_DIVIDE, RULE),
        (lambda q: scaled(-q, powered(base, up)), SIGN, RULE),
    ]
    top, key, mistakes = _three(rng, unit, s, form(powered(base, up)), shapes)
    value = top * unit
    integrand = mathwrite.term(top, rf"{powered(base, n)}\{partner}{wrapped}")
    du = rf"du = {mathwrite.term(sign * s, rf'\{partner}{wrapped}')}\,dx"
    return _choice(
        rng,
        integrand,
        (key, mistakes),
        rf"With \(u = \{base}{wrapped}\), \({du}\).",
        work(
            "Let u be the function that is raised to the power.",
            rf"u = \{base}{wrapped}, \quad {du}",
            rf"{mathwrite.term(sign * top / s, rf'\int u^{{{n}}}\,du')} = "
            rf"{scaled(value, f'u^{{{up}}}')} + C",
        ),
    )


def _log_power(rng: Random) -> Draft:
    n = rng.choice((2, 3, 4, 5, 6, 7))
    up = n + 1
    log = r"\ln x"

    def form(exponent: int):
        return lambda q: scaled(q, u_power(log, exponent))

    shapes = [
        (
            lambda q: scaled(q, frac(u_power(log, up), "x")),
            "The factor 1/x belongs to du, so it does not stay in the answer.",
            LEFT,
        ),
        (form(up + 1), "Each factor was integrated: 1/x is part of du.", LEFT),
        (form(n), "The power was not raised.", RULE),
        (
            lambda q: scaled(q, u_power("x", up)),
            r"u was put back wrongly: it is \(\ln x\).",
            RULE,
        ),
    ]
    shapes.append((lambda q: form(up)(q * up / n), OLD, RULE))
    top, key, mistakes = _three(rng, Fraction(1, up), up, form(up), shapes, NO_DIVIDE)
    value = Fraction(top, up)
    return _choice(
        rng,
        frac(mathwrite.term(top, u_power(log, n)), "x"),
        (key, mistakes),
        r"With \(u = \ln x\), \(du = \frac{dx}{x}\).",
        work(
            "The factor 1/x is the derivative of the logarithm.",
            r"u = \ln x, \quad du = \frac{dx}{x}",
            rf"{mathwrite.term(top, rf'\int u^{{{n}}}\,du')} = "
            rf"{scaled(value, f'u^{{{up}}}')} + C",
        ),
    )


def _exp_fraction(rng: Random) -> Draft:
    s = _slope(rng)
    c = rng.choice((1, 2, 3, 4, 5, 7, 9))
    head = rf"e^{{{linear_inside(s, 0)}}}"
    bottom = f"{head} + {c}"
    log = rf"\ln\left({bottom}\right)"

    def form(body: str):
        return lambda q: scaled(q, body)

    shapes = [
        (
            form(rf"\ln\left(e^{{x}} + {c}\right)"),
            rf"u was put back wrongly: it is \({bottom}\).",
            RULE,
        ),
        (
            form(head + log),
            "The top is part of du, so it does not stay in the answer.",
            LEFT,
        ),
        (
            lambda q: power_of(q, bottom, -2),
            "The integral of 1/u is a logarithm, not another power.",
            RULE,
        ),
    ]
    top, key, mistakes = _three(rng, 1 / s, s, form(log), shapes)
    value = top / s
    numerator = mathwrite.term(top, head)
    return _choice(
        rng,
        frac(numerator, bottom),
        (key, mistakes),
        rf"With \(u = {bottom}\), the top is du up to a constant.",
        work(
            "The top is the derivative of the bottom, up to a constant.",
            rf"u = {bottom}, \quad du = {mathwrite.term(s, head)}\,dx",
            rf"{mathwrite.term(value, r'\int \frac{1}{u}\,du')} = "
            rf"{scaled(value, r'\ln u')} + C",
        ),
    )


# -- t1 hard ----------------------------------------------------------------


def _two(c1, p1, c2, p2, base: str) -> str:
    """c1·base^p1 + c2·base^p2, the sign of the second joined."""
    first = power_of(c1, base, p1)
    second = power_of(c2, base, p2)
    if second.startswith("-"):
        return f"{first} - {second[1:]}"
    return f"{first} + {second}"


def _two_terms(rng: Random, c1, c2, p1, p2, inside: str, slips: list, divisors: list) -> tuple:
    """A 2 by 2 for an answer in two powers: what stands for the constant term of the leftover
    factor, and what the two powers are divided by.

    ``slips`` are wrong constant terms ``(value, words)`` for ``r`` in ``p·u + r`` and
    ``divisors`` are ``(first, second(number), words)`` for the two coefficients, the second as
    a function of the constant term, so that it applies to a wrong one too.
    """
    first_top, r = c1[0], c2[0]
    right1, right2 = first_top / c1[1], r / c2[1]
    usable = [row for row in slips if row[0] != 0 and row[0] != r]
    larger = rng.random() < 0.5
    sided = [row for row in usable if (row[0] > r) == larger]
    if not sided:
        raise Reject("no slip on the drawn side")
    wrong_r, slip_words = rng.choice(sided)
    # Half of the slips keep the first coefficient, so that the smallest one is not the key.
    keeping = [row for row in divisors if row[0] == right1]
    changing = [row for row in divisors if row[0] != right1]
    if rng.random() < 0.65:
        # Larger or smaller than the right one, drawn first: most slips here make it larger.
        low = rng.random() < 0.5
        keeping = [row for row in keeping if (abs(row[1](r)) < abs(right2)) == low] or keeping
        wrong1, wrong2, words = rng.choice(keeping)
    else:
        wrong1, wrong2, words = rng.choice(changing)

    def g(one, two) -> str:
        return _two(one, p1, two, p2, inside)

    key = g(right1, right2)
    mistakes = [
        (g(right1, wrong_r / c2[1]), slip_words, LEFT),
        (g(wrong1, wrong2(r)), words, RULE),
        (g(wrong1, wrong2(wrong_r)), f"{words} {slip_words}", RULE),
    ]
    if len({key, *(row[0] for row in mistakes)}) != 4:
        raise Reject("two options alike")
    return key, mistakes


def _divisors(one, first, second, n) -> list:
    """Slips in dividing the two powers. ``one`` stands before the higher power in u, and each
    second function takes what stands before the lower one."""
    c1 = one / first
    return [
        (one, lambda k: k, "The powers were raised but not divided by."),
        (first * one, lambda k: k * second, "The new power multiplied: it divides."),
        (one / second, lambda k: k / n, "Each power was divided by the old power."),
        (one / second, lambda k: k / first, "The two new powers were swapped."),
        (c1, lambda k: k, "The second term was not divided by its new power."),
        (c1, lambda k: k / first, "The second term was divided by the first term's power."),
        (c1, lambda k: k / n, "The second term was divided by the old power."),
        (c1, lambda k: k * second, "The second term was multiplied by its new power."),
    ]


def _factor_text(p: int, q: int, x: str = "x") -> str:
    """``p·x + q`` with a positive term first: 2x + 1, 3 - x, 4u."""
    head = mathwrite.term(p, x)
    if not q:
        return head
    if p < 0 and q > 0:
        return f"{q} - {mathwrite.term(-p, x)}"
    return f"{head} {'+' if q > 0 else '-'} {abs(q)}"


def _constant_term(rng: Random, second: Fraction) -> int:
    """The constant of the leftover factor once it is written in u: either sign."""
    if rng.random() < 0.25:
        # A multiple of the new power: the right second term is then short, and the slips long.
        return rng.choice((-1, 1)) * second.numerator
    return nonzero(rng, -9, 9)


def _leftover(rng: Random) -> Draft:
    """A factor p·x + q is left over after u = the inside, and must be written in u."""
    kind = rng.choice(("power", "power", "root", "root", "under", "square"))
    if kind == "square":
        return _leftover_square(rng)
    a = nonzero(rng, -7, 7)
    n = {"root": HALF, "under": -HALF}.get(kind) or rng.choice((4, 5, 6, 7))
    first, second = n + 2, n + 1
    p = rng.choice((1, 1, -1, -1, 2, -2))
    # x = u - a, so p·x + q = p·u + r with r = q - p·a.
    r = _constant_term(rng, second)
    q = r + p * a
    if abs(q) > 12:
        raise Reject("a large constant")
    inside = mathwrite.shift("x", -a)
    leftover = _factor_text(p, q)
    in_u = _factor_text(p, r, "u")
    told = rf"In \(u\) the factor \({leftover}\) is \({in_u}\)"
    slips = [
        (q, rf"{told}: \(x\) is not \(u\)."),
        (q + p * a, rf"{told}: \(x = {mathwrite.shift('u', a)}\), with that sign."),
        (-r, f"{told}: the two numbers were subtracted in the wrong order."),
    ]
    if p != 1:
        slips.append((q - a, f"{told}: the number in front of x multiplies both terms."))
    divisors = _divisors(Fraction(p), first, second, n)
    integrand = power_of(p, inside, n, "x") if not q else rf"\left({leftover}\right)"
    if q:
        integrand += power_of(1, inside, n)
    product = rf"\left({in_u}\right){power_of(1, 'u', n)}"
    if n == -HALF:
        integrand = frac(leftover, rf"\sqrt{{{inside}}}")
        product = frac(in_u, r"\sqrt{u}")
    moved = rf"x = {mathwrite.shift('u', a)}"
    c1, c2 = Fraction(p) / first, Fraction(r) / second
    result = _two(c1, first, c2, second, "u")
    return _choice(
        rng,
        integrand,
        _two_terms(
            rng, (Fraction(p), first), (Fraction(r), second), first, second, inside, slips, divisors
        ),
        rf"With \(u = {inside}\), \({moved}\).",
        work(
            "Let u be the inside, then write the whole leftover factor in u too.",
            rf"u = {inside}, \quad {moved}, \quad {leftover} = {in_u}",
            rf"\int {product}\,du = {result} + C",
        ),
    )


def _leftover_square(rng: Random) -> Draft:
    """x times p·x^2 + q is left over after u = x^2 + c."""
    c = rng.choice((-5, -4, -3, -2, -1, 1, 2, 3, 4, 5))
    n = rng.choice((3, 4, 5, 6, HALF))
    first, second = n + 2, n + 1
    p = rng.choice((1, 1, -1, -1, 2, -2))
    r = _constant_term(rng, second)
    q = r + p * c
    if abs(q) > 12:
        raise Reject("a large constant")
    inside = mathwrite.polynomial({2: 1, 0: c})
    leftover = _factor_text(p, q, "x^{2}")
    in_u = _factor_text(p, r, "u")
    told = rf"In \(u\) the factor \({leftover}\) is \({in_u}\)"
    slips = [
        (q, rf"{told}: \(x^{{2}}\) is not \(u\)."),
        (q + p * c, rf"{told}: \(x^{{2}} = {mathwrite.shift('u', c)}\), with that sign."),
        (-r, f"{told}: the two numbers were subtracted in the wrong order."),
    ]
    if p != 1:
        slips.append((q - c, rf"{told}: the number in front of \(x^{{2}}\) multiplies both terms."))
    half = Fraction(1, 2)
    divisors = _divisors(p * half, first, second, n)
    divisors.append(
        (Fraction(p) / first, lambda k: 2 * k / second, r"\(du = 2x\,dx\), so a half was lost.")
    )
    if q:
        integrand = rf"x\left({leftover}\right){power_of(1, inside, n)}"
    else:
        integrand = power_of(p, inside, n, "x^{3}")
    taken = rf"x^{{2}} = {mathwrite.shift('u', c)}"
    product = rf"\frac{{1}}{{2}}\int \left({in_u}\right){power_of(1, 'u', n)}\,du"
    result = _two(p * half / first, first, r * half / second, second, "u")
    return _choice(
        rng,
        integrand,
        _two_terms(
            rng,
            (p * half, first),
            (r * half, second),
            first,
            second,
            inside,
            [(value * half, words) for value, words in slips],
            divisors,
        ),
        rf"With \(u = {inside}\), \({taken}\) and \(x\,dx = \frac{{du}}{{2}}\).",
        work(
            "Let u be the inside: one x goes into du, the rest of the factor is written in u.",
            rf"u = {inside}, \quad x\,dx = \frac{{du}}{{2}}, \quad {leftover} = {in_u}",
            rf"{product} = {result} + C",
        ),
    )


def _log_bottom(rng: Random, a: int) -> Draft:
    """x^(2m-1) over a² + x^(2m): it looks like an arctangent, and is a logarithm."""
    m = rng.choice((1, 2, 3))
    front = _term_x(2 * m - 1)
    bottom = rf"{a * a} + x^{{{2 * m}}}"
    log = rf"\ln\left({bottom}\right)"
    u = _term_x(m)

    def form(body: str):
        return lambda q: scaled(q, body)

    def angle(over_: int) -> str:
        return u if over_ == 1 else frac(u, str(over_))

    if m == 1:
        arctan = (
            "The arctangent form has a number on top. Here the top is the derivative of the bottom."
        )
    else:
        arctan = (
            rf"The arctangent form needs \({_term_x(m - 1)}\) on top. Here the top is the "
            "derivative of the whole bottom."
        )
    shapes = [(form(rf"\arctan\left({angle(a)}\right)"), arctan, RULE)]
    if a > 1:
        shapes += [
            (form(rf"\arctan\left({u}\right)"), arctan, RULE),
            (
                form(rf"\ln\left(x^{{{2 * m}}}\right)"),
                "u is the whole bottom, with its number.",
                RULE,
            ),
        ]
    shapes.append(
        (
            lambda q: power_of(q, bottom, -1),
            "The integral of 1/u is a logarithm, not another power.",
            RULE,
        )
    )
    top, key, mistakes = _three(rng, Fraction(1, 2 * m), 2 * m, form(log), shapes)
    value = Fraction(top, 2 * m)
    integrand = frac(mathwrite.term(top, front), bottom)
    return _choice(
        rng,
        integrand,
        (key, mistakes),
        rf"With \(u = {bottom}\), the top is du up to a constant.",
        work(
            "Before using an inverse form, see whether the top is the derivative of the bottom.",
            rf"u = {bottom}, \quad du = {mathwrite.term(2 * m, front)}\,dx",
            rf"\int {integrand}\,dx = {form(log)(value)} + C",
        ),
    )


def _inverse(rng: Random) -> Draft:
    """An arctangent or arcsine once the inside is named."""
    kind = rng.choice(("power", "power", "asin", "asin", "exp", "trig", "trig", "log", "log"))
    a = rng.choice((1, 2, 3, 4, 5))
    if kind == "log":
        return _log_bottom(rng, a)
    sign = 1
    if kind in ("power", "asin"):
        m = rng.choice((2, 3))
        front = _term_x(m - 1)
        u = _term_x(m)
    elif kind == "exp":
        m = rng.choice((1, 2, 3, 4))
        u = rf"e^{{{mathwrite.term(m, 'x')}}}"
        front = u
    else:
        m = 1
        sine = rng.random() < 0.5
        u = r"\sin x" if sine else r"\cos x"
        front = r"\cos x" if sine else r"\sin x"
        sign = 1 if sine else -1
    name = "arcsin" if kind == "asin" else "arctan"
    scale = 1 if kind == "asin" else a  # the arctangent form carries 1/a

    def angle(over_: int, inner: str = u) -> str:
        return inner if over_ == 1 else frac(inner, str(over_))

    def form(argument: str, function: str = name):
        return lambda q: scaled(q, rf"\{function}\left({argument}\right)")

    shapes = [(form(angle(a, "x")), "The inside of the form is the whole of u, not x.", RULE)]
    if a > 1:
        shapes += [
            (form(u), r"Inside, u is divided by a.", RULE),
            (form(angle(a * a)), r"\(a^{2}\) is the number in the bottom, so use a.", RULE),
        ]
    if kind == "asin":
        square_of_u = rf"x^{{{2 * m}}}"
        below = rf"\sqrt{{{a * a} - {square_of_u}}}"
        shapes.append((form(angle(a), "arctan"), "The arctangent form has no root below.", RULE))
        rule = r"\int \frac{du}{\sqrt{a^{2} - u^{2}}} = \arcsin\left(\frac{u}{a}\right) + C"
    else:
        if kind == "exp":
            bottom = rf"{a * a} + e^{{{mathwrite.term(2 * m, 'x')}}}"
        elif kind == "trig":
            bottom = rf"{a * a} + \{u[1:4]}^{{2}} x"
        else:
            bottom = rf"{a * a} + x^{{{2 * m}}}"
        below = bottom
        log = rf"\ln\left({bottom}\right)"
        shapes += [
            (
                lambda q: scaled(q, log),
                "A logarithm needs the derivative of the bottom on top, and it is not there.",
                RULE,
            ),
            (form(angle(a), "arcsin"), "The arcsine form has a root in the bottom.", RULE),
        ]
        rule = r"\int \frac{du}{a^{2} + u^{2}} = \frac{1}{a}\arctan\left(\frac{u}{a}\right) + C"
    du = {1: front, -1: f"-{front}"}[sign] if kind == "trig" else mathwrite.term(m, front)
    if kind == "trig":
        shapes.append((lambda q: form(angle(a))(-q), SIGN, RULE))
    unit = Fraction(sign, m * scale)
    top, key, mistakes = _three(rng, unit, m * scale, form(angle(a)), shapes)
    value = top * unit
    integrand = frac(mathwrite.term(top, front), below)
    return _choice(
        rng,
        integrand,
        (key, mistakes),
        rf"With \(u = {u}\), this is a standard inverse form.",
        work(
            rf"Name the inside u and match the standard form with a = {a}.",
            rf"u = {u}, \quad du = {du}\,dx",
            rule,
            rf"\int {integrand}\,dx = {form(angle(a))(value)} + C",
        ),
    )


# -- t2 easy ----------------------------------------------------------------


def _definite(low, high, body: str, variable: str = "x") -> str:
    return rf"\int_{{{low}}}^{{{high}}} {body}\,d{variable}"


def _typed_value(tex: str, key: Fraction, mistakes, explanation: list) -> Draft:
    if key.denominator > 60 or abs(key) > 200:
        raise Reject("an awkward value")
    unread(key, tex, mistakes)
    return typed([math(tex, display=True), VALUE], key, mistakes, explanation)


def _linear_definite(rng: Random) -> Draft:
    """A linear inside with limits, typed."""
    k = rng.choice((2, 3, 4))
    s = Fraction(1, k) if rng.random() < 0.5 else Fraction(k)
    c = rng.choice((-2, -1, 0, 1, 2, 3))
    b = rng.choice((1, 2, 3)) * (k if s < 1 else 1)
    low, high = Fraction(c), s * b + c
    if high == low or abs(high) > 7 or low == -high:
        raise Reject("an awkward pair of limits")
    kind = rng.choice(("power", "power", "power", "root"))
    inside = linear_inside(s, c)
    if kind == "root":
        roots_ = [isqrt(int(v)) if v >= 0 and v.denominator == 1 else None for v in (low, high)]
        if any(r is None or r * r != v for r, v in zip(roots_, (low, high))):
            raise Reject("no whole roots")
        u_low, u_high = roots_
        anti_low, anti_high = Fraction(2 * u_low**3, 3), Fraction(2 * u_high**3, 3)
        x_value = Fraction(2 * isqrt(b) ** 3, 3)
        if isqrt(b) ** 2 != b:
            x_value = None
        integrand = rf"\sqrt{{{inside}}}"
        wrong_integrand = Fraction(u_high - u_low)
        in_u = r"\sqrt{u}"
    else:
        n = rng.choice((2, 3, 4))
        up = n + 1
        anti_low, anti_high = low**up / up, high**up / up
        x_value = Fraction(b**up, up)
        integrand = u_power(inside, n)
        wrong_integrand = high**n - low**n
        in_u = f"u^{{{n}}}"
    key = (anti_high - anti_low) / s
    plain = anti_high - anti_low
    mistakes = []
    if x_value is not None:
        mistakes.append(
            (
                x_value / s,
                rf"These are the limits of x. In u they are {low} and {high}.",
                LIMITS,
            )
        )
    mistakes += [
        (plain, "The constant from du was left out: dx is not du.", DU),
        (plain * s, "du = (constant) dx, so divide by the constant instead.", DU),
        (anti_high / s, "Subtract the value at the lower limit too: it is not 0.", LIMITS),
        (wrong_integrand, "The limits were put into the integrand. Integrate first.", RULE),
    ]
    bounds = rf"u = {inside}: \quad x = 0 \to u = {low}, \quad x = {b} \to u = {high}"
    return _typed_value(
        _definite(0, b, integrand),
        key,
        mistakes,
        work(
            "Change the limits with the variable.",
            bounds,
            rf"{mathwrite.term(1 / s, rf'\int_{{{low}}}^{{{high}}} {in_u}')}\,du"
            rf" = {mathwrite.number(key)}",
        ),
    )


def _outer(body: str, inner: str) -> str:
    """The rewrite families' integrand: a function of ``inner``."""
    wrapped = inner if len(inner) == 1 else rf"\left({inner}\right)"
    spaced = f" {inner}" if len(inner) == 1 else wrapped
    return body.replace("[U]", wrapped).replace("(U)", spaced).replace("U", inner)


_FUNCTIONS = (
    ("exp", r"e^{U}"),
    ("sin", r"\sin(U)"),
    ("cos", r"\cos(U)"),
    ("root", r"\sqrt{U}"),
    ("power", r"[U]^{4}"),
)


def _one_limits(rng: Random, right: tuple, printed: tuple, rows: list) -> tuple:
    """One wrong pair of limits as ``(low, high, words)``: the pair still in x about a third of
    the time, a pair with one end changed now and then, else one whose upper limit is the larger
    or the smaller as a coin says."""
    pick = rng.random()
    if pick < 0.35 and printed[:2] != right:
        return printed
    rows = [row for row in rows if row[:2] != right]
    if pick > 0.85:
        fitting = [row for row in rows if row[1] == right[1]]
    else:
        larger = rng.random() < 0.5
        fitting = [row for row in rows if row[1] != right[1] and (row[1] > right[1]) == larger]
    if not fitting:
        raise Reject("no limits on the drawn side")
    return rng.choice(fitting)


def _rewrite(
    rng: Random,
    stem_tex: str,
    u_text: str,
    factor,
    wrong_factors: list,
    limits: tuple,
    wrong_limits: tuple,
    body: Callable,
    steps,
    why: str,
) -> Draft:
    """A choice among integrals in u, checked apart by quadrature: the right limits with three
    factors, and one of the three with wrong limits. ``wrong_factors`` are (factor, words,
    trap), ``wrong_limits`` (low, high, words)."""
    stem = [
        math(stem_tex, display=True),
        paragraph(rf"Use \(u = {u_text}\)."),
        paragraph(EQUAL_TO),
    ]
    low, high, limit_words = wrong_limits
    if (low, high) == limits:
        raise Reject("these limits are right")
    key = body(factor, *limits)
    mistakes = [(body(other, *limits), words, trap) for other, words, trap in wrong_factors]
    beside, words, _ = rng.choice([(factor, "", None), *wrong_factors])
    mistakes.append((body(beside, low, high), f"{limit_words} {words}".strip(), LIMITS))
    apart([quadrature(tex) for tex in (key, *(row[0] for row in mistakes))])
    return Draft(
        stem=stem,
        answer=distract.choices(key, mistakes, why=why, show=math),
        explanation=steps,
        identity=plain_text(stem),
    )


def _scaled_integral(factor: Fraction, low, high, body: str) -> str:
    """``factor`` times the integral in u."""
    return mathwrite.term(factor, _definite(low, high, body, "u"))


def _linear_rewrite(rng: Random) -> Draft:
    """The same integral in u with a linear inside: the factor and both limits."""
    k = rng.choice((2, 3, 4, 5))
    s = Fraction(1, k) if rng.random() < 0.5 else Fraction(k)
    c = nonzero(rng, -3, 4)
    step = k if s < 1 else 1
    x_low = rng.choice((0, 0, step))
    x_high = x_low + rng.choice((1, 2)) * step
    name, shape = rng.choice(_FUNCTIONS)
    inside = linear_inside(s, c)
    low, high = s * x_low + c, s * x_high + c
    if high > 9:
        raise Reject("limits out of range")
    if name == "root" and low < 0:
        raise Reject("outside the root")

    def t(factor, lo, hi) -> str:
        return _scaled_integral(factor, _num(lo), _num(hi), _outer(shape, "u"))

    top, tops = _tops(rng, 1 / s, s)
    factors = [
        (other / s, _from_du(Fraction(other, top), s, "dx is not du: divide by the constant."), DU)
        for other in tops
        if other != top
    ]
    printed = (x_low, x_high, "The limits are still those of x: put each into u.")
    rows = [
        (
            s * x_low,
            s * x_high,
            "The limits lost the constant in u: put x into all of u.",
        ),
        (
            (x_low - c) / s,
            (x_high - c) / s,
            "These solve u = an old limit for x. Put x into u instead.",
        ),
        (low, x_high, "Only the lower limit was changed. Put both into u."),
        (x_low, high, "Only the upper limit was changed. Put both into u."),
    ]
    return _rewrite(
        rng,
        _definite(x_low, x_high, mathwrite.term(top, _outer(shape, inside))),
        inside,
        top / s,
        factors,
        (low, high),
        _one_limits(rng, (low, high), printed, rows),
        t,
        work(
            "Change dx and both limits.",
            rf"u = {inside}, \quad {over(s)}",
            rf"x = {x_low} \to u = {_num(low)}, \quad x = {x_high} \to u = {_num(high)}",
        ),
        "The factor comes from dx, and each limit is the value of u there.",
    )


def _num(value) -> str:
    return mathwrite.number(Fraction(value))


# -- t2 medium --------------------------------------------------------------


def _composite_definite(rng: Random) -> Draft:
    """x^(m-1) times a function of x^m + c between limits, typed."""
    if rng.random() < 0.3:
        return _log_definite(rng)
    m = 2
    c = rng.choice((1, 2, 3, 4, 5, 9, 16))
    b = rng.choice((1, 2, 3, 4))
    low, high = Fraction(c), Fraction(b * b + c)
    kind = rng.choice(("power", "power", "under", "root"))
    inside = f"x^{{{m}}} + {c}"
    if kind == "power":
        n = rng.choice((1, 2, 3))
        if high > 12 or (n == 3 and high > 7):
            raise Reject("large numbers")
        up = n + 1
        anti_low, anti_high = low**up / up, high**up / up
        x_value = Fraction(b**up, up)
        integrand = f"x{u_power(inside, n)}"
        wrong_integrand = b * high**n
        shape = f"u^{{{n}}}" if n > 1 else "u"
    elif kind == "under":
        anti_low, anti_high = -1 / low, -1 / high
        x_value = None
        integrand = frac("x", u_power(inside, 2))
        wrong_integrand = Fraction(b) / high**2
        shape = r"\frac{1}{u^{2}}"
    else:
        r_low, r_high = isqrt(c), isqrt(b * b + c)
        if r_low * r_low != c or r_high * r_high != b * b + c:
            raise Reject("no whole roots")
        anti_low, anti_high = Fraction(2 * r_low**3, 3), Fraction(2 * r_high**3, 3)
        x_value = Fraction(2 * isqrt(b) ** 3, 3) if isqrt(b) ** 2 == b else None
        integrand = rf"x\sqrt{{{inside}}}"
        wrong_integrand = Fraction(b * r_high)
        shape = r"\sqrt{u}"
    plain = anti_high - anti_low
    key = plain / 2
    mistakes = []
    if x_value is not None:
        mistakes.append(
            (
                x_value / 2,
                rf"These are the limits of x. In u they are {low} and "
                f"{high}.",
                LIMITS,
            )
        )
    mistakes += [
        (plain, r"du is \(2x\,dx\), so a factor of one half stays.", DU),
        (plain * 2, r"Since du is \(2x\,dx\), multiply by one half, not by 2.", DU),
        (anti_high / 2, "The lower limit of u is not 0, so subtract its value.", LIMITS),
        (wrong_integrand, "The limit was put into the integrand. Integrate first.", RULE),
    ]
    return _typed_value(
        _definite(0, b, integrand),
        key,
        mistakes,
        work(
            "Let u be the inside and change the limits with it.",
            rf"u = {inside}, \quad du = 2x\,dx, \quad u: {low} \to {high}",
            rf"\frac{{1}}{{2}}\int_{{{low}}}^{{{high}}} {shape}\,du = {mathwrite.number(key)}",
        ),
    )


def _log_definite(rng: Random) -> Draft:
    n = rng.choice((1, 2, 3, 4))
    k = rng.choice((2, 3, 4, 5))
    up = n + 1
    key = Fraction(k**up, up)
    integrand = frac(u_power(r"\ln x", n) if n > 1 else r"\ln x", "x")
    mistakes = [
        (k**up, "The power rule also divides by the new power.", RULE),
        (
            Fraction(k**n, 1),
            "The upper limit went into the logarithm before integrating.",
            RULE,
        ),
        (Fraction(k**up, n), OLD, RULE),
        (Fraction(k**up - 1, up), r"At \(x = 1\), \(u = \ln 1 = 0\), not 1.", LIMITS),
    ]
    return _typed_value(
        _definite(1, rf"e^{{{k}}}", integrand),
        key,
        mistakes,
        work(
            "The factor 1/x is the derivative of the logarithm, so change the limits.",
            rf"u = \ln x, \quad du = \frac{{dx}}{{x}}, \quad u: 0 \to {k}",
            rf"\int_{{0}}^{{{k}}} {f'u^{{{n}}}' if n > 1 else 'u'}\,du = {mathwrite.number(key)}",
        ),
    )


def _composite_rewrite(rng: Random) -> Draft:
    """x F(s x^2 + c) between limits, written in u."""
    s = Fraction(rng.choice((1, 1, Fraction(1, 2), Fraction(1, 4))))
    if s == 1:
        x_low, x_high = rng.choice(((0, 1), (0, 2), (0, 3), (1, 2), (1, 3)))
    else:
        x_low, x_high = rng.choice(((0, 2), (0, 4), (2, 4)))
    c = nonzero(rng, -3, 5)
    name, shape = rng.choice(_FUNCTIONS)
    low, high = s * x_low**2 + c, s * x_high**2 + c
    if high > 14 or (name == "root" and low < 0):
        raise Reject("limits out of range")
    inside = f"{scaled(s, 'x^{2}')} {'+' if c > 0 else '-'} {abs(c)}"
    d = 2 * s  # du = d x dx

    def t(factor, lo, hi) -> str:
        return _scaled_integral(factor, _num(lo), _num(hi), _outer(shape, "u"))

    du = rf"du = {mathwrite.term(d, 'x')}\,dx"
    top, tops = _tops(rng, 1 / d, d)
    factors = [
        (other / d, _from_du(Fraction(other, top), d, rf"Check the factor: \({du}\)."), DU)
        for other in tops
        if other != top
    ]
    printed = (x_low, x_high, "The limits are still those of x: put each into u.")
    rows = [
        (
            s * x_low**2,
            s * x_high**2,
            "The limits lost the constant in u: put x into all of u.",
        ),
        (
            s * x_low + c,
            s * x_high + c,
            "x was not squared in the limits: put x into u as printed.",
        ),
        (low, x_high, "Only the lower limit was changed. Put both into u."),
        (x_low, high, "Only the upper limit was changed. Put both into u."),
    ]
    original = "x" + ("" if name in ("root", "power") else " ") + _outer(shape, inside)
    return _rewrite(
        rng,
        _definite(x_low, x_high, mathwrite.term(top, original)),
        inside,
        top / d,
        factors,
        (low, high),
        _one_limits(rng, (low, high), printed, rows),
        t,
        work(
            "Change dx and both limits.",
            rf"u = {inside}, \quad {du}",
            rf"x = {x_low} \to u = {_num(low)}, \quad x = {x_high} \to u = {_num(high)}",
        ),
        "x dx is du over its constant, and each limit is the value of u there.",
    )


# -- t2 hard ----------------------------------------------------------------


GIVEN = r"The function \(f\) is continuous, and \({}\)."
ASKED = "What is the value of this integral?"


def _unknown(rng: Random) -> Draft:
    """A definite integral of f(inner) from one of f."""
    kind = rng.choice(("square", "linear", "linear", "back", "cube"))
    value = nonzero(rng, -12, 30)
    parts = ""
    if kind in ("square", "cube"):
        power = 2 if kind == "square" else 3
        x_low, x_high = rng.choice(((0, 2), (0, 3), (1, 2), (1, 3), (0, 1), (2, 3)))
        low, high = x_low**power, x_high**power
        given = rf"\int_{{{low}}}^{{{high}}} f(x)\,dx = {value}"
        front = "x" if power == 2 else "x^{2}"
        asked = rf"\int_{{{x_low}}}^{{{x_high}}} {front} f\left(x^{{{power}}}\right)\,dx"
        key = Fraction(value, power)
        parts = rf"\frac{{1}}{{{power}}} \cdot {operand(value)} = "
        steps = rf"u = x^{{{power}}}, \quad du = {power}{front}\,dx, \quad u: {low} \to {high}"
        x_factor = (x_high**2 - x_low**2) / 2 if power == 2 else (x_high**3 - x_low**3) / 3
        mistakes = [
            (value, "The limits change to the given ones, but dx changes too.", DU),
            (value * power, "Divide by the constant from du instead of multiplying.", DU),
            (
                Fraction(value) * Fraction(x_factor).limit_denominator(100),
                "x cannot be integrated apart from f: it belongs to du.",
                LEFT,
            ),
        ]
    elif kind == "back":
        x_low, x_high = rng.choice(((0, 2), (0, 3), (1, 2), (1, 3), (0, 1), (2, 3)))
        low, high = x_low**2, x_high**2
        given = rf"\int_{{{x_low}}}^{{{x_high}}} x f\left(x^{{2}}\right)\,dx = {value}"
        asked = rf"\int_{{{low}}}^{{{high}}} f(x)\,dx"
        key = Fraction(2 * value)
        parts = rf"2 \cdot {operand(value)} = "
        steps = rf"u = x^{{2}}, \quad du = 2x\,dx, \quad u: {low} \to {high}"
        mistakes = [
            (value, r"\(x\,dx\) is half of du, so the two integrals differ by a factor.", DU),
            (Fraction(value, 2), "This divides twice. Solve for the integral of f.", DU),
            (4 * value, "The 2 from du comes in once.", DU),
        ]
    else:
        k = rng.choice((2, 3, 4, 5))
        m = nonzero(rng, -4, 6)
        x_low, x_high = rng.choice(((0, 1), (0, 2), (1, 2), (1, 3), (0, 3)))
        low, high = k * x_low + m, k * x_high + m
        add = nonzero(rng, -5, 6)
        given = rf"\int_{{{low}}}^{{{high}}} f(x)\,dx = {value}"
        inner = mathwrite.linear(k, m)
        body = rf"\left(f\left({inner}\right) {'+' if add > 0 else '-'} {abs(add)}\right)"
        asked = rf"\int_{{{x_low}}}^{{{x_high}}} {body}\,dx"
        width = x_high - x_low
        key = Fraction(value, k) + add * width
        steps = rf"u = {inner}, \quad du = {k}\,dx, \quad u: {low} \to {high}"
        parts = rf"{_num(Fraction(value, k))} {'+' if add > 0 else '-'} {abs(add * width)} = "
        mistakes = [
            (value + add * width, "dx is not du: the f part needs the constant.", DU),
            (Fraction(value, k), "The added number has its own integral over x.", RULE),
            (Fraction(value + add * width, k), "Only the integral with f changes variable.", DU),
            (k * value + add * width, "Divide by the constant from du instead.", DU),
        ]
        if width != 1:
            words = rf"The added number is integrated over x too, from {x_low} to {x_high}."
            mistakes.insert(1, (Fraction(value, k) + add, words, RULE))
    if key.denominator > 60:
        raise Reject("an awkward value")
    unread(key, f"{given} {asked}", mistakes)
    explanation = work(
        "Change the variable and both limits.",
        steps,
        rf"{asked} = {parts}{mathwrite.number(key)}",
    )
    return typed(
        [paragraph(GIVEN.format(given)), math(asked, display=True), paragraph(ASKED)],
        key,
        mistakes,
        explanation,
        identity=f"{given} {asked}",
    )


def _leftover_definite(rng: Random) -> Draft:
    """c x (x + a)^n between limits, typed: the x left over is u - a."""
    n, sizes = rng.choice(((2, (3, 6, 12)), (3, (1, 2, 4)), (4, (6, 30))))
    c, a = rng.choice(sizes), nonzero(rng, -5, 5)
    low = rng.choice((-2, -1, 0, 1))
    high = low + rng.choice((1, 2, 3))
    if high > 2:
        raise Reject("large powers")
    x_low, x_high = low - a, high - a

    def anti(u, shift: int) -> Fraction:
        u = Fraction(u)
        return c * (u ** (n + 2) / (n + 2) - shift * u ** (n + 1) / (n + 1))

    key = anti(high, a) - anti(low, a)
    inside = mathwrite.shift("x", -a)
    front = "x" if c == 1 else f"{c}x"
    tex = _definite(x_low, x_high, rf"{front}\left({inside}\right)^{{{n}}}")
    moved = mathwrite.shift("u", a)
    plain = Fraction(c, n + 2) * (Fraction(high) ** (n + 2) - Fraction(low) ** (n + 2))
    mistakes = [
        (anti(high, -a) - anti(low, -a), rf"x is \({moved}\): check the sign.", LEFT),
        (plain, rf"x is not u: it is \({moved}\).", LEFT),
        (anti(x_high, a) - anti(x_low, a), "These are the limits of x. Change them to u.", LIMITS),
        (-key, "The value at the lower limit is taken from the value at the upper one.", RULE),
        (
            Fraction(c, n + 1) * (Fraction(high) ** (n + 1) - Fraction(low) ** (n + 1)),
            "The factor x was left out of the integral.",
            LEFT,
        ),
    ]
    scaled_u = rf"u^{{{n + 1}}} {'-' if a > 0 else '+'} {mathwrite.term(abs(a), f'u^{{{n}}}')}"
    return _typed_value(
        tex,
        key,
        mistakes,
        work(
            "Write the leftover x in u and change both limits.",
            rf"u = {inside}, \quad x = {moved}, \quad u: {low} \to {high}",
            rf"{mathwrite.term(c, rf'\int_{{{low}}}^{{{high}}} \left({scaled_u}\right)du')} = "
            rf"{mathwrite.number(key)}",
        ),
    )


def draw_choice(rng: Random, level: str) -> Draft:
    families = {
        "easy": (_linear_power, _wave),
        "medium": (_inner_power, _chain),
        "hard": (_leftover, _inverse),
    }[level]
    return drawn(families, rng, level)


def draw_definite(rng: Random, level: str) -> Draft:
    families = {
        "easy": (_linear_definite, _linear_rewrite),
        "medium": (_composite_definite, _composite_rewrite),
        "hard": (_unknown, _leftover_definite),
    }[level]
    return drawn(families, rng, level)


# -- solving ----------------------------------------------------------------


_GIVEN = re.compile(r"The function \\\(f\\\) is continuous, and \\\((.*) = (-?\d+)\\\)\.")
_ON_F = re.compile(
    r"\\int_\{(-?\d+)\}\^\{(-?\d+)\} (?:\\left\()?(x\^\{2\}|x|)\s*"
    r"f(?:\(x\)|\\left\((.*?)\\right\))(?: ([+-]) (\d+)\\right\))?\\,dx"
)


def _of_f(tex: str) -> tuple:
    """A printed integral of f as (low, high, weight, inner, added constant)."""
    found = _ON_F.fullmatch(tex)
    if found is None:
        raise ValueError(f"an integral this does not know: {tex!r}")
    low, high, weight, inner, sign, add = found.groups()
    weight_expr = mathread.read_expr(weight) if weight else None
    inner_expr = mathread.read_expr(inner) if inner else None
    constant = int(add or 0) * (-1 if sign == "-" else 1)
    return (
        int(low),
        int(high),
        (lambda x: weight_expr(x=x)) if weight_expr else (lambda x: 1),
        (lambda x: inner_expr(x=x)) if inner_expr else (lambda x: x),
        constant,
    )


def _solve_unknown(q: Printed) -> mpmath.mpf:
    given = _GIVEN.fullmatch(plain_text([q.stem[0]]))
    if given is None:
        raise ValueError("a sentence this does not know")
    (asked,) = formulas(q.stem[1:-1])
    if plain_text([q.stem[-1]]) != ASKED:
        raise ValueError("a question this does not know")
    g_low, g_high, g_weight, g_inner, g_add = _of_f(given[1])
    a_low, a_high, a_weight, a_inner, a_add = _of_f(asked)
    if g_add:
        raise ValueError("a given integral with an added number")
    value = int(given[2])

    def integral(low, high, weight, inner, f):
        return mpmath.quad(lambda x: weight(x) * f(inner(x)), [low, high])

    with mpmath.workdps(40):
        ratios = []
        # Four shapes of f: the asked integral has to follow from the given one for all of them.
        for f in (lambda u: 1, lambda u: u + 7, lambda u: u * u + 1, lambda u: mpmath.cos(u) + 3):
            base = integral(g_low, g_high, g_weight, g_inner, f)
            ratios.append(integral(a_low, a_high, a_weight, a_inner, f) / base)
        if max(ratios) - min(ratios) > mpmath.mpf("1e-20"):
            raise ValueError("the asked integral does not follow from the given one")
        return ratios[0] * value + a_add * mpmath.mpf(a_high - a_low)


def solve_definite(q: Printed):
    """Solver for ``t2``: quadrature of the printed integrals."""
    question = plain_text([q.stem[-1]])
    if question == EQUAL_TO:
        original, used = formulas(q.stem[:-1])
        match_ = re.fullmatch(r"u = .*", used)
        if match_ is None:
            raise ValueError("a sentence this does not know")
        truth = mathread.read_expr(original)()
        right = []
        for name, content in q.options:
            (tex,) = formulas(content)
            if mathread.close(mathread.read_expr(tex)(), truth):
                right.append(name)
        return right
    if question == VALUE and plain_text(q.stem[:1]).startswith("The function"):
        return _solve_unknown(q)
    if question != VALUE:
        raise ValueError("a question this does not know")
    (tex,) = formulas(q.stem[:-1])
    return mathread.read_expr(tex)()


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_choice,
        solve=solve_antiderivative,
        est_seconds={"easy": 45, "medium": 70, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_definite,
        solve=solve_definite,
        est_seconds={"easy": 60, "medium": 90, "hard": 110},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _options(q) -> dict:
    """Each option's one formula."""
    return {name: content[0]["tex"] for name, content in q.options.items()}


def _only(names: list) -> str:
    (name,) = names
    return name


def _s01(q) -> str:
    """Which integrand is a constant times u' u^5, at points of both signs."""
    fits = []
    for name, tex in _options(q).items():
        expr, variable = mathread.read_integrand(tex)
        ratios = [
            expr(x=point) / (point * (point**2 + 1) ** 5)
            for point in (mpmath.mpf(-2), mpmath.mpf("-0.5"), mpmath.mpf("0.7"), mpmath.mpf(3))
        ]
        if variable == "x" and all(mathread.close(ratios[0], ratio) for ratio in ratios):
            fits.append(name)
    return _only(fits)


def _s02(q) -> str:
    """Differentiates both students' answers and takes their difference."""
    said = plain_text(q.stem[:1])
    integrand, first, second = re.findall(
        r"\\\((\\int .*?|\\frac\{.*?)\\\)", said.replace(r"\(u = x^{2} + 1\)", "")
    )
    wanted, variable = mathread.read_integrand(integrand)
    answers = [mathread.read_expr(tex.removesuffix(" + C")) for tex in (first, second)]
    points = [mpmath.mpf(value) for value in ("-1.7", "0.4", "2.2")]
    right = [
        all(mathread.close(mathread.derivative(lambda x: f(x=x), p), wanted(x=p)) for p in points)
        for f in answers
    ]
    gaps = [answers[0](x=p) - answers[1](x=p) for p in points]
    if variable != "x" or not all(right) or not all(mathread.close(gaps[0], g) for g in gaps):
        raise ValueError("the two answers are not both right")
    return _only(
        [name for name, content in q.options.items() if content[0]["text"].startswith("Both")]
    )


def _s03(q) -> mpmath.mpf:
    """Solves for the upper limit by quadrature."""
    (tex,) = formulas(q.stem[1:2])
    left, right = tex.split(" = ")
    target = mathread.read_expr(right)()
    integrand = left.removeprefix(r"\int_{0}^{k} ").removesuffix(r"\,dx")
    expr = mathread.read_expr(integrand)
    return mpmath.findroot(lambda k: mpmath.quad(lambda x: expr(x=x), [0, k]) - target, 3)


def _s04(q) -> str:
    """Tries each change the options name and keeps the one that makes the two sides equal."""
    (tex,) = formulas(q.stem[1:2])
    left, right = tex.split(" = ")
    truth = mathread.read_expr(left)()
    found = re.fullmatch(r"\\frac\{1\}\{2\}\\int_\{0\}\^\{2\} u\^\{3\}\\,du", right)
    if found is None:
        raise ValueError("a right side this does not know")

    def side(factor, low, high, power):
        return factor * mpmath.quad(lambda u: u**power, [low, high])

    half = mpmath.mpf(1) / 2
    fixed = []
    for name, content in q.options.items():
        said = content[0]["text"]
        if limits := re.search(r"limits should be (\d+) and (\d+)", said):
            value = side(half, int(limits[1]), int(limits[2]), 3)
        elif factor := re.search(r"factor should be (\d+)", said):
            value = side(int(factor[1]), 0, 2, 3)
        elif power := re.search(r"power should be \\\(u\^\{(\d+)\}", said):
            value = side(half, 0, 2, int(power[1]))
        elif said.startswith("Nothing"):
            value = mathread.read_expr(right)()
        else:
            raise ValueError("an option this does not know")
        if mathread.close(value, truth):
            fixed.append(name)
    return _only(fixed)


def _s05(q) -> mpmath.mpf:
    """The asked integral for several f, each with its own integral from 1 to 3."""
    given = re.search(r"\\int_\{1\}\^\{3\} f\(x\)\\,dx = (\d+)", plain_text(q.stem[:1]))
    (asked,) = formulas(q.stem[1:2])
    if asked != r"\int_{1}^{9} \frac{f\left(\sqrt{x}\right)}{\sqrt{x}}\,dx":
        raise ValueError("an integral this does not know")
    ratios = [
        mpmath.quad(lambda x: f(mpmath.sqrt(x)) / mpmath.sqrt(x), [1, 9]) / mpmath.quad(f, [1, 3])
        for f in (lambda u: 1, lambda u: u + 7, lambda u: u * u + 1, mpmath.cos)
    ]
    if not all(mathread.close(ratios[0], ratio) for ratio in ratios):
        raise ValueError("the asked integral does not follow from the given one")
    return ratios[0] * int(given[1])


def _s06(q) -> str:
    """Differentiates every option where x > 1."""
    expr, variable = mathread.read_integrand(q.stem[0]["tex"])
    if variable != "x":
        raise ValueError("an integral in x")

    def beyond_one(function):
        def limited(x):
            if x <= 1:
                raise ValueError("outside x > 1")
            return function(x)

        return limited

    options = {}
    for name, tex in _options(q).items():
        body = mathread.read_expr(tex.removesuffix(" + C"))
        options[name] = beyond_one(lambda x, body=body: body(x=x))
    return _only(antiderivatives(beyond_one(lambda x: expr(x=x)), options))



def _multiple_of_du(q) -> mpmath.mpf:
    (inner,) = deep.shown(q, r"u = (.*?)\\\)")
    (part,) = deep.shown(q, r"that \\\(\((.*?)\)\\,dx = c\\,du")
    u, v = deep.function(inner), deep.function(part)
    ratios = [v(x) / mpmath.diff(u, x) for x in (0.3, 1.7, 2.9)]
    if max(ratios) - min(ratios) > 1e-8:
        raise ValueError("not a constant multiple")
    return mpmath.nint(ratios[0] * 10**8) / 10**8


def _log_of_g(q) -> mpmath.mpf:
    """The integral of g'/g along a straight positive g through the entries."""
    values = deep.table(q)["g(x)"]
    low, high, body, _ = deep.integral(deep.tex(q)[-1])
    if body != r"\frac{g'(x)}{g(x)}":
        raise ValueError("another integrand")
    a, b = deep.number(low), deep.number(high)
    slope = (values[b] - values[a]) / (b - a)
    return deep.area(lambda x: slope / (values[a] + slope * (x - a)), a, b)


def _inside_turned(q) -> mpmath.mpf:
    f, xs = read_graph(SKILL, q.stem[0])
    low, high, body, _ = deep.integral(deep.tex(q)[-1])
    shift = int(re.fullmatch(r"f\((\d+) - x\)", body)[1])
    cuts = [shift - x for x in xs]
    return deep.area(lambda x: f(shift - x), int(low), int(high), cuts)


def _equal_in_u(q) -> str:
    value = deep.definite(deep.tex(q)[-1])

    def same(text):
        front, rest = text.split(r"\int", 1)
        factor = deep.number(front) if front else 1
        return abs(factor * deep.definite(r"\int" + rest) - value) < 1e-8

    return deep.pick(q, same)


def _root_below(q) -> mpmath.mpf:
    return deep.definite(deep.tex(q)[-1])


def _times_slope(q) -> mpmath.mpf:
    g, xs = read_graph(SKILL, q.stem[0])
    low, high, body, _ = deep.integral(deep.tex(q)[-1])
    if body != r"g(x)\,g'(x)":
        raise ValueError("another integrand")
    a, b = int(low), int(high)
    pieces = [a, *(x for x in xs if a < x < b), b]
    return sum(
        deep.area(lambda x: g(x) * (g(right) - g(left)) / (right - left), left, right)
        for left, right in zip(pieces, pieces[1:])
    )


def _arctangent_of_f(q) -> mpmath.mpf:
    values = deep.table(q)["f(x)"]
    low, high, body, _ = deep.integral(deep.tex(q)[-1])
    if body != r"\frac{f'(x)}{1 + \left(f(x)\right)^{2}}":
        raise ValueError("another integrand")
    a, b = deep.number(low), deep.number(high)
    slope = (values[b] - values[a]) / (b - a)
    return deep.area(lambda x: slope / (1 + (values[a] + slope * (x - a)) ** 2), a, b)


CHECKS = {
    "s01": when_asked(
        r"For which integral does this leave only a constant times \(\int u^{5}\,du\)?", _s01
    ),
    "s02": when_asked("Which statement is true?", _s02),
    "s03": when_asked(r"What is \(k\)?", _s03),
    "s04": when_asked("What should be changed on the right side?", _s04),
    "s05": when_asked(VALUE, _s05),
    "s06": when_asked(r"Which of these is this integral, for \(x > 1\)?", _s06),
    "s08": when_asked(r"What is \(c\)? Give a fraction or a decimal.", _multiple_of_du),
    "s09": when_asked(
        r"What is \(\int_{1}^{3} \frac{g'(x)}{g(x)}\,dx\)? Give a decimal to three places.",
        _log_of_g,
        r"The function \(g\) is positive and has a continuous derivative. The table gives some "
        "of its values.",
    ),
    "s10": when_asked(r"What is \(\int_{1}^{5} f(5 - x)\,dx\)?", _inside_turned),
    "s11": when_asked(
        r"Which integral is equal to \(\int_{0}^{1} x^{3} e^{x^{2}}\,dx\)?", _equal_in_u
    ),
    "s12": when_asked(
        r"What is \(\int_{0}^{4} \frac{1}{1 + \sqrt{x}}\,dx\)? Give a decimal to three places.",
        _root_below,
    ),
    "s14": when_asked(r"What is \(\int_{0}^{4} g(x)\,g'(x)\,dx\)?", _times_slope),
    "s15": when_asked(
        r"What is \(\int_{0}^{2} \frac{f'(x)}{1 + \left(f(x)\right)^{2}}\,dx\)? Give a decimal "
        "to three places.",
        _arctangent_of_f,
    ),
}
