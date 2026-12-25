r"""Variants for Calculus BC, ``bc-u5-first-derivative``.

``t1`` is a typed number: where f has a relative maximum or minimum, from f' factored or as a
quadratic (easy); a relative value of a cubic, or how many relative extrema a factored f' gives
(medium); a constant found from one extremum before the other can be placed, or an extremum of
f(x) + mx from f' (hard). ``t2`` is a choice of intervals: f' as a quadratic or a linear factor
times a positive one (easy); f a cubic or x^n e^(±x/k) (medium); f' with a repeated factor or f a
quadratic times e^(±x) (hard).

``draw`` starts from the zeros and factors. ``solve`` reads the printed formula and works by
numbers: it samples the sign of f' (from f by a numeric derivative) on a fine grid, refines each
change of sign by bisection, and accepts an option only where its intervals are exactly the set of
samples with the asked sign. The grid runs from -30 to 30, which holds every zero drawn.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import (
    decimal,
    drawn,
    factor,
    match,
    nonzero,
    poly,
    tidy,
    typed,
    work,
)
from apcy.trainer.templates.bc._u5_u8 import crossings, drawn_curve, when_asked

SKILL = "bc-u5-first-derivative"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ZERO = "zero-not-change"
SIDE = "wrong-side"
READ = "factor-sign"

KINDS = {1: "maximum", -1: "minimum"}
AT = r"At what value of \(x\) does \(f\) have a relative {}?"
RELATIVE_VALUE = r"What is the relative {} value of \(f\)?"
COUNT_EXTREMA = r"How many relative extrema does the graph of \(f\) have?"
ON = r"On which interval or intervals is \(f\) {}?"
DERIVATIVE = r"The derivative of a function \(f\) is \(f'(x) = {}\)."
FUNCTION = r"The function \(f\) is defined by \(f(x) = {}\)."


# -- printing ---------------------------------------------------------------


def _front(c: int) -> str:
    return "" if c == 1 else "-" if c == -1 else str(c)


def _factored(c: int, zeros, powers=None) -> str:
    """c times the factors (x - zero), each to its power, a plain x first."""
    powers = powers or [1] * len(zeros)
    rows = sorted(zip(zeros, powers), key=lambda row: row[0] != 0)
    body = "".join(mathwrite.power(factor(z), p) for z, p in rows)
    return tidy(_front(c) + body)


def _sign(value) -> int:
    return (value > 0) - (value < 0)


def _why_sides(falls_to_rises: bool) -> str:
    if falls_to_rises:
        return r"\(f'\) changes from negative to positive, so \(f\) has a relative minimum."
    return r"\(f'\) changes from positive to negative, so \(f\) has a relative maximum."


def _extremum_slips(zeros: list, key: int, kind: int) -> list:
    """The other zero, the key with its sign turned and the point halfway."""
    (other,) = [z for z in zeros if z != key]
    slips = [
        (
            other,
            rf"At \(x = {other}\) the sign of \(f'\) changes the other way, so \(f\) has a "
            rf"relative {KINDS[-kind]} there.",
            SIDE,
        ),
        (-key, "This reads the zero of a factor with the wrong sign.", READ),
    ]
    middle = Fraction(sum(zeros), 2)
    slips.append(
        (
            middle,
            r"This is where \(f'\) itself turns around. An extremum of \(f\) needs \(f'\) to "
            "change sign.",
        )
    )
    return slips


def _pair(rng: Random) -> tuple[int, int]:
    a, b = rng.sample(range(-7, 8), 2)
    if a == -b or not a or not b:
        raise Reject("a zero and its negative, or zero")
    return min(a, b), max(a, b)


# -- t1 easy ------------------------------------------------------------------


def _from_factors(rng: Random) -> Draft:
    a, b = _pair(rng)
    c = rng.choice((1, 2, 3, -1, -2, -3))
    kind = rng.choice((1, -1))  # 1 asks for the maximum
    # f' changes from + to - at the smaller zero when c > 0
    key = (a if kind == 1 else b) if c > 0 else (b if kind == 1 else a)
    shown = rng.sample((a, b), 2)
    return typed(
        [DERIVATIVE.format(_factored(c, shown)), AT.format(KINDS[kind])],
        key,
        _extremum_slips([a, b], key, kind),
        [
            *work(
                rf"\(f'\) is zero at \(x = {a}\) and \(x = {b}\). Test one value on each side.",
                rf"f'({_between(a, b)}) {'<' if c > 0 else '>'} 0",
            ),
            paragraph(rf"At \(x = {key}\), " + _why_sides(kind == -1)),
        ],
        identity=f"factors {a} {b} {c > 0} {kind}",
    )


def _between(a: int, b: int) -> str:
    """The number halfway between two different integers."""
    return decimal(Fraction(a + b, 2))


def _from_quadratic(rng: Random) -> Draft:
    a, b = _pair(rng)
    if abs(a) > 6 or abs(b) > 6 or a + b == 0:
        raise Reject("large numbers")
    c = rng.choice((1, 1, -1))
    kind = rng.choice((1, -1))
    key = (a if kind == 1 else b) if c > 0 else (b if kind == 1 else a)
    printed = poly(c, -c * (a + b), c * a * b)
    factored = _factored(c, (a, b))
    return typed(
        [DERIVATIVE.format(printed), AT.format(KINDS[kind])],
        key,
        _extremum_slips([a, b], key, kind),
        [
            *work(
                r"Factor \(f'\), then check how its sign changes at each zero.",
                rf"f'(x) = {factored}",
                rf"f'({_between(a, b)}) {'<' if c > 0 else '>'} 0",
            ),
            paragraph(rf"At \(x = {key}\), " + _why_sides(kind == -1)),
        ],
    )


# -- t1 medium ----------------------------------------------------------------


def _relative_value(rng: Random) -> Draft:
    a, b = sorted(rng.sample(range(-3, 4), 2))
    if a + b == 0:
        raise Reject("symmetric zeros")
    c = rng.choice((1, -1))
    r = rng.randint(-6, 6)
    kind = rng.choice((1, -1))
    where = (a if kind == 1 else b) if c > 0 else (b if kind == 1 else a)
    elsewhere = b if where == a else a
    coefficients = (2 * c, -3 * c * (a + b), 6 * c * a * b, r)

    def value(x: int) -> int:
        p, q, s, t = coefficients
        return p * x**3 + q * x**2 + s * x + t

    key = value(where)
    if abs(key) > 150:
        raise Reject("a large value")
    mistakes = [
        (where, rf"This is where the relative {KINDS[kind]} is, not its value."),
        (
            value(elsewhere),
            rf"This is the relative {KINDS[-kind]} value, at \(x = {elsewhere}\).",
            SIDE,
        ),
    ]
    if where and value(-where) != key:
        mistakes.append(
            (value(-where), "The zeros of the derivative were read with a wrong sign.", READ)
        )
    if r:
        mistakes.append((key - r, "The constant term of the function was left out."))
    printed = poly(*coefficients)
    return typed(
        [FUNCTION.format(printed), RELATIVE_VALUE.format(KINDS[kind])],
        key,
        mistakes,
        [
            *work(
                r"Find where \(f'\) changes sign, then put that \(x\) into \(f\).",
                rf"f'(x) = {_factored(6 * c, (a, b))}",
                rf"f({where}) = {key}",
            ),
            paragraph(rf"At \(x = {where}\), " + _why_sides(kind == -1)),
        ],
    )


def _how_many(rng: Random) -> Draft:
    wanted = rng.randint(1, 3)  # the relative extrema
    even = rng.choice((1, 1, 2)) if wanted < 3 else 1
    if wanted + even > 4:
        even = 4 - wanted
    zeros = rng.sample(range(-5, 6), wanted + even)
    powers = [1] * wanted + [2] * even
    if rng.random() < 0.4:
        powers[0] = 3
    rows = list(zip(zeros, powers))
    rng.shuffle(rows)
    helper = rng.choice(("", "e^{x}", r"\left(x^{2} + 4\right)", "e^{-x}"))
    body = "".join(mathwrite.power(factor(z), p) for z, p in sorted(rows, key=lambda r: r[0] != 0))
    printed = tidy(body + helper)
    distinct = len(zeros)
    degree = sum(powers)
    squared = [z for z, p in rows if p == 2]
    mistakes = [
        (
            distinct,
            rf"This counts every zero of \(f'\). At \(x = {squared[0]}\) the factor is squared, "
            r"so \(f'\) does not change sign there.",
            ZERO,
        ),
        (
            degree,
            "This counts each factor as often as its power. An extremum needs one change of sign "
            "at one point.",
        ),
        (even, "These are the zeros where the sign does not change.", SIDE),
    ]
    if 3 in powers:
        mistakes.append(
            (
                wanted - 1,
                "This leaves out the zero whose factor is cubed. An odd power does change sign.",
            )
        )
    return typed(
        [DERIVATIVE.format(printed), COUNT_EXTREMA],
        wanted,
        mistakes,
        [
            paragraph(
                r"A relative extremum is where \(f'\) changes sign. An odd power of a factor "
                "changes sign at its zero and an even power does not."
                + (r" The last factor is never zero." if helper else "")
            ),
            paragraph(_odd_zeros([rf"\(x = {z}\)" for z, p in sorted(rows) if p % 2])),
        ],
        identity=f"count {sorted(rows)} {helper}",
    )


def _odd_zeros(words: list[str]) -> str:
    if len(words) == 1:
        return f"Only {words[0]} has an odd power, so the count is 1."
    listed = ", ".join(words[:-1]) + " and " + words[-1]
    return f"The zeros with odd powers are {listed}, so the count is {len(words)}."


# -- t1 hard ------------------------------------------------------------------


def _unknown_constant(rng: Random) -> Draft:
    a, other = rng.sample(range(-4, 5), 2)
    if not a or not other or a + other == 0:
        raise Reject("a zero term")
    lead = rng.choice((1, -1))
    # with a positive leading coefficient the smaller zero is the maximum
    given = 1 if (a < other) == (lead > 0) else -1
    k = -3 * lead * (a + other)
    linear = 6 * lead * a * other
    constant = rng.randint(-7, 7)
    body = mathwrite.signed_sum(
        [
            (2 * lead, "x^{3}"),
            (1, "kx^{2}"),
            (linear, "x"),
            (constant, ""),
        ]
    )
    printed = tidy(body)
    if abs(k) > 24 or abs(linear) > 72 or k in (a, other):
        raise Reject("large numbers, or k is also a place")
    middle = Fraction(a + other, 2)
    mistakes = [
        (k, rf"This is \(k\). The question asks where the relative {KINDS[-given]} is."),
        (
            middle,
            r"This is where \(f'\) turns around, halfway between its two zeros.",
        ),
        (
            -other,
            r"A sign was lost in solving for the other zero of \(f'\).",
            READ,
        ),
        (a, rf"At \(x = {a}\) the function has the relative {KINDS[given]} that was given.", SIDE),
    ]
    return typed(
        [
            rf"The function \(f\) is defined by \(f(x) = {printed}\), where \(k\) is a "
            rf"constant. It has a relative {KINDS[given]} at \(x = {a}\).",
            AT.format(KINDS[-given]),
        ],
        other,
        mistakes,
        [
            *work(
                rf"A relative extremum of a polynomial needs \(f'({a}) = 0\). That fixes "
                r"\(k\).",
                rf"f'(x) = {mathwrite.signed_sum([(6 * lead, 'x^{2}'), (2, 'kx'), (linear, '')])}",
                rf"f'({a}) = 0 \quad \Rightarrow \quad k = {k}",
                rf"f'(x) = {_factored(6 * lead, (a, other))}",
            ),
            paragraph(
                rf"The other zero, \(x = {other}\), is where the relative {KINDS[-given]} is."
            ),
        ],
        identity=f"constant {a} {other} {lead}",
    )


def _shifted(rng: Random) -> Draft:
    total = rng.randint(-4, 8)
    r = rng.randint(-5, 5)
    s = total - r
    p = rng.randint(-5, 5)
    q = total - p
    if len({r, s, p, q}) != 4 or p >= q or r >= s or 0 in (r, s):
        raise Reject("alike")
    m = p * q - r * s
    if abs(m) > 24:
        raise Reject("a large term")
    kind = rng.choice((1, -1))
    key = p if kind == 1 else q
    unshifted = r if kind == 1 else s
    term = mathwrite.term(m, "x")
    joined = f"f(x) - {term[1:]}" if term.startswith("-") else f"f(x) + {term}"
    mistakes = [
        (
            unshifted,
            rf"This is where \(f\) has it. The question is about \(g\), and \(g'(x) = f'(x) "
            rf"{'+' if m > 0 else '-'} {abs(m)}\).",
        ),
        (
            q if kind == 1 else p,
            rf"There \(g'\) changes sign the other way, so \(g\) has a relative {KINDS[-kind]}.",
            SIDE,
        ),
    ]
    # the added term with the wrong sign: f' - m
    disc = (r + s) ** 2 - 4 * (r * s - m)
    if disc > 0 and round(disc**0.5) ** 2 == disc:
        low, high = sorted(
            (Fraction(r + s - round(disc**0.5), 2), Fraction(r + s + round(disc**0.5), 2))
        )
        wrong = low if kind == 1 else high
        mistakes.append(
            (wrong, rf"This takes \(g'\) to be \(f'(x) {'-' if m > 0 else '+'} {abs(m)}\).")
        )
    mistakes.append(
        (-key, r"The zeros of \(g'\) were read with the wrong signs.", READ),
    )
    product = _factored(1, (r, s))
    return typed(
        [
            DERIVATIVE.format(product) + rf" Let \(g(x) = {joined}\).",
            rf"At what value of \(x\) does \(g\) have a relative {KINDS[kind]}?",
        ],
        key,
        mistakes,
        [
            *work(
                r"The sign of \(g'\) decides, not the sign of \(f'\).",
                rf"g'(x) = {product} {'+' if m > 0 else '-'} {abs(m)} = {_factored(1, (p, q))}",
            ),
            paragraph(rf"At \(x = {key}\), " + _why_g(kind)),
        ],
        identity=f"shifted {r} {s} {m} {kind}",
    )


def _why_g(kind: int) -> str:
    before, after = ("positive", "negative") if kind == 1 else ("negative", "positive")
    return rf"\(g'\) changes from {before} to {after}, so \(g\) has a relative {KINDS[kind]}."


# -- t1 -----------------------------------------------------------------------

_T1 = {
    "easy": (_from_factors, _from_quadratic),
    "medium": (_relative_value, _how_many),
    "hard": (_unknown_constant, _shifted),
}


def draw_typed(rng: Random, level: str) -> Draft:
    return drawn(_T1[level], rng, level)


# -- t2: intervals --------------------------------------------------------------


def _span(low, high) -> str:
    left = r"-\infty" if low is None else str(low)
    right = r"\infty" if high is None else str(high)
    return rf"\(({left}, {right})\)"


def _shown(kind: str, a: int, b: int | None = None) -> str:
    """The option of one kind: "inside", "outside" (two pieces), "below" or "above"."""
    if kind == "inside":
        return _span(a, b)
    if kind == "outside":
        return f"{_span(None, a)} and {_span(b, None)}"
    return _span(None, a) if kind == "below" else _span(a, None)


def _sides(
    rng: Random, stem: list, rows: list, explanation: list, identity: str | None = None
) -> Draft:
    """Four interval options ``(shown, feedback, trap)``, the key first."""
    (key, why, _), *rest = rows
    if len({shown for shown, _, _ in rows}) != 4:
        raise Reject("two options alike")
    blocks = [paragraph(block) if isinstance(block, str) else block for block in stem]
    return Draft(
        stem=blocks,
        answer=distract.choices(
            paragraph(key),
            [(paragraph(shown), feedback, trap) for shown, feedback, trap in rest],
            why=why,
            show=lambda content: content,
        ),
        explanation=explanation,
        identity=identity or plain_text(blocks),
    )


def _falls_or_rises(wanted: int) -> tuple[str, str]:
    return ("increasing", "positive") if wanted > 0 else ("decreasing", "negative")


def _quadratic_options(a: int, b: int, inside: bool, wanted: int, shape: str) -> list:
    """The four options where f' is zero at a < b: right or wrong zeros, inside or outside.
    ``inside`` says which holds; ``shape`` words the way the zeros are read wrongly."""
    word, sign = _falls_or_rises(wanted)
    other = "negative" if wanted > 0 else "positive"
    good, bad = ("inside", "outside") if inside else ("outside", "inside")
    key = (
        _shown(good, a, b),
        rf"\(f'\) is {sign} {'between the two zeros' if inside else 'outside the two zeros'}, "
        rf"so \(f\) is {word} there.",
        None,
    )
    wrong_side = (
        _shown(bad, a, b),
        rf"On this set \(f'\) is {other}, so \(f\) is not {word} there.",
        SIDE,
    )
    low, high = -b, -a
    flipped = (_shown(good, low, high), shape, READ)
    both = (
        _shown(bad, low, high),
        shape + " The side was also read the wrong way round.",
        READ,
    )
    return [key, wrong_side, flipped, both]


def _e_quadratic(rng: Random) -> Draft:
    a, b = _pair(rng)
    c = rng.choice((1, 1, 2, 3, -1, -2, -3))
    wanted = rng.choice((1, -1))
    inside = (c > 0) == (wanted < 0)
    printed = _factored(c, rng.sample((a, b), 2))
    word, sign = _falls_or_rises(wanted)
    zero = a if a != 0 else b
    note = (
        rf"The zeros were read with the wrong signs: \({mathwrite.shift('x', zero)}\) is zero "
        rf"at \({zero}\)."
    )
    return _sides(
        rng,
        [DERIVATIVE.format(printed), ON.format(word)],
        _quadratic_options(a, b, inside, wanted, note),
        [
            *work(
                rf"\(f\) is {word} where \(f'\) is {sign}. The zeros of \(f'\) are \({a}\) and "
                rf"\({b}\); test a value between them.",
                rf"f'({_between(a, b)}) {'<' if c > 0 else '>'} 0",
            ),
            paragraph(rf"So \(f'\) is {sign} {'between' if inside else 'outside'} the zeros."),
        ],
        identity=f"quadratic {a} {b} {c > 0} {wanted}",
    )


_POSITIVE = (
    ("e^{x}", "A power of \\(e\\) is never zero and never negative."),
    ("e^{-x}", "A power of \\(e\\) is never zero and never negative."),
    (r"\left(x^{2} + 1\right)", "A square plus a positive number is always positive."),
    (r"\left(x^{2} + 4\right)", "A square plus a positive number is always positive."),
    (r"\left(x^{2} + 9\right)", "A square plus a positive number is always positive."),
)


def _e_linear(rng: Random) -> Draft:
    a = nonzero(rng, -8, 8)
    helper, never = rng.choice(_POSITIVE)
    reversed_ = a > 0 and rng.random() < 0.5
    first = rf"\left({a} - x\right)" if reversed_ else factor(a)
    printed = tidy(first + helper)
    wanted = rng.choice((1, -1))
    slope = -1 if reversed_ else 1  # sign of f' to the right of a
    good = "above" if slope == wanted else "below"
    bad = "below" if good == "above" else "above"
    word, sign = _falls_or_rises(wanted)
    other = "negative" if wanted > 0 else "positive"
    read = rf"The zero of the first factor was read with the wrong sign. It is \(x = {a}\)."
    rows = [
        (
            _shown(good, a),
            rf"\(f'\) is {sign} for every \(x {'>' if good == 'above' else '<'} {a}\).",
            None,
        ),
        (_shown(bad, a), rf"Here \(f'\) is {other}. Test one value in this interval.", SIDE),
        (_shown(good, -a), read, READ),
        (_shown(bad, -a), read + " The side was also read the wrong way round.", READ),
    ]
    return _sides(
        rng,
        [DERIVATIVE.format(printed), ON.format(word)],
        rows,
        [
            paragraph(
                rf"{never} So \(f'\) has the sign of \({_plain(a, reversed_)}\), which is "
                rf"{sign} exactly when \(x {'>' if good == 'above' else '<'} {a}\)."
            ),
        ],
    )


def _plain(a: int, reversed_: bool) -> str:
    return f"{a} - x" if reversed_ else mathwrite.shift("x", a)


def _m_cubic(rng: Random) -> Draft:
    a, b = sorted(rng.sample(range(-5, 6), 2))
    if a + b == 0:
        raise Reject("symmetric zeros")
    c = rng.choice((1, -1))
    r = rng.randint(-8, 8)
    wanted = rng.choice((1, -1))
    inside = (c > 0) == (wanted < 0)
    printed = poly(2 * c, -3 * c * (a + b), 6 * c * a * b, r)
    word, sign = _falls_or_rises(wanted)
    note = r"This factors \(f'\) with the signs reversed."
    return _sides(
        rng,
        [FUNCTION.format(printed), ON.format(word)],
        _quadratic_options(a, b, inside, wanted, note),
        [
            *work(
                rf"\(f\) is {word} where \(f'\) is {sign}. Differentiate and factor.",
                rf"f'(x) = {_factored(6 * c, (a, b))}",
                rf"f'({_between(a, b)}) {'<' if c > 0 else '>'} 0",
            ),
            paragraph(rf"So \(f'\) is {sign} {'between' if inside else 'outside'} the zeros."),
        ],
        identity=f"cubic {a} {b} {c} {wanted}",
    )


def _m_power_exp(rng: Random) -> Draft:
    """f = c x^n e^(-x/k), or e^(x/k): f' = c x^(n-1) e^(..) (n - x/k) or (n + x/k)."""
    n = rng.choice((2, 3, 4, 5))
    k = rng.choice((1, 2, 3))
    decay = rng.random() < 0.5
    c = rng.choice((1, 1, -1, 3))
    wanted = rng.choice((1, -1))
    zero = n * k if decay else -n * k
    over = "x" if k == 1 else rf"\frac{{x}}{{{k}}}"
    exponent = ("-" if decay else "") + over
    printed = tidy(f"{_front(c)}x^{{{n}}}e^{{{exponent}}}")
    word, sign = _falls_or_rises(wanted)
    other = "negative" if wanted > 0 else "positive"
    low, high = sorted((0, zero))
    # the sign of f' for a large x: the exponential is positive, the rest is a polynomial
    lead = c * (-1 if decay else 1)
    far_right = _sign(lead)
    rest = mathwrite.power("x", n - 1)
    factored = (
        rf"f'(x) = {_front(c)}{rest}\left({n} {'-' if decay else '+'} {over}\right)"
        rf"e^{{{exponent}}}"
    )
    if n % 2:  # x^(n-1) is an even power: the sign changes at the other zero alone
        good = "above" if far_right == wanted else "below"
        bad = "below" if good == "above" else "above"
        both_sides = "inside" if (lead * wanted) < 0 else "outside"
        missed = "outside" if both_sides == "inside" else "inside"
        rows = [
            (
                _shown(good, zero),
                rf"\(f'\) changes sign only at \(x = {zero}\), since \({rest}\) is never "
                "negative.",
                None,
            ),
            (_shown(bad, zero), rf"Here \(f'\) is {other}. Test one value.", SIDE),
            (
                _shown(both_sides, low, high),
                rf"This treats \({rest}\) as changing sign at 0. An even power does not.",
                ZERO,
            ),
            (
                _shown(missed, low, high),
                rf"This treats \({rest}\) as changing sign at 0, and reads the sides the wrong "
                "way round.",
                ZERO,
            ),
        ]
    else:  # x^(n-1) is an odd power: two zeros with a change of sign
        inside = (lead * wanted) < 0
        good, bad = ("inside", "outside") if inside else ("outside", "inside")
        dropped = "above" if far_right == wanted else "below"
        turned = "below" if dropped == "above" else "above"
        rows = [
            (
                _shown(good, low, high),
                rf"\(f'\) changes sign at 0 and at \({zero}\), and is {sign} on this set.",
                None,
            ),
            (
                _shown(bad, low, high),
                rf"Here \(f'\) is {other}. Test one value in each piece.",
                SIDE,
            ),
            (
                _shown(dropped, zero),
                rf"This loses the factor \({rest}\), which also changes sign, at 0.",
                None,
            ),
            (
                _shown(turned, zero),
                rf"This loses the factor \({rest}\) and also reads the sides the wrong way "
                "round.",
                None,
            ),
        ]
    return _sides(
        rng,
        [FUNCTION.format(printed), ON.format(word)],
        rows,
        [
            *work(
                r"Use the product rule and take out the common factors. The exponential is "
                "always positive.",
                factored,
            ),
            paragraph(rf"So \(f\) is {word} on {rows[0][0].replace(' and ', ' and on ')}."),
        ],
        identity=f"power {n} {k} {decay} {c > 0} {wanted}",
    )


