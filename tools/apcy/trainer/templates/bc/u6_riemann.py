r"""Variants for Calculus BC, ``bc-u6-riemann``.

``t1`` is typed: a left or right sum (easy), a midpoint sum or a trapezoidal sum with unequal
widths (medium), the difference of a right and a left sum or a missing table entry (hard).
``t2`` is chosen: which expression or which kind of sum (easy, medium), over or under, and the
order of the sums against the integral (hard).

``draw`` adds the pieces it means. ``solve`` reads the printed table or formula, builds the
partition again and takes each sum from its definition; for over and under it tries functions
that have the stated properties.
"""

from __future__ import annotations

import hashlib
import re
from fractions import Fraction
from pathlib import Path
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
from apcy.trainer.templates.bc._shared import nonzero, operand, work
from apcy.trainer.templates.bc._u6 import (
    by_level,
    definite,
    options,
    read_graph,
    value_typed,
    when_asked,
)

SKILL = "bc-u6-riemann"
AUTHOR = "sonnet-5.6"
_CONTENT = Path(__file__).resolve().parents[5] / "trainer" / "content" / "bc" / SKILL

WIDTH = "width"
SIDE = "which-end"
HEIGHTS = "trapezoid-mid"
SHAPE = "shape-rule"


def _num(value) -> str:
    return mathwrite.number(Fraction(value))


def _table(xs: list, ys: list) -> dict:
    return table(
        [r"\(x\)", *(rf"\({x}\)" for x in xs)],
        [[r"\(f(x)\)", *(y if isinstance(y, str) else rf"\({y}\)" for y in ys)]],
    )


def _points(rng: Random, count: int, step: int) -> tuple:
    start = rng.randint(-2, 4)
    xs = [start + step * i for i in range(count)]
    ys = [rng.randint(1, 15) for _ in range(count)]
    if len(set(ys)) < count - 1:
        raise Reject("too many equal values")
    return xs, ys


def _left(xs, ys):
    return sum((xs[i + 1] - xs[i]) * ys[i] for i in range(len(xs) - 1))


def _right(xs, ys):
    return sum((xs[i + 1] - xs[i]) * ys[i + 1] for i in range(len(xs) - 1))


def _trapezoid(xs, ys):
    return Fraction(_left(xs, ys) + _right(xs, ys), 2)


def _products(widths: list, heights: list) -> str:
    return " + ".join(rf"{w} \cdot {operand(h)}" for w, h in zip(widths, heights))


def _asked(kind: str, n: int, a: int, b: int) -> str:
    return (
        rf"What is the {kind} sum with {n} subintervals for "
        rf"\(\int_{{{a}}}^{{{b}}} f(x)\,dx\)?"
    )


# -- t1 easy ----------------------------------------------------------------


def _table_sum(rng: Random) -> Draft:
    """A left or right sum from a table with equal widths."""
    side = rng.choice(("left", "right"))
    step, n = rng.choice((2, 3, 4)), rng.choice((3, 4))
    xs, ys = _points(rng, n + 1, step)
    chosen, other = (_left, _right) if side == "left" else (_right, _left)
    used = ys[:-1] if side == "left" else ys[1:]
    key = chosen(xs, ys)
    stem = [_table(xs, ys), paragraph(_asked(f"{side} Riemann", n, xs[0], xs[-1]))]
    wrong = [
        (other(xs, ys), f"A {side} sum takes the {side} end of each subinterval.", SIDE),
        (sum(used), rf"Each height is multiplied by the width, {step}.", WIDTH),
        (sum(ys) * step, f"All {n + 1} heights were used. There are only {n} rectangles.", SIDE),
        (_trapezoid(xs, ys), "This is the trapezoidal sum.", HEIGHTS),
    ]
    return value_typed(
        stem,
        key,
        wrong,
        work(
            f"Each rectangle is {step} wide with the height at its {side} end.",
            rf"{_products([step] * n, used)} = {key}",
        ),
    )


