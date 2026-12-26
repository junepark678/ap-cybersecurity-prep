r"""Unit 6, accumulation functions: g(x) as an integral of f, its values, derivative and extremes.

``t1`` is typed: a value of g or of g' from a formula or from a table of a function that is
straight between the entries. ``t2`` is chosen: where g rises or bends, where it has a relative
extreme, and where it does one of each. Each solver works from the printed g by quadrature and
numeric derivatives, not by the rule that wrote the key. The hand-written questions read graphs;
their checks read the printed figure.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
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
from apcy.trainer.templates.bc._shared import drawn, nonzero, operand, typed, work
from apcy.trainer.templates.bc._u6 import graph_area, read_graph, unread, when_asked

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
        (
            slope,
            "This differentiates the integrand. The derivative of g is the integrand itself.",
            VALUE_FOR,
        ),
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


def _sum(areas: list) -> str:
    """The signed areas as a printed sum: ``3 - 2 + 1``."""
    first, *rest = areas
    return _num(first) + "".join(f" {'-' if a < 0 else '+'} {_num(abs(a))}" for a in rest)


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
            rf"g({c}) = {_sum(_areas(points[: last + 1], values[: last + 1]))} = {_num(key)}",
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
            rf"g({c}) = -\left({_sum(_areas(*part))}\right) = {_num(key)}",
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
            "This differentiates the integrand. The derivative of g uses the integrand itself.",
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
            rf"g'({c}) = {mathwrite.term(rate, f'f({top})')} - "
            rf"{mathwrite.term(low_rate, f'f({bottom})')}",
            rf"g'({c}) = {_num(rate * high_value)} - {operand(low_rate * low_value, _num)}"
            rf" = {_num(key)}",
        ),
    )


AT_END = 0.5  # before redrawing: the end is the extreme less often than an inner entry


def _greatest_value(rng: Random) -> Draft:
    """The greatest or least value of g from a table in which every sign change is at an entry."""
    points = [2 * i for i in range(6)]
    values, side = [], rng.choice((-1, 1))
    for _ in points:
        if values and values[-1] and rng.random() < 0.4:
            values.append(0)
            side *= -1 if rng.random() < 0.8 else 1
        else:
            values.append(side * rng.randint(1, 4))
    g = [sum(_areas(points[: i + 1], values[: i + 1])) for i in range(len(points))]
    greatest = rng.random() < 0.5
    key = max(g) if greatest else min(g)
    where = g.index(key)
    signs = [v > 0 for v in values if v]
    if sum(a != b for a, b in zip(signs, signs[1:])) < 2:
        raise Reject("g turns only once, so there is nothing to compare")
    # In about a quarter of the questions the extreme is at the end and beats an earlier one.
    at_end = rng.random() < AT_END
    if where == 0 or (where == len(points) - 1) != at_end or g.count(key) > 1 or abs(key) < 3:
        raise Reject("the extreme is at the start, on the other side, repeated or too small")
    turning = 1 if greatest else -1
    earlier = [
        g[i]
        for i in range(1, len(points) - 1)
        if (g[i] - g[i - 1]) * turning > 0 and (g[i + 1] - g[i]) * turning < 0
    ]
    if at_end and not earlier:
        raise Reject("nothing to compare the end with")
    word = "greatest" if greatest else "least"
    last = points[-1]
    extreme = max(values) if greatest else min(values)
    if at_end:
        best = max(earlier) if greatest else min(earlier)
        kind = "maximum" if greatest else "minimum"
        first = (best, f"This is a relative {kind}. Compare it with the value at the end.")
    else:
        first = (g[-1], rf"This is \(g({last})\). g turns around before the end.")
    mistakes = [
        first,
        (extreme, rf"This is the {word} value of f, not of g.", VALUE_FOR),
        (
            _sizes(points, values) if greatest else -_sizes(points, values),
            "Area below the axis takes away from g."
            if greatest
            else "Area above the axis adds to g. Only the area below it takes away.",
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
            "g turns where f changes sign, so compare g there and at both ends.",
            rf"g({points[where]}) = {_sum(_areas(points[: where + 1], values[: where + 1]))}"
            rf" = {_num(key)}",
        ),
    )


H_IS = {
    "x": r"h(x) = x\,g(x)",
    "square": r"h(x) = x^{2} g(x)",
    "over": r"h(x) = \frac{g(x)}{x}",
}


def _product_value(rng: Random) -> Draft:
    """h'(c) for a product or quotient with g, whose value and derivative both come from f."""
    kind = rng.choice(("x", "x", "square", "over", "over"))
    step = rng.choice((1, 2))
    points = [step * i for i in range(5)]
    values = _piece_values(rng, 5)
    last = rng.choice((2, 3, 4))
    c = points[last]
    here = values[last]
    area = sum(_areas(points[: last + 1], values[: last + 1]))
    if not here or not area or min(values[: last + 1]) >= 0 or max(values[: last + 1]) <= 0:
        raise Reject("the signed area needs both signs")
    not_f = rf"\(g({c})\) is the area up to {c}, not the value \(f({c})\)."
    if kind == "over":
        top = c * here - area
        key = Fraction(top, c * c)
        mistakes = [
            (
                -key,
                "The quotient rule starts with the bottom times the derivative of the top.",
                CHAIN,
            ),
            (here, "The derivative of a quotient is not the quotient of the derivatives.", CHAIN),
            (Fraction(c * here + area, c * c), "The two terms of the top are subtracted.", CHAIN),
            (Fraction(top, c), "The bottom of the quotient rule is squared.", CHAIN),
            (Fraction(c * here - here, c * c), not_f, VALUE_FOR),
        ]
        rule = rf"h'({c}) = \frac{{{c}g'({c}) - g({c})}}{{{c}^{{2}}}}"
    else:
        power = 1 if kind == "x" else 2
        front, back = c**power, power * c ** (power - 1)
        key = Fraction(back * area + front * here)
        mistakes = [
            (
                front * here,
                r"The product rule has two terms: the one with \(g\) is missing.",
                CHAIN,
            ),
            (
                back * here,
                "The derivative of a product is not the product of the derivatives.",
                CHAIN,
            ),
            (back * area, r"The term with \(g' = f\) is missing.", CHAIN),
            (front * area, rf"This is \(h({c})\), not its derivative.", VALUE_FOR),
            (back * here + front * here, not_f, VALUE_FOR),
        ]
        first = rf"g({c})" if kind == "x" else mathwrite.term(back, f"g({c})")
        rule = rf"h'({c}) = {first} + {mathwrite.term(front, f'f({c})')}"
    different = {key, *(Fraction(row[0]) for row in mistakes)}
    if key.denominator > 16 or abs(key) > 200 or len(different) < 4:
        raise Reject("an awkward value")
    return _typed(
        [
            paragraph(LINEAR_F),
            _f_table(points, values),
            math(_g(0, "x", "f(t)"), display=True),
            math(H_IS[kind], display=True),
            paragraph(rf"What is \(h'({c})\)?"),
        ],
        key,
        mistakes,
        work(
            r"Differentiate h first; then \(g'\) is f from the table and g is an area.",
            rule,
            rf"g({c}) = {_sum(_areas(points[: last + 1], values[: last + 1]))} = {_num(area)}, "
            rf"\quad f({c}) = {here}",
            rf"h'({c}) = {_num(key)}",
        ),
    )


