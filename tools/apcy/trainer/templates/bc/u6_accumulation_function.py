r"""Unit 6, accumulation functions: g(x) as an integral of f, its values, derivative and extremes.

``t1`` is typed: a value of g or of g' from a formula or from a table of a function that is
straight between the entries. ``t2`` is chosen: where g rises or bends, where it has a relative
extreme, and g' when both limits move. Each solver works from the printed g by quadrature and
numeric derivatives, not by the rule that wrote the key. The hand-written questions read graphs;
their checks read the printed figure.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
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
    table,
)
from apcy.trainer.templates.bc._shared import drawn, nonzero, typed, work
from apcy.trainer.templates.bc._u6 import unread

SKILL = "bc-u6-accumulation-function"
AUTHOR = "sonnet-5.6"

# Traps, as the sheet names them.
AREA = "area-sign"
VALUE_FOR = "f-for-g"
CHAIN = "chain-limit"
LOWER = "lower-limit"

WHAT_IS = r"What is \(g'({})\)?"
VALUE_OF = r"What is \(g({})\)?"
LINEAR_F = r"The function \(f\) is linear between the values in the table."
GREATEST = r"What is the {} value of \(g(x)\) for \(0 \le x \le {}\)?"
WHICH_DERIVATIVE = r"Which of these is \(g'(x)\)?"

FROM_F = r"\(g'(x) = f(x)\): the derivative of an integral with a moving upper limit is the "


def _g(lower, upper, integrand: str) -> str:
    return rf"g(x) = \int_{{{lower}}}^{{{upper}}} {integrand}\,dt"


def _in_x(tex: str) -> str:
    """The integrand with x for t, the letters of commands left alone."""
    return re.sub(r"(?<![a-zA-Z\\])t(?![a-zA-Z])", "x", tex)


def _num(value) -> str:
    return mathwrite.number(Fraction(value))


# -- t1 easy ----------------------------------------------------------------


def _typed(stem: list, key, mistakes: list, explanation: list) -> Draft:
    """A typed value that no slip also gives. In a formula question it is no printed number
    either; a table prints many, and there only the entries a slip reads are barred."""
    blocks = [block for block in stem if isinstance(block, dict)]
    tabled = any(block["type"] == "table" for block in blocks)
    printed = "" if tabled else plain_text(blocks)
    unread(key, printed, mistakes)
    return typed(stem, key, mistakes, explanation)


def _derivative_formula(rng: Random) -> Draft:
    """g'(c) from the integrand's formula; the value of the integrand is a whole number."""
    c = rng.choice((1, 2, 3, 4, 5))
    root = rng.choice((3, 4, 5, 6, 7, 9))
    kind = rng.choice(("square", "square", "cube", "times"))
    power = 3 if kind == "cube" else 2
    k = root * root - c**power
    if not 1 <= k <= 60:
        raise Reject("no small constant")
    inside = f"t^{{{power}}} + {k}"
    integrand = rf"\sqrt{{{inside}}}"
    lower = rng.choice([n for n in (0, 1, 2) if n != c])
    value = Fraction(root)
    if kind == "times":
        integrand = "t" + integrand
        value = Fraction(c * root)
    slope = Fraction(power * c ** (power - 1), 2 * root)
    if kind == "times":
        slope = root + c * slope
    at_lower = None
    square = lower**power + k
    whole = int(mpmath.sqrt(square))
    if whole * whole == square:
        at_lower = whole * (lower if kind == "times" else 1)
    mistakes = [
        (slope, "This differentiates the integrand. The derivative of g is f itself.", VALUE_FOR),
    ]
    if at_lower is not None and at_lower:
        note = "The lower limit is a constant, so it adds nothing."
        mistakes.append((value - at_lower, note, LOWER))
    mistakes.append((value * value if kind != "times" else value**2 / c, "The root was lost."))
    return _typed(
        [math(_g(lower, "x", integrand), display=True), paragraph(WHAT_IS.format(c))],
        value,
        mistakes,
        work(
            "The derivative of the integral is the integrand at the upper limit.",
            rf"g'(x) = {_in_x(integrand)}",
            rf"g'({c}) = {_num(value)}",
        ),
    )


def _piece_values(rng: Random, entries: int, low: int = -4, high: int = 4) -> list[int]:
    return [rng.randint(low, high) for _ in range(entries)]


def _f_table(points: list, values: list) -> dict:
    return table(
        [r"\(x\)", *(rf"\({x}\)" for x in points)],
        [[r"\(f(x)\)", *(rf"\({y}\)" for y in values)]],
    )


def _areas(points: list, values: list) -> list[Fraction]:
    """The signed area of each straight piece."""
    return [
        Fraction((values[i] + values[i + 1]) * (points[i + 1] - points[i]), 2)
        for i in range(len(points) - 1)
    ]


def _sizes(points: list, values: list) -> Fraction:
    """The area with every part counted positive, a piece that crosses the axis in two."""
    total = Fraction(0)
    for i in range(len(points) - 1):
        a, b = Fraction(values[i]), Fraction(values[i + 1])
        width = points[i + 1] - points[i]
        if a * b < 0:
            total += width * (a * a + b * b) / (2 * (abs(a) + abs(b)))
        else:
            total += width * abs(a + b) / 2
    return total


def _table_value(rng: Random) -> Draft:
    """g(c) by adding the signed areas up to c."""
    step = rng.choice((1, 2))
    points = [step * i for i in range(5)]
    values = _piece_values(rng, 5)
    last = rng.choice((2, 3, 4))
    c = points[last]
    key = sum(_areas(points[: last + 1], values[: last + 1]))
    if min(values[: last + 1]) >= 0 or max(values[: last + 1]) <= 0:
        raise Reject("the signed area needs both signs")
    mistakes = [
        (
            _sizes(points[: last + 1], values[: last + 1]),
            "Area below the axis counts as negative.",
            AREA,
        ),
        (values[last], rf"This is \(f({c})\). The value of g is the area up to {c}.", VALUE_FOR),
        (sum(values[: last + 1]) * step, "Each piece is a trapezoid: average its two ends."),
    ]
    return _typed(
        [
            paragraph(LINEAR_F),
            _f_table(points, values),
            math(_g(0, "x", "f(t)"), display=True),
            paragraph(VALUE_OF.format(c)),
        ],
        key,
        mistakes,
        work(
            "Add the signed area of each straight piece, averaging its two ends.",
            rf"g({c}) = \int_{{0}}^{{{c}}} f(t)\,dt",
            rf"g({c}) = {_num(key)}",
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _backwards(rng: Random) -> Draft:
    """g at a point left of the lower limit, from a table."""
    step = rng.choice((1, 2))
    points = [step * i for i in range(5)]
    values = _piece_values(rng, 5)
    lower_at = rng.choice((3, 4))
    at = rng.choice(range(0, lower_at - 1))
    lower, c = points[lower_at], points[at]
    part = (points[at : lower_at + 1], values[at : lower_at + 1])
    area = sum(_areas(*part))
    key = -area
    if area == 0 or min(part[1]) >= 0 or max(part[1]) <= 0:
        raise Reject("the signed area needs both signs")
    mistakes = [
        (area, rf"The limits run from {lower} back to {c}, so the sign changes.", LOWER),
        (values[at], rf"This is \(f({c})\). The value of g is an area.", VALUE_FOR),
        (-_sizes(*part), "Area below the axis counts as negative.", AREA),
        (_sizes(*part), "Area below the axis counts as negative, and the limits run back.", AREA),
    ]
    return _typed(
        [
            paragraph(LINEAR_F),
            _f_table(points, values),
            math(_g(lower, "x", "f(t)"), display=True),
            paragraph(VALUE_OF.format(c)),
        ],
        key,
        mistakes,
        work(
            "Turn the limits around, then add the signed areas.",
            rf"g({c}) = -\int_{{{c}}}^{{{lower}}} f(t)\,dt",
            rf"g({c}) = {_num(key)}",
        ),
    )


def _chain_value(rng: Random) -> Draft:
    """g'(c) when the upper limit is x^2 or kx."""
    c = rng.choice((1, 2, 3, 4))
    upper_kind = rng.choice(("square", "square", "times"))
    root = rng.choice((3, 4, 5, 6, 7, 9, 10, 11, 13))
    if upper_kind == "square":
        upper, inner, rate, rate_tex = "x^{2}", c * c, 2 * c, "2x"
    else:
        m = rng.choice((2, 3, 4, 5))
        upper, inner, rate, rate_tex = f"{m}x", m * c, m, str(m)
    k = root * root - inner
    if not 1 <= k <= 100:
        raise Reject("no small constant")
    integrand = rf"\sqrt{{t + {k}}}"
    lower = rng.choice((0, 1, 2))
    value = Fraction(rate * root)
    mistakes = [
        (root, rf"The derivative of the upper limit was left out: it is \({rate_tex}\).", CHAIN),
        (rate, "The integrand at the upper limit is missing: multiply by it.", VALUE_FOR),
        (
            Fraction(rate, 2 * root),
            "This differentiates the integrand. The derivative of g uses f itself.",
            VALUE_FOR,
        ),
    ]
    if c * c + k > 0 and upper_kind == "square" and int(mpmath.sqrt(c + k)) ** 2 == c + k:
        mistakes.insert(
            1,
            (
                rate * int(mpmath.sqrt(c + k)),
                rf"Put the whole upper limit into the integrand: \({upper}\) at {c}.",
                CHAIN,
            ),
        )
    return _typed(
        [math(_g(lower, upper, integrand), display=True), paragraph(WHAT_IS.format(c))],
        value,
        mistakes,
        work(
            "Put the upper limit into the integrand, then multiply by the limit's derivative.",
            rf"g'(x) = \sqrt{{{upper} + {k}}} \cdot {rate_tex}",
            rf"g'({c}) = {_num(value)}",
        ),
    )


