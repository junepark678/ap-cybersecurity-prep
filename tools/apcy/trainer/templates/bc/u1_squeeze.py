"""The squeeze theorem and the standard trigonometric limits: the templates of ``bc-u1-squeeze``.

Typed limits are solved by ``solve_value``. The questions about bounds and oscillation have their
own solver, since the limit test of ``_shared`` does not judge oscillation. It argues in three
ways. For bounds it takes the limit of each printed bound: the two limits meet or leave a range.
For an oscillating formula it reads 40 uneven points at each of two scales near the target: the
spread of the values shrinks, stays, or grows. For a difference quotient under a bound it reads
the quotient of four functions that satisfy the printed bound, two of which reach its edges.
"""

from __future__ import annotations

import re
from fractions import Fraction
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
)
from apcy.trainer.templates.bc._shared import (
    INF,
    VALUE,
    drawn,
    frac,
    lim,
    limit_of,
    match,
    nonzero,
    poly,
    read_limit,
    solve_value,
    tidy,
    typed_limit,
    unprinted,
    work,
)

SKILL = "bc-u1-squeeze"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

COMPARE = "argument-not-matched"
BOUNDS = "bounds-do-not-meet"
ONE = "quotient-taken-as-one"
FLAT = "oscillation-misjudged"

GIVEN = r"The function \(f\) satisfies the inequality below for all \(x\) near the point."
FAR = r"The function \(f\) satisfies the inequality below for all \(x > 0\)."
EVERY = r"The function \(f\) satisfies the inequality below for all \(x\)."
FORMULA = r"The function \(f\) is given by the formula below for \(x \ne 0\)."
CONCLUDE = "Which of these can be concluded about this limit?"
BEHAVES = "Which of these is true of this limit?"
CHOOSE = (
    r"Which pair of bounds holds for \(0 < |x| < 1\) and gives \(\lim_{x \to 0} f(x)\) "
    "by the squeeze theorem?"
)
MEETS = r"Which of these names a point \(a\) where the bounds fix the limit, with that limit?"


def _wave(name: str, k: int) -> str:
    return rf"\{name}({mathwrite.term(k, 'x')})"


# -- t1: standard trigonometric limits ----------------------------------------


def _single(rng: Random) -> Draft:
    a, b = rng.sample(range(2, 10), 2)
    shape = rng.choice(("over_x", "under_x", "two"))
    top_wave = rng.choice(("sin", "sin", "tan"))
    if shape == "over_x":
        body, key = frac(_wave(top_wave, a), mathwrite.term(b, "x")), Fraction(a, b)
        under = mathwrite.term(a, "x")
    elif shape == "under_x":
        body, key = frac(mathwrite.term(b, "x"), _wave(top_wave, a)), Fraction(b, a)
        under = mathwrite.term(a, "x")
    else:
        other = rng.choice(("sin", "tan"))
        body, key = frac(_wave(top_wave, a), _wave(other, b)), Fraction(a, b)
        under = None
    mistakes = [
        (1, "The quotient is 1 only when the angle and the bottom are the same.", ONE),
        (1 / key, "The quotient is upside down.", COMPARE),
        (0, "Top and bottom both go to 0; that does not make the quotient 0.", ONE),
        (a * b, "The two numbers divide; they do not multiply.", COMPARE),
    ]
    why = (
        rf"Make each angle match its partner: \(\frac{{\sin u}}{{u}} \to 1\) with \(u = {under}\)."
        if under
        else r"Divide top and bottom by \(x\): each sine or tangent over \(x\) tends to its number."
    )
    return typed_limit(lim("0", body), key, mistakes, work(why, rf"= {mathwrite.number(key)}"))


def _sum(rng: Random) -> Draft:
    a, b = rng.sample(range(2, 10), 2)
    c = rng.choice((2, 3, 4, 5, 7))
    first = rng.choice((_wave("sin", a), _wave("tan", a), mathwrite.term(a, "x")))
    second = _wave(rng.choice(("sin", "tan")), b)
    minus = rng.random() < 0.5
    total = a - b if minus else a + b
    key = Fraction(total, c)
    top = f"{first} {'-' if minus else '+'} {second}"
    mistakes = [
        (Fraction(a, c), "The second term over the bottom has its own limit.", COMPARE),
        (
            Fraction(0 if minus else 2, c),
            r"\(\frac{\sin kx}{x}\) tends to \(k\), not to 1.",
            ONE,
        ),
        (Fraction(a * b, c), "The two limits are added or subtracted, not multiplied.", COMPARE),
        (Fraction(total), "The number in the bottom still divides.", COMPARE),
    ]
    return typed_limit(
        lim("0", frac(top, mathwrite.term(c, "x"))),
        key,
        mistakes,
        work(
            r"Split the quotient: each term over \(x\) tends to the number inside it.",
            rf"\frac{{{a} {'-' if minus else '+'} {b}}}{{{c}}} = {mathwrite.number(key)}",
        ),
    )