def draw_typed(rng: Random, level: str) -> Draft:
    families = {
        "easy": (_derivative_formula, _table_value),
        "medium": (_backwards, _chain_value),
        # Both limits moving is one question in four.
        "hard": (_two_limits_value, _greatest_value, _product_value),
    }[level]
    return drawn(families, rng, level)


# -- t2: chosen -------------------------------------------------------------


def _factor(root: int, letter: str = "t") -> str:
    return letter if root == 0 else rf"\left({mathwrite.shift(letter, root)}\right)"


def _turned(root: int) -> str:
    """The factor ``root - t``, for a positive root."""
    return rf"\left({root} - t\right)"


ASKS = {
    "up": r"On which of these is \(g\) increasing?",
    "down": r"On which of these is \(g\) decreasing?",
    "cup": r"On which of these is the graph of \(g\) concave up?",
    "cap": r"On which of these is the graph of \(g\) concave down?",
}


def _shape_back(rng: Random) -> Draft:
    """``_shape`` with x as the lower limit, so that every sign turns."""
    return _shape(rng, backwards=True)


def _shape(rng: Random, backwards: bool = False) -> Draft:
    """Where g rises, falls or bends, with f a quadratic in factors that opens up or down."""
    a = rng.randint(-6, 4)
    b = a + rng.choice((2, 4, 6, 8))
    middle = (a + b) // 2
    lower = rng.randint(-3, 3)
    opens_down = b > 0 and rng.random() < 0.5
    sign = -1 if backwards != opens_down else 1
    ask = rng.choice(("up", "down", "cup", "cap"))
    integrand = _factor(a) + (_turned(b) if opens_down else _factor(b))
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
    inner, outer = ("positive", "negative") if opens_down else ("negative", "positive")
    first, then = ("rising", "falling") if opens_down else ("falling", "rising")
    said = {
        between: rf"Between \({a}\) and \({b}\) the integrand is {inner}.",
        outside: rf"Below \({a}\) and above \({b}\) the integrand is {outer}.",
        left: rf"Left of \({middle}\) the integrand is {first}.",
        right: rf"Right of \({middle}\) the integrand is {then}.",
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
        explanation=[
            *work(
                "x is the lower limit, so g' is the integrand with a minus sign."
                if backwards
                else "x is the upper limit, so g' is the integrand.",
                rf"g'(x) = {'-' if backwards else ''}{_in_x(integrand)}",
            ),
            paragraph(said[key]),
        ],
        # The constant limit changes nothing in the question.
        identity=f"{ask} {a} {b} {opens_down} {backwards}",
    )


