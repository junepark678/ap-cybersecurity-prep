r"""Linear equations in two variables.

``t1`` works with the equation and its graph: one value from the other, the equation for a
purchase, a point on a line (easy); the slope, a constant from a point, the line through two
points (medium); a parallel or perpendicular line, a moved line, a table with a gap, a constant in
both points of a slope (hard). ``t2`` is about what the equation says: an intercept and the meaning
of a part (easy), a trade between the two amounts and one count from a total (medium), three units
in one equation and a constant fixed by the two intercepts (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_related_line``: the slope is read from standard form and turned, then carried to a point.
* ``_moved_line``: moving the x-intercept by the shift fails; a line moved up crosses elsewhere.
* ``_gap_table``: carrying on the last difference fails, because x does not rise evenly.
* ``_unknown_point``: the unknown stands in both the change in y and the change in x, so the slope
  formula and an equation with it on both sides are joined, and the two differences must be taken
  in one order.
* ``_units``: the two rates and the total are in three units. Converting the total alone fails,
  and so does one factor for all of it.
* ``_intercept_times``: each intercept is a quotient, and "n times" sets them against each other.

``draw`` starts from a point or from the value asked for. The solvers read the print: the two
sides are evaluated at chosen points to get the coefficients back, options are put into the
conditions the question states, and stories are settled by their own numbers.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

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
    table,
)
from apcy.trainer.templates.sat_math import _common as c

SKILL = "sat-m-a-03"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line


def _signed(value: int) -> str:
    return f"{'-' if value < 0 else '+'} {abs(value)}"


def _standard(a: int, b: int, right) -> str:
    """ax + by = right."""
    return (
        f"{mathwrite.term(a, 'x')} {'-' if b < 0 else '+'} {mathwrite.term(abs(b), 'y')} = {right}"
    )


def _point(x, y) -> str:
    return f"({mathwrite.number(x)}, {mathwrite.number(y)})"


def _typed_fits(value: Fraction) -> bool:
    return value.denominator <= 5 and abs(value.numerator) <= 99


def _pair(rng: Random) -> tuple[int, int]:
    """Coefficients that show and differ."""
    a, b = rng.randint(2, 9), c.nonzero(rng, -9, 9)
    if abs(b) == 1 or abs(b) == a:
        raise Reject("two coefficients that show")
    return a, b


# -- t1, easy ----------------------------------------------------------------------


def _other_value(rng: Random) -> Draft:
    a, b = _pair(rng)
    x, y = c.nonzero(rng, -8, 9), c.nonzero(rng, -8, 9)
    total = a * x + b * y
    given_x = rng.random() < 0.5
    (given, known, k), (asked, other, key) = (
        (("x", a, x), ("y", b, y)) if given_x else (("y", b, y), ("x", a, x))
    )
    if not total or abs(total) > 90 or x == y:
        raise Reject("plain numbers")
    return Draft(
        stem=[
            math(_standard(a, b, total), display=True),
            paragraph(rf"What is the value of \({asked}\) when \({given} = {k}\)?"),
        ],
        answer=c.typed(
            key,
            [
                (
                    Fraction(total - other * k, known),
                    f"{k} was put in for {asked}. It is the value of {given}.",
                    "wrong-variable",
                ),
                (
                    Fraction(total + known * k, other),
                    "A term changed sides without changing its sign.",
                    "lost-sign",
                ),
                (total - known * k, f"This is {other}{asked}. Divide by {other}.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph(rf"Put \({given} = {k}\) into the equation:"),
            math(f"{known * k} {_signed(other)}{asked} = {total}", display=True),
            math(f"{mathwrite.term(other, asked)} = {total - known * k}", display=True),
            math(f"{asked} = {key}", display=True),
        ],
    )


# (the sellers and their two prices, the buyer, the item of x, the item of y)
SALES = (
    (
        "A farm stand sells baskets of peaches for ${p} each and baskets of plums for ${q} each.",
        "One customer",
        r"\(x\) baskets of peaches",
        r"\(y\) baskets of plums",
    ),
    (
        "A studio charges ${p} for each pottery class and ${q} for each drawing class.",
        "Dana",
        r"\(x\) pottery classes",
        r"\(y\) drawing classes",
    ),
    (
        "A hardware store sells cans of paint for ${p} each and brushes for ${q} each.",
        "A painter",
        r"\(x\) cans of paint",
        r"\(y\) brushes",
    ),
    (
        "A rink charges ${p} for each skating lesson and ${q} for each hockey lesson.",
        "Noor",
        r"\(x\) skating lessons",
        r"\(y\) hockey lessons",
    ),
)
# What the sum paid holds besides the goods: (the sentence, whether it is taken off)
EXTRAS = (
    ("{buyer} paid ${paid} for {first} and {second}, a delivery fee of ${extra} included.", False),
    ("Using a coupon for ${extra}, {buyer} then paid ${paid} for {first} and {second}.", True),
)


def _which_equation(rng: Random) -> Draft:
    prices, buyer, first, second = rng.choice(SALES)
    said, coupon = rng.choice(EXTRAS)
    p, q = rng.sample(range(3, 19), 2)
    goods = p * rng.randint(3, 12) + q * rng.randint(3, 12)
    extra = rng.randint(4, 15)
    paid = goods - extra if coupon else goods + extra
    wrong = paid - extra if coupon else paid + extra
    if paid <= extra or wrong <= 0 or extra in (p, q):
        raise Reject("a sum that can be paid")
    # y's item is named first as often as x's.
    named = (second, first) if rng.random() < 0.5 else (first, second)
    lead = buyer[0].lower() + buyer[1:] if coupon and buyer.startswith(("A ", "One ")) else buyer
    story = said.format(buyer=lead, paid=paid, extra=extra, first=named[0], second=named[1])
    exchanged = "The two prices are exchanged: each goes with its own item."
    turned = (
        f"A coupon lowers what is paid, so before it the goods cost ${goods}."
        if coupon
        else f"The fee is part of the ${paid}, so the goods alone cost ${goods}."
    )

    def option(a: int, b: int, right: int, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(_standard(a, b, right)), feedback, correct, trap)

    return Draft(
        stem=[
            paragraph(prices.format(p=p, q=q)),
            paragraph(story),
            paragraph("Which equation represents this situation?"),
        ],
        answer=Choices(
            (
                option(
                    p, q, goods, "Each price goes with its item, on the price of the goods.", True
                ),
                option(q, p, goods, exchanged, trap="wrong-variable"),
                option(p, q, wrong, turned, trap="lost-sign"),
                option(q, p, wrong, f"{exchanged} {turned}", trap="wrong-variable"),
            )
        ),
        explanation=[
            paragraph(
                f"The goods cost ${paid} {'+' if coupon else '-'} ${extra} = ${goods}. That is "
                "price times number, added over the two kinds:"
            ),
            math(_standard(p, q, goods), display=True),
        ],
        identity=f"sale {prices[:12]} {p} {q} {goods} {coupon}",
    )


def _point_on(rng: Random) -> Draft:
    a, b = _pair(rng)
    x, y = c.nonzero(rng, -7, 8), c.nonzero(rng, -7, 8)
    total = a * x + b * y
    # Each of the four is another one exchanged and another one with both signs turned, so the
    # options alone do not single out the key.
    others = ((y, x), (-x, -y), (-y, -x))
    if abs(x) == abs(y) or not total or abs(total) > 90:
        raise Reject("four different points")
    if any(a * u + b * v == total for u, v in others):
        raise Reject("only one point on the line")

    def option(point: tuple, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(_point(*point)), feedback, correct, trap)

    def gives(u: int, v: int) -> str:
        return f"This pair makes the left side {a * u + b * v}, not {total}."

    return Draft(
        stem=[
            math(_standard(a, b, total), display=True),
            paragraph(r"Which point \((x, y)\) lies on the graph of this equation?"),
        ],
        answer=Choices(
            (
                option((x, y), "Both numbers put into the equation make it true.", True),
                option((y, x), f"{gives(y, x)} x comes first.", trap="wrong-variable"),
                option((-x, -y), gives(-x, -y), trap="lost-sign"),
                option((-y, -x), gives(-y, -x), trap="lost-sign"),
            )
        ),
        explanation=[
            paragraph("Put the point into the left side:"),
            math(f"{a} \\cdot {c.paren(x)} {_signed(b)} \\cdot {c.paren(y)} = {total}", True),
        ],
        identity=f"point {a} {b} {x} {y}",
    )


# -- t1, medium --------------------------------------------------------------------


def _slope(rng: Random) -> Draft:
    a, b = _pair(rng)
    right = c.nonzero(rng, -30, 30)
    key = Fraction(-a, b)
    if not _typed_fits(key) or abs(right) in (a, abs(b)):
        raise Reject("a slope that can be typed")
    return Draft(
        stem=[
            math(_standard(a, b, right), display=True),
            paragraph("What is the slope of the graph of this equation in the xy-plane?"),
        ],
        answer=c.typed(
            key,
            [
                (-key, "Check the sign: the x term changes sides first.", "lost-sign"),
                (Fraction(-b, a), "This is change in x over change in y.", "upside-down"),
                (a, "The slope is read after y stands alone.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph(r"Solve for \(y\): the slope is what then multiplies \(x\)."),
            math(f"{mathwrite.term(b, 'y')} = {mathwrite.linear(-a, right)}", display=True),
            math(f"y = {mathwrite.linear(key, Fraction(right, b))}", display=True),
            paragraph(rf"So the slope is \({mathwrite.number(key)}\)."),
        ],
    )


def _constant(rng: Random) -> Draft:
    k, b = c.nonzero(rng, -7, 9), c.nonzero(rng, -9, 9)
    x, y = c.nonzero(rng, -7, 8), c.nonzero(rng, -7, 8)
    total = k * x + b * y
    if abs(b) == 1 or abs(x) == 1 or x == y or not total or abs(total) > 90:
        raise Reject("plain numbers")
    equation = f"kx {'-' if b < 0 else '+'} {mathwrite.term(abs(b), 'y')} = {total}"
    return Draft(
        stem=[
            paragraph(
                rf"In the xy-plane, the point \({_point(x, y)}\) lies on the graph of "
                rf"\({equation}\), where \(k\) is a constant."
            ),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=c.typed(
            k,
            [
                (
                    Fraction(total - b * x, y),
                    "The coordinates were exchanged: x is the first number.",
                    "wrong-variable",
                ),
                (
                    Fraction(total + b * y, x),
                    "A term changed sides without changing its sign.",
                    "lost-sign",
                ),
                (total - b * y, f"This is k times {x}. Divide by {x}.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph("A point on the graph makes the equation true:"),
            math(f"{mathwrite.term(x, 'k')} {_signed(b * y)} = {total}", display=True),
            math(f"{mathwrite.term(x, 'k')} = {total - b * y}", display=True),
            math(f"k = {k}", display=True),
        ],
    )


def _two_point_numbers(rng: Random) -> tuple:
    """Both orders are tossed first, so that neither the smaller constant nor the smaller slope
    is a sign of the key."""
    smaller_first, across = rng.random() < 0.5, rng.random() < 0.3
    for _ in range(500):
        m, b = c.nonzero(rng, -8, 8), c.nonzero(rng, -12, 12)
        p, q = sorted(rng.sample([n for n in range(-5, 8) if n], 2))
        first, second = m * p + b, m * q + b
        if abs(m) == 1 or abs(first) == abs(b) or not first or not second:
            continue
        if (abs(first) < abs(b)) != smaller_first:
            continue
        if not across:
            return (
                m,
                b,
                p,
                q,
                first,
                second,
                -m,
                "The sign of the slope is turned round.",
                "lost-sign",
            )
        if 1 < q - p < abs(m):
            told = f"{q - p} is the change in x. The slope is the change in y divided by it."
            return m, b, p, q, first, second, q - p, told, "partial-step"
    raise Reject("the drawn order")


def _two_points(rng: Random) -> Draft:
    m, b, p, q, first, second, wrong, told, trap = _two_point_numbers(rng)
    start = f"{first} is the value of y at x = {p}, not at x = 0."

    def option(slope: int, constant: int, feedback: str, correct=False, why=None) -> Option:
        return Option(c.shown(f"y = {mathwrite.linear(slope, constant)}"), feedback, correct, why)

    return Draft(
        stem=[
            paragraph(
                rf"In the xy-plane, a line passes through the points \({_point(p, first)}\) and "
                rf"\({_point(q, second)}\)."
            ),
            paragraph("Which equation defines this line?"),
        ],
        answer=Choices(
            (
                option(m, b, "Both points make this equation true.", True),
                option(wrong, b, told, why=trap),
                option(m, first, start, why="partial-step"),
                option(wrong, first, f"{told} Also, {start}", why=trap),
            )
        ),
        explanation=[
            paragraph("The slope is the change in y over the change in x:"),
            math(rf"\frac{{{second} - {c.paren(first)}}}{{{q} - {c.paren(p)}}} = {m}", True),
            paragraph(
                rf"At \(x = {p}\) the value is {first}, so the constant is "
                rf"\({first} - {c.paren(m)} \cdot {c.paren(p)} = {b}\)."
            ),
        ],
        identity=f"points {p} {q} {m} {b} {wrong}",
    )


# -- t1, hard ----------------------------------------------------------------------


def _related_line(rng: Random) -> Draft:
    a, b = _pair(rng)
    right = c.nonzero(rng, -30, 30)
    x, y = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    parallel = rng.random() < 0.5
    own = Fraction(-a, b)
    across = Fraction(b, a)
    slope = own if parallel else across
    key = y - slope * x
    if not key or not _typed_fits(key) or a * x + b * y == right:
        raise Reject("a point off the line")
    word = "parallel" if parallel else "perpendicular"
    other = across if parallel else own
    steps = [
        paragraph(rf"The given line has slope \({mathwrite.number(own)}\)."),
        paragraph(
            "A parallel line has the same slope."
            if parallel
            else rf"A perpendicular line has slope \({mathwrite.number(across)}\)."
        ),
        paragraph(rf"Use the point \({_point(x, y)}\):"),
        math(
            f"b = {y} - {c.paren(slope)} \\cdot {c.paren(x)} = {mathwrite.number(key)}",
            display=True,
        ),
    ]
    return Draft(
        stem=[
            paragraph(
                rf"In the xy-plane, line \(k\) is {word} to the graph of "
                rf"\({_standard(a, b, right)}\) and passes through the point \({_point(x, y)}\)."
            ),
            paragraph(r"What is the y-coordinate of the y-intercept of line \(k\)?"),
        ],
        answer=c.typed(
            key,
            [
                (
                    y - other * x,
                    f"This uses the slope of a {'perpendicular' if parallel else 'parallel'} line.",
                    "upside-down",
                ),
                (y + slope * x, "The step back to x = 0 went the wrong way.", "lost-sign"),
                (
                    Fraction(right, b),
                    "This is where the given line meets the y-axis.",
                    "partial-step",
                ),
                (x - slope * y, "The coordinates of the point were exchanged.", "wrong-variable"),
            ],
        ),
        explanation=steps,
    )


def _moved_line(rng: Random) -> Draft:
    a, b = _pair(rng)
    right = c.nonzero(rng, -40, 40)
    shift = rng.randint(2, 8)
    way = rng.choice(("up", "down"))
    move = shift if way == "up" else -shift
    key = Fraction(right + b * move, a)
    if not key or not _typed_fits(key) or not right + b * move:
        raise Reject("a crossing that can be typed")
    return Draft(
        stem=[
            paragraph(
                rf"In the xy-plane, the graph of \({_standard(a, b, right)}\) is moved {way} "
                rf"{shift} units."
            ),
            paragraph("What is the x-coordinate of the x-intercept of the new line?"),
        ],
        answer=c.typed(
            key,
            [
                (
                    Fraction(right, a) + move,
                    f"A move {way} does not slide the x-intercept by {shift}.",
                    "partial-step",
                ),
                (
                    Fraction(right - b * move, a),
                    f"The move {way} was taken the other way.",
                    "lost-sign",
                ),
                (
                    Fraction(right, b) + move,
                    "This is where the new line meets the y-axis.",
                    "wrong-variable",
                ),
            ],
        ),
        explanation=[
            paragraph(
                rf"Moving {way} by {shift} puts \(y {_signed(-move)}\) where \(y\) was. "
                rf"On the x-axis \(y = 0\):"
            ),
            math(f"{a}x {_signed(b)} \\cdot {c.paren(-move)} = {right}", display=True),
            math(f"{a}x = {right + b * move}", display=True),
            math(f"x = {mathwrite.number(key)}", display=True),
        ],
    )


def _gap_table(rng: Random) -> Draft:
    m, b = c.nonzero(rng, -7, 8), c.nonzero(rng, -12, 12)
    x0 = rng.randint(1, 5)
    first_step, second_step = rng.sample((2, 3, 4, 5, 6), 2)
    x1 = x0 + first_step
    x2 = x1 + second_step
    y0, y1, key = (m * x + b for x in (x0, x1, x2))
    if abs(m) == 1 or not y0 or not y1:
        raise Reject("plain values")
    return Draft(
        stem=[
            paragraph(r"The table gives three points on a line, where \(k\) is a constant."),
            table(
                [r"\(x\)", r"\(y\)"],
                [
                    [rf"\({x0}\)", rf"\({y0}\)"],
                    [rf"\({x1}\)", rf"\({y1}\)"],
                    [rf"\({x2}\)", r"\(k\)"],
                ],
            ),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=c.typed(
            key,
            [
                (
                    y1 + (y1 - y0),
                    f"The x values do not rise evenly: the last step is {second_step}, not "
                    f"{first_step}.",
                    "partial-step",
                ),
                (
                    y1 + Fraction(second_step, m),
                    "The slope is upside down: it is the change in y over the change in x.",
                    "upside-down",
                ),
                (y1 - m * second_step, "The last step goes forward in x, not back.", "lost-sign"),
            ],
        ),
        explanation=[
            paragraph("The first two points give the slope:"),
            math(rf"\frac{{{y1} - {c.paren(y0)}}}{{{first_step}}} = {m}", display=True),
            paragraph(rf"The last step in \(x\) is {second_step}:"),
            math(f"k = {y1} + {c.paren(m)} \\cdot {second_step} = {key}", display=True),
        ],
    )


def _unknown_point(rng: Random) -> Draft:
    """(k, b) and (a, k): the unknown is in both differences."""
    m = c.nonzero(rng, -6, 6)
    a, b = c.nonzero(rng, -9, 12), c.nonzero(rng, -9, 12)
    if m == -1 or abs(m) == 1 or a == b:
        raise Reject("a slope that shows")
    k = Fraction(m * a + b, m + 1)
    if not _typed_fits(k) or not k or k in (a, b):
        raise Reject("a value that can be typed")
    mixed = Fraction(b - m * a, 1 - m)  # one difference taken the other way round
    upside = Fraction(a + m * b, 1 + m)  # change in x over change in y
    return Draft(
        stem=[
            paragraph(
                rf"In the xy-plane, the line through the points \((k, {b})\) and \(({a}, k)\) has "
                rf"slope \({m}\), where \(k\) is a constant."
            ),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=c.typed(
            k,
            [
                (
                    mixed,
                    "The two differences were taken in opposite orders.",
                    "lost-sign",
                ),
                (
                    upside,
                    "The slope is the change in y over the change in x, not upside down.",
                    "upside-down",
                ),
                (m * a + b, f"Divide by {m + 1}: k is on both sides.", "partial-step"),
                (m * (a - b) + b, "The unknown is in the change in x too.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph("Take both differences from the first point to the second:"),
            math(rf"\frac{{k - {c.paren(b)}}}{{{a} - k}} = {m}", display=True),
            math(f"k {_signed(-b)} = {mathwrite.linear(-m, m * a, 'k')}", display=True),
            math(f"k = {mathwrite.number(k)}", display=True),
        ],
        identity=f"unknown {m} {a} {b}",
    )


FAMILIES = {
    "easy": (_other_value, _which_equation, _point_on),
    "medium": (_slope, _constant, _two_points),
    "hard": (_related_line, _moved_line, _gap_table, _unknown_point),
}


def draw_graph(rng: Random, level: str) -> Draft:
    return c.drawn(FAMILIES[level], rng)


# -- t2, easy ----------------------------------------------------------------------


def _intercept(rng: Random) -> Draft:
    a, b = _pair(rng)
    right = c.nonzero(rng, -60, 60)
    axis = rng.choice("xy")
    mine, other = (a, b) if axis == "x" else (b, a)
    key = Fraction(right, mine)
    if not _typed_fits(key) or abs(key) == 1:
        raise Reject("a crossing that can be typed")
    zero = "y" if axis == "x" else "x"
    return Draft(
        stem=[
            math(_standard(a, b, right), display=True),
            paragraph(
                rf"What is the {axis}-coordinate of the {axis}-intercept of the graph of this "
                "equation?"
            ),
        ],
        answer=c.typed(
            key,
            [
                (
                    Fraction(right, other),
                    f"This is the {zero}-intercept. On the {axis}-axis, {zero} is 0.",
                    "wrong-variable",
                ),
                (-key, "Check the sign of the division.", "lost-sign"),
                (Fraction(mine, right), "The division is upside down.", "upside-down"),
            ],
        ),
        explanation=[
            paragraph(rf"On the {axis}-axis \({zero} = 0\):"),
            math(f"{mathwrite.term(mine, axis)} = {right}", display=True),
            math(f"{axis} = {mathwrite.number(key)}", display=True),
        ],
    )


# (the opening, the items: (the letter, one of them, several of them))
MEANINGS = (
    (
        "A bookstore sold {x} hardcovers and {y} paperbacks for ${total} in all.",
        ("hardcover", "hardcovers"),
        ("paperback", "paperbacks"),
    ),
    (
        "A shop sold {x} large candles and {y} small candles for ${total} in all.",
        ("large candle", "large candles"),
        ("small candle", "small candles"),
    ),
    (
        "A school sold {x} hoodies and {y} caps for ${total} in all.",
        ("hoodie", "hoodies"),
        ("cap", "caps"),
    ),
    (
        "A cafe sold {x} sandwiches and {y} salads for ${total} in all.",
        ("sandwich", "sandwiches"),
        ("salad", "salads"),
    ),
)


def _meaning(rng: Random) -> Draft:
    index = rng.randrange(len(MEANINGS))
    opening, *kinds = MEANINGS[index]
    p, q = rng.sample(range(3, 30), 2)
    total = p * rng.randint(11, 40) + q * rng.randint(11, 40)
    which = rng.randrange(2)
    letter, price = "xy"[which], (p, q)[which]
    one, many = kinds[which]
    asked = rng.choice(("price", "count", "amount", "total"))
    part = {"price": str(price), "count": letter, "amount": f"{price}{letter}", "total": str(total)}
    wordings = {
        "price": f"The price, in dollars, of one {one}",
        "count": f"The number of {many} sold",
        "amount": f"The money, in dollars, taken in for {many}",
        "total": "The money, in dollars, taken in altogether",
    }
    feedback = {
        "price": f"The price of one {one} is the number that multiplies {letter}.",
        "count": f"{letter} on its own counts the {many}.",
        "amount": f"Price times number, {price}{letter}, is what the {many} brought in.",
        "total": f"The money for everything is the {total} on the right side.",
    }
    traps = {
        "price": "wrong-variable",
        "count": "wrong-variable",
        "amount": "partial-step",
        "total": "partial-step",
    }
    return Draft(
        stem=[
            paragraph(opening.format(x=r"\(x\)", y=r"\(y\)", total=total)),
            math(f"{p}x + {q}y = {total}", display=True),
            paragraph(rf"One part of this equation is \({part[asked]}\)."),
            paragraph("What does that part represent?"),
        ],
        answer=Choices(
            tuple(
                Option(
                    [paragraph(words)],
                    feedback[kind],
                    kind == asked,
                    None if kind == asked else traps[kind],
                )
                for kind, words in wordings.items()
            )
        ),
        explanation=[paragraph(feedback[asked])],
        identity=f"meaning {index} {p} {q} {total} {which} {asked}",
    )


# -- t2, medium --------------------------------------------------------------------

# (the opening, what x counts, what y counts)
# (the story, the first things, the second things, the sizes of one, what multiplies a size,
#  whether the first is the larger, the largest total, the largest change that is asked about)
TRADES = (
    (
        "A cook has ${total} to spend on rice, at ${a} per bag, and beans, at ${b} per bag, and "
        "spends all of it.",
        "bags of rice",
        "bags of beans",
        (2, 12),
        1,
        False,
        400,
        30,
    ),
    (
        "A crew paints for exactly {total} hours. Each door takes {a} hours and each window takes "
        "{b} hours.",
        "doors",
        "windows",
        (2, 5),
        1,
        False,
        120,
        12,
    ),
    (
        "A truck carries exactly {total} kilograms in large crates of {a} kilograms each and small "
        "crates of {b} kilograms each.",
        "large crates",
        "small crates",
        (2, 12),
        5,
        True,
        3000,
        30,
    ),
)


TRADE = "By how much must the other number decrease?"


def _trade(rng: Random) -> Draft:
    opening, firsts, seconds, sizes, scale, ordered, most, widest = rng.choice(TRADES)
    a, b = rng.sample(range(sizes[0], sizes[1] + 1), 2)
    if ordered and a < b:
        a, b = b, a  # a "large" crate is the heavier one
    step = rng.randint(2, 5)
    g = Fraction(a, b)
    more = b // _common_divisor(a, b) * step
    fewer = g * more
    total = a * more * rng.randint(2, 4) + b * rng.randint(2, 9)
    if more > widest or fewer > 60 or total * scale > most or a % b == 0 or b % a == 0:
        raise Reject("a whole trade")
    a, b, total = a * scale, b * scale, total * scale
    return Draft(
        stem=[
            paragraph(opening.format(total=total, a=a, b=b)),
            paragraph(
                f"The number of {firsts} is increased by {more}, and the total stays the same."
            ),
            paragraph(TRADE),
        ],
        answer=c.typed(
            fewer,
            [
                (
                    Fraction(b * more, a),
                    "The two rates are the wrong way round.",
                    "upside-down",
                ),
                (
                    more,
                    "One of each is not the same amount, so the trade is not one for one.",
                    "partial-step",
                ),
                (a * more, f"This is the amount freed up. Divide by {b}.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph(f"{more} more {firsts} use this much more of the total:"),
            math(f"{a} \\cdot {more} = {a * more}", display=True),
            paragraph(f"The {seconds} must give that up, {b} at a time:"),
            math(rf"\frac{{{a * more}}}{{{b}}} = {fewer}", display=True),
        ],
    )


def _common_divisor(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


# (the two prices, what is paid, what the second count is, what is asked, the first things)
PURSES = (
    (
        "Kofi buys melons for ${a} each and mangoes for ${b} each.",
        "Kofi pays with ${paid} and gets ${left} back.",
        "Kofi buys {n} mangoes.",
        "How many melons does Kofi buy?",
    ),
    (
        "A club orders large banners at ${a} each and small flags at ${b} each.",
        "It has ${paid} for them and has ${left} left over afterward.",
        "It orders {n} small flags.",
        "How many large banners does it order?",
    ),
    (
        "A baker buys sacks of flour at ${a} each and tubs of butter at ${b} each.",
        "The baker pays with ${paid} and gets ${left} back.",
        "The baker buys {n} tubs of butter.",
        "How many sacks of flour does the baker buy?",
    ),
)


def _one_count(rng: Random) -> Draft:
    prices, paying, second, asked = rng.choice(PURSES)
    a, b = rng.sample(range(3, 19), 2)
    count, n = rng.randint(3, 15), rng.randint(3, 15)
    left = rng.randint(2, 19)
    paid = a * count + b * n + left
    paid_up = -(-paid // 10) * 10
    left += paid_up - paid
    paid = paid_up
    if count == n or left > 40 or a == left or b == left:
        raise Reject("plain numbers")
    spent = paid - left
    return Draft(
        stem=[
            paragraph(prices.format(a=a, b=b)),
            paragraph(f"{paying.format(paid=paid, left=left)} {second.format(n=n)}"),
            paragraph(asked),
        ],
        answer=c.typed(
            count,
            [
                (
                    Fraction(paid - b * n, a),
                    f"The ${left} that came back was not spent.",
                    "partial-step",
                ),
                (
                    Fraction(spent - a * n, b),
                    f"The two prices are exchanged: {n} goes with the ${b} price.",
                    "wrong-variable",
                ),
                (Fraction(spent, a), "The other purchase was not taken off first.", "partial-step"),
                (spent - b * n, f"This is the money for them. Divide by {a}.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph(
                f"What was spent is {paid} - {left} = {spent}. Write x for the number asked:"
            ),
            math(f"{a}x + {b} \\cdot {n} = {spent}", display=True),
            math(f"{a}x = {spent - b * n}", display=True),
            math(f"x = {count}", display=True),
        ],
        identity=f"purse {prices[:8]} {a} {b} {count} {n} {left}",
    )


# -- t2, hard ----------------------------------------------------------------------

# Each unit in its smallest of its kind.
SIZES = {
    "second": 1,
    "minute": 60,
    "hour": 3600,
    "inch": 1,
    "foot": 12,
    "yard": 36,
    "cup": 1,
    "quart": 4,
    "gallon": 16,
}
# (the two sizes, the total, what each count is, the question for each, then the units and ranges
# of the small one, the large one and the total)
UNITS = (
    (
        "A printer takes {p} seconds for each page and {q} minutes for each poster.",
        "It prints pages and posters for exactly {T} hours.",
        ("pages", "posters"),
        ("How many pages does it print?", "How many posters does it print?"),
        (15, 50),
        (2, 6),
        (2, 4),
    ),
    (
        "Each short peg rail is {p} inches long and each long one is {q} feet long.",
        "A carpenter cuts short and long rails from exactly {T} yards of wood, with none left.",
        ("short rails", "long rails"),
        ("How many short rails are cut?", "How many long rails are cut?"),
        (8, 30),
        (3, 6),
        (6, 20),
    ),
    (
        "A small jug holds {p} cups and a large jug holds {q} quarts.",
        "A caterer fills small and large jugs with exactly {T} gallons of lemonade.",
        ("small jugs", "large jugs"),
        ("How many small jugs are filled?", "How many large jugs are filled?"),
        (3, 7),
        (3, 6),
        (6, 20),
    ),
)
# The conversions a test prints with the question; those of time need none.
CONVERSIONS = {
    1: "1 foot is 12 inches, and 1 yard is 3 feet.",
    2: "1 quart is 4 cups, and 1 gallon is 4 quarts.",
}
PLURAL = {"inch": "inches", "foot": "feet"}
MIXED = {
    0: ("second", "minute", "hour"),
    1: ("inch", "foot", "yard"),
    2: ("cup", "quart", "gallon"),
}


def _units(rng: Random) -> Draft:
    index = rng.randrange(len(UNITS))
    sizes, total_said, things, questions, smalls, larges, totals = UNITS[index]
    units = MIXED[index]
    p, q, total = rng.randint(*smalls), rng.randint(*larges), rng.randint(*totals)
    first, second = SIZES[units[0]], SIZES[units[1]]
    each = (p * first, q * second)  # in the smallest unit
    whole = total * SIZES[units[2]]
    which = rng.randrange(2)
    given, asked = 1 - which, which
    top = (whole - each[asked]) // each[given]
    if top < 3:
        raise Reject("room for the other kind")
    n = rng.randint(2, min(top, 40))
    rest = whole - n * each[given]
    if rest % each[asked] or not rest:
        raise Reject("a whole number of them")
    count = rest // each[asked]
    said = (p, q)
    unconverted = list(each)
    unconverted[1] = q  # the larger unit left as written
    named = [PLURAL.get(unit, f"{unit}s") for unit in units]
    slips = [
        (
            Fraction(whole - n * unconverted[given], unconverted[asked]),
            f"The {q} is in {named[1]}, so it has to be changed to {named[0]} too.",
            "partial-step",
        ),
        (
            Fraction(whole, each[asked]),
            f"The {n} {things[given]} were not taken off the total.",
            "partial-step",
        ),
        (
            Fraction(whole - n * each[asked], each[given]),
            f"The two sizes are exchanged: the {n} go with the size of {things[given]}.",
            "wrong-variable",
        ),
        (
            Fraction(total * second - n * each[given], each[asked]),
            f"The total is in {named[2]}: change it all the way to {named[0]}.",
            "partial-step",
        ),
    ]
    # A student who reaches a negative number or a long fraction knows something went wrong.
    slips = [row for row in slips if row[0] > 0 and len(str(row[0])) <= 6]
    return Draft(
        stem=[
            paragraph(sizes.format(p=p, q=q)),
            paragraph(f"{total_said.format(T=total)} There are {n} {things[given]}."),
            *([paragraph(CONVERSIONS[index])] if index in CONVERSIONS else []),
            paragraph(questions[asked]),
        ],
        answer=c.typed(count, slips),
        explanation=[
            paragraph(f"Put all three in {named[0]}:"),
            math(rf"{said[0]} \cdot {first} = {each[0]}", display=True),
            math(rf"{said[1]} \cdot {second} = {each[1]}", display=True),
            math(rf"{total} \cdot {SIZES[units[2]]} = {whole}", display=True),
            paragraph(f"Take off the {n} {things[given]}, then divide by the size of the other:"),
            math(
                rf"\frac{{{whole} - {n} \cdot {each[given]}}}{{{each[asked]}}} = {count}",
                display=True,
            ),
        ],
        identity=f"units {index} {p} {q} {total} {n} {which}",
    )


def _intercept_times(rng: Random) -> Draft:
    n = rng.randint(2, 5)
    y_more = rng.random() < 0.5
    if y_more:  # the y-intercept is n times the x-intercept: a = n * k
        k = c.nonzero(rng, 2, 9)
        a = n * k
    else:
        a = rng.randint(2, 9)
        k = n * a
    right = c.nonzero(rng, -12, 12) * rng.choice((2, 3))
    if abs(right) in (a, n):
        raise Reject("numbers that stay apart")
    big, small = ("y", "x") if y_more else ("x", "y")
    other = n * a if y_more else Fraction(a, n)
    return Draft(
        stem=[
            paragraph(
                rf"In the xy-plane, the graph of \({a}x + ky = {right}\), where \(k\) is a "
                rf"constant, has {'an' if big == 'x' else 'a'} {big}-intercept whose "
                rf"{big}-coordinate is {n} times the "
                rf"{small}-coordinate of its {small}-intercept."
            ),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=c.typed(
            k,
            [
                (other, "The two intercepts are exchanged.", "wrong-variable"),
                (-k, "Both intercepts have the same sign here, so k is positive.", "lost-sign"),
                (a, "That would make the two intercepts equal.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph(
                rf"The x-intercept is at \(x = \frac{{{right}}}{{{a}}}\) and the "
                rf"y-intercept at \(y = \frac{{{right}}}{{k}}\)."
            ),
            math(
                rf"\frac{{{right}}}{{k}} = {n} \cdot \frac{{{right}}}{{{a}}}"
                if y_more
                else rf"\frac{{{right}}}{{{a}}} = {n} \cdot \frac{{{right}}}{{k}}",
                display=True,
            ),
            math(f"k = {k}", display=True),
        ],
    )


MEANING = {
    "easy": (_intercept, _meaning),
    "medium": (_trade, _one_count),
    "hard": (_units, _intercept_times),
}


def draw_story(rng: Random, level: str) -> Draft:
    return c.drawn(MEANING[level], rng)


# -- solvers ----------------------------------------------------------------------


def _coefficients(tex: str, **fixed) -> tuple[Fraction, Fraction, Fraction]:
    """(a, b, k) with left - right = ax + by + k."""
    return c.line(tex, ("x", "y"), **fixed)


def _points(tex_list) -> list[tuple[int, int]]:
    found = []
    for tex in tex_list:
        if match := re.fullmatch(r"\((-?\d+), (-?\d+)\)", tex):
            found.append((int(match[1]), int(match[2])))
    return found


def _on_point(q: Printed, tex: str) -> list[str]:
    a, b, k = _coefficients(tex)
    right = []
    for ident, content in q.options:
        ((x, y),) = _points(formulas(content))
        if a * x + b * y + k == 0:
            right.append(ident)
    return right


def _through(q: Printed) -> list[str]:
    points = _points(formulas(q.stem[:1]))
    if len(points) != 2:
        raise ValueError("two points are expected")
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        a, b, k = _coefficients(tex)
        if all(a * x + b * y + k == 0 for x, y in points):
            right.append(ident)
    return right


def _sale_options(q: Printed) -> list[str]:
    p, q_ = map(int, re.findall(r"\$(\d+)", q.stem[0]["text"]))
    story = q.stem[1]["text"]
    if found := re.fullmatch(
        r".+ paid \$(\d+) for .+ and .+, a delivery fee of \$(\d+) included\.", story
    ):
        goods = int(found[1]) - int(found[2])
    elif found := re.fullmatch(r"Using a coupon for \$(\d+), .+ then paid \$(\d+) for .+\.", story):
        goods = int(found[2]) + int(found[1])
    else:
        raise ValueError(f"unexpected text: {story!r}")
    # Purchases that must, and must only, satisfy the equation.
    pairs = [(x, (goods - p * x) // q_) for x in range(goods + 1) if not (goods - p * x) % q_]
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        left, side = mathread.read_equation(tex)
        a, b, k = c.linear_form(left, side, ("x", "y"))
        if pairs and all(a * x + b * y + k == 0 for x, y in pairs) and a * q_ == b * p:
            right.append(ident)
    return right


def _solve_unknown(q: Printed) -> Fraction:
    first, second, slope = formulas(q.stem[:1])[:3]
    m = int(slope)
    b = int(re.fullmatch(r"\(k, (-?\d+)\)", first)[1])
    a = int(re.fullmatch(r"\((-?\d+), k\)", second)[1])
    # The point (a, k) must stand m times the run above (k, b): a linear equation in k.
    return c.only([c.root(lambda k: (k - b) - m * (a - k))])


GRAPH_LINES = (
    r"What is the slope of the graph of this equation in the xy-plane?",
    r"What is the value of \(k\)?",
    r"What is the value of \(x\) when \(y = #\)?",
    r"What is the value of \(y\) when \(x = #\)?",
    r"What is the x-coordinate of the x-intercept of the new line?",
    r"What is the y-coordinate of the y-intercept of line \(k\)?",
    r"Which equation defines this line?",
    r"Which equation represents this situation?",
    r"Which point \((x, y)\) lies on the graph of this equation?",
)


def solve_graph(q: Printed):
    c.whole_question(q, GRAPH_LINES)
    asked = c.question(q)
    text = q.stem[-1]["text"]
    spans = formulas(q.stem)
    if found := re.fullmatch(
        r"What is the value of \\\(([xy])\\\) when \\\(([xy]) = (-?\d+)\\\)\?", text
    ):
        a, b, k = _coefficients(spans[0])
        value = int(found[3])
        if found[2] == "x" and found[1] == "y":
            return -(k + a * value) / b
        if found[2] == "y" and found[1] == "x":
            return -(k + b * value) / a
    if text == "Which equation represents this situation?":
        return _sale_options(q)
    if text.startswith("Which point"):
        return _on_point(q, spans[0])
    if text.startswith("What is the slope"):
        a, b, _ = _coefficients(spans[0])
        return -a / b
    if text == "Which equation defines this line?":
        return _through(q)
    if text == r"What is the value of \(k\)?":
        if "the line through the points" in q.stem[0]["text"]:
            return _solve_unknown(q)
        if any(block["type"] == "table" for block in q.stem):
            (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
            (x0, y0), (x1, y1), (x2, last) = [[cell[2:-2] for cell in row] for row in rows]
            if last != "k":
                raise ValueError("the gap is expected in the last row")
            slope = Fraction(int(y1) - int(y0), int(x1) - int(x0))
            return int(y0) + slope * (int(x2) - int(x0))
        (point,) = _points(spans)
        (tex,) = [s for s in formulas(q.stem[:1]) if "=" in s and s.startswith("k")]
        left, right = mathread.read_equation(tex)
        x, y = point
        return c.only([c.root(lambda k: c.value(left, x=x, y=y, k=k) - c.value(right, k=k))])
    if "y-intercept of line" in text:
        opening = q.stem[0]["text"]
        tex = formulas(q.stem[:1])[1]
        a, b, _ = _coefficients(tex)
        ((x, y),) = _points(formulas(q.stem[:1]))
        # A direction (u, v) of the given line; line k runs along it or across it.
        u, v = b, -a
        if "is perpendicular to" in opening:
            u, v = a, b
        elif "is parallel to" not in opening:
            raise ValueError("neither parallel nor perpendicular")
        return y - x * v / u
    if text == "What is the x-coordinate of the x-intercept of the new line?":
        opening = q.stem[0]["text"]
        a, b, k = _coefficients(formulas(q.stem[:1])[0])
        way, shift = re.search(r"is moved (up|down) (\d+) units\.", opening).groups()
        move = int(shift) if way == "up" else -int(shift)
        # (x, 0) is on the new line when (x, -move) was on the old one.
        return -(k + b * -move) / a
    raise ValueError(f"unknown question: {asked}")


def _judge_meaning(q: Printed) -> list[str]:
    """Each wording stands for one part of the printed equation; which part is asked?"""
    opening, equation = q.stem[0]["text"], formulas(q.stem[1:2])[0]
    left, side = mathread.read_equation(equation)
    a, b, k = c.linear_form(left, side, ("x", "y"))
    total = -k
    part = re.fullmatch(r"One part of this equation is \\\((\w+)\\\)\.", q.stem[-2]["text"])[1]
    names = re.search(r"sold \\\(x\\\) (.+) and \\\(y\\\) (.+) for \$(\d+) in all\.", opening)
    if int(names[3]) != total:
        raise ValueError("the story and the equation give different totals")
    plural = {"x": names[1], "y": names[2]}
    meaning = {
        "x": f"The number of {plural['x']} sold",
        "y": f"The number of {plural['y']} sold",
        str(total): "The money, in dollars, taken in altogether",
    }
    for name, price in (("x", a), ("y", b)):
        meaning[f"{price}{name}"] = f"The money, in dollars, taken in for {plural[name]}"
    right = []
    for ident, content in q.options:
        words = content[0]["text"]
        if part in meaning:
            fits = words == meaning[part]
        else:
            name = "x" if Fraction(int(part)) == a else "y"
            single = re.fullmatch(r"The price, in dollars, of one (.+)", words)
            fits = bool(single) and plural[name].startswith(single[1])
        if fits:
            right.append(ident)
    return right


def _solve_trade(q: Printed) -> Fraction:
    opening, asked = q.stem[0]["text"], q.stem[-1]["text"]
    numbers = [int(n) for n in re.findall(r"\d+", opening)]
    total, a, b = numbers
    found = re.fullmatch(
        r"The number of .+ is increased by (\d+), and the total stays the same\.",
        q.stem[1]["text"],
    )
    if not found or asked != TRADE:
        raise ValueError(f"unknown question: {asked}")
    more = int(found[1])

    def seconds(firsts):
        return Fraction(total - a * firsts, b)

    return seconds(1) - seconds(1 + more)


def _solve_count(q: Printed) -> Fraction:
    a, b = map(int, re.findall(r"\$(\d+)", q.stem[0]["text"]))
    paid, left = map(int, re.findall(r"\$(\d+)", q.stem[1]["text"]))
    (n,) = map(int, re.findall(r"(?<![$\d])\b(\d+)\b", q.stem[1]["text"]))
    (count,) = [x for x in range(paid + 1) if a * x + b * n + left == paid]
    return Fraction(count)


# The two kinds of each story, the one with the smaller unit first.
KINDS = (("pages", "posters"), ("short rails", "long rails"), ("small jugs", "large jugs"))


def _solve_units(q: Printed) -> Fraction:
    sizes, told = q.stem[0]["text"], q.stem[1]["text"]
    small, large = re.findall(r"(\d+) (seconds|minutes|inches|feet|cups|quarts)", sizes)
    total = re.search(r"exactly (\d+) (hours|yards|gallons)", told)
    printed = [block["text"] for block in q.stem[2:-1]]
    wanted = {"hours": [], "yards": [CONVERSIONS[1]], "gallons": [CONVERSIONS[2]]}[total[2]]
    if printed != wanted:
        raise ValueError("other conversions are printed")
    given, kind = re.search(r"There are (\d+) ([a-z ]+)\.$", told).groups()

    def amount(number: str, unit: str) -> int:
        return int(number) * SIZES[{"inches": "inch", "feet": "foot"}.get(unit, unit.rstrip("s"))]

    each = (amount(*small), amount(*large))
    whole = amount(*total.groups())
    (pair,) = [pair for pair in KINDS if kind in pair]
    known = pair.index(kind)
    asked = 1 - known
    if not re.search(rf"\b{pair[asked]}\b", c.question(q)):
        raise ValueError("another quantity is asked")
    (count,) = [n for n in range(whole + 1) if n * each[asked] + int(given) * each[known] == whole]
    return Fraction(count)


def _solve_times(q: Printed) -> Fraction:
    opening = q.stem[0]["text"]
    (tex,) = [s for s in formulas(q.stem[:1]) if "=" in s]
    big, times, small = re.search(
        r"has an? ([xy])-intercept whose [xy]-coordinate is (\d+) times the ([xy])-coordinate",
        opening,
    ).groups()
    if big == small:
        raise ValueError("the two intercepts are expected")
    left, right = mathread.read_equation(tex)

    def fits(k: Fraction) -> bool:
        a, b, c0 = c.linear_form(left, right, ("x", "y"), k=k)
        at = {"x": -c0 / a, "y": -c0 / b}
        return at[big] == int(times) * at[small]

    (found,) = [Fraction(n) for n in range(-90, 91) if n and fits(Fraction(n))]
    return found


STORY_LINES = (
    r"By how much must the other number decrease?",
    r"How many large banners does it order?",
    r"How many large jugs are filled?",
    r"How many long rails are cut?",
    r"How many melons does Kofi buy?",
    r"How many pages does it print?",
    r"How many posters does it print?",
    r"How many sacks of flour does the baker buy?",
    r"How many short rails are cut?",
    r"How many small jugs are filled?",
    r"What does that part represent?",
    r"What is the value of \(k\)?",
    r"What is the x-coordinate of the x-intercept of the graph of this equation?",
    r"What is the y-coordinate of the y-intercept of the graph of this equation?",
)


def solve_story(q: Printed):
    c.whole_question(q, STORY_LINES)
    text = q.stem[-1]["text"]
    spans = formulas(q.stem)
    if found := re.fullmatch(
        r"What is the ([xy])-coordinate of the ([xy])-intercept of the graph of this equation\?",
        text,
    ):
        if found[1] != found[2]:
            raise ValueError("the coordinate and the intercept differ")
        a, b, k = _coefficients(spans[0])
        return -k / (a if found[1] == "x" else b)
    if text == "What does that part represent?":
        return _judge_meaning(q)
    if text == TRADE:
        return _solve_trade(q)
    if q.stem[1]["type"] == "paragraph" and "There are " in q.stem[1]["text"]:
        return _solve_units(q)
    if len(q.stem) == 3 and re.search(r"gets \$\d+ back|left over", q.stem[1]["text"]):
        return _solve_count(q)
    if text == r"What is the value of \(k\)?":
        return _solve_times(q)
    raise ValueError(f"unknown question: {text}")


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_graph,
        solve_graph,
        est_seconds={"easy": 50, "medium": 80, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_story,
        solve_story,
        est_seconds={"easy": 50, "medium": 80, "hard": 110},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------------


def _one_option(q, fits) -> str:
    (found,) = [ident for ident, content in q.options.items() if fits(*formulas(content))]
    return found


def _graph(q) -> str:
    """The equation true at both crossings the figure's description names."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    crossings = re.findall(r"at \((-?\d+), (-?\d+)\)", figure["long_description"])
    if len(crossings) != 2 or q.stem[-1]["text"] != "Which equation has this graph?":
        raise ValueError("the figure or the question is not what the check reads")

    def fits(tex: str) -> bool:
        a, b, k = _coefficients(tex)
        return all(a * int(x) + b * int(y) + k == 0 for x, y in crossings)

    return _one_option(q, fits)


