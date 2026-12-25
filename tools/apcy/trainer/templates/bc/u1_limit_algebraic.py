"""Variants for Calculus BC, ``bc-u1-limit-algebraic``: limits of formulas at a point.

``t1`` is a typed value: cancel a common factor (easy); a conjugate, a fraction inside a fraction,
two quadratics or cubes (medium); a root with a second factor, or a constant that makes the limit
exist (hard). ``t2`` asks which statement describes a limit: a rule in pieces and one side of a
quotient (easy); absolute values and a bottom that alone goes to 0 (medium); and the same after a
factor cancels (hard). ``draw`` knows the answer by algebra. ``solve_value`` and ``solve_statement``
of ``_shared`` read only the printed formula and approach the point numerically, from each side, at
up to 200 digits. A numeric approach proves no limit: it relies on what these formulas are,
quotients of polynomials, roots and absolute values. Limits at infinity belong to
``bc-u1-asymptotes``.

``_cancel_under_bars`` is marked hard, and a blind solver found it easy: count it as medium. The
other family of its level is the hard one.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import (
    CONSTANT,
    DEFINED,
    INF,
    MINUS_INF,
    NO_SIDES,
    NO_VALUE,
    absolute,
    at,
    bracket,
    drawn,
    factor,
    frac,
    lim,
    nonzero,
    operand,
    roots,
    says_infinite,
    says_number,
    solve_statement,
    solve_value,
    sqrt,
    statement,
    tidy,
    typed_limit,
    work,
)

SKILL = "bc-u1-limit-algebraic"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ZERO = "zero-over-zero"
SIGN = "lost-sign"
SIDE = "one-side"
TERMS = "terms-not-factors"
NOT_ZERO = r"\(\frac{0}{0}\) is not a value, and it is not 0. Simplify first, then substitute."


# -- t1 easy ----------------------------------------------------------------


def _cancel(rng: Random) -> Draft:
    a, r = nonzero(rng, -7, 7), nonzero(rng, -9, 9)
    if r == a:
        raise Reject("a double root")
    top, bottom = roots(a, r), mathwrite.shift("x", a)
    mistakes = [
        (a + r, "A factor of the top has the wrong sign. Multiply your factors back out.", SIGN),
        (0, NOT_ZERO, ZERO),
        (1, r"Both parts go to 0, but that does not make \(\frac{0}{0}\) equal to 1.", ZERO),
    ]
    if not a + r:  # a difference of squares: 0 comes from 0/0 far sooner than from a sign
        mistakes[:2] = mistakes[1::-1]
    return typed_limit(
        lim(at(a), frac(top, bottom)),
        a - r,
        mistakes,
        work(
            r"Substituting gives \(\frac{0}{0}\), so factor the top and cancel.",
            rf"{frac(factor(a) + factor(r), bottom)} = {mathwrite.shift('x', r)}"
            rf" \quad (x \ne {a})",
            f"{a} - {operand(r)} = {a - r}",
        ),
    )


def _common_factor(rng: Random) -> Draft:
    """A power of x divides the top and the bottom, as x goes to 0."""
    p, q = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    r, t = nonzero(rng, -5, 5), nonzero(rng, -9, 9)
    low = rng.choice((1, 1, 2))
    key = Fraction(q, t)
    if Fraction(p, r) in (key, -key) or abs(q) == abs(t):
        raise Reject("the single terms would give the key")
    top = mathwrite.polynomial({low + 1: p, low: q})
    bottom = mathwrite.polynomial({low + 1: r, low: t})
    part = mathwrite.power("x", low)
    mistakes = [
        (
            Fraction(p, r),
            "The highest powers decide at infinity, not near 0. Factor out the common power.",
            TERMS,
        ),
        (0, NOT_ZERO, ZERO),
        (1, r"Both parts go to 0, but that does not make \(\frac{0}{0}\) equal to 1.", ZERO),
        (Fraction(t, q), "The quotient is upside down."),
    ]
    rest_top, rest_bottom = mathwrite.linear(p, q), mathwrite.linear(r, t)
    return typed_limit(
        lim("0", frac(top, bottom)),
        key,
        mistakes,
        work(
            rf"Both parts have the factor \({part}\). Cancel it, then put in 0.",
            rf"{frac(top, bottom)} = {frac(rest_top, rest_bottom)} \quad (x \ne 0)",
            rf"{frac(str(q), str(t))} = {mathwrite.number(key)}",
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _conjugate(rng: Random) -> Draft:
    c, a = rng.choice((1, 2, 3, 4, 5)), nonzero(rng, -6, 9)
    b = c * c - a
    if not b:
        raise Reject("nothing under the root but x")
    root = sqrt(mathwrite.shift("x", -b))
    bottom = mathwrite.shift("x", a)
    flipped = rng.random() < 0.5
    top = f"{c} - {root}" if flipped else f"{root} - {c}"
    sign = -1 if flipped else 1
    key = Fraction(sign, 2 * c)
    mistakes = [
        (
            Fraction(sign, c),
            rf"Only one root was counted. At \(x = {a}\) the conjugate is "
            rf"\({c} + {c}\).",
        ),
        (
            -key,
            "The sign is reversed. Keep the order of the two terms when you use the conjugate.",
            SIGN,
        ),
        (sign * 2 * c, "This is the reciprocal: the sum of the roots belongs in the bottom."),
        (0, NOT_ZERO, ZERO),
    ]
    conjugate = f"{c} + {root}" if flipped else f"{root} + {c}"
    lead = "-" if flipped else ""
    return typed_limit(
        lim(at(a), frac(top, bottom)),
        key,
        mistakes,
        work(
            r"Multiply top and bottom by the conjugate, then cancel \(" + bottom + r"\).",
            rf"{frac(top, bottom)} \cdot {frac(conjugate, conjugate)} = "
            rf"{lead}{frac('1', root + ' + ' + str(c))}",
            rf"{lead}{frac('1', f'{c} + {c}')} = {mathwrite.number(key)}",
        ),
    )


def _stacked(rng: Random) -> Draft:
    a = nonzero(rng, -6, 7)
    s = rng.choice((-5, -4, -3, -2, 2, 3, 4, 5))
    b = s - a
    if not b:
        raise Reject("x alone")
    inner = mathwrite.shift("x", -b)
    bottom = mathwrite.shift("x", a)
    first, second = frac("1", inner), frac("1", str(abs(s)))
    flipped = s > 0 and rng.random() < 0.7  # the number first: the quotient is positive
    if flipped:
        top = f"{second} - {first}"
    else:
        top = f"{first} {'-' if s > 0 else '+'} {second}"
    minus = s > 0 and not flipped
    key = Fraction(1 if flipped else -1, s * s)
    mistakes = [
        (
            -key,
            rf"The sign is lost. \({first}\) falls as \(x\) grows, so this quotient is "
            f"{_sign_of(key)}.",
            SIGN,
        ),
        (
            key * abs(s),
            rf"One factor of the common bottom \({abs(s)}({inner})\) is missing. Both stay "
            "after cancelling.",
        ),
        (0, NOT_ZERO, ZERO),
    ]
    one = "-1" if minus else "1"
    return typed_limit(
        lim(at(a), frac(top, bottom)),
        key,
        mistakes,
        work(
            "Write the top as one fraction, then cancel.",
            rf"{top} = {frac(f'-({bottom})' if minus else bottom, f'{abs(s)}({inner})')}",
            rf"{frac(one, f'{abs(s)}({inner})')} \to {frac(one, f'{abs(s)} \\cdot {operand(s)}')}"
            rf" = {mathwrite.number(key)}",
        ),
    )


def _two_quadratics(rng: Random) -> Draft:
    a, r, u = nonzero(rng, -5, 6), nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    if len({a, r, u}) < 3:
        raise Reject("repeated root")
    top, bottom = roots(a, r), roots(a, u)
    key = Fraction(a - r, a - u)
    mistakes = [
        (
            Fraction(r, u),
            "These are the constant terms over each other. Cancel the shared factor first.",
            TERMS,
        ),
        (1, r"The \(x^{2}\) terms do not decide at a point. That rule is for infinity.", TERMS),
    ]
    if a + u:
        wrong_sign = "A factor has the wrong sign. Multiply your factors back out."
        mistakes.append((Fraction(a + r, a + u), wrong_sign, SIGN))
    mistakes += [(Fraction(a - u, a - r), "This is upside down."), (0, NOT_ZERO, ZERO)]
    return typed_limit(
        lim(at(a), frac(top, bottom)),
        key,
        mistakes,
        work(
            r"Both parts are 0 at \(x = "
            + str(a)
            + r"\), so they share the factor \("
            + mathwrite.shift("x", a)
            + r"\).",
            rf"{frac(factor(a) + factor(r), factor(a) + factor(u))} = "
            rf"{frac(mathwrite.shift('x', r), mathwrite.shift('x', u))}",
            rf"{frac(f'{a} - {operand(r)}', f'{a} - {operand(u)}')} = {mathwrite.number(key)}",
        ),
    )


def _cubes(rng: Random) -> Draft:
    a = rng.choice((-6, -5, -4, -3, -2, 2, 3, 4, 5, 6))
    top = mathwrite.polynomial({3: 1, 0: -(a**3)})
    bottom = mathwrite.polynomial({2: 1, 0: -a * a})
    key = Fraction(3 * a, 2)
    mistakes = [
        (a, r"The difference of cubes has a middle term: \(x^{2} + ax + a^{2}\)."),
        (3 * a * a, "The bottom was cancelled but its other factor was left out."),
        (Fraction(a, 2), r"The middle term of this factor is added: \(x^{2} + ax + a^{2}\).", SIGN),
        (0, NOT_ZERO, ZERO),
    ]
    cubic = mathwrite.polynomial({2: 1, 1: a, 0: a * a})
    return typed_limit(
        lim(at(a), frac(top, bottom)),
        key,
        mistakes,
        work(
            r"Factor both parts and cancel \(" + mathwrite.shift("x", a) + r"\).",
            rf"{frac(factor(a) + bracket(cubic), factor(a) + factor(-a))} = "
            rf"{frac(cubic, mathwrite.shift('x', -a))}",
            rf"{frac(str(3 * a * a), str(2 * a))} = {mathwrite.number(key)}",
        ),
    )


def _quadratics_or_cubes(rng: Random) -> Draft:
    return (_cubes if rng.random() < 0.35 else _two_quadratics)(rng)


# -- t1 hard ----------------------------------------------------------------


def _conjugate_and_factor(rng: Random) -> Draft:
    a = rng.choice((-5, -3, -2, -1, 1, 2, 3, 5))
    c = rng.choice((1, 2, 3, 4, 5))
    b = c * c - a
    if not b or abs(4 * a * c) > 60:
        raise Reject("awkward")
    root = sqrt(mathwrite.shift("x", -b))
    top = f"{root} - {c}"
    bottom = mathwrite.polynomial({2: 1, 0: -a * a})
    key = Fraction(1, 4 * a * c)
    mistakes = [
        (
            Fraction(1, 2 * c),
            rf"The bottom has a second factor, \({mathwrite.shift('x', -a)}\), "
            "which does not cancel.",
        ),
        (Fraction(1, 2 * a), "The conjugate stays in the bottom after you multiply by it."),
        (Fraction(1, 2 * a * c), rf"The conjugate is \({c} + {c}\) at this point, not \({c}\)."),
        (0, NOT_ZERO, ZERO),
    ]
    conjugate = f"{root} + {c}"
    other = mathwrite.shift("x", -a)
    return typed_limit(
        lim(at(a), frac(top, bottom)),
        key,
        mistakes,
        work(
            r"Multiply by the conjugate and factor the bottom. Then \("
            + mathwrite.shift("x", a)
            + r"\) cancels.",
            frac("1", bracket(other) + bracket(conjugate)),
            rf"{frac('1', f'{operand(2 * a)} \\cdot {2 * c}')} = {mathwrite.number(key)}",
        ),
    )


def _find_constant(rng: Random) -> Draft:
    a, r = nonzero(rng, -5, 6), nonzero(rng, -8, 8)
    if r in (a, -a):
        raise Reject("degenerate")
    k, m = -(a + r), a * r
    bottom = mathwrite.shift("x", a)
    if rng.random() < 0.5:  # the middle coefficient is unknown
        top = "x^{2} + kx " + ("+ " if m > 0 else "- ") + str(abs(m))
        middle = mathwrite.term(a, "k")
        middle = f"- {middle[1:]}" if middle.startswith("-") else f"+ {middle}"
        found = f"{a * a} {middle} {'+' if m > 0 else '-'} {abs(m)} = 0"
        constant = k
    else:  # the constant term is unknown
        top = mathwrite.polynomial({2: 1, 1: k}) + " + k"
        found = f"{a * a} {'+' if k * a > 0 else '-'} {abs(k * a)} + k = 0"
        constant = m
        if not k:
            raise Reject("no middle term")
    mistakes = [
        (constant, r"This is \(k\) itself. The question asks for the limit once \(k\) is known."),
        (a + r, "A factor of the top has the wrong sign. Multiply your factors back out.", SIGN),
        (0, NOT_ZERO, ZERO),
    ]
    return typed_limit(
        lim(at(a), frac(top, bottom)),
        a - r,
        mistakes,
        work(
            r"The bottom goes to 0, so a finite limit needs the top to be 0 at \(x = "
            + str(a)
            + r"\) too.",
            rf"{found} \quad \Rightarrow \quad k = {constant}",
            rf"{frac(factor(a) + factor(r), bottom)} = {mathwrite.shift('x', r)} \to {a - r}",
        ),
        question=CONSTANT,
    )


_EASY = (_cancel, _common_factor)
_MEDIUM = (_conjugate, _stacked, _quadratics_or_cubes)
_HARD = (_conjugate_and_factor, _find_constant)


def _draw_finite(rng: Random, level: str) -> Draft:
    return drawn({"easy": _EASY, "medium": _MEDIUM, "hard": _HARD}[level], rng, level)


# -- t2: which statement describes the limit --------------------------------


def _piecewise_tex(a: int, left: str, middle: int, right: str) -> str:
    return (
        rf"f(x) = \begin{{cases}} {left} & x < {a} \\ {middle} & x = {a} \\ "
        rf"{right} & x > {a} \end{{cases}}"
    )


def _piece(rng: Random, a: int, value: int) -> str:
    """A line or a small parabola that takes ``value`` at a."""
    if rng.random() < 0.5:
        m = rng.choice((-3, -2, -1, 2, 3))
        return mathwrite.linear(m, value - m * a)
    q = value - a * a
    return mathwrite.polynomial({2: 1, 0: q})


def _piecewise(rng: Random, two_sided: bool) -> Draft:
    a = nonzero(rng, -3, 4)
    left_value = rng.randint(-6, 9)
    agree = two_sided and rng.random() < 0.75
    right_value = left_value if agree else rng.randint(-6, 9)
    middle = rng.randint(-6, 9)
    if middle in (left_value, right_value) or (not agree and right_value == left_value):
        raise Reject("values coincide")
    left, right = _piece(rng, a, left_value), _piece(rng, a, right_value)
    if left == right:
        raise Reject("one formula only")
    rule = _piecewise_tex(a, left, middle, right)
    for tex in (left, right):
        tidy(tex)
    value_fb = rf"This is \(f({a})\), the value at the point. A limit uses only the values near it."
    no_value = paragraph(NO_VALUE.format(a))
    no_sides = paragraph(NO_SIDES)
    if not two_sided:
        side = rng.choice((-1, 1))
        key, other = (left_value, right_value) if side < 0 else (right_value, left_value)
        piece = left if side < 0 else right
        relation = "<" if side < 0 else ">"
        rel = "less" if side < 0 else "greater"
        options = [
            (
                says_number(key),
                rf"For \(x {relation} {a}\) the values come from the "
                rf"matching piece, which approaches \({key}\).",
                True,
                None,
            ),
            (says_number(other), "This comes from the piece on the other side.", False, SIDE),
            (says_number(middle), value_fb, False, SIDE),
            (
                no_sides,
                "Only one side is asked for, so the other side does not matter.",
                False,
                SIDE,
            ),
        ]
        body = lim(at(a, side), "f(x)")
        explanation = work(
            rf"Only \(x\) {rel} than \({a}\) counts, so use that piece and take \(x\) to \({a}\).",
            rf"{lim(at(a, side), '(' + piece + ')')} = {key}",
        )
    else:
        body = lim(at(a), "f(x)")
        if agree:
            options = [
                (says_number(left_value), "Both sides approach this value.", True, None),
                (says_number(middle), value_fb, False, SIDE),
                (
                    no_sides,
                    rf"Both pieces approach \({left_value}\) at \({a}\), so the sides "
                    "agree.",
                    False,
                    SIDE,
                ),
                (no_value, r"A limit does not depend on the value at the point.", False, SIDE),
            ]
            explanation = work(
                rf"Both pieces approach \({left_value}\). The value \(f({a}) = {middle}\) does "
                "not matter.",
            )
        else:
            shown = rng.choice((left_value, right_value))
            options = [
                (
                    no_sides,
                    rf"The left piece approaches \({left_value}\) and the right piece "
                    rf"\({right_value}\), so no single number fits.",
                    True,
                    None,
                ),
                (
                    says_number(shown),
                    "This is what one side approaches. The other side approaches something else.",
                    False,
                    SIDE,
                ),
                (says_number(middle), value_fb, False, SIDE),
                (
                    no_value,
                    r"The value at the point is not the reason: compare the two sides.",
                    False,
                    SIDE,
                ),
            ]
            explanation = work(
                rf"From the left the values approach \({left_value}\), from the right "
                rf"\({right_value}\). The two differ, so there is no limit.",
            )
    stem = [paragraph(DEFINED), math(rule, display=True), math(body, display=True)]
    return statement(stem, options, explanation, rule + body)


def _one_sided_piece(rng: Random) -> Draft:
    return _piecewise(rng, False)


def _joint(rng: Random) -> Draft:
    return _piecewise(rng, True)


def _sign_of(value: int) -> str:
    return "positive" if value > 0 else "negative"


def _quotient_side(rng: Random) -> Draft:
    """A quotient whose bottom goes to 0, from one side. In a third the top goes to 0 too."""
    if rng.random() < 0.5:  # it rejects more often, so this gives a third
        return _removable_side(rng)
    a = nonzero(rng, -6, 7)
    p = nonzero(rng, -5, 5)
    b = nonzero(rng, -9, 9)
    top_at = p * a + b
    if not top_at:
        raise Reject("removable")
    side = rng.choice((-1, 1))
    body = frac(mathwrite.linear(p, b), mathwrite.shift("x", a))
    tex = lim(at(a, side), tidy(body))
    sign = (1 if top_at > 0 else -1) * side
    reason = (
        rf"The top approaches \({top_at}\), which is {_sign_of(top_at)}, and the bottom is a "
        rf"small {_sign_of(side)} number."
    )
    options = [
        (says_infinite(sign), reason, True, None),
        (
            says_infinite(-sign),
            "The sign of the bottom on this side was read the wrong way.",
            False,
            SIGN,
        ),
        (
            says_number(0),
            "A top that stays away from 0 over a bottom that goes to 0 grows without bound.",
            False,
            ZERO,
        ),
        (
            says_number(p),
            "This is the ratio of the leading coefficients, the limit at infinity, not at a point.",
            False,
            TERMS,
        ),
    ]
    return statement(
        [math(tex, display=True)],
        options,
        work(reason + " So the quotient grows without bound, with the sign of top times bottom."),
        tex,
    )


def _removable_side(rng: Random) -> Draft:
    a, r = nonzero(rng, -6, 7), nonzero(rng, -8, 8)
    if a == r:
        raise Reject("double root")
    if abs(a - r) > 5:
        raise Reject("a number the unbounded case never shows")
    side = rng.choice((-1, 1))
    bottom = mathwrite.shift("x", a)
    tex = lim(at(a, side), tidy(frac(roots(a, r), bottom)))
    why = (
        rf"The top is 0 at \(x = {a}\) too. Cancel \({bottom}\), and what is left approaches "
        rf"\({a - r}\)."
    )
    blind = "A bottom that goes to 0 does not settle it: here the top goes to 0 as well."
    options = [
        (says_number(a - r), why, True, None),
        (says_infinite(1), blind, False, ZERO),
        (says_infinite(-1), blind, False, ZERO),
        (says_number(0), r"\(\frac{0}{0}\) is not a value, and it is not 0.", False, ZERO),
    ]
    return statement([math(tex, display=True)], options, work(why), tex)


def _absolute(rng: Random) -> Draft:
    """Absolute values: a corner under the point, or one somewhere else."""
    a = nonzero(rng, -6, 6)
    shape = rng.choice(("corner", "corner", "squares", "away"))
    side = rng.choice((-1, 1, 0))
    if shape == "away":
        c = a + rng.choice((-5, -4, -3, -2, 2, 3, 4, 5))
        k = rng.choice((1, 2, 3, 4, 5))
        inner = mathwrite.shift("x", c)
        top = mathwrite.term(k, absolute(inner))
        bottom = inner
        value = k if a > c else -k
        side = 0
        scale = k
        reason = (
            rf"Near \(x = {a}\) the inside \({inner}\) is {_sign_of(a - c)}, so the quotient is "
            rf"\({value}\) on both sides."
        )
    elif shape == "corner":
        k = rng.choice((1, 2, 3, 4, 5, 6))
        inner = mathwrite.shift("x", a)
        top, bottom = mathwrite.term(k, absolute(inner)), inner
        if rng.random() < 0.5:
            top, bottom = mathwrite.term(k, inner), absolute(inner)
        scale = k
        value = scale * side
        reason = (
            rf"Left of \({a}\), \(|{inner}| = -({inner})\), so the quotient is \({-k}\). "
            rf"Right of \({a}\) it is \({k}\)."
        )
    else:
        inner = mathwrite.shift("x", a)
        squares = mathwrite.polynomial({2: 1, 0: -a * a})
        if rng.random() < 0.5:
            top, bottom = squares, absolute(inner)
        else:
            top, bottom = absolute(squares), inner
        scale = 2 * abs(a)
        value = side * (2 * a if top == squares else 2 * abs(a))
        right_side = 2 * a if top == squares else 2 * abs(a)
        reason = (
            rf"The absolute value changes sign at \({a}\). After cancelling \({inner}\), the "
            rf"quotient approaches \({-right_side}\) from the left and \({right_side}\) from the "
            "right."
        )
    tex = lim(at(a, side), tidy(frac(top, bottom)))
    differ = shape != "away" and not side
    keys = {}
    if differ:
        keys["none"] = True
    else:
        keys[value] = True
    options = []
    for candidate in (scale, -scale, 0):
        right = not differ and candidate == value
        if right:
            why = reason
            trap = None
        elif candidate == 0 and shape == "away":
            why = rf"Near \(x = {a}\) the quotient stays at \({value}\). It does not come near 0."
            trap = None
        elif candidate == 0:
            why = r"At the point the quotient is \(\frac{0}{0}\), which is not the value 0."
            trap = ZERO
        elif differ:
            why = "This is what one side approaches. The other side has the opposite sign."
            trap = SIDE
        else:
            why = "The absolute value was given the wrong sign."
            trap = SIGN
        options.append((says_number(candidate), why, right, trap))
    if differ:
        options.append(
            (
                paragraph(NO_SIDES),
                "The quotient is one number on the left of the "
                "point and its negative on the right.",
                True,
                None,
            )
        )
    else:
        options.append(
            (
                paragraph(NO_SIDES),
                "Only one side is asked for."
                if side
                else "The absolute value has its corner "
                "elsewhere, so both sides of this point agree.",
                False,
                SIDE,
            )
        )
    if differ:
        explanation = work(reason + " The two sides differ, so there is no limit.")
    else:
        explanation = work(reason)
    return statement([math(tex, display=True)], options, explanation, tex)


def _unbounded(rng: Random) -> Draft:
    a = nonzero(rng, -6, 7)
    b = nonzero(rng, -9, 9)
    shape = rng.choice(("odd", "even", "one"))
    top = mathwrite.linear(1, b)
    top_at = a + b
    if not top_at or b in (a, -a):
        raise Reject("removable")
    if shape == "even":
        bottom = bracket(mathwrite.shift("x", a)) + "^{2}"
        side, sign = 0, 1 if top_at > 0 else -1
        lead = "The bottom is squared, so it is small and positive on both sides."
    elif shape == "odd":
        bottom = mathwrite.shift("x", a)
        side, sign = 0, None
        lead = "The bottom changes sign at the point, and the top does not."
    else:
        bottom = mathwrite.polynomial({2: 1, 0: -a * a})
        side = rng.choice((-1, 1))
        sign = (1 if top_at > 0 else -1) * side * (1 if a > 0 else -1)
        lead = (
            rf"The bottom is \({factor(a)}{factor(-a)}\), and on this side it is small and "
            f"{_sign_of(side * a)}."
        )
    tex = lim(at(a, side), tidy(frac(top, bottom)))
    head = rf"Near \(x = {a}\) the top is close to \({top_at}\), which is {_sign_of(top_at)}."
    options = []
    for candidate in (1, -1):
        right = sign == candidate
        if right:
            why, trap = f"{head} {lead}", None
        elif sign is None:
            why = "This is what happens from one side only. The other side goes the other way."
            trap = SIDE
        else:
            why = "The sign of the bottom was read the wrong way."
            trap = SIGN
        options.append((says_infinite(candidate), why, right, trap))
    options.append(
        (
            says_number(0),
            "A top that stays away from 0 over a bottom that goes to 0 grows without bound.",
            False,
            ZERO,
        )
    )
    if sign is None:
        options.append(
            (
                paragraph(NO_SIDES),
                "One side grows without bound upward and the other downward.",
                True,
                None,
            )
        )
        explanation = work(f"{head} {lead} So the two sides go to opposite infinities.")
    else:
        why = (
            "Only one side is asked for, and there the values grow without bound."
            if side
            else "A squared bottom has the same sign on both sides, so they agree."
        )
        options.append((paragraph(NO_SIDES), why, False, SIDE))
        explanation = work(f"{head} {lead} The quotient grows without bound with that sign.")
    return statement([math(tex, display=True)], options, explanation, tex)


def _cancel_then_unbounded(rng: Random) -> Draft:
    """A factor cancels and one is still left below."""
    a, r = nonzero(rng, -5, 6), nonzero(rng, -8, 8)
    if a == r:
        raise Reject("triple root")
    top = roots(a, r)
    left_squared = rng.random() < 0.5
    if left_squared:
        bottom = bracket(mathwrite.shift("x", a)) + "^{3}"
        side = 0
        sign = 1 if a - r > 0 else -1
        rest = frac(mathwrite.shift("x", r), bracket(mathwrite.shift("x", a)) + "^{2}")
        lead = "What is left has a squared bottom, positive on both sides."
    else:
        bottom = mathwrite.polynomial({2: 1, 1: -2 * a, 0: a * a})
        side = rng.choice((-1, 1, 0, 0))  # so that no answer is the key in over 40%
        sign = (1 if a - r > 0 else -1) * side if side else None
        rest = frac(mathwrite.shift("x", r), mathwrite.shift("x", a))
        lead = "One factor cancels and one stays below, so the quotient is unbounded."
    tex = lim(at(a, side), tidy(frac(top, bottom)))
    value = a - r
    head = rf"The top is near \({value}\) after one factor is cancelled."
    options = []
    for candidate in (1, -1):
        right = sign == candidate
        if right:
            small = "positive" if left_squared or side > 0 else "negative"
            where = "on both sides" if left_squared else "on the side asked for"
            fb, trap = f"{head} The bottom left over is small and {small} {where}.", None
        elif sign is None:
            fb, trap = "This is what one side does. The other side goes the other way.", SIDE
        elif left_squared:
            fb, trap = "The sign is wrong: the squared bottom is positive on both sides.", SIGN
        else:
            fb, trap = "The sign on this side was read the wrong way.", SIGN
        options.append((says_infinite(candidate), fb, right, trap))
    if left_squared:
        fb = r"\(\frac{0}{0}\) is not a value, and it is not 0. Factor and cancel first."
        options.append((says_number(0), fb, False, ZERO))
    else:
        fb = (
            rf"This cancels \({mathwrite.shift('x', a)}\) twice from the bottom and once from "
            "the top. It cancels once from each."
        )
        options.append((says_number(value), fb, False, ZERO))
    if sign is None:
        fb = "One side goes up without bound and the other down."
        options.append((paragraph(NO_SIDES), fb, True, None))
    else:
        fb = (
            "Only one side is asked for, and there the values grow without bound."
            if side
            else "A squared bottom has the same sign on both sides, so they agree."
        )
        options.append((paragraph(NO_SIDES), fb, False, SIDE))
    below = mathwrite.shift("x", a)
    if sign is None:
        ending = (
            rf"\({below}\) changes sign at \({a}\), so the two sides go to opposite infinities."
        )
    else:
        kind = "positive" if left_squared or side > 0 else "negative"
        ending = (
            rf"The bottom left over is a small {kind} number, so the quotient goes to "
            rf"\({INF if sign > 0 else MINUS_INF}\)."
        )
    explanation = [
        paragraph("Factor the top and cancel one factor. " + lead),
        math(rf"{frac(factor(a) + factor(r), bottom)} = {rest}", display=True),
        paragraph(f"{head} {ending}"),
    ]
    return statement([math(tex, display=True)], options, explanation, tex)


def _cancel_under_bars(rng: Random) -> Draft:
    """A factor to cancel under an absolute value."""
    a = nonzero(rng, -5, 6)
    inner = mathwrite.shift("x", a)
    shape = rng.choice(("plain", "plain", "square"))
    if shape == "square":
        top, bottom = mathwrite.polynomial({2: 1, 1: -2 * a, 0: a * a}), absolute(inner)
        side = rng.choice((0, 0, 1, -1))
        value, differ = 0, False
        scale = rng.choice((1, 2))
        lead = (
            rf"The top is \(\left({inner}\right)^{{2}}\), so the quotient is \(|{inner}|\), "
            "which goes to 0."
        )
    else:
        r = nonzero(rng, -8, 8)
        if r == a:
            raise Reject("double root")
        scale = abs(a - r)
        side = rng.choice((-1, 1, 0))
        other = mathwrite.shift("x", r)
        if rng.random() < 0.5:
            top, bottom = roots(a, r), absolute(inner)
            right_side = a - r
            split = rf"\(\frac{{{inner}}}{{{absolute(inner)}}}\)"
            rest = rf"\({other}\)"
        else:
            top, bottom = absolute(roots(a, r)), inner
            right_side = abs(a - r)
            split = rf"\(\frac{{{absolute(inner)}}}{{{inner}}}\)"
            rest = rf"\({absolute(other)}\)"
        value = right_side * side
        lead = (
            rf"The quadratic is \({factor(a)}{factor(r)}\). {split} is \(-1\) left of "
            rf"\({a}\) and 1 right of it, and {rest} approaches \({right_side}\). So the quotient "
            rf"approaches \({-right_side}\) from the left and \({right_side}\) from the right."
        )
        differ = not side
    tex = lim(at(a, side), tidy(frac(top, bottom)))
    options = []
    for candidate in (scale, -scale, 0):
        right = not differ and candidate == value
        if right:
            fb, trap = lead, None
        elif candidate == 0 and shape != "square":
            fb, trap = (
                r"The quotient is \(\frac{0}{0}\) at the point, which is not the value 0.",
                ZERO,
            )
        elif shape == "square":
            fb, trap = (
                "The top has one more factor than the bottom. After one cancels, what is left "
                "still goes to 0.",
                ZERO,
            )
        elif differ:
            fb, trap = (
                "This is what one side approaches. The other side has the opposite sign.",
                SIDE,
            )
        else:
            fb, trap = "The sign of the inside was read the wrong way on the side asked for.", SIGN
        options.append((says_number(candidate), fb, right, trap))
    if differ:
        fb = "The quotient approaches two numbers that are opposites."
        options.append((paragraph(NO_SIDES), fb, True, None))
        explanation = work(lead + " The two sides differ, so there is no limit.")
    else:
        fb = "Only one side is asked for." if side else "Both sides approach the same value here."
        options.append((paragraph(NO_SIDES), fb, False, SIDE))
        explanation = work(lead)
    return statement([math(tex, display=True)], options, explanation, tex)


_EASY_CHOICE = (_one_sided_piece, _joint, _quotient_side)
_MEDIUM_CHOICE = (_absolute, _unbounded)
_HARD_CHOICE = (_cancel_then_unbounded, _cancel_under_bars)


def _draw_described(rng: Random, level: str) -> Draft:
    families = {"easy": _EASY_CHOICE, "medium": _MEDIUM_CHOICE, "hard": _HARD_CHOICE}[level]
    return drawn(families, rng, level)


TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 40, "medium": 65, "hard": 90},
        author=AUTHOR,
    )
    for key, draw, solve in (
        ("t1", _draw_finite, solve_value),
        ("t2", _draw_described, solve_statement),
    )
]


# -- machine checks of the hand-written questions ----------------------------


def _s02(q) -> Fraction:
    """lim (sqrt(ax + b) - c)/x = d: find b from the top vanishing and a from the value."""
    ((tex,),) = [formulas(q.stem[:1])]
    found = re.fullmatch(
        r"\\lim_\{x \\to 0\} \\frac\{\\sqrt\{ax \+ b\} - (\d+)\}\{x\} = (\d+)", tex
    )
    if found is None or plain_text([q.stem[-1]]) != r"What is the value of \(a + b\)?":
        raise ValueError("another question")
    c, d = int(found[1]), int(found[2])
    b = c * c
    for a in range(1, 400):
        value = mathread.limit(lambda x, a=a: (mpmath.sqrt(a * x + b) - c) / x, mpmath.mpf(0), 0)
        if mathread.close(value, d):
            return Fraction(a + b)
    raise ValueError("no constant gives that limit")


def _s03(q) -> Fraction:
    """lim (f(x) - L)/(x - a) = m: the limit of a witness f, whose numbers come from the print."""
    text = plain_text(q.stem)
    found = re.search(r"\\lim_\{x \\to (\d+)\} \\frac\{f\(x\) - (\d+)\}\{x - (\d+)\} = (\d+)", text)
    if found is None or "What is" not in text:
        raise ValueError("another question")
    a, shift, minus, m = (int(part) for part in found.groups())
    if a != minus:
        raise ValueError("the bottom is not x minus the point")

    def witness(x):
        return shift + m * (x - a) + (x - a) ** 2

    return mathread.limit(witness, mpmath.mpf(a), 0)


CHECKS = {"s02": _s02, "s03": _s03}
