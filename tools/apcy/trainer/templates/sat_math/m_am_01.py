r"""Nonlinear functions.

``t1`` reads and evaluates functions given by equations: a value of a quadratic or exponential
function and the vertex from vertex form (easy); a least or greatest value, a vertex after a shift
and the constant that a zero fixes (medium); and a value found through the symmetry of a parabola
or through its intercepts (hard). ``t2`` is about models: an exponential model in words and a value
after some periods (easy); a rule for a table and the top of a thrown object's path (medium); and a
temperature that closes on the temperature of the room, or an exponential function through two
points two steps apart (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_symmetric``: there are two unknown constants and one plain value, so substitution stalls;
  the two equal values give the axis, and the axis gives one constant.
* ``_from_intercepts``: taking the leading coefficient as 1 is the first reading and is wrong;
  the y-intercept fixes it, and the x-intercepts give the axis.
* ``_toward_room``: the ratio of the two temperatures is taken for the factor at first reading,
  but the factor belongs to the difference from the temperature of the room.
* ``_two_points``: the ratio of the two values is taken for the factor of one step, but the two
  points are two steps apart.

``draw`` starts from the answer. The solvers go the other way: a parabola is fitted to three exact
values of the printed function, a model is compared with the story at several times, and an
exponential function is searched for through the printed points. A temperature is followed one
period at a time.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from functools import cache
from random import Random

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    COUNT,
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

SKILL = "sat-m-am-01"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line
T2_VERSION = 2


def _quadratic(a: int, b: int, constant: int) -> str:
    return mathwrite.polynomial({2: a, 1: b, 0: constant})


def _defined(name: str, tex: str):
    return math(f"{name}(x) = {tex}", display=True)


def _squared(h: int) -> str:
    return "x^{2}" if not h else rf"\left({mathwrite.shift('x', h)}\right)^{{2}}"


# -- t1, easy ----------------------------------------------------------------------


def _eval_quadratic(rng: Random) -> Draft:
    a = rng.choice((2, 3, 4, -2, -3))
    b, constant = c.nonzero(rng, -9, 9), c.nonzero(rng, -12, 12)
    x = -rng.randint(2, 5)
    key = a * x * x + b * x + constant
    if abs(b) == 1 or abs(key) > 150:
        raise Reject("plain numbers")
    slips = [
        (
            a * x * x - b * x + constant,
            f"The term in x lost its sign: {b} times {x} is {b * x}.",
            "sign",
        ),
        (
            -a * x * x + b * x + constant,
            f"The square of {x} is {x * x}, which is positive.",
            "sign",
        ),
        (
            (a * x) ** 2 + b * x + constant,
            f"Square {x} first and then multiply by {a}.",
            "model",
        ),
    ]
    return Draft(
        stem=[
            paragraph(r"The function \(f\) is defined by the equation below."),
            _defined("f", _quadratic(a, b, constant)),
            paragraph(rf"What is the value of \(f({x})\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(f"Put {x} in brackets wherever x stands:"),
            math(
                f"{a}({x})^{{2}} {'+' if b > 0 else '-'} {abs(b)}({x}) "
                f"{'+' if constant > 0 else '-'} {abs(constant)} = {key}",
                display=True,
            ),
        ],
    )


def _eval_exponential(rng: Random) -> Draft:
    a, base = rng.randint(2, 9), rng.choice((2, 3, 4, 5))
    x = rng.choice((2, 3, 4))
    key = a * base**x
    if a == base or key > 2500:
        raise Reject("plain numbers")
    slips = [
        ((a * base) ** x, f"Only {base} is raised to the power, not {a}.", "model"),
        (a * base * x, f"{base} to the power {x} is not {base} times {x}.", "model"),
        (a + base**x, f"{a} multiplies the power.", "model"),
    ]
    return Draft(
        stem=[
            paragraph(r"The function \(g\) is defined by the equation below."),
            _defined("g", rf"{a} \cdot {base}^{{x}}"),
            paragraph(rf"What is the value of \(g({x})\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("The power comes first, then the multiplication:"),
            math(rf"{a} \cdot {base}^{{{x}}} = {a} \cdot {base**x} = {key}", display=True),
        ],
    )


VERTEX = r"Which point is the vertex of the graph of \(y = f(x)\) in the xy-plane?"


def _vertex_form(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3, -1, -2, -3))
    h, k = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    if abs(h) == abs(k):
        raise Reject("two numbers that can be told apart")
    opened = mathwrite.term(a, _squared(h))
    tex = f"{opened} {'+' if k > 0 else '-'} {abs(k)}"

    def option(x: int, y: int, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(f"({x}, {y})"), feedback, correct, trap)

    inside = (
        f"The bracket is zero at x = {h}, not at x = {-h}: the sign inside is read the other way."
    )
    outside = f"The number added at the end is {k}, and it keeps its sign."
    return Draft(
        stem=[_defined("f", tex), paragraph(VERTEX)],
        answer=Choices(
            (
                option(h, k, f"The square is zero at x = {h}, where f(x) is {k}.", True),
                option(-h, k, inside, trap="sign"),
                option(h, -k, outside, trap="sign"),
                option(-h, -k, f"{inside} {outside}", trap="sign"),
            )
        ),
        explanation=[
            paragraph(
                f"The vertex is where the square is zero, at x = {h}. There the value is {k}."
            ),
        ],
        identity=f"vertex {a} {h} {k}",
    )


# -- t1, medium --------------------------------------------------------------------


def _extreme_value(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3, -1, -2, -3))
    h, k = c.nonzero(rng, -6, 6), c.nonzero(rng, -20, 20)
    b, constant = -2 * a * h, a * h * h + k
    if abs(constant) > 60:
        raise Reject("plain numbers")
    word = "minimum" if a > 0 else "maximum"
    slips = [
        (h, f"This is where the {word} occurs. The question asks for the value there.", "asked"),
        (constant, "This is f(0). The vertex is not on the y-axis.", "asked"),
        (
            a * h * h - b * h + constant,
            "This is f at the opposite of the vertex: the axis is at x = -b/(2a).",
            "sign",
        ),
    ]
    return Draft(
        stem=[
            _defined("f", _quadratic(a, b, constant)),
            paragraph(rf"What is the {word} value of \(f\)?"),
        ],
        answer=c.typed(k, slips),
        explanation=[
            paragraph("The vertex lies on the axis of the parabola:"),
            math(rf"x = -\frac{{b}}{{2a}} = {h}", display=True),
            math(f"f({h}) = {k}", display=True),
        ],
        identity=f"extreme {a} {h} {k}",
    )


def _shifted_vertex(rng: Random) -> Draft:
    h, k = c.nonzero(rng, -6, 6), c.nonzero(rng, -12, 12)
    b, constant = -2 * h, h * h + k
    across, up = c.nonzero(rng, -7, 7), c.nonzero(rng, -9, 9)
    asked = rng.choice(("x", "y"))
    if abs(constant) > 50 or abs(across) == abs(h) or abs(up) == abs(k):
        raise Reject("plain numbers")
    if asked == "x":
        key = h + across
        slips = [
            (
                h - across,
                f"f({mathwrite.shift('x', across)}) moves the graph {abs(across)} to the "
                f"{'right' if across > 0 else 'left'}, not to the "
                f"{'left' if across > 0 else 'right'}.",
                "sign",
            ),
            (h, "This is the vertex of f, before the shift.", "sign"),
            (h + up, "The number added outside moves the graph up or down, not across.", "sign"),
        ]
    else:
        key = k + up
        slips = [
            (
                k - up,
                f"The {abs(up)} {'added' if up > 0 else 'taken away'} outside the function moves "
                f"every value {'up' if up > 0 else 'down'} by {abs(up)}.",
                "sign",
            ),
            (k, "This is the vertex of f, before the shift.", "sign"),
            (
                constant + up,
                f"This changes the constant term of f, {constant}, which is not the vertex value.",
                "asked",
            ),
        ]
    inside = mathwrite.shift("x", across)
    return Draft(
        stem=[
            _defined("f", _quadratic(1, b, constant)),
            math(f"g(x) = f({inside}) {'+' if up > 0 else '-'} {abs(up)}", display=True),
            paragraph(
                rf"What is the {asked}-coordinate of the vertex of the graph of \(y = g(x)\)?"
            ),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(rf"The vertex of \(f\) is \(({h}, {k})\)."),
            paragraph(
                f"The graph of g is that of f moved {abs(across)} to the "
                f"{'right' if across > 0 else 'left'} and {abs(up)} {'up' if up > 0 else 'down'}, "
                f"so its vertex is ({h + across}, {k + up})."
            ),
        ],
        identity=f"shifted {h} {k} {across} {up} {asked}",
    )


def _zero_constant(rng: Random) -> Draft:
    r, other = c.nonzero(rng, -7, 7), c.nonzero(rng, -9, 9)
    constant, key = r * other, -(r + other)
    if abs(r) == 1 or r == other or not key or abs(constant) > 50:
        raise Reject("plain numbers")
    slips = [
        (-key, "Check the sign: the two terms and the constant must add to zero.", "sign"),
        (other, "This is the other zero of f, not k.", "asked"),
        (
            r * r + constant,
            f"The two numbers add to {r * r + constant}. Divide by {abs(r)} and mind the sign.",
        ),
    ]
    tail = f"{'+' if constant > 0 else '-'} {abs(constant)}"
    return Draft(
        stem=[
            _defined("f", rf"x^{{2}} + kx {tail}"),
            paragraph(rf"In this function, \(k\) is a constant and \(f({r}) = 0\)."),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(f"Put x = {r} and set the value to zero:"),
            math(f"{r * r} {'+' if r > 0 else '-'} {abs(r)}k {tail} = 0", display=True),
            math(f"k = {key}", display=True),
        ],
        identity=f"zero {r} {other}",
    )


# -- t1, hard ----------------------------------------------------------------------


def _symmetric(rng: Random) -> Draft:
    p = rng.randint(-7, 3)
    q = p + rng.choice((4, 6, 8, 10))
    axis = (p + q) // 2
    b = -2 * axis
    constant = c.nonzero(rng, -12, 12)
    r, t = rng.sample([n for n in range(-6, 9) if n not in (p, q)], 2)

    def f(x: int) -> int:
        return x * x + b * x + constant

    value, key = f(r), f(t)
    if not axis or abs(value) > 60 or abs(key) > 90 or key == value or t + r == 2 * axis:
        raise Reject("plain numbers")
    turned = t * t - b * t + (value - r * r + b * r)
    slips = [
        (turned, "The axis is halfway between the two places, and b is minus twice it.", "sign"),
        (t * t + b * t + value, f"f({r}) is not the constant c unless it is f(0)."),
        (constant, "This is c. Put it into f and find the value asked for.", "asked"),
    ]
    return Draft(
        stem=[
            _defined("f", r"x^{2} + bx + c"),
            paragraph(
                rf"In this function, \(b\) and \(c\) are constants. It is given that "
                rf"\(f({p}) = f({q})\) and \(f({r}) = {value}\)."
            ),
            paragraph(rf"What is the value of \(f({t})\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(
                f"Equal values lie the same distance from the axis, so the axis is x = {axis}."
            ),
            math(rf"-\frac{{b}}{{2}} = {axis}, \quad b = {b}", display=True),
            paragraph(f"Then f({r}) = {value} gives c = {constant}, and f({t}) = {key}."),
        ],
        identity=f"symmetric {p} {q} {r} {t} {constant}",
    )


def _from_intercepts(rng: Random) -> Draft:
    p = rng.randint(-7, 3)
    q = p + rng.choice((2, 4, 6, 8))
    a = rng.choice((2, 3, -2, -3, Fraction(1, 2), Fraction(-1, 2)))
    axis, half = (p + q) // 2, (q - p) // 2
    y0, key = a * p * q, -a * half * half
    if (
        not p
        or not q
        or not axis
        or Fraction(y0).denominator != 1
        or Fraction(key).denominator != 1
    ):
        raise Reject("whole numbers")
    if abs(y0) > 90 or abs(key) > 90 or key == y0:
        raise Reject("plain numbers")
    y0, key = int(y0), int(key)
    word = "minimum" if a > 0 else "maximum"
    slips = [
        (-half * half, "The leading coefficient is not 1. The y-intercept fixes it."),
        (axis, f"This is where the {word} occurs, not the {word} value.", "asked"),
        (y0, "This is the value at x = 0. The vertex is halfway between the zeros.", "asked"),
    ]
    return Draft(
        stem=[
            paragraph(
                rf"The graph of the quadratic function \(f\) in the xy-plane crosses the x-axis at "
                rf"\(({p}, 0)\) and \(({q}, 0)\) and the y-axis at \((0, {y0})\)."
            ),
            paragraph(rf"What is the {word} value of \(f\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Write the function with its zeros and an unknown leading coefficient:"),
            math(
                rf"f(x) = a\left({mathwrite.shift('x', p)}\right)\left({mathwrite.shift('x', q)}"
                rf"\right)",
                display=True,
            ),
            paragraph(rf"At \(x = 0\) the value is {y0}, so \(a = {mathwrite.number(a)}\)."),
            paragraph(f"The axis is x = {axis}, halfway between the zeros, and f({axis}) = {key}."),
        ],
    )


T1 = {
    "easy": (_eval_quadratic, _eval_exponential, _vertex_form),
    "medium": (_extreme_value, _shifted_vertex, _zero_constant),
    "hard": (_symmetric, _from_intercepts),
}


def draw_read(rng: Random, level: str) -> Draft:
    return c.drawn(T1[level], rng)


# -- t2, easy ----------------------------------------------------------------------

# (the story, the unit of time, what the function gives, whether it grows, the start in hundreds).
# Each story fits any percent from 2 to 45.
GROWTH = (
    (
        "A dish holds {a} bacteria, and the number grows by {p}% each hour.",
        "hours",
        "the number of bacteria",
        True,
        (3, 90),
    ),
    (
        "A video has {a} views, and the number grows by {p}% each day.",
        "days",
        "the number of views",
        True,
        (3, 90),
    ),
    (
        "Weeds cover {a} square meters of a lake, and the area grows by {p}% each week.",
        "weeks",
        "the area, in square meters,",
        True,
        (3, 30),
    ),
    (
        "A patient has {a} milligrams of a medicine in the body, and the amount falls by {p}% "
        "each hour.",
        "hours",
        "the number of milligrams",
        False,
        (2, 9),
    ),
    (
        "A pond holds {a} grams of a dye, and the amount falls by {p}% each day.",
        "days",
        "the number of grams",
        False,
        (3, 40),
    ),
    (
        "A phone can be sold for ${a}, and this price falls by {p}% each year.",
        "years",
        "the price, in dollars,",
        False,
        (3, 12),
    ),
)
DEFINES = r"Which equation defines \(f\)?"


def _decimal(value: Fraction) -> str:
    """1.04, 0.96, 1.4: the factor of a percent change."""
    scaled = value * 1000
    assert scaled.denominator == 1
    return f"{scaled.numerator / 1000:.3f}".rstrip("0").rstrip(".")


def _growth_model(rng: Random) -> Draft:
    story, units, quantity, grows, hundreds = rng.choice(GROWTH)
    a = rng.randint(*hundreds) * 100
    # One digit, a multiple of ten, or two digits, a third each: the right factor then has two
    # decimals, one, or two, and the wrong ones one, two, or three, so that no count of decimals
    # marks the key.
    kind = rng.randrange(3)
    p = (rng.randint(2, 9), 10 * rng.randint(1, 4), rng.randint(11, 45))[kind]
    if kind == 2 and p % 10 == 0:
        raise Reject("two digits of its own")
    rate = Fraction(p, 100)
    # The wrong decimal place goes outward for one digit and inward for two.
    slipped = rate * 10 if p < 10 else rate / 10
    way = 1 if grows else -1

    def option(factor: Fraction, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(rf"f(t) = {a}({_decimal(factor)})^{{t}}"), feedback, correct, trap)

    wrong_way = (
        f"A factor {'below' if grows else 'above'} 1 makes the amount "
        f"{'fall' if grows else 'rise'}."
    )
    wrong_place = f"{p}% is {_decimal(rate)} as a decimal, not {_decimal(slipped)}."
    return Draft(
        stem=[
            paragraph(
                story.format(a=a, p=p)
                + rf" The function \(f\) gives {quantity} \(t\) {units} later."
            ),
            paragraph(DEFINES),
        ],
        answer=Choices(
            (
                option(
                    1 + way * rate,
                    f"Each step multiplies by 1 {'+' if grows else '-'} the rate.",
                    True,
                ),
                option(1 - way * rate, wrong_way, trap="model"),
                option(1 + way * slipped, wrong_place, trap="model"),
                option(1 - way * slipped, f"{wrong_place} {wrong_way}", trap="model"),
            )
        ),
        explanation=[
            paragraph(
                f"Every {units[:-1]} {'adds' if grows else 'removes'} {p}% of what is there, so "
                f"the amount is multiplied by {_decimal(1 + way * rate)}."
            ),
        ],
        identity=f"growth {story} {a} {p}",
    )


# (the story, the factor, the period)
PERIODS = (
    ("A culture starts with {a} cells, and the number of cells doubles every hour.", 2, "hours"),
    ("A post has {a} shares, and the number of shares triples every day.", 3, "days"),
    (
        "A sample holds {a} milligrams of a substance, and half of it is gone after each day.",
        0.5,
        "days",
    ),
    ("A club has {a} members, and the number of members doubles every year.", 2, "years"),
)


def _after_periods(rng: Random) -> Draft:
    story, factor, units = rng.choice(PERIODS)
    factor = Fraction(factor)
    n = rng.randint(3, 5)
    a = rng.randint(2, 30) * (32 if factor < 1 else 5)
    key = a * factor**n
    if key.denominator != 1 or key > 9999:
        raise Reject("a whole amount")
    slips = [
        (a * factor * n, "The factor is applied again at each step, not multiplied by n.", "model"),
        (a * factor ** (n - 1), f"That is after {n - 1} steps.", "period"),
        (a * factor ** (n + 1), f"That is after {n + 1} steps.", "period"),
    ]
    return Draft(
        stem=[
            paragraph(story.format(a=a)),
            paragraph(f"How many will there be after {n} {units}?")
            if factor >= 1
            else paragraph(f"How many milligrams are left after {n} {units}?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(f"Multiply by the factor once for each of the {n} {units}:"),
            math(
                rf"{a} \cdot "
                + (str(factor) if factor > 1 else r"\left(\frac{1}{2}\right)")
                + rf"^{{{n}}} = {key}",
                display=True,
            ),
        ],
    )


# -- t2, medium --------------------------------------------------------------------

TABLE = r"Which equation could define \(f\)?"


def _table_rule(rng: Random) -> Draft:
    """A table of an exponential or of a linear function, with the same first two values."""
    r = rng.choice((2, 3, 4))
    a = r * rng.randint(2, 5)
    d = a * (r - 1)
    exponential = rng.random() < 0.5
    # The other start: the value one row later or one row earlier, so that neither size tells.
    other = a * r if rng.random() < 0.5 else a // r
    if other == d:
        raise Reject("four rules that look different")
    values = [a * r**x if exponential else a + d * x for x in range(4)]

    def option(tex: str, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(f"f(x) = {tex}"), feedback, correct, trap)

    step = "the number is multiplied" if exponential else "the same number is added"
    not_line = "The differences between the values are not the same, so f is not linear."
    not_power = "The ratios of the values are not the same, so f is not exponential."
    start = f"At x = 0 this gives {other}, but the table starts at {a}."
    return Draft(
        stem=[
            paragraph(r"The table gives some values of the function \(f\)."),
            {
                "type": "table",
                "columns": [r"\(x\)", r"\(f(x)\)"],
                "rows": [[rf"\({x}\)", rf"\({y}\)"] for x, y in enumerate(values)],
            },
            paragraph(TABLE),
        ],
        answer=Choices(
            (
                option(
                    rf"{a} \cdot {r}^{{x}}",
                    "Each step multiplies the value by the same number."
                    if exponential
                    else not_power,
                    exponential,
                    None if exponential else "model",
                ),
                option(
                    rf"{other} \cdot {r}^{{x}}",
                    start if exponential else f"{not_power} {start}",
                    trap="model",
                ),
                option(
                    mathwrite.linear(d, a),
                    not_line if exponential else "Each step adds the same number.",
                    not exponential,
                    "model" if exponential else None,
                ),
                option(
                    mathwrite.linear(d, other),
                    f"{not_line} {start}" if exponential else start,
                    trap="model",
                ),
            )
        ),
        explanation=[
            paragraph(f"From one row to the next {step}:"),
            math(
                rf"f(x) = {a} \cdot {r}^{{x}}"
                if exponential
                else f"f(x) = {mathwrite.linear(d, a)}",
                display=True,
            ),
        ],
        identity=f"table {a} {r} {other} {exponential}",
    )


# (the story, what is in the air, the longest rise in seconds, the start in meters)
THROWS = (
    ("A ball is thrown upward from a balcony.", "the ball", 2, (4, 20)),
    ("A water jet leaves the nozzle of a fountain.", "the water", 3, (2, 5)),
    ("A stone is launched upward from a wall.", "the stone", 4, (4, 20)),
    ("A beanbag is tossed upward from a ladder.", "the beanbag", 2, (2, 4)),
)


def _top(rng: Random) -> Draft:
    story, thing, longest, heights = rng.choice(THROWS)
    time = rng.randint(1, longest)
    speed, start = 10 * time, rng.randint(*heights)
    top = start + 5 * time * time
    asked = rng.choice(("height", "time"))
    if asked == "height":
        key = top
        line = f"What is the greatest height, in meters, that {thing} reaches?"
        slips = [
            (time, "This is the time of the top, not the height there.", "asked"),
            (start, "This is the height at the start, t = 0.", "asked"),
            (
                top - start,
                f"The starting height of {start} meters belongs to the value.",
            ),
        ]
    else:
        key = time
        line = f"After how many seconds is {thing} at its greatest height?"
        slips = [
            (top, "This is the greatest height, not the time.", "asked"),
            (2 * time, "The top is at -b/(2a), not at -b/a.", "asked"),
            (speed, "This is the coefficient of t, not a time."),
        ]
    return Draft(
        stem=[
            paragraph(
                rf"{story} Its height in meters, \(t\) seconds later, is given by the function "
                rf"below."
            ),
            math(rf"h(t) = -5t^{{2}} + {speed}t + {start}", display=True),
            paragraph(line),
        ],
        answer=c.typed(key, slips),
        explanation=[
            math(rf"t = -\frac{{{speed}}}{{2(-5)}} = {time}", display=True),
            math(f"h({time}) = {top}", display=True),
        ],
        identity=f"top {time} {start} {asked}",
    )


# -- t2, hard ----------------------------------------------------------------------

# (the story, whether the thing cools, the temperatures it can start at)
BODIES = (
    ("A bowl of soup is set down in a room", True, (70, 95)),
    ("A cup of tea is set down in a room", True, (70, 95)),
    ("A loaf of bread is taken out of an oven into a room", True, (60, 95)),
    ("A bottle of juice is taken out of a refrigerator into a room", False, (2, 8)),
    ("A carton of milk is taken out of a refrigerator into a room", False, (2, 8)),
)
LATER = r"What is the temperature, in degrees Celsius, after # minutes?"
# (the factor, how many periods). A factor of one half after two periods would put the key halfway
# between two printed temperatures.
STEPS = (
    (Fraction(1, 2), 3),
    (Fraction(1, 3), 2),
    (Fraction(2, 3), 2),
    (Fraction(3, 4), 2),
    (Fraction(4, 5), 2),
    (Fraction(2, 3), 3),
)


def _toward_room(rng: Random) -> Draft:
    """The difference from the room's temperature, not the temperature, is what shrinks."""
    body, cools, (low, high) = rng.choice(BODIES)
    ratio, n = rng.choice(STEPS)
    room, start = rng.randint(16, 26), rng.randint(low, high)
    way = 1 if cools else -1
    gap = way * (start - room)
    part = ratio.denominator**n
    if gap % part:
        raise Reject("whole temperatures")
    middle = int(room + way * gap * ratio)
    key = int(room + way * gap * ratio**n)
    period = rng.choice((20, 30, 40))
    printed = (room, start, middle, period, n * period)
    # One operation on two printed numbers must not give the key.
    plain = {
        value for a in printed for b in printed for value in (a + b, a - b, a * b, Fraction(a, b))
    }
    if key in plain or key in printed:
        raise Reject("a temperature that can be told")
    rest = abs(middle - room)  # the difference after one period
    lost = Fraction(gap - rest, gap)
    slips = [
        (
            Fraction(middle**n, start ** (n - 1)),
            f"This multiplies the temperature by {middle}/{start} each time. The factor belongs "
            f"to the difference from {room}, not to the temperature.",
        ),
        (
            abs(key - room),
            f"This is the difference from the room's temperature after {n * period} minutes, not "
            "the temperature.",
            "asked",
        ),
        (
            room + way * gap * lost**n,
            "This takes the part of the difference that is lost as the factor. The factor is the "
            f"part that is left, {rest}/{gap}.",
            "model",
        ),
        (
            room + way * gap * ratio ** (n - 1),
            f"This is the temperature after {(n - 1) * period} minutes. {n * period} minutes are "
            f"{n} periods of {period} minutes.",
        ),
    ]
    steady = start - n * (start - middle)
    if way * (steady - room) > 0:  # past the room's temperature nobody would believe it
        slips.insert(
            2,
            (
                steady,
                "This takes off or adds the same number of degrees each time. The difference is "
                "multiplied by a factor, so the steps get smaller.",
                "model",
            ),
        )
    change = "warmer" if cools else "colder"
    factor = f"{ratio.numerator}/{ratio.denominator}"
    left = key - room if cools else room - key
    sign = "+" if cools else "-"
    return Draft(
        stem=[
            paragraph(
                f"{body} that stays at {room}°C. The difference between its temperature and the "
                f"room's temperature is multiplied by the same factor every {period} minutes."
            ),
            paragraph(f"It is at {start}°C at first and at {middle}°C after {period} minutes."),
            paragraph(LATER.replace("#", str(n * period))),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(
                f"It starts {gap} degrees {change} than the room, and after {period} minutes it is "
                f"{abs(middle - room)} degrees {change}, so the factor is {factor}. "
                f"{n * period} minutes are {n} periods:"
            ),
            math(
                rf"{gap} \cdot \left(\frac{{{ratio.numerator}}}{{{ratio.denominator}}}\right)"
                rf"^{{{n}}} = {left}, \quad {room} {sign} {left} = {key}",
                display=True,
            ),
        ],
        identity=f"toward {room} {start} {middle} {n}",
    )