def _crossing(q) -> Fraction:
    """The line through two points, followed to y = 0."""
    (x0, y0), (x1, y1) = _points(formulas(q.stem[:1]))
    if "crosses the x-axis" not in q.stem[-1]["text"]:
        raise ValueError("another crossing is asked")
    return x0 - y0 * Fraction(x1 - x0, y1 - y0)


def _also_on(q) -> str:
    """The point that stays on the line wherever (r, s) is taken on it."""
    point, equation = formulas(q.stem[:1])
    if point != "(r, s)":
        raise ValueError("another point is given")
    if q.stem[-1]["text"] != "Which point must also lie on this graph?":
        raise ValueError("another question is asked")
    a, b, k = _coefficients(equation)

    def fits(tex: str) -> bool:
        first, second = (mathread.read_expr(part) for part in tex[1:-1].split(", "))
        for r in (-4, 0, 3, 10):
            s = -(k + a * r) / b
            if a * c.value(first, r=r) + b * c.value(second, s=s) + k:
                return False
        return True

    return _one_option(q, fits)


def _nickels(q) -> Fraction:
    text = q.stem[0]["text"]
    total = int(re.search(r"worth (\d+) cents", text)[1])
    dimes = int(re.search(r"Exactly (\d+) of the coins are dimes", text)[1])
    if q.stem[-1]["text"] != "How many nickels does Lena have?":
        raise ValueError("another quantity is asked")
    (nickels,) = [n for n in range(1000) if 5 * n + 10 * dimes == total]
    return Fraction(nickels)