def _cosine(rng: Random) -> Draft:
    a = rng.randint(2, 9)
    b = rng.choice((1, 3, 5, 7))
    top = rf"1 - {_wave('cos', a)}"
    shape = rng.choice(("square", "square", "product", "single"))
    if shape == "single":
        key = Fraction(0)
        body = frac(top, mathwrite.term(b, "x"))
        mistakes = [
            (
                Fraction(a, b),
                r"\(1 - \cos u\) behaves like \(\frac{u^{2}}{2}\), not like \(u\).",
                ONE,
            ),
            (Fraction(a * a, 2 * b), "The bottom has only one power of x here.", COMPARE),
            (1, "Top and bottom both go to 0; that does not make the quotient 1.", ONE),
        ]
    else:
        under = mathwrite.term(b, "x^{2}") if shape == "square" else rf"x {_wave('sin', b)}"
        slope = b
        key = Fraction(a * a, 2 * slope)
        body = frac(top, under)
        mistakes = [
            (
                Fraction(a * a, slope),
                r"\(1 - \cos u\) behaves like \(\frac{u^{2}}{2}\): keep the half.",
                COMPARE,
            ),
            (Fraction(a, 2 * slope), rf"The angle {a}x is squared as a whole.", COMPARE),
            (0, r"\(1 - \cos u\) is as small as \(u^{2}\), like the bottom.", ONE),
            (Fraction(1, 2 * slope), r"The angle is not x: \(u = " + f"{a}x" + r"\).", COMPARE),
        ]
    return typed_limit(
        lim("0", body),
        key,
        mistakes,
        work(
            r"Multiply by \(1 + \cos u\), or use \(\frac{1 - \cos u}{u^{2}} \to \frac{1}{2}\).",
            rf"= {mathwrite.number(key)}",
        ),
    )


def _powers(rng: Random) -> Draft:
    a, b = rng.sample(range(2, 8), 2)
    c = rng.choice((1, 3, 5, 7))
    shape = rng.choice(("square_over", "pair", "under_square"))
    if shape == "square_over":
        top = rf"\sin^{{2}}({a}x)"
        bottom = rf"x {_wave('tan', b)}"
        key = Fraction(a * a, b)
        mistakes = [
            (Fraction(a, b), rf"The square applies to \({a}\) as well.", COMPARE),
            (
                Fraction(2 * a, b),
                r"\(\sin^{2} u\) behaves like \(u^{2}\), not like \(2u\).",
                COMPARE,
            ),
            (1, "Each sine or tangent brings its own number.", ONE),
            (Fraction(a * a), "The tangent's number divides.", COMPARE),
        ]
    elif shape == "pair":
        top = rf"{_wave('sin', a)} {_wave('tan', b)}"
        bottom = mathwrite.term(c, "x^{2}")
        key = Fraction(a * b, c)
        mistakes = [
            (Fraction(a + b, c), "The two limits multiply, since the factors do.", COMPARE),
            (Fraction(1, c), "Each sine or tangent brings its own number.", ONE),
            (Fraction(a, c), "The tangent has a number too.", COMPARE),
            (Fraction(a * b), "The number in the bottom still divides.", COMPARE),
        ]
    else:
        top = rf"x {_wave('sin', a)}"
        bottom = rf"\tan^{{2}}({b}x)"
        key = Fraction(a, b * b)
        mistakes = [
            (Fraction(a, b), rf"The tangent is squared, so {b} is too.", COMPARE),
            (Fraction(b * b, a), "The quotient is upside down.", COMPARE),
            (1, "Each sine or tangent brings its own number.", ONE),
            (0, "Both sides have two factors that go to 0.", ONE),
        ]
    return typed_limit(
        lim("0", frac(top, bottom)),
        key,
        mistakes,
        work(
            r"Give every sine and tangent its own \(x\): \(\frac{\sin kx}{x} \to k\).",
            rf"= {mathwrite.number(key)}",
        ),
    )