# -- t1 hard ----------------------------------------------------------------


def _two_limits_value(rng: Random) -> Draft:
    """g'(c) when both limits move."""
    c = rng.choice((1, 2, 3))
    m = rng.choice((2, 3))
    k = nonzero(rng, -5, 6)
    form = rng.choice(("square", "square", "fraction"))
    low_rate = rng.choice((1, 2, 3))
    upper = f"x^{{{m}}}"
    lower = "x" if low_rate == 1 else f"{low_rate}x"
    top, bottom = c**m, low_rate * c
    if top == bottom:
        raise Reject("an empty interval")
    rate = m * c ** (m - 1)
    if form == "square":
        integrand = rf"\left({mathwrite.polynomial([k, 0, 1], 't')}\right)"

        def f(t):
            return Fraction(t * t + k)

    else:
        if top + k <= 0 or bottom + k <= 0:
            raise Reject("a pole on the way")
        n = rng.choice((12, 24, 36, 60))
        integrand = rf"\frac{{{n}}}{{{mathwrite.linear(1, k).replace('x', 't')}}}"

        def f(t):
            return Fraction(n, t + k)

    high_value, low_value = f(top), f(bottom)
    key = rate * high_value - low_rate * low_value
    added = rate * high_value + low_rate * low_value
    mistakes = [
        (rate * high_value, "The lower limit moves too: subtract its part.", LOWER),
        (added, "The part of the lower limit is subtracted.", LOWER),
        (high_value - low_value, "Each limit brings its own derivative.", CHAIN),
    ]
    if low_rate != 1:
        once = rate * high_value - low_value
        mistakes.append((once, "The lower limit has a derivative too.", CHAIN))
    different = {key, *(Fraction(row[0]) for row in mistakes)}
    if key.denominator > 30 or abs(key) > 500 or len(different) < 3:
        raise Reject("an awkward value")
    return _typed(
        [math(_g(lower, upper, integrand), display=True), paragraph(WHAT_IS.format(c))],
        key,
        mistakes,
        work(
            "With f the integrand, each limit gives f at the limit times the limit's derivative.",
            rf"g'({c}) = {rate}f({top}) - {mathwrite.term(low_rate, f'f({bottom})')}",
            rf"g'({c}) = {_num(key)}",
        ),
    )