def _turned(q) -> Fraction:
    """The k for which the printed line stands at a right angle to the drawn one."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    described = figure["long_description"].replace("\u2212", "-")
    (x0, y0), (x1, y1) = [
        (int(x), int(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", described)
    ]
    found = re.fullmatch(
        r"The graph of \\\((.+)\\\), where \\\(k\\\) is a constant, is perpendicular to the "
        r"line shown\. What is the value of \\\(k\\\)\?",
        q.stem[-1]["text"],
    )
    # A direction of each line: their products must add to zero.
    u, v = x1 - x0, y1 - y0
    left, right = mathread.read_equation(found[1])

    def across(k: Fraction) -> Fraction:
        a, b, _ = c.linear_form(left, right, ("x", "y"), k=k)
        return u * -b + v * a

    return c.only([c.root(across)])


def _table_equation(q) -> str:
    """s07: the one equation true in every row."""
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    if q.stem[-1]["text"] != "Which equation is it?":
        raise ValueError("another question is asked")
    points = [tuple(int(cell.strip("\\()")) for cell in row) for row in rows]

    def fits(tex: str) -> bool:
        a, b, k = _coefficients(tex)
        return all(a * x + b * y + k == 0 for x, y in points)

    return _one_option(q, fits)


def _ticket_price(q) -> Fraction:
    """s08: whole and half prices are tried until both ends of the drawn line bring in one total."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    (x0, y0), (x1, y1) = [
        (int(x), int(y)) for x, y in re.findall(r"\((\d+), (\d+)\)", figure["long_description"])
    ]
    price = int(re.search(r"An adult ticket costs \$(\d+)\.", q.stem[1]["text"])[1])
    asked = "What is the price, in dollars, of a child ticket?"
    if (
        q.stem[-1]["text"] != asked
        or "child tickets x and adult tickets y" not in figure["caption"]
    ):
        raise ValueError("the figure or the question is not what the check reads")
    (found,) = [
        child
        for child in (Fraction(n, 2) for n in range(1, 200))
        if child * x0 + price * y0 == child * x1 + price * y1
    ]
    return found