def _shifted(rng: Random) -> Draft:
    """The angle goes to 0 at a point that is not 0."""
    a = nonzero(rng, -7, 7)
    wave = rng.choice(("sin", "tan"))
    shape = rng.choice(("square_top", "square_bottom", "quadratic_bottom"))
    if shape == "square_top":
        inner = poly(1, 0, -a * a)
        body = frac(rf"\{wave}({inner})", mathwrite.shift("x", a))
        key = Fraction(2 * a)
        mistakes = [
            (1, "The angle is not the bottom: factor the angle first.", ONE),
            (
                a,
                r"The angle is \((x - a)(x + a)\): at \(a\) the second factor is \(2a\).",
                COMPARE,
            ),
            (0, "Top and bottom both go to 0; look at how fast.", ONE),
            (Fraction(1, 2 * a), "The quotient is upside down.", COMPARE),
        ]
        note = rf"The angle is \(({mathwrite.shift('x', a)})({mathwrite.shift('x', -a)})\)."
    else:
        if shape == "square_bottom":
            other = -a
            bottom = poly(1, 0, -a * a)
        else:
            other = nonzero(rng, -7, 7)
            if other in (a, -a):
                raise Reject("another shape")
            bottom = poly(1, -(a + other), a * other)
        inner = mathwrite.shift("x", a)
        body = frac(rf"\{wave}({inner})", bottom)
        key = Fraction(1, a - other)
        mistakes = [
            (1, "The bottom is not the angle: factor it first.", ONE),
            (Fraction(a - other), "The quotient is upside down.", COMPARE),
            (0, "Top and bottom both go to 0; look at how fast.", ONE),
            (Fraction(1, a), rf"Put \(x = {a}\) into the factor that is left.", COMPARE),
        ]
        note = rf"The bottom is \(({mathwrite.shift('x', a)})({mathwrite.shift('x', other)})\)."
    return typed_limit(
        lim(str(a), body),
        key,
        mistakes,
        work(
            note + r" One factor pairs with the trigonometric function, which gives 1.",
            rf"= {mathwrite.number(key)}",
        ),
    )


def _cosine_difference(rng: Random) -> Draft:
    a, b = rng.sample(range(1, 9), 2)
    c = rng.choice((1, 3, 5))
    key = Fraction(b * b - a * a, 2 * c)
    top = rf"{_wave('cos', a)} - {_wave('cos', b)}"
    mistakes = [
        (0, "Both cosines go to 1, but the difference is as large as the bottom.", ONE),
        (-key, "Write it as \\((1 - \\cos bx) - (1 - \\cos ax)\\): the order swaps.", COMPARE),
        (2 * key, r"\(1 - \cos u\) behaves like \(\frac{u^{2}}{2}\): keep the half.", COMPARE),
        (Fraction(b - a, 2 * c), "Each angle is squared as a whole.", COMPARE),
    ]
    return typed_limit(
        lim("0", frac(tidy(top), mathwrite.term(c, "x^{2}"))),
        key,
        mistakes,
        work(
            r"Add and subtract 1, then use \(\frac{1 - \cos kx}{x^{2}} \to \frac{k^{2}}{2}\).",
            rf"\frac{{{b * b} - {a * a}}}{{{2 * c}}} = {mathwrite.number(key)}",
        ),
    )


def _with_squeezed(rng: Random) -> Draft:
    """A standard limit beside a term that only the squeeze theorem settles."""
    a, b = rng.sample(range(2, 9), 2)
    c, k = rng.choice((2, 3, 4, 5, 6, 7)), rng.randint(2, 9)
    d = nonzero(rng, -8, 8)
    wave = rng.choice(("sin", "cos"))
    swing = rf"{mathwrite.term(c, 'x^{2}')}\{wave}\left(\frac{{{k}}}{{x}}\right)"
    settled = frac(_wave("sin", a), mathwrite.term(b, "x"))
    tail = f"{'+' if d > 0 else '-'} {abs(d)}"
    body = rf"\left({settled} + {swing} {tail}\right)"
    key = Fraction(a, b) + d
    mistakes = [
        (key + c, r"The wave does not tend to 1. It is bounded, and \(x^{2}\) goes to 0.", FLAT),
        (Fraction(d), rf"\(\frac{{\sin {a}x}}{{{b}x}}\) does not go to 0.", ONE),
        (1 + d, rf"The sine quotient tends to \(\frac{{{a}}}{{{b}}}\), not to 1.", ONE),
        (Fraction(a, b), "The constant at the end is part of the limit.", COMPARE),
    ]
    return typed_limit(
        lim("0", body),
        key,
        mistakes,
        work(
            rf"The middle term lies between \(-{c}x^{{2}}\) and \({c}x^{{2}}\), so it goes to 0.",
            rf"\frac{{{a}}}{{{b}}} {'+' if d > 0 else '-'} {abs(d)} = {mathwrite.number(key)}",
        ),
    )


# -- t2: bounds and oscillation ----------------------------------------------


def _is(value) -> dict:
    return paragraph(rf"It must equal \({mathwrite.number(value)}\).")


def _within(low, high) -> dict:
    return paragraph(
        rf"It need not exist. If it does, it lies in "
        rf"\([{mathwrite.number(low)}, {mathwrite.number(high)}]\)."
    )