def _h_repeated(rng: Random) -> Draft:
    """f' = c (x - a)^m (x - b): the sign of a square never changes, that of a cube does."""
    a, b = rng.sample(range(-6, 7), 2)
    if a == -b or not a or not b:
        raise Reject("alike")
    m = rng.choice((2, 3))
    c = rng.choice((1, 1, 2, -1, -2))
    wanted = rng.choice((1, -1))
    word, sign = _falls_or_rises(wanted)
    other = "negative" if wanted > 0 else "positive"
    printed = tidy(_factored(c, (a, b), (m, 1)))
    low, high = sorted((a, b))
    far_right = _sign(c)
    half = "above" if far_right == wanted else "below"
    turned = "below" if half == "above" else "above"
    inside = (c * wanted) < 0  # for a sign like that of c (x - a)(x - b)
    pair, anti = ("inside", "outside") if inside else ("outside", "inside")
    powered = mathwrite.power(factor(a), m)
    if m == 2:
        rows = [
            (
                _shown(half, b),
                rf"\({powered}\) is never negative, so only \({factor(b)}\) changes the sign.",
                None,
            ),
            (_shown(turned, b), rf"Here \(f'\) is {other}. Test one value.", SIDE),
            (
                _shown(pair, low, high),
                rf"This lets \(f'\) change sign at \(x = {a}\). The factor there is squared.",
                ZERO,
            ),
            (
                _shown(anti, low, high),
                rf"This lets \(f'\) change sign at \(x = {a}\), and reads the sides the wrong "
                "way round.",
                ZERO,
            ),
        ]
    else:
        rows = [
            (
                _shown(pair, low, high),
                rf"A cube keeps the sign of \({factor(a)}\), so \(f'\) changes sign at both "
                "zeros.",
                None,
            ),
            (
                _shown(anti, low, high),
                rf"Here \(f'\) is {other}. Test one value in each piece.",
                SIDE,
            ),
            (
                _shown(half, b),
                rf"This treats \({powered}\) as never negative. An odd power changes sign.",
                None,
            ),
            (
                _shown(turned, b),
                rf"This treats \({powered}\) as never negative and reads the sides the wrong way "
                "round.",
                None,
            ),
        ]
    return _sides(
        rng,
        [DERIVATIVE.format(printed), ON.format(word)],
        rows,
        [
            paragraph(
                rf"At \(x = {a}\) the factor is raised to the power {m}, "
                + (
                    r"an even power: \(f'\) keeps its sign there."
                    if m == 2
                    else r"an odd power: \(f'\) changes sign there."
                )
            ),
            paragraph(rf"So \(f\) is {word} on {rows[0][0].replace(' and ', ' and on ')}."),
        ],
        identity=f"repeated {a} {b} {m} {c > 0} {wanted}",
    )