def _paragraphs(q) -> list[str]:
    return [block["text"] for block in q.stem if block["type"] == "paragraph"]


def _drawn(q) -> tuple[Fraction, Fraction]:
    """Slope and value at 0 of the line through every point the figure's description names."""
    points = c.drawn_points(q)
    (p, u), (r, v) = points[:2]
    slope = Fraction(v - u, r - p)
    if any(u + slope * (x - p) != y for x, y in points):
        raise ValueError("the described points are not on one line")
    return slope, u - slope * p


def _true(tex: str, x, y, **fixed) -> bool:
    a, b, k = _coefficients(tex, **fixed)
    return a * x + b * y + k == 0


def _job_point(q) -> str:
    said, _ = c.page(
        q,
        r"Rosa earns \$(\d+) for each hour of tutoring and \$(\d+) for each hour of "
        r"lifeguarding\.",
        r"Which statement is shown by the point where the graph meets the x-axis\?",
    )
    tutoring, guarding = map(int, said.groups())
    slope, start = _drawn(q)
    total = guarding * start
    if tutoring * (-start / slope) != total:
        raise ValueError("the graph does not show these rates")

    def fits(content) -> bool:
        words = content[0]["text"]
        if found := re.fullmatch(r"Tutoring for (\d+) hours and not lifeguarding earns .+", words):
            return tutoring * int(found[1]) == total
        if found := re.fullmatch(r"Lifeguarding for (\d+) hours and not tutoring earns .+", words):
            return guarding * int(found[1]) == total
        if found := re.fullmatch(r"Each hour of tutoring brings Rosa (\d+) dollars\.", words):
            return tutoring == int(found[1])
        if found := re.fullmatch(r"Rosa has to work (\d+) hours in all, however .+", words):
            hours = int(found[1])
            return all(x + slope * x + start == hours for x in (0, 2, 4))
        raise ValueError(f"unknown statement: {words}")

    (right,) = [ident for ident, content in q.options.items() if fits(content)]
    return right