def _greatest_value(rng: Random) -> Draft:
    """The greatest or least value of g from a table in which every sign change is at an entry."""
    points = [2 * i for i in range(6)]
    values = []
    for _ in points:
        choices = [v for v in range(-4, 5) if not values or v * values[-1] >= 0]
        values.append(rng.choice(choices))
    g = [sum(_areas(points[: i + 1], values[: i + 1])) for i in range(len(points))]
    greatest = rng.random() < 0.5
    key = max(g) if greatest else min(g)
    where = g.index(key)
    if where in (0, len(points) - 1) or g.count(key) > 1 or abs(key) < 3:
        raise Reject("the extreme is at an end, repeated or too small")
    word = "greatest" if greatest else "least"
    last = points[-1]
    extreme = max(values) if greatest else min(values)
    mistakes = [
        (g[-1], rf"This is \(g({last})\). g turns around before the end."),
        (extreme, rf"This is the {word} value of f, not of g.", VALUE_FOR),
        (
            _sizes(points, values) if greatest else -_sizes(points, values),
            "Area below the axis takes away from g.",
            AREA,
        ),
        (0, r"\(g(0) = 0\), but \(g\) goes further on."),
    ]
    return _typed(
        [
            paragraph(LINEAR_F),
            _f_table(points, values),
            math(_g(0, "x", "f(t)"), display=True),
            paragraph(GREATEST.format(word, last)),
        ],
        key,
        mistakes,
        work(
            "g turns where f changes sign, so add the signed areas up to each such entry.",
            r"g'(x) = f(x), \quad g(0) = 0",
            rf"g({points[where]}) = {_num(key)}",
        ),
    )