def _two_points(rng: Random) -> Draft:
    a, base = rng.randint(2, 9), rng.choice((2, 3, 4, 5))
    first = rng.choice((1, 2))
    u, v = a * base**first, a * base ** (first + 2)
    asked = rng.choice(("start", "next"))
    if v > 2500 or a == base:
        raise Reject("plain numbers")
    if asked == "start":
        key, line = a, r"What is the value of \(f(0)\)?"
        square = base * base
        slips = [
            (
                Fraction(u, square**first),
                f"The factor {square} is for two steps, not one.",
                "period",
            ),
            (u - first * Fraction(v - u, 2), "The values are multiplied, not added to.", "model"),
            (base, "This is b. The question asks for f(0).", "asked"),
        ]
    else:
        key, line = v * base, rf"What is the value of \(f({first + 3})\)?"
        slips = [
            (v * base * base, f"The factor {base * base} is for two steps, not one.", "period"),
            (v + Fraction(v - u, 2), "The values are multiplied, not added to.", "model"),
            (v, f"This is f({first + 2}). One more step follows.", "asked"),
        ]
    return Draft(
        stem=[
            paragraph(r"The function \(f\) is defined by the equation below."),
            _defined("f", r"a \cdot b^{x}"),
            paragraph(
                rf"In this function, \(a\) and \(b\) are positive constants, \(f({first}) = {u}\) "
                rf"and \(f({first + 2}) = {v}\)."
            ),
            paragraph(line),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Two steps lie between the two points, so their ratio is the square of b:"),
            math(rf"b^{{2}} = \frac{{{v}}}{{{u}}} = {base * base}, \quad b = {base}", display=True),
            paragraph(
                f"Then a = {a} from f({first}) = {u}."
                if asked == "start"
                else f"One more step gives f({first + 3}) = {v} times {base} = {key}."
            ),
        ],
        identity=f"points {a} {base} {first} {asked}",
    )