def _slope_shown(q) -> Fraction:
    c.page(q, r"What is the slope of the line shown\?")
    return _drawn(q)[0]


def _parallel_to(q) -> str:
    (asked,) = c.page(
        q,
        r"In the xy-plane, which equation has a graph parallel to the graph of \\\((.+)\\\)\?",
    )
    a, b, k = _coefficients(asked[1])

    def fits(tex: str) -> bool:
        p, r, s = _coefficients(tex)
        return p * b == r * a and (p * k != s * a or r * k != s * b)

    return _one_option(q, fits)


def _table_of_solutions(q) -> str:
    (asked,) = c.page(q, r"Which table gives three solutions of \\\((.+)\\\)\?")

    def fits(content) -> bool:
        rows = [[int(cell[2:-2]) for cell in row] for row in content[0]["rows"]]
        return all(_true(asked[1], x, y) for x, y in rows)

    (right,) = [ident for ident, content in q.options.items() if fits(content)]
    return right


def _far_along(q) -> Fraction:
    (asked,) = c.page(
        q,
        r"The line shown goes on without end\. What is the y-coordinate of the point on it with "
        r"\\\(x = (-?\d+)\\\)\?",
    )
    slope, start = _drawn(q)
    return slope * int(asked[1]) + start


def _level(q) -> str:
    (asked,) = c.page(
        q,
        r"In the xy-plane, which equation has a horizontal line through \\\(\((-?\d+), "
        r"(-?\d+)\)\\\) as its graph\?",
    )
    x, y = map(int, asked.groups())

    def fits(tex: str) -> bool:
        a, b, k = _coefficients(tex)
        return a == 0 and b != 0 and b * y + k == 0

    return _one_option(q, fits)