def draw_typed(rng: Random, level: str) -> Draft:
    families = {
        "easy": (_derivative_formula, _table_value),
        "medium": (_backwards, _chain_value),
        "hard": (_two_limits_value, _greatest_value),
    }[level]
    return drawn(families, rng, level)


# -- t2: chosen -------------------------------------------------------------


def _factor(root: int) -> str:
    return "t" if root == 0 else rf"\left({mathwrite.shift('t', root)}\right)"


ASKS = {
    "up": r"On which of these is \(g\) increasing?",
    "down": r"On which of these is \(g\) decreasing?",
    "cup": r"On which of these is the graph of \(g\) concave up?",
    "cap": r"On which of these is the graph of \(g\) concave down?",
}


def _shape(rng: Random) -> Draft:
    """Where g rises, falls or bends, with f a quadratic in factors."""
    a = rng.randint(-6, 4)
    b = a + rng.choice((2, 4, 6, 8))
    middle = (a + b) // 2
    lower = rng.randint(-3, 3)
    backwards = rng.random() < 0.4
    sign = -1 if backwards else 1
    ask = rng.choice(("up", "down", "cup", "cap"))
    integrand = _factor(a) + _factor(b)
    g = _g("x", lower, integrand) if backwards else _g(lower, "x", integrand)
    between = rf"\({a} < x < {b}\)"
    outside = rf"\(x < {a}\) or \(x > {b}\)"
    left = rf"\(x < {middle}\)"
    right = rf"\(x > {middle}\)"
    sets = {"up": sign > 0 and outside or between, "down": sign > 0 and between or outside}
    sets["cup"] = right if sign > 0 else left
    sets["cap"] = left if sign > 0 else right
    key = sets[ask]
    f_sign = "-f(x)" if backwards else "f(x)"
    said = {
        between: rf"Between \({a}\) and \({b}\) the integrand is negative.",
        outside: rf"Below \({a}\) and above \({b}\) the integrand is positive.",
        left: rf"Left of \({middle}\) the integrand is falling.",
        right: rf"Right of \({middle}\) the integrand is rising.",
    }
    wrong = []
    for text in (between, outside, left, right):
        if text == key:
            continue
        if ask in ("up", "down"):
            if text in (left, right):
                note = rf"{said[text]} Whether \(g\) rises depends on the sign of \(g'\)."
                trap = VALUE_FOR
            else:
                note, trap = (
                    f"{said[text]} Here \\(g'(x) = {f_sign}\\).",
                    LOWER if backwards else AREA,
                )
        elif text in (between, outside):
            note, trap = rf"{said[text]} Concavity depends on whether \(g'\) rises.", VALUE_FOR
        else:
            note, trap = (
                f"{said[text]} Here \\(g'(x) = {f_sign}\\).",
                LOWER if backwards else VALUE_FOR,
            )
        wrong.append((text, note, trap))
    why = rf"Here \(g'(x) = {f_sign}\), with \(f\) the integrand."
    stem = [math(g, display=True), paragraph(ASKS[ask])]
    return Draft(
        stem=stem,
        answer=distract.choices(key, wrong, why=why, show=str),
        explanation=work(
            "g' is the integrand, with a minus sign if x is the lower limit.",
            rf"g'(x) = {'-' if backwards else ''}{_in_x(integrand)}",
        ),
        identity=plain_text(stem),
    )