def _formula_sum(rng: Random) -> Draft:
    """A left or right sum of a formula."""
    side = rng.choice(("left", "right"))
    n, step = rng.choice(((3, 1), (4, 1), (3, 2), (2, 3)))
    a = rng.randint(0, 2)
    b = a + n * step
    c = nonzero(rng, -4, 6)
    p = rng.choice((1, 1, 2))
    body = mathwrite.polynomial({2: p, 0: c})
    xs = [a + step * i for i in range(n + 1)]
    ys = [p * x * x + c for x in xs]
    chosen, other = (_left, _right) if side == "left" else (_right, _left)
    used = ys[:-1] if side == "left" else ys[1:]
    key = chosen(xs, ys)
    stem = [
        math(rf"f(x) = {body}", display=True),
        paragraph(_asked(f"{side} Riemann", n, a, b)),
    ]
    wrong = [
        (other(xs, ys), f"A {side} sum takes the {side} end of each subinterval.", SIDE),
        (sum(ys) * step, f"All {n + 1} heights were used. There are only {n} rectangles.", SIDE),
        (_trapezoid(xs, ys), "This is the trapezoidal sum.", HEIGHTS),
    ]
    if step != 1:
        wrong.insert(1, (sum(used), rf"Each height is multiplied by the width, {step}.", WIDTH))
    return value_typed(
        stem,
        key,
        wrong,
        work(
            f"The width is {step}, and the heights are f at the {side} ends.",
            rf"{_products([step] * n, used)} = {key}",
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _midpoint(rng: Random) -> Draft:
    """A midpoint sum from a table that also lists the ends."""
    step, n = rng.choice((1, 2, 3)), rng.choice((2, 3))
    xs, ys = _points(rng, 2 * n + 1, step)
    heights = ys[1::2]
    ends = ys[::2]
    end_points = xs[::2]
    key = 2 * step * sum(heights)
    stem = [_table(xs, ys), paragraph(_asked("midpoint Riemann", n, xs[0], xs[-1]))]
    wrong = [
        (step * sum(heights), rf"Each subinterval is {2 * step} wide, not {step}.", WIDTH),
        (
            _trapezoid(end_points, ends),
            "This is the trapezoidal sum on the same subintervals.",
            HEIGHTS,
        ),
        (_left(end_points, ends), "This takes the left ends, not the midpoints.", SIDE),
        (step * sum(ys[:-1]), f"This is a left sum with {2 * n} subintervals.", HEIGHTS),
    ]
    return value_typed(
        stem,
        key,
        wrong,
        work(
            f"With {n} subintervals each is {2 * step} wide; the heights are at the midpoints.",
            rf"{_products([2 * step] * n, heights)} = {key}",
        ),
    )


def _uneven(rng: Random) -> Draft:
    """A trapezoidal sum with unequal widths."""
    widths = [rng.choice((1, 2, 3, 4, 5)) for _ in range(3)]
    if len(set(widths)) < 2:
        raise Reject("equal widths")
    xs = [rng.randint(0, 3)]
    for width in widths:
        xs.append(xs[-1] + width)
    ys = [rng.randint(1, 14) for _ in xs]
    key = _trapezoid(xs, ys)
    stem = [_table(xs, ys), paragraph(_asked("trapezoidal", 3, xs[0], xs[-1]))]
    average = Fraction(xs[-1] - xs[0], 3)
    wrong = [
        (
            average * (Fraction(ys[0] + ys[-1], 2) + ys[1] + ys[2]),
            "The equal-width formula was used. Take each width from the table.",
            WIDTH,
        ),
        (2 * key, "The area of a trapezoid averages the two heights.", HEIGHTS),
        (_left(xs, ys), "This is the left sum.", HEIGHTS),
        (_right(xs, ys), "This is the right sum.", HEIGHTS),
    ]
    steps = " + ".join(
        rf"{w} \cdot \frac{{{ys[i]} + {ys[i + 1]}}}{{2}}" for i, w in enumerate(widths)
    )
    return value_typed(
        stem,
        key,
        wrong,
        work("Each trapezoid has its own width.", rf"{steps} = {_num(key)}"),
    )


# -- t1 hard ----------------------------------------------------------------


def _difference(rng: Random) -> Draft:
    """Right sum less left sum, where all but the end values cancel."""
    n = rng.choice((5, 6, 8, 10, 12, 20, 25, 50, 100))
    a = rng.randint(0, 4)
    width = rng.choice((1, 2, 3, 4, 6, 10))
    b = a + width
    start, end = rng.sample(range(-6, 25), 2)
    key = Fraction(width * (end - start), n)
    said = (
        rf"The function \(f\) is continuous with \(f({a}) = {start}\) and \(f({b}) = {end}\). "
        rf"Both sums below use {n} equal subintervals for \(\int_{{{a}}}^{{{b}}} f(x)\,dx\)."
    )
    stem = [paragraph(said), paragraph("What is the right sum minus the left sum?")]
    wrong = [
        (-key, "This is the left sum minus the right sum.", SIDE),
        (end - start, rf"Each rectangle is \(\frac{{{width}}}{{{n}}}\) wide.", WIDTH),
        (Fraction(width * (end + start), n), "The end heights are subtracted, not added.", SIDE),
        (
            Fraction(width * (end - start), 2 * n),
            "Only a trapezoidal sum halves. R minus L is not divided by 2.",
            HEIGHTS,
        ),
        (Fraction(end - start, n), "The width is the length of the interval over n.", WIDTH),
    ]
    return value_typed(
        stem,
        key,
        wrong,
        work(
            "The two sums share every height but the first and the last.",
            rf"R - L = \Delta x \left(f({b}) - f({a})\right)",
            rf"R - L = \frac{{{width}}}{{{n}}}\left({end} - {operand(start)}\right) = {_num(key)}",
        ),
    )


def _missing(rng: Random) -> Draft:
    """A table entry from the value of a trapezoidal sum with unequal widths."""
    widths = [rng.choice((1, 2, 3, 4)) for _ in range(3)]
    xs = [rng.randint(0, 3)]
    for width in widths:
        xs.append(xs[-1] + width)
    ys = [rng.randint(1, 12) for _ in xs]
    at = rng.choice((1, 2))
    missing = ys[at]
    total = _trapezoid(xs, ys)
    if total.denominator > 2 or len(set(widths)) < 2:
        raise Reject("an awkward sum or equal widths")
    shown = [y if i != at else r"\(k\)" for i, y in enumerate(ys)]
    stem = [
        _table(xs, shown),
        paragraph(
            rf"The trapezoidal sum with 3 subintervals for "
            rf"\(\int_{{{xs[0]}}}^{{{xs[-1]}}} f(x)\,dx\) "
            rf"is \({_num(total)}\)."
        ),
        paragraph(r"What is \(k\)?"),
    ]
    share = Fraction(widths[at - 1] + widths[at], 2)
    rest = total - share * missing
    average = Fraction(xs[-1] - xs[0], 3)
    others = average * (Fraction(ys[0] + ys[-1], 2) + ys[1] + ys[2] - missing)
    wrong = [
        (
            (total - others) / average,
            "The equal-width formula was used, but the widths differ.",
            WIDTH,
        ),
        ((total - rest) / (2 * share), "k stands in two trapezoids, each with a half.", HEIGHTS),
        (
            (total - rest) / (2 * widths[at - 1]) * 1,
            "k is a side of two trapezoids of different widths.",
            WIDTH,
        ),
    ]
    wrong = [row for row in wrong if Fraction(row[0]).denominator <= 10]
    return value_typed(
        stem,
        missing,
        wrong,
        work(
            "k is a side of the two trapezoids beside it: collect its share.",
            rf"{_num(total)} = {_num(rest)} + {mathwrite.term(share, 'k')}",
            rf"k = {missing}",
        ),
    )


# -- t2: chosen -------------------------------------------------------------

ROOTS = (r"\sqrt{x}", r"\frac{1}{x}", r"\ln x", r"e^{x}", r"\sin x")


def _at(body: str, x) -> str:
    """The formula with a number put in for x."""
    if body == r"\sqrt{x}":
        return rf"\sqrt{{{x}}}"
    if body == r"\frac{1}{x}":
        below = Fraction(x) if isinstance(x, int) else mathread.read_expr(x)()
        if below == 1:
            return "1"
        back = 1 / Fraction(float(below)).limit_denominator(1000)
        return mathwrite.number(back)
    if body == r"e^{x}":
        return "e" if str(x) == "1" else rf"e^{{{x}}}"
    return body.replace("x", str(x))


def _expression(rng: Random) -> Draft:
    """The expression for a left or right sum: which ends, and what multiplies."""
    body = rng.choice(ROOTS)
    side = rng.choice(("left", "right"))
    step = rng.choice((2, 3, Fraction(1, 2)))
    n = 3
    a = rng.randint(1, 4)
    xs = [a + step * i for i in range(n + 1)]
    b = xs[-1]

    def form(front, points) -> str:
        inside = " + ".join(_at(body, _num(x)) for x in points)
        return inside if front == 1 else rf"{_num(front)}\left({inside}\right)"

    ends = {"left": xs[:-1], "right": xs[1:]}
    other = "right" if side == "left" else "left"
    # The wrong factor is the whole length, or no width at all.
    length = 1 if rng.random() < 0.5 else b - a
    key = form(step, ends[side])
    turned = f"A {side} sum takes the {side} end of each subinterval."
    wide = rf"Each height is multiplied by the width of a rectangle, \({_num(step)}\)."
    wrong = [
        (form(step, ends[other]), turned, SIDE),
        (form(length, ends[side]), wide, WIDTH),
        (form(length, ends[other]), f"{wide} {turned}", WIDTH),
    ]
    stem = [
        paragraph(
            rf"Which of these is the {side} Riemann sum with {n} equal subintervals for "
            rf"\({definite(a, _num(b), body)}\)?"
        )
    ]
    return options(
        stem,
        key,
        wrong,
        "Width times the sum of the heights.",
        work(rf"The width is {_num(step)}.", key),
    )


def _named(rng: Random) -> Draft:
    """Which kind of sum a printed line of numbers is."""
    step = rng.choice((2, 3))
    xs, ys = _points(rng, 7, step)
    wide = 2 * step
    kinds = {
        "left": rf"{wide}\left({ys[0]} + {ys[2]} + {ys[4]}\right)",
        "right": rf"{wide}\left({ys[2]} + {ys[4]} + {ys[6]}\right)",
        "midpoint": rf"{wide}\left({ys[1]} + {ys[3]} + {ys[5]}\right)",
        "trapezoidal": rf"{step}\left({ys[0]} + 2 \cdot {ys[2]} + 2 \cdot {ys[4]} + {ys[6]}\right)",
    }
    values = [
        ys[0] + ys[2] + ys[4],
        ys[2] + ys[4] + ys[6],
        ys[1] + ys[3] + ys[5],
        Fraction(ys[0] + 2 * ys[2] + 2 * ys[4] + ys[6], 2),
    ]
    if len(set(values)) < 4:
        raise Reject("two sums of one value")
    key = rng.choice(tuple(kinds))

    def says(kind: str) -> str:
        article = "A midpoint" if kind == "midpoint" else f"A {kind}"
        return f"{article} sum"

    heights = {
        "left": "A left sum uses the values at 1st, 3rd and 5th entries.",
        "right": "A right sum uses the 3rd, 5th and 7th entries.",
        "midpoint": "A midpoint sum uses the 2nd, 4th and 6th entries.",
        "trapezoidal": "A trapezoidal sum counts the inner ends twice.",
    }
    wrong = [(says(kind), heights[kind], SIDE) for kind in kinds if kind != key]
    stem = [
        _table(xs, ys),
        math(kinds[key], display=True),
        paragraph(
            rf"This estimates \(\int_{{{xs[0]}}}^{{{xs[-1]}}} f(x)\,dx\) with 3 subintervals. "
            "Which sum is it?"
        ),
    ]
    return options(
        stem,
        says(key),
        wrong,
        heights[key],
        work("Match the numbers with the table entries.", kinds[key]),
        words=True,
    )


TAKES = {
    "left": "A left sum takes the left end of each subinterval.",
    "right": "A right sum takes the right end of each subinterval.",
    "midpoint": "A midpoint sum takes the middle of each subinterval.",
}


def _unequal_expression(rng: Random) -> Draft:
    """The expression for a sum on two subintervals of different widths."""
    a = rng.randint(0, 4)
    u, v = rng.sample((2, 4, 6), 2)
    c = a + u
    b = c + v
    points = {"left": (a, c), "right": (c, b), "midpoint": ((a + c) // 2, (c + b) // 2)}
    kind = rng.choice(tuple(points))
    other = rng.choice([name for name in points if name != kind])

    def form(first: int, second: int, name: str) -> str:
        p, q = points[name]
        return rf"{first} \cdot f({p}) + {second} \cdot f({q})"

    own = "Each rectangle has its own width: the two are swapped here."
    key = form(u, v, kind)
    wrong = [
        (form(v, u, kind), own, WIDTH),
        (form(u, v, other), TAKES[kind], SIDE),
        (form(v, u, other), f"{own} {TAKES[kind]}", SIDE),
    ]
    stem = [
        math(definite(a, b, "f(x)"), display=True),
        paragraph(rf"A {kind} sum is taken with two subintervals, which meet at \(x = {c}\)."),
        paragraph("Which of these is that sum?"),
    ]
    return options(
        stem,
        key,
        wrong,
        "Each height is taken where the rule says and multiplied by its own width.",
        work("Find each subinterval, its width and the point where the height is read.", key),
    )


SUMS = ("left", "right", "midpoint", "trapezoidal")
OVER = {
    ("increasing", "greater"): "right",
    ("increasing", "less"): "left",
    ("decreasing", "greater"): "left",
    ("decreasing", "less"): "right",
    ("concave up", "greater"): "trapezoidal",
    ("concave up", "less"): "midpoint",
    ("concave down", "greater"): "midpoint",
    ("concave down", "less"): "trapezoidal",
}


def _sides(rng: Random) -> tuple:
    a = rng.randint(-3, 4)
    b = a + rng.randint(2, 7)
    return a, b, rng.choice((3, 4, 5, 6, 8, 10)), rng.choice(("greater", "less"))


def _monotone(rng: Random) -> Draft:
    """One property, one of the four sums it settles."""
    prop = rng.choice(("increasing", "decreasing", "concave up", "concave down"))
    a, b, n, way = _sides(rng)
    key = OVER[prop, way]
    ends = prop.endswith("ing")
    rule = (
        "Rising or falling decides the left and right sums, not the others."
        if ends
        else "Bending decides the trapezoidal and midpoint sums, not the others."
    )
    other = "less" if way == "greater" else "greater"
    partner = OVER[prop, other]
    subject = f"For f {prop}" if ends else f"For a graph that is {prop}"
    turned = f"{subject}, the {partner} sum is the one {other} than the integral."
    wrong = [
        (
            f"The {kind} sum",
            turned if kind == partner else f"{rule} Sketch one subinterval.",
            SHAPE,
        )
        for kind in SUMS
        if kind != key
    ]
    stem = [
        paragraph(
            rf"The graph of \(f\) is {prop} for \({a} < x < {b}\), and \(f\) is positive."
            if not ends
            else rf"The function \(f\) is {prop} and positive for \({a} < x < {b}\)."
        ),
        paragraph(
            rf"Which sum with {n} equal subintervals is certain to be {way} than "
            rf"\(\int_{{{a}}}^{{{b}}} f(x)\,dx\)?"
        ),
    ]
    steps = [paragraph(rule), paragraph(f"It is the {key} sum.")]
    return options(stem, f"The {key} sum", wrong, rule, steps, identity=f"{prop} {way}", words=True)


def _bending(rng: Random) -> Draft:
    """Both properties: one sum from the direction and one from the bend."""
    moves = rng.choice(("increasing", "decreasing"))
    bend = rng.choice(("concave up", "concave down"))
    a, b, n, way = _sides(rng)
    first, second = OVER[moves, way], OVER[bend, way]

    def says(one: str, two: str) -> str:
        return f"The {one} and {two} sums"

    swap = {"left": "right", "right": "left", "midpoint": "trapezoidal", "trapezoidal": "midpoint"}
    direction = f"For f {moves}, the {first} sum is the one {way} than the integral."
    shape = f"For a graph that is {bend}, the {second} sum is the one {way} than the integral."
    wrong = [
        (says(swap[first], second), direction, SHAPE),
        (says(first, swap[second]), shape, SHAPE),
        (says(swap[first], swap[second]), f"{direction} {shape}", SHAPE),
    ]
    stem = [
        paragraph(
            rf"The function \(f\) is positive and {moves}, with a graph that is {bend}, for "
            rf"\({a} < x < {b}\)."
        ),
        paragraph(
            rf"Which two sums with {n} equal subintervals are certain to be {way} than "
            rf"\(\int_{{{a}}}^{{{b}}} f(x)\,dx\)?"
        ),
    ]
    steps = [paragraph(direction), paragraph(shape)]
    return options(
        stem,
        says(first, second),
        wrong,
        "The direction settles one sum and the bend another.",
        steps,
        identity=f"{moves} {bend} {way}",
        words=True,
    )


def _order(rng: Random) -> Draft:
    """Left, right, trapezoidal and the integral in order."""
    rises = rng.random() < 0.5
    up = rng.random() < 0.5
    a = rng.randint(-3, 4)
    b = a + rng.randint(2, 7)
    n = rng.choice((3, 4, 5, 6, 8))

    def chain(rises: bool, up: bool) -> str:
        low, high = ("L", "R") if rises else ("R", "L")
        first, second = ("I", "T") if up else ("T", "I")
        return f"{low} < {first} < {second} < {high}"

    key = chain(rises, up)
    bend = "T lies above I when the graph is concave up, and below it when concave down."
    end = "The left sum is the lower one for a rising f, and the higher one for a falling f."
    wrong = [
        (chain(not rises, up), end, SHAPE),
        (chain(rises, not up), bend, SHAPE),
        (chain(not rises, not up), f"{end} {bend}", SHAPE),
    ]
    moves = "increasing" if rises else "decreasing"
    prop = f"{moves}, with a graph that is concave {'up' if up else 'down'},"
    stem = [
        paragraph(rf"The function \(f\) is positive and {prop} for \({a} < x < {b}\)."),
        paragraph(
            rf"\(L\), \(R\) and \(T\) are the left, right and trapezoidal sums with {n} equal "
            rf"subintervals, and \(I = \int_{{{a}}}^{{{b}}} f(x)\,dx\). Which order is right?"
        ),
    ]
    return options(
        stem,
        key,
        wrong,
        "The ends follow the direction, and T against I follows the bend.",
        work("Decide the two questions one at a time.", key),
        identity=f"{rises} {up}",
    )


# -- levels -----------------------------------------------------------------

T1 = {
    "easy": (_table_sum, _formula_sum),
    "medium": (_midpoint, _uneven),
    # A missing entry is rare.
    "hard": (_difference, _difference, _missing),
}
T2 = {
    "easy": (_expression, _named),
    "medium": (_monotone, _unequal_expression),
    "hard": (_bending, _order),
}


def draw_typed(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_choice(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------


def _cells(row: list) -> list:
    return [cell.removeprefix(r"\(").removesuffix(r"\)") for cell in row[1:]]


def _read(block: dict) -> tuple:
    return [int(x) for x in _cells(block["columns"])], _cells(block["rows"][0])


def _sum(kind: str, f, a, b, n: int):
    """The sum of the named kind, from its definition."""
    width = (mpmath.mpf(b) - a) / n
    ends = [a + width * i for i in range(n + 1)]
    if kind == "left":
        return sum(f(x) for x in ends[:-1]) * width
    if kind == "right":
        return sum(f(x) for x in ends[1:]) * width
    if kind == "midpoint":
        return sum(f((ends[i] + ends[i + 1]) / 2) for i in range(n)) * width
    return sum(f(ends[i]) + f(ends[i + 1]) for i in range(n)) * width / 2


def _trapezoids(xs: list, ys: list):
    return sum(
        (xs[i + 1] - xs[i]) * (ys[i] + ys[i + 1]) / mpmath.mpf(2) for i in range(len(xs) - 1)
    )


def solve_typed(q: Printed) -> mpmath.mpf:
    question = plain_text(q.stem[-1:])
    said = plain_text(q.stem[:1])
    if question == "What is the right sum minus the left sum?":
        found = re.fullmatch(
            r"The function \\\(f\\\) is continuous with \\\(f\((-?\d+)\) = (-?\d+)\\\) and "
            r"\\\(f\((-?\d+)\) = (-?\d+)\\\)\. Both sums below use (\d+) equal subintervals for "
            r"\\\(\\int_\{(-?\d+)\}\^\{(-?\d+)\} f\(x\)\\,dx\\\)\.",
            said,
        )
        a, start, b, end, n, low, high = map(int, found.groups())
        if (a, b) != (low, high):
            raise ValueError("values at other points than the limits")

        def f(x):
            return start + (end - start) * ((x - a) / mpmath.mpf(b - a)) ** 3

        return _sum("right", f, a, b, n) - _sum("left", f, a, b, n)
    if question == r"What is \(k\)?":
        xs, cells = _read(q.stem[0])
        total = re.fullmatch(
            r"The trapezoidal sum with 3 subintervals for \\\(\\int_\{.*?\\\) is \\\((.*)\\\)\.",
            plain_text(q.stem[1:2]),
        )
        total = mathread.read_expr(total[1])()

        def off(k):
            return _trapezoids(xs, [k if c == "k" else int(c) for c in cells]) - total

        return -off(0) / (off(1) - off(0))
    found = re.fullmatch(
        r"What is the (left Riemann|right Riemann|midpoint Riemann|trapezoidal) sum with (\d+) "
        r"subintervals for \\\(\\int_\{(-?\d+)\}\^\{(-?\d+)\} f\(x\)\\,dx\\\)\?",
        question,
    )
    kind, n, a, b = found[1].split()[0], int(found[2]), int(found[3]), int(found[4])
    if q.stem[0]["type"] == "table":
        xs, cells = _read(q.stem[0])
        ys = [int(c) for c in cells]
        if (xs[0], xs[-1]) != (a, b):
            raise ValueError("a table that does not cover the interval")
        if kind == "trapezoidal":
            if len(xs) != n + 1:
                raise ValueError("another number of subintervals")
            return _trapezoids(xs, ys)
        entries = dict(zip(xs, ys))

        def f(x):
            return mpmath.mpf(entries[int(mpmath.nint(x))])

        return _sum(kind, f, a, b, n)
    formula = q.stem[0]["tex"].removeprefix("f(x) = ")
    expr = mathread.read_expr(formula)
    return _sum(kind, lambda x: expr(x=x), a, b, n)


def _solve_expression(q: Printed) -> list[str]:
    found = re.fullmatch(
        r"Which of these is the (left|right) Riemann sum with 3 equal subintervals for "
        r"\\\(\\int_\{(.*?)\}\^\{(.*?)\} (.*)\\,dx\\\)\?",
        plain_text(q.stem[-1:]),
    )
    side, low, high, body = found.groups()
    expr = mathread.read_expr(body)
    a, b = mathread.read_expr(low)(), mathread.read_expr(high)()
    truth = _sum(side, lambda x: expr(x=x), a, b, 3)
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        if abs(mathread.read_expr(tex)() - truth) < mpmath.mpf("1e-8") * max(1, abs(truth)):
            right.append(name)
    return right


def _solve_named(q: Printed) -> list[str]:
    xs, cells = _read(q.stem[0])
    ys = [int(c) for c in cells]
    printed = mathread.read_expr(q.stem[1]["tex"])()
    entries = dict(zip(xs, ys))

    def f(x):
        return mpmath.mpf(entries[int(mpmath.nint(x))])

    right = []
    for name, content in q.options:
        kind = re.fullmatch(r"A (left|right|midpoint|trapezoidal) sum", plain_text(content))[1]
        if abs(_sum(kind, f, xs[0], xs[-1], 3) - printed) < mpmath.mpf("1e-9"):
            right.append(name)
    return right


def _solve_unequal(q: Printed) -> list[str]:
    found = re.fullmatch(r"\\int_\{(\d+)\}\^\{(\d+)\} f\(x\)\\,dx", q.stem[0]["tex"])
    a, b = int(found[1]), int(found[2])
    said = re.fullmatch(
        r"A (left|right|midpoint) sum is taken with two subintervals, which meet at "
        r"\\\(x = (\d+)\\\)\.",
        plain_text(q.stem[1:2]),
    )
    kind, c = said[1], mpmath.mpf(said[2])

    def f(x):
        return mpmath.exp(mpmath.mpf(x) / 7) + mpmath.mpf(x) ** 2

    place = {"left": 0, "right": 1, "midpoint": mpmath.mpf(1) / 2}[kind]
    truth = sum((high - low) * f(low + place * (high - low)) for low, high in ((a, c), (c, b)))
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        terms = re.findall(r"(\d+) \\cdot f\((\d+)\)", tex)
        value = sum(int(width) * f(int(point)) for width, point in terms)
        if len(terms) == 2 and abs(value - truth) < mpmath.mpf("1e-9") * abs(truth):
            right.append(name)
    return right


# Positive functions on [0, 1] with a stated direction and bend, and a straight line each way.
SHAPES = {
    ("increasing", "concave up"): (lambda t: mpmath.exp(3 * t), lambda t: t**2 + 1),
    ("increasing", "concave down"): (
        lambda t: mpmath.sqrt(t + mpmath.mpf("0.001")),
        lambda t: 2 - (1 - t) ** 2,
    ),
    ("decreasing", "concave up"): (lambda t: mpmath.exp(-3 * t), lambda t: (1 - t) ** 2 + 1),
    ("decreasing", "concave down"): (
        lambda t: 2 - t**3,
        lambda t: mpmath.sqrt(mpmath.mpf("1.001") - t),
    ),
}
SUMS_NAMED = ("left", "right", "midpoint", "trapezoidal")
LINES = {"increasing": lambda t: t + 1, "decreasing": lambda t: 2 - t}
BENDS = {"concave up": lambda t: (t - 0.5) ** 2 + 1, "concave down": lambda t: 2 - (t - 0.5) ** 2}


def _solve_verdict(q: Printed) -> list[str]:
    """Each named sum is tried on several functions that have what the question states."""
    said = plain_text(q.stem[:1])
    stated = re.findall(r"increasing|decreasing|concave up|concave down", said)
    asked = re.fullmatch(
        r"Which (?:sum|two sums) with (\d+) equal subintervals (?:is|are) certain to be "
        r"(greater|less) than .*",
        plain_text(q.stem[-1:]),
    )
    n, way = int(asked[1]), asked[2]
    moves = next((word for word in stated if word.endswith("ing")), None)
    bend = next((word for word in stated if word.startswith("concave")), None)
    tried = [
        f
        for (one, two), pair in SHAPES.items()
        if moves in (None, one) and bend in (None, two)
        for f in pair
    ]
    if bend is None:
        tried.append(LINES[moves])
    if moves is None:
        tried.append(BENDS[bend])
    sign = 1 if way == "greater" else -1
    sure = {
        kind
        for kind in SUMS_NAMED
        if all(sign * (_sum(kind, f, 0, 1, n) - mpmath.quad(f, [0, 1])) > 1e-9 for f in tried)
    }
    right = []
    for name, content in q.options:
        named = set(re.findall("|".join(SUMS_NAMED), plain_text(content)))
        if named == sure:
            right.append(name)
    return right


def _solve_order(q: Printed) -> list[str]:
    said = plain_text(q.stem[:1])
    found = re.fullmatch(
        r"The function \\\(f\\\) is positive and (increasing|decreasing), with a graph that is "
        r"concave (up|down), for .*",
        said,
    )
    rises, up = found[1] == "increasing", found[2] == "up"
    sign = 1 if rises else -1
    bend = 1 if up else -1

    def f(t):
        return 5 + sign * t + bend * (t - (0 if (rises == up) else 1)) ** 2

    values = {kind[0].upper(): _sum(kind, f, 0, 1, 4) for kind in ("left", "right", "trapezoidal")}
    values["I"] = mpmath.quad(f, [0, 1])
    order = " < ".join(sorted(values, key=values.get))
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        if tex == order:
            right.append(name)
    return right


def solve_choice(q: Printed):
    question = plain_text(q.stem[-1:])
    if question == "Which of these is that sum?":
        return _solve_unequal(q)
    if question.startswith("Which of these is the"):
        return _solve_expression(q)
    if question.endswith("Which sum is it?"):
        return _solve_named(q)
    if " certain to be " in question:
        return _solve_verdict(q)
    if question.endswith("Which order is right?"):
        return _solve_order(q)
    raise ValueError("a question this does not know")


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_typed,
        solve=solve_typed,
        est_seconds={"easy": 60, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        count={"easy": 40, "medium": 16, "hard": 12},
        draw=draw_choice,
        solve=solve_choice,
        est_seconds={"easy": 50, "medium": 70, "hard": 80},
        author=AUTHOR,
    ),
]

# -- hand-written -----------------------------------------------------------


def _graph_sum(q) -> mpmath.mpf:
    """The left sum of the drawn graph."""
    f, xs = read_graph(SKILL, q.stem[0])
    return _sum("left", f, xs[0], xs[-1], 4)


def _least_count(q) -> int:
    """The first n at which two rising functions with these ends have sums that close."""
    said = re.fullmatch(
        r"The function \\\(f\\\) is continuous and increasing, with "
        r"\\\(f\(0\) = (\d+)\\\) and \\\(f\((\d+)\) = (\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    low, b, high = map(int, said.groups())
    rising = (
        lambda x: low + (high - low) * x / mpmath.mpf(b),
        lambda x: low + (high - low) * (x / mpmath.mpf(b)) ** 2,
    )
    for n in range(1, 500):
        gaps = [_sum("right", f, 0, b, n) - _sum("left", f, 0, b, n) for f in rising]
        if all(gap < 1 - mpmath.mpf("1e-9") for gap in gaps):
            return n
    raise ValueError("no n is large enough")


_HIDDEN = re.compile(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"')


def _table_cells(q) -> tuple:
    """(x values, f values) of the printed table."""
    (printed,) = [block for block in q.stem if block["type"] == "table"]
    return tuple(
        [mpmath.mpf(re.search(r"-?\d+", cell)[0]) for cell in row[1:]]
        for row in (printed["columns"], printed["rows"][0])
    )


def _one(names: list) -> str:
    (name,) = names
    return name


def _value(content: list) -> str:
    return content[0]["tex"]


def _third_height(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"A midpoint sum with (\d+) equal subintervals is taken for "
        r"\\\(\\int_\{(\d+)\}\^\{(\d+)\} f\(x\)\\,dx\\\)\.",
        plain_text(q.stem[:1]),
    )
    n, a, b = map(int, said.groups())
    read = []
    _sum("midpoint", lambda x: read.append(x) or x, a, b, n)
    return read[2]


def _exact_sums(q) -> str:
    """Every named pair against the sums of the printed line."""
    line = mathread.read_expr(q.stem[0]["tex"].removeprefix("f(x) = "))
    exact = mpmath.quad(lambda x: line(x=x), [1, 9])
    kinds = ("left", "right", "midpoint", "trapezoidal")
    right = {
        kind for kind in kinds if mathread.close(_sum(kind, lambda x: line(x=x), 1, 9, 4), exact)
    }
    return _one(
        [
            name
            for name, content in q.options.items()
            if {kind for kind in kinds if kind in content[0]["text"].lower()} == right
        ]
    )


def _rectangles(q) -> str:
    """Which end the drawn tops meet the drawn curve at, and on which side the area lies."""
    block = q.stem[0]
    raw = (_CONTENT / block["src"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != block["sha256"]:
        raise ValueError("the figure is not the one printed")
    svg = raw.decode()
    points = re.search(r'<polyline class="curve" points="([^"]+)"', svg)[1].split()
    curve = {float(x): float(y) for x, y in (point.split(",") for point in points)}

    def height(at: float) -> float:
        return curve[min(curve, key=lambda x: abs(x - at))]

    ends, above = set(), set()
    for found in _HIDDEN.findall(svg):
        x, y, width, _ = map(float, found)
        for side, at in (("left", x), ("right", x + width)):
            if abs(height(at) - y) < 0.1:
                ends.add(side)
        middle = height(x + width / 2)
        above.add("greater" if y < middle else "less")  # a smaller pixel row is higher
    side, size = _one(list(ends)), _one(list(above))
    wanted = f"A {side} sum that is {size} than the integral"
    return _one([name for name, content in q.options.items() if content[0]["text"] == wanted])


def _bent_side(q) -> str:
    """f rebuilt from the drawn derivative: the sum against the integral, and the reason."""
    block = q.stem[0]
    raw = (_CONTENT / block["src"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != block["sha256"]:
        raise ValueError("the figure is not the one printed")
    svg = raw.decode()
    points = re.search(r'<polyline class="curve" points="([^"]+)"', svg)[1].split()
    heights = [float(point.split(",")[1]) for point in points]  # a smaller pixel row is higher
    falling = all(later > now for now, later in zip(heights, heights[1:]))
    if not falling or "f prime" not in block["alt"]:
        raise ValueError("a graph this does not know")
    # f' falls, so f is concave down: try one such f.
    exact = mpmath.quad(lambda x: 4 * mpmath.log(1 + x), [0, 4])
    total = _sum("trapezoidal", lambda x: 4 * mpmath.log(1 + x), 0, 4, 4)
    way = "Less" if total < exact else "Greater"
    wanted = rf"{way}, because \(f'\) is decreasing, so the graph of \(f\) is concave down."
    return _one([name for name, content in q.options.items() if content[0]["text"] == wanted])


def _robot(q) -> mpmath.mpf:
    minutes, speeds = _table_cells(q)
    return sum((minutes[i + 1] - minutes[i]) * 60 * speeds[i] for i in range(3))


def _possible(q) -> str:
    """The one value between the two sums of a rising function."""
    xs, ys = _table_cells(q)
    low = sum((xs[i + 1] - xs[i]) * ys[i] for i in range(len(xs) - 1))
    high = sum((xs[i + 1] - xs[i]) * ys[i + 1] for i in range(len(xs) - 1))
    return _one([name for name, content in q.options.items() if low < int(_value(content)) < high])


def _most_midpoints(q) -> mpmath.mpf:
    xs, ys = _table_cells(q)
    listed = dict(zip(xs, ys))
    for n in range(20, 0, -1):
        width = (xs[-1] - xs[0]) / n
        middles = [xs[0] + width * (i + mpmath.mpf("0.5")) for i in range(n)]
        if all(middle in listed for middle in middles):
            return width * sum(listed[middle] for middle in middles)
    raise ValueError("no midpoint sum fits the table")


def _excess(q) -> mpmath.mpf:
    f, xs = read_graph(SKILL, q.stem[0])
    exact = mpmath.quad(f, xs)
    return exact - _sum("trapezoidal", f, xs[0], xs[-1], 2)


def _from_left(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"For \\\(\\int_\{0\}\^\{(\d+)\} f\(x\)\\,dx\\\), the left Riemann sum with (\d+) equal "
        r"subintervals is (\d+)\. Also \\\(f\(0\) = (\d+)\\\) and \\\(f\((\d+)\) = (\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    b, n, left, first, end, last = map(mpmath.mpf, said.groups())
    if end != b:
        raise ValueError("the end value is not at the upper limit")
    # A line with those ends, then moved in the middle until its left sum is the printed one.
    width = b / n
    inner = [first + (last - first) * i / n for i in range(1, int(n))]
    inner[0] += left / width - first - sum(inner)
    values = [first, *inner, last]
    return sum(values[i] + values[i + 1] for i in range(int(n))) * width / 2


def _bounds(q) -> str:
    """The least and the greatest integral of a convex f through the table: under the chords,
    over the neighboring chords carried on into each step."""
    xs, ys = _table_cells(q)
    slopes = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
    if any(later <= now for now, later in zip(slopes, slopes[1:])):
        raise ValueError("the values do not bend upward")
    least = 0
    for i in range(len(slopes)):
        lines = []
        if i > 0:
            lines.append((i, slopes[i - 1]))
        if i < len(slopes) - 1:
            lines.append((i + 1, slopes[i + 1]))

        def floor(x, lines=lines):
            return max(ys[at] + slope * (x - xs[at]) for at, slope in lines)

        cuts = [xs[i], xs[i + 1]]
        if len(lines) == 2:
            (p, m), (q_, n) = lines
            cross = (ys[q_] - ys[p] + m * xs[p] - n * xs[q_]) / (m - n)
            cuts = sorted({xs[i], xs[i + 1], min(max(cross, xs[i]), xs[i + 1])})
        least += mpmath.quad(floor, cuts)
    most = _trapezoids(xs, ys)
    right = []
    for name, content in q.options.items():
        parts = [part.strip() for part in _value(content).split("<")]
        low = -mpmath.inf if parts[0] == "I" else mpmath.mpf(parts[0])
        high = mpmath.mpf(parts[-1])
        if low < least and most < high:
            right.append(name)
    return _one(right)


def _coarse(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"For \\\(\\int_\{0\}\^\{8\} f\(x\)\\,dx\\\), the midpoint sum with 2 equal subintervals "
        r"is (\d+), and the trapezoidal sum with 4 equal subintervals is (\d+)\.",
        plain_text(q.stem[:1]),
    )
    middle, fine = map(mpmath.mpf, said.groups())
    # One function that has both sums: v at the ends and the middle, m at the quarter points.
    m = middle / 8
    v = mpmath.findroot(
        lambda v: _sum("trapezoidal", lambda x: m if int(x) % 4 else v, 0, 8, 4) - fine, 1
    )
    return _sum("trapezoidal", lambda x: m if int(x) % 4 else v, 0, 8, 2)


CHECKS = {
    "s01": when_asked(
        r"What is the left Riemann sum with 4 equal subintervals for "
        r"\(\int_{0}^{8} f(x)\,dx\)?",
        _graph_sum,
    ),
    "s04": when_asked(
        r"What is the least \(n\) for which the two sums differ by less than 1?",
        _least_count,
        r"Left and right Riemann sums with \(n\) equal subintervals are taken for "
        r"\(\int_{0}^{4} f(x)\,dx\).",
    ),
    "s05": when_asked(
        r"At what value of \(x\) is its third height read? Give a fraction or a decimal.",
        _third_height,
    ),
    "s06": when_asked(
        r"Sums with 4 equal subintervals are taken for \(\int_{1}^{9} f(x)\,dx\). Which two of "
        "them equal the integral exactly?",
        _exact_sums,
    ),
    "s07": when_asked(
        r"Which describes the sum of the areas of the four rectangles, as an estimate of "
        r"\(\int_{0}^{8} f(x)\,dx\)?",
        _rectangles,
    ),
    "s08": when_asked(
        "Use a left Riemann sum with three subintervals to estimate the distance, in meters, that "
        "the robot travels from minute 0 to minute 9.",
        _robot,
        r"A delivery robot's speed \(v(t)\), in meters per second, is recorded at times \(t\) in "
        "minutes.",
    ),
    "s09": when_asked(
        r"Which of these can be the value of \(\int_{0}^{6} f(x)\,dx\)?",
        _possible,
        r"The function \(f\) is continuous and strictly increasing. The table gives some of its "
        "values.",
    ),
    "s10": when_asked(
        "What is its value?",
        _most_midpoints,
        r"A midpoint sum for \(\int_{0}^{12} f(x)\,dx\) with equal subintervals is taken from "
        "this table, with as many subintervals as the table allows.",
    ),
    "s12": when_asked(
        r"By how much is \(\int_{0}^{4} f(x)\,dx\) greater than the trapezoidal sum with 2 equal "
        "subintervals?",
        _excess,
    ),
    "s13": when_asked(
        "Is the sum greater or less than the integral, and why?",
        _bent_side,
        r"The graph of \(f'\) is shown. A trapezoidal sum with equal subintervals is taken for "
        r"\(\int_{0}^{4} f(x)\,dx\).",
    ),
    "s14": when_asked("What is the trapezoidal sum with the same subintervals?", _from_left),
    "s15": when_asked(
        r"Let \(I = \int_{0}^{4} f(x)\,dx\). Which must be true?",
        _bounds,
        r"The function \(f\) is continuous and its graph is concave up. The table gives some of "
        "its values.",
    ),
    "s16": when_asked("What is the trapezoidal sum with 2 equal subintervals?", _coarse),
}
