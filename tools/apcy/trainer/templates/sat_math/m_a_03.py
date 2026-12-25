r"""Linear equations in two variables.

``t1`` works with the equation and its graph: one value from the other, the equation for a
purchase, a point on a line (easy); the slope, a constant from a point, the line through two
points (medium); a parallel or perpendicular line, a moved line, a table with a gap (hard).
``t2`` is about what the equation says: an intercept and the meaning of a part (easy), a
trade between the two amounts and a charge worked out from two bills (medium), a change of units
and a constant fixed by the two intercepts (hard).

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


# (the opening, the first item, the second item)
SALES = (
    (
        "A theater sells adult tickets for ${p} each and child tickets for ${q} each. One group "
        "paid ${total} for {first} and {second}.",
        r"\(x\) adult tickets",
        r"\(y\) child tickets",
    ),
    (
        "A farm stand sells baskets of peaches for ${p} each and baskets of plums for ${q} each. "
        "One customer paid ${total} for {first} and {second}.",
        r"\(x\) baskets of peaches",
        r"\(y\) baskets of plums",
    ),
    (
        "A studio charges ${p} for each pottery class and ${q} for each drawing class. Dana paid "
        "${total} for {first} and {second}.",
        r"\(x\) pottery classes",
        r"\(y\) drawing classes",
    ),
    (
        "A nursery sells rose bushes for ${p} each and herb plants for ${q} each. A gardener paid "
        "${total} for {first} and {second}.",
        r"\(x\) rose bushes",
        r"\(y\) herb plants",
    ),
)


def _sale(rng: Random) -> tuple[str, int, int, int]:
    opening, first, second = rng.choice(SALES)
    p, q = rng.sample(range(3, 19), 2)
    total = p * rng.randint(3, 12) + q * rng.randint(3, 12)
    return opening.format(p=p, q=q, total=total, first=first, second=second), p, q, total


def _which_equation(rng: Random) -> Draft:
    opening, p, q, total = _sale(rng)

    def option(tex: str, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(tex), feedback, correct, trap)

    return Draft(
        stem=[paragraph(opening), paragraph("Which equation represents this situation?")],
        answer=Choices(
            (
                option(
                    _standard(p, q, total),
                    "Each price is multiplied by the number bought at that price.",
                    True,
                ),
                option(
                    _standard(q, p, total),
                    "The two prices are exchanged: each goes with its own item.",
                    trap="wrong-variable",
                ),
                option(
                    rf"{p + q}\left(x + y\right) = {total}",
                    "This charges both prices for every single thing bought.",
                    trap="partial-step",
                ),
                option(
                    f"x + y = {total}",
                    "This adds the numbers of things bought, not the money paid for them.",
                    trap="partial-step",
                ),
            )
        ),
        explanation=[
            paragraph("Money paid is price times number, added over the two kinds:"),
            math(_standard(p, q, total), display=True),
        ],
        identity=f"sale {opening}",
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


def _two_points(rng: Random) -> Draft:
    # Both are tossed first, so that neither the smaller constant nor the smaller slope is a
    # sign of the key.
    smaller_first = rng.random() < 0.5
    across = rng.random() < 0.5
    m, b = c.nonzero(rng, -8, 8), c.nonzero(rng, -12, 12)
    p, q = sorted(rng.sample([n for n in range(-5, 8) if n], 2))
    first, second = m * p + b, m * q + b
    if (abs(first) < abs(b)) != smaller_first:
        raise Reject("a constant of either size")
    if abs(m) == 1 or first == b or not first or not second:
        raise Reject("a first point that differs")
    if across:
        if not 1 < q - p < abs(m):
            raise Reject("a change in x below the slope")
        wrong, trap = q - p, "partial-step"
        told = f"{q - p} is the change in x. The slope is the change in y divided by it."
    else:
        wrong, told, trap = -m, "The sign of the slope is turned round.", "lost-sign"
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


FAMILIES = {
    "easy": (_other_value, _which_equation, _point_on),
    "medium": (_slope, _constant, _two_points),
    "hard": (_related_line, _moved_line, _gap_table),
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
        "A theater sold {x} adult tickets and {y} child tickets for ${total} in all.",
        ("adult ticket", "adult tickets"),
        ("child ticket", "child tickets"),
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
                f"If the number of {firsts} is increased by {more}, by how much must the number "
                f"of {seconds} decrease?"
            ),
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


# (the opening, the question, what is counted)
BILLS = (
    (
        "A moving company charges a fixed fee plus the same amount for each hour. A job of {p} "
        "hours costs ${y} and a job of {q} hours costs ${z}.",
        "What does a job of {n} hours cost, in dollars?",
        "hours",
    ),
    (
        "A print shop charges a setup fee plus the same amount for each shirt. An order of {p} "
        "shirts costs ${y} and an order of {q} shirts costs ${z}.",
        "What does an order of {n} shirts cost, in dollars?",
        "shirts",
    ),
    (
        "A hall charges a booking fee plus the same amount for each guest. A dinner for {p} "
        "guests costs ${y} and a dinner for {q} guests costs ${z}.",
        "What does a dinner for {n} guests cost, in dollars?",
        "guests",
    ),
)


def _bills(rng: Random) -> Draft:
    opening, asked, counted = rng.choice(BILLS)
    fee, rate = rng.randint(4, 20) * 5, rng.randint(6, 30)
    p, q, n = sorted(rng.sample(range(2, 25), 3))
    y, z = fee + rate * p, fee + rate * q
    key = fee + rate * n
    if q - p < 2 or n - q < 2:
        raise Reject("steps that differ")
    return Draft(
        stem=[
            paragraph(opening.format(p=p, q=q, y=y, z=z)),
            paragraph(asked.format(n=n)),
        ],
        answer=c.typed(
            key,
            [
                (
                    rate * n,
                    "The fixed fee was left out. It is part of every bill, once.",
                    "partial-step",
                ),
                (z + rate * n, f"${z} already pays for {q} of them.", "partial-step"),
                (
                    Fraction(z * n, q),
                    "The charge is not proportional: part of each bill is a fixed fee.",
                    "partial-step",
                ),
            ],
        ),
        explanation=[
            paragraph(
                f"{q - p} more {counted} cost ${z - y} more, so each costs ${rate}. Then {n} "
                f"{counted} are {n - q} more than {q}:"
            ),
            math(f"{z} + {n - q} \\cdot {rate} = {key}", display=True),
        ],
    )


# -- t2, hard ----------------------------------------------------------------------

# (the opening, the unit of each, the unit of the total, how many small make one large, whether
# the total is given in the larger unit, the two sizes)
UNITS = (
    (
        "A printer takes {p} seconds for each color page and {q} seconds for each gray page. It "
        r"prints \(x\) color pages and \(y\) gray pages in exactly {T} minutes.",
        60,
        True,
        (20, 50),
        (5, 18),
    ),
    (
        "A tutor spends {p} minutes on each essay and {q} minutes on each quiz. The tutor checks "
        r"\(x\) essays and \(y\) quizzes in exactly {T} hours.",
        60,
        True,
        (20, 45),
        (5, 18),
    ),
    (
        "Each long shelf is {p} inches long and each short shelf is {q} inches long. A carpenter "
        r"cuts \(x\) long shelves and \(y\) short ones from exactly {T} feet of board.",
        12,
        True,
        (28, 46),
        (13, 26),
    ),
    (
        "A large bag holds {p} pounds of soil and a small bag holds {q} pounds. A gardener uses "
        r"\(x\) large bags and \(y\) small bags, exactly {T} ounces of soil.",
        16,
        False,
        (20, 40),
        (5, 15),
    ),
    (
        "A long video lasts {p} minutes and a short one lasts {q} minutes. A student watches "
        r"\(x\) long videos and \(y\) short videos, exactly {T} seconds in all.",
        60,
        False,
        (12, 30),
        (3, 9),
    ),
)


def _units(rng: Random) -> Draft:
    opening, factor, larger, firsts, seconds = rng.choice(UNITS)
    p, q = rng.randint(*firsts), rng.randint(*seconds)
    if larger:
        given = rng.randint(3, 30)
        right = given * factor
    else:
        right = rng.randint(4, 20) * 10
        given = right * factor

    def option(first: int, second: int, total: int, feedback: str, correct=False, trap=None):
        return Option(c.shown(f"{first}x + {second}y = {total}"), feedback, correct, trap)

    unit = f"The total is {given} in another unit from the {p} and {q}, so convert it first."
    swapped = "The two sizes are exchanged: each goes with its own count."
    return Draft(
        stem=[
            paragraph(opening.format(p=p, q=q, T=given)),
            paragraph("Which equation represents this situation?"),
        ],
        answer=Choices(
            (
                option(p, q, right, "All three numbers are in one unit.", True),
                option(q, p, right, swapped, trap="wrong-variable"),
                option(p, q, given, unit, trap="partial-step"),
                option(q, p, given, f"{swapped} {unit}", trap="partial-step"),
            )
        ),
        explanation=[
            paragraph(
                f"Put the total in the same unit as {p} and {q}: "
                + (
                    f"{given} times {factor} is {right}."
                    if larger
                    else f"{given} divided by {factor} is {right}."
                )
            ),
            math(f"{p}x + {q}y = {right}", display=True),
        ],
        identity=f"units {factor} {larger} {p} {q} {given}",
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
    "medium": (_trade, _bills),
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
    p, q_, total = map(int, re.findall(r"\$(\d+)", q.stem[0]["text"]))
    # Two purchases that must, and must only, satisfy the equation.
    pairs = [
        (x, y) for x in range(0, 700) for y in [(total - p * x) // q_] if p * x + q_ * y == total
    ]
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        left, side = mathread.read_equation(tex)
        a, b, k = c.linear_form(left, side, ("x", "y"))
        if all(a * x + b * y + k == 0 for x, y in pairs) and a * q_ == b * p:
            right.append(ident)
    return right


def solve_graph(q: Printed):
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
        r"If the number of .+ is increased by (\d+), by how much must the number of .+ decrease\?",
        asked,
    )
    if not found:
        raise ValueError(f"unknown question: {asked}")
    more = int(found[1])

    def seconds(firsts):
        return Fraction(total - a * firsts, b)

    return seconds(1) - seconds(1 + more)


def _solve_bills(q: Printed) -> Fraction:
    p, y, last, z = map(int, re.findall(r"\d+", q.stem[0]["text"]))
    (n,) = map(int, re.findall(r"\d+", q.stem[-1]["text"]))
    (rate,) = [r for r in range(1, 200) if (last - p) * r == z - y]
    cost = Fraction(y)
    for _ in range(n - p):
        cost += rate
    return cost


def _judge_units(q: Printed) -> list[str]:
    opening = q.stem[0]["text"]
    p, q_, total = [int(n) for n in re.findall(r"\d+", opening)]
    words = {
        ("seconds", "minutes"): 60,
        ("minutes", "hours"): 60,
        ("inches", "feet"): 12,
        ("pounds", "ounces"): Fraction(1, 16),
        ("minutes", "seconds"): Fraction(1, 60),
    }
    small = re.search(rf"\b{p} (seconds|minutes|inches|pounds)", opening)[1]
    big = re.search(rf"exactly {total} (minutes|hours|feet|ounces|seconds)", opening)[1]
    in_unit = total * Fraction(words[small, big])
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        left, side = mathread.read_equation(tex)
        a, b, k = c.linear_form(left, side, ("x", "y"))
        if (a, b, -k) == (p, q_, in_unit):
            right.append(ident)
    return right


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


def solve_story(q: Printed):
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
    if text.startswith("If the number of "):
        return _solve_trade(q)
    if text.startswith("What does a") or text.startswith("What does an"):
        return _solve_bills(q)
    if text == "Which equation represents this situation?":
        return _judge_units(q)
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


CHECKS = {"s02": _graph, "s03": _crossing, "s04": _also_on, "s05": _nickels}