def _extreme(rng: Random) -> Draft:
    """Where g has a relative maximum or minimum: one root of the integrand is double."""
    a, b, c = sorted(rng.sample(range(-6, 7), 3))
    double = rng.choice((a, b, c))
    first, second = [root for root in (a, b, c) if root != double]
    lower = rng.choice([n for n in range(-6, 7) if n not in (a, b, c)])
    negative = rng.random() < 0.5
    want_max = rng.random() < 0.5
    square = rf"{_factor(double)}^{{2}}" if double else "t^{2}"
    factors = sorted([(first, _factor(first)), (second, _factor(second)), (double, square)])
    integrand = "".join(tex for _, tex in factors)
    if negative:
        integrand = "-" + integrand
    g = _g(lower, "x", integrand)
    # With a plus sign f is positive outside the two simple roots, so g turns down at the first.
    key_root = first if want_max != negative else second
    other = second if key_root == first else first
    kind = "maximum" if want_max else "minimum"
    opposite = "minimum" if want_max else "maximum"
    wrong = [
        (other, rf"There \(f\) changes sign the other way: a relative {opposite}.", AREA),
        (double, r"\(f\) touches 0 there without changing sign, so g does not turn.", VALUE_FOR),
        (lower, rf"\(g({lower}) = 0\), but that does not make g turn there.", LOWER),
    ]
    stem = [
        math(g, display=True),
        paragraph(rf"At which of these values of \(x\) does \(g\) have a relative {kind}?"),
    ]
    change = "positive to negative" if want_max else "negative to positive"
    return Draft(
        stem=stem,
        answer=distract.choices(
            math(f"x = {key_root}"),
            [(math(f"x = {root}"), note, trap) for root, note, trap in wrong],
            why=rf"\(g'\) changes from {change} at {key_root}.",
            show=lambda value: value,
        ),
        explanation=work(
            rf"A relative {kind} of g is where g' = f changes from {change}.",
            rf"g'(x) = {_in_x(integrand)}",
        ),
        identity=plain_text(stem),
    )


def _integrand_of(kind: str, coefficient: int, power: int) -> str:
    """The integrand at ``coefficient · x^power``."""
    squared = mathwrite.term(coefficient**2, f"x^{{{2 * power}}}")
    if kind == "exp":
        return rf"e^{{{squared}}}"
    if kind in ("sin", "cos"):
        return rf"\{kind}\left({squared}\right)"
    return rf"\sqrt{{{squared} + 1}}"


_IN_T = {
    "exp": r"e^{t^{2}}",
    "sin": r"\sin\left(t^{2}\right)",
    "cos": r"\cos\left(t^{2}\right)",
    "root": r"\sqrt{t^{2} + 1}",
}


def _times(front: str, body: str) -> str:
    if not front:
        return body
    return rf"{front} {body}" if body.startswith((r"\sin", r"\cos")) else front + body


def _derivative_choice(rng: Random) -> Draft:
    """g' with both limits moving, as a 2 by 2: the sign and one limit's factor."""
    kind = rng.choice(("exp", "sin", "cos", "root"))
    m = rng.choice((2, 2, 3))
    k = rng.choice((2, 3, 4, 5))
    swapped = rng.random() < 0.4
    moving, line = f"x^{{{m}}}", f"{k}x"
    lower, upper = (moving, line) if swapped else (line, moving)
    high = _integrand_of(kind, 1, m)
    low = _integrand_of(kind, k, 1)
    high_front = mathwrite.term(m, "x" if m == 2 else "x^{2}")
    fronts = {"up": high_front, "low": str(k)}
    bodies = {"up": high, "low": low}
    spoiled = rng.choice(("up", "low"))
    longer = rng.random() < 0.5
    if spoiled == "low":
        wrong_front = line if longer else ""
        words = (
            rf"The factor of \({line}\) is its derivative, {k}, not the limit itself."
            if longer
            else rf"The derivative of \({line}\) is missing."
        )
    else:
        wrong_front = f"x^{{{m}}}" if longer else ""
        words = (
            rf"The factor of \({moving}\) is its derivative, not the limit itself."
            if longer
            else rf"The derivative of \({moving}\) is missing."
        )
    other = "low" if spoiled == "up" else "up"
    first, second = ("low", "up") if swapped else ("up", "low")

    def option(sign: str, factors: dict) -> str:
        ahead = _times(factors[first], bodies[first])
        return f"{ahead} {sign} {_times(factors[second], bodies[second])}"

    right = fronts
    bad = {spoiled: wrong_front, other: fronts[other]}
    sign_words = "The part of the lower limit is subtracted, not added."
    key = option("-", right)
    wrong = [
        (option("+", right), sign_words, LOWER),
        (option("-", bad), words, CHAIN),
        (option("+", bad), f"{words} {sign_words}", CHAIN),
    ]
    if len({key, *(row[0] for row in wrong)}) != 4:
        raise Reject("two options alike")
    stem = [
        math(_g(lower, upper, _IN_T[kind]), display=True),
        paragraph(WHICH_DERIVATIVE),
    ]
    return Draft(
        stem=stem,
        answer=distract.choices(
            key,
            wrong,
            why="Each limit goes into the integrand and brings its derivative; the lower part is "
            "subtracted.",
            show=math,
        ),
        explanation=work(
            "Upper limit's part minus lower limit's part, each with its derivative.",
            rf"g'(x) = {key}",
        ),
        identity=plain_text(stem),
    )