def _four(rows: list, explanation: list, stem: list, identity: str) -> Draft:
    """A choice among four statements ``(content, feedback, is key, trap)``."""
    if len({str(content) for content, *_ in rows}) != 4:
        raise Reject("two options alike")
    return Draft(
        stem=stem,
        answer=Choices(tuple(Option(content, fb, key, trap) for content, fb, key, trap in rows)),
        explanation=explanation,
        identity=identity,
    )


def _conclusion(low, high, slips: tuple, why: str) -> list:
    """The four statements for bounds that tend to ``low`` and ``high``; ``slips`` are the
    values of the two bounds at a wrong point, and a step off the limit when they meet."""
    at_low, at_high, step = slips
    wrong_range = tuple(sorted((at_low, at_high)))
    if wrong_range[0] == wrong_range[1]:
        raise Reject("an empty range")
    if low == high:
        if at_low == low:
            raise Reject("the slip is right")
        return [
            (_is(low), why, True, None),
            (_is(at_low), "That takes the bound at the wrong place.", False, COMPARE),
            (
                _within(*wrong_range),
                "The bounds are read at the wrong place; at the point they meet.",
                False,
                BOUNDS,
            ),
            (
                _within(low - step, low + step),
                "The two bounds tend to one value, so the limit exists.",
                False,
                BOUNDS,
            ),
        ]
    if (low, high) == wrong_range:
        raise Reject("the slip is right")
    middle = (low + high) / 2
    return [
        (_within(low, high), why, True, None),
        (
            _within(*wrong_range),
            "Take the limit of each bound at the point asked for.",
            False,
            COMPARE,
        ),
        (_is(low), "One bound alone does not settle the limit.", False, BOUNDS),
        (_is(middle), "Nothing puts the function halfway between its bounds.", False, BOUNDS),
    ]


def _bound_why(low, high) -> str:
    if low == high:
        return rf"Both bounds tend to \({mathwrite.number(low)}\), so \(f\) does too."
    return (
        rf"The bounds tend to \({mathwrite.number(low)}\) and \({mathwrite.number(high)}\), which "
        "differ, so the squeeze theorem does not fix the limit."
    )


def _bounds(rng: Random) -> Draft:
    """Polynomial bounds at a point that is not 0, meeting or not."""
    a = nonzero(rng, -4, 4)
    level, slope = nonzero(rng, -6, 6), nonzero(rng, -5, 5)
    down, up = rng.choice((1, 2)), rng.choice((1, 2))
    gap = 0 if rng.random() < 0.5 else rng.choice((2, 4, 6))

    def expanded(height: int, bend: int) -> tuple:
        return (bend, slope - 2 * bend * a, height - slope * a + bend * a * a)

    lower, upper = expanded(level, -down), expanded(level + gap, up)
    low, high = Fraction(level), Fraction(level + gap)
    at_zero = (Fraction(lower[2]), Fraction(upper[2]))
    inequality = rf"{poly(*lower)} \le f(x) \le {poly(*upper)}"
    why = _bound_why(low, high)
    return _four(
        _conclusion(low, high, (*at_zero, down + up), why),
        work(why),
        [
            paragraph(GIVEN),
            math(tidy(inequality), display=True),
            math(lim(str(a), "f(x)"), display=True),
            paragraph(CONCLUDE),
        ],
        inequality,
    )


def _far_bounds(rng: Random) -> Draft:
    """Rational bounds at infinity."""
    p, r = nonzero(rng, -7, 7), rng.choice((1, 2, 3))
    q, s = nonzero(rng, -9, 9), rng.randint(1, 9)
    gap = 0 if rng.random() < 0.5 else rng.choice((1, 2, 3))
    top = nonzero(rng, -9, 9)
    low = Fraction(p, r)
    high = low + gap
    # Two bounds with the levels wanted: a lower one of degree 1, an upper one of degree 2.
    under = mathwrite.linear(r, s)
    lower = frac(mathwrite.linear(p, q), under)
    lead = high * r
    if lead.denominator != 1:
        raise Reject("a fraction in the bound")
    upper = frac(mathwrite.polynomial({2: int(lead), 0: top}), mathwrite.polynomial({2: r, 0: s}))
    inequality = rf"{lower} \le f(x) \le {upper}"
    at_low, at_high = Fraction(q, s), Fraction(top, s)
    why = _bound_why(low, high)
    return _four(
        _conclusion(low, high, (at_low, at_high, 1), why),
        work(why),
        [
            paragraph(FAR),
            math(tidy(inequality), display=True),
            math(lim(INF, "f(x)"), display=True),
            paragraph(CONCLUDE),
        ],
        inequality,
    )