def _same_line(q) -> str:
    (asked,) = c.page(q, r"Which equation is equivalent to \\\((.+)\\\)\?")
    a, b, k = _coefficients(asked[1])

    def fits(tex: str) -> bool:
        p, r, s = _coefficients(tex)
        return p * b == r * a and p * k == s * a and r * k == s * b

    return _one_option(q, fits)


def _parallel_constant(q) -> Fraction:
    said, _ = c.page(
        q,
        r"In the xy-plane, the graph of \\\((.+)\\\), where \\\(k\\\) is a constant, is parallel "
        r"to the graph of \\\((.+)\\\)\.",
        r"What is the value of \\\(k\\\)\?",
    )
    a, b, _rest = _coefficients(said[2])
    found = []
    for k in (Fraction(n) for n in range(-60, 61) if n):
        p, r, _rest = _coefficients(said[1], k=k)
        if p * b == r * a:
            found.append(k)
    return c.only(found)


def _clear_of_third(q) -> str:
    """s17: each printed line is walked left of the y-axis."""
    c.page(
        q,
        r"In the xy-plane, which of these equations has a graph with no point in the third "
        r"quadrant, where x and y are both negative\?",
    )

    def clear(tex: str) -> bool:
        a, b, k = _coefficients(tex)
        return all(-(a * Fraction(-n, 4) + k) / b >= 0 for n in range(1, 401))

    return _one_option(q, clear)