def draw_choice(rng: Random, level: str) -> Draft:
    families = {"easy": (_shape,), "medium": (_extreme,), "hard": (_derivative_choice,)}[level]
    return drawn(families, rng, level)


# -- solving ----------------------------------------------------------------

_BOUNDS = re.compile(r"g\(x\) = \\int_\{(.*?)\}\^\{(.*?)\} (.*)\\,dt")


def _printed_g(tex: str) -> tuple:
    """A printed g as (lower limit, upper limit, integrand), each a function."""
    found = _BOUNDS.fullmatch(tex)
    if found is None:
        raise ValueError(f"a g this does not know: {tex!r}")
    lower, upper, integrand = found.groups()
    integrand = mathread.read_expr(_in_x(integrand))

    def bound(text: str):
        expr = mathread.read_expr(text)
        return lambda x: expr(x=x) if expr.variables else expr()

    return bound(lower), bound(upper), lambda t: integrand(x=t)


def _table_f(block: dict):
    """The straight-line function a printed table gives, and its entries."""
    xs = [int(cell.strip(r"\()")) for cell in block["columns"][1:]]
    ys = [int(cell.strip(r"\()")) for cell in block["rows"][0][1:]]

    def f(t):
        for i in range(len(xs) - 1):
            if xs[i] <= t <= xs[i + 1]:
                return ys[i] + (ys[i + 1] - ys[i]) * (t - xs[i]) / mpmath.mpf(xs[i + 1] - xs[i])
        raise ValueError("outside the table")

    return f, xs


def _area(f, xs: list, start, end):
    """The integral of the table's function, split at its entries."""
    if start > end:
        return -_area(f, xs, end, start)
    cuts = [start, *(x for x in xs if start < x < end), end]
    return mpmath.quad(f, cuts) if len(cuts) > 1 else mpmath.mpf(0)


def solve_typed(q: Printed) -> mpmath.mpf:
    question = plain_text([q.stem[-1]])
    if plain_text(q.stem[:1]) == plain_text([paragraph(LINEAR_F)]):
        f, xs = _table_f(q.stem[1])
        found = _BOUNDS.fullmatch(q.stem[2]["tex"])
        if found is None or found[2] != "x" or found[3] != "f(t)":
            raise ValueError("a g this does not know")
        base = int(found[1])
        if asked := re.fullmatch(r"What is \\\(g\((-?\d+)\)\\\)\?", question):
            return _area(f, xs, base, int(asked[1]))
        asked = re.fullmatch(r"What is the (greatest|least) value .* \\le (\d+)\\\)\?", question)
        if asked is None:
            raise ValueError("a question this does not know")
        step = mpmath.mpf(1) / 4
        grid = [step * i for i in range(int(asked[2]) * 4 + 1)]
        total, found_values = mpmath.mpf(0), [mpmath.mpf(0)]
        for left, right in zip(grid, grid[1:]):
            total += _area(f, xs, left, right)
            found_values.append(total + _area(f, xs, base, 0))
        return max(found_values) if asked[1] == "greatest" else min(found_values)
    asked = re.fullmatch(r"What is \\\(g'\((-?\d+)\)\\\)\?", question)
    if asked is None:
        raise ValueError("a question this does not know")
    lower, upper, integrand = _printed_g(q.stem[0]["tex"])
    point = mpmath.mpf(int(asked[1]))
    with mpmath.workdps(40):
        return mathread.derivative(lambda x: mpmath.quad(integrand, [lower(x), upper(x)]), point)