def _extreme(rng: Random) -> Draft:
    """Where g has a relative maximum or minimum: one root of the integrand is double."""
    a, b, c = sorted(rng.sample(range(-6, 7), 3))
    double = rng.choice((a, b, c))
    first, second = [root for root in (a, b, c) if root != double]
    # The lower limit is one of the four options, and the key as often as the others.
    lower = rng.choice((a, b, c, None))
    away = rng.choice([n for n in range(-6, 7) if n not in (a, b, c)])
    turned = max(first, second)
    negative = turned > 0 and rng.random() < 0.5
    want_max = rng.random() < 0.5
    square = rf"{_factor(double)}^{{2}}" if double else "t^{2}"
    factors = sorted([(first, _factor(first)), (second, _factor(second)), (double, square)])
    if negative:
        factors = [(root, _turned(root) if root == turned else tex) for root, tex in factors]
    integrand = "".join(tex for _, tex in factors)
    g = _g(away if lower is None else lower, "x", integrand)
    # With a plus sign f is positive outside the two simple roots, so g turns down at the first.
    key_root = first if want_max != negative else second
    other = second if key_root == first else first
    kind = "maximum" if want_max else "minimum"
    opposite = "minimum" if want_max else "maximum"
    wrong = [
        (other, rf"There \(g'\) changes sign the other way: a relative {opposite}.", AREA),
        (double, r"\(g'\) touches 0 there without changing sign, so g does not turn.", VALUE_FOR),
        (away, rf"\(g({away}) = 0\), but that does not make g turn there.", LOWER)
        if lower is None
        else (away, rf"\(g'({away})\) is not 0, so g does not turn there.", VALUE_FOR),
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
            rf"A relative {kind} of g is where g' changes from {change}.",
            rf"g'(x) = {_in_x(integrand)}",
        ),
        identity=f"{kind} {integrand}",
    )