def _choose_bounds(rng: Random) -> Draft:
    """The bounds that are true and also meet."""
    c = nonzero(rng, -9, 9)
    size = rng.randint(3, 8)
    m = size * rng.choice((1, -1))
    short = rng.randint(2, size - 1)  # a coefficient too small to hold
    k = rng.randint(2, 9)
    n = rng.choice((1, 2, 2, 4))
    wave = rng.choice(("sin", "cos"))
    power = "|x|" if n == 1 else mathwrite.power("x", n)
    swing = rf"\{wave}\left(\frac{{{k}}}{{x}}\right)"
    body = mathwrite.term(m, "x" if n == 1 else mathwrite.power("x", n)) + swing
    formula = rf"f(x) = {c} {'-' if m < 0 else '+'} {body.lstrip('-')}"

    def pair(width: str) -> dict:
        return paragraph(rf"\({c} - {width} \le f(x) \le {c} + {width}\)")

    # Bounds that never meet are written shorter or longer than the others, at random.
    longer = rng.random() < 0.5

    def apart(coefficient: int) -> dict:
        if not longer:
            return pair(f"{coefficient}")
        width = mathwrite.term(coefficient, power)
        return paragraph(rf"\({c} - {width} - 1 \le f(x) \le {c} + {width} + 1\)")

    rows = [
        (
            pair(mathwrite.term(size, power)),
            "The wave stays between -1 and 1, and both bounds tend to the same value.",
            True,
            None,
        ),
        (
            apart(size),
            "These hold, but they do not meet at 0, so they fix no limit.",
            False,
            BOUNDS,
        ),
        (
            pair(mathwrite.term(short, power)),
            f"These meet, but the added term can be {size} times the size of the power.",
            False,
            FLAT,
        ),
        (
            apart(short),
            rf"These do not meet at 0, and {short} is less than the {size} of the added term.",
            False,
            BOUNDS,
        ),
    ]
    why = (
        rf"Since \(-1 \le \{wave} \le 1\), the added term is at most "
        rf"\({mathwrite.term(size, power)}\) in size, and that goes to 0."
    )
    return _four(
        rows,
        work(why, rf"\lim_{{x \to 0}} f(x) = {c}"),
        [
            paragraph(FORMULA),
            math(tidy(formula), display=True),
            paragraph(CHOOSE),
        ],
        formula,
    )


OSCILLATIONS = {
    "damped_near": "squeezed",
    "damped_far": "squeezed",
    "rescaled_far": "standard",
    "rescaled_near": "standard",
    "bounded": "swings",
    "growing": "grows",
}
SWINGS = "It does not exist: the values keep swinging across a band of fixed width."
GROWS = "It does not exist: the values swing ever wider, without bound."


OTHERWISE = {
    "squeezed": "The term does not die out here.",
    "standard": "That uses sin u over u with u going to 0, which is not what happens here.",
    "swings": "The band is not of fixed width here.",
    "grows": "The values stay bounded here.",
}


def _oscillation(rng: Random) -> Draft:
    """One wave, four fates."""
    c = nonzero(rng, -9, 9)
    m, k = rng.randint(2, 6) * rng.choice((1, -1)), rng.randint(2, 6)
    wave = "sin"
    shape = rng.choice(list(OSCILLATIONS))
    near = rf"\{wave}\left(\frac{{{k}}}{{x}}\right)"
    far = rf"\{wave}({k}x)"
    if shape == "damped_near":
        n = rng.choice((1, 2, 3))
        term, target = rf"{mathwrite.term(m, mathwrite.power('x', n))}{near}", "0"
    elif shape == "damped_far":
        term, target = frac(rf"{m}{far}", rng.choice(("x", "x^{2}"))), INF
    elif shape == "rescaled_far":
        term, target = rf"{mathwrite.term(m, 'x')}{near}", INF
    elif shape == "rescaled_near":
        term, target = frac(rf"{m}{far}", "x"), "0"
    elif shape == "bounded":
        term, target = rf"{m}{near}", "0"
    else:
        term, target = rf"{mathwrite.term(m, 'x')}{far}", INF
    added = c + m * k
    if added == c:
        raise Reject("alike")
    body = (
        rf"\left({c} {'-' if m < 0 else '+'} {term.replace('-', '', 1) if m < 0 else term}\right)"
    )
    kind = OSCILLATIONS[shape]
    said = {
        "squeezed": "The wave is bounded and its factor goes to 0, so the term vanishes.",
        "standard": r"This is \(\frac{\sin u}{u}\) with a number beside it, and \(u \to 0\).",
        "swings": "The angle runs on without end and nothing shrinks the wave.",
        "grows": "The angle runs on without end while its factor grows.",
    }[kind]
    rows = []
    for name, content in (
        ("squeezed", paragraph(rf"It equals \({c}\).")),
        ("standard", paragraph(rf"It equals \({added}\).")),
        ("swings", paragraph(SWINGS)),
        ("grows", paragraph(GROWS)),
    ):
        if name == kind:
            rows.append((content, said, True, None))
        else:
            rows.append((content, f"{OTHERWISE[name]} {said}", False, FLAT))
    return _four(
        rows,
        work(said),
        [math(tidy(lim(target, body)), display=True), paragraph(BEHAVES)],
        target + body,
    )


