r"""Equivalent expressions.

``t1`` rewrites polynomials and powers: a sum or difference, a product and a factored trinomial
(easy); a constant in an identity, a factor and laws of exponents (medium); and the values of a
constant that factoring allows, or a difference of squares hidden in a bracket (hard). ``t2``
works with quotients and formulas: a quotient of monomials and a common factor (easy); a sum or
difference of two fractions and a formula solved for one letter (medium); and a remainder, or two
constants of a split fraction (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_extreme_constant``: the positive pairs of factors are found at once and are not all of them;
  the pairs with negative numbers and their sums have to be joined.
* ``_hidden_squares``: expanding first is the reflex and leads to another factoring; the two
  squares have to be seen as they stand.
* ``_remainder``: the remainder is not the constant term, and comes from undoing the division.
* ``_split``: two unknowns hide in one numerator; combining and comparing coefficients are joined.

``draw`` builds the answer first. The solvers judge each printed expression against the printed
question at several values of the letters.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random
from types import SimpleNamespace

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
)
from apcy.trainer.templates.sat_math import _common as c

SKILL = "sat-m-am-04"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

EQUIVALENT = "Which expression is equivalent to the expression above?"


def _quadratic(a: int, b: int, constant: int) -> str:
    return mathwrite.polynomial({2: a, 1: b, 0: constant})


def _bracket(b: int, a: int = 1) -> str:
    return rf"\left({mathwrite.linear(a, b)}\right)"


def _rewrite(expression: str, options: tuple, explanation: list, identity: str) -> Draft:
    return Draft(
        stem=[math(expression, display=True), paragraph(EQUIVALENT)],
        answer=Choices(options),
        explanation=explanation,
        identity=identity,
    )


def _option(tex: str, feedback: str, correct=False, trap=None) -> Option:
    return Option(c.shown(tex), feedback, correct, trap)


# -- t1, easy ----------------------------------------------------------------------


def _combine_polynomials(rng: Random) -> Draft:
    """A sum or a difference: the stem decides what happens to the last two terms."""
    a, d = rng.sample(range(2, 10), 2)
    b, constant = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    e, f = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    way = rng.choice((1, -1))
    top = a + way * d
    if not top or abs(b) == abs(e) or abs(constant) == abs(f):
        raise Reject("terms that do not vanish")
    linear = (b + way * e, b - way * e)
    last = (constant + way * f, constant - way * f)
    if not all(linear) or not all(last):
        raise Reject("four full options")
    sign = "+" if way == 1 else "-"
    notes = (
        "The sign before the second bracket applies to its middle term too.",
        "The sign before the second bracket applies to its last term too.",
    )

    def option(i: int, j: int) -> Option:
        wrong = [note for note, flag in zip(notes, (i, j)) if flag]
        return _option(
            _quadratic(top, linear[i], last[j]),
            " ".join(wrong) or "Like terms are combined, each with its sign.",
            not wrong,
            "sign" if wrong else None,
        )

    return _rewrite(
        rf"\left({_quadratic(a, b, constant)}\right) {sign} \left({_quadratic(d, e, f)}\right)",
        (option(0, 0), option(0, 1), option(1, 0), option(1, 1)),
        [paragraph("Combine the terms of one degree, carrying the sign into the second bracket.")],
        f"combine {a} {b} {constant} {d} {e} {f} {way}",
    )


def _product(rng: Random) -> Draft:
    p, q = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    if abs(p) == abs(q) or abs(p) == 1 or abs(q) == 1:
        raise Reject("four different expressions")
    middles = (p + q, p - q)
    lasts = (p * q, -p * q)
    notes = (
        "Each number keeps its sign in the product that gives the x term.",
        "The constant is the product of the two numbers, signs included.",
    )

    def option(i: int, j: int) -> Option:
        wrong = [note for note, flag in zip(notes, (i, j)) if flag]
        return _option(
            _quadratic(1, middles[i], lasts[j]),
            " ".join(wrong) or "Every term is multiplied by every term.",
            not wrong,
            ("distribute" if i else "sign") if wrong else None,
        )

    return _rewrite(
        f"{_bracket(p)}{_bracket(q)}",
        (option(0, 0), option(0, 1), option(1, 0), option(1, 1)),
        [
            math(
                rf"x^{{2}} + {c.paren(q)}x + {c.paren(p)}x + {c.paren(p * q)}",
                display=True,
            )
        ],
        f"product {p} {q}",
    )


def _factor_trinomial(rng: Random) -> Draft:
    r, s = c.nonzero(rng, -12, 12), c.nonzero(rng, -12, 12)
    if abs(r) == abs(s):
        raise Reject("two different sizes")
    one = "Multiply it out: the middle term does not match."
    both = "Multiply it out: the signs of both numbers are turned."

    def option(x: int, y: int, feedback: str, correct=False, trap=None) -> Option:
        return _option(f"{_bracket(x)}{_bracket(y)}", feedback, correct, trap)

    return _rewrite(
        _quadratic(1, r + s, r * s),
        (
            option(
                r, s, "The numbers add to the middle coefficient and multiply to the last.", True
            ),
            option(-r, -s, both, trap="sign"),
            option(r, -s, one, trap="sign"),
            option(-r, s, one, trap="sign"),
        ),
        [paragraph(f"The two numbers add to {r + s} and multiply to {r * s}: {r} and {s}.")],
        f"trinomial {r} {s}",
    )


# -- t1, medium --------------------------------------------------------------------


def _identity(rng: Random) -> Draft:
    a, b = rng.randint(2, 6), c.nonzero(rng, -9, 9)
    d, e = rng.randint(2, 5), c.nonzero(rng, -9, 9)
    key = a * e + b * d
    if abs(key) < 2 or abs(b) == abs(e) or a == d:
        raise Reject("plain numbers")
    slips = [
        (a * e, f"The product of {b} and {d}x also gives a term in x.", "distribute"),
        (b * d, f"The product of {a}x and {e} also gives a term in x.", "distribute"),
        (a * e - b * d, "Keep the sign of each product.", "sign"),
    ]
    right = f"{mathwrite.term(a * d, 'x^{2}')} + kx {'+' if b * e > 0 else '-'} {abs(b * e)}"
    return Draft(
        stem=[
            math(f"{_bracket(b, a)}{_bracket(e, d)} = {right}", display=True),
            paragraph(
                r"The equation above is true for all values of \(x\), where \(k\) is a constant."
            ),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("The term in x comes from two products:"),
            math(rf"({a})({e})x + ({b})({d})x = {key}x", display=True),
        ],
        identity=f"identity {a} {b} {d} {e}",
    )


FACTOR = "Which of these is a factor of the expression above?"


def _which_factor(rng: Random) -> Draft:
    a, p = rng.choice((2, 3, 5)), c.nonzero(rng, -9, 9)
    q = c.nonzero(rng, -9, 9)
    if p % a == 0 or abs(p) == abs(q):
        raise Reject("a factor that keeps its leading number")
    first = rng.random() < 0.5  # which of the two factors is among the options as the right one
    short, long = f"x {'+' if q > 0 else '-'} {abs(q)}", mathwrite.linear(a, p)
    short_turned = f"x {'-' if q > 0 else '+'} {abs(q)}"
    long_turned = mathwrite.linear(a, -p)
    other_short = f"x {'+' if p > 0 else '-'} {abs(p)}"
    other_long = mathwrite.linear(a, q)
    if first:
        options = (
            _option(short, "It divides the expression exactly.", True),
            _option(
                short_turned, "The sign is turned: put its zero into the expression.", False, "sign"
            ),
            _option(
                other_long, "The leading number goes with the other constant.", False, "distribute"
            ),
            _option(
                mathwrite.linear(a, -q),
                "Its zero does not make the expression zero.",
                False,
                "sign",
            ),
        )
    else:
        options = (
            _option(long, "It divides the expression exactly.", True),
            _option(
                long_turned, "The sign is turned: put its zero into the expression.", False, "sign"
            ),
            _option(
                other_short, "This constant belongs with the leading number.", False, "distribute"
            ),
            _option(
                f"x {'-' if p > 0 else '+'} {abs(p)}",
                "Its zero does not make the expression zero.",
                False,
                "sign",
            ),
        )
    return Draft(
        stem=[
            math(_quadratic(a, a * q + p, p * q), display=True),
            paragraph(FACTOR),
        ],
        answer=Choices(options),
        explanation=[math(f"{_bracket(p, a)}{_bracket(q)}", display=True)],
        identity=f"factor {a} {p} {q} {first}",
    )


POWER = (
    r"The expression above is equivalent to \(x^{k}\) for all \(x > 0\). "
    r"What is the value of \(k\)?"
)


def _exponent_rules(rng: Random) -> Draft:
    a, b = rng.randint(2, 5), rng.randint(2, 4)
    extra, under = rng.randint(2, 9), rng.randint(2, 9)
    key = a * b + extra - under
    if not key or key < 0 or under == extra:
        raise Reject("a positive exponent")
    slips = [
        (a + b + extra - under, "A power of a power multiplies the exponents.", "power"),
        (a * b * extra - under, "Powers of the same base multiply by adding exponents.", "power"),
        (a * b + extra + under, "Dividing subtracts the exponent.", "sign"),
    ]
    return Draft(
        stem=[
            math(
                rf"\frac{{\left(x^{{{a}}}\right)^{{{b}}} \cdot x^{{{extra}}}}}{{x^{{{under}}}}}",
                True,
            ),
            paragraph(POWER),
        ],
        answer=c.typed(key, slips),
        explanation=[math(rf"k = {a} \cdot {b} + {extra} - {under} = {key}", display=True)],
        identity=f"exponent {a} {b} {extra} {under}",
    )


def _roots_to_powers(rng: Random) -> Draft:
    n, m = rng.choice((2, 3, 4)), rng.randint(2, 7)
    other = rng.choice([k for k in (2, 3, 4, 5) if k != n])
    p = rng.randint(1, 5)
    first, second = Fraction(m, n), Fraction(p, other)
    key = first + second
    if first.denominator == 1 or second.denominator == 1 or key.denominator == 1 or key >= 10:
        raise Reject("fractional exponents")
    slips = [
        (first * second, "Multiplying the powers adds their exponents.", "power"),
        (Fraction(n, m) + Fraction(other, p), "The root's index is the denominator.", "power"),
        (Fraction(m + p, n + other), "Add fractions over a common denominator.", "distribute"),
    ]

    def root(index: int, exponent: int) -> str:
        inside = mathwrite.power("x", exponent)
        return rf"\sqrt{{{inside}}}" if index == 2 else rf"\sqrt[{index}]{{{inside}}}"

    return Draft(
        stem=[math(rf"{root(n, m)} \cdot {root(other, p)}", display=True), paragraph(POWER)],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("A root is a fraction in the exponent, and the exponents add:"),
            math(
                rf"k = \frac{{{m}}}{{{n}}} + \frac{{{p}}}{{{other}}} = {mathwrite.number(key)}",
                display=True,
            ),
        ],
        identity=f"roots {n} {m} {other} {p}",
    )


# -- t1, hard ----------------------------------------------------------------------


LEAST = r"What is the least possible value of \(k\)?"
COUNTED = r"How many different values can \(k\) have?"


def _extreme_constant(rng: Random) -> Draft:
    """ab = n and k = a + b over all integers: the pairs with negative numbers count too."""
    size = rng.choice((12, 18, 20, 24, 28, 30, 32, 36, 40, 42, 45, 48, 50, 54, 56, 60, 63, 64, 72))
    n = size * rng.choice((1, -1))
    line = rng.choice((LEAST, COUNTED))
    values = sorted({d + n // d for d in range(-size, size + 1) if d and size % d == 0})
    positive = sorted({d + n // d for d in range(1, size + 1) if size % d == 0})
    if line == LEAST:
        key = values[0]
        slips = [
            (-key, "Turn both signs of that pair: the sum can be negative.", "sign"),
            (values[1], "Another pair of factors gives a smaller sum.", "asked"),
            (n, "The constants multiply to this number; k is their sum.", "asked"),
        ]
        if n > 0:
            slips.insert(1, (positive[0], "a and b can both be negative here.", "sign"))
    else:
        key = len(values)
        slips = [
            (
                key // 2,
                "a and b need not be positive: each pair has a partner with the signs turned.",
                "sign",
            ),
            (2 * key, "The two orders of a pair give the same k.", "asked"),
        ]
    return Draft(
        stem=[
            math(rf"x^{{2}} + kx {'+' if n > 0 else '-'} {size} = (x + a)(x + b)", display=True),
            paragraph(
                r"In the equation above, \(a\), \(b\) and \(k\) are integers, and the "
                r"equation is true for all \(x\)."
            ),
            paragraph(line),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(
                rf"\(ab = {n}\) and \(k = a + b\). Over the integer pairs, negative ones "
                "included, k takes these values:"
            ),
            paragraph(", ".join(str(value) for value in values) + "."),
        ],
        identity=f"extreme {n} {line}",
    )


def _hidden_squares(rng: Random) -> Draft:
    h, n = c.nonzero(rng, -9, 9), rng.randint(2, 9)
    if abs(h) == n:
        raise Reject("two roots that are not zero")
    asked = rng.choice(("greater", "smaller"))
    key = h + n if asked == "greater" else h - n
    other = h - n if asked == "greater" else h + n
    slips = [
        (other, f"This is the other one; the question asks for the {asked}.", "asked"),
        (
            -other,
            "The factors are x minus a and x minus b, so both constants have the opposite sign.",
            "sign",
        ),
        (-key, r"The factor is x minus a, so a has the opposite sign.", "sign"),
        (
            h + n * n if asked == "greater" else h - n * n,
            "Take the square root of the second square before factoring.",
            "power",
        ),
    ]
    inside = mathwrite.shift("x", h)
    return Draft(
        stem=[
            math(rf"\left({inside}\right)^{{2}} - {n * n}", display=True),
            paragraph(
                r"The expression above is equivalent to \((x - a)(x - b)\), where \(a\) and \(b\) "
                "are constants."
            ),
            paragraph(rf"What is the {asked} of the two constants?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(f"It is a difference of two squares, with {n} as the second root:"),
            math(
                rf"\left({inside} - {n}\right)\left({inside} + {n}\right)",
                display=True,
            ),
        ],
        identity=f"hidden {h} {n} {asked}",
    )


T1 = {
    "easy": (_combine_polynomials, _product, _factor_trinomial),
    "medium": (_identity, _which_factor, _exponent_rules, _roots_to_powers),
    "hard": (_extreme_constant, _hidden_squares),
}


def draw_rewrite(rng: Random, level: str) -> Draft:
    return c.drawn(T1[level], rng)


# -- t2, easy ----------------------------------------------------------------------


# (the exponent above, the exponent below), by the wrong step offered. Every exponent in an
# option has one digit, so that no option is told apart by its length. Adding gives a wrong
# exponent above the right one and dividing one below it, so the two sets of pairs overlap: 2 and
# 6, and 2 and 8, come from both, and an 8 is as often right as wrong.
ADDED = ((4, 2), (5, 3), (5, 2), (6, 2))
DIVIDED = ((12, 6), (16, 8), (10, 2), (12, 4))


def _monomials(rng: Random) -> Draft:
    k = rng.randint(2, 9)
    # each wrong exponent is larger (added) or smaller (divided) than the right one, drawn
    added_x, added_y = rng.random() < 0.5, rng.random() < 0.5
    high_x, low_x = rng.choice(ADDED if added_x else DIVIDED)
    high_y, low_y = rng.choice(ADDED if added_y else DIVIDED)
    if (high_x, low_x) == (high_y, low_y):
        raise Reject("two different pairs of exponents")
    xs = (high_x - low_x, high_x + low_x if added_x else high_x // low_x)
    ys = (high_y - low_y, high_y + low_y if added_y else high_y // low_y)

    def note(letter: str, added: bool) -> str:
        done = "add" if added else "divide"
        return f"For {letter}, dividing powers subtracts the exponents; it does not {done} them."

    notes = (note("x", added_x), note("y", added_y))

    def option(i: int, j: int) -> Option:
        wrong = [text for text, flag in zip(notes, (i, j)) if flag]
        powers = mathwrite.power("x", xs[i]) + mathwrite.power("y", ys[j])
        return _option(
            mathwrite.term(k, powers),
            " ".join(wrong) or "The exponents of each letter subtract.",
            not wrong,
            "power" if wrong else None,
        )

    return _rewrite(
        rf"\frac{{{k}x^{{{high_x}}}y^{{{high_y}}}}}{{x^{{{low_x}}}y^{{{low_y}}}}}",
        (option(0, 0), option(0, 1), option(1, 0), option(1, 1)),
        [math(rf"{k}x^{{{high_x} - {low_x}}}y^{{{high_y} - {low_y}}}", display=True)],
        f"monomials {k} {high_x} {low_x} {high_y} {low_y} {added_x} {added_y}",
    )


def _cancel(rng: Random) -> Draft:
    p, q = c.nonzero(rng, -12, 12), c.nonzero(rng, -12, 12)
    if abs(p) == abs(q):
        raise Reject("two different sizes")

    def option(value: int, feedback: str, correct=False, trap=None) -> Option:
        return _option(mathwrite.linear(1, value), feedback, correct, trap)

    return _rewrite(
        rf"\frac{{{_quadratic(1, p + q, p * q)}}}{{{mathwrite.linear(1, p)}}}",
        (
            option(q, "The numerator is this times the denominator.", True),
            option(-q, "The sign is turned: multiply it back to check.", trap="sign"),
            option(p, "This is the factor that was cancelled.", trap="asked"),
            option(-p, "This is the factor that was cancelled, with its sign turned.", trap="sign"),
        ),
        [
            paragraph("Factor the numerator and cancel the common factor:"),
            math(rf"\frac{{{_bracket(p)}{_bracket(q)}}}{{{mathwrite.linear(1, p)}}}", display=True),
        ],
        f"cancel {p} {q}",
    )


# -- t2, medium --------------------------------------------------------------------


def _fractions(rng: Random) -> Draft:
    a, b = rng.randint(2, 9), rng.randint(2, 9)
    p, q = c.nonzero(rng, -7, 7), c.nonzero(rng, -7, 7)
    way = rng.choice((1, -1))
    top = a + way * b
    crossed, straight = (a * q, b * p), (a * p, b * q)
    if p == q or not top or a == b:
        raise Reject("two different fractions")
    constants = [
        [x + way * y for x, y in (crossed, straight)],
        [x - way * y for x, y in (crossed, straight)],
    ]
    if not all(constants[0] + constants[1]) or len(set(constants[0] + constants[1])) != 4:
        raise Reject("four different numerators")
    bottom = f"{_bracket(p)}{_bracket(q)}"
    notes = (
        "The sign between the fractions belongs to the whole second numerator.",
        "Each numerator is multiplied by the other fraction's denominator.",
    )

    def option(turned: int, own: int) -> Option:
        wrong = [note for note, flag in zip(notes, (turned, own)) if flag]
        return _option(
            rf"\frac{{{mathwrite.linear(top, constants[turned][own])}}}{{{bottom}}}",
            " ".join(wrong) or "Each numerator takes the other denominator.",
            not wrong,
            "distribute" if own else "sign" if turned else None,
        )

    sign = "+" if way == 1 else "-"
    return _rewrite(
        rf"\frac{{{a}}}{{{mathwrite.linear(1, p)}}} {sign} "
        rf"\frac{{{b}}}{{{mathwrite.linear(1, q)}}}",
        (option(0, 0), option(0, 1), option(1, 0), option(1, 1)),
        [
            paragraph("Over the common denominator the numerator is:"),
            math(rf"{a}{_bracket(q)} {sign} {b}{_bracket(p)}", display=True),
        ],
        f"fractions {a} {b} {p} {q} {way}",
    )


# the letters of one formula: its left side, the factor, the letter wanted and the other term
LETTERS = (
    ("M", "r", "s", "t"),
    ("P", "n", "a", "b"),
    ("T", "d", "u", "w"),
    ("G", "m", "p", "q"),
)
SOLVED = r"Which equation correctly gives \(%s\) in terms of the other variables?"


def _rearrange(rng: Random) -> Draft:
    left, factor, wanted, other = rng.choice(LETTERS)
    k = rng.randint(2, 9)
    way = rng.choice((1, -1))
    tops = (rf"\frac{{{k}{left}}}{{{factor}}}", rf"\frac{{{left}}}{{{k}{factor}}}")
    signs = ("-", "+") if way == 1 else ("+", "-")
    notes = (
        f"Dividing by {k} is undone by multiplying by {k}.",
        f"The term {other} is undone by the opposite operation.",
    )

    def option(i: int, j: int) -> Option:
        wrong = [note for note, flag in zip(notes, (i, j)) if flag]
        return _option(
            f"{wanted} = {tops[i]} {signs[j]} {other}",
            " ".join(wrong) or "Each step is undone in turn.",
            not wrong,
            ("distribute" if i else "sign") if wrong else None,
        )

    inside = f"{wanted} {'+' if way == 1 else '-'} {other}"
    return Draft(
        stem=[
            math(rf"{left} = \frac{{{factor}({inside})}}{{{k}}}", display=True),
            paragraph(SOLVED % wanted),
        ],
        answer=Choices((option(0, 0), option(0, 1), option(1, 0), option(1, 1))),
        explanation=[
            paragraph(f"Multiply by {k}, divide by {factor}, then move {other}:"),
            math(f"{wanted} = {tops[0]} {signs[0]} {other}", display=True),
        ],
        identity=f"rearrange {left} {k} {way}",
    )


# -- t2, hard ----------------------------------------------------------------------


def _remainder(rng: Random) -> Draft:
    a, p = rng.randint(1, 5), c.nonzero(rng, -6, 6)
    q, r = c.nonzero(rng, -9, 9), c.nonzero(rng, -20, 20)
    # (a x + q)(x - p) + r
    b, constant = q - a * p, r - q * p
    if not b or not constant or abs(constant) > 60 or abs(b) > 30 or abs(p) == 1:
        raise Reject("plain numbers")
    turned = a * p * p - b * p + constant
    slips = [
        (constant, "The constant term is not the remainder.", "asked"),
        (turned, f"The divisor is zero at x = {p}, not at x = {-p}.", "sign"),
        (q, "This is the constant of the quotient, not the remainder.", "asked"),
    ]
    lead = "" if a == 1 else str(a)
    bottom = mathwrite.shift("x", p)
    quotient = mathwrite.linear(a, q)
    return Draft(
        stem=[
            math(
                rf"\frac{{{_quadratic(a, b, constant)}}}{{{bottom}}} = {quotient} + "
                rf"\frac{{r}}{{{bottom}}}",
                display=True,
            ),
            paragraph(
                rf"The equation above is true for all \(x \ne {p}\), where \(r\) is a constant."
            ),
            paragraph(r"What is the value of \(r\)?"),
        ],
        answer=c.typed(r, slips),
        explanation=[
            paragraph(rf"Multiply by the denominator and put \(x = {p}\):"),
            math(rf"r = {lead}({p})^{{2}} + ({b})({p}) + ({constant}) = {r}", display=True),
        ],
        identity=f"remainder {a} {p} {q} {r}",
    )


def _split(rng: Random) -> Draft:
    a, b = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    p, q = c.nonzero(rng, -6, 6), c.nonzero(rng, -6, 6)
    total, constant = a + b, a * q + b * p
    if p == q or not total or not constant or abs(a) == abs(b) or abs(constant) > 60:
        raise Reject("plain numbers")
    asked = rng.choice(("A", "B"))
    key = a if asked == "A" else b
    slips = [
        (b if asked == "A" else a, f"This is {'B' if asked == 'A' else 'A'}.", "asked"),
        (total, "This is A + B, the coefficient of x.", "asked"),
        (-key, "Keep the signs when you compare the two numerators.", "sign"),
    ]
    first, second = mathwrite.linear(1, p), mathwrite.linear(1, q)
    return Draft(
        stem=[
            math(
                rf"\frac{{A}}{{{first}}} + \frac{{B}}{{{second}}} = "
                rf"\frac{{{mathwrite.linear(total, constant)}}}{{{_bracket(p)}{_bracket(q)}}}",
                display=True,
            ),
            paragraph(
                r"The equation above is true for all \(x\) for which both sides are defined, where "
                r"\(A\) and \(B\) are constants."
            ),
            paragraph(rf"What is the value of \({asked}\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Multiply by the common denominator:"),
            math(rf"A{_bracket(q)} + B{_bracket(p)} = {mathwrite.linear(total, constant)}", True),
            paragraph(f"Comparing the x terms and the constants gives A = {a} and B = {b}."),
        ],
        identity=f"split {a} {b} {p} {q} {asked}",
    )


T2 = {
    "easy": (_monomials, _cancel),
    "medium": (_fractions, _rearrange),
    "hard": (_remainder, _split),
}


def draw_quotients(rng: Random, level: str) -> Draft:
    return c.drawn(T2[level], rng)


# -- solvers ----------------------------------------------------------------------

# Points away from every zero of a denominator these forms can print.
POINTS = tuple(Fraction(n, 7) for n in (10, 19, 31, 45, 52))


def _expect(q: Printed, *patterns: str) -> None:
    """Every paragraph of the question, in order, or the solver does not know the question."""
    texts = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    if len(texts) != len(patterns) or not all(map(re.fullmatch, patterns, texts)):
        raise ValueError(f"unknown question: {texts}")


def _values(tex: str) -> list[Fraction]:
    expression = mathread.read_expr(tex)
    names = sorted(expression.variables)
    return [c.value(expression, **{n: x + i for i, n in enumerate(names)}) for x in POINTS]


def _same_as(q: Printed) -> list[str]:
    _expect(q, re.escape(EQUIVALENT))
    wanted = _values(q.stem[0]["tex"])
    return [ident for ident, content in q.options if _values(formulas(content)[0]) == wanted]


def _solve_factor(q: Printed) -> list[str]:
    """A factor of degree one divides the expression when the expression is zero at its zero."""
    _expect(q, re.escape(FACTOR))
    whole = mathread.read_expr(q.stem[0]["tex"])
    right = []
    for ident, content in q.options:
        factor = mathread.read_expr(formulas(content)[0])
        zero = c.root(lambda x: c.value(factor, x=x))
        if c.value(whole, x=zero) == 0:
            right.append(ident)
    return right


def _solve_power(q: Printed) -> Fraction:
    """x = 2^12 is a square, a cube and a fourth power, so every root of it is exact."""
    _expect(q, re.escape(POWER))
    value = c.value(mathread.read_expr(q.stem[0]["tex"]), x=Fraction(2**60))
    assert value.denominator == 1
    bits = value.numerator.bit_length() - 1
    if 2**bits != value.numerator:
        raise ValueError("not a power of x")
    return Fraction(bits, 60)


def _solve_identity(q: Printed) -> Fraction:
    _expect(
        q,
        r"The equation above is true for all values of \\\(x\\\), where \\\(k\\\) is a constant\.",
        r"What is the value of \\\(k\\\)\?",
    )
    left, right = mathread.read_equation(q.stem[0]["tex"])
    return c.root(lambda k: c.value(left, x=Fraction(3)) - c.value(right, x=Fraction(3), k=k))


def _solve_extreme(q: Printed) -> Fraction:
    _expect(
        q,
        r"In the equation above, \\\(a\\\), \\\(b\\\) and \\\(k\\\) are integers, and the "
        r"equation is true for all \\\(x\\\)\.",
        rf"{re.escape(LEAST)}|{re.escape(COUNTED)}",
    )
    found = re.fullmatch(r"x\^\{2\} \+ kx ([+-]) (\d+) = \(x \+ a\)\(x \+ b\)", q.stem[0]["tex"])
    size = int(found[2])
    n = size if found[1] == "+" else -size
    left, right = mathread.read_equation(q.stem[0]["tex"])
    sums = set()
    for a in range(-size, size + 1):
        for b in range(-size, size + 1):
            if a * b != n:
                continue
            k = a + b
            if all(
                c.value(left, x=x, k=Fraction(k))
                == c.value(right, x=x, a=Fraction(a), b=Fraction(b))
                for x in POINTS
            ):
                sums.add(k)
    return Fraction(min(sums) if q.stem[-1]["text"] == LEAST else len(sums))


def _solve_hidden(q: Printed) -> Fraction:
    _expect(
        q,
        r"The expression above is equivalent to \\\(\(x - a\)\(x - b\)\\\), where \\\(a\\\) and "
        r"\\\(b\\\) are constants\.",
        r"What is the (greater|smaller) of the two constants\?",
    )
    expression = mathread.read_expr(q.stem[0]["tex"])
    zeros = [x for x in range(-200, 201) if c.value(expression, x=Fraction(x)) == 0]
    low, high = zeros
    return Fraction(high if "greater" in q.stem[-1]["text"] else low)


def solve_rewrite(q: Printed):
    line = q.stem[-1]["text"]
    if line == EQUIVALENT:
        return _same_as(q)
    if line == FACTOR:
        return _solve_factor(q)
    if line == POWER:
        return _solve_power(q)
    if "of the two constants" in line:
        return _solve_hidden(q)
    if line in (LEAST, COUNTED):
        return _solve_extreme(q)
    return _solve_identity(q)


def _solve_rearrange(q: Printed) -> list[str]:
    """An option is right when the value it gives for the letter satisfies the formula, at
    several values of the other letters."""
    found = re.fullmatch(
        r"Which equation correctly gives \\\((\w)\\\) in terms of the other variables\?",
        q.stem[-1]["text"],
    )
    _expect(q, r".+")
    letter = found[1]
    left, right = mathread.read_equation(q.stem[0]["tex"])
    names = sorted({*left.variables, *right.variables} - {letter})

    def satisfies(content) -> bool:
        solved_for, expression = mathread.read_equation(formulas(content)[0])
        if tuple(solved_for.variables) != (letter,):
            return False
        for shift in (3, 5, 11):
            at = {name: Fraction(shift + 2 * i, 1) for i, name in enumerate(names)}
            # the sides of the formula with the option's value in place of the letter
            chosen = c.value(expression, **at)
            if c.value(left, **{**at, letter: chosen}) != c.value(right, **{**at, letter: chosen}):
                return False
        return True

    return [ident for ident, content in q.options if satisfies(content)]


def _solve_remainder(q: Printed) -> Fraction:
    _expect(
        q,
        r"The equation above is true for all \\\(x \\ne -?\d+\\\), where \\\(r\\\) is a constant\.",
        r"What is the value of \\\(r\\\)\?",
    )
    left, right = mathread.read_equation(q.stem[0]["tex"])
    x = Fraction(101, 3)
    return c.root(lambda r: c.value(left, x=x) - c.value(right, x=x, r=r))


def _solve_split(q: Printed) -> Fraction:
    _expect(
        q,
        r"The equation above is true for all \\\(x\\\) for which both sides are defined, where "
        r"\\\(A\\\) and \\\(B\\\) are constants\.",
        r"What is the value of \\\([AB]\\\)\?",
    )
    left, right = mathread.read_equation(q.stem[0]["tex"])

    def gap(x: Fraction, big_a: int, big_b: int) -> Fraction:
        return c.value(left, x=x, A=Fraction(big_a), B=Fraction(big_b)) - c.value(right, x=x)

    def solve_at() -> tuple[Fraction, Fraction]:
        rows = []
        for x in (Fraction(101, 3), Fraction(203, 5)):
            base = gap(x, 0, 0)
            rows.append((gap(x, 1, 0) - base, gap(x, 0, 1) - base, -base))
        (a1, b1, c1), (a2, b2, c2) = rows
        det = a1 * b2 - a2 * b1
        return (c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det

    big_a, big_b = solve_at()
    if gap(Fraction(17, 2), big_a, big_b) != 0:
        raise ValueError("no constants make the two sides equal")
    return big_a if r"\(A\)?" in q.stem[-1]["text"] else big_b


def solve_quotients(q: Printed):
    line = q.stem[-1]["text"]
    if line == EQUIVALENT:
        return _same_as(q)
    if line.startswith("Which equation correctly gives"):
        return _solve_rearrange(q)
    if line == r"What is the value of \(r\)?":
        return _solve_remainder(q)
    return _solve_split(q)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_rewrite,
        solve_rewrite,
        est_seconds={"easy": 45, "medium": 65, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_quotients,
        solve_quotients,
        est_seconds={"easy": 45, "medium": 75, "hard": 95},
        author=AUTHOR,
    ),
]


# -- checks of the hand-written questions ------------------------------------------


def _asked(q, ending: str) -> str:
    text = plain_text(q.stem[-1:])
    if not text.endswith(ending):
        raise ValueError("another question than the one this check answers")
    return text


def _one(q, fits) -> str:
    (found,) = [ident for ident, content in q.options.items() if fits(formulas(content)[0])]
    return found


def _courtyard(q) -> str:
    """s01: the area from the two lengths the sentence gives."""
    _asked(q, "Which expression represents its area, in square meters?")
    found = re.search(r"\\\(x \+ (\d+)\\\) meters long and \\\(x \+ (\d+)\\\)", q.stem[0]["text"])
    long, wide = int(found[1]), int(found[2])
    return _one(q, lambda tex: _values(tex) == [(x + long) * (x + wide) for x in POINTS])


def _linear_coefficient(q) -> Fraction:
    """s02: the constant that makes the two sides agree at one value of x."""
    _asked(q, r"What is the value of \(b\)?")
    left, right = mathread.read_equation(q.stem[0]["tex"])
    at = Fraction(3)
    return c.root(lambda b: c.value(left, x=at) - c.value(right, x=at, b=b))


def _taken_away(q) -> Fraction:
    """s10: k is what 6x exceeds the expression by, at one value of x."""
    _asked(q, r"What is the value of \(k\)?")
    found = re.findall(r"\\\((.*?)\\\)", q.stem[0]["text"])
    expression, form = mathread.read_expr(found[0]), mathread.read_expr(found[1])
    x = Fraction(3)
    return c.root(lambda k: c.value(expression, x=x) - c.value(form, x=x, k=k))


def _not_equivalent(q) -> str:
    """s03: the one option that differs from the printed expression somewhere."""
    _asked(q, "Which expression is NOT equivalent to the expression above?")
    wanted = _values(q.stem[0]["tex"])
    return _one(q, lambda tex: _values(tex) != wanted)


def _two_unknowns(q) -> Fraction:
    """s04: x = 0 leaves one unknown, then x = 1 leaves the other."""
    _asked(q, r"What is the value of \(b\)?")
    left, right = mathread.read_equation(q.stem[0]["tex"])

    def gap(x: int, b: Fraction, k: Fraction) -> Fraction:
        return c.value(left, x=x, b=b) - c.value(right, x=x, k=k)

    k = c.root(lambda k: gap(0, Fraction(0), k))
    b = c.root(lambda b: gap(1, b, k))
    if gap(5, b, k) != 0:
        raise ValueError("no constants make the two sides equal")
    return b


def _third_score(q) -> str:
    """s05: each option put back into the formula."""
    _asked(q, r"Which equation correctly gives \(r\) in terms of the other variables?")
    question = paragraph(r"Which equation correctly gives \(r\) in terms of the other variables?")
    printed = SimpleNamespace(stem=[q.stem[0], question], options=tuple(q.options.items()))
    (found,) = _solve_rearrange(printed)
    return found


def _exponent_sum(q) -> Fraction:
    """s06: at x = 2 and y = 1 the expression is 2^a; at x = 1 and y = 2 it is 2^b."""
    _asked(q, r"What is the value of \(a + b\)?")
    expression = mathread.read_expr(q.stem[0]["tex"])
    total = 0
    for at in ({"x": 2, "y": 1}, {"x": 1, "y": 2}):
        value = c.value(expression, **{name: Fraction(n) for name, n in at.items()})
        power = value.numerator.bit_length() - 1
        if value != 2**power:
            raise ValueError("not a power of 2")
        total += power
    return Fraction(total)


def _same_structure(q) -> str:
    """s07: the one option equal to the printed expression."""
    _asked(q, "Which expression is equivalent to the expression above?")
    wanted = _values(q.stem[0]["tex"])
    return _one(q, lambda tex: _values(tex) == wanted)


def _quartic(q) -> Fraction:
    """s08: the positive whole zeros of the expression."""
    _asked(q, r"What is the value of \(a - b\)?")
    expression = mathread.read_expr(q.stem[0]["tex"])
    b, a = [x for x in range(1, 100) if c.value(expression, x=Fraction(x)) == 0]
    return Fraction(a - b)


def _two_pipes(q) -> str:
    """s09: with x hours and x + d hours, the parts filled in one hour add."""
    _asked(q, "Which expression represents the fraction of the tank that both fill in one hour?")
    more = int(re.search(r"takes (\d+) hours longer", q.stem[0]["text"])[1])
    wanted = [1 / x + 1 / (x + more) for x in POINTS]
    return _one(q, lambda tex: _values(tex) == wanted)


def _power_of_x(tex: str) -> Fraction:
    """The exponent of x that a printed product of powers or a root of a power stands for."""
    if found := re.fullmatch(r"\\sqrt(?:\[(\d+)\])?\{x(?:\^\{(\d+)\})?\}", tex):
        return Fraction(int(found[2] or 1), int(found[1] or 2))
    total = Fraction(0)
    for factor in tex.split(r" \cdot "):
        found = re.fullmatch(r"x\^\{\\frac\{(\d+)\}\{(\d+)\}\}", factor)
        if not found:
            raise ValueError(f"not a power of x: {factor!r}")
        total += Fraction(int(found[1]), int(found[2]))
    return total


def _same_power(q) -> str:
    """s11: the root whose exponent is the sum of the two printed."""
    if q.stem[-1]["text"] != r"Which expression is equivalent to the one above, where \(x > 0\)?":
        raise ValueError("another question than the one this check answers")
    wanted = _power_of_x(q.stem[0]["tex"])
    (found,) = [
        ident for ident, content in q.options.items() if _power_of_x(formulas(content)[0]) == wanted
    ]
    return found


def _same_values(q) -> str:
    """s12: the option with the value of the printed quadratic at several x."""
    if q.stem[-1]["text"] != "Which expression is equivalent to the one above?":
        raise ValueError("another question than the one this check answers")
    printed = mathread.read_expr(q.stem[0]["tex"])

    def same(content) -> bool:
        option = mathread.read_expr(formulas(content)[0])
        return all(c.value(option, x=x) == c.value(printed, x=x) for x in POINTS)

    (found,) = [ident for ident, content in q.options.items() if same(content)]
    return found


def _figure_words(q) -> str:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    return figure["long_description"]


def _notched(q) -> str:
    """s13: the square less the square cut from it, at several sides."""
    c.page(q, r"Which expression gives the area of the shape that is left\?")
    words = _figure_words(q)
    cut = int(re.search(r"edges of the cut are each labeled (\d+)", words)[1])
    if "bottom side and left side are each labeled x" not in words:
        raise ValueError("another figure than the one this check reads")
    return _one(q, lambda tex: _values(tex) == [x * x - cut * cut for x in POINTS])


def _equal_to_printed(q) -> str:
    """s14, s15, s16, s18, s22, s23, s24: the option with the values of the printed
    expression."""
    (asked,) = c.page(
        q,
        r"Which expression is equivalent to \\\((.+?)\\\)"
        r"(?:, where \\\(x > 0\\\)|, where \\\(x\\\) and \\\(y\\\) are positive)?\?",
    )
    wanted = _values(asked[1])
    return _one(q, lambda tex: _values(tex) == wanted)


def _table_of_values(q) -> str:
    """s17: each option is put at the three numbers of the table."""
    c.page(q, r"Which expression has the values shown in the table\?")
    rows = [(Fraction(x), Fraction(y)) for x, y in c.cells(q)]

    def fits(tex: str) -> bool:
        expression = mathread.read_expr(tex)
        return all(c.value(expression, x=x) == y for x, y in rows)

    return _one(q, fits)


def _which_divides(q) -> str:
    """s19: a factor is one whose zero makes the whole expression zero."""
    (asked,) = c.page(q, r"Which of these is a factor of \\\((.+?)\\\)\?")
    whole = mathread.read_expr(asked[1])

    def divides(tex: str) -> bool:
        factor = mathread.read_expr(tex)
        return c.value(whole, x=c.root(lambda x: c.value(factor, x=x))) == 0

    return _one(q, divides)


def _constant_left(q) -> Fraction:
    """s20: the constant that makes the two sides agree, checked at other points."""
    (given, _) = c.page(
        q,
        r"For all \\\(x\\\), \\\((.+?)\\\), where \\\(k\\\) is a constant\.",
        r"What is the value of \\\(k\\\)\?",
    )
    left, right = mathread.read_equation(given[1])

    def gap(x: Fraction, k: Fraction) -> Fraction:
        return c.value(left, x=x) - c.value(right, x=x, k=k)

    found = c.root(lambda k: gap(Fraction(1), k))
    if any(gap(x, found) for x in POINTS):
        raise ValueError("no constant makes the two sides equal")
    return found


def _fourth_part(q) -> Fraction:
    """s21: areas in one column stand in the ratio of the heights of the rows."""
    c.page(
        q,
        r"A rectangle is cut into four smaller rectangles by one upright line and one level "
        r"line\. The table shows the areas of the four parts in the places where they lie\.",
        r"What is the area of the bottom right part\?",
    )
    (table,) = [block for block in q.stem if block["type"] == "table"]
    (top, left, right), (bottom, below, missing) = table["rows"]
    if (top, bottom, missing) != ("Top", "Bottom", "?"):
        raise ValueError("another table")
    parts = [mathread.read_expr(cell[2:-2]) for cell in (left, right, below)]

    def fourth(x: Fraction) -> Fraction:
        first, beside, under = (c.value(part, x=x) for part in parts)
        return beside * under / first

    return c.only({fourth(x) for x in POINTS})


def _frame_area(q) -> str:
    """s25: the outer rectangle less the painting, at several widths."""
    c.page(q, r"Which expression gives the area of the frame alone, in square inches\?")
    words = _figure_words(q)
    long, high = map(int, re.search(r"sides labeled (\d+) and (\d+)", words).groups())
    wanted = [(long + 2 * x) * (high + 2 * x) - long * high for x in POINTS]
    return _one(q, lambda tex: _values(tex) == wanted)


def _squares_sum(q) -> Fraction:
    """s26: x and y are found as the two roots and squared."""
    (given, _) = c.page(
        q,
        r"The numbers \\\(x\\\) and \\\(y\\\) satisfy \\\(\(x \+ y\)\^\{2\} = (\d+)\\\) and "
        r"\\\(xy = (\d+)\\\)\.",
        r"What is the value of \\\(x\^\{2\} \+ y\^\{2\}\\\)\?",
    )
    total, product = int(given[1]) ** 0.5, int(given[2])
    under = (total * total - 4 * product) ** 0.5
    found = sum(((total + sign * under) / 2) ** 2 for sign in (1, -1))
    return Fraction(found).limit_denominator(1000)


def _from_difference(q) -> Fraction:
    """s27: every pair of halves against the two facts."""
    (given, _) = c.page(
        q,
        r"Two numbers \\\(x\\\) and \\\(y\\\) have a difference \\\(x - y = (\d+)\\\), and "
        r"\\\(x\^\{2\} - y\^\{2\} = (\d+)\\\)\.",
        r"What is the value of \\\(x\\\)\?",
    )
    apart, squares = int(given[1]), int(given[2])
    halves = [Fraction(n, 2) for n in range(-100, 101)]
    return c.only({x for x in halves if x**2 - (x - apart) ** 2 == squares})


def _box_volume(q) -> str:
    """s28: length, width and depth of the folded box, at several depths."""
    c.page(
        q,
        r"The four squares are cut out and the sides are folded up to make an open box\.",
        r"Which expression gives the volume of the box, in cubic inches\?",
    )
    words = _figure_words(q)
    long = int(re.search(r"top side labeled (\d+)", words)[1])
    high = int(re.search(r"right side labeled (\d+)", words)[1])
    wanted = [x * (long - 2 * x) * (high - 2 * x) for x in POINTS]
    return _one(q, lambda tex: _values(tex) == wanted)


def _from_two_values(q) -> Fraction:
    """s29: every pair of whole constants against the two rows."""
    c.page(
        q,
        r"The table gives two values of \\\(\(x \+ a\)\(x \+ b\)\\\), where \\\(a\\\) and "
        r"\\\(b\\\) are constants\.",
        r"What is the value of \\\(a \+ b\\\)\?",
    )
    rows = [(int(x), int(y)) for x, y in c.cells(q)]
    return c.only(
        {
            Fraction(a + b)
            for a in range(-50, 51)
            for b in range(-50, 51)
            if all((x + a) * (x + b) == y for x, y in rows)
        }
    )


def _common_power(q) -> Fraction:
    """s30: the left side is divided by the power at several whole x."""
    (given, _) = c.page(
        q,
        r"The expression \\\(2\^\{x \+ (\d+)\} - 2\^\{x\}\\\) can be written as "
        r"\\\(k \\cdot 2\^\{x\}\\\), where \\\(k\\\) is a constant\.",
        r"What is the value of \\\(k\\\)\?",
    )
    shift = int(given[1])
    two = Fraction(2)
    return c.only({(two ** (x + shift) - two**x) / two**x for x in range(-3, 6)})


CHECKS = {
    "s01": _courtyard,
    "s02": _linear_coefficient,
    "s03": _not_equivalent,
    "s04": _two_unknowns,
    "s05": _third_score,
    "s06": _exponent_sum,
    "s07": _same_structure,
    "s08": _quartic,
    "s09": _two_pipes,
    "s10": _taken_away,
    "s11": _same_power,
    "s12": _same_values,
    "s13": _notched,
    "s14": _equal_to_printed,
    "s15": _equal_to_printed,
    "s16": _equal_to_printed,
    "s17": _table_of_values,
    "s18": _equal_to_printed,
    "s19": _which_divides,
    "s20": _constant_left,
    "s21": _fourth_part,
    "s22": _equal_to_printed,
    "s23": _equal_to_printed,
    "s24": _equal_to_printed,
    "s25": _frame_area,
    "s26": _squares_sum,
    "s27": _from_difference,
    "s28": _box_volume,
    "s29": _from_two_values,
    "s30": _common_power,
}