def _both_signs(rng: Random) -> Draft:
    """Where g both rises or falls and bends up or down, for a quadratic integrand: f gives the
    one and its slope the other. The four intervals are the four cases."""
    p = rng.randint(-6, 3)
    q = p + rng.choice((2, 4, 6))
    middle = (p + q) // 2
    turn = rng.choice((1, -1))  # -1: the integrand is written the other way round
    rising, bent = rng.choice((True, False)), rng.choice((True, False))
    if turn > 0:
        integrand = _factor(p) + _factor(q)
    else:
        integrand = rf"-{_factor(p)}{_factor(q)}"
    # The sign of f and of f' on each piece, with the leading coefficient positive.
    pieces = (
        (_spans((None, p)), 1, -1),
        (_spans((p, middle)), -1, -1),
        (_spans((middle, q)), -1, 1),
        (_spans((q, None)), 1, 1),
    )
    wanted = (1 if rising else -1, 1 if bent else -1)
    told = []
    for text, value, slope in pieces:
        runs = "rises" if value * turn > 0 else "falls"
        bends = "up" if slope * turn > 0 else "down"
        told.append((text, (value * turn, slope * turn), f"Here g {runs} and bends {bends}."))
    (key,) = [text for text, signs, _ in told if signs == wanted]
    run = "increasing" if rising else "decreasing"
    bend = "concave up" if bent else "concave down"
    g = _g(rng.randint(-3, 3), "x", integrand)
    stem = [
        math(g, display=True),
        paragraph(rf"On which of these intervals is \(g\) both {run} and {bend}?"),
    ]
    product = _factor(p, "x") + _factor(q, "x")
    sign = "" if turn > 0 else "-"
    return Draft(
        stem=stem,
        answer=distract.choices(
            key,
            [(text, words, VALUE_FOR) for text, signs, words in told if signs != wanted],
            why=f"Here g' is {'positive' if rising else 'negative'} and g'' is "
            f"{'positive' if bent else 'negative'}.",
            show=lambda text: [paragraph(text)],
        ),
        explanation=work(
            "g' is the integrand, so its sign says whether g rises and its slope how g bends.",
            rf"g'(x) = {sign}{product}, \quad g''(x) = "
            rf"{mathwrite.linear(2 * turn, -turn * (p + q))}",
        ),
        identity=f"{p} {q} {turn} {run} {bend}",
    )


def _order(rng: Random) -> Draft:
    """Which of three values of g is the greatest or least, from the signs of f alone."""
    a = rng.randint(-5, 3)
    b = a + rng.choice((1, 2, 3, 4))
    c = b + rng.choice((1, 2, 3, 4))
    lower = rng.randint(-5, 5)
    signs = (rng.choice((1, -1)), rng.choice((1, -1)))
    greatest = rng.random() < 0.5
    # How g runs through a, b and c, seen from the sign of f.
    want = 1 if greatest else -1
    first, second = (sign * want for sign in signs)
    if (first, second) == (1, 1):
        best = c
    elif (first, second) == (-1, -1):
        best = a
    elif (first, second) == (1, -1):
        best = b
    else:
        best = None
    word = "greatest" if greatest else "least"
    named = ["positive" if sign > 0 else "negative" for sign in signs]
    runs = ["rises" if sign > 0 else "falls" for sign in signs]
    course = rf"\(g\) {runs[0]} from {a} to {b} and {runs[1]} from {b} to {c}"
    undecided = f"The signs of f do not decide which is {word}."

    def says(point: int) -> str:
        return rf"\(g({point})\) is the {word}."

    options = {point: says(point) for point in (a, b, c)} | {None: undecided}
    why_not = (
        f"{course}, so the areas would be needed."
        if best is None
        else rf"{course}, so \(g({best})\) is the {word}."
    )
    wrong = [
        (text, f"{course}, so the signs settle it." if point is None else why_not, VALUE_FOR)
        for point, text in options.items()
        if point != best
    ]
    stem = [
        paragraph(r"The function \(f\) is continuous, with the signs in the table."),
        table(
            [r"\(x\)", rf"\({a} < x < {b}\)", rf"\({b} < x < {c}\)"],
            [[r"\(f(x)\)", *named]],
        ),
        math(_g(lower, "x", "f(t)"), display=True),
        paragraph(rf"Which statement about \(g({a})\), \(g({b})\) and \(g({c})\) is true?"),
    ]
    return Draft(
        stem=stem,
        answer=distract.choices(
            options[best], wrong, why=why_not, show=lambda text: [paragraph(text)]
        ),
        explanation=work(
            f"g' = f, so g rises where f is positive and falls where it is negative: {course}.",
            r"g'(x) = f(x)",
        ),
        identity=f"{word} {a} {b} {c} {signs}",
    )