def _members(text: str):
    """The set an option of ``_shape`` names, as a test of x."""
    spans = re.findall(r"\\\((.*?)\\\)", text)
    tests = []
    for span in spans:
        if found := re.fullmatch(r"(-?\d+) < x < (-?\d+)", span):
            tests.append(lambda x, a=int(found[1]), b=int(found[2]): a < x < b)
        elif found := re.fullmatch(r"x < (-?\d+)", span):
            tests.append(lambda x, a=int(found[1]): x < a)
        elif found := re.fullmatch(r"x > (-?\d+)", span):
            tests.append(lambda x, a=int(found[1]): x > a)
        else:
            raise ValueError(f"a set this does not know: {span!r}")
    return lambda x: any(test(x) for test in tests)


def _solve_shape(q: Printed, kind: str) -> list[str]:
    lower, upper, f = _printed_g(q.stem[0]["tex"])

    def rate(x):
        """g' from the limits: f(upper)·upper' - f(lower)·lower'."""
        return f(upper(x)) * mathread.derivative(upper, x) - f(lower(x)) * mathread.derivative(
            lower, x
        )

    rising = kind in ("increasing", "decreasing")
    # g' or g'' at half steps; where it is 0 the point is an end of an interval.
    signed = []
    for x in (mpmath.mpf(n) / 2 for n in range(-23, 28)):
        value = rate(x) if rising else mathread.derivative(rate, x)
        if abs(value) > mpmath.mpf("1e-8"):
            signed.append((x, value > 0))
    positive = kind in ("increasing", "concave up")
    right = []
    for name, content in q.options:
        member = _members(plain_text(content))
        if all(member(x) == (above == positive) for x, above in signed):
            right.append(name)
    return right


