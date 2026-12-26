r"""Unit 10 alternating series error bound.

A key is a whole number or a decimal of at most four places, or it is picked among expressions
left unworked. ``t1`` is typed: the bound after N terms (easy); the least number of terms that
brings the bound below a tolerance (medium); the least degree of a Maclaurin polynomial that does,
or the bound at a decimal x (hard). ``t2`` is a choice: which way the partial sum misses and by at
most how much (easy); the least of four numbers of terms that will do, or which series the bound
may be used on (medium); the expression that bounds the error of a Maclaurin polynomial, or which
way it misses as well (hard).

``draw`` takes the first term left out from the rule of the series. The solvers work each term from
the printed series, add partial sums, and take Maclaurin coefficients from the printed function by
numerical differentiation.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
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
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import decimal, frac, typed, work
from apcy.trainer.templates.bc._u10 import (
    apart,
    asked,
    body_of,
    exact_term,
    named,
    read_named,
    read_series,
    real_term,
    series,
    settle,
    templates,
    when_asked,
)

SKILL = "bc-u10-alt-error"

TERM = "term-used"
NEEDS = "hypotheses"
SIDE = "direction"

BOUND_Q = re.compile(
    r"The sum of the first (\d+) terms is used for the sum of this series\. What bound does the "
    r"alternating series error bound give for the error\?"
)
TERMS_Q = re.compile(
    r"What is the least number of terms for which the alternating series error bound is less "
    r"than \\\((.*)\\\)\?"
)
DEGREE_Q = re.compile(
    r"The Maclaurin polynomial of degree \\\(n\\\) for \\\(f\\\) is used at \\\(x = (.*)\\\)\. "
    r"What is the least \\\(n\\\) for which the alternating series error bound is less than "
    r"\\\((.*)\\\)\?"
)
AT_Q = re.compile(
    r"The Maclaurin polynomial of degree (\d+) for \\\(f\\\) is used at \\\(x = (.*)\\\)\. What "
    r"bound does the alternating series error bound give for the error\?"
)
SIDE_Q = re.compile(
    r"Let \\\(S\\\) be the sum of this series\. The sum of its first (\d+) terms is used for "
    r"\\\(S\\\)\. Which statement does the alternating series error bound give\?"
)
LEAST_Q = re.compile(
    r"Which is the least of these numbers of terms for which the alternating series error bound "
    r"is less than \\\((.*)\\\)\?"
)
APPLIES_Q = (
    "For which of these series does the alternating series error bound apply to every partial sum?"
)
EXPRESSION_Q = re.compile(
    r"The Maclaurin polynomial of degree (\d+) for \\\(f\\\) is used at \\\(x = (.*)\\\)\. Which "
    r"expression is the alternating series error bound for the error\?"
)
MISS_Q = re.compile(
    r"Let \\\(P\\\) be the value at \\\(x = (.*)\\\) of the Maclaurin polynomial of degree "
    r"(\d+) for \\\(f\\\)\. Which statement does the alternating series error bound give\?"
)


# Why a bound beside the right one is not the one that the error bound gives.
LAST_USED = "That is the size of the last term used. The first term left out gives a smaller bound."
TOO_FAR = "That is one term too far. The first term left out is larger, and the error may be too."


def _alternating(rest: str, plus_first: bool = True) -> str:
    return (r"(-1)^{n+1} " if plus_first else r"(-1)^{n} ") + rest


def _value(value: Fraction) -> str:
    """A tolerance or a point as it is printed: a decimal where that is short."""
    if (value * 10000).denominator == 1 and abs(value) < 100:  # six digits, all kept
        return decimal(value)
    return mathwrite.number(value)


# -- the sizes of a series ----------------------------------------------------


def _family(rng: Random, factorials: bool) -> tuple[str, Callable[[int], Fraction], str]:
    """A size b_n that falls to 0, as it is printed and as a function, with a name of it."""
    k = rng.choice((1, 1, 2, 3, 4, 5, 6, 8, 10, 12))
    if factorials:
        look = rng.choice(("factorial", "power-base", "n-base"))
        if look == "factorial":
            return (
                frac(str(k), "n!"),
                lambda n: Fraction(k, factorial(n)),
                f"f {k}",
            )
        base = rng.choice((2, 4, 5, 10))
        if gcd(k, base) > 1:
            raise Reject("reduces")
        if look == "power-base":
            return frac(str(k), f"{base}^{{n}}"), lambda n: Fraction(k, base**n), f"g {k} {base}"
        return (
            frac(str(k), rf"n \cdot {base}^{{n}}"),
            lambda n: Fraction(k, n * base**n),
            f"h {k} {base}",
        )
    look = rng.choice(("square", "cube", "linear", "square-plus"))
    c = rng.randint(1, 30)
    if look == "square":
        return frac(str(k), "n^{2}"), lambda n: Fraction(k, n * n), f"s {k}"
    if look == "cube":
        return frac(str(k), "n^{3}"), lambda n: Fraction(k, n**3), f"c {k}"
    if look == "linear":
        a = rng.choice((1, 2, 3, 4, 5))
        if gcd(k, a, c) > 1:
            raise Reject("reduces")
        return (
            frac(str(k), f"{a if a > 1 else ''}n + {c}"),
            lambda n: Fraction(k, a * n + c),
            (f"l {k} {a} {c}"),
        )
    return frac(str(k), f"n^{{2}} + {c}"), lambda n: Fraction(k, n * n + c), f"p {k} {c}"


# -- t1 easy ----------------------------------------------------------------


def _bound(rng: Random, factorials: bool) -> Draft:
    body, size, name = _family(rng, factorials)
    count = rng.randint(2, 7) if factorials else rng.randint(3, 49)
    key = size(count + 1)
    if (key * 10000).denominator != 1 or key >= 2:
        raise Reject("no short decimal")
    mistakes = [
        (size(count), "That is the last term used. The bound is the first term left out.", TERM),
        (size(count + 2), "That is one term too far.", TERM),
    ]
    series_text = series(_alternating(body))
    return typed(
        [
            math(series_text, display=True),
            f"The sum of the first {count} terms is used for the sum of this series. What bound "
            "does the alternating series error bound give for the error?",
        ],
        key,
        mistakes,
        work(
            "The sizes of the terms decrease to 0 and the signs alternate, so the error is at "
            "most the size of the first term left out.",
            rf"b_{{{count + 1}}} = {decimal(key)}",
        ),
        identity=f"{name} {count}",
    )


def _bound_power(rng: Random) -> Draft:
    return _bound(rng, False)


def _bound_factorial(rng: Random) -> Draft:
    return _bound(rng, True)


# -- t1 medium --------------------------------------------------------------


def _least_count(size, tolerance: Fraction) -> int:
    """The least N with b_{N+1} below the tolerance."""
    return next(count for count in range(1, 100000) if size(count + 1) < tolerance)


def _count(rng: Random, factorials: bool) -> Draft:
    body, size, name = _family(rng, factorials)
    if factorials:
        tolerance = Fraction(1, rng.choice((100, 500, 1000, 5000, 10**4, 10**5, 10**6)))
    else:
        tolerance = Fraction(1, rng.choice((20, 25, 40, 50, 80, 100, 200, 400, 500, 1000)))
    if size(1) < tolerance:
        raise Reject("no terms needed")
    key = _least_count(size, tolerance)
    if not 3 <= key <= (15 if factorials else 200):
        raise Reject("out of range")
    exact = size(key) == tolerance
    mistakes = [
        (key + 1, "That counts the first term left out among the terms used.", TERM),
        (
            key - 1,
            "There the bound equals the tolerance, and it must be below it."
            if exact
            else "There the first term left out is still too large.",
            TERM,
        ),
    ]
    return typed(
        [
            math(series(_alternating(body)), display=True),
            "What is the least number of terms for which the alternating series error bound is "
            rf"less than \({_value(tolerance)}\)?",
        ],
        key,
        [row for row in mistakes if row[0] > 0],
        work(
            "With N terms the bound is the size of term N + 1.",
            rf"b_{{{key + 1}}} < {_value(tolerance)} \le b_{{{key}}}",
        ),
        identity=f"{name} {tolerance}",
    )


def _count_power(rng: Random) -> Draft:
    return _count(rng, False)


def _count_factorial(rng: Random) -> Draft:
    return _count(rng, True)


# -- Maclaurin series with alternating terms ----------------------------------

# For each function: its text, and the degrees and sizes of its terms at x > 0.
MACLAURIN = {
    "cos": (r"\cos x", lambda m: 2 * m, True),
    "sin": (r"\sin x", lambda m: 2 * m + 1, True),
    "exp": (r"e^{-x}", lambda m: m, True),
    "ln": (r"\ln(1 + x)", lambda m: m + 1, False),
    "arctan": (r"\arctan x", lambda m: 2 * m + 1, False),
}


def _size_at(name: str, degree: int, x: Fraction) -> Fraction:
    _, _, factorials = MACLAURIN[name]
    return x**degree / (factorial(degree) if factorials else degree)


def _degrees(name: str) -> list[int]:
    return [MACLAURIN[name][1](m) for m in range(30)]


def _sign_of(name: str, degree: int) -> int:
    """The sign of the term of this degree."""
    if name == "cos":
        return -1 if degree % 4 == 2 else 1
    if name in ("sin", "arctan"):
        return -1 if degree % 4 == 3 else 1
    if name == "exp":
        return -1 if degree % 2 else 1
    return 1 if degree % 2 else -1


POINTS = tuple(Fraction(x) for x in "0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1".split())


# -- t1 hard ----------------------------------------------------------------


def _least_degree(rng: Random) -> Draft:
    name = rng.choice(sorted(MACLAURIN))
    text = MACLAURIN[name][0]
    x = rng.choice(POINTS if MACLAURIN[name][2] else POINTS[:7])
    tolerance = Fraction(1, rng.choice((100, 200, 500, 1000, 2000, 10**4, 10**5)))
    degrees = _degrees(name)
    place = next(i for i, d in enumerate(degrees[1:]) if _size_at(name, d, x) < tolerance)
    # The terms up to degrees[place] are used, and degrees[place + 1] is the first left out.
    key = degrees[place]
    if any(_size_at(name, d, x) == tolerance for d in degrees[1 : place + 2]):
        raise Reject("a bound equal to the tolerance")
    if not 2 <= key <= 9:
        raise Reject("out of range")
    mistakes = [
        (degrees[place + 1], "That is the degree of the first term left out.", TERM),
        (place + 1, "That counts the terms. The question asks for the degree."),
        (degrees[place - 1] if place else 0, "The first term left out is still too large there."),
    ]
    rows, seen = [], {key}
    for row in mistakes:
        if row[0] > 0 and row[0] not in seen:
            rows.append(row)
            seen.add(row[0])
    return typed(
        [
            math(f"f(x) = {text}", display=True),
            rf"The Maclaurin polynomial of degree \(n\) for \(f\) is used at \(x = {_value(x)}\). "
            r"What is the least \(n\) for which the alternating series error bound is less than "
            rf"\({_value(tolerance)}\)?",
        ],
        key,
        rows,
        work(
            "At this x the terms alternate and their sizes decrease, so the bound is the size of "
            "the first term left out.",
            rf"\text{{first term left out: degree }} {degrees[place + 1]}",
        ),
        identity=f"{name} {x} {tolerance}",
    )


def _bound_at(rng: Random) -> Draft:
    name = rng.choice(sorted(MACLAURIN))
    text = MACLAURIN[name][0]
    degrees = _degrees(name)
    place = rng.randint(0, 3)
    degree = degrees[place]
    x = rng.choice(POINTS if MACLAURIN[name][2] else POINTS[:8])
    omitted = degrees[place + 1]
    key = _size_at(name, omitted, x)
    if degree < 1 or (key * 10000).denominator != 1:
        raise Reject("no short decimal")
    mistakes = [
        (_size_at(name, degree, x), "That is the last term used.", TERM),
        (_size_at(name, degrees[place + 2], x), "That is one term too far.", TERM),
        (
            x**omitted / (omitted if MACLAURIN[name][2] else factorial(omitted)),
            "The denominator of this series' terms is different.",
        ),
    ]
    rows = [row for row in mistakes if row[0] != key and row[0] < 100]
    return typed(
        [
            math(f"f(x) = {text}", display=True),
            rf"The Maclaurin polynomial of degree {degree} for \(f\) is used at "
            rf"\(x = {_value(x)}\). What bound does the alternating series error bound give for "
            "the error?",
        ],
        key,
        rows,
        work(
            "The bound is the size of the first term of the series left out.",
            rf"\text{{degree }} {omitted} \text{{ term: }} {decimal(key)}",
        ),
        identity=f"{name} {x} {degree}",
    )


# -- t2 easy ----------------------------------------------------------------


def _side(rng: Random, factorials: bool) -> Draft:
    body, size, name = _family(rng, factorials)
    count = rng.randint(2, 6) if factorials else rng.randint(3, 19)
    plus_first = rng.random() < 0.5
    key = size(count + 1)
    used = rng.random() < 0.5
    other = size(count if used else count + 2)
    if key.denominator > 10**6 or other.denominator > 10**6 or other == key:
        raise Reject("too long")
    # The first term left out, term count + 1, pushes the sum towards it.
    adds = (count % 2 == 0) == plus_first
    word = {True: "less", False: "greater"}
    options = []
    for less in (adds, not adds):
        for value in (key, other):
            right = less == adds and value == key
            trap = None
            if not right:
                trap = SIDE if less != adds else TERM
            options.append(
                Option(
                    paragraph(
                        rf"That sum is {word[less]} than \(S\), by at most "
                        rf"\({mathwrite.number(value)}\)."
                    ),
                    "The first term left out gives both the side and the size."
                    if right
                    else (
                        "The side is the other one: look at the sign of the first term left out."
                        if less != adds
                        else (LAST_USED if used else TOO_FAR)
                    ),
                    right,
                    trap,
                )
            )
    return Draft(
        stem=[
            math(series(_alternating(body, plus_first)), display=True),
            paragraph(
                rf"Let \(S\) be the sum of this series. The sum of its first {count} terms is "
                r"used for \(S\). Which statement does the alternating series error bound give?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                f"Term {count + 1} is the first left out. It is "
                + f"{'positive' if adds else 'negative'}, so the sum so far is "
                + ("below " if adds else "above ")
                + rf"\(S\), and its size is \({mathwrite.number(key)}\)."
            )
        ],
        identity=f"{name} {count} {plus_first} {other}",
    )


def _side_power(rng: Random) -> Draft:
    return _side(rng, False)


def _side_factorial(rng: Random) -> Draft:
    return _side(rng, True)


# -- t2 medium --------------------------------------------------------------


def _least_listed(rng: Random) -> Draft:
    body, size, name = _family(rng, rng.random() < 0.3)
    # Any whole number under 1, so that no count comes up much more often than its neighbors.
    tolerance = Fraction(1, rng.randint(15, 4000))
    if size(1) < tolerance:
        raise Reject("no terms needed")
    key = _least_count(size, tolerance)
    if not 4 <= key <= 200:
        raise Reject("out of range")
    # Numbers in a row, the key at any of the four places but with one below it at least.
    below = rng.choice((1, 2, 3))
    values = [key - i for i in range(below, 0, -1)] + [key + i for i in range(4 - below)]
    options = []
    for value in values:
        if value < key:
            why = "With that many terms the first one left out is still too large."
        else:
            why = (
                "The first term left out is small enough."
                if value == key
                else "That many terms will do, but fewer do as well."
            )
        options.append(Option(math(str(value)), why, value == key, None if value == key else TERM))
    return Draft(
        stem=[
            math(series(_alternating(body)), display=True),
            paragraph(
                "Which is the least of these numbers of terms for which the alternating series "
                rf"error bound is less than \({_value(tolerance)}\)?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "With N terms the bound is the size of term N + 1.",
            rf"b_{{{key + 1}}} < {_value(tolerance)} \le b_{{{key}}}",
        ),
        identity=f"{name} {tolerance} {below}",
    )


def _sized(rng: Random, sort: str) -> str:
    """b_n that falls to 0 steadily, that does not go to 0, or that rises and falls. Each sort has
    long and short writings."""
    c, k = rng.randint(2, 9), rng.randint(2, 7)
    if gcd(k, c) > 1:
        raise Reject("reduces")
    if sort == "falls":
        # The root over n + k rises first when k is above 2c + 1.
        k = min(k, 2 * c + 1)
        return rng.choice(
            (
                frac(str(k), f"n^{{2}} + {c}"),
                frac(str(k), rf"\sqrt{{n + {c}}}"),
                frac(str(k), f"{c}^{{n}}"),
                frac(str(k), f"n + {c}"),
                frac(f"n + {c}", f"n^{{2}} + {k}"),
                frac(rf"\sqrt{{n + {c}}}", f"n + {k}"),
                frac(rf"{c} + (-1)^{{2n}}", "n^{2}"),
                frac(rf"{c} + (-1)^{{2n}}", f"n + {k}"),
                frac(rf"{c} + (-1)^{{2n}}", "n^{3}"),
            )
        )
    if sort == "stays":
        return rng.choice(
            (
                frac(f"n + {c}", f"{k}n + 1"),
                frac(f"{k}n", f"n + {c}"),
                frac(r"\sqrt{n}", rf"\sqrt{{n + {c}}}"),
                frac(f"{c}^{{n}}", f"{c}^{{n}} + {k}"),
                frac(f"{k}n^{{2}}", f"n^{{2}} + {c}"),
            )
        )
    # Over a power of n: over an exponential the swing would not make the sizes rise.
    # With 2 or 3 in the top the first rise comes by n = 4, among the terms a student checks.
    wave = rf"{rng.choice((2, 3))} + (-1)^{{n}}"
    return rng.choice(
        (
            frac(wave, "n^{2}"),
            frac(wave, "n"),
            frac(r"2 + (-1)^{n}", "n^{3}"),
            frac(wave, f"n + {k}"),
            frac(wave, rf"\sqrt{{n + {k}}}"),
            frac(wave, f"n^{{2}} + {k}"),
        )
    )


# Sign factors of one length each: those that alternate and those that do not.
FLIPS = (r"(-1)^{n}", r"(-1)^{n+1}", r"\cos(n \pi)")
STEADY = (r"(-1)^{2n}", r"(-1)^{2n+2}", r"\cos(2n \pi)")


def _which_applies(rng: Random) -> Draft:
    # The key alternates with sizes that fall. Each other series lacks one or the other.
    sorts = [("alternates", "falls")] + [
        rng.choice((("steady", "falls"), ("alternates", "stays"), ("alternates", "rises")))
        for _ in range(3)
    ]
    bodies = []
    for signs, size in sorts:
        factor = rng.choice(FLIPS if signs == "alternates" else STEADY)
        bodies.append(rf"{factor} \cdot {_sized(rng, size)}")
    if len(set(bodies)) != 4:
        raise Reject("a series twice")
    reasons = {
        ("alternates", "falls"): "The signs alternate and the sizes decrease to 0.",
        ("steady", "falls"): "Its signs do not alternate, so the first term left out does not "
        "bound the error.",
        ("alternates", "stays"): "Its sizes do not go to 0, so it has no sum.",
        ("alternates", "rises"): "Its sizes do not decrease steadily.",
    }
    options = [
        Option(named(body), reasons[sort], not place, None if not place else NEEDS)
        for place, (body, sort) in enumerate(zip(bodies, sorts))
    ]
    return Draft(
        stem=[paragraph(APPLIES_Q)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "The bound needs signs that alternate and sizes that decrease to 0. All three "
                "must hold."
            )
        ],
        identity="".join(sorted(bodies)),
    )


# -- t2 hard ----------------------------------------------------------------


def _unworked(x: Fraction, degree: int, factorials: bool) -> str:
    over = f"{degree}!" if factorials else str(degree)
    return rf"\dfrac{{({_value(x)})^{{{degree}}}}}{{{over}}}"


def _maclaurin_case(rng: Random):
    name = rng.choice(sorted(MACLAURIN))
    degrees = _degrees(name)
    place = rng.randint(1, 5)
    x = rng.choice(POINTS[:-1])
    degree = degrees[place]
    # Sizes too small to tell apart.
    if x ** degrees[place + 2] / factorial(degrees[place + 2]) < Fraction(1, 10**9):
        raise Reject("too small")
    # Below degree 3 a factorial and its number are equal.
    if degree < 3:
        raise Reject("too low")
    return name, degrees, place, degree, x


def _which_expression(rng: Random) -> Draft:
    name, degrees, place, degree, x = _maclaurin_case(rng)
    text, _, factorials = MACLAURIN[name]
    omitted = degrees[place + 1]
    neighbor = degrees[place] if rng.random() < 0.5 else degrees[place + 2]
    apart([x**at / over for at in (omitted, neighbor) for over in (at, factorial(at))])
    options = []
    for at in (omitted, neighbor):
        for has in (factorials, not factorials):
            right = at == omitted and has == factorials
            trap = None
            if not right:
                trap = TERM if at != omitted else None
            options.append(
                Option(
                    math(_unworked(x, at, has)),
                    "This is the size of the first term left out."
                    if right
                    else (
                        "That is not the first term left out."
                        if at != omitted
                        else "The terms of this series have another denominator."
                    ),
                    right,
                    trap,
                )
            )
    return Draft(
        stem=[
            math(f"f(x) = {text}", display=True),
            paragraph(
                rf"The Maclaurin polynomial of degree {degree} for \(f\) is used at "
                rf"\(x = {_value(x)}\). Which expression is the alternating series error bound "
                "for the error?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "Write the series far enough to see the first term left out.",
            rf"\text{{degree }} {omitted}: \quad {_unworked(x, omitted, factorials)}",
        ),
        identity=f"{name} {degree} {x} {neighbor}",
    )


def _which_miss(rng: Random) -> Draft:
    name, degrees, place, degree, x = _maclaurin_case(rng)
    text, _, factorials = MACLAURIN[name]
    omitted = degrees[place + 1]
    neighbor = degrees[place] if rng.random() < 0.5 else degrees[place + 2]
    adds = _sign_of(name, omitted) > 0
    word = {True: "less", False: "greater"}
    options = []
    for less in (adds, not adds):
        for at in (omitted, neighbor):
            right = less == adds and at == omitted
            trap = None
            if not right:
                trap = SIDE if less != adds else TERM
            options.append(
                Option(
                    paragraph(
                        rf"\(P\) is {word[less]} than \(f({_value(x)})\), by at most "
                        rf"\({_unworked(x, at, factorials)}\)."
                    ),
                    "The first term left out gives both the side and the size."
                    if right
                    else (
                        "The side is the other one: look at the sign of the first term left out."
                        if less != adds
                        else (LAST_USED if neighbor < omitted else TOO_FAR)
                    ),
                    right,
                    trap,
                )
            )
    return Draft(
        stem=[
            math(f"f(x) = {text}", display=True),
            paragraph(
                rf"Let \(P\) be the value at \(x = {_value(x)}\) of the Maclaurin polynomial of "
                rf"degree {degree} for \(f\). Which statement does the alternating series error "
                "bound give?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "The first term left out has the sign of the error and bounds its size. Here it is "
            + ("positive." if adds else "negative."),
            rf"\text{{first left out: }} {'' if adds else '-'}{_unworked(x, omitted, factorials)}",
        ),
        identity=f"{name} {degree} {x} {neighbor}",
    )


# -- solvers ------------------------------------------------------------------


def _displayed(q: Printed) -> str:
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _sizes(q: Printed) -> tuple[Callable[[int], Fraction], Callable[[int], Fraction]]:
    """The terms of the printed series and their sizes."""
    first, body = read_series(_displayed(q))
    if first != 1:
        raise ValueError("another first index")
    term = exact_term(body)
    return term, lambda n: abs(term(n))


def _number(tex: str) -> Fraction:
    return mathread.read_expr(tex).exact()


def _coefficients(q: Printed, highest: int) -> list:
    """The Maclaurin coefficients of the printed function, by numerical differentiation."""
    function = mathread.read_expr(_displayed(q).removeprefix("f(x) = "))
    with mpmath.workdps(60):
        return mpmath.taylor(lambda x: function(x=x), 0, highest)


def _left_out(coefficients: list, degree: int) -> int:
    """The degree of the first term that is not zero above this degree."""
    return next(
        d
        for d in range(degree + 1, len(coefficients))
        if abs(coefficients[d]) > mpmath.mpf("1e-30")
    )


def _rounded(value, places: int = 10) -> Fraction:
    return Fraction(mpmath.nstr(value, 40)).limit_denominator(10**places)


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    if found := BOUND_Q.fullmatch(question):
        _, size = _sizes(q)
        return size(int(found[1]) + 1)
    if found := TERMS_Q.fullmatch(question):
        _, size = _sizes(q)
        tolerance = _number(found[1])
        return Fraction(next(n for n in range(1, 2000) if size(n + 1) < tolerance))
    # Refused before the expansion, which takes minutes for a formula it was not meant for.
    if not (DEGREE_Q.fullmatch(question) or AT_Q.fullmatch(question)):
        raise ValueError("a question this does not know")
    with mpmath.workdps(60):
        coefficients = _coefficients(q, 16)
        if found := DEGREE_Q.fullmatch(question):
            x, tolerance = _number(found[1]), _number(found[2])
            point = mpmath.mpf(x.numerator) / x.denominator
            for degree in range(1, 14):
                omitted = _left_out(coefficients, degree)
                if abs(coefficients[omitted]) * point**omitted < (
                    mpmath.mpf(tolerance.numerator) / tolerance.denominator
                ):
                    return Fraction(degree)
            raise ValueError("no degree in reach")
        if found := AT_Q.fullmatch(question):
            x = _number(found[2])
            omitted = _left_out(coefficients, int(found[1]))
            point = mpmath.mpf(x.numerator) / x.denominator
            return _rounded(abs(coefficients[omitted]) * point**omitted)
    raise ValueError("a question this does not know")


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    if question == APPLIES_Q:
        found = []
        for identifier, content in q.options:
            first, body = read_named(content)
            term = real_term(body)
            with mpmath.workdps(120):
                signs = all(term(n) * term(n + 1) < 0 for n in range(first, 40))
                falls = all(abs(term(n + 1)) < abs(term(n)) for n in range(first, 40))
            if signs and falls and settle(real_term(body), first) != "diverges":
                found.append(identifier)
        return found
    if hit := LEAST_Q.fullmatch(question):
        _, size = _sizes(q)
        tolerance = _number(hit[1])
        counts = {i: int(block["tex"]) for i, (block,) in q.options}
        enough = [i for i, count in counts.items() if size(count + 1) < tolerance]
        return [min(enough, key=counts.get)]
    if hit := SIDE_Q.fullmatch(question):
        term, size = _sizes(q)
        count = int(hit[1])
        partial = sum(term(n) for n in range(1, count + 1))
        with mpmath.workdps(40):
            first, body = read_series(_displayed(q))
            total = mpmath.nsum(lambda n: real_term(body)(int(n)), [first, mpmath.inf], method="a")
            below = mpmath.mpf(partial.numerator) / partial.denominator < total
        found = []
        for identifier, content in q.options:
            said = re.fullmatch(
                r"That sum is (less|greater) than \\\(S\\\), by at most \\\((.*)\\\)\.",
                plain_text(content),
            )
            if (said[1] == "less") == below and _number(said[2]) == size(count + 1):
                found.append(identifier)
        return found
    if not (EXPRESSION_Q.fullmatch(question) or MISS_Q.fullmatch(question)):
        raise ValueError("a question this does not know")
    with mpmath.workdps(60):
        coefficients = _coefficients(q, 16)
        if hit := EXPRESSION_Q.fullmatch(question):
            x = _number(hit[2])
            omitted = _left_out(coefficients, int(hit[1]))
            size = abs(coefficients[omitted]) * (mpmath.mpf(x.numerator) / x.denominator) ** omitted
            return [
                identifier
                for identifier, (block,) in q.options
                if abs(mathread.read_expr(block["tex"])() - size) < size * mpmath.mpf("1e-9")
            ]
        hit = MISS_Q.fullmatch(question)
        x = _number(hit[1])
        point = mpmath.mpf(x.numerator) / x.denominator
        degree = int(hit[2])
        function = mathread.read_expr(_displayed(q).removeprefix("f(x) = "))
        value = sum(coefficients[d] * point**d for d in range(degree + 1))
        below = value < function(x=point)
        omitted = _left_out(coefficients, degree)
        size = abs(coefficients[omitted]) * point**omitted
        found = []
        for identifier, content in q.options:
            said = re.fullmatch(
                r"\\\(P\\\) is (less|greater) than \\\(f\(.*?\)\\\), by at most \\\((.*)\\\)\.",
                plain_text(content),
            )
            bound = mathread.read_expr(said[2])()
            if (said[1] == "less") == below and abs(bound - size) < size * mpmath.mpf("1e-9"):
                found.append(identifier)
        return found


TYPED = {
    "easy": (_bound_power, _bound_factorial),
    "medium": (_count_power, _count_factorial),
    "hard": (_least_degree, _bound_at),
}
CHOICE = {
    "easy": (_side_power, _side_factorial),
    "medium": (_least_listed, _which_applies),
    "hard": (_which_expression, _which_miss),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 60, "medium": 80, "hard": 120},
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


def _terms(q, x: Fraction):
    """The terms of the Maclaurin series of the printed function at x, and the function."""
    coefficients = _coefficients(q, 16)
    point = mpmath.mpf(x.numerator) / x.denominator
    function = mathread.read_expr(_displayed(q).removeprefix("f(x) = "))
    return [c * point**d for d, c in enumerate(coefficients)], function(x=point)


def _s01(q) -> str:
    said = plain_text(q.stem[:1])
    degree = int(re.search(r"of degree (\d+)", said)[1])
    x = _number(re.search(r"estimate \\\(f\((.*?)\)\\\)", said)[1])
    with mpmath.workdps(60):
        terms, value = _terms(q, x)
        error = abs(value - sum(terms[: degree + 1]))
        alternate = all(a * b < 0 for a, b in zip(terms[:8], terms[1:9]))
        first = abs(terms[degree + 1])
        last = abs(terms[degree])
    return _picked(
        q,
        {
            "The Lagrange bound can be used. The alternating series error bound cannot, since "
            "the terms are all positive.": not alternate and all(t > 0 for t in terms[:9]),
            "The error is at most the first term left out, by the alternating series error "
            "bound.": alternate and error <= first,
            "The error is at most the last term used, by the alternating series error bound.": (
                alternate and error <= last
            ),
            "No bound can be given, since the series of this function does not alternate.": False,
        },
    )


def _s02(q) -> int:
    first, body = read_series(_displayed(q))
    term = exact_term(body)
    limit = _number(re.search(r"bound is less than \\\((.*?)\\\)\?", plain_text(q.stem[:1]))[1])
    with mpmath.workdps(30):
        total = mpmath.nsum(lambda n: real_term(body)(int(n)), [first, mpmath.inf], method="a")
        partial = mpmath.mpf(0)
        for count in range(1, 200):
            partial += real_term(body)(count)
            if partial < total and abs(term(count + 1)) < limit:
                return count
    raise ValueError("no count in reach")


def _s03(q) -> Fraction:
    term = exact_term(read_series(_displayed(q))[1])
    said = plain_text(q.stem[:1])
    count = int(re.search(r"first (\d+) terms", said)[1])
    partial = sum(term(n) for n in range(1, count + 1))
    if _number(re.search(r"is \\\((.*?)\\\)\. By", said)[1]) != partial:
        raise ValueError("the printed partial sum is wrong")
    return min(partial, partial + term(count + 1))


def _s04(q) -> str:
    # Sizes that break each claim: the error of the sum so far against the next size.
    def bounded(term: Callable[[int], Fraction], count: int, limit: Fraction) -> bool:
        partial = sum(term(n) for n in range(1, count + 1))
        return abs(limit - partial) <= abs(term(count + 1))

    def half(n: int) -> Fraction:
        return Fraction((-1) ** (n + 1), 2**n)

    # Sizes 1/100, 1/10, 1/1000, 1/100, ...: under 1 with limit 0, but not decreasing.
    def uneven(n: int) -> Fraction:
        return Fraction((-1) ** (n + 1), 10 ** ((n + 1) // 2 + n % 2))

    total = sum(uneven(n) for n in range(1, 60))
    steady = all(bounded(half, count, Fraction(1, 3)) for count in range(1, 12))
    wild = all(bounded(uneven, count, total) for count in range(1, 12))
    return _picked(
        q,
        {
            "They decrease to 0.": steady,
            "They are all less than 1.": wild,
            "They go to 0, in any order.": wild,
            "They decrease, whatever their limit.": False,
        },
    )


def _s05(q) -> str:
    said = plain_text(q.stem[:1])
    hit = re.search(r"at \\\(x = (.*?)\\\) of the Maclaurin polynomial of degree (\d+)", said)
    x, degree = _number(hit[1]), int(hit[2])
    with mpmath.workdps(60):
        terms, value = _terms(q, x)
        partial = sum(terms[: degree + 1])
        right = []
        for identifier, content in q.options.items():
            claim = re.fullmatch(
                r"\\\(P\\\) is (less|greater) than \\\(f\(.*?\)\\\), by at most \\\((.*)\\\)\.",
                plain_text(content),
            )
            bound = mathread.read_expr(claim[2].replace(r"\dfrac", r"\frac"))()
            below = partial < value
            first = next(abs(t) for t in terms[degree + 1 :] if t)
            if (claim[1] == "less") == below and abs(bound - first) < first * mpmath.mpf("1e-9"):
                right.append(identifier)
    (only,) = right
    return only


def _points(q) -> list[tuple[int, Fraction]]:
    (figure,) = [b for b in q.stem if b["type"] == "figure"]
    return [
        (int(n), Fraction(v))
        for n, v in re.findall(r"\((\d+), (\d+(?:\.\d+|/\d+)?)\)", figure["long_description"])
    ]


def _row(q) -> list[Fraction]:
    (table,) = [b for b in q.stem if b["type"] == "table"]
    return [Fraction(str(v)) for v in table["rows"][0][1:]]


def _headed(q, columns, label: str) -> None:
    """The table counts its columns as the question says and names its row."""
    (table,) = [b for b in q.stem if b["type"] == "table"]
    if table["columns"] != [r"\(n\)", *map(str, columns)] or table["rows"][0][0] != label:
        raise ValueError("another table")


def _by_value(q, fits) -> str:
    (only,) = [i for i, content in q.options.items() if fits(Fraction(content[0]["tex"]))]
    return only


def _s06(q) -> str:
    text = plain_text(q.stem[:1])
    high, low = (Fraction(v) for v in re.findall(r"= (0\.\d+)", text))
    return _by_value(q, lambda value: min(high, low) < value < max(high, low))


def _s07(q) -> Fraction:
    count = int(re.search(r"first (\d+) terms", plain_text(q.stem[:1]))[1])
    (tex,) = formulas(q.stem[1:-1])
    start = int(re.search(r"n=(\d+)", tex)[1])
    term = mathread.read_expr(body_of(tex.replace(f"n={start}", "n=1")))
    return abs(term.exact(n=start + count))


def _s08(q) -> Fraction:
    points = _points(q)
    (figure,) = [b for b in q.stem if b["type"] == "figure"]
    sums = dict(points)
    if [n for n, _ in points] != list(range(1, len(points) + 1)):
        raise ValueError("the points are not numbered in order")
    if f"from 1 to {len(points)}:" not in figure["long_description"]:
        raise ValueError("another count of points")
    jumps = [b - a for (_, a), (_, b) in zip(points, points[1:])]
    if not all(a * b < 0 and abs(b) < abs(a) for a, b in zip(jumps, jumps[1:])):
        raise ValueError("not an alternating series with falling sizes")
    used = int(re.search(r"S_\{(\d+)\}", plain_text(q.stem[-1:]))[1])
    return abs(sums[used + 1] - sums[used])


def _s10(q) -> str:
    """The error itself against the sine is not used: the next term of the series is."""
    limit = Fraction(re.search(r"less than \\\((0\.\d+)\\\)", plain_text(q.stem))[1])
    fit = [
        Fraction(c[0]["tex"])
        for c in q.options.values()
        if Fraction(c[0]["tex"]) ** 5 / 120 < limit
    ]
    return _by_value(q, lambda value: value == max(fit))


def _s11(q) -> Fraction:
    asked_line = plain_text(q.stem[-2:-1])
    at = Fraction(re.search(r"P_\{3\}\((0\.\d+)\)", asked_line)[1])
    if len(set(re.findall(r"0\.\d+", plain_text(q.stem)))) != 1:
        raise ValueError("two different points are named")
    _headed(q, range(5), r"\(f^{(n)}(0)\)")
    values = _row(q)
    order = int(re.search(r"P_\{(\d+)\}", asked_line)[1]) + 1
    return abs(values[order]) * at**order / factorial(order)


def _s12(q) -> Fraction:
    """The third term of the integrand's series, integrated by quadrature."""
    top = mpmath.mpf(re.search(r"int_\{0\}\^\{(0\.\d+)\}", plain_text(q.stem[:1]))[1])
    with mpmath.workdps(30):
        third = mpmath.quad(
            lambda x: mpmath.diff(lambda u: mpmath.exp(-u), 0, 2) / 2 * x**4, [0, top]
        )
        return Fraction(mpmath.nstr(third, 20)).limit_denominator(1000)