T2 = {
    "easy": (_growth_model, _after_periods),
    "medium": (_table_rule, _top),
    "hard": (_toward_room, _two_points),
}


@cache
def _starts(level: str) -> dict:
    """The states in which the build hands t2 its variants, each with the variant's number."""
    seeds = (f"{SKILL}/t2{level}/{T2_VERSION}/{n}" for n in range(1, COUNT + 1))
    return {Random(seed).getstate(): number for number, seed in enumerate(seeds, 1)}


def _first_stream(level: str, rng: Random) -> None:
    """The build seeds a variant with the template's version. Seed it as version 1 did, so that
    the forms that did not change since then print as they did."""
    if number := _starts(level).get(rng.getstate()):
        rng.seed(f"{SKILL}/t2{level}/1/{number}")


def draw_models(rng: Random, level: str) -> Draft:
    _first_stream(level, rng)
    return c.drawn(T2[level], rng)


# -- solvers ----------------------------------------------------------------------


def _expect(q: Printed, *patterns: str) -> None:
    """Every paragraph of the question, in order, or the solver does not know the question."""
    texts = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    if len(texts) != len(patterns) or not all(map(re.fullmatch, patterns, texts)):
        raise ValueError(f"unknown question: {texts}")


def _like(*stories: str) -> str:
    """One of the stories, with any whole number in each of its places."""
    return "|".join(re.sub(r"\\\{\w+\\\}", r"\\d+", re.escape(story)) for story in stories)