def _spans(*parts) -> str:
    """``x < -2`` or ``0 < x < 2`` for (low, high) pairs, None at an open end."""
    out = []
    for low, high in parts:
        if low is None:
            out.append(rf"\(x < {high}\)")
        elif high is None:
            out.append(rf"\(x > {low}\)")
        else:
            out.append(rf"\({low} < x < {high}\)")
    return " or ".join(out)


def _moving_top(rng: Random) -> Draft:
    """Where g rises or falls when the chain factor, or its absence, decides the answer. Both
    kinds print the same four sets, and each set is the key as often as any other."""
    kind = rng.choice(("square", "inside"))
    k = rng.choice((1, 2, 3, 4))
    turn = rng.choice((1, -1))  # -1: the integrand is written the other way round
    ask = rng.choice(("increasing", "decreasing"))
    up = turn == (1 if ask == "increasing" else -1)
    lower = rng.randint(-3, 3)
    root = k * k
    term = "t^{2}" if kind == "inside" else "t"
    body = f"{term} - {root}" if turn > 0 else f"{root} - {term}"
    upper = "x^{2}" if kind == "square" else "x"
    integrand = rf"\left({body}\right)"

    # Where g' is positive and where negative: with the factor 2x, and without it.
    three = (_spans((-k, 0), (k, None)), _spans((None, -k), (0, k)))
    two = (_spans((None, -k), (k, None)), _spans((-k, k)))
    at = 0 if up else 1
    turned = "Every sign is turned: check the sign of g' at one point."
    if kind == "square":
        key = three[at]
        wrong = [
            (three[1 - at], turned),
            (two[at], r"The factor \(2x\) of the chain rule is missing: it is negative for x < 0."),
            (two[1 - at], r"The factor \(2x\) is missing, and the signs are turned."),
        ]
        rate = rf"g'(x) = 2x\left({body.replace('t', 'x^{2}')}\right)"
    else:
        key = two[at]
        wrong = [
            (two[1 - at], turned),
            (three[at], r"There is no factor \(2x\): the upper limit is x."),
            (three[1 - at], r"There is no factor \(2x\), and the signs are turned."),
        ]
        rate = rf"g'(x) = {body.replace('t', 'x')}"
    g = _g(lower, upper, integrand)
    stem = [math(g, display=True), paragraph(rf"On which of these is \(g\) {ask}?")]
    return Draft(
        stem=stem,
        answer=distract.choices(
            key,
            [(text, words, CHAIN) for text, words in wrong],
            why=rf"Here \(g'\) is {'positive' if ask == 'increasing' else 'negative'}.",
            show=lambda text: [paragraph(text)],
        ),
        explanation=work(
            "Differentiate g with the upper limit's derivative, then find the sign.",
            rate,
        ),
        identity=f"{kind} {k} {turn} {ask}",
    )


def draw_choice(rng: Random, level: str) -> Draft:
    families = {
        "easy": (_shape, _order),
        "medium": (_extreme, _shape_back),
        "hard": (_both_signs, _moving_top),
    }[level]
    return drawn(families, rng, level)


# -- solving ----------------------------------------------------------------

_BOUNDS = re.compile(r"g\(x\) = \\int_\{(.*?)\}\^\{(.*?)\} (.*)\\,dt")


def _printed_g(tex: str) -> tuple:
    """A printed g as (lower limit, upper limit, integrand), each a function."""
    found = _BOUNDS.fullmatch(tex)
    if found is None:
        raise ValueError(f"a g this does not know: {tex!r}")
    lower, upper, integrand = found.groups()
    integrand = mathread.read_expr(integrand)

    def bound(text: str):
        expr = mathread.read_expr(text)
        return lambda x: expr(x=x) if expr.variables else expr()

    return bound(lower), bound(upper), lambda t: integrand(t=t)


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


def _rate_of_h(f, xs: list, stem: list, at: int) -> mpmath.mpf:
    """h' at a point, by the difference of h on each side, with g as an area."""
    found = _BOUNDS.fullmatch(stem[2]["tex"])
    if found is None or found[2] != "x" or found[3] != "f(t)":
        raise ValueError("a g this does not know")
    base = int(found[1])
    with mpmath.workdps(40):
        h = {
            H_IS["x"]: lambda x: x * _area(f, xs, base, x),
            H_IS["square"]: lambda x: x * x * _area(f, xs, base, x),
            H_IS["over"]: lambda x: _area(f, xs, base, x) / x,
        }[stem[3]["tex"]]
        step = mpmath.mpf(10) ** -15
        # One side only at the last entry, where the table stops.
        right = at + step if at < xs[-1] else mpmath.mpf(at)
        return (h(right) - h(at - step)) / (right - (at - step))