def _triangle_area(q) -> Fraction:
    said, _ = c.page(
        q,
        r"In the xy-plane, the graph of \\\((.+)\\\) makes a right triangle with the x-axis and "
        r"the y-axis\.",
        r"The area of a right triangle is half the product of its two shorter sides\. What is the "
        r"area of this triangle\?",
    )
    a, b, k = _coefficients(said[1])
    corners = [(Fraction(0), Fraction(0)), (-k / a, Fraction(0)), (Fraction(0), -k / b)]
    twice = sum(p * s - r * q_ for (p, q_), (r, s) in zip(corners, corners[1:] + corners[:1]))
    return abs(twice) / 2


def _two_tables(q) -> str:
    """s19: the two lines through the tabled points, compared."""
    c.page(
        q,
        r"The first table gives three points of line \\\(j\\\) in the xy-plane, and the second "
        r"gives three points of line \\\(k\\\)\.",
        r"Which statement is true\?",
    )
    lines = []
    tables = [block for block in q.stem if block["type"] == "table"]
    for block, name in zip(tables, "jk", strict=True):
        if block["columns"] != [r"\(x\)", rf"\(y\) on line \({name}\)"]:
            raise ValueError("another table")
        points = [(int(x[2:-2]), int(y[2:-2])) for x, y in block["rows"]]
        (p, u), (r, v) = points[:2]
        slope = Fraction(v - u, r - p)
        if any(y - u != slope * (x - p) for x, y in points):
            raise ValueError("the tabled points are not on one line")
        lines.append((slope, u - slope * p))
    (m, b), (n, d) = lines
    if m == n:
        found = "are the same line." if b == d else "are parallel and do not meet."
    else:
        found = (
            "are perpendicular." if m * n == -1 else "cross at one point but are not perpendicular."
        )
    wanted = rf"Lines \(j\) and \(k\) {found}"
    (ident,) = [i for i, content in q.options.items() if content[0]["text"] == wanted]
    return ident