def _s13(q) -> Fraction:
    _headed(q, range(1, 7), r"\(b_{n}\)")
    sizes = _row(q)
    start = next(
        n for n in range(len(sizes)) if all(a >= b for a, b in zip(sizes[n:], sizes[n + 1 :]))
    )
    return Fraction(start)


def _s15(q) -> Fraction:
    text = plain_text(q.stem[:1])
    term = mathread.read_expr(body_of(re.search(r"S = (\\sum.*?)\\\)", text)[1]))
    low, high = (int(n) for n in re.findall(r"S_\{(\d+)\}", text))
    if (
        re.findall(r"S_\{(\d+)\}", plain_text(q.stem[1:])) != [str(low), str(high)]
        or high != low + 1
    ):
        raise ValueError("other partial sums are named")
    return abs(term.exact(n=high)) / 2


def _with_alt(alt: str, check: Callable) -> Callable:
    """``check``, refused when the figure says another thing to a screen reader."""

    def read(q):
        if [block["alt"] for block in q.stem if block["type"] == "figure"] != [alt]:
            raise ValueError("another figure")
        return check(q)

    return read


CHECKS = {
    "s01": when_asked(
        r"The Maclaurin polynomial of degree \d+ for \\\(f\\\) is used to estimate "
        r"\\\(f\(.*?\)\\\)\. Which statement about bounding the error is correct\?",
        _s01,
    ),
    "s02": when_asked(
        r"Let \\\(S\\\) be the sum of the series below and \\\(S_\{N\}\\\) the sum of its first "
        r"\\\(N\\\) terms\. What is the least \\\(N\\\) for which \\\(S_\{N\}\\\) is less than "
        r"\\\(S\\\) and the alternating series error bound is less than \\\(.*?\\\)\?",
        _s02,
    ),
    "s03": when_asked(
        r"The sum of the first \d+ terms of the series below is \\\(.*?\\\)\. By the alternating "
        r"series error bound, what is the least value that the sum of the series can have\?",
        _s03,
    ),
    "s04": when_asked(
        r"In \\\(\\sum \(-1\)\^\{n\+1\} b_\{n\}\\\) each \\\(b_\{n\}\\\) is positive\. What must "
        r"be known about the \\\(b_\{n\}\\\) for the first term left out to bound the error\?",
        _s04,
    ),
    "s05": when_asked(
        r"Let \\\(P\\\) be the value at \\\(x = .*?\\\) of the Maclaurin polynomial of degree "
        r"\d+ for \\\(f\\\)\. Which statement does the alternating series error bound give\?",
        _s05,
    ),
    "s06": when_asked(
        r"The sizes of the terms of an alternating series decrease to 0\. Its partial sums include "
        r"\\\(S_\{7\} = 0\.\d+\\\) and \\\(S_\{8\} = 0\.\d+\\\)\.\n"
        r"Which of these could be the sum of the series\?",
        _s06,
    ),
    "s07": when_asked(
        r"The sum of the first \d+ terms of the series below is used for its sum\. What bound "
        r"does the alternating series error bound give for the error\?\n"
        r"Give a fraction or a decimal to three places\.",
        _s07,
    ),
    "s08": when_asked(
        r"The graph shows partial sums of an alternating series whose term sizes decrease to 0\.\n"
        r"\\\(S_\{\d+\}\\\) is used for the sum\. What bound does the alternating series error "
        r"bound give for the error\?",
        _s08,
    ),
    "s10": when_asked(
        r"\\\(\\sin x\\\) is estimated by \\\(x - \\dfrac\{x\^\{3\}\}\{6\}\\\)\. Which is the "
        r"greatest of these values of \\\(x\\\) at which the alternating series error bound is "
        r"less than \\\(0\.\d+\\\)\?",
        _s10,
    ),
    "s11": when_asked(
        r"The table gives the derivatives of \\\(f\\\) at 0\. At \\\(x = 0\.\d+\\\) the "
        r"Maclaurin series of \\\(f\\\) alternates in sign, and the sizes of its terms decrease "
        r"to 0\.\nWhat bound does the alternating series error bound give for the error when "
        r"\\\(P_\{\d+\}\(0\.\d+\)\\\) is used for \\\(f\(0\.\d+\)\\\)\?\n"
        r"Give a fraction or an exact decimal\.",
        _s11,
    ),
    "s12": when_asked(
        r"\\\(\\int_\{0\}\^\{0\.\d+\} e\^\{-x\^\{2\}\} \\, dx\\\) is estimated by integrating "
        r"the first two nonzero terms of the Maclaurin series of \\\(e\^\{-x\^\{2\}\}\\\)\.\n"
        r"What bound does the alternating series error bound give for the error\?\n"
        r"Give a fraction or an exact decimal\.",
        _s12,
    ),
    "s13": when_asked(
        r"The table gives the sizes \\\(b_\{n\}\\\) of the first six terms of "
        r"\\\(\\sum_\{n=1\}\^\{\\infty\} \(-1\)\^\{n\+1\} b_\{n\}\\\)\. After "
        r"\\\(b_\{6\}\\\) the sizes keep decreasing to 0\.\n"
        r"What is the least \\\(N\\\) for which the alternating series error bound gives "
        r"\\\(\|S - S_\{N\}\| \\le b_\{N\+1\}\\\)\?",
        _s13,
    ),
    "s15": when_asked(
        r"For \\\(S = \\sum_\{n=1\}\^\{\\infty\} .*\\\), the number halfway between "
        r"\\\(S_\{\d+\}\\\) and "
        r"\\\(S_\{\d+\}\\\) is used as an estimate\.\n"
        r"Knowing that \\\(S\\\) lies between \\\(S_\{\d+\}\\\) and \\\(S_\{\d+\}\\\), what is "
        r"the least bound for the error of this estimate\?",
        _s15,
    ),
}
CHECKS["s08"] = _with_alt(
    "The first six partial sums of an alternating series, plotted as points.",
    CHECKS["s08"],
)