def _meeting(rng: Random) -> Draft:
    """Bounds that touch at one point only, which has to be found."""
    p = nonzero(rng, -5, 5)
    slope, intercept = nonzero(rng, -5, 5), nonzero(rng, -8, 8)
    bend = rng.choice((1, 1, 2))
    lower = mathwrite.linear(slope, intercept)
    upper = poly(bend, slope - 2 * bend * p, intercept + bend * p * p)
    inequality = rf"{lower} \le f(x) \le {upper}"
    value = slope * p + intercept
    other_point = rng.choice((-p, 0))
    other_value = rng.choice((slope * other_point + intercept, intercept + bend * p * p, -value))
    if other_value == value:
        raise Reject("the slip is right")

    def show(point: int, limit: int) -> dict:
        return paragraph(rf"At \(a = {point}\) the limit of \(f\) is \({limit}\).")

    point_said = "The bounds differ there, so they fix nothing."
    value_said = "Put that point into a bound to get the value."
    rows = [
        (show(p, value), "The bounds differ by a square that is 0 only here.", True, None),
        (show(p, other_value), value_said, False, COMPARE),
        (show(other_point, value), point_said, False, BOUNDS),
        (show(other_point, other_value), f"{point_said} {value_said}", False, BOUNDS),
    ]
    difference = mathwrite.term(bend, rf"({mathwrite.shift('x', p)})^{{2}}")
    why = "The squeeze theorem works where the two bounds are equal."
    return _four(
        rows,
        work(why, rf"\text{{upper}} - \text{{lower}} = {difference}", rf"a = {p}, \quad {value}"),
        [
            paragraph(EVERY),
            math(tidy(inequality), display=True),
            paragraph(MEETS),
        ],
        inequality,
    )


def _bounded_quotient(rng: Random) -> Draft:
    """A difference quotient under a bound of the first or the second order."""
    a, level = nonzero(rng, -6, 6), nonzero(rng, -8, 8)
    size = rng.randint(2, 9)
    order = rng.choice((1, 2))
    inner = mathwrite.shift("x", a)
    bound = rf"{size}\left|{inner}\right|" if order == 1 else rf"{size}({inner})^{{2}}"
    difference = rf"f(x) {'-' if level > 0 else '+'} {abs(level)}"
    inequality = rf"\left|{difference}\right| \le {bound}"
    quotient = frac(difference, inner)
    keyed = order == 2
    half = rng.choice(((0, size), (-size, 0), (-size, 0)))
    value = rng.choice((size, -size))
    why = (
        rf"The quotient is at most \({size}\left|{inner}\right|\) in size, which goes to 0."
        if keyed
        else rf"The quotient is only known to lie between \(-{size}\) and \({size}\)."
    )
    rows = [
        (
            _is(0),
            why if keyed else "The bound on the quotient does not go to 0.",
            keyed,
            None if keyed else BOUNDS,
        ),
        (_is(value), "The bound is a limit on the size, not the value.", False, BOUNDS),
        (
            _within(-size, size),
            "The quotient is squeezed to 0: the limit exists." if keyed else why,
            not keyed,
            BOUNDS if keyed else None,
        ),
        (
            _within(*half),
            "The quotient can take either sign on each side of the point.",
            False,
            FLAT,
        ),
    ]
    return _four(
        rows,
        work(why),
        [
            paragraph(EVERY),
            math(tidy(inequality), display=True),
            math(lim(str(a), tidy(quotient)), display=True),
            paragraph(CONCLUDE),
        ],
        inequality,
    )


# -- the solver of t2 ---------------------------------------------------------


def _points_near(target, k: int) -> list:
    """40 uneven points at the scale 10^k from the target."""
    roots = [mpmath.sqrt(n) for n in range(2, 22)]
    if mpmath.isinf(target):
        side = 1 if target > 0 else -1
        return [side * (r + shift) * mpmath.mpf(10) ** k for r in roots for shift in (0, mpmath.pi)]
    return [target + side * r * mpmath.mpf(10) ** -k for r in roots for side in (1, -1)]