def solve_choice(q: Printed):
    question = plain_text([q.stem[-1]])
    if question == plain_text([paragraph(WHICH_DERIVATIVE)]):
        lower, upper, f = _printed_g(q.stem[0]["tex"])
        points = [mpmath.mpf(v) for v in ("-0.7", "0.3", "0.8", "1.1")]
        with mpmath.workdps(40):
            truth = [
                mathread.derivative(lambda x: mpmath.quad(f, [lower(x), upper(x)]), p)
                for p in points
            ]
        right = []
        for name, content in q.options:
            (tex,) = formulas(content)
            expr = mathread.read_expr(tex)
            if all(mathread.close(expr(x=p), t) for p, t in zip(points, truth)):
                right.append(name)
        return right
    for kind in ("increasing", "decreasing", "concave up", "concave down"):
        if question.endswith(f"{kind}?"):
            return _solve_shape(q, kind)
    asked = re.fullmatch(r"At which of .* a relative (maximum|minimum)\?", question)
    if asked is None:
        raise ValueError("a question this does not know")
    _, _, f = _printed_g(q.stem[0]["tex"])
    step = mpmath.mpf(1) / 1000
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        x = mpmath.mpf(int(tex.removeprefix("x = ")))
        before, after = f(x - step), f(x + step)
        turns = before > 0 > after if asked[1] == "maximum" else before < 0 < after
        if turns:
            right.append(name)
    return right


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_typed,
        solve=solve_typed,
        est_seconds={"easy": 60, "medium": 80, "hard": 120},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_choice,
        solve=solve_choice,
        est_seconds={"easy": 60, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------

_CONTENT = Path(__file__).resolve().parents[5] / "trainer" / "content" / "bc" / SKILL
_X_TICK = re.compile(r'<text x="([\d.]+)" y="[\d.]+">(−?\d+)</text>')
_Y_TICK = re.compile(r'<text x="[\d.]+" y="([\d.]+)" text-anchor="end">(−?\d+)</text>')
_CURVE = re.compile(r'<polyline class="curve" points="([^"]+)"')


def _scale(ticks: list) -> Callable:
    """Pixels to values, from two tick labels other than 0."""
    pairs = [(float(at), int(text.replace("−", "-"))) for at, text in ticks]
    pairs = [(at, value) for at, value in pairs if value]
    (at_a, a), (at_b, b) = pairs[0], pairs[-1]
    return lambda pixel: a + (b - a) * (pixel - at_a) / (at_b - at_a)


def _figure(block: dict) -> tuple:
    """The function a printed figure draws, read from the SVG itself, and its corners."""
    raw = (_CONTENT / block["src"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != block["sha256"]:
        raise ValueError("the figure is not the one printed")
    svg = raw.decode()
    across = _scale(_X_TICK.findall(svg))
    # A y label sits 4 pixels under its grid line.
    up = _scale([(float(at) - 4, text) for at, text in _Y_TICK.findall(svg) if text != "0"])
    corners = [
        (round(across(float(x)), 6), round(up(float(y)), 6))
        for x, y in (pair.split(",") for pair in _CURVE.search(svg)[1].split())
    ]
    described = re.findall(r"\((−?\d+), (−?\d+)\)", block["long_description"])
    if corners != [tuple(float(v.replace("−", "-")) for v in pair) for pair in described]:
        raise ValueError("the description and the drawing differ")

    def f(t):
        for (x0, y0), (x1, y1) in zip(corners, corners[1:]):
            if x0 <= t <= x1:
                return y0 + (y1 - y0) * (t - x0) / mpmath.mpf(x1 - x0)
        raise ValueError("outside the graph")

    return f, [mpmath.mpf(x) for x, _ in corners]


def _g_of(q) -> tuple:
    """f, the corners and g(x) = the integral from 0 of the graph printed first."""
    f, xs = _figure(q.stem[0])
    return f, xs, lambda x: _area(f, xs, 0, x)


def _one(names: list) -> str:
    (name,) = names
    return name


def _value_asked(q) -> mpmath.mpf:
    """The integral of the drawn graph up to the point the last line names."""
    asked = int(re.search(r"g\((-?\d+)\)", plain_text(q.stem[-1:]))[1])
    return _g_of(q)[2](asked)


def _s03(q) -> str:
    """g at quarter steps; every corner and zero of this graph is among them."""
    _, _, g = _g_of(q)
    values = {mpmath.mpf(n) / 4: g(mpmath.mpf(n) / 4) for n in range(33)}
    best = max(values, key=values.get)
    return _one(
        [
            name
            for name, content in q.options.items()
            if mathread.close(int(content[0]["tex"].removeprefix("x = ")), best)
        ]
    )


def _s04(q) -> str:
    """Where the slope of the printed graph changes sign."""
    f, _, _ = _g_of(q)
    step = mpmath.mpf(1) / 100
    turns = set()
    for n in range(1, 16):
        x = mpmath.mpf(n) / 2
        if (f(x) - f(x - step)) * (f(x + step) - f(x)) < 0:
            turns.add(float(x))
    return _one(
        [
            name
            for name, content in q.options.items()
            if {float(v) for v in re.findall(r"\d+(?:\.\d+)?", content[0]["text"])} == turns
        ]
    )


def _s05(q) -> mpmath.mpf:
    """The second derivative of g(2x) at 1 by differences of its integral."""
    _, _, g = _g_of(q)
    with mpmath.workdps(40):
        step = mpmath.mpf(1) / 1000
        h = [g(2 * (1 + shift)) for shift in (-step, 0, step)]
        return (h[0] - 2 * h[1] + h[2]) / step**2


def _s06(q) -> str:
    f, _, g = _g_of(q)
    right = []
    for name, content in q.options.items():
        line = mathread.read_expr(content[0]["tex"].removeprefix("y = "))

        def value(x, line=line):
            return line(x=x) if line.variables else line()

        if mathread.close(value(4), g(4)) and mathread.close(value(5) - value(4), f(4)):
            right.append(name)
    return _one(right)


def _s07(q) -> str:
    """Tries both claims of each option on three positive decreasing functions."""
    examples = (
        lambda t: mpmath.exp(-t),
        lambda t: mpmath.pi / 2 - mpmath.atan(t),
        lambda t: mpmath.exp(-t / 3) + 1,
    )
    right = []
    for name, content in q.options.items():
        said = content[0]["text"]
        negative = r"g(-1) < 0" in said
        down = "concave down" in said
        fits = True
        for f in examples:

            def g(x, f=f):
                return mpmath.quad(f, [0, x])

            bend = g(2) - 2 * g(1) + g(0)
            fits = fits and (g(-1) < 0) == negative and (bend < 0) == down
        if fits:
            right.append(name)
    return _one(right)


CHECKS = {
    "s01": _value_asked,
    "s02": _value_asked,
    "s03": _s03,
    "s04": _s04,
    "s05": _s05,
    "s06": _s06,
    "s07": _s07,
}