def _h_product(rng: Random) -> Draft:
    """f = (x^2 + px + q) e^(±x), with f' zero at r < s."""
    r, s = sorted(rng.sample(range(-4, 5), 2))
    if r == -s or not r or not s:
        raise Reject("alike")
    up = rng.random() < 0.5
    wanted = rng.choice((1, -1))
    if up:  # f' = e^x (x^2 + (p + 2)x + p + q)
        p = -(r + s) - 2
        q = r * s - p
        inside = wanted < 0
        factored = rf"f'(x) = e^{{x}}{_factored(1, (r, s))}"
    else:  # f' = -e^(-x) (x^2 + (p - 2)x + q - p)
        p = 2 - r - s
        q = r * s + p
        inside = wanted > 0
        factored = rf"f'(x) = -e^{{-x}}{_factored(1, (r, s))}"
    if not p or not q or abs(q) > 30:
        raise Reject("a missing term")
    printed = tidy(
        rf"\left({mathwrite.polynomial({2: 1, 1: p, 0: q})}\right)e^{{{'x' if up else '-x'}}}"
    )
    word, sign = _falls_or_rises(wanted)
    note = r"This factors the second factor of \(f'\) with the signs reversed."
    return _sides(
        rng,
        [FUNCTION.format(printed), ON.format(word)],
        _quadratic_options(r, s, inside, wanted, note),
        [
            *work(
                r"The product rule gives two terms. Take out the exponential, which is always "
                "positive, and factor the rest.",
                factored,
            ),
            paragraph(
                rf"So \(f'\) is {sign} {'between' if inside else 'outside'} the zeros "
                rf"\({r}\) and \({s}\)."
            ),
        ],
    )