def _fate(function, target) -> tuple:
    """("value", v), ("swings",) or ("grows",) as the values near the target behave."""
    with mpmath.workdps(200):
        first = [function(x) for x in _points_near(target, 30)]
        second = [function(x) for x in _points_near(target, 45)]
        if max(map(abs, second)) > 10**6 * max(1, max(map(abs, first))):
            return ("grows",)
        spread = max(second) - min(second)
        if spread < mpmath.mpf(10) ** -12:
            return ("value", second[0])
        if spread > mpmath.mpf(1):
            return ("swings",)
    raise ValueError("behavior this cannot judge")


def _number(tex: str):
    return mathread.read_expr(tex)()


def _claim(text: str) -> tuple:
    """("is", v) or ("in", low, high) as an option states it."""
    found = re.fullmatch(r"It must equal \\\((.*)\\\)\.", text)
    if found:
        return ("is", _number(found[1]))
    found = match(r"It need not exist\. If it does, it lies in \\\(\[(.*), (.*)\]\\\)\.", text)
    return ("in", _number(found[1]), _number(found[2]))


def _matching(q: Printed, truth: tuple) -> list[str]:
    right = []
    for identifier, content in q.options:
        claim = _claim(plain_text(content))
        if claim[0] == truth[0] and all(mathread.close(x, y) for x, y in zip(claim[1:], truth[1:])):
            right.append(identifier)
    return right


def _squeeze(q: Printed) -> list[str]:
    intro = plain_text([q.stem[0]])
    if intro not in (GIVEN, FAR):
        raise ValueError("an introduction this does not know")
    inequality, asked = formulas(q.stem[1:-1])
    lower, middle, upper = (part.strip() for part in inequality.split(r"\le "))
    target, side, body = read_limit(asked)
    if middle != "f(x)" or body != "f(x)" or side:
        raise ValueError("a form this does not know")
    ends = []
    for tex in (lower, upper):
        expr = mathread.read_expr(tex)
        kind, *value = limit_of(lambda x, expr=expr: expr(x=x), target)
        if kind != "value":
            raise ValueError("a bound without a limit")
        ends.append(value[0])
    low, high = ends
    truth = ("is", low) if mathread.close(low, high) else ("in", low, high)
    return _matching(q, truth)


def _quotient_range(q: Printed) -> list[str]:
    inequality, asked = formulas(q.stem[1:-1])
    target, _, body = read_limit(asked)
    found = match(r"\\left\|f\(x\) ([+-]) (\d+)\\right\| \\le (.*)", inequality)
    level = -_number(found[2]) if found[1] == "+" else _number(found[2])
    bound = mathread.read_expr(found[3])
    a = target
    under = match(r"\\frac\{f\(x\) [+-] \d+\}\{(.*)\}", body)[1]
    if not mathread.close(mathread.read_expr(under)(x=a), 0):
        raise ValueError("the bottom does not vanish where the limit is taken")

    def functions():
        yield lambda x: level + bound(x=x)
        yield lambda x: level - bound(x=x)
        sign = mpmath.sign
        yield lambda x: level + sign(x - a) * bound(x=x)
        yield lambda x: level - sign(x - a) * bound(x=x)
        yield lambda x: level + mpmath.sin(1 / (x - a)) * bound(x=x)

    with mpmath.workdps(200):
        seen = []
        for function in functions():
            seen += [_quotient_value(body, function, x) for x in _points_near(a, 45)]
        low, high = min(seen), max(seen)
        if high - low < mpmath.mpf(10) ** -12:
            return _matching(q, ("is", low))
        return _matching(q, ("in", mpmath.nint(low), mpmath.nint(high)))


def _quotient_value(body: str, function, x):
    """The printed quotient with f(x) standing for the function."""
    found = match(r"\\frac\{f\(x\) ([+-]) (\d+)\}\{(.*)\}", body)
    level = -_number(found[2]) if found[1] == "+" else _number(found[2])
    return (function(x) - level) / mathread.read_expr(found[3])(x=x)