DEFINED = r"The function \\\([fg]\\\) is defined by the equation below\."


def _right_side(tex: str):
    """The expression after the only equals sign."""
    _, right = tex.split(" = ", 1)
    return mathread.read_expr(right)


def _fit(expression, name: str = "x") -> tuple[Fraction, Fraction, Fraction]:
    """(a, b, c) of a printed quadratic from three of its values, checked at two more."""
    low, mid, high = (c.value(expression, **{name: x}) for x in (-1, 0, 1))
    a, b = (high + low) / 2 - mid, (high - low) / 2
    for x in (3, -5):
        if c.value(expression, **{name: x}) != a * x * x + b * x + mid:
            raise ValueError("not a quadratic")
    return a, b, mid


def _vertex(expression, name: str = "x") -> tuple[Fraction, Fraction]:
    a, b, constant = _fit(expression, name)
    x = -b / (2 * a)
    return x, a * x * x + b * x + constant


def _solve_symmetric(q: Printed) -> Fraction:
    p, other, r, value = map(
        int,
        re.fullmatch(
            r"In this function, \\\(b\\\) and \\\(c\\\) are constants\. It is given that "
            r"\\\(f\((-?\d+)\) = f\((-?\d+)\)\\\) and \\\(f\((-?\d+)\) = (-?\d+)\\\)\.",
            q.stem[1]["text"],
        ).groups(),
    )
    expression = _right_side(formulas(q.stem[:1])[0])

    def at(x: int, b: int, constant: int) -> Fraction:
        return c.value(expression, x=x, b=b, c=constant)

    fits = [
        (b, constant)
        for b in range(-30, 31)
        if at(p, b, 0) == at(other, b, 0)
        for constant in (value - at(r, b, 0),)
    ]
    ((b, constant),) = fits
    asked = int(re.fullmatch(r"What is the value of \\\(f\((-?\d+)\)\\\)\?", q.stem[-1]["text"])[1])
    return at(asked, b, int(constant))


