r"""Variants for Calculus BC, ``bc-u3-implicit``: derivatives of relations, points and tangents.

``t1`` asks which of four expressions is dy/dx: separate powers and a function of y (easy), a
product (medium), a function of xy or of x + ky (hard). ``t2`` asks about points and tangent
lines: a slope or a line at a given point (easy), a point that must be found first and a product
(medium), a constant from a given slope and the coordinates where the tangent is level or upright
(hard). ``draw`` differentiates each term by rule. A wrong option is what one slip on that route
gives.

The solvers read only the printed relation and never differentiate by rule. ``t1`` finds three
points on the printed curve by bisection and takes the slope there from numerical partial
derivatives. ``t2`` follows the curve itself: it solves for y next to the point and differentiates
those values numerically; for a level or upright tangent it looks for the highest or lowest point,
or the point furthest to a side, of the closed curve.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from math import gcd, isqrt
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Numeric,
    Option,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)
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


def _values(tex: str) -> tuple:
    """The formula at a few points, to tell two options apart before the engine does."""
    expr = mathread.read_expr(tex)
    found = []
    for x, y in (("0.7", "1.3"), ("-1.1", "0.6"), ("1.9", "-0.8"), ("0.4", "2.2")):
        given = {"x": mpmath.mpf(x), "y": mpmath.mpf(y)}
        try:
            found.append(mpmath.nstr(expr(**{n: given[n] for n in expr.variables}), 12))
        except mathread.ReadError:
            found.append(None)
    return tuple(found)


# The four options are two expressions, each with and without one further slip (a 2 by 2), so
# that no option is nearer to the others than the rest are. The first slip is shorter, longer or
# as long as the key in turn, so that length does not tell either.

# The further slip: what it does to (right, moved, bottom), and what it says.
FORKS = {
    "moved": (
        r"The terms that moved across the equals sign kept their signs.",
        "solving-slip",
    ),
    "turned": (
        "The terms that were on the right already did not move, so they keep their signs.",
        "solving-slip",
    ),
    "upside": (
        r"This is upside down: divide by the whole coefficient of \(\frac{dy}{dx}\).",
        "solving-slip",
    ),
    "copied": (
        r"The number on the right that comes from a term in \(x\) was left with its \(x\).",
        "solving-slip",
    ),
}


def _forked(name: str, parts: tuple) -> str:
    right, moved, bottom = parts
    if name == "upside":
        return _ratio(bottom, right + moved)
    if name == "moved":
        if not moved:
            raise Reject("nothing moved")
        return _ratio(right + _flip(moved), bottom)
    if name == "turned":
        if not moved:
            raise Reject("nothing moved")
        return _ratio(_flip(right) + moved, bottom)
    # Only the first such term: a constant kept by the other slip stays a constant.
    found = next((n for n, t in enumerate(right) if t.i == 0), None)
    if found is None:
        raise Reject("nothing to copy")
    t = right[found]
    if any((u.i, u.j, u.f) == (1, t.j, t.f) for u in right + moved):
        raise Reject("the slip would be hidden in a sum of like terms")
    copied = [*right[:found], Term(t.c, 1, t.j, t.f), *right[found + 1 :]]
    return _ratio(copied + moved, bottom)


def _choice(
    rng: Random,
    key_parts: tuple,
    slips: list[tuple],
    equation: str,
    line: str,
    why: str,
    forks: tuple = ("moved", "upside"),
) -> Draft:
    """``key_parts`` is ``(right, moved, bottom)``: the terms of the top that stood on the right,
    those moved over from the left, and the terms of the bottom. ``slips`` are ``(parts, feedback,
    trap)``; ``line`` is the differentiated equation."""
    right, moved, bottom = key_parts
    key = _ratio(right + moved, bottom)
    groups: dict[int, list] = {}
    for parts, feedback, trap in slips:
        for name in forks:
            try:
                rows = [_ratio(parts[0] + parts[1], parts[2]), _forked(name, key_parts)]
                rows.append(_forked(name, parts))
            except Reject:
                continue
            values = [_values(tex) for tex in (key, *rows)]
            if len(set(values)) != 4:
                continue
            sizes = distract.lengths([[math(key)], [math(rows[0])]])
            change = (sizes[1] > sizes[0]) - (sizes[1] < sizes[0])
            groups.setdefault(change, []).append((rows, name, feedback, trap))
    if not groups:
        raise Reject("no second slip")
    # Shorter slips are the common ones, so they are not given more than their share.
    weights = {-1: 1.0 if 1 in groups else 0.5, 0: 2.0, 1: 1.0}
    change = rng.choices(sorted(groups), [weights[c] for c in sorted(groups)])[0]
    rows, name, feedback, trap = rng.choice(groups[change])
    said, fork_trap = FORKS[name]
    wrong = [
        (rows[1], said, fork_trap),
        (rows[0], feedback, trap),
        (rows[2], f"{feedback} {said}", trap or fork_trap),
    ]
    for tex, *_ in [(key,), *wrong]:
        tidy(tex)
    return Draft(
        stem=[paragraph(INTRO), math(equation, display=True), paragraph(ASKS)],
        answer=distract.choices(key, wrong, why=why, show=math),
        explanation=[
            paragraph(
                r"Differentiate both sides with respect to \(x\). Every \(y\) brings a factor "
                r"\(\frac{dy}{dx}\), written \(y'\) here."
            ),
            math(line, display=True),
            paragraph(r"Gather the terms with \(y'\) on one side and divide."),
            math(rf"\frac{{dy}}{{dx}} = {key}", display=True),
        ],
        identity=equation,
    )


# Feedback shared by the expression forms.
ONE_TERM = (
    "Only one of the two terms of the product rule is here. A product of two changing factors "
    "gives two terms."
)
PRODUCT_OF = "This multiplies the two derivatives. A product needs the product rule."
MINUS = "The two terms of the product rule are added, not subtracted."
CONSTANT = "The derivative of a constant is 0, so the constant cannot stay."
TRIG_SIGN = {
    "sin": "The derivative of sine is cosine, with no minus sign.",
    "cos": "The derivative of cosine is minus sine. The minus sign is missing here.",
}
# The slips of a product each break the match between the two halves of the product rule, above and
# below the bar. This fork keeps it, so that match alone does not give the key.
PRODUCT_FORKS = ("turned", "turned", "moved", "upside")


def _flip(terms: list[Term]) -> list[Term]:
    return [Term(-t.c, t.i, t.j, t.f) for t in terms]


# -- t1: which is dy/dx --------------------------------------------------------


def _e_powers(rng: Random) -> Draft:
    """a x^m + b y^n = c x + d."""
    a, b = rng.randint(1, 5), rng.randint(1, 4)
    m, n = rng.randint(2, 4), rng.randint(2, 5)
    c = nonzero(rng, -7, 7)
    x0, y0 = rng.choice((-1, 1, 2)), rng.choice((-2, -1, 1, 2))
    d = a * x0**m + b * y0**n - c * x0
    if d == 0 or abs(d) > 20:
        raise Reject("constant")
    left = _side([Term(a, m), Term(b, 0, n)])
    right = _side([Term(c, 1), Term(d)])
    equation = f"{left} = {right}"
    kept, moved, bottom = [Term(c)], [Term(-a * m, m - 1)], [Term(b * n, 0, n - 1)]
    slips = [
        (([Term(c), Term(d)], moved, bottom), CONSTANT, "solving-slip"),
        (
            (kept, moved, [Term(b * n, 0, n)]),
            r"The power of \(y\) was not lowered by 1.",
            "chain-factor",
        ),
        (
            (kept, moved, [Term(b, 0, n - 1)]),
            rf"The exponent {n} did not come down in front of the power of \(y\).",
            "chain-factor",
        ),
        (
            (kept, [Term(-a * m, m)], bottom),
            r"The power of \(x\) was not lowered by 1.",
            None,
        ),
        (
            (kept, [Term(-a, m - 1)], bottom),
            rf"The exponent {m} did not come down in front of the power of \(x\).",
            None,
        ),
    ]
    y_term = mathwrite.term(b * n, mathwrite.power("y", n - 1))
    line = f"{_side([Term(a * m, m - 1)])} + {y_term}y' = {c}"
    return _choice(
        rng,
        (kept, moved, bottom),
        slips,
        equation,
        line,
        "Each side was differentiated, the constant gave 0, and the factor of the derivative "
        "divides.",
    )


OUTER = {
    # printed G(y), y0, G(y0), G'(y), sign of G'
    "exp": ("e^{y}", 0, 1, "e^{y}", 1),
    "sin": (r"\sin\left(y\right)", 0, 0, r"\cos\left(y\right)", 1),
    "cos": (r"\cos\left(y\right)", 0, 1, r"\sin\left(y\right)", -1),
}


def _e_function(rng: Random) -> Draft:
    """G(y) + b y = a x^m + c x + d, with G = e^y, sin y, cos y or ln y."""
    name = rng.choice(("exp", "sin", "cos", "ln"))
    b = rng.randint(2, 6)
    a, m, c = rng.randint(1, 3), rng.randint(2, 4), nonzero(rng, -6, 6)
    x0 = rng.choice((-1, 1, 2))
    y0, g0 = (1, 0) if name == "ln" else OUTER[name][1:3]
    d = g0 + b * y0 - a * x0**m - c * x0
    if abs(d) > 20 or d == 0:
        raise Reject("constant")
    g = r"\ln\left(y\right)" if name == "ln" else OUTER[name][0]
    right = _side([Term(a, m), Term(c, 1), Term(d)])
    equation = f"{g} + {mathwrite.term(b, 'y')} = {right}"
    top = [Term(a * m, m - 1), Term(c)]
    lost = rf"The term \({b}y\) has derivative \({b}\frac{{dy}}{{dx}}\). Here it was lost."
    unmarked = rf"The derivative of \({b}y\) is \({b}\frac{{dy}}{{dx}}\), not \({b}\)."
    if name == "ln":
        # p'(x) / (1/y + b) = y p'(x) / (1 + b y)
        def times_y(terms: list[Term]) -> list[Term]:
            return [Term(t.c, t.i, t.j + 1, t.f) for t in terms]

        bottom = [Term(b, 0, 1), Term(1)]
        key_parts = (times_y(top), [], bottom)
        slips = [
            ((times_y(top), [], [Term(1)]), lost, "chain-factor"),
            ((times_y([*top, Term(-b)]), [], [Term(1)]), unmarked, "chain-factor"),
            (
                (top, [], [Term(1, 0, 1), Term(b)]),
                r"The derivative of \(\ln y\) is \(\frac{1}{y}\), not \(y\).",
                None,
            ),
            ((times_y([*top, Term(d)]), [], bottom), CONSTANT, "solving-slip"),
            (
                (top, [], bottom),
                r"Clearing the fraction \(\frac{1}{y}\) multiplies the top by \(y\) too.",
                "solving-slip",
            ),
        ]
        line = rf"\left(\frac{{1}}{{y}} + {b}\right)y' = {_side(top)}"
    else:
        derivative, sign = OUTER[name][3:]
        bottom = [Term(sign, f=derivative), Term(b)]
        key_parts = (top, [], bottom)
        slips = [
            (([*top, Term(-b)], [], [Term(sign, f=derivative)]), unmarked, "chain-factor"),
            ((top, [], [Term(sign, f=derivative)]), lost, "chain-factor"),
            (([*top, Term(d)], [], bottom), CONSTANT, "solving-slip"),
        ]
        if name == "exp":
            slips.append(
                (
                    (top, [], [Term(1, 0, 1, "e^{y - 1}"), Term(b)]),
                    r"\(e^{y}\) is not a power of \(y\): its derivative is \(e^{y}\).",
                    None,
                )
            )
        else:
            slips.append(
                (
                    (top, [], [Term(1, f=g), Term(b)]),
                    rf"The derivative of \({g}\) is not \({g}\) itself.",
                    None,
                )
            )
        if name == "cos":
            slips.append(((top, [], [Term(1, f=derivative), Term(b)]), TRIG_SIGN[name], None))
        line = rf"\left({_side(bottom)}\right)y' = {_side(top)}"
    return _choice(
        rng,
        key_parts,
        slips,
        equation,
        line,
        r"The function of \(y\) and the term in \(y\) each give a factor of \(\frac{dy}{dx}\).",
        forks=("upside", "copied"),
    )


def _m_product(rng: Random) -> Draft:
    """a x^m y^n + b y^k = c x^j + d."""
    a, b, c = nonzero(rng, -4, 4), nonzero(rng, -4, 4), nonzero(rng, -6, 6)
    m, n, k, j = rng.randint(1, 3), rng.randint(1, 3), rng.randint(2, 3), rng.randint(1, 3)
    x0, y0 = rng.choice((-1, 1, 2)), rng.choice((-1, 1, 2))
    d = a * x0**m * y0**n + b * y0**k - c * x0**j
    if d == 0 or abs(d) > 20:
        raise Reject("constant")
    # Such a curve holds a whole line y = r or x = r, and on the rest of it a wrong option can
    # agree with the key: 4y^2 - 4xy = 4x + 4 is (y + 1)(y - x - 1) = 0.
    if m == j and Fraction(c, a) ** k == Fraction(d, b) ** n:
        raise Reject("the curve holds a horizontal line")
    if n == k and Fraction(-b, a) ** j == Fraction(-d, c) ** m:
        raise Reject("the curve holds a vertical line")
    equation = f"{_side([Term(a, m, n), Term(b, 0, k)])} = {_side([Term(c, j), Term(d)])}"
    kept, moved = [Term(c * j, j - 1)], [Term(-a * m, m - 1, n)]
    other = Term(b * k, 0, k - 1)
    bottom = [Term(a * n, m, n - 1), other]
    slips = [
        ((kept, [], [Term(a * m * n, m - 1, n - 1), other]), PRODUCT_OF, "product-rule"),
        ((kept, [], bottom), ONE_TERM, "product-rule"),
        ((kept, moved, [other]), ONE_TERM, "product-rule"),
        (
            (kept, moved + [Term(-a * n, m, n - 1)], [other]),
            r"In the product, the derivative of the power of \(y\) still needs "
            r"\(\frac{dy}{dx}\) after it.",
            "chain-factor",
        ),
        ((kept + [Term(d)], moved, bottom), CONSTANT, "solving-slip"),
        ((kept, moved, [Term(-a * n, m, n - 1), other]), MINUS, "product-rule"),
    ]
    line = (
        f"{_side([Term(a * m, m - 1, n)])} + "
        rf"\left({_side(bottom)}\right)y' = {_side(kept)}"
    )
    return _choice(
        rng,
        (kept, moved, bottom),
        slips,
        equation,
        line,
        r"The product gives two terms, and only the one that differentiates a power of \(y\) has "
        "the derivative in it.",
        forks=PRODUCT_FORKS,
    )


def _m_function(rng: Random) -> Draft:
    """a x^m G(y) + b y = c x^j + d."""
    name = rng.choice(("sin", "cos", "exp"))
    g, _, g0, derivative, sign = OUTER[name]
    a, b, c = nonzero(rng, -4, 4), nonzero(rng, -5, 5), nonzero(rng, -6, 6)
    m, j = rng.randint(1, 3), rng.randint(1, 3)
    x0 = rng.choice((-1, 1, 2))
    d = a * x0**m * g0 - c * x0**j
    if abs(d) > 20 or abs(b) == 1:
        raise Reject("constant")
    if m == j and a * g0 == c:
        raise Reject("the curve holds the line y = 0")
    head = mathwrite.term(a, mathwrite.power("x", m) + g)
    joint = "+" if b > 0 else "-"
    equation = f"{head} {joint} {mathwrite.term(abs(b), 'y')} = {_side([Term(c, j), Term(d)])}"
    kept, moved = [Term(c * j, j - 1)], [Term(-a * m, m - 1, 0, g)]
    inner = Term(a * sign, m, 0, derivative)
    bottom = [inner, Term(b)]
    slips = [
        (
            (kept, [], [Term(a * m * sign, m - 1, 0, derivative), Term(b)]),
            PRODUCT_OF,
            "product-rule",
        ),
        ((kept, [], bottom), ONE_TERM, "product-rule"),
        ((kept, moved, [Term(b)]), ONE_TERM, "product-rule"),
        (
            (kept, moved + _flip([inner]), [Term(b)]),
            r"The derivative of the function of \(y\) still needs \(\frac{dy}{dx}\) after it.",
            "chain-factor",
        ),
        ((kept, moved, _flip([inner]) + [Term(b)]), MINUS, "product-rule"),
    ]
    if d:
        slips.append(((kept + [Term(d)], moved, bottom), CONSTANT, "solving-slip"))
    line = (
        f"{_side([Term(a * m, m - 1, 0, g)])} + "
        rf"\left({_side(bottom)}\right)y' = {_side(kept)}"
    )
    return _choice(
        rng,
        (kept, moved, bottom),
        slips,
        equation,
        line,
        r"The product rule gives two terms, and the derivative of the function of \(y\) brings "
        r"\(\frac{dy}{dx}\).",
        forks=PRODUCT_FORKS,
    )


def _composite(rng: Random, inside: str) -> tuple:
    """(printed H(u), H(0), printed H'(u) as a factor, its coefficient, the derivative's name)."""
    name = rng.choice(("sin", "cos", "exp", "cube"))
    if name == "exp":
        return f"e^{{{inside}}}", 1, f"e^{{{inside}}}", 1, name
    if name == "cube":
        n = rng.choice((3, 4))
        base = bracket(inside)
        return f"{base}^{{{n}}}", 0, mathwrite.power(base, n - 1), n, name
    g0, other, sign = (0, "cos", 1) if name == "sin" else (1, "sin", -1)
    return rf"\{name}{bracket(inside)}", g0, rf"\{other}{bracket(inside)}", sign, name


def _h_product(rng: Random) -> Draft:
    """a H(xy) + b y = c x^j + d."""
    whole, h0, derivative, sign, name = _composite(rng, "xy")
    if name == "cube":
        # (xy)^n is only a product of powers, so the inside needs a constant.
        shift = rng.randint(1, 4)
        n = rng.choice((3, 4))
        inside = bracket(f"xy + {shift}")
        whole, h0 = f"{inside}^{{{n}}}", shift**n
        derivative, sign = mathwrite.power(inside, n - 1), n
    a, b, c = rng.randint(1, 3), nonzero(rng, -5, 5), nonzero(rng, -6, 6)
    j = rng.randint(1, 3)
    y0 = rng.choice((-2, -1, 1, 2))
    d = a * h0 + b * y0
    if abs(b) == 1 or d == 0 or abs(d) > 30:
        raise Reject("constant")
    head = mathwrite.term(a, whole)
    right = _side([Term(c, j), Term(d)])
    equation = f"{head} {'+' if b > 0 else '-'} {mathwrite.term(abs(b), 'y')} = {right}"
    kept, moved = [Term(c * j, j - 1)], [Term(-a * sign, 0, 1, derivative)]
    times_x = Term(a * sign, 1, 0, derivative)
    bottom = [times_x, Term(b)]
    alone = Term(a * sign, 0, 0, derivative)
    inner = r"Inside is the product \(xy\). Its derivative is \(y + x\frac{dy}{dx}\)."
    slips = [
        (
            (kept, [], [alone, Term(b)]),
            inner + r" Here it was taken as \(\frac{dy}{dx}\) alone.",
            "product-rule",
        ),
        ((kept, [], bottom), inner + r" The term \(y\) was lost.", "product-rule"),
        ((kept, moved, [Term(b)]), inner + r" The term with \(x\) was lost.", "product-rule"),
        (
            (kept, _flip([alone]), [Term(b)]),
            "The outer derivative was not multiplied by the derivative of the inside.",
            "chain-factor",
        ),
        ((kept + [Term(d)], moved, bottom), CONSTANT, "solving-slip"),
        ((kept, moved, _flip([times_x]) + [Term(b)]), MINUS, "product-rule"),
    ]
    if name in ("sin", "cos"):
        slips.append(((kept, _flip(moved), _flip([times_x]) + [Term(b)]), TRIG_SIGN[name], None))
    line = (
        f"{mathwrite.term(a * sign, derivative)}{bracket('y + xy' + chr(39))}"
        f" {'+' if b > 0 else '-'} {mathwrite.term(abs(b), chr(121) + chr(39))} = {_side(kept)}"
    )
    return _choice(
        rng,
        (kept, moved, bottom),
        slips,
        equation,
        line,
        r"The inside is a product, so its derivative is \(y + x\frac{dy}{dx}\).",
        forks=PRODUCT_FORKS,
    )


def _h_sum(rng: Random) -> Draft:
    """a H(x + ky) + b y = c x^j + d."""
    k = rng.choice((2, 3, 4, 5))
    inside = f"x + {k}y"
    whole, h0, derivative, sign, name = _composite(rng, inside)
    a, b, c = rng.randint(1, 3), nonzero(rng, -5, 5), nonzero(rng, -6, 6)
    j = rng.randint(1, 3)
    y0 = rng.choice((-1, 1))
    d = a * h0 + b * y0 - c * (-k * y0) ** j
    if abs(b) == 1 or d == 0 or abs(d) > 20:
        raise Reject("constant")
    if j == 1 and c * k == -b:
        raise Reject("x + ky is then constant: the curve is a straight line")
    head = mathwrite.term(a, whole)
    right = _side([Term(c, j), Term(d)])
    equation = f"{head} {'+' if b > 0 else '-'} {mathwrite.term(abs(b), 'y')} = {right}"
    kept, moved = [Term(c * j, j - 1)], [Term(-a * sign, 0, 0, derivative)]
    scaled = Term(a * k * sign, 0, 0, derivative)
    bottom = [scaled, Term(b)]
    inner = rf"The derivative of \(x + {k}y\) is \(1 + {k}\frac{{dy}}{{dx}}\)."
    slips = [
        ((kept, [], bottom), inner + r" The 1 from \(x\) was lost.", "chain-factor"),
        (
            (kept, moved, [Term(a * sign, 0, 0, derivative), Term(b)]),
            inner + f" The factor {k} was lost.",
            "chain-factor",
        ),
        (
            (kept, moved, [Term(b)]),
            "The outer derivative was not multiplied by the derivative of the inside.",
            "chain-factor",
        ),
        ((kept + [Term(d)], moved, bottom), CONSTANT, "solving-slip"),
        (
            (kept, moved, _flip([scaled]) + [Term(b)]),
            r"The term with \(\frac{dy}{dx}\) from the function did not move, so it keeps "
            "its sign.",
            "solving-slip",
        ),
    ]
    if name in ("sin", "cos"):
        slips.append(((kept, _flip(moved), _flip([scaled]) + [Term(b)]), TRIG_SIGN[name], None))
    line = (
        f"{mathwrite.term(a * sign, derivative)}{bracket(f'1 + {k}y' + chr(39))}"
        f" {'+' if b > 0 else '-'} {mathwrite.term(abs(b), chr(121) + chr(39))} = {_side(kept)}"
    )
    return _choice(
        rng,
        (kept, moved, bottom),
        slips,
        equation,
        line,
        rf"The inside has derivative \(1 + {k}\frac{{dy}}{{dx}}\), which multiplies the outer "
        "derivative.",
        forks=PRODUCT_FORKS,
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


def _lines(
    rng: Random,
    relation: str,
    point: tuple,
    slope: Fraction,
    wrong_slopes: list[tuple],
    lines: list[str],
    identity: str,
) -> Draft:
    """Four lines: the slope right or wrong, the point as given or exchanged."""
    seen = {slope}
    others = []
    for value, feedback, trap in wrong_slopes:
        if value not in seen and value != 0:
            seen.add(value)
            others.append((value, feedback, trap))
    if not others:
        raise Reject("no wrong slope")
    other, feedback, trap = rng.choice(others)
    swapped = (point[1], point[0])
    exchanged = "The coordinates of the point were exchanged in the line."
    options = [
        (
            _line_tex(point, slope),
            "The line passes through the point with the curve's slope there.",
            True,
            None,
        ),
        (_line_tex(point, other), feedback, False, trap),
        (_line_tex(swapped, slope), exchanged, False, "point-slip"),
        (_line_tex(swapped, other), f"{exchanged} {feedback}", False, "point-slip"),
    ]
    for tex, *_ in options:
        tidy(tex)
    drawn_lines = [
        (rise, start[1] - rise * start[0])
        for start, rise in ((point, slope), (point, other), (swapped, slope), (swapped, other))
    ]
    if len(set(drawn_lines)) != 4:
        raise Reject("two options are one line")
    return Draft(
        stem=[paragraph(_on(point)), math(relation, display=True), paragraph(LINE)],
        answer=_statements(options),
        explanation=work(
            "Differentiate, put in the point for the slope, then use the point-slope form.",
            *lines,
            rf"y' = {mathwrite.number(slope)}",
            _line_tex(point, slope),
        ),
        identity=identity,
    )


def _statements(options: list[tuple]) -> Choices:
    return Choices(tuple(Option(math(t), fb, key, trap) for t, fb, key, trap in options))


def _e_line(rng: Random) -> Draft:
    relation, point, slope, (a, b, n, d, _) = _bowl(rng)
    wrong = [
        (-slope, "The sign of the slope is wrong.", "solving-slip"),
        (-1 / slope, "This slope belongs to the normal line, not the tangent line.", None),
        (1 / slope, "The slope is upside down.", "solving-slip"),
    ]
    line = (
        _join(
            _side([Term(2 * a, 1), Term(d)]),
            f"{mathwrite.term(b * n, mathwrite.power('y', n - 1))}y'",
        )
        + " = 0"
    )
    at_point = _at_point(2 * a * point[0] + d, b * n * point[1] ** (n - 1))
    return _lines(rng, relation, point, slope, wrong, [line, at_point], f"line {relation} {point}")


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
    """a x^m y + y^2 = c through a given point."""
    a, m = nonzero(rng, -3, 3), rng.randint(1, 3)
    x0, y0 = nonzero(rng, -3, 3), nonzero(rng, -3, 3)
    c = a * x0**m * y0 + y0**2
    top, bottom = a * m * x0 ** (m - 1) * y0, a * x0**m + 2 * y0
    if c == 0 or bottom == 0 or x0 == y0 or abs(c) > 99 or Fraction(top, bottom).denominator > 12:
        raise Reject("flat")
    relation = _relation([Term(a, m, 1), Term(1, 0, 2)], c)
    slope = Fraction(-top, bottom)
    wrong = [
        (
            Fraction(-top, 2 * y0),
            r"The term with \(x\) and \(y\) is a product: its derivative has two terms.",
            "product-rule",
        ),
        (
            Fraction(-(top + a * x0**m), 2 * y0),
            r"The derivative of \(y\) inside the product still needs \(\frac{dy}{dx}\).",
            "chain-factor",
        ),
        (-slope, "The sign of the slope is wrong.", "solving-slip"),
        (-1 / slope, "This slope belongs to the normal line, not the tangent line.", None),
    ]
    line = (
        _join(
            mathwrite.term(a * m, mathwrite.power("x", m - 1) + "y" if m > 1 else "y"),
            f"{mathwrite.term(a, mathwrite.power('x', m))}y'",
            "2yy'",
        )
        + " = 0"
    )
    return _lines(
        rng,
        relation,
        (x0, y0),
        slope,
        wrong,
        [line, _at_point(top, bottom)],
        f"line {relation} {(x0, y0)}",
    )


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
            yield mpmath.findroot(function, (previous[0], t), solver="anderson")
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
        slopes = []
        for x, y in points:
            y = mpmath.findroot(lambda t: gap(x=x, y=t), y)
            fx, fy = _partials(gap, x, y)
            slopes.append(-fx / fy)
    right = []
    for identifier, content in q.options:
        (block,) = content
        if _agrees(mathread.read_expr(block["tex"]), points, slopes):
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


CHECKS = {"s01": _check_s01, "s03": _check_s03, "s04": _check_s04, "s05": _check_s05}