def _solve_t2(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    if question == CONCLUDE:
        if plain_text([q.stem[0]]) == EVERY:
            return _quotient_range(q)
        return _squeeze(q)
    if question == BEHAVES:
        (asked,) = formulas(q.stem[:-1])
        target, side, body = read_limit(asked)
        expr = mathread.read_expr(body)
        fate = _fate(lambda x: expr(x=x), target)
        right = []
        for identifier, content in q.options:
            text = plain_text(content)
            found = re.fullmatch(r"It equals \\\((.*)\\\)\.", text)
            if found:
                if fate[0] == "value" and abs(fate[1] - _number(found[1])) < mpmath.mpf(10) ** -12:
                    right.append(identifier)
            elif (text, fate[0]) in ((SWINGS, "swings"), (GROWS, "grows")):
                right.append(identifier)
            elif text not in (SWINGS, GROWS):
                raise ValueError("an option this does not know")
        return right
    if question == CHOOSE:
        if plain_text([q.stem[0]]) != FORMULA:
            raise ValueError("an introduction this does not know")
        _, _, expr = mathread.read_function(formulas([q.stem[1]])[0])
        right = []
        with mpmath.workdps(60):
            points = [s * mpmath.sqrt(n) / 9 for n in range(1, 60) for s in (1, -1)]
            tiny = mpmath.mpf(10) ** -25
            for identifier, content in q.options:
                found = match(r"\\\((.*) \\le f\(x\) \\le (.*)\\\)", plain_text(content))
                low, high = (mathread.read_expr(tex) for tex in found.groups())
                fits = all(
                    low(x=x) - tiny <= expr(x=x) <= high(x=x) + tiny for x in points if abs(x) < 1
                )
                meets = abs(high(x=tiny) - low(x=tiny)) < mpmath.mpf(10) ** -20
                if fits and meets:
                    right.append(identifier)
        return right
    if question == MEETS:
        if plain_text([q.stem[0]]) != EVERY:
            raise ValueError("an introduction this does not know")
        (inequality,) = formulas(q.stem[1:-1])
        lower, _, upper = (part.strip() for part in inequality.split(r"\le "))
        low, high = mathread.read_expr(lower), mathread.read_expr(upper)
        touching = [a for a in range(-20, 21) if mathread.close(low(x=a), high(x=a))]
        right = []
        for identifier, content in q.options:
            found = match(
                r"At \\\(a = (.*)\\\) the limit of \\\(f\\\) is \\\((.*)\\\)\.",
                plain_text(content),
            )
            a, value = (_number(tex) for tex in found.groups())
            if any(mathread.close(a, t) for t in touching) and mathread.close(value, low(x=a)):
                right.append(identifier)
        return right
    raise ValueError("a question this does not know")


def _solve_t1(q: Printed) -> mpmath.mpf:
    if plain_text([q.stem[-1]]) != VALUE:
        raise ValueError("a question this does not know")
    return solve_value(q)


FAMILIES = {
    "t1": {
        "easy": (_single, _sum),
        "medium": (_cosine, _powers),
        "hard": (_shifted, _cosine_difference, _with_squeezed),
    },
    "t2": {
        "easy": (_bounds, _choose_bounds),
        "medium": (_oscillation, _far_bounds),
        "hard": (_meeting, _bounded_quotient),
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
        est_seconds={"easy": 40, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 50, "medium": 70, "hard": 100},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _s01(q) -> str:
    bound = match(
        r"The function \\\(g\\\) satisfies \\\(\|g\(x\)\| \\le (\d+)\\\) for all real \\\(x\\\)\.",
        plain_text([q.stem[0]]),
    )
    bound = int(bound[1])
    match(r"What is the value of this limit\?", plain_text([q.stem[-1]]))
    target, _, body = read_limit(formulas([q.stem[1]])[0])
    found = match(r"\\frac\{x\^\{2\} g\(x\) \+ (\d+)\}\{1 \+ \\cos x\}", body)
    seen = set()
    with mpmath.workdps(60):
        x = target + mpmath.mpf(10) ** -30
        for g in (-bound, bound, bound * mpmath.sin(1 / x)):
            seen.add(int(mpmath.nint((x**2 * g + int(found[1])) / (1 + mpmath.cos(x)))))
    (value,) = seen
    return str(value)


def _s03(q) -> str:
    match(r"What is the value of this limit\?", plain_text([q.stem[-1]]))
    target, _, body = read_limit(formulas(q.stem[:-1])[0])
    with mpmath.workdps(200):
        value = mathread.read_expr(body)(x=target + mpmath.mpf(10) ** -30)
        return str(Fraction(float(value)).limit_denominator(100))


def _s05(q) -> str:
    match(
        r"For what positive number \\\(k\\\) does this limit equal \\\((\d+)\\\)\?",
        plain_text([q.stem[-1]]),
    )
    wanted = int(match(r".*?\\\((\d+)\\\)\?", plain_text([q.stem[-1]]))[1])
    target, _, body = read_limit(formulas(q.stem[:-1])[0])
    expr = mathread.read_expr(body)
    with mpmath.workdps(100):
        x = target + mpmath.mpf(10) ** -25
        (k,) = [
            k
            for k in range(1, 40)
            if mathread.close(mpmath.nint(expr(x=x, k=k) * 100) / 100, wanted)
        ]
    return str(k)


CHECKS = {"s01": _s01, "s03": _s03, "s05": _s05}