_T2 = {
    "easy": (_e_quadratic, _e_linear),
    "medium": (_m_cubic, _m_power_exp),
    "hard": (_h_repeated, _h_product),
}


def draw_intervals(rng: Random, level: str) -> Draft:
    return drawn(_T2[level], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"  # a formula: everything up to the first closing \)
_SLOPE = r"The derivative of a function \\\(f\\\) is \\\(f'\(x\) = " + _TEX + r"\\\)\."
_RULE = r"The function \\\(f\\\) is defined by \\\(f\(x\) = " + _TEX + r"\\\)\."
# Sample points: off every whole and half number, so that no sample is a zero drawn here.
_GRID = tuple(mpmath.mpf(i) / 4 + mpmath.mpf("0.0917") for i in range(-120, 120))


def _slope_of(tex: str, derived: bool):
    """f' as a function of x, from f' or (``derived``) from f by a numeric derivative."""
    expr = mathread.read_expr(tex)
    if not derived:
        return lambda x: expr(x=x)
    return lambda x: mathread.derivative(lambda t: expr(x=t), x)


def _turns(slope) -> list[tuple[mpmath.mpf, int]]:
    """Where the sampled sign changes: (the point, -1 a maximum or 1 a minimum)."""
    signs = [(x, int(mpmath.sign(slope(x)))) for x in _GRID]
    found = []
    for (low, before), (high, after) in zip(signs, signs[1:]):
        if not before or not after:
            raise ValueError("a sample is a zero")
        if before == after:
            continue
        for _ in range(60):
            middle = (low + high) / 2
            value = slope(middle)
            if value == 0:
                low = high = middle
                break
            if (value > 0) == (before > 0):
                low = middle
            else:
                high = middle
        found.append(((low + high) / 2, after))
    return found


def _rounded(value):
    """A point found by bisection, as a fraction with a small bottom."""
    near = Fraction(int(mpmath.nint(value * 2)), 2)
    if abs(value - mpmath.mpf(near.numerator) / near.denominator) > mpmath.mpf("1e-9"):
        raise ValueError("a point that is not a half number")
    return near


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def solve_typed(q: Printed):
    text = plain_text(q.stem[:-1])
    question = plain_text([q.stem[-1]])
    named = re.fullmatch(
        r"At what value of \\\(x\\\) does \\\(f\\\) have a relative (maximum|minimum)\?", question
    )
    value = re.fullmatch(r"What is the relative (maximum|minimum) value of \\\(f\\\)\?", question)
    if found := re.fullmatch(_SLOPE, text):
        slope = _slope_of(found[1], False)
        if named:
            turn = 1 if named[1] == "minimum" else -1
            return _rounded(_only([x for x, after in _turns(slope) if after == turn]))
        match(r"How many relative extrema does the graph of \\\(f\\\) have\?", question)
        return Fraction(len(_turns(slope)))
    if found := re.fullmatch(_RULE, text):
        if value is None:
            raise ValueError("another question")
        slope = _slope_of(found[1], True)
        turn = 1 if value[1] == "minimum" else -1
        where = _only([x for x, after in _turns(slope) if after == turn])
        where = _rounded(where)
        return mathread.read_expr(found[1]).exact(x=where)
    if found := re.fullmatch(
        _RULE[:-2] + r", where \\\(k\\\) is a constant\. It has a relative (maximum|minimum) "
        r"at \\\(x = (-?\d+)\\\)\.",
        text,
    ):
        wanted = match(
            r"At what value of \\\(x\\\) does \\\(f\\\) have a relative (maximum|minimum)\?",
            question,
        )[1]
        expr = mathread.read_expr(found[1])
        given, at = found[2], Fraction(found[3])
        if wanted == given:
            raise ValueError("this asks for the kind that was given")

        def rate(k):
            return mathread.derivative(lambda t: expr(x=t, k=k), at)

        zero, one = rate(0), rate(1)
        k = -zero / (one - zero)
        turns = _turns(lambda x: mathread.derivative(lambda t: expr(x=t, k=k), x))
        here = [(x, after) for x, after in turns if abs(x - mpmath.mpf(at.numerator)) < 1e-9]
        if not here or here[0][1] != (1 if given == "minimum" else -1):
            raise ValueError("no such extremum at the given point")
        turn = 1 if wanted == "minimum" else -1
        return _rounded(_only([x for x, after in turns if after == turn]))
    found = match(_SLOPE + r" Let \\\(g\(x\) = f\(x\) ([+-]) (.*?)\\\)\.", text)
    wanted = match(
        r"At what value of \\\(x\\\) does \\\(g\\\) have a relative (maximum|minimum)\?", question
    )[1]
    slope = _slope_of(found[1], False)
    added = mathread.read_expr(found[3])
    sign = 1 if found[2] == "+" else -1

    def total(x):
        return slope(x) + sign * mathread.derivative(lambda t: added(x=t), x)

    turn = 1 if wanted == "minimum" else -1
    return _rounded(_only([x for x, after in _turns(total) if after == turn]))


_PIECE = r"\\\(\((-\\infty|-?\d+(?:\.\d+)?), (\\infty|-?\d+(?:\.\d+)?)\)\\\)"


def _set(text: str):
    """The test of membership for a union of open intervals as printed."""
    pieces = re.fullmatch(rf"{_PIECE}(?: and {_PIECE})?", text)
    if pieces is None:
        raise ValueError(f"not intervals: {text!r}")
    ends = [e for e in pieces.groups() if e is not None]
    spans = [
        (
            -mpmath.inf if low == r"-\infty" else mpmath.mpf(low),
            mpmath.inf if high == r"\infty" else mpmath.mpf(high),
        )
        for low, high in zip(ends[::2], ends[1::2])
    ]
    return lambda x: any(low < x < high for low, high in spans)


def solve_intervals(q: Printed) -> list[str]:
    text = plain_text(q.stem[:-1])
    wanted = match(
        r"On which interval or intervals is \\\(f\\\) (increasing|decreasing)\?",
        plain_text([q.stem[-1]]),
    )[1]
    if found := re.fullmatch(_SLOPE, text):
        slope = _slope_of(found[1], False)
    else:
        slope = _slope_of(match(_RULE, text)[1], True)
    want = 1 if wanted == "increasing" else -1
    printed = [(identifier, plain_text(content)) for identifier, content in q.options]
    # the grid is coarse, so f' is also read just to each side of every printed end
    ends = {
        mpmath.mpf(end)
        for _, shown in printed
        for piece in re.findall(_PIECE, shown)
        for end in piece
        if "infty" not in end
    }
    near = [end + side for end in sorted(ends) for side in (-0.002, 0.002)]
    truth = [(x, mpmath.sign(slope(x)) == want) for x in (*_GRID, *near)]
    right = []
    for identifier, shown in printed:
        inside = _set(shown)
        if all(inside(x) == holds for x, holds in truth):
            right.append(identifier)
    return right


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_typed,
        solve_typed,
        est_seconds={"easy": 45, "medium": 75, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_intervals,
        solve_intervals,
        est_seconds={"easy": 40, "medium": 75, "hard": 100},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------


def _inside(found: list, low: int, high: int) -> list:
    return [(x, way) for x, way in found if low < x < high]


def _s01(q, found) -> Fraction:
    turns = _inside(crossings(drawn_curve(SKILL, q)), -3, 6)
    return Fraction(_only([x for x, way in turns if way == 1]))


def _s02(q, found) -> str:
    points = drawn_curve(SKILL, q)

    def height(x: float) -> float:
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        raise ValueError("outside the graph")

    samples = [i / 20 + 0.013 for i in range(140)]
    return _only(
        [
            identifier
            for identifier, content in q.options.items()
            if all(_set(plain_text(content))(x) == (height(x) > 0) for x in samples)
        ]
    )


def _s04(q, found) -> Fraction:
    turns = _inside(crossings(drawn_curve(SKILL, q), 1.0), 0, 7)
    return Fraction(_only([x for x, way in turns if way == -1]))


def _s05(q, found) -> str:
    expr = mathread.read_expr(found[1])
    truth = {}
    # the sign on each side of every whole number; the formula is undefined at 0
    for point in range(-9, 10):
        before, after = (mpmath.sign(expr(x=point + side * mpmath.mpf("0.01"))) for side in (-1, 1))
        if before != after:
            truth[point] = "maximum" if before > 0 else "minimum"
    right = []
    for identifier, content in q.options.items():
        text = plain_text(content)
        named = re.findall(r"(maximum|minimum) at \\\(x = (-?\d+)\\\)", text)
        if {int(point): kind for kind, point in named} == truth:
            right.append(identifier)
    return _only(right)


def _s06(q, found) -> str:
    expr = mathread.read_expr(found[1])
    # f falls on a set when it falls across each piece; the point 0 has no value
    samples = [x for x in _GRID if abs(x) > mpmath.mpf("0.05")]
    truth = [(x, mathread.derivative(lambda t: expr(x=t), x) < 0) for x in samples]
    right = []
    for identifier, content in q.options.items():
        inside = _set(plain_text(content))
        pieces = re.findall(r"-?\\infty|-?\d+", plain_text(content))
        joined = any(
            float(low.replace(r"\infty", "inf")) < 0 < float(high.replace(r"\infty", "inf"))
            for low, high in zip(pieces[::2], pieces[1::2])
        )
        if not joined and all(inside(x) == falls for x, falls in truth):
            right.append(identifier)
    return _only(right)


def _s07(q, found) -> int:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    if table["columns"] != ["Interval", r"Sign of \(f'(x)\)"]:
        raise ValueError("another table")
    signs = [row[1] for row in table["rows"]]
    edges = []
    for cell, _ in table["rows"][:-1]:
        edges.append(int(re.findall(r"-?\d+", cell)[-1]))
    return _only(
        [
            edge
            for edge, before, after in zip(edges, signs, signs[1:])
            if (before, after) == ("negative", "positive")
        ]
    )


_SHOWN = r"The function \\\(f\\\) is continuous on \\\(\[-3, 6\]\\\), and the graph of its "

CHECKS = {
    "s01": when_asked(
        (
            _SHOWN + r"derivative is shown\.",
            r"At what value of \\\(x\\\) in the open interval \\\(\(-3, 6\)\\\) does \\\(f\\\) "
            r"have a relative minimum\?",
        ),
        _s01,
    ),
    "s02": when_asked(
        (
            r"A continuous function \\\(f\\\) has this derivative for \\\(0 \\le x \\le 7\\\)\.",
            r"List every interval of this graph's domain on which \\\(f\\\) increases\.",
        ),
        _s02,
    ),
    "s04": when_asked(
        (
            r"The graph shows \\\(f'\\\) for \\\(0 \\le x \\le 7\\\)\. "
            r"Let \\\(h\(x\) = f\(x\) - x\\\)\.",
            r"At what value of \\\(x\\\) in the open interval \\\(\(0, 7\)\\\) does \\\(h\\\) "
            r"have a relative maximum\?",
        ),
        _s04,
    ),
    "s05": when_asked(
        (
            r"The function \\\(f\\\) is continuous for all \\\(x\\\)\. For \\\(x \\ne 0\\\), its "
            r"derivative is \\\(f'\(x\) = (.*)\\\)\.",
            r"Which describes all the relative extrema of \\\(f\\\)\?",
        ),
        _s05,
    ),
    "s06": when_asked(
        (
            r"The function \\\(f\\\) is defined for \\\(x \\ne 0\\\) by \\\(f\(x\) = (.*)\\\)\.",
            r"On which intervals is \\\(f\\\) decreasing\?",
        ),
        _s06,
    ),
    "s07": when_asked(
        (
            r"The function \\\(f\\\) is continuous for all \\\(x\\\)\. The table gives the sign "
            r"of \\\(f'\(x\)\\\) on four intervals, and \\\(f'\(x\) = 0\\\) at \\\(x = -2\\\), "
            r"\\\(x = 1\\\) and \\\(x = 4\\\)\.",
            r"At what value of \\\(x\\\) does \\\(f\\\) have a relative minimum\?",
        ),
        _s07,
    ),
}