def solve_typed(q: Printed) -> mpmath.mpf:
    question = plain_text([q.stem[-1]])
    if plain_text(q.stem[:1]) == plain_text([paragraph(LINEAR_F)]):
        f, xs = _table_f(q.stem[1])
        if asked := re.fullmatch(r"What is \\\(h'\((\d+)\)\\\)\?", question):
            return _rate_of_h(f, xs, q.stem, int(asked[1]))
        found = _BOUNDS.fullmatch(q.stem[2]["tex"])
        if found is None or found[2] != "x" or found[3] != "f(t)":
            raise ValueError("a g this does not know")
        base = int(found[1])
        if asked := re.fullmatch(r"What is \\\(g\((-?\d+)\)\\\)\?", question):
            return _area(f, xs, base, int(asked[1]))
        asked = re.fullmatch(
            r"What is the (greatest|least) value of \\\(g\(x\)\\\) for "
            r"\\\(0 \\le x \\le (\d+)\\\)\?",
            question,
        )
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


def _solve_shape(q: Printed, kinds: tuple) -> list[str]:
    lower, upper, f = _printed_g(q.stem[0]["tex"])

    def rate(x):
        """g' from the limits: f(upper)·upper' - f(lower)·lower'."""
        return f(upper(x)) * mathread.derivative(upper, x) - f(lower(x)) * mathread.derivative(
            lower, x
        )

    # Whether each of ``kinds`` holds at half steps; where g' or g'' is 0 a point is an end.
    held = []
    for x in (mpmath.mpf(n) / 2 for n in range(-23, 28)):
        values = [
            rate(x) if kind in ("increasing", "decreasing") else mathread.derivative(rate, x)
            for kind in kinds
        ]
        if all(abs(value) > mpmath.mpf("1e-8") for value in values):
            holds = all(
                (value > 0) == (kind in ("increasing", "concave up"))
                for kind, value in zip(kinds, values)
            )
            held.append((x, holds))
    right = []
    for name, content in q.options:
        member = _members(plain_text(content))
        if all(member(x) == holds for x, holds in held):
            right.append(name)
    return right


def _solve_order(q: Printed, points: list) -> list[str]:
    """Tries every statement on functions with the printed signs and very different sizes."""
    _, signs_row = q.stem[1]["columns"], q.stem[1]["rows"][0]
    signs = [{"positive": 1, "negative": -1}[word] for word in signs_row[1:]]
    a, b, c = points
    found = []
    for sizes in ((1, 1), (1, 20), (20, 1)):
        areas = [mpmath.mpf(0)]
        for (low, high), sign, size in zip(((a, b), (b, c)), signs, sizes):
            piece = mpmath.quad(
                lambda t, low=low, high=high, sign=sign, size=size: (
                    sign * size * mpmath.sin(mpmath.pi * (t - low) / (high - low))
                ),
                [low, high],
            )
            areas.append(areas[-1] + piece)
        found.append(dict(zip(points, areas)))
    right = []
    for name, content in q.options:
        said = plain_text(content)
        claim = re.fullmatch(r"\\\(g\((-?\d+)\)\\\) is the (greatest|least)\.", said)
        if claim:
            pick = max if claim[2] == "greatest" else min
            if all(pick(values, key=values.get) == int(claim[1]) for values in found):
                right.append(name)
            continue
        word = re.fullmatch(r"The signs of f do not decide which is (greatest|least)\.", said)[1]
        pick = max if word == "greatest" else min
        if len({pick(values, key=values.get) for values in found}) > 1:
            right.append(name)
    return right