def _solve_intercepts(q: Printed) -> Fraction:
    p, other, y0 = map(
        int,
        re.fullmatch(
            r"The graph of the quadratic function \\\(f\\\) in the xy-plane crosses the x-axis at "
            r"\\\(\((-?\d+), 0\)\\\) and \\\(\((-?\d+), 0\)\\\) and the y-axis at "
            r"\\\(\(0, (-?\d+)\)\\\)\.",
            q.stem[0]["text"],
        ).groups(),
    )
    word = re.fullmatch(r"What is the (minimum|maximum) value of \\\(f\\\)\?", q.stem[-1]["text"])[
        1
    ]
    # a x^2 + b x + y0 through the two zeros, by elimination.
    a = Fraction(y0, p * other)
    b = (-y0 - a * p * p) / p
    assert a * other * other + b * other + y0 == 0
    if (word == "minimum") != (a > 0):
        raise ValueError("the parabola opens the other way")
    x = -b / (2 * a)
    return a * x * x + b * x + y0


def _solve_two_points(q: Printed) -> Fraction:
    _expect(q, DEFINED, r"In this function, .+", r"What is the value of \\\(f\(\d+\)\\\)\?")
    first, u, second, v = map(
        int,
        re.fullmatch(
            r"In this function, \\\(a\\\) and \\\(b\\\) are positive constants, "
            r"\\\(f\((\d+)\) = (\d+)\\\) and \\\(f\((\d+)\) = (\d+)\\\)\.",
            q.stem[2]["text"],
        ).groups(),
    )
    expression = _right_side(formulas(q.stem[1:2])[0])
    fits = [
        (a, b)
        for b in range(1, 13)
        for a in (Fraction(u, b**first),)
        if c.value(expression, a=a, b=Fraction(b), x=second) == v
    ]
    ((a, b),) = fits
    asked = int(re.fullmatch(r"What is the value of \\\(f\((\d+)\)\\\)\?", q.stem[-1]["text"])[1])
    return c.value(expression, a=a, b=Fraction(b), x=asked)


def solve_read(q: Printed):
    text = q.stem[-1]["text"]
    if text == VERTEX:
        _expect(q, re.escape(VERTEX))
        x, y = _vertex(_right_side(formulas(q.stem[:1])[0]))
        return [
            ident
            for ident, content in q.options
            if mathread.read_tuple(formulas(content)[0]) and _point(content) == (x, y)
        ]
    if found := re.fullmatch(r"What is the (minimum|maximum) value of \\\(f\\\)\?", text):
        if q.stem[0]["type"] == "paragraph":
            return _solve_intercepts(q)
        _expect(q, r".+")
        expression = _right_side(formulas(q.stem[:1])[0])
        if (found[1] == "minimum") != (_fit(expression)[0] > 0):
            raise ValueError("the parabola opens the other way")
        return _vertex(expression)[1]
    if found := re.fullmatch(
        r"What is the (x|y)-coordinate of the vertex of the graph of \\\(y = g\(x\)\\\)\?", text
    ):
        _expect(q, r".+")
        base = _right_side(formulas(q.stem[:1])[0])
        moved = re.fullmatch(r"g\(x\) = f\((x(?: [+-] \d+)?)\) ([+-]) (\d+)", q.stem[1]["tex"])
        inner = mathread.read_expr(moved[1])
        up = int(moved[3]) if moved[2] == "+" else -int(moved[3])
        a, b, constant = _fit(base)

        def g(x: Fraction) -> Fraction:
            inside = c.value(inner, x=x)
            return a * inside * inside + b * inside + constant + up

        low, mid, high = (g(Fraction(x)) for x in (-1, 0, 1))
        square, slope = (high + low) / 2 - mid, (high - low) / 2
        x = -slope / (2 * square)
        return x if found[1] == "x" else g(x)
    if text == r"What is the value of \(k\)?":
        _expect(q, r"In this function, \\\(k\\\) is a constant and \\\(f\(-?\d+\) = 0\\\)\.", r".+")
        expression = _right_side(formulas(q.stem[:1])[0])
        r = int(
            re.fullmatch(r"In this function, .* and \\\(f\((-?\d+)\) = 0\\\)\.", q.stem[1]["text"])[
                1
            ]
        )
        found = c.root(lambda k: c.value(expression, x=r, k=k))
        return found
    if found := re.fullmatch(r"What is the value of \\\(([fg])\((-?\d+)\)\\\)\?", text):
        if any("It is given that" in block.get("text", "") for block in q.stem):
            _expect(q, r"In this function, .+", r".+")
            return _solve_symmetric(q)
        _expect(q, DEFINED, r".+")
        expression = _right_side(formulas(q.stem[1:2])[0])
        return c.value(expression, x=int(found[2]))
    raise ValueError(f"unknown question: {text}")


def _point(content) -> tuple[Fraction, Fraction]:
    x, y = re.fullmatch(r"\((-?\d+), (-?\d+)\)", formulas(content)[0]).groups()
    return Fraction(x), Fraction(y)


def _judge_models(q: Printed, start: Fraction, factor: Fraction, period: Fraction) -> list[str]:
    """The options that are ``start`` times ``factor`` to the number of periods at several t."""

    def models(expression) -> bool:
        try:
            return all(c.value(expression, t=k * period) == start * factor**k for k in (0, 1, 2))
        except mathread.ReadError:  # a power that is not a fraction is not the whole factor
            return False

    return [ident for ident, content in q.options if models(_right_side(formulas(content)[0]))]


def _solve_growth(q: Printed) -> list[str]:
    stories = _like(*(row[0] for row in GROWTH))
    given = "|".join(re.escape(rf"{row[2]} \(t\) {row[1]}") for row in GROWTH)
    _expect(
        q, rf"(?:{stories}) The function \\\(f\\\) gives (?:{given}) later\.", re.escape(DEFINES)
    )
    words = q.stem[0]["text"]
    start, percent = re.findall(r"\d+", words)[:2]
    grows = "grows by" in words
    if not grows and "falls by" not in words:
        raise ValueError("no change named")
    way = 1 if grows else -1
    return _judge_models(q, Fraction(start), 1 + way * Fraction(int(percent), 100), Fraction(1))


