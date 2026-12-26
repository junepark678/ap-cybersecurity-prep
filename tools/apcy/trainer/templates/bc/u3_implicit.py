r"""Variants for Calculus BC, ``bc-u3-implicit``: derivatives of relations, points and tangents.

``t1`` asks which of four expressions is dy/dx: separate powers and a function of y (easy), a
product (medium), a function of xy or of x + ky (hard). Every option is the right derivative of
one of four confusable relations, one of which is printed. ``t2`` asks about points and tangent
lines: a slope or a line at a given point (easy), a point that must be found first and a product
(medium), a constant from a given slope and the coordinates where the tangent is level or upright
(hard). ``draw`` differentiates each term by rule. A typed near value is what one slip on that
route gives.

The solvers read only the printed relation and never differentiate by rule. ``t1`` finds three
points on the printed curve by bisection and takes the slope there from numerical partial
derivatives. ``t2`` follows the curve itself: it solves for y next to the point and differentiates
those values numerically; for a level or upright tangent it looks for the highest or lowest point,
or the point furthest to a side, of the closed curve.
"""

from __future__ import annotations

import math as fmath
import re
from dataclasses import dataclass
from fractions import Fraction
from math import gcd, isqrt
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Numeric,
    Printed,
    Reject,
    Template,
    math,
    plain_text,
)
from apcy.trainer.templates.bc._b549_draw import (
    ORDERS,
    Row,
    apart,
    offered,
    placed,
    shown,
    square,
)
from apcy.trainer.templates.bc._b549_read import when_asked
from apcy.trainer.templates.bc._shared import bracket, drawn, nonzero, tidy, typed, work

SKILL = "bc-u3-implicit"
AUTHOR = "sonnet-5.6"

INTRO = r"The equation below defines \(y\) implicitly as a function of \(x\)."
ASKS = r"Which of these is \(\frac{dy}{dx}\)?"


# -- printing -----------------------------------------------------------------


@dataclass(frozen=True)
class Term:
    """``c x^i y^j f``, where ``f`` is a printed function such as ``\\cos\\left(xy\\right)``."""

    c: int
    i: int = 0
    j: int = 0
    f: str = ""


def _factor(t: Term) -> str:
    parts = []
    if t.i:
        parts.append(mathwrite.power("x", t.i))
    if t.j:
        parts.append(mathwrite.power("y", t.j))
    return "".join(parts) + t.f


def _sum(terms: list[Term]) -> str:
    """The terms with a positive one first, where there is one."""
    ordered = sorted(terms, key=lambda t: t.c < 0)
    return mathwrite.signed_sum([(t.c, _factor(t)) for t in ordered])


def _merged(terms: list[Term]) -> list[Term]:
    found: dict[tuple, int] = {}
    for t in terms:
        key = (t.i, t.j, t.f)
        found[key] = found.get(key, 0) + t.c
    return [Term(c, *key) for key, c in found.items() if c]