def solve_choice(q: Printed):
    question = plain_text([q.stem[-1]])
    if both := re.fullmatch(
        r"On which of these intervals is \\\(g\\\) both (increasing|decreasing) and "
        r"(concave up|concave down)\?",
        question,
    ):
        return _solve_shape(q, both.groups())
    if asked := re.fullmatch(
        r"Which statement about \\\(g\((-?\d+)\)\\\), \\\(g\((-?\d+)\)\\\) and "
        r"\\\(g\((-?\d+)\)\\\) is true\?",
        question,
    ):
        return _solve_order(q, [int(n) for n in asked.groups()])
    shape = re.fullmatch(
        r"On which of these is (?:\\\(g\\\) (increasing|decreasing)"
        r"|the graph of \\\(g\\\) (concave up|concave down))\?",
        question,
    )
    if shape:
        return _solve_shape(q, (shape[1] or shape[2],))
    asked = re.fullmatch(
        r"At which of these values of \\\(x\\\) does \\\(g\\\) have a relative "
        r"(maximum|minimum)\?",
        question,
    )
    if asked is None:
        raise ValueError("a question this does not know")
    lower, upper, f = _printed_g(q.stem[0]["tex"])
    if lower(1) != lower(2) or (upper(1), upper(2)) != (1, 2):
        raise ValueError("a relative extreme with another moving limit")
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


def _g_of(q) -> tuple:
    """f, the corners and g(x) = the integral from 0 of the graph printed first."""
    f, xs = read_graph(SKILL, q.stem[0])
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


def _s08(q) -> mpmath.mpf:
    """The greatest of g(x) - x over the corners and over where the graph crosses height 1."""
    if q.stem[2]["tex"] != "h(x) = g(x) - x":
        raise ValueError("an h this does not know")
    f, xs, g = _g_of(q)
    candidates = list(xs)
    for left, right in zip(xs, xs[1:]):
        if (f(left) - 1) * (f(right) - 1) < 0:
            candidates.append(left + (1 - f(left)) * (right - left) / (f(right) - f(left)))
    return max(g(x) - x for x in candidates)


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


def _as_defined(check: Callable, *lines: str) -> Callable:
    """``check``, refused when a line that defines g or h is not printed as written. The checks
    take the limits of g from here and not from the question, so a changed limit must stop them."""

    def read(q):
        printed = [
            plain_text([block]) if block["type"] == "paragraph" else block.get("tex")
            for block in q.stem
        ]
        for line in lines:
            if line not in printed:
                raise ValueError(f"the question no longer says: {line!r}")
        return check(q)

    return read


def _check_slope_of_g(q) -> mpmath.mpf:
    """The slope of the printed graph of g where the last line asks for f."""
    g, _ = read_graph(SKILL, q.stem[0])
    at = int(re.search(r"f\((\d+)\)", plain_text(q.stem[-1:]))[1])
    step = mpmath.mpf(1) / 1000
    return (g(at + step) - g(at - step)) / (2 * step)


def _check_order(q) -> str:
    """g by area, its derivatives by differences, against every printed order."""
    f, _, g = _g_of(q)
    step = mpmath.mpf(1) / 1000
    value = {
        "g(9)": g(9),
        "g'(9)": f(9),
        "g''(9)": (f(9 + step) - f(9 - step)) / (2 * step),
    }
    right = []
    for name, content in q.options.items():
        first, second, third = (value[part] for part in content[0]["tex"].split(" < "))
        if first < second < third:
            right.append(name)
    return _one(right)


def _check_between(q) -> mpmath.mpf:
    """g - h at a few points, which must agree."""
    f, xs = read_graph(SKILL, q.stem[0])
    found = [graph_area(f, xs, 0, x) - graph_area(f, xs, 6, x) for x in (0, 3, 7, 10)]
    if any(not mathread.close(found[0], value) for value in found):
        raise ValueError("the difference is not constant")
    return found[0]


def _check_zero_count(q) -> int:
    """Zeros of g at or between quarter steps."""
    f, xs = read_graph(SKILL, q.stem[0])
    values = [graph_area(f, xs, 2, mpmath.mpf(n) / 4) for n in range(41)]
    flat = [abs(value) < mpmath.mpf("1e-9") for value in values]
    crossings = sum(
        values[i] * values[i + 1] < 0 and not flat[i] and not flat[i + 1] for i in range(40)
    )
    return sum(flat) + crossings


