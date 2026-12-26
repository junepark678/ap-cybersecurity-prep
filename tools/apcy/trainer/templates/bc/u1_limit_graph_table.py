"""Limits read from a table: the templates of ``bc-u1-limit-graph-table``; graphs are by hand.

The solvers read only the printed tables and formulas. For each side they evaluate the asked
expression row by row and extend the trend of the two entries nearest the point to the point
itself; values that keep growing manyfold are unbounded. This reads the estimate a table offers,
which is all these questions ask: a table proves no limit.

``_two_combinations`` is marked hard and is medium: it takes more steps, not a harder idea. The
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
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
    table,
)
from apcy.trainer.templates.bc._depth622 import (
    ends,
    graphs,
    option,
    page,
    sides,
)
from apcy.trainer.templates.bc._depth622 import table as read_table
from apcy.trainer.templates.bc._depth622 import (
    value as height_at,
)
from apcy.trainer.templates.bc._shared import (
    INF,
    MINUS_INF,
    NO_SIDES,
    at,
    drawn,
    frac,
    graph_side,
    lim,
    match,
    nonzero,
    says_infinite,
    says_number,
    segments,
    statement,
    typed,
    work,
)

SKILL = "bc-u1-limit-graph-table"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

AT_POINT = "value-not-limit"
ENTRY = "nearest-entry"
WRONG_SIDE = "wrong-side"
LAWS = "limit-laws"

STEPS = (Fraction(1, 10), Fraction(1, 100), Fraction(1, 1000))
HALVES = [Fraction(n, 2) for n in range(-18, 19) if n]
READ = "The table gives values of {} near \\(x = {}\\)."
ESTIMATE = "What is the best estimate of this limit?"
VALUE = "What is the value of this limit?"
VALUE_POINT = "This is \\(f({})\\), the value at the point. The limit looks only at values near it."


def _show(value) -> str:
    """A table entry: up to six decimals, without trailing zeros."""
    value = Fraction(value)
    if (value * 10**6).denominator != 1:
        raise Reject("too many places")
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def _points(a: int) -> list[Fraction]:
    return [a - h for h in STEPS] + [a + h for h in reversed(STEPS)]


def _table(a: int, functions: dict, here: dict | None = None) -> dict:
    """A sideways table of each function at the points around a, and at a if ``here`` has it."""
    points = _points(a)
    if here:
        points.insert(3, Fraction(a))
    columns = [r"\(x\)", *(_show(x) for x in points)]
    rows = []
    for name, function in functions.items():
        cells = [_show(here[name]) if x == a else _show(function(x - a)) for x in points]
        rows.append([rf"\({name}(x)\)", *cells])
    return table(columns, rows)


def _smooth(rng: Random, limit: Fraction):
    """A gentle curve through the limit, as a function of the distance from the point."""
    slope, bend = nonzero(rng, -3, 3), rng.randint(-2, 2)
    return lambda h: limit + slope * h + bend * h * h


# -- t1: typed estimates ----------------------------------------------------


def _estimate(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    key = rng.choice(HALVES)
    f = _smooth(rng, key)
    here = key + nonzero(rng, -4, 4)
    near = f(-STEPS[2])
    mistakes = [
        (here, VALUE_POINT.format(a), AT_POINT),
        (
            near,
            "This is one entry. The values are still moving toward the limit.",
            ENTRY,
        ),
        (f(STEPS[2]), "This is the last entry on the right, not where the entries head.", ENTRY),
    ]
    asked = lim(str(a), "f(x)")
    return typed(
        [
            READ.format(r"\(f\)", a),
            _table(a, {"f": f}, {"f": here}),
            math(asked, display=True),
            ESTIMATE,
        ],
        key,
        mistakes,
        [
            paragraph(
                rf"From both sides the entries close in on \({mathwrite.number(key)}\). The entry "
                rf"at \(x = {a}\) does not count."
            )
        ],
    )


def _laws_sum(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    p, q = nonzero(rng, -8, 8), nonzero(rng, -8, 8)
    k, m = rng.choice((2, 3, 4, 5, -2, -3)), nonzero(rng, -9, 9)
    key = k * p - q + m
    expression = mathwrite.signed_sum([(k, "f(x)"), (-1, "g(x)"), (m, "")])
    mistakes = [
        (k * p - q, rf"The constant \({m}\) has the limit \({m}\): it stays in.", LAWS),
        (k * (p - q) + m, rf"The \({k}\) multiplies \(f\) only.", LAWS),
        (k * p + q + m, r"\(g\) is subtracted.", LAWS),
        (k * p - q + a, rf"A constant keeps its own value. It does not become \({a}\).", LAWS),
    ]
    given = rf"\lim_{{x \to {a}}} f(x) = {p} \qquad \lim_{{x \to {a}}} g(x) = {q}"
    return typed(
        [
            math(given, display=True),
            math(lim(str(a), rf"\left({expression}\right)"), display=True),
            VALUE,
        ],
        key,
        mistakes,
        work(
            "A limit passes through sums and constant multiples.",
            rf"{mathwrite.signed_sum([(k, rf'\left({p}\right)' if p < 0 else str(p))])} - "
            rf"\left({q}\right) + \left({m}\right) = {key}",
        ),
    )


def _laws_quotient(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    p, q = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    if p == q:
        raise Reject("the bottom would be 0")
    shape = rng.choice(("product", "square"))
    if shape == "product":
        top, value, part = "f(x) g(x) + x", p * q + a, "product"
        shown = rf"{bracketed(p)} \cdot {bracketed(q)} + {bracketed(a)}"
        wrong_part = (p + q + a, r"\(f(x) g(x)\) is a product, not a sum.", LAWS)
    else:
        top, value, part = r"\left(f(x)\right)^{2} + x", p * p + a, "square"
        shown = rf"{bracketed(p)}^{{2}} + {bracketed(a)}"
        wrong_part = (2 * p + a, "Squaring is not doubling.", LAWS)
    bottom = "f(x) - g(x)"
    key = Fraction(value, p - q)
    mistakes = [
        (Fraction(value - a, p - q), rf"The \(x\) in the top goes to \({a}\), not to 0.", LAWS),
        (Fraction(value, q - p), r"The bottom is \(f - g\), in that order.", LAWS),
        (Fraction(wrong_part[0], p - q), wrong_part[1], wrong_part[2]),
        (Fraction(value, p + q) if p + q else 0, "The bottom is a difference.", LAWS),
    ]
    given = rf"\lim_{{x \to {a}}} f(x) = {p} \qquad \lim_{{x \to {a}}} g(x) = {q}"
    asked = lim(str(a), frac(top, bottom))
    return typed(
        [math(given, display=True), math(asked, display=True), VALUE],
        key,
        mistakes,
        work(
            f"The bottom does not go to 0, so take the limit of each part, the {part} included.",
            rf"\frac{{{shown}}}{{{p} - {bracketed(q)}}} = {mathwrite.number(key)}",
        ),
    )


def _table_and_law(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    limit = rng.choice(HALVES)
    f = _smooth(rng, limit)
    here = limit + nonzero(rng, -4, 4)
    q = nonzero(rng, -6, 6)
    shape = rng.choice(("sum", "product"))
    if q == 1:
        raise Reject("times 1 is no step")
    if shape == "sum":
        expression, key = "f(x) + 2 g(x)", limit + 2 * q
        combine = lambda v: v + 2 * q  # noqa: E731
    else:
        expression, key = "f(x) g(x)", limit * q
        combine = lambda v: v * q  # noqa: E731
    if combine(here) == key:
        raise Reject("the value would give the key")
    mistakes = [
        (combine(here), VALUE_POINT.format(a), AT_POINT),
        (
            combine(f(-STEPS[2])),
            "This uses the last entry instead of where the entries head.",
            ENTRY,
        ),
        (limit, r"This is the limit of \(f\) alone. The question also uses \(g\).", LAWS),
    ]
    asked = lim(str(a), rf"\left({expression}\right)")
    intro = READ.format(r"\(f\)", a) + rf" Also \(\lim_{{x \to {a}}} g(x) = {q}\)."
    return typed(
        [intro, _table(a, {"f": f}, {"f": here}), math(asked, display=True), ESTIMATE],
        key,
        mistakes,
        [
            paragraph(
                rf"The table puts the limit of \(f\) at \({mathwrite.number(limit)}\). With "
                rf"\(g\), the limit is \({mathwrite.number(key)}\)."
            )
        ],
    )


def _composite(rng: Random) -> Draft:
    a, b = nonzero(rng, -5, 6), nonzero(rng, -5, 6)
    if a == b:
        raise Reject("one point for both tables")
    above = rng.random() < 0.5
    sign = 1 if above else -1
    left, right = rng.sample(HALVES, 2)
    here = rng.choice([v for v in HALVES if v not in (left, right)])
    key = right if above else left
    other = left if above else right
    inner = _table(a, {"g": lambda h: b + sign * abs(h)})
    slope = nonzero(rng, -3, 3)
    outer = _table(b, {"f": lambda h: (right if h > 0 else left) + slope * h}, {"f": here})
    if b in (key,):
        raise Reject("the inner limit would look like the answer")
    mistakes = [
        (
            other,
            rf"\(g(x)\) stays {'above' if above else 'below'} \({b}\), so only that side of "
            r"\(f\) is met.",
            WRONG_SIDE,
        ),
        (
            here,
            rf"This is \(f({b})\). The inner values never equal \({b}\) near the point.",
            AT_POINT,
        ),
        (b, r"This is the limit of \(g\). Now follow it into \(f\).", LAWS),
    ]
    asked = lim(str(a), "f(g(x))")
    return typed(
        [
            READ.format(r"\(g\)", a),
            inner,
            READ.format(r"\(f\)", b),
            outer,
            math(asked, display=True),
            ESTIMATE,
        ],
        key,
        mistakes,
        [
            paragraph(
                rf"Near \(x = {a}\), \(g(x)\) approaches \({b}\) from "
                rf"{'above' if above else 'below'}. So \(f(g(x))\) follows \(f\) on that side, "
                rf"toward \({mathwrite.number(key)}\)."
            )
        ],
    )


def _two_combinations(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    p, q = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    if abs(p) == abs(q):
        raise Reject("a sum or difference of 0")
    s, d = p + q, p - q
    key = p * q
    mistakes = [
        (s * d, r"These are the limits of \(f + g\) and \(f - g\), not of \(f\) and \(g\).", LAWS),
        (s * s - d * d, "Each of the two limits needs a division by 2.", LAWS),
        (Fraction(s * s - d * d, 2), "Only one of the two limits was divided by 2.", LAWS),
        (p, r"This is the limit of \(f\) alone.", LAWS),
        (p + q, "The question asks for the product.", LAWS),
        (-key, "The sign of the second limit was lost in solving.", LAWS),
    ]
    given = (
        rf"\lim_{{x \to {a}}} \left(f(x) + g(x)\right) = {s} \qquad "
        rf"\lim_{{x \to {a}}} \left(f(x) - g(x)\right) = {d}"
    )
    asked = lim(str(a), "f(x) g(x)")
    return typed(
        [
            r"Both \(f\) and \(g\) have limits at the point.",
            math(given, display=True),
            math(asked, display=True),
            VALUE,
        ],
        key,
        mistakes,
        work(
            r"Write \(F\) and \(G\) for the two limits and solve.",
            rf"F + G = {s}, \quad F - G = {d} \quad \Rightarrow \quad F = {p}, \; G = {q}",
            rf"FG = {key}",
        ),
    )


_EASY = (_estimate, _laws_sum)
_MEDIUM = (_laws_quotient, _table_and_law)
_HARD = (_composite, _two_combinations)


def _draw_typed(rng: Random, level: str) -> Draft:
    return drawn({"easy": _EASY, "medium": _MEDIUM, "hard": _HARD}[level], rng, level)


# -- t2: "which of these best describes this limit" -------------------------

SIDE_TEXT = "This is what one side approaches. The other side approaches something else."


def _ask(intro: str, the_table: dict, asked: str, options: list, why: list) -> Draft:
    blocks = [paragraph(intro), the_table, math(asked, display=True)]
    return statement(blocks, options, why, plain_text(blocks))


def _no_sides(right: bool, fb: str, trap: str | None) -> tuple:
    return (paragraph(NO_SIDES), fb, right, trap)


def _one_side_row(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    low, high = rng.sample(HALVES, 2)
    here = rng.choice([v for v in HALVES if v not in (low, high)])
    side = rng.choice((-1, 1))
    slope = nonzero(rng, -2, 2)
    values = _table(a, {"f": lambda h: (low if h < 0 else high) + slope * h}, {"f": here})
    key, other = (low, high) if side < 0 else (high, low)
    word = "left" if side < 0 else "right"
    why = rf"From the {word} the entries close in on \({mathwrite.number(key)}\)."
    options = [
        (says_number(key), why, True, None),
        (
            says_number(other),
            "This is where the entries on the other side head.",
            False,
            WRONG_SIDE,
        ),
        (says_number(here), VALUE_POINT.format(a), False, AT_POINT),
        _no_sides(False, "Only one side is asked for.", WRONG_SIDE),
    ]
    return _ask(
        READ.format(r"\(f\)", a), values, lim(at(a, side), "f(x)"), options, [paragraph(why)]
    )


def _both_sides(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    low = rng.choice(HALVES)
    agree = rng.random() < 0.62
    high = low if agree else rng.choice([v for v in HALVES if v != low])
    spare = rng.choice([v for v in HALVES if v not in (low, high)])
    here = rng.choice([v for v in HALVES if v not in (low, high, spare)])
    slope = nonzero(rng, -2, 2)
    values = _table(a, {"f": lambda h: (low if h < 0 else high) + slope * h}, {"f": here})
    if agree:
        why = rf"Both sides close in on \({mathwrite.number(low)}\)."
        options = [
            (says_number(low), why, True, None),
            (says_number(here), VALUE_POINT.format(a), False, AT_POINT),
            (says_number(spare), "Neither side heads there.", False, ENTRY),
            _no_sides(False, "The entry at the point differs, but the two sides agree.", AT_POINT),
        ]
    else:
        why = (
            rf"The left entries head to \({mathwrite.number(low)}\) and the right ones to "
            rf"\({mathwrite.number(high)}\)."
        )
        options = [
            _no_sides(True, why, None),
            (says_number(low), SIDE_TEXT, False, WRONG_SIDE),
            (says_number(high), SIDE_TEXT, False, WRONG_SIDE),
            (says_number(here), VALUE_POINT.format(a), False, AT_POINT),
        ]
    return _ask(READ.format(r"\(f\)", a), values, lim(str(a), "f(x)"), options, [paragraph(why)])


def _growth(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    kind = rng.choice(("up", "down", "split", "zero"))
    c = nonzero(rng, -4, 4)
    size = abs(c)
    if kind == "up":
        f = lambda h: size / (h * h)  # noqa: E731
    elif kind == "down":
        f = lambda h: -size / (h * h)  # noqa: E731
    elif kind == "split":
        f = lambda h: c / h  # noqa: E731
    else:
        f = lambda h: c * h  # noqa: E731
    why = {
        "up": "From both sides the entries are positive and keep growing.",
        "down": "From both sides the entries are negative and keep growing in size.",
        "split": "The entries grow in size, with one sign on the left and the other on the right.",
        "zero": "From both sides the entries shrink toward 0.",
    }[kind]
    truth = {"up": "inf", "down": "-inf", "split": "none", "zero": "0"}[kind]
    wrong = {
        "inf": "The entries do not rise without bound from both sides.",
        "-inf": "The entries do not fall without bound from both sides.",
        "none": "The two sides behave alike here.",
        "0": "The entries do not shrink toward 0.",
    }
    traps = {"inf": WRONG_SIDE, "-inf": WRONG_SIDE, "none": WRONG_SIDE, "0": ENTRY}
    shown = {"inf": says_infinite(1), "-inf": says_infinite(-1), "0": says_number(0)}
    options = []
    for name in ("inf", "-inf", "none", "0"):
        right = name == truth
        content = shown[name] if name in shown else paragraph(NO_SIDES)
        options.append(
            (
                content,
                why if right else f"{wrong[name]} {why}",
                right,
                None if right else traps[name],
            )
        )
    return _ask(
        READ.format(r"\(f\)", a),
        _table(a, {"f": f}),
        lim(str(a), "f(x)"),
        options,
        [paragraph(why)],
    )


def _ratio(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    size = rng.choice((2, 4, 5, Fraction(1, 2), Fraction(1, 4), Fraction(1, 5)))
    r = rng.choice((-1, 1)) * size
    split = rng.random() < 1 / 3
    s, t = nonzero(rng, -2, 2), rng.choice((1, 2))
    g = lambda h: t * h  # noqa: E731
    if split:
        f = lambda h: r * t * abs(h) + s * h * h  # noqa: E731
    else:
        f = lambda h: r * t * h + s * h * h  # noqa: E731
    values = _table(a, {"f": f, "g": g})
    said = mathwrite.number(r)
    # The same kinds of option in both cases: a number, its negative, "does not exist" and one
    # more. Otherwise a pair of opposite numbers would give away that the sides disagree.
    # A reciprocal as the fourth option would have the key's sign and so point to it.
    filler = rng.choice((0, 1))
    told = (
        r"\(\frac{0}{0}\) is not 1: divide the entries."
        if filler
        else "Both rows shrink, but their quotient does not."
    )
    if split:
        why = (
            rf"Entry by entry, \(\frac{{f}}{{g}}\) is near \({mathwrite.number(-r)}\) on the "
            rf"left and near \({said}\) on the right."
        )
        options = [
            _no_sides(True, why, None),
            (says_number(r), SIDE_TEXT, False, WRONG_SIDE),
            (says_number(-r), SIDE_TEXT, False, WRONG_SIDE),
            (says_number(filler), told, False, LAWS),
        ]
    else:
        why = rf"Divide entry by entry: the quotient closes in on \({said}\) from both sides."
        options = [
            (says_number(r), why, True, None),
            (
                says_number(-r),
                "The sign is wrong. Divide one entry by the entry below it, with their signs.",
                False,
                LAWS,
            ),
            (says_number(filler), told, False, LAWS),
            _no_sides(False, r"Each row goes to 0, but the quotient has a limit.", LAWS),
        ]
    return _ask(
        READ.format(r"\(f\) and \(g\)", a),
        values,
        lim(str(a), frac("f(x)", "g(x)")),
        options,
        [paragraph(why)],
    )


def _distance_from(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    # A positive centre and positive side limits: a negative option could not be a distance, and
    # it showed up mostly when the distance had a limit.
    c, d = rng.randint(3, 8), rng.choice((1, 2, 3, 4))
    even = rng.random() < 0.6  # both sides the same distance from c
    other = d if even else rng.choice([n for n in (1, 2, 3, 4, 5) if n != d])
    first = rng.choice((-1, 1))
    slope = nonzero(rng, -2, 2)
    values = _table(a, {"f": lambda h: c + (first * d if h < 0 else -first * other) + slope * h})
    near_left, near_right = c + first * d, c - first * other
    if near_left in (d, other) or near_right in (d, other):
        raise Reject("a value of f looks like a distance")
    if near_left <= 0 or near_right <= 0:
        raise Reject("a side limit that is not positive")
    asked = lim(str(a), rf"\left|f(x) - {bracketed(c)}\right|")
    if even:
        why = (
            rf"\(f\) heads to \({near_left}\) on the left and \({near_right}\) on the right. Both "
            rf"are \({d}\) from \({c}\), so the distance has one limit."
        )
        options = [
            (says_number(d), why, True, None),
            _no_sides(
                False, r"\(f\) itself has no limit, but its distance from the number does.", LAWS
            ),
            (says_number(near_left), r"This is where \(f\) heads on one side.", False, WRONG_SIDE),
            (
                says_number(near_right),
                r"This is where \(f\) heads on the other side.",
                False,
                WRONG_SIDE,
            ),
        ]
    else:
        why = (
            rf"The distance from \({c}\) heads to \({d}\) on the left and \({other}\) on the right."
        )
        options = [
            _no_sides(True, why, None),
            (says_number(d), SIDE_TEXT, False, WRONG_SIDE),
            (says_number(other), SIDE_TEXT, False, WRONG_SIDE),
            (says_number(near_left), r"This is where \(f\) heads, not its distance.", False, LAWS),
        ]
    return _ask(READ.format(r"\(f\)", a), values, asked, options, [paragraph(why)])


def bracketed(value: int) -> str:
    return rf"\left({value}\right)" if value < 0 else str(value)


def _vanishing_bottom(rng: Random) -> Draft:
    a = nonzero(rng, -5, 6)
    top = rng.choice((-1, 1)) * rng.randint(2, 9)
    kind = rng.choice(("up", "down", "split", "number"))
    bottom = rng.choice((2, 4, -2, -4, 5))
    turn = rng.choice((-1, 1))
    sign = 1 if top > 0 else -1
    g = {
        "up": lambda h: sign * abs(h),
        "down": lambda h: -sign * abs(h),
        "split": lambda h: turn * h,
        "number": lambda h: bottom + h,
    }[kind]
    values = _table(a, {"f": _smooth(rng, Fraction(top)), "g": g})
    ratio = Fraction(top, bottom)
    shrinking = rf"\(f\) heads to \({top}\) while \(g\) shrinks to 0"
    why = {
        "up": shrinking + r" with the sign of \(f\): the quotient grows upward.",
        "down": shrinking + " with the other sign: the quotient grows downward.",
        "split": shrinking + " and changes sign: the two sides go opposite ways.",
        "number": rf"\(f\) heads to \({top}\) and \(g\) to \({bottom}\), which is not 0.",
    }[kind]
    follow = f"Follow the sign and size of each row. {why}"
    lone = (
        says_number(top),
        r"This is where \(f\) heads. It still has to be divided by \(g\).",
        False,
        LAWS,
    )
    if kind == "number":
        spare = rng.choice((says_infinite(sign), paragraph(NO_SIDES)))
        options = [
            (says_number(ratio), why, True, None),
            (says_number(1 / ratio), r"This is \(\frac{g}{f}\), upside down.", False, LAWS),
            lone,
            (spare, follow, False, WRONG_SIDE),
        ]
    else:
        right = {"up": says_infinite(1), "down": says_infinite(-1)}.get(kind, paragraph(NO_SIDES))
        if kind == "split":
            rival = says_infinite(rng.choice((-1, 1)))
        else:
            rival = rng.choice((paragraph(NO_SIDES), says_infinite(-1 if kind == "up" else 1)))
        shrink = "A shrinking bottom under a top that does not shrink grows the quotient."
        options = [
            (right, why, True, None),
            (rival, follow, False, WRONG_SIDE),
            (says_number(0), shrink, False, LAWS),
            lone,
        ]
    asked = lim(str(a), frac("f(x)", "g(x)"))
    return _ask(READ.format(r"\(f\) and \(g\)", a), values, asked, options, [paragraph(why)])


_EASY_T2 = (_one_side_row, _both_sides)
_MEDIUM_T2 = (_growth, _ratio)
_HARD_T2 = (_distance_from, _vanishing_bottom)


def _draw_described(rng: Random, level: str) -> Draft:
    return drawn({"easy": _EASY_T2, "medium": _MEDIUM_T2, "hard": _HARD_T2}[level], rng, level)


# -- solvers ----------------------------------------------------------------


def _centers(blocks, asked_at: Fraction, words: str) -> None:
    """Refuse print whose points disagree: the words, the tables and the given limits."""
    centers = []
    for block in blocks:
        if block["type"] == "table":
            xs = sorted({Fraction(cell) for cell in block["columns"][1:]})
            inner = (xs[0] + xs[-1]) / 2
            if {x - inner for x in xs} - {0} != {s * h for s in (-1, 1) for h in STEPS}:
                raise ValueError("a table that does not close in on a point")
            centers.append(inner)
    named = [Fraction(n) for n in re.findall(r"near \\\(x = (-?\d+)\\\)", words)]
    if named != centers or (centers and centers[0] != asked_at):
        raise ValueError("a table about another point")
    if any(Fraction(n) != asked_at for n in re.findall(r"\\lim_\{x \\to (-?\d+)", words)):
        raise ValueError("a limit at another point")


def _read_tables(blocks) -> dict[str, dict]:
    """Every row of every table as name -> {x: value}."""
    found = {}
    for block in blocks:
        if block["type"] != "table":
            continue
        xs = [Fraction(cell) for cell in block["columns"][1:]]
        for row in block["rows"]:
            name = match(r"\\\((\w)\(x\)\\\)", row[0])[1]
            found[name] = dict(zip(xs, (Fraction(cell) for cell in row[1:])))
    return found


def _trend(values: list) -> tuple:
    """What entries at 0.1, 0.01 and 0.001 from the point head to."""
    far, middle, near = values
    if abs(near) >= 100 and abs(near) >= 5 * abs(middle) >= 25 * abs(far):
        return ("inf", 1 if near > 0 else -1)
    estimate = near + (near - middle) / 9
    return ("value", Fraction(round(estimate * 100), 100))


def _side(function, a: Fraction, side: int) -> tuple:
    return _trend([function(a + side * h) for h in STEPS])


def _combine(left: tuple, right: tuple) -> tuple:
    return left if left == right else ("none",)


def _solve_typed(q: Printed) -> Fraction:
    tables = _read_tables(q.stem)
    text = plain_text([block for block in q.stem[:-2] if block["type"] != "table"])
    if plain_text([q.stem[-1]]) not in (ESTIMATE, VALUE):
        raise ValueError("a question this does not know")
    asked = q.stem[-2]["tex"]
    given = {
        name: Fraction(value)
        for name, value in re.findall(r"\\lim_\{x \\to -?\d+\} (\w)\(x\) = (-?\d+)", text)
    }
    a = Fraction(match(r"(?s).*?\\lim_\{x \\to (-?\d+)\} .*", asked)[1])
    inner = match(r"\\lim_\{x \\to -?\d+\} (.*)", asked)[1]
    _centers(q.stem, a, text)
    if "f(x) + g(x)" in text:
        combos = dict(re.findall(r"\\left\(f\(x\) ([+-]) g\(x\)\\right\) = (-?\d+)", text))
        s, d = Fraction(combos["+"]), Fraction(combos["-"])
        given = {"f": (s + d) / 2, "g": (s - d) / 2}
    if inner == "f(g(x))":
        g_left, g_right = (_side(tables["g"].__getitem__, a, side) for side in (-1, 1))
        b = g_left[1]
        if g_right != g_left:
            raise ValueError("the inner limit does not exist")
        offsets = [tables["g"][a + side * h] - b for side in (-1, 1) for h in STEPS]
        if not (all(o > 0 for o in offsets) or all(o < 0 for o in offsets)):
            raise ValueError("the inner values come from both sides")
        kind, value = _side(tables["f"].__getitem__, b, 1 if offsets[0] > 0 else -1)
        return value
    for name in tables:
        sides = [_side(tables[name].__getitem__, a, side) for side in (-1, 1)]
        if sides[0] != sides[1] or sides[0][0] != "value":
            raise ValueError("no single estimate")
        given[name] = sides[0][1]
    expression = re.sub(r"(f|g)\(x\)", r"{\1}", inner)
    expression = expression.replace("{f}", " u ").replace("{g}", " v ")
    value = mathread.read_expr(expression).exact(
        **{
            name: given[letter]
            for name, letter in (("u", "f"), ("v", "g"))
            if letter in given and f" {name} " in expression
        },
        **({"x": a} if re.search(r"(?<![a-z\\])x(?![a-z])", expression) else {}),
    )
    return Fraction(value)


def _solve_described(q: Printed) -> list[str]:
    tables = _read_tables(q.stem)
    asked = q.stem[-2]["tex"]
    a, side, body = match(r"\\lim_\{x \\to (-?\d+)(?:\^\{([+-])\})?\} (.*)", asked).groups()
    a = Fraction(a)
    _centers(q.stem, a, plain_text([q.stem[0]]))
    if body == "f(x)":
        value = tables["f"].__getitem__
    elif body == r"\frac{f(x)}{g(x)}":
        value = lambda x: tables["f"][x] / tables["g"][x]  # noqa: E731
    else:
        shift = Fraction(
            match(r"\\left\|f\(x\) - (?:\\left\()?(-?\d+)(?:\\right\))?\\right\|", body)[1]
        )
        value = lambda x: abs(tables["f"][x] - shift)  # noqa: E731
    if side:
        truth = _side(value, a, 1 if side == "+" else -1)
    else:
        truth = _combine(_side(value, a, -1), _side(value, a, 1))
    right = []
    for identifier, content in q.options:
        text = plain_text(content)
        if text == NO_SIDES:
            holds = truth == ("none",)
        else:
            stated = match(r"It equals \\\((.*)\\\)\.", text)[1]
            if stated in (INF, MINUS_INF):
                holds = truth == ("inf", 1 if stated == INF else -1)
            else:
                holds = truth == ("value", Fraction(mathread.read_expr(stated).exact()))
        if holds:
            right.append(identifier)
    return right


FAMILIES = {
    "t1": {"easy": _EASY, "medium": _MEDIUM, "hard": _HARD},
    "t2": {"easy": _EASY_T2, "medium": _MEDIUM_T2, "hard": _HARD_T2},
}

TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_typed,
        _solve_typed,
        est_seconds={"easy": 40, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_described,
        _solve_described,
        est_seconds={"easy": 40, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _figure(q) -> list:
    return segments(q.stem[0]["long_description"])


def _asked(q, pattern: str):
    return match(pattern, plain_text([q.stem[-1]]))


def _s01(q) -> str:
    found = _asked(q, r"What is \\\(\\lim_\{x \\to (-?\d+)\} f\(x\)\\\)\?")
    pieces = _figure(q)
    left, right = (graph_side(pieces, int(found[1]), side) for side in (-1, 1))
    if left != right:
        raise ValueError("the sides disagree")
    return str(left)


def _s02(q) -> str:
    _asked(q, r"What is true of \\\(\\lim_\{x \\to 0\} f\(x\)\\\)\?")
    (tex,) = formulas([q.stem[0]])[:1]
    _, _, expr = mathread.read_function(tex.replace(r"\ne 0", "").strip())
    with mpmath.workdps(mathread.DPS):
        near = {round(float(expr(x=mpmath.mpf(2) / (4 * 10**6 + k)))) for k in (1, 3)}
    if near != {1, -1}:
        raise ValueError("no oscillation here")
    wanted = r"It does not exist, because \(f\) takes both 1 and \(-1\) as close to 0 as we like."
    (right,) = [i for i, blocks in q.options.items() if plain_text(blocks) == wanted]
    return right


def _s03(q) -> str:
    found = _asked(q, r"What is \\\(\\lim_\{x \\to (-?\d+)\^\{([+-])\}\} f\((\d+) - x\)\\\)\?")
    point, side, total = int(found[1]), 1 if found[2] == "+" else -1, int(found[3])
    return str(graph_side(_figure(q), total - point, -side))


FIG = r"FIGURE (.*)"


def _f(said: str) -> list:
    return graphs(said)["f"]


def _s05(q) -> str:
    (said,) = page(
        q,
        FIG,
        r"At which of these values of \\\(x\\\) does \\\(f\\\) have a limit that differs from "
        r"the value of \\\(f\\\) there\?",
    )
    pieces = _f(said)
    good = []
    for name, content in q.options.items():
        x = int(match(r"\\\(x = (-?\d+)\\\)", plain_text(content))[1])
        left, right = sides(pieces, x)
        here = height_at(pieces, x)
        if left == right and here is not None and here != left:
            good.append(name)
    (only,) = good
    return only


def _s06(q) -> str:
    start, rows, _ = page(
        q,
        r"The table gives values of \\\(f\\\) at points near \\\(x = (-?\d+)\\\)\.",
        r"(TABLE .*)",
        r"(What does this table let you estimate\?)",
    )
    header = read_table(rows)[0][1:]
    if not all(float(x) > int(start) for x in header):
        raise ValueError("the table is not one-sided about its point")
    values = [float(x) for x in read_table(rows)[1][1:]]
    return option(
        q,
        rf"Only .*x \\to {start}\^\{{\+.*as about {round(values[-1])}: no entry is "
        rf"left of {start}\.",
    )


def _s08(q) -> str:
    said, at = page(
        q,
        FIG,
        r"Which statement explains why \\\(\\lim_\{x \\to (-?\d+)\} f\(x\)\\\) does not exist\?",
    )
    left, right = sides(_f(said), int(at))
    if left == right:
        raise ValueError("the sides agree")
    said_of_f = rf"As \\\(x \\to {at}\\\), \\\(f\\\) heads to {left} from the left"
    return option(q, said_of_f + rf" and to {right} from the right\.")


def _quotient(said: str, at: int) -> str:
    """The sign of an unbounded f/g: the two sides must agree, or the sides are refused."""
    drawn_ = graphs(said)
    signs = []
    for side in (-1, 1):
        step = Fraction(side, 10**6)
        top = height_at(drawn_["f"], at + step)
        bottom = height_at(drawn_["g"], at + step)
        if (
            height_at(drawn_["g"], at) != 0
            or bottom == 0
            or top == 0
            or abs(bottom) > Fraction(1, 1000)
        ):
            raise ValueError("not a quotient with a bottom that goes to 0")
        signs.append((top > 0) == (bottom > 0))
    if signs[0] != signs[1]:
        raise ValueError("the sides differ")
    return r"\\infty" if signs[0] else r"-\\infty"


def _sign(q) -> str:
    said, at = page(
        q, FIG, r"Which describes \\\(\\lim_\{x \\to (-?\d+)\} \\frac\{f\(x\)\}\{g\(x\)\}\\\)\?"
    )
    return option(q, rf"It is \\\({_quotient(said, int(at))}\\\)\.")


def _s10(q) -> str:
    rows, at, total, asked = page(
        q,
        r"The table gives values of \\\(f\\\) near \\\(x = -?\d+\\\)\.",
        r"(TABLE .*)",
        r"Suppose that \\\(\\lim_\{x \\to (-?\d+)\} \\left\(f\(x\) \+ kx\\right\) = (-?\d+)\\\) "
        r"for a constant \\\(k\\\)\. What is the best estimate of \\\((k)\\\)\?",
    )
    xs, ys = read_table(rows)
    points = sorted(
        (Fraction(x), Fraction(y))
        for x, y in zip(xs[1:], ys[1:], strict=True)
        if int(at) != float(x)
    )
    below = [p for p in points if p[0] < int(at)][-2:]
    above = [p for p in points if p[0] > int(at)][:2]
    limits = {y1 + (y2 - y1) * (int(at) - x1) / (x2 - x1) for (x1, y1), (x2, y2) in (below, above)}
    (limit,) = limits
    return str((int(total) - limit) / int(at))


def _s11(q) -> str:
    said, low, high = page(
        q,
        FIG,
        r"For how many values of \\\(x\\\) with \\\((-?\d+) < x < (-?\d+)\\\) does "
        r"\\\(\\lim_\{x \\to a\} f\(x\)\\\) not exist, where \\\(a\\\) is that value\?",
    )
    pieces = _f(said)
    count = 0
    for x in ends(pieces):
        if int(low) < x < int(high):
            left, right = sides(pieces, x)
            count += left != right
    return str(count)


def _s12(q) -> str:
    g, f, at = page(
        q,
        r"The graphs of \\\(g\\\) and \\\(f\\\) are shown\.",
        FIG,
        FIG,
        r"What is \\\(\\lim_\{x \\to (-?\d+)\^\{-\}\} f\(g\(x\)\)\\\)\?",
    )
    g, f = graphs(g)["g"], graphs(f)["f"]
    inner = {height_at(g, int(at) - Fraction(1, 10**k)) for k in (3, 6, 9)}
    (level,) = inner
    return str(height_at(f, level))


def _s13(q) -> str:
    said, at = page(
        q,
        FIG,
        r"Which describes \\\(\\lim_\{x \\to (-?\d+)\} \\left\(f\(x\) \+ g\(x\)\\right\)\\\)\?",
    )
    drawn_ = graphs(said)
    totals = {sum(sides(drawn_[n], int(at))[i] for n in ("f", "g")) for i in (0, 1)}
    (total,) = totals
    return option(q, rf"It equals {total}\.")


def _s14(q) -> str:
    said, at = page(
        q,
        FIG,
        r"For what value of the constant \\\(c\\\) does \\\(\\lim_\{x \\to (-?\d+)\} "
        r"\\left\(f\(x\) \+ c g\(x\)\\right\)\\\) exist\?",
    )
    drawn_ = graphs(said)
    f, g = sides(drawn_["f"], int(at)), sides(drawn_["g"], int(at))
    return str((f[1] - f[0]) / (g[0] - g[1]))


CHECKS = {
    "s01": _s01,
    "s02": _s02,
    "s03": _s03,
    "s05": _s05,
    "s06": _s06,
    "s08": _s08,
    "s09": _sign,
    "s10": _s10,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _sign,
}