def _solve_toward_room(q: Printed) -> Fraction:
    """The temperature is followed one period at a time: each takes the difference from the room's
    temperature in the same proportion as the first one did."""
    bodies = "|".join(re.escape(row[0]) for row in BODIES)
    _expect(q, r".+", r".+", re.escape(LATER).replace(re.escape("#"), r"\d+"))
    room, period = map(
        int,
        re.fullmatch(
            rf"(?:{bodies}) that stays at (\d+)°C\. The difference between its temperature and "
            r"the room's temperature is multiplied by the same factor every (\d+) minutes\.",
            q.stem[0]["text"],
        ).groups(),
    )
    start, middle, after = map(
        int,
        re.fullmatch(
            r"It is at (\d+)°C at first and at (\d+)°C after (\d+) minutes\.", q.stem[1]["text"]
        ).groups(),
    )
    minutes = int(re.search(r"after (\d+) minutes\?", q.stem[-1]["text"])[1])
    if after != period or minutes % period or not (start - middle) * (middle - room) > 0:
        raise ValueError("a temperature that does not close on the room's")
    at = Fraction(start)
    for _ in range(minutes // period):
        at = room + (at - room) * Fraction(middle - room, start - room)
    return at


def _solve_periods(q: Printed) -> Fraction:
    _expect(
        q,
        _like(*(row[0] for row in PERIODS)),
        r"(How many will there be|How many milligrams are left) after \d+ [a-z]+\?",
    )
    story = q.stem[0]["text"]
    start = int(re.search(r"\d+", story)[0])
    n = int(re.search(r"after (\d+) ", q.stem[-1]["text"])[1])
    words = {"doubles": 2, "triples": 3, "half of it is gone": Fraction(1, 2)}
    (factor,) = [value for word, value in words.items() if word in story]
    total = Fraction(start)
    for _ in range(n):
        total *= factor
    return total


def _solve_table(q: Printed) -> list[str]:
    _expect(q, r"The table gives some values of the function \\\(f\\\)\.", re.escape(TABLE))
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    points = [(int(x[2:-2]), int(y[2:-2])) for x, y in rows]
    right = []
    for ident, content in q.options:
        expression = _right_side(formulas(content)[0])
        if all(c.value(expression, x=x) == y for x, y in points):
            right.append(ident)
    return right


def _solve_top(q: Printed) -> Fraction:
    lead = "|".join(re.escape(story) for story, *_ in THROWS)
    _expect(
        q,
        rf"({lead}) "
        + re.escape(r"Its height in meters, \(t\) seconds later, is given by the ")
        + r"function below\.",
        r".+",
    )
    expression = _right_side(q.stem[1]["tex"])
    time, height = _vertex(expression, "t")
    text = q.stem[-1]["text"]
    if re.fullmatch(r"What is the greatest height, in meters, that the \w+ reaches\?", text):
        return height
    if re.fullmatch(r"After how many seconds is the \w+ at its greatest height\?", text):
        return time
    raise ValueError(f"unknown question: {text}")


def solve_models(q: Printed):
    text = q.stem[-1]["text"]
    if text == TABLE:
        return _solve_table(q)
    if text == DEFINES:
        return _solve_growth(q)
    if re.fullmatch(re.escape(LATER).replace(re.escape("#"), r"\d+"), text):
        return _solve_toward_room(q)
    if text.startswith(("How many will there be", "How many milligrams are left")):
        return _solve_periods(q)
    if "greatest height" in text:
        return _solve_top(q)
    return _solve_two_points(q)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_read,
        solve_read,
        est_seconds={"easy": 45, "medium": 75, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        "t2",
        T2_VERSION,
        ("easy", "medium", "hard"),
        draw_models,
        solve_models,
        est_seconds={"easy": 55, "medium": 75, "hard": 100},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------------


def _asked(q, line: str) -> None:
    if plain_text(q.stem[-1:]) != line:
        raise ValueError("another question than the one this check answers")


def _one(q, fits) -> str:
    (found,) = [ident for ident, content in q.options.items() if fits(formulas(content)[0])]
    return found


def _drawn_points(q) -> list[tuple[int, int]]:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"].replace("−", "-")
    points = [(int(x), int(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", words)]
    if len(points) < 3:
        raise ValueError("too few points to tell the curve")
    return points


def _through(q, line: str) -> str:
    """s01 and s03: the one option that passes through every point the description names."""
    _asked(q, line)
    points = _drawn_points(q)

    def passes(tex: str) -> bool:
        expression = _right_side(tex)
        return all(c.value(expression, x=x) == y for x, y in points)

    return _one(q, passes)


def _picture_s01(q) -> str:
    return _through(q, r"Which equation defines \(f\)?")


def _picture_s03(q) -> str:
    return _through(q, r"Which equation defines \(g\)?")


def _touching(q) -> Fraction:
    """s04: the shift that leaves one zero is the one that sends the highest point to zero."""
    _asked(q, r"What is the value of \(k\)?")
    if "exactly one point" not in q.stem[1]["text"] or "j(x) = h(x) + k" not in q.stem[1]["text"]:
        raise ValueError("another function or another condition")
    points = _drawn_points(q)
    return Fraction(-max(y for _, y in points))


def _least_value(q) -> Fraction:
    """s07: whole constants are tried until the two points and the least value all fit."""
    _asked(
        q,
        r"The least value of \(y\) on this graph is \(-2\). What is the value of \(c\)?",
    )
    first, second = map(
        int,
        re.search(
            r"has the same height at \\\(x = (-?\d+)\\\) and at \\\(x = (-?\d+)\\\)\.",
            q.stem[0]["text"],
        ).groups(),
    )
    fits = [
        constant
        for b in range(-60, 61)
        for constant in range(-60, 61)
        if first * first + b * first == second * second + b * second
        and constant - Fraction(b * b, 4) == -2
    ]
    (answer,) = fits
    return Fraction(answer)


def _yearly_factor(q) -> Fraction:
    """s08: hundredths are tried until two years give the printed increase."""
    _asked(q, r"What is the value of \(k\)?")
    percent, years = map(
        int,
        re.match(
            r"A population increases by (\d+)% every (\d+) years\.", q.stem[0]["text"]
        ).groups(),
    )
    wanted = 1 + Fraction(percent, 100)
    (k,) = [Fraction(n, 100) for n in range(1, 500) if Fraction(n, 100) ** years == wanted]
    return k


def _intercept_constant(q) -> Fraction:
    """s09: k is tried until the product at 0 is the y-coordinate printed."""
    _asked(q, r"What is the value of \(k\)?")
    story = q.stem[0]["text"]
    expression = mathread.read_expr(re.search(r"f\(x\) = (.+?)\\\)", story)[1])
    height = int(re.search(r"\(0, (-?\d+)\)", story)[1])
    (k,) = [k for k in range(-50, 51) if c.value(expression, x=0, k=k) == height]
    return Fraction(k)


def _shows_least(q) -> str:
    """s10: the form whose added number is the least value, checked against the values."""
    if "shows the least value" not in q.stem[-1]["text"]:
        raise ValueError("another feature is asked for")
    texts = {ident: formulas(content)[0] for ident, content in q.options.items()}
    values = {
        ident: [c.value(mathread.read_expr(tex), x=x) for x in range(-10, 11)]
        for ident, tex in texts.items()
    }
    if len({tuple(row) for row in values.values()}) != 1:
        raise ValueError("the four forms are not one function")
    least = min(next(iter(values.values())))

    def shows(tex: str) -> bool:
        found = re.fullmatch(r"\(x [+-] \d+\)\^\{2\} ([+-]) (\d+)", tex)
        return bool(found) and int(found[1] + found[2]) == least

    (found,) = [ident for ident, tex in texts.items() if shows(tex)]
    return found


def _parabola_through(points) -> Callable:
    """The one quadratic through the described points, three fixing it and the rest confirming."""
    (p, u), (r, v), (s, w) = points[:3]
    a = (Fraction(w - u, s - p) - Fraction(v - u, r - p)) / (s - r)
    b = Fraction(v - u, r - p) - a * (p + r)
    constant = u - a * p * p - b * p

    def rule(x):
        return a * x * x + b * x + constant

    if not a or any(rule(x) != y for x, y in points):
        raise ValueError("the described points are not on one parabola")
    return rule


def _drawn_minimum(q) -> Fraction:
    """s11: the lowest value of the parabola the description names."""
    _asked(q, "What is the least height, in meters, of the rope above the ground?")
    rule = _parabola_through(_drawn_points(q))
    square = (rule(1) + rule(-1)) / 2 - rule(0)
    if square < 0:
        raise ValueError("this parabola has no least value")
    return min(rule(Fraction(n, 2)) for n in range(-40, 41))


def _drawn_value(q) -> Fraction:
    """s12: the drawn parabola, followed to an input off the drawing."""
    found = re.fullmatch(r"What is the value of \\\(f\((-?\d+)\)\\\)\?", q.stem[-1]["text"])
    if not found:
        raise ValueError("another question than the one this check answers")
    return _parabola_through(_drawn_points(q))(int(found[1]))


def _drawn_cubic(q) -> str:
    return _through(q, r"Which equation could define \(f\)?")


_GRID = [Fraction(n, 2) for n in range(-60, 61)]


def _rule(tex: str, name: str = "x") -> Callable[[Fraction], Fraction]:
    """The right side of a printed rule, as a function of its one variable."""
    expression = mathread.read_expr(tex)
    return lambda value: c.value(expression, **{name: value})


def _table(q) -> list[tuple[Fraction, Fraction]]:
    return [(Fraction(x), Fraction(y)) for x, y in c.cells(q)]


def _picture(q) -> tuple[str, list[tuple[Fraction, Fraction]]]:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    return figure["long_description"], c.drawn_points(q)


def _through_three(points) -> Callable[[Fraction], Fraction]:
    """The polynomial of degree two through three points, by Lagrange."""
    (a, p), (b, r), (d, s) = points

    def at(x: Fraction) -> Fraction:
        return (
            p * (x - b) * (x - d) / ((a - b) * (a - d))
            + r * (x - a) * (x - d) / ((b - a) * (b - d))
            + s * (x - a) * (x - b) / ((d - a) * (d - b))
        )

    return at


def _inverse(q) -> Fraction:
    """s14: every positive half is put into the printed rule."""
    (given, asked) = c.page(
        q,
        r"The function \\\(f\\\) is defined by \\\(f\(x\) = (.+?)\\\)\.",
        r"For what positive value of \\\(x\\\) is \\\(f\(x\) = (\d+)\\\)\?",
    )
    rule = _rule(given[1])
    return c.only({x for x in _GRID if x > 0 and rule(x) == int(asked[1])})


def _starting_number(q) -> str:
    """s15: the model is put at t = 0."""
    (given, asked) = c.page(
        q,
        r"The function \\\(N\(t\) = (\d+)\(([\d.]+)\)\^\{t\}\\\) models the number of followers "
        r"a podcast has \\\(t\\\) months after it started\.",
        r"What does (\d+) mean in this function\?",
    )
    start = Fraction(given[1]) * Fraction(given[2]) ** 0
    if int(asked[1]) != start:
        raise ValueError("another number is asked about")
    wanted = f"The podcast had {start} followers when it started."
    (found,) = [i for i, content in q.options.items() if plain_text(content) == wanted]
    return found


def _above_axis(q) -> str:
    """s16: the sign of a parabola that opens downward, between its two drawn zeros."""
    c.page(q, r"For which values of \\\(x\\\) is \\\(f\(x\) > 0\\\)\?")
    words, points = _picture(q)
    if "opens downward" not in words:
        raise ValueError("another figure than the one this check reads")
    low, high = sorted(x for x, y in points if y == 0)
    truth = [-(x - low) * (x - high) > 0 for x in _GRID]

    def fits(tex: str) -> bool:
        parts = tex.split(r" \text{ or } ")
        return [any(c.holds(part, x=x) for part in parts) for x in _GRID] == truth

    return _one(q, fits)


def _twice(q) -> Fraction:
    """s17: the table is looked up twice."""
    (_, asked) = c.page(
        q,
        r"The table gives some values of the function \\\(f\\\)\.",
        r"What is the value of \\\(f\(f\((\d+)\)\)\\\)\?",
    )
    table = dict(_table(q))
    return table[table[Fraction(asked[1])]]


def _crosses_at(q) -> str:
    """s18: each rule is put at x = 0."""
    (asked,) = c.page(
        q, r"Which function has a graph that crosses the y-axis at \\\(\(0, (-?\d+)\)\\\)\?"
    )
    return _one(q, lambda tex: _rule(tex.removeprefix("f(x) = "))(Fraction(0)) == int(asked[1]))


def _height_read(q) -> str:
    """s19: the printed value is checked and the statement that reads it is found."""
    (given, asked) = c.page(
        q,
        r"The function \\\(h\(t\) = (.+?)\\\) models the height, in meters, of a firework shell "
        r"\\\(t\\\) seconds after it is launched\.",
        r"What does \\\(h\((\d+)\) = (\d+)\\\) mean\?",
    )
    time, height = int(asked[1]), int(asked[2])
    if _rule(given[1], "t")(Fraction(time)) != height:
        raise ValueError("the printed value is wrong")
    wanted = f"The shell is {height} meters high {time} seconds after launch."
    (found,) = [i for i, content in q.options.items() if plain_text(content) == wanted]
    return found


def _levelling(q) -> str:
    """s20: the rule that passes the drawn points and levels off where the curve does."""
    c.page(q, r"Which equation defines \\\(g\\\)\?")
    words, points = _picture(q)
    floor = int(re.search(r"levels off above y = (-?\d+)", words)[1])

    def fits(tex: str) -> bool:
        rule = _rule(tex.removeprefix("g(x) = "))
        far = rule(Fraction(40)) - floor
        return all(rule(x) == y for x, y in points) and 0 < far < Fraction(1, 1000)

    return _one(q, fits)


def _step_back(q) -> Fraction:
    """s21: the factor from each pair of rows, and one step back from the first."""
    c.page(
        q,
        r"The table gives values of the exponential function \\\(f\(x\) = ab\^\{x\}\\\), where "
        r"\\\(a\\\) and \\\(b\\\) are constants\.",
        r"What is the value of \\\(f\(0\)\\\)\?",
    )
    rows = _table(q)
    if any(after[0] - before[0] != 1 for before, after in zip(rows, rows[1:])):
        raise ValueError("the rows are not one step apart")
    factor = c.only({after[1] / before[1] for before, after in zip(rows, rows[1:])})
    first_x, first = rows[0]
    return first / factor ** int(first_x)


def _period_read(q) -> str:
    """s22: each claimed rate and period against the model at many times."""
    (given, _) = c.page(
        q,
        r"The function \\\(A\(t\) = (\d+)\(([\d.]+)\)\^\{\\frac\{t\}\{(\d+)\}\}\\\) models the "
        r"value, in dollars, of a stamp collection \\\(t\\\) months after it was bought\.",
        r"Which is the best interpretation of this function\?",
    )
    factor, period = float(given[2]), int(given[3])

    def fits(content) -> bool:
        rate, step = re.fullmatch(
            r"The value rises by (\d+)% every (?:(\d+) months|month)\.", plain_text(content)
        ).groups()
        step = int(step or 1)
        claimed = 1 + int(rate) / 100
        return abs(factor ** (step / period) - claimed) < 1e-9

    (found,) = [i for i, content in q.options.items() if fits(content)]
    return found


def _lowered_zero(q) -> Fraction:
    """s23: the drawn parabola less the printed number, zero at which halves."""
    (given,) = c.page(
        q,
        r"The function \\\(g\\\) is defined by \\\(g\(x\) = f\(x\) - (\d+)\\\)\. What is the "
        r"greater of the two values of \\\(x\\\) at which the graph of \\\(y = g\(x\)\\\) crosses "
        r"the x-axis\?",
    )
    _, points = _picture(q)
    f = _through_three(points[:3])
    if any(f(x) != y for x, y in points):
        raise ValueError("the points named are not on one parabola")
    return max(x for x in _GRID if f(x) == int(given[1]))


def _range_of(q) -> str:
    """s24: the least value found on a grid, against each claimed range."""
    (given, _) = c.page(
        q,
        r"The function \\\(f\\\) is defined by \\\(f\(x\) = (.+?)\\\)\.",
        r"What is the range of \\\(f\\\), the set of all values that \\\(f\(x\)\\\) takes\?",
    )
    rule = _rule(given[1])
    values = [rule(x) for x in _GRID]
    least = min(values)
    if not rule(Fraction(1000)) > 100000 < rule(Fraction(-1000)):
        raise ValueError("the check reads a parabola that opens upward")

    def fits(content) -> bool:
        claim = re.fullmatch(r"f\(x\) \\ge (-?\d+)", plain_text(content))
        return bool(claim) and int(claim[1]) == least

    (found,) = [i for i, content in q.options.items() if fits(content)]
    return found


def _stretch_from_point(q) -> Fraction:
    """s25: the constant from the printed point, then the value at 0."""
    (given, _) = c.page(
        q,
        r"The function \\\(f\(x\) = a\(x - (\d+)\)\^\{2\} \+ (\d+)\\\), where \\\(a\\\) is a "
        r"constant, has a graph that passes through \\\(\((-?\d+), (-?\d+)\)\\\)\.",
        r"What is the value of \\\(f\(0\)\\\)\?",
    )
    h, k, x, y = (int(given[i]) for i in (1, 2, 3, 4))
    a = c.root(lambda a: a * (x - h) ** 2 + k - y)
    return a * h**2 + k


def _new_factor(q) -> Fraction:
    """s26: g is put at several x and divided by the power."""
    (given, _) = c.page(
        q,
        r"The function \\\(f\\\) is defined by \\\(f\(x\) = (.+?)\\\), and \\\(g\(x\) = "
        r"f\(x \+ (\d+)\)\\\)\.",
        r"The function \\\(g\\\) can be written as \\\(g\(x\) = k \\cdot 2\^\{x\}\\\), where "
        r"\\\(k\\\) is a constant\. What is the value of \\\(k\\\)\?",
    )
    f = _rule(given[1])
    return c.only({f(Fraction(x + int(given[2]))) / Fraction(2) ** x for x in range(4)})


def _down_to(q) -> Fraction:
    """s27: whole years one after another until the model reaches the price."""
    (given, asked) = c.page(
        q,
        r"The resale price, in dollars, of a laptop \\\(t\\\) years after it was bought is "
        r"modeled by \\\(R\(t\) = (\d+)\\left\(\\frac\{1\}\{2\}\\right\)\^\{\\frac\{t\}\{(\d+)\}"
        r"\}\\\)\.",
        r"After how many years is the resale price \$(\d+)\?",
    )
    start, period, target = int(given[1]), int(given[2]), int(asked[1])
    return Fraction(next(t for t in range(200) if abs(start * 0.5 ** (t / period) - target) < 1e-9))


def _against_a_wall(q) -> Fraction:
    """s28: every width in half meters, with the rest of the fence on the long side."""
    (given, _) = c.page(
        q,
        r"Ivo has (\d+) meters of fencing for a dog run in the shape of a rectangle\. One side is "
        r"the house wall and needs no fence\.",
        r"What is the greatest possible area of the dog run, in square meters\?",
    )
    words, _points = _picture(q)
    if "House wall" not in words or "left and right sides" not in words:
        raise ValueError("another figure than the one this check reads")
    fence = int(given[1])
    widths = [Fraction(n, 2) for n in range(1, fence)]
    return max(x * (fence - 2 * x) for x in widths)


def _next_value(q) -> Fraction:
    """s29: the parabola through the three rows, at the asked x."""
    (_, asked) = c.page(
        q,
        r"The table gives three values of the quadratic function \\\(f\\\)\.",
        r"What is the value of \\\(f\((\d+)\)\\\)\?",
    )
    return _through_three(_table(q))(Fraction(asked[1]))


def _two_growths(q) -> str:
    """s30: both models are worked out exactly for sixty years."""
    (given, _) = c.page(
        q,
        r"The daily visitors of two websites \\\(t\\\) years after they opened are modeled by "
        r"\\\(f\(t\) = (\d+) \+ (\d+)t\\\) and \\\(g\(t\) = (\d+)\(([\d.]+)\)\^\{t\}\\\), where "
        r"\\\(t\\\) is a whole number\.",
        r"Which statement is true\?",
    )
    start, rise, first = int(given[1]), int(given[2]), int(given[3])
    factor = Fraction(given[4])
    model = {
        "f": lambda t: start + rise * t,
        "g": lambda t: first * factor**t,
    }

    def fits(content) -> bool:
        one, sign, two, bound, only = re.fullmatch(
            r"([fg])\(t\) (>|=) ([fg])\(t\) (?:for every t(?: \\ge (\d+))?|only at t = (\d+))\.",
            plain_text(content).replace("\\(", "").replace("\\)", ""),
        ).groups()
        if only is not None:
            if sign != "=":
                raise ValueError("only an equality can hold at one time alone")
            return all((model[one](t) == model[two](t)) == (t == int(only)) for t in range(61))
        times = range(int(bound or 0), 61)
        if sign == "=":
            return all(model[one](t) == model[two](t) for t in times)
        return all(model[one](t) > model[two](t) for t in times)

    (found,) = [i for i, content in q.options.items() if fits(content)]
    return found


def _one(q, fits) -> str:
    """The single option whose one formula passes."""
    (found,) = [i for i, content in q.options.items() if fits(*formulas(content))]
    return found


CHECKS = {
    "s01": _picture_s01,
    "s03": _picture_s03,
    "s04": _touching,
    "s07": _least_value,
    "s08": _yearly_factor,
    "s09": _intercept_constant,
    "s10": _shows_least,
    "s11": _drawn_minimum,
    "s12": _drawn_value,
    "s13": _drawn_cubic,
    "s14": _inverse,
    "s15": _starting_number,
    "s16": _above_axis,
    "s17": _twice,
    "s18": _crosses_at,
    "s19": _height_read,
    "s20": _levelling,
    "s21": _step_back,
    "s22": _period_read,
    "s23": _lowered_zero,
    "s24": _range_of,
    "s25": _stretch_from_point,
    "s26": _new_factor,
    "s27": _down_to,
    "s28": _against_a_wall,
    "s29": _next_value,
    "s30": _two_growths,
}