def _given_up(q) -> Fraction:
    """s20: the drawn line's fall for one step to the right."""
    c.page(
        q,
        r"For each additional meter of silk that is bought for the same total, how many fewer "
        r"meters of cotton can be bought\?",
    )
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    if "x meters of silk and y meters of cotton" not in figure["caption"]:
        raise ValueError("another graph")
    slope, _start = _drawn(q)
    return -slope


def _true_statement(q) -> str:
    (asked,) = c.page(
        q, r"Which statement about the graph of \\\((.+)\\\) in the xy-plane is true\?"
    )
    a, b, k = _coefficients(asked[1])
    slope = -a / b

    def fits(content) -> bool:
        words = content[0]["text"]
        if found := re.fullmatch(r"It crosses the y-axis at \(0, (-?\d+)\)\.", words):
            return b * int(found[1]) + k == 0
        if found := re.fullmatch(r"It crosses the x-axis at \((-?\d+), 0\)\.", words):
            return a * int(found[1]) + k == 0
        if words == "It falls from left to right.":
            return slope < 0
        if found := re.fullmatch(r"Its slope is (\d+)/(\d+)\.", words):
            return slope == Fraction(int(found[1]), int(found[2]))
        raise ValueError(f"unknown statement: {words}")

    (right,) = [ident for ident, content in q.options.items() if fits(content)]
    return right


def _numbers_beside(q) -> Fraction:
    (asked,) = c.page(
        q,
        r"The graph of \\\(ax \+ by = (\d+)\\\), where \\\(a\\\) and \\\(b\\\) are constants, is "
        r"shown\. What is the value of \\\(a \+ b\\\)\?",
    )
    total = int(asked[1])
    slope, start = _drawn(q)
    across = -start / slope
    return Fraction(total) / across + Fraction(total) / start


def _lettered_crossings(q) -> str:
    c.page(
        q,
        r"In the xy-plane, a line crosses the x-axis at \\\(\(p, 0\)\\\) and the y-axis at "
        r"\\\(\(0, q\)\\\), where \\\(p\\\) and \\\(q\\\) are positive constants\.",
        r"Which equation has this line as its graph\?",
    )

    def fits(tex: str) -> bool:
        left, right = mathread.read_equation(tex)

        def holds(x, y, p, q_) -> bool:
            at = {"x": x, "y": y, "p": p, "q": q_}
            return c.value(left, **at) == c.value(right, **at)

        return all(holds(p, 0, p, q_) and holds(0, q_, p, q_) for p, q_ in ((3, 7), (5, 2), (4, 9)))

    return _one_option(q, fits)


def _shared_crossing(q) -> Fraction:
    said, _ = c.page(
        q,
        r"A second line passes through \\\(\((-?\d+), (-?\d+)\)\\\) and crosses the x-axis at the "
        r"same point as the line shown\.",
        r"What is the y-coordinate of the point where the second line crosses the y-axis\?",
    )
    x, y = map(int, said.groups())
    slope, start = _drawn(q)
    across = -start / slope
    return y + Fraction(0 - y) / (across - x) * (0 - x)


def _slope_constant(q) -> Fraction:
    said, _ = c.page(
        q,
        r"In the xy-plane, the graph of \\\((.+)\\\), where \\\(k\\\) is a constant, has slope "
        r"\\\(\\frac\{(\d+)\}\{(\d+)\}\\\)\.",
        r"What is the value of \\\(k\\\)\?",
    )
    slope = Fraction(int(said[2]), int(said[3]))
    found = []
    for k in (Fraction(n, 12) for n in range(-720, 721)):
        a, b, _rest = _coefficients(said[1], k=k)
        if b and -a / b == slope:
            found.append(k)
    return c.only(found)


def _shop_pairs(q) -> Fraction:
    said, _ = c.page(
        q,
        r"A museum shop sells magnets for \$(\d+) each and posters for \$(\d+) each\. Tess spent "
        r"exactly \$(\d+) and bought at least one of each\.",
        r"How many different pairs of a number of magnets and a number of posters are possible\?",
    )
    first, second, total = map(int, said.groups())
    count = sum(
        first * m + second * p == total for m in range(1, total + 1) for p in range(1, total + 1)
    )
    return Fraction(count)


def _lettered_points(q) -> Fraction:
    said, _ = c.page(
        q,
        r"In the xy-plane, a line passes through \\\(\(a, b\)\\\), \\\(\(a \+ (\d+), b - "
        r"(\d+)\)\\\) and \\\(\(0, (\d+)\)\\\), where \\\(a\\\) and \\\(b\\\) are constants\.",
        r"What is the x-coordinate of the point where the line crosses the x-axis\?",
    )
    over, down, start = map(int, said.groups())
    return c.only([c.root(lambda x: start - Fraction(down, over) * x)])


def _dearer_bowl(q) -> Fraction:
    said, _ = c.page(
        q,
        r"A drink costs \$(\d+) at this stall\. Then the price of a bowl goes up by \$(\d+), and "
        r"the total stays the same\.",
        r"At what value of \\\(x\\\) does the graph for the new prices meet the x-axis\?",
    )
    drink, rise = map(int, said.groups())
    slope, start = _drawn(q)
    total = drink * start
    bowl = total / (-start / slope)
    return total / (bowl + rise)


def _crossing_on_axis(q) -> Fraction:
    said, _ = c.page(
        q,
        r"In the xy-plane, line \\\(p\\\) is the graph of \\\((.+)\\\)\. Line \\\(q\\\) is "
        r"perpendicular to line \\\(p\\\), and the two lines cross on the y-axis\.",
        r"What is the x-coordinate of the point where line \\\(q\\\) crosses the x-axis\?",
    )
    a, b, k = _coefficients(said[1])
    start = -k / b
    # a direction along p is (b, -a), so q goes along (a, b)
    return c.only([c.root(lambda x: start + Fraction(b, a) * x)])


def _signs(q) -> str:
    """Each statement, tried with several equations that all have the drawn line as graph."""
    c.page(
        q,
        r"The graph of \\\(ax \+ by = c\\\), where \\\(a\\\), \\\(b\\\) and \\\(c\\\) are "
        r"nonzero constants, is shown\. Which statement must be true\?",
    )
    slope, start = _drawn(q)
    triples = [(-slope * t, Fraction(t), start * t) for t in (1, -1, 5, -7)]

    def fits(tex: str) -> bool:
        parts = relations_of(tex)
        return all(parts(a, b, k) for a, b, k in triples)

    def relations_of(tex: str):
        if found := re.fullmatch(r"(ac|ab|bc) ([<>]) 0", tex):
            one, other = found[1]

            def judged(a, b, k):
                at = {"a": a, "b": b, "c": k}
                product = at[one] * at[other]
                return product < 0 if found[2] == "<" else product > 0

            return judged
        if found := re.fullmatch(r"a = (\d+)b", tex):
            return lambda a, b, k: a == int(found[1]) * b
        raise ValueError(f"unknown statement: {tex}")

    return _one_option(q, fits)


def _mirrored(q) -> str:
    c.page(
        q,
        r"Line \\\(n\\\) is the mirror image of line \\\(m\\\), shown, across the y-axis\. Which "
        r"equation has line \\\(n\\\) as its graph\?",
    )
    images = [(-x, y) for x, y in c.drawn_points(q)]
    return _one_option(q, lambda tex: all(_true(tex, x, y) for x, y in images))


CHECKS = {
    "s02": _graph,
    "s03": _crossing,
    "s04": _also_on,
    "s05": _nickels,
    "s06": _turned,
    "s07": _table_equation,
    "s08": _ticket_price,
    "s09": _job_point,
    "s10": _slope_shown,
    "s11": _parallel_to,
    "s12": _table_of_solutions,
    "s13": _far_along,
    "s14": _level,
    "s15": _same_line,
    "s16": _parallel_constant,
    "s17": _clear_of_third,
    "s18": _triangle_area,
    "s19": _two_tables,
    "s20": _given_up,
    "s21": _true_statement,
    "s22": _numbers_beside,
    "s23": _lettered_crossings,
    "s24": _shared_crossing,
    "s25": _slope_constant,
    "s26": _shop_pairs,
    "s27": _lettered_points,
    "s28": _dearer_bowl,
    "s29": _crossing_on_axis,
    "s30": _signs,
    "s31": _mirrored,
}