def _check_composed(q) -> mpmath.mpf:
    """g(f(x) + 4) differenced at 5."""
    f, _, g = _g_of(q)
    with mpmath.workdps(50):
        step = mpmath.mpf("1e-12")
        value = (g(f(5 + step) + 4) - g(f(5 - step) + 4)) / (2 * step)
    return mpmath.nint(value * 10**6) / 10**6


def _check_never_positive(q) -> str:
    f, xs = read_graph(SKILL, q.stem[0])
    right = []
    for name, content in q.options.items():
        start = int(content[0]["tex"].removeprefix("a = "))
        if all(graph_area(f, xs, start, mpmath.mpf(n) / 4) <= 1e-9 for n in range(41)):
            right.append(name)
    return _one(right)


G_FROM_0 = r"Let \(g(x) = \int_{0}^{x} f(t)\,dt\)."
G_SHOWN = r"Let \(g(x) = \int_{0}^{x} f(t)\,dt\), where the graph of \(f\) is shown."

CHECKS = {
    "s01": _as_defined(
        _value_asked,
        r"The graph of \(f\) is five straight segments. Let \(g(x) = \int_{0}^{x} f(t)\,dt\).",
    ),
    "s02": _as_defined(
        _value_asked,
        r"An accumulation function starts at 0 here: \(g(x) = \int_{0}^{x} f(t)\,dt\). "
        "The input may lie left of the start.",
    ),
    "s03": when_asked(
        r"At which of these values of \(x\) is \(g\) greatest on \(0 \le x \le 8\)?", _s03, G_SHOWN
    ),
    "s04": when_asked(
        r"At which values of \(x\), with \(0 < x < 8\), does the graph of \(g\) have a point of "
        "inflection?",
        _s04,
        G_SHOWN,
    ),
    "s05": when_asked(
        r"What is \(h''(1)\)?",
        _s05,
        r"With \(f\) as drawn, define \(g(x) = \int_{0}^{x} f(t)\,dt\) and then \(h(x) = g(2x)\).",
    ),
    "s06": when_asked(
        r"Which line is tangent to the graph of \(g\) where \(x = 4\)?",
        _s06,
        r"The function \(g\) gathers the signed area under this graph from 0, so "
        r"\(g(x) = \int_{0}^{x} f(t)\,dt\).",
    ),
    "s07": when_asked(
        "Which must be true?",
        _s07,
        r"The function \(f\) is positive and decreasing for all \(x\), and "
        r"\(g(x) = \int_{0}^{x} f(t)\,dt\).",
    ),
    "s08": when_asked(
        r"What is the greatest value of \(h(x)\) for \(0 \le x \le 8\)? "
        "Give a fraction or a decimal to three places.",
        _as_defined(_s08, r"g(x) = \int_{0}^{x} f(t)\,dt", "h(x) = g(x) - x"),
    ),
    "s09": when_asked(
        r"What is \(f(5)\)?",
        _check_slope_of_g,
        r"The graph of \(g\) is shown, where \(g(x) = \int_{1}^{x} f(t)\,dt\) and \(f\) is "
        r"continuous for \(4 < x < 6\).",
    ),
    "s11": when_asked("Which of these orders is correct?", _check_order, G_FROM_0),
    "s12": when_asked(
        r"The difference \(g(x) - h(x)\) has the same value for every \(x\). What is that value?",
        _check_between,
        r"Let \(g(x) = \int_{0}^{x} f(t)\,dt\) and \(h(x) = \int_{6}^{x} f(t)\,dt\).",
    ),
    "s14": when_asked(
        r"For how many values of \(x\) with \(0 \le x \le 10\) is \(g(x) = 0\)?",
        _check_zero_count,
        r"Let \(g(x) = \int_{2}^{x} f(t)\,dt\).",
    ),
    "s15": when_asked(
        r"What is \(k'(5)\)?", _as_defined(_check_composed, "k(x) = g(f(x) + 4)"), G_FROM_0
    ),
    "s16": when_asked(
        r"For which of these values of \(a\) is \(g(x) \le 0\) for every \(x\) from 0 to 10?",
        _check_never_positive,
        r"For a constant \(a\) from 0 to 10, let \(g(x) = \int_{a}^{x} f(t)\,dt\).",
    ),
}