def _ratio(top: list[Term], bottom: list[Term]) -> str:
    """``top / bottom`` in lowest terms, the sign outside where the whole top is negative."""
    top, bottom = _merged(top), _merged(bottom)
    if not top or not bottom:
        raise Reject("nothing to divide")
    both = top + bottom
    common = gcd(*(t.c for t in both))
    i, j = min(t.i for t in both), min(t.j for t in both)
    top = [Term(t.c // common, t.i - i, t.j - j, t.f) for t in top]
    bottom = [Term(t.c // common, t.i - i, t.j - j, t.f) for t in bottom]
    if all(t.c < 0 for t in bottom):
        top = [Term(-t.c, t.i, t.j, t.f) for t in top]
        bottom = [Term(-t.c, t.i, t.j, t.f) for t in bottom]
    sign = ""
    if all(t.c < 0 for t in top):
        sign, top = "-", [Term(-t.c, t.i, t.j, t.f) for t in top]
    if bottom == [Term(1)]:
        return sign + (_sum(top) if len(top) == 1 else bracket(_sum(top)) if sign else _sum(top))
    return rf"{sign}\frac{{{_sum(top)}}}{{{_sum(bottom)}}}"


def _side(terms: list[Term]) -> str:
    return _sum(_merged(terms))


# -- t1: which is dy/dx --------------------------------------------------------


def _flip(terms: list[Term]) -> list[Term]:
    return [Term(-t.c, t.i, t.j, t.f) for t in terms]


def _solved(top: list[Term], bottom: list[Term]) -> str | None:
    """``top / bottom``, or nothing where a slip leaves no part to divide."""
    try:
        return _ratio(top, bottom)
    except Reject:
        return None


def _minus_signs(options: list) -> list[int]:
    return [plain_text(option).count("-") for option in options]


def _offer(
    rng: Random, printed: tuple, right: str, pool: list, why: str, also: tuple = ()
) -> Draft:
    """The key among three rows of ``pool``; ``printed`` is (equation, differentiated line, gap),
    and ``also`` names orders that weigh more for this form."""
    equation, line, gap = printed
    tidy(right)
    rows = [row for row in pool if row[0]]
    wrong = placed(rng, right, rows, (*ORDERS, distract.sharing, _minus_signs, *also))
    points = _curve(gap)
    if len(points) < 4:
        raise Reject("too little of the curve is near the origin")
    apart([right, *(row[0] for row in wrong)], points)
    return offered(
        [INTRO, shown(equation), ASKS],
        right,
        why,
        wrong,
        [
            r"Differentiate both sides with respect to \(x\). Every \(y\) brings a factor "
            r"\(\frac{dy}{dx}\), written \(y'\) here.",
            shown(line),
            r"Gather the terms with \(y'\) on one side and divide.",
            shown(rf"\frac{{dy}}{{dx}} = {right}"),
        ],
    )


def _among(
    rng: Random,
    printed: tuple,
    key: tuple,
    slips: list,
    why: str,
    other: tuple | None = None,
) -> Draft:
    """A choice of dy/dx whose wrong options are slips on the printed relation.

    ``key`` is the top and bottom terms of the quotient. A slip is
    ``(change of (top, bottom), what is said, trap)``; the slips are offered singly, in pairs and
    upside down. ``other`` is one confusable relation as
    ``((top, bottom), what is said, trap)``: at most one option answers another question.
    """
    pool = []
    for n, (change, said, trap) in enumerate(slips):
        pool.append((_solved(*change(*key)), said, trap))
        for also, more, _ in slips[n + 1 :]:
            pool.append((_solved(*also(*change(*key))), f"{said} {more}", trap))
    upside = "This divides the wrong way: the terms with the derivative are the divisor."
    pool.append((_solved(key[1], key[0]), upside, "solving-slip"))
    if other:
        pool.append((_solved(*other[0]), other[1], other[2]))
    return _offer(rng, printed, _ratio(*key), pool, why)


HELD_ALL = r"Every term that holds y brings a factor of the derivative, and no other term does."


def _e_powers(rng: Random) -> Draft:
    """a x^m + b y^n = c x + d, or with c y on the right."""
    a, b = rng.randint(1, 5), rng.randint(1, 4)
    m, n = rng.sample((2, 3, 4, 5), 2)
    c, d = nonzero(rng, -7, 7), nonzero(rng, -12, 12)
    in_y = rng.random() < 0.5
    linear = Term(c, 0, 1) if in_y else Term(c, 1)
    equation = f"{_side([Term(a, m), Term(b, 0, n)])} = {_side([linear, Term(d)])}"
    power, held = Term(-a * m, m - 1), Term(b * n, 0, n - 1)
    top = ([] if in_y else [Term(c)]) + [power]
    bottom = [held] + ([Term(-c)] if in_y else [])
    line = rf"{_side([Term(a * m, m - 1)])} + {_side([held])}y' = " + (
        mathwrite.term(c, "y'") if in_y else str(c)
    )

    def swap(terms: list[Term], old: Term, new: Term) -> list[Term]:
        return [new if t == old else t for t in terms]

    slips = [
        (
            lambda t, u: (swap(t, power, Term(a * m, m - 1)), u),
            rf"The term \({mathwrite.term(a, mathwrite.power('x', m))}\) changes its sign when "
            "it is moved across.",
            "solving-slip",
        ),
        (
            lambda t, u: ([*t, Term(d)], u),
            f"The constant {d} has the derivative 0.",
            "solving-slip",
        ),
        (
            lambda t, u: (t, swap(u, held, Term(b * n, 0, n))),
            "The power of y is lowered by one.",
            None,
        ),
        (
            lambda t, u: (swap(t, power, Term(-a, m - 1)), u),
            "The exponent of x comes down as a factor.",
            None,
        ),
    ]
    if in_y:
        slips.append(
            (
                lambda t, u: ([*t, Term(c)], [x for x in u if x != Term(-c)]),
                rf"\({mathwrite.term(c, 'y')}\) holds y, so its derivative has the factor "
                r"\(\frac{dy}{dx}\).",
                "chain-factor",
            )
        )
    else:
        slips.append(
            (
                lambda t, u: ([x for x in t if x != Term(c)], [*u, Term(-c)]),
                rf"\({mathwrite.term(c, 'x')}\) holds no y, so it takes no factor "
                r"\(\frac{dy}{dx}\).",
                "chain-factor",
            )
        )
    exchanged = (
        ([] if in_y else [Term(c)]) + [Term(-a * n, n - 1)],
        [Term(b * m, 0, m - 1)] + ([Term(-c)] if in_y else []),
    )
    said = rf"This is for the powers \(x^{{{n}}}\) and \(y^{{{m}}}\), which are exchanged here."
    return _among(
        rng,
        (
            equation,
            line,
            lambda x, y: a * x**m + b * y**n - c * (y if in_y else x) - d,
        ),
        (top, bottom),
        slips,
        HELD_ALL,
        (exchanged, said, None),
    )


# Two pairs of functions of y that are easy to take for one another: the printed G(y), its
# derivative as a term, and G in floats.
PAIRS = (
    (
        (r"\sin\left(y\right)", Term(1, f=r"\cos\left(y\right)"), fmath.sin),
        (r"\cos\left(y\right)", Term(-1, f=r"\sin\left(y\right)"), fmath.cos),
    ),
    (
        ("e^{y}", Term(1, f="e^{y}"), fmath.exp),
        (r"\ln\left(y\right)", None, fmath.log),
    ),
)


def _times_y(terms: list[Term]) -> list[Term]:
    return [Term(t.c, t.i, t.j + 1, t.f) for t in terms]


def _e_function(rng: Random) -> Draft:
    """G(y) + b y = a x^m + d, or with b x on the left."""
    pair = rng.choice(PAIRS)
    which, in_x = rng.randrange(2), rng.random() < 0.5
    printed, derivative, g = pair[which]
    b = rng.randint(2, 6)
    a, m = rng.randint(1, 3), rng.randint(2, 4)
    d = nonzero(rng, -9, 9)
    equation = (
        f"{printed} + {mathwrite.term(b, 'x' if in_x else 'y')} = {_side([Term(a, m), Term(d)])}"
    )
    slope = Term(a * m, m - 1)

    def quotient(chosen, of_g: Term | None) -> tuple:
        """Top and bottom from the slips' two lists: ``chosen`` is (top, the rest of the bottom)."""
        top, rest = chosen
        if of_g is None:  # ln y: 1/y, cleared by multiplying by y
            return _times_y(top), [Term(1), *_times_y(rest)]
        return top, [of_g, *rest]

    plain = ([slope, Term(-b)] if in_x else [slope], [] if in_x else [Term(b)])
    key = quotient(plain, derivative)
    if derivative is None:
        held = r"\frac{1}{y}y'" if in_x else rf"\left(\frac{{1}}{{y}} + {b}\right)y'"
    else:
        held = _side(key[1])
        held = f"{held if in_x else bracket(held)}y'"
    right = _side([slope])
    line = f"{_join(held, str(b))} = {right}" if in_x else f"{held} = {right}"

    def on_quotient(top_change, rest_change, of_g=derivative):
        return quotient((top_change(plain[0]), rest_change(plain[1])), of_g)

    # Each slip changes the lists before the quotient is formed: (top change, bottom change).
    keep = lambda terms: terms  # noqa: E731
    changes = [
        (
            lambda t: [*t, Term(d)],
            keep,
            f"The constant {d} has the derivative 0.",
            "solving-slip",
        ),
        (
            lambda t: [Term(a, m - 1) if x == slope else x for x in t],
            keep,
            "The exponent of x comes down as a factor.",
            None,
        ),
    ]
    if in_x:
        changes += [
            (
                lambda t: [Term(b) if x == Term(-b) else x for x in t],
                keep,
                rf"The {b} changes its sign when it is moved across.",
                "solving-slip",
            ),
            (
                lambda t: [x for x in t if x != Term(-b)],
                lambda u: [*u, Term(b)],
                rf"\({b}x\) holds no y, so it takes no factor \(\frac{{dy}}{{dx}}\).",
                "chain-factor",
            ),
        ]
    else:
        changes += [
            (
                keep,
                lambda u: [Term(-b) if x == Term(b) else x for x in u],
                rf"The sign of \({b}\frac{{dy}}{{dx}}\) is wrong.",
                "solving-slip",
            ),
            (
                lambda t: [*t, Term(-b)],
                lambda u: [x for x in u if x != Term(b)],
                rf"\({b}y\) holds y, so its derivative has the factor \(\frac{{dy}}{{dx}}\).",
                "chain-factor",
            ),
        ]
    pool = [(on_quotient(t, u), said, trap) for t, u, said, trap in changes]
    for n, (t, u, said, trap) in enumerate(changes):
        for t2, u2, more, _ in changes[n + 1 :]:
            chosen = quotient((t2(t(plain[0])), u2(u(plain[1]))), derivative)
            pool.append((chosen, f"{said} {more}", trap))
    if derivative is not None:
        undone = Term(1, f=printed)
        pool.append((quotient(plain, undone), rf"\({printed}\) has to be differentiated.", None))
        if derivative.c < 0 or "cos" in derivative.f:
            flipped = Term(-derivative.c, f=derivative.f)
            said = rf"The sign of the derivative of \({printed}\) is wrong."
            pool.append((quotient(plain, flipped), said, None))
    rows = [(_solved(*chosen), said, trap) for chosen, said, trap in pool]
    other, other_derivative, _ = pair[1 - which]
    said = rf"This uses the derivative of \({other}\), but the equation has \({printed}\)."
    return _offer(
        rng,
        (equation, line, lambda x, y: g(y) + b * (x if in_x else y) - a * x**m - d),
        _ratio(*key),
        rows
        + [
            (
                _solved(key[1], key[0]),
                "This divides the wrong way: the terms with the derivative are the divisor.",
                "solving-slip",
            ),
            (_solved(*quotient(plain, other_derivative)), said, None),
        ],
        HELD_ALL,
    )


# The hard forms ask for one of four confusable relations: each option is the right derivative of
# one of them, so only the printed relation says which.

SAMPLE_X = (-2.3, -1.7, -1.1, -0.6, 0.45, 0.85, 1.35, 1.9, 2.4)


def _curve(gap) -> list[dict]:
    """Points of ``gap(x, y) = 0``, found by bisection in floats."""
    found = []
    for x in SAMPLE_X:
        previous = None
        for i in range(121):
            y = -6.03 + i * 0.1
            try:
                value = gap(x, y)
            except (OverflowError, ValueError):
                previous = None
                continue
            if previous is not None and (previous[1] < 0) != (value < 0):
                low, high = previous[0], y
                for _ in range(60):
                    middle = (low + high) / 2
                    if (gap(x, middle) < 0) == (previous[1] < 0):
                        low = middle
                    else:
                        high = middle
                found.append({"x": x, "y": low})
                break
            previous = (y, value)
        if len(found) == 5:
            break
    return found


def _relations(rng: Random, made: dict, words: list, why: str) -> Draft:
    """``made[traits]`` is ``(equation, differentiated line, top terms, bottom terms, gap)``."""
    rows = []
    for traits, (equation, line, top, bottom, _) in made.items():
        key = _ratio(top, bottom)
        tidy(key)
        rows.append(
            Row(
                traits,
                [INTRO, shown(equation), ASKS],
                key,
                [
                    r"Differentiate both sides with respect to \(x\). Every \(y\) brings a factor "
                    r"\(\frac{dy}{dx}\), written \(y'\) here.",
                    shown(line),
                    r"Gather the terms with \(y'\) on one side and divide.",
                    shown(rf"\frac{{dy}}{{dx}} = {key}"),
                ],
            )
        )
    # Every row is checked before the asked one is drawn, so that no refusal favors a row. On
    # its own curve no other option may agree with a row's, as one can where the curve holds a
    # straight line.
    for row, (*_, gap) in zip(rows, made.values()):
        points = _curve(gap)
        if len(points) < 4:
            raise Reject("too little of the curve is near the origin")
        for other in rows:
            if other is not row:
                apart([row.option, other.option], points)
    return square(rng, rows, words, why)


def _derivative_line(explicit: list[Term], bottom: list[Term], right: str) -> str:
    """The differentiated equation: the terms free of y', then those with it."""
    held = _side(bottom)
    with_slope = f"{held if len(bottom) == 1 else bracket(held)}y'"
    return (
        _join(_side(explicit), with_slope) + f" = {right}"
        if explicit
        else (f"{with_slope} = {right}")
    )


def _m_product(rng: Random) -> Draft:
    """a x^m y^n + b y^k = c x + d, or with b x^k in place of b y^k."""
    m, n = rng.sample((1, 2, 3, 4), 2)
    a, b, c = nonzero(rng, -4, 4), nonzero(rng, -4, 4), nonzero(rng, -6, 6)
    k, d = rng.randint(2, 4), nonzero(rng, -12, 12)
    letter = rng.random() < 0.5
    lone = Term(b, k, 0) if letter else Term(b, 0, k)
    equation = f"{_side([Term(a, m, n), lone])} = {_side([Term(c, 1), Term(d)])}"
    if not letter and m == 1 and k == n and a * d == b * c:
        raise Reject("y is constant")  # both sides are multiples of one x + e

    def parts(i: int, j: int) -> tuple:
        """The terms with no y', and those with it, for the product x^i y^j."""
        in_x = [Term(a * i, i - 1, j)] + ([Term(b * k, k - 1)] if letter else [])
        in_y = [Term(a * j, i, j - 1)] + ([] if letter else [Term(b * k, 0, k - 1)])
        return in_x, in_y

    explicit, bottom = parts(m, n)
    top = [Term(c), *_flip(explicit)]
    line = _derivative_line(explicit, bottom, str(c))
    by_x, by_y = Term(a * m, m - 1, n), Term(a * n, m, n - 1)

    def without(terms: list[Term], gone: Term) -> list[Term]:
        return [t for t in terms if t != gone]

    pool = [
        (
            _solved(top, without(bottom, by_y)),
            r"The product lost its term with \(\frac{dy}{dx}\): \(x\) stays while the power "
            r"of \(y\) is differentiated.",
            "product-rule",
        ),
        (
            _solved([Term(c), *_flip(without(explicit, by_x))], bottom),
            r"The product lost the term in which the power of \(x\) is differentiated.",
            "product-rule",
        ),
        (
            _solved([Term(-c), *_flip(explicit)], bottom),
            r"The right side keeps its sign: nothing moves it to the other side.",
            "solving-slip",
        ),
        (
            _solved([Term(c), *explicit], bottom),
            "The terms moved across change their sign.",
            "solving-slip",
        ),
        (
            _solved(bottom, top),
            "This divides the wrong way: the terms with the derivative are the divisor.",
            "solving-slip",
        ),
    ]
    unmoved = [Term(c), *explicit]
    pool += [
        (
            _solved(bottom, unmoved),
            "The terms moved across change their sign, and this divides the wrong way.",
            "solving-slip",
        ),
        (
            _solved(unmoved, without(bottom, by_y)),
            r"The product lost its term with \(\frac{dy}{dx}\), and the terms moved across change "
            "their sign.",
            "product-rule",
        ),
    ]
    # One confusable relation, with the exponents exchanged: its two halves match each other.
    exchanged, under = parts(n, m)
    products = [mathwrite.power("x", p) + mathwrite.power("y", q) for p, q in ((m, n), (n, m))]
    pool.append(
        (
            _solved([Term(c), *_flip(exchanged)], under),
            rf"This is for \({products[1]}\), but the product in the equation is "
            rf"\({products[0]}\).",
            None,
        )
    )
    return _offer(
        rng,
        (
            equation,
            line,
            lambda x, y: a * x**m * y**n + b * (x if letter else y) ** k - c * x - d,
        ),
        _ratio(top, bottom),
        pool,
        "The product gives two terms, and each term that holds a power of y brings the factor of "
        "the derivative.",
        (distract.sharing, distract.sharing),
    )


# printed G(y), G'(y), sign of G', and both as floats
FACTORS = {
    "exp": ("e^{y}", "e^{y}", 1, fmath.exp),
    "sin": (r"\sin\left(y\right)", r"\cos\left(y\right)", 1, fmath.sin),
    "cos": (r"\cos\left(y\right)", r"\sin\left(y\right)", -1, fmath.cos),
}


def _m_function(rng: Random) -> Draft:
    """a x^i G(y) + b y = c x^j + d, or a x^i + G(y) + b y on the left."""
    g, derivative, sign, value = FACTORS[rng.choice(tuple(FACTORS))]
    i, j = rng.sample((1, 2, 3), 2)
    a, b, c = nonzero(rng, -4, 4), nonzero(rng, -5, 5), nonzero(rng, -6, 6)
    d = nonzero(rng, -9, 9)
    if abs(a) == 1 or abs(b) == 1:
        raise Reject("too plain to tell the forms apart")
    added = rng.random() < 0.35

    def parts(summed: bool) -> tuple:
        """The terms with no y', and those with it, read as a sum or as a product."""
        if summed:
            return [Term(a * i, i - 1)], [Term(sign, 0, 0, derivative), Term(b)]
        return [Term(a * i, i - 1, 0, g)], [Term(a * sign, i, 0, derivative), Term(b)]

    if added:
        head = f"{mathwrite.term(a, mathwrite.power('x', i))} + {g}"
    else:
        head = mathwrite.term(a, mathwrite.power("x", i) + g)
    left = f"{head} {'+' if b > 0 else '-'} {mathwrite.term(abs(b), 'y')}"
    equation = f"{left} = {_side([Term(c, j), Term(d)])}"
    explicit, bottom = parts(added)
    right = [Term(c * j, j - 1)]
    top = right + _flip(explicit)
    line = _derivative_line(explicit, bottom, _side(right))
    of_g, of_y = bottom

    misread_top, misread_bottom = parts(not added)
    misread = (
        r"This uses the product rule, but in the equation the two terms are added."
        if added
        else r"This is for a sum, but in the equation the power of \(x\) multiplies the function "
        r"of \(y\): the product rule gives two terms."
    )
    pool = [
        (_solved(right + _flip(misread_top), misread_bottom), misread, "product-rule"),
        (
            _solved(right + explicit, bottom),
            "The terms moved across change their sign.",
            "solving-slip",
        ),
        (
            _solved(_flip(right) + _flip(explicit), bottom),
            r"The right side keeps its sign: nothing moves it to the other side.",
            "solving-slip",
        ),
        (
            _solved(bottom, top),
            "This divides the wrong way: the terms with the derivative are the divisor.",
            "solving-slip",
        ),
        (
            _solved(top, [Term(-of_g.c, of_g.i, of_g.j, of_g.f), of_y]),
            rf"The sign of the derivative of \({g}\) is wrong.",
            None,
        ),
        (
            _solved(top, [Term(a if not added else 1, of_g.i, 0, g), of_y]),
            rf"\({g}\) has to be differentiated.",
            None,
        ),
    ]
    if not added:
        pool += [
            (
                _solved(top, [of_y]),
                r"The product lost its term with \(\frac{dy}{dx}\): the power of \(x\) stays while "
                r"the function of \(y\) is differentiated.",
                "product-rule",
            ),
            (
                _solved(right, bottom),
                r"The product lost the term in which the power of \(x\) is differentiated.",
                "product-rule",
            ),
        ]
    return _offer(
        rng,
        (
            equation,
            line,
            lambda x, y: (
                (a * x**i + value(y) if added else a * x**i * value(y)) + b * y - c * x**j - d
            ),
        ),
        _ratio(top, bottom),
        pool,
        r"The term with \(x\) and \(y\) was differentiated by its own rule, and the derivative of "
        r"the function of \(y\) brings \(\frac{dy}{dx}\).",
    )


def _outer(rng: Random) -> tuple:
    """(H printed around u, H' printed around u, the sign of H', H as floats)."""
    name = rng.choice(("sin", "cos", "exp", "cube"))
    if name == "exp":
        show_h = lambda u: f"e^{{{u}}}"  # noqa: E731
        return show_h, show_h, 1, fmath.exp
    if name == "cube":
        n = rng.choice((3, 4))
        shift = rng.randint(1, 4)
        return (
            lambda u: f"{bracket(f'{u} + {shift}')}^{{{n}}}",
            lambda u: mathwrite.power(bracket(f"{u} + {shift}"), n - 1),
            n,
            lambda u: (u + shift) ** n,
        )
    other, sign, value = ("cos", 1, fmath.sin) if name == "sin" else ("sin", -1, fmath.cos)
    return (
        lambda u: rf"\{name}{bracket(u)}",
        lambda u: rf"\{other}{bracket(u)}",
        sign,
        value,
    )


def _nested(rng: Random, insides: list, words: tuple) -> Draft:
    """a H(u) + b w = c x^j + d. ``insides`` are two of ``(u, du/dx, du/dy, u as floats)``, and w is
    y or x."""
    show_h, show_d, sign, value = _outer(rng)
    a, b, c = rng.randint(2, 4), nonzero(rng, -5, 5), nonzero(rng, -6, 6)
    j, d = rng.randint(2, 3), nonzero(rng, -9, 9)
    if abs(b) == 1:
        raise Reject("too plain to tell the forms apart")
    made = {}
    for which, (u, by_x, by_y, inner) in enumerate(insides):
        for letter in (0, 1):
            head = mathwrite.term(a, show_h(u))
            lone = mathwrite.term(abs(b), "x" if letter else "y")
            left = f"{head} {'+' if b > 0 else '-'} {lone}"
            equation = f"{left} = {_side([Term(c, j), Term(d)])}"
            factor = show_d(u)
            top = [Term(c * j, j - 1), Term(-a * sign * by_x[0], 0, by_x[1], factor)]
            bottom = [Term(a * sign * by_y[0], by_y[1], 0, factor)]
            if letter:
                top.append(Term(-b))
            else:
                bottom.append(Term(b))
            of_y = mathwrite.signed_sum(
                [(by_x[0], "y" if by_x[1] else ""), (by_y[0], ("x" if by_y[1] else "") + "y'")]
            )
            line = _join(
                f"{mathwrite.term(a * sign, factor)}{bracket(of_y)}",
                mathwrite.term(b, "" if letter else "y'"),
            )
            made[which, letter] = (
                equation,
                f"{line} = {_side([Term(c * j, j - 1)])}",
                top,
                bottom,
                lambda x, y, z=letter, inner=inner, value=value: (
                    a * value(inner(x, y)) + b * (x if z else y) - c * x**j - d
                ),
            )
    return _relations(
        rng,
        made,
        [
            words,
            (
                r"This differentiates the lone term in \(y\) as if it were a term in \(x\), with "
                r"no \(\frac{dy}{dx}\).",
                r"This gives the lone term in \(x\) a factor \(\frac{dy}{dx}\), but it holds no "
                r"\(y\).",
                "chain-factor",
            ),
        ],
        r"The derivative of the inside multiplies the outer derivative, and each \(y\) brings "
        r"\(\frac{dy}{dx}\).",
    )


def _h_product(rng: Random) -> Draft:
    """The product xy inside, with the sum x + y as the misreading."""
    insides = [
        ("xy", (1, 1), (1, 1), lambda x, y: x * y),
        ("x + y", (1, 0), (1, 0), lambda x, y: x + y),
    ]
    return _nested(
        rng,
        insides,
        (
            r"This is for \(x + y\) inside, but the inside is the product \(xy\), with derivative "
            r"\(y + x\frac{dy}{dx}\).",
            r"This is for \(xy\) inside, but the inside is the sum \(x + y\), with derivative "
            r"\(1 + \frac{dy}{dx}\).",
            "product-rule",
        ),
    )


def _h_sum(rng: Random) -> Draft:
    """x + ky inside, with kx + y as the misreading."""
    k = rng.choice((2, 3, 4, 5))
    insides = [
        (f"x + {k}y", (1, 0), (k, 0), lambda x, y: x + k * y),
        (f"{k}x + y", (k, 0), (1, 0), lambda x, y: k * x + y),
    ]
    return _nested(
        rng,
        insides,
        (
            rf"This is for \({k}x + y\) inside. In \(x + {k}y\) the factor {k} belongs to "
            r"\(\frac{dy}{dx}\).",
            rf"This is for \(x + {k}y\) inside. In \({k}x + y\) the factor {k} belongs to \(x\).",
            "chain-factor",
        ),
    )


EXPRESSION_FORMS = {
    "easy": (_e_powers, _e_function),
    "medium": (_m_product, _m_function),
    "hard": (_h_product, _h_sum),
}


def _expression(rng: Random, level: str) -> Draft:
    return drawn(EXPRESSION_FORMS[level], rng, level)


# -- t2: points and tangent lines ----------------------------------------------

SLOPE = "What is the slope of the tangent line at that point?"
LINE = "Which of these is the line tangent to the curve at that point?"
WHERE = r"What is the slope of the tangent line at the point where \(x = {}\) and \(y > 0\)?"
CONSTANT_K = r"What is \(k\)?"


def _on(point: tuple) -> str:
    return rf"The point \(\left({point[0]}, {point[1]}\right)\) lies on the curve below."


def _join(*parts: str) -> str:
    """Printed terms joined with their signs."""
    text = parts[0]
    for part in parts[1:]:
        text += f" - {part[1:]}" if part.startswith("-") else f" + {part}"
    return text


def _relation(left: list[Term], value: int) -> str:
    return f"{_side(left)} = {value}"


def _bowl(rng: Random) -> tuple:
    """a x^2 + b y^n + d x = c through an integer point: (relation, point, slope, parts)."""
    a, b, n = rng.randint(1, 4), rng.randint(1, 3), rng.choice((2, 2, 3))
    d = rng.choice((0, *range(-6, 7)))
    x0, y0 = nonzero(rng, -4, 4), nonzero(rng, -3, 3)
    c = a * x0**2 + b * y0**n + d * x0
    top, bottom = 2 * a * x0 + d, b * n * y0 ** (n - 1)
    if c == 0 or top == 0 or x0 == y0 or abs(c) > 99 or Fraction(top, bottom).denominator > 12:
        raise Reject("flat or an awkward slope")
    if (a, b, n, d, c) == (1, 3, 2, 0, 7):
        raise Reject("the sheet's worked example")
    left = [Term(a, 2), Term(b, 0, n), Term(d, 1)]
    return _relation(left, c), (x0, y0), Fraction(-top, bottom), (a, b, n, d, c)


def _e_slope(rng: Random) -> Draft:
    relation, (x0, y0), slope, (a, b, n, d, c) = _bowl(rng)
    top, bottom = 2 * a * x0 + d, b * n * y0 ** (n - 1)
    mistakes = [
        (
            -slope,
            r"The sign is wrong: the terms without \(\frac{dy}{dx}\) change sign when moved.",
            "solving-slip",
        ),
        (1 / slope, "This is upside down: it divides by the wrong part.", "solving-slip"),
        (
            Fraction(-top, b * y0 ** (n - 1)),
            f"The exponent {n} did not come down on the power of y.",
            None,
        ),
        (
            Fraction(-(2 * a * y0 + d), b * n * x0 ** (n - 1)),
            "The two coordinates were exchanged.",
            "point-slip",
        ),
    ]
    if d:
        mistakes.append(
            (
                Fraction(-2 * a * x0, bottom),
                rf"The term \({mathwrite.term(d, 'x')}\) was lost: its derivative is \({d}\).",
                "solving-slip",
            )
        )
    mistakes.append(
        (
            Fraction(c - top, bottom),
            "The constant on the right has derivative 0.",
            "solving-slip",
        )
    )
    point = (x0, y0)
    return typed(
        [_on(point), math(relation, display=True), SLOPE],
        slope,
        mistakes,
        work(
            "Differentiate both sides, then put in the point.",
            f"{_side([Term(2 * a, 1), Term(d)])} + "
            f"{mathwrite.term(b * n, mathwrite.power('y', n - 1))}y' = 0",
            _at_point(top, bottom),
            rf"y' = {mathwrite.number(slope)}",
        ),
        identity=f"slope {relation} {point}",
    )


def _at_point(rest, factor) -> str:
    """The differentiated equation with the point put in."""
    return _join(mathwrite.number(rest), mathwrite.term(factor, "y'")) + " = 0"


def _line_tex(point: tuple, slope: Fraction) -> str:
    x0, y0 = point
    rise = mathwrite.term(slope, bracket(mathwrite.shift("x", x0)))
    return f"{mathwrite.shift('y', y0)} = {rise}"


def _tangents(rng: Random, point: tuple, relation: str, fx: int, fy: int, slips: list) -> Draft:
    """The tangent line at ``point``, where the differentiated equation reads ``fx + fy y' = 0``.
    Every option is a line through the point; each of ``slips`` is ``(x terms, y terms, what is
    said, trap)`` as one slip leaves them."""

    def line(top: int, bottom: int) -> str | None:
        if not top or not bottom:
            return None
        slope = Fraction(-top, bottom)
        if slope.denominator > 30 or abs(slope) > 40:
            return None
        return _line_tex(point, slope)

    key = line(fx, fy)
    if key is None or Fraction(fx, fy).denominator > 12 or abs(Fraction(fx, fy)) > 30:
        raise Reject("flat, upright or an awkward slope")
    tidy(key)
    slips = [
        *slips,
        (-fx, fy, "The sign of the slope is wrong.", "solving-slip"),
        (fy, fx, "This slope is upside down: it divides by the wrong part.", "solving-slip"),
        (-fy, fx, "This line is at right angles to the tangent line.", "solving-slip"),
    ]
    rows = [(line(top, bottom), said, trap) for top, bottom, said, trap in slips]
    wrong = placed(rng, key, [row for row in rows if row[0]], (*ORDERS, distract.sharing))
    return offered(
        [_on(point), shown(relation), LINE],
        key,
        "The line passes through the point with the curve's slope there.",
        wrong,
        [
            "Differentiate, put in the point for the slope, then use the point-slope form.",
            shown(_at_point(fx, fy)),
            shown(rf"y' = {mathwrite.number(Fraction(-fx, fy))}"),
            shown(key),
        ],
    )


def _e_line(rng: Random) -> Draft:
    """a x^2 + b y^n + d x = c, or with d y in place of d x."""
    a, b = rng.sample((1, 2, 3, 4, 5), 2)
    n, d = rng.choice((2, 2, 3)), nonzero(rng, -6, 6)
    point = (x0, y0) = (nonzero(rng, -4, 4), nonzero(rng, -3, 3))
    if x0 == y0:
        raise Reject("the coordinates cannot be told apart")
    in_y = rng.random() < 0.5
    value = a * x0**2 + b * y0**n + d * (y0 if in_y else x0)
    if value == 0 or abs(value) > 99:
        raise Reject("an awkward constant")
    moved = mathwrite.term(d, "y" if in_y else "x")
    relation = _relation([Term(a, 2), Term(b, 0, n), Term(d, 0, 1) if in_y else Term(d, 1)], value)
    in_x_part, in_y_part = 0 if in_y else d, d if in_y else 0
    fx, fy = 2 * a * x0 + in_x_part, n * b * y0 ** (n - 1) + in_y_part
    left_out = rf"The term \({moved}\) was not differentiated."
    slips = [
        (fx - in_x_part, fy - in_y_part, left_out, "chain-factor" if in_y else "solving-slip"),
        (
            2 * b * x0 + in_x_part,
            n * a * y0 ** (n - 1) + in_y_part,
            rf"This is for \({mathwrite.term(b, 'x^{2}')}\), but the equation has "
            rf"\({mathwrite.term(a, 'x^{2}')}\).",
            None,
        ),
        (
            fx,
            b * y0 ** (n - 1) + in_y_part,
            f"The exponent {n} did not come down on the power of y.",
            None,
        ),
        (
            2 * a * y0 + in_x_part,
            n * b * x0 ** (n - 1) + in_y_part,
            "The two coordinates were exchanged.",
            "point-slip",
        ),
    ]
    other = mathwrite.term(d, "x" if in_y else "y")
    slips.append(
        (
            fx + (d if in_y else -d),
            fy + (-d if in_y else d),
            rf"This is for \({other}\), but the equation has \({moved}\).",
            "chain-factor",
        )
    )
    return _tangents(rng, point, relation, fx, fy, slips)


def _m_found(rng: Random) -> Draft:
    """x^2 + kxy + y^2 = c at x = a, y > 0."""
    k = rng.choice((-3, -1, 1, 3))  # with 2 or -2 the curve is a pair of lines
    a, y0 = nonzero(rng, -3, 3), rng.randint(1, 5)
    c = a * a + k * a * y0 + y0 * y0
    other = -k * a - y0
    if c <= a * a or other >= 0 or k * a + 2 * y0 == 0 or 2 * a + k * y0 == 0:
        raise Reject("two points or none")
    relation = _relation([Term(1, 2), Term(k, 1, 1), Term(1, 0, 2)], c)
    slope = Fraction(-(2 * a + k * y0), k * a + 2 * y0)
    mistakes = []
    if k * a + 2 * other:
        mistakes.append(
            (
                Fraction(-(2 * a + k * other), k * a + 2 * other),
                "This used the root with y < 0. The question asks for y > 0.",
                "point-slip",
            )
        )
    if k + 2 * y0:
        mistakes.append(
            (
                Fraction(-2 * a, k + 2 * y0),
                r"The term in \(xy\) is a product: its derivative has two terms.",
                "product-rule",
            )
        )
    mistakes += [
        (
            Fraction(-(2 * a + k * y0), 2 * y0),
            "Only one term of the product rule was kept.",
            "product-rule",
        ),
        (-slope, "The sign is wrong.", "solving-slip"),
        (1 / slope, "This is upside down.", "solving-slip"),
    ]
    return typed(
        ["Consider the curve below.", math(relation, display=True), WHERE.format(a)],
        slope,
        mistakes,
        work(
            rf"At \(x = {a}\) the equation gives \(y = {y0}\) or \(y = {other}\); take "
            rf"\(y = {y0}\). Then differentiate.",
            _join("2x", mathwrite.term(k, bracket("y + xy'")), "2yy'") + " = 0",
            _at_point(2 * a + k * y0, k * a + 2 * y0),
            rf"y' = {mathwrite.number(slope)}",
        ),
        identity=f"found {relation} {a}",
    )


def _m_line(rng: Random) -> Draft:
    """a x^m y^k + y^2 = c, or with x^2 in place of y^2."""
    a = nonzero(rng, -3, 3)
    m, k = rng.sample((1, 2, 3), 2)
    point = (x0, y0) = (rng.choice((-2, -1, 1, 2)), rng.choice((-2, -1, 1, 2)))
    if x0 == y0:
        raise Reject("the coordinates cannot be told apart")
    in_x = rng.random() < 0.5
    value = a * x0**m * y0**k + (x0 if in_x else y0) ** 2
    if value == 0 or abs(value) > 99:
        raise Reject("an awkward constant")
    lone = Term(1, 2) if in_x else Term(1, 0, 2)
    relation = _relation([Term(a, m, k), lone], value)
    by_x, by_y = a * m * x0 ** (m - 1) * y0**k, a * k * x0**m * y0 ** (k - 1)
    lone_x, lone_y = 2 * x0 if in_x else 0, 0 if in_x else 2 * y0
    fx, fy = by_x + lone_x, by_y + lone_y
    name = "x^{2}" if in_x else "y^{2}"
    product = mathwrite.power("x", k) + mathwrite.power("y", m)
    slips = [
        (lone_x, fy, "The product lost the term from the power of x.", "product-rule"),
        (fx, lone_y, "The product lost the term from the power of y.", "product-rule"),
        (by_x, by_y, rf"The term \({name}\) was not differentiated.", "chain-factor"),
        (
            a * k * x0 ** (k - 1) * y0**m + lone_x,
            a * m * x0**k * y0 ** (m - 1) + lone_y,
            rf"This is for \({product}\), which has the exponents exchanged.",
            None,
        ),
        (
            by_x + (0 if in_x else 2 * x0),
            by_y + (2 * y0 if in_x else 0),
            rf"This is for the other square on its own, but the equation has \({name}\).",
            "chain-factor",
        ),
    ]
    return _tangents(rng, point, relation, fx, fy, slips)


def _h_constant(rng: Random) -> Draft:
    """x^p + kxy + y^q = c with a given slope at a given point."""
    p, q = rng.choice(((2, 2), (3, 2), (2, 3), (3, 3)))
    a, b = nonzero(rng, -3, 3), nonzero(rng, -3, 3)
    k = nonzero(rng, -5, 5)
    top, bottom = p * a ** (p - 1) + k * b, k * a + q * b ** (q - 1)
    if not top or not bottom:
        raise Reject("flat or upright")
    slope = Fraction(-top, bottom)
    if abs(slope.numerator) > 40 or slope.denominator > 20:
        raise Reject("awkward slope")
    rest = p * a ** (p - 1) + q * b ** (q - 1) * slope
    with_slope = b + a * slope
    if not with_slope or not rest:
        raise Reject("k not fixed")
    relation = f"{mathwrite.power('x', p)} + kxy + {mathwrite.power('y', q)} = c"
    mistakes = [
        (
            -rest / slope,
            r"The term \(kxy\) is a product: both factors need the product rule.",
            "product-rule",
        ),
        (
            -rest / b,
            r"The term from \(x\frac{dy}{dx}\) in the product rule is missing.",
            "product-rule",
        ),
        (-rest / (a * slope), r"The term \(y\) from the product rule is missing.", "product-rule"),
        (Fraction(rest, 1) / with_slope, "The sign of the constant is wrong.", "solving-slip"),
        (-rest, r"The derivative of \(kxy\) was taken as \(k\).", "product-rule"),
    ]
    stem = [
        rf"In the equation below, \(k\) and \(c\) are constants. The curve passes through "
        rf"\(\left({a}, {b}\right)\), and the slope of its tangent line there is "
        rf"\({mathwrite.number(slope)}\).",
        math(relation, display=True),
        CONSTANT_K,
    ]
    return typed(
        stem,
        k,
        [(value, fb, trap) for value, fb, trap in mistakes if abs(value.denominator) <= 40],
        work(
            "Differentiate, then put in the point and the slope.",
            _join(
                mathwrite.term(p, mathwrite.power("x", p - 1)),
                r"k\left(y + xy'\right)",
                f"{mathwrite.term(q, mathwrite.power('y', q - 1))}y'",
            )
            + " = 0",
            _join(mathwrite.number(rest), mathwrite.term(with_slope, "k")) + " = 0",
            rf"k = {k}",
        ),
        identity=f"k {p} {q} {a} {b} {k}",
    )


def _other_way(b: int, cc: int, d: int, level: bool):
    """What setting the other part of the fraction to 0 gives for the asked coordinate, at the
    point with the asked sign, where that is a whole number."""
    spread = Fraction(4 * cc, b * b) - 1
    if level:  # the student sets the bottom to 0: x = -2cy/b, and reads x where y > 0
        y = _whole_root(Fraction(d) / (cc * spread))
        value = None if y is None else Fraction(-2 * cc * y, b)
    else:  # the student sets the top to 0: y = -2x/b, and reads y where x > 0
        x = _whole_root(Fraction(d) / spread)
        value = None if x is None else Fraction(-2 * x, b)
    return value if value is not None and value.denominator == 1 else None


def _whole_root(square: Fraction):
    if square <= 0 or square.denominator != 1:
        return None
    root = isqrt(square.numerator)
    return Fraction(root) if root * root == square.numerator else None


def _h_extreme(rng: Random) -> Draft:
    """x^2 + Bxy + Cy^2 = D: the point with a level or an upright tangent."""
    b = rng.choice((-4, -2, -1, 1, 2, 4))
    cc = rng.randint(1, 5)
    if 4 * cc <= b * b:
        raise Reject("not an ellipse")
    s = rng.randint(1, 5)
    level = rng.random() < 0.5
    if level:
        if (2 * s) % b:
            raise Reject("no integer point")
        x, y = s, Fraction(-2 * s, b)
        if y < 0:
            x, y = -x, -y
        d = x * x + b * x * y + cc * y * y
        key, other = x, y
        ask = "horizontal"
        which, wanted = "x", "y"
    else:
        if (2 * cc * s) % b:
            raise Reject("no integer point")
        x, y = Fraction(-2 * cc * s, b), Fraction(s)
        if x < 0:
            x, y = -x, -y
        d = x * x + b * x * y + cc * y * y
        key, other = y, x
        ask = "vertical"
        which, wanted = "y", "x"
    if d.denominator != 1 or not 0 < d <= 200 or key == other:
        raise Reject("constant")
    d, key, other = int(d), Fraction(key), Fraction(other)
    relation = _relation([Term(1, 2), Term(b, 1, 1), Term(cc, 0, 2)], d)
    mistakes = [
        (-key, "This is the other point, the one the question does not ask for.", "point-slip"),
        (other, f"That is the {wanted}-coordinate of the point.", "point-slip"),
    ]
    swapped = _other_way(b, cc, d, level)
    if swapped is not None:
        wrong_part = "The wrong part of the fraction was set to 0."
        mistakes.insert(0, (swapped, wrong_part, "point-slip"))
    numerator = _side([Term(2, 1), Term(b, 0, 1)])
    denominator = _side([Term(b, 1), Term(2 * cc, 0, 1)])
    top_or_bottom = numerator if level else denominator
    stem = [
        "Consider the curve below.",
        math(relation, display=True),
        rf"The curve has two points where the tangent line is {ask}. What is the "
        rf"\({which}\)-coordinate of the one with \({wanted} > 0\)?",
    ]
    return typed(
        stem,
        key,
        mistakes,
        [
            *work(
                rf"The tangent line is {ask} where the {'top' if level else 'bottom'} of "
                r"\(\frac{dy}{dx}\) is 0.",
                rf"\frac{{dy}}{{dx}} = -\frac{{{numerator}}}{{{denominator}}}",
                f"{top_or_bottom} = 0",
            ),
            *work(
                rf"Put this back into the curve and keep the point with \({wanted} > 0\).",
                rf"x = {mathwrite.number(key if level else other)}, \quad "
                rf"y = {mathwrite.number(other if level else key)}",
            ),
        ],
        identity=f"{ask} {b} {cc} {d}",
    )


POINT_FORMS = {
    "easy": (_e_slope, _e_line),
    "medium": (_m_found, _m_line),
    "hard": (_h_constant, _h_extreme),
}


def _unprinted(family):
    """The family, refusing a typed answer that is a number the question prints."""

    def draw(rng: Random) -> Draft:
        draft = family(rng)
        if isinstance(draft.answer, Numeric):
            printed = {int(n) for n in re.findall(r"\d+", plain_text(draft.stem))}
            if abs(Fraction(str(draft.answer.accept))) in printed:
                raise Reject("the answer is printed in the question")
        return draft

    draw.__name__ = family.__name__
    return draw


def _points_and_lines(rng: Random, level: str) -> Draft:
    return drawn([_unprinted(family) for family in POINT_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _difference(tex: str) -> tuple:
    """A printed equation as left minus right, a function of its variables by name."""
    left, right = mathread.read_equation(tex)

    def gap(**values):
        return left(**{n: values[n] for n in left.variables}) - right(
            **{n: values[n] for n in right.variables}
        )

    return gap, sorted({*left.variables, *right.variables})


def _partials(gap, x, y) -> tuple:
    return (
        mpmath.diff(lambda t: gap(x=t, y=y), x),
        mpmath.diff(lambda t: gap(x=x, y=t), y),
    )


def _sign_changes(function, low, high, steps: int):
    """A root in each interval of a scan where the function changes sign."""
    previous = None
    for i in range(steps + 1):
        t = low + (high - low) * mpmath.mpf(i) / steps
        try:
            value = function(t)
        except (mathread.ReadError, ZeroDivisionError):
            previous = None
            continue
        if value == 0:
            yield t
        elif previous and previous[1] * value < 0:
            try:
                root = mpmath.findroot(function, (previous[0], t), solver="anderson")
            except ValueError:
                root = None  # one point fewer; the others still judge the option
            if root is not None:
                yield root
        previous = (t, value) if value else None


def _on_curve(gap, step: int, count: int) -> list[tuple]:
    """A point for each of ``count`` x values, ``step`` thousandths apart and out from 0, where y
    is a function of x nearby."""
    found = []
    # Uneven steps, so that a curve living in a narrow strip is still met.
    for i in range(count):
        x = mpmath.mpf((-1) ** i * ((i + 1) // 2) * step + 7) / 1000
        for y in _sign_changes(
            lambda t: gap(x=x, y=t), mpmath.mpf("-9.13"), mpmath.mpf("9.07"), 91
        ):
            fx, fy = _partials(gap, x, y)
            # A nearly level or upright point tells two formulas apart too weakly.
            if abs(fy) > mpmath.mpf("0.05") and abs(fx) > abs(fy) / 50:
                found.append((x, y))
                break
    return found


def _curve_points(gap) -> list[tuple]:
    """Five points of the curve spread along it, so that no one stretch decides."""
    found = _on_curve(gap, 607, 41)
    if len(found) < 3:
        found = _on_curve(gap, 53, 200)  # a curve in a narrow strip
    if len(found) < 3:
        raise ValueError("fewer than three points found on the curve")
    found.sort()
    spread = min(5, len(found))
    return [found[round(i * (len(found) - 1) / (spread - 1))] for i in range(spread)]


def _agrees(option, points: list, slopes: list) -> bool:
    """Whether the option takes the slope at the points. A point where the two are too near to
    judge is passed over; three points must settle it."""
    settled = 0
    for (x, y), slope in zip(points, slopes):
        try:
            value = option(**{n: {"x": x, "y": y}[n] for n in option.variables})
            if not mathread.close(value, slope):
                return False
        except mathread.ReadError:
            continue
        settled += 1
    if settled < 3:
        raise ValueError("the option cannot be judged")
    return True


def _solve_expression(q: Printed) -> list[str]:
    first, middle, last = q.stem
    if plain_text([first]) != INTRO or plain_text([last]) != ASKS:
        raise ValueError("a question this does not know")
    gap, names = _difference(middle["tex"])
    if names != ["x", "y"]:
        raise ValueError("not a relation between x and y")
    points = _curve_points(gap)
    with mpmath.workdps(40):
        judged, slopes = [], []
        for x, y in points:
            try:
                root = mpmath.findroot(lambda t: gap(x=x, y=t), y)
            except ValueError:
                continue  # where the curve is near upright, the search gives up
            fx, fy = _partials(gap, x, root)
            judged.append((x, y))
            slopes.append(-fx / fy)
    right = []
    for identifier, content in q.options:
        (block,) = content
        if _agrees(mathread.read_expr(block["tex"]), judged, slopes):
            right.append(identifier)
    return right


def _follow(gap, x0, y0) -> mpmath.mpf:
    """The slope at a point, from y itself solved next to it."""

    def height(x):
        return mpmath.findroot(lambda t: gap(x=x, y=t), y0)

    return mpmath.diff(height, x0)


def _point_of(text: str) -> tuple:
    found = re.fullmatch(
        r"The point \\\(\\left\((-?\d+), (-?\d+)\\right\)\\\) lies on the curve below\.", text
    )
    if found is None:
        raise ValueError(f"a sentence this does not know: {text!r}")
    return int(found[1]), int(found[2])


def _slope_at(q: Printed) -> tuple:
    """The point, the relation's slope there and the question line."""
    first, middle, last = q.stem
    point = _point_of(plain_text([first]))
    gap, _ = _difference(middle["tex"])
    if not mathread.close(gap(x=point[0], y=point[1]), 0):
        raise ValueError("the point is not on the curve")
    return point, _follow(gap, mpmath.mpf(point[0]), mpmath.mpf(point[1])), plain_text([last])


def _line_holds(tex: str, point: tuple, slope) -> bool:
    left, right = mathread.read_equation(tex)
    if list(left.variables) != ["y"] or list(right.variables) != ["x"]:
        raise ValueError("a line this does not read")

    def height(x):
        return right(x=x) - left(y=0)

    rise = height(point[0] + 1) - height(point[0])
    return mathread.close(height(point[0]), point[1]) and mathread.close(rise, slope)


def _extreme(gap, level: bool) -> list[tuple]:
    """The two points of a closed curve a x^2 + b xy + c y^2 = d that lie highest and lowest
    (level tangent), or furthest right and left (upright tangent)."""
    constant = -gap(x=0, y=0)
    if constant <= 0:
        raise ValueError("no closed curve")

    def point(t):
        across, up = mpmath.cos(t), mpmath.sin(t)
        size = gap(x=across, y=up) + constant
        if size <= 0:
            raise ValueError("not a closed curve")
        reach = mpmath.sqrt(constant / size)
        return reach * across, reach * up

    def measure(t):
        return point(t)[1 if level else 0]

    step = 2 * mpmath.pi / 360
    found = []
    for sign in (1, -1):
        start = max(range(360), key=lambda i: sign * measure(i * step)) * step
        turn = mpmath.findroot(lambda t: mpmath.diff(measure, t), start)
        found.append(point(turn))
    return found


def _solve_points(q: Printed):
    last = plain_text([q.stem[-1]])
    if last == SLOPE:
        _, slope, _ = _slope_at(q)
        return slope
    if last == LINE:
        point, slope, _ = _slope_at(q)
        return [
            identifier
            for identifier, content in q.options
            if _line_holds(content[0]["tex"], point, slope)
        ]
    if found := re.fullmatch(
        r"What is the slope of the tangent line at the point where \\\(x = (-?\d+)\\\) and "
        r"\\\(y > 0\\\)\?",
        last,
    ):
        if plain_text([q.stem[0]]) != "Consider the curve below.":
            raise ValueError("an introduction this does not know")
        gap, _ = _difference(q.stem[1]["tex"])
        x = mpmath.mpf(found[1])
        roots = [
            y
            for y in _sign_changes(
                lambda t: gap(x=x, y=t), mpmath.mpf("0.0011"), mpmath.mpf("40.3"), 400
            )
        ]
        if len(roots) != 1:
            raise ValueError(f"{len(roots)} points with y > 0")
        return _follow(gap, x, roots[0])
    if last == CONSTANT_K:
        return _solve_constant(q)
    found = re.fullmatch(
        r"The curve has two points where the tangent line is (horizontal|vertical)\. What is the "
        r"\\\(([xy])\\\)-coordinate of the one with \\\(([xy]) > 0\\\)\?",
        last,
    )
    if found is None or plain_text([q.stem[0]]) != "Consider the curve below.":
        raise ValueError("a question this does not know")
    way, which, wanted = found.groups()
    level = way == "horizontal"
    if (which, wanted) != (("x", "y") if level else ("y", "x")):
        raise ValueError("coordinates this does not know")
    gap, _ = _difference(q.stem[1]["tex"])
    index = {"x": 0, "y": 1}
    kept = [p for p in _extreme(gap, level) if p[index[wanted]] > 0]
    if len(kept) != 1:
        raise ValueError(f"{len(kept)} points with {wanted} > 0")
    value = kept[0][index[which]]
    # The search stops near a turn, so the value is taken to 20 digits.
    return mpmath.mpf(mpmath.nstr(value, 20))


def _solve_constant(q: Printed):
    found = re.fullmatch(
        r"In the equation below, \\\(k\\\) and \\\(c\\\) are constants\. The curve passes through "
        r"\\\(\\left\((-?\d+), (-?\d+)\\right\)\\\), and the slope of its tangent line there is "
        r"\\\((-?(?:\d+|\\frac\{\d+\}\{\d+\}))\\\)\.",
        plain_text([q.stem[0]]),
    )
    if found is None:
        raise ValueError("an introduction this does not know")
    a, b = int(found[1]), int(found[2])
    slope = mathread.read_expr(found[3])()
    left, right = mathread.read_equation(q.stem[1]["tex"])
    if right.variables != ("c",):
        raise ValueError("a right side this does not know")

    def at(k):
        def gap(x, y):
            return left(k=k, x=x, y=y)

        level = gap(x=a, y=b)
        return lambda x, y: gap(x, y) - level

    def miss(k):
        gap = at(k)
        fx, fy = _partials(gap, mpmath.mpf(a), mpmath.mpf(b))
        return fx + fy * slope

    # The miss is linear in k.
    base = miss(0)
    k = -base / (miss(1) - base)
    if not mathread.close(_follow(at(k), mpmath.mpf(a), mpmath.mpf(b)), slope):
        raise ValueError("the slope does not come out")
    return mpmath.mpf(mpmath.nstr(k, 20))


TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 45, "medium": 75, "hard": 100},
        author=AUTHOR,
    )
    for key, draw, solve in (
        ("t1", _expression, _solve_expression),
        ("t2", _points_and_lines, _solve_points),
    )
]


# -- machine checks of the hand-written questions --------------------------------


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _shown(q) -> str:
    """The one displayed equation of a hand-written stem."""
    return _only([block["tex"] for block in q.stem if block["type"] == "math-display"])


def _check_s01(q) -> str:
    """Which equation comes from differentiating: each is tried at points of the curve, with the
    slope there, found numerically, for dy/dx."""
    if plain_text([q.stem[-1]]) != (
        r"Differentiating both sides with respect to \(x\) gives which equation?"
    ):
        raise ValueError("another question")
    gap, _ = _difference(_shown(q))
    points = []
    for x, y in _curve_points(gap):
        fx, fy = _partials(gap, x, y)
        points.append({"x": x, "y": y, "p": -fx / fy})
    right = []
    for identifier, content in q.options.items():
        (block,) = content
        left, other = mathread.read_equation(block["tex"].replace(r"\frac{dy}{dx}", "p"))
        if all(
            mathread.close(
                left(**{n: at[n] for n in left.variables}),
                other(**{n: at[n] for n in other.variables}),
            )
            for at in points
        ):
            right.append(identifier)
    return _only(right)


def _check_s03(q) -> mpmath.mpf:
    """f'(a) from a relation in x and f(x): y = f(x) is followed next to the point."""
    text = plain_text([q.stem[0]])
    at = re.search(r"\\\(f\((\d+)\) = (-?\d+)\\\)", text)
    asked = re.fullmatch(r"What is \\\(f'\((\d+)\)\\\)\?", plain_text([q.stem[-1]]))
    if at is None or asked is None or asked[1] != at[1]:
        raise ValueError("another question")
    gap, _ = _difference(_shown(q).replace("f(x)", "y"))
    x, y = mpmath.mpf(at[1]), mpmath.mpf(at[2])
    if not mathread.close(gap(x=x, y=y), 0):
        raise ValueError("the point is not on the curve")
    return mpmath.mpf(mpmath.nstr(_follow(gap, x, y), 20))


def _turning(gap, wanted: int) -> list[tuple]:
    """Points of the curve where one partial derivative is 0 and the other is not: ``wanted`` is
    0 for a horizontal tangent and 1 for a vertical one."""
    found = []
    for x0 in (-3, -2, -1, 1, 2, 3):
        for y0 in (-3, -2, -1, 1, 2, 3):
            try:
                x, y = mpmath.findroot(
                    [
                        lambda x, y: gap(x=x, y=y),
                        lambda x, y: _partials(gap, x, y)[wanted],
                    ],
                    (x0 + mpmath.mpf("0.13"), y0 + mpmath.mpf("0.07")),
                )
            except (ValueError, ZeroDivisionError):
                continue
            if abs(_partials(gap, x, y)[1 - wanted]) < mpmath.mpf("1e-6"):
                continue
            point = (mpmath.chop(x, 1e-12), mpmath.chop(y, 1e-12))
            if not any(max(abs(point[0] - a), abs(point[1] - b)) < 1e-9 for a, b in found):
                found.append(point)
    return found


def _check_s04(q) -> mpmath.mpf:
    if plain_text([q.stem[-1]]) != (
        r"At one point of this curve the tangent line is horizontal. What is the "
        r"\(y\)-coordinate of that point?"
    ):
        raise ValueError("another question")
    gap, _ = _difference(_shown(q))
    (_, y) = _only(_turning(gap, 0))
    return mpmath.mpf(mpmath.nstr(y, 15))


def _check_s05(q) -> str:
    """Each option names one kind of tangent and two points: both are found on the curve."""
    if plain_text([q.stem[-1]]) != "Which statement about the tangent lines of this curve is true?":
        raise ValueError("another question")
    gap, _ = _difference(_shown(q))
    found = {"horizontal": _turning(gap, 0), "vertical": _turning(gap, 1)}
    right = []
    for identifier, content in q.options.items():
        said = re.fullmatch(
            r"(Horizontal|Vertical) tangent lines at \\\(\((-?\d+), (-?\d+)\)\\\) and "
            r"\\\(\((-?\d+), (-?\d+)\)\\\), and no (horizontal|vertical) one\.",
            plain_text(content),
        )
        if said is None:
            raise ValueError("an option this does not read")
        kind, other = said[1].lower(), said[6]
        named = [(int(said[2]), int(said[3])), (int(said[4]), int(said[5]))]
        true = len(found[kind]) == 2 and all(
            any(abs(a - x) < 1e-9 and abs(b - y) < 1e-9 for x, y in found[kind]) for a, b in named
        )
        if true and kind != other and not found[other]:
            right.append(identifier)
    return _only(right)


CHECKS = {
    "s01": when_asked(
        [
            r"Here \\\(y\\\) is a differentiable function of \\\(x\\\) that satisfies the "
            r"equation below\.",
            r"[^\n]*",
            r"Differentiating both sides with respect to \\\(x\\\) gives which equation\?",
        ],
        _check_s01,
    ),
    "s03": when_asked(
        [
            r"The differentiable function \\\(f\\\) satisfies the equation below for every "
            r"\\\(x\\\) near \d+, and \\\(f\(\d+\) = -?\d+\\\)\.",
            r"[^\n]*",
            r"What is \\\(f'\(\d+\)\\\)\?",
        ],
        _check_s03,
    ),
    "s04": when_asked(
        [
            r"Consider the curve below\.",
            r"[^\n]*",
            r"At one point of this curve the tangent line is horizontal\. What is the "
            r"\\\(y\\\)\-coordinate of that point\?",
        ],
        _check_s04,
    ),
    "s05": when_asked(
        [
            r"Consider the curve below\.",
            r"[^\n]*",
            r"Which statement about the tangent lines of this curve is true\?",
        ],
        _check_s05,
    ),
}
