r"""Linear functions.

``t1`` works with a function's rule: a value, the input for a value, or the rule for a story
(easy); a value from two others, the rule for a table, or the change over a step (medium); a
shifted input, or a rule pinned by a value and a difference (hard). ``t2`` reads what a function
says: the meaning of a number, an intercept, or an amount after a time (easy); the x-intercept or
the time for an amount (medium); a graph shifted sideways, a function given by two of its values,
or a rule from a step and one value (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_shifted_input``: putting the asked number in for x fails, because f takes x + h.
* ``_conditions``: the difference is not the slope and the given value is not the start.
* ``_shifted_graph``: a sideways shift moves the y-intercept by the slope times the shift, not by
  the shift, and a shift to the right subtracts inside f.
* ``_two_functions``: g is given by two values, neither at 0, so its rule has to be built before
  the two can be set equal.
* ``_step_rule``: reading the added number as the slope and the given value as the constant both
  fail.

``draw`` starts from the slope and the value asked for. The solvers read the print: a rule is
evaluated at chosen points, a story's numbers are counted through one step at a time, and each
wording of a meaning is tried against the function.
"""

from __future__ import annotations

import re
from collections.abc import Callable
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
    plain_text,
    table,
)
from apcy.trainer.templates.sat_math import _common as c

SKILL = "sat-m-a-02"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line


def _rule(name: str, m, b, var: str = "x") -> str:
    return f"{name}({var}) = {mathwrite.linear(m, b, var)}"


def _signed(value: int) -> str:
    return f"{'-' if value < 0 else '+'} {abs(value)}"


def _defined(rule: str) -> str:
    return rf"The function \(f\) is defined by \({rule}\)."


def _point(x, y) -> str:
    return f"({mathwrite.number(x)}, {mathwrite.number(y)})"


# -- t1, easy ----------------------------------------------------------------------


def _evaluate(rng: Random) -> Draft:
    b = c.nonzero(rng, -12, 12)
    if rng.random() < 0.3:
        below = rng.choice((2, 3, 4))
        m = Fraction(c.nonzero(rng, -5, 7), below)
        a = below * c.nonzero(rng, -5, 6)
        if m.denominator == 1:
            raise Reject("a fraction that stays one")
    else:
        m, a = c.nonzero(rng, -7, 9), c.nonzero(rng, -8, 9)
        if abs(m) == 1:
            raise Reject("a coefficient that shows")
    key = m * a + b
    if abs(a) == 1 or a == b:
        raise Reject("plain numbers")
    return Draft(
        stem=[
            paragraph(_defined(_rule("f", m, b))),
            paragraph(rf"What is the value of \(f({a})\)?"),
        ],
        answer=c.typed(
            key,
            [
                (
                    m * (a + b),
                    "The constant was added to the input before multiplying.",
                    "partial-step",
                ),
                (m * a - b, "The sign of the constant was turned round.", "lost-sign"),
                (-m * a + b, "Check the sign of the product.", "lost-sign"),
                (m + a + b, "The input is multiplied by the number beside x, not added to it."),
            ],
        ),
        explanation=[
            math(
                f"f({a}) = {mathwrite.number(m)} \\cdot {c.paren(a)} {_signed(b)} = "
                f"{mathwrite.number(key)}",
                display=True,
            )
        ],
    )


def _input_for(rng: Random) -> Draft:
    m, x, b = c.nonzero(rng, -7, 9), c.nonzero(rng, -9, 12), c.nonzero(rng, -12, 12)
    value = m * x + b
    if abs(m) == 1 or not value or abs(value) > 90 or value == x:
        raise Reject("plain numbers")
    return Draft(
        stem=[
            paragraph(_defined(_rule("f", m, b))),
            paragraph(rf"For what value of \(x\) is \(f(x) = {value}\)?"),
        ],
        answer=c.typed(
            x,
            [
                (
                    m * value + b,
                    f"This is f({value}). Here {value} is the output, not the input.",
                    "input-output",
                ),
                (
                    Fraction(value + b, m),
                    "The constant changed sides without changing its sign.",
                    "lost-sign",
                ),
                (value - b, f"This is {m}x. Divide by {m}.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph(rf"Set the rule equal to \({value}\) and solve:"),
            math(f"{mathwrite.linear(m, b)} = {value}", display=True),
            math(f"x = {x}", display=True),
        ],
    )


# (the opening, the quantity asked for, the function's name, its variable, what it counts,
# whether the amount rises, the range of the start, the range of the rate). The two ranges overlap,
# so the rate is the larger number about as often as the smaller one.
STORIES = (
    (
        "A shelf holds {s} books, and {r} books are added each week.",
        "the number of books on the shelf",
        "N",
        "w",
        "weeks",
        True,
        (4, 30),
        (4, 30),
    ),
    (
        "A jar has {s} coins in it, and {r} coins are added each day.",
        "the number of coins in the jar",
        "C",
        "d",
        "days",
        True,
        (5, 40),
        (5, 40),
    ),
    (
        "A climber starts {s} meters above a ledge and goes up {r} meters each minute.",
        "the height of the climber above the ledge, in meters,",
        "H",
        "m",
        "minutes",
        True,
        (3, 20),
        (3, 20),
    ),
    (
        "The temperature is {s} degrees Celsius at noon and falls {r} degrees each hour.",
        "the temperature, in degrees Celsius,",
        "T",
        "h",
        "hours",
        False,
        (2, 9),
        (2, 9),
    ),
    (
        "A drone is {s} meters above the rim of a canyon and descends {r} meters each second.",
        "the height of the drone above the rim, in meters,",
        "R",
        "t",
        "seconds",
        False,
        (4, 20),
        (4, 20),
    ),
    (
        "A balloon is {s} meters above the roof of a tower and sinks {r} meters each second.",
        "the height of the balloon above the roof, in meters,",
        "B",
        "t",
        "seconds",
        False,
        (3, 18),
        (3, 18),
    ),
)


def _which_function(rng: Random) -> Draft:
    opening, asked, name, var, units, rising, starts, rates = rng.choice(STORIES)
    s, r = rng.randint(*starts), rng.randint(*rates)
    if s == r:
        raise Reject("two different numbers")

    def rule(body: str) -> str:
        return f"{name}({var}) = {body}"

    exchanged = f"{s} is the amount at the start and {r} is the rate, so they are exchanged here."
    direction = (
        "The amount goes up, so the term with the variable is added."
        if rising
        else "The amount goes down, so the term with the variable is taken away."
    )
    rules = {
        (True, False): rule(f"{r}{var} + {s}"),
        (True, True): rule(f"{s}{var} + {r}"),
        (False, False): rule(f"{s} - {r}{var}"),
        (False, True): rule(f"{r} - {s}{var}"),
    }
    options = []
    for (up, swapped), text in rules.items():
        if up == rising and not swapped:
            why = "The rate multiplies the time, and the starting amount stands alone."
            options.append(Option(c.shown(text), why, True))
        elif up == rising:
            options.append(Option(c.shown(text), exchanged, trap="rate-start"))
        elif not swapped:
            options.append(Option(c.shown(text), direction, trap="lost-sign"))
        else:
            options.append(Option(c.shown(text), f"{direction} {exchanged}", trap="lost-sign"))
    return Draft(
        stem=[
            paragraph(opening.format(s=s, r=r)),
            paragraph(rf"The function \({name}\) gives {asked} after \({var}\) {units}."),
            paragraph("Which equation defines this function?"),
        ],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                f"At the start the amount is {s}, and it {'rises' if rising else 'falls'} by {r} "
                "for each unit of time:"
            ),
            math(rules[rising, False], display=True),
        ],
        identity=f"story {name} {s} {r}",
    )


# -- t1, medium --------------------------------------------------------------------


def _two_values(rng: Random) -> Draft:
    m, b = c.nonzero(rng, -6, 8), c.nonzero(rng, -12, 12)
    p, q = sorted(rng.sample(range(1, 10), 2))
    at = rng.randint(0, 15)
    if abs(m) == 1 or q - p < 2 or at in (p, q):
        raise Reject("a step to divide by")
    first, second, key = m * p + b, m * q + b, m * at + b
    if not first or not second:
        raise Reject("plain values")
    change = second - first
    return Draft(
        stem=[
            paragraph(
                rf"For the linear function \(f\), \(f({p}) = {first}\) and \(f({q}) = {second}\)."
            ),
            paragraph(rf"What is the value of \(f({at})\)?"),
        ],
        answer=c.typed(
            key,
            [
                (
                    m * at + first,
                    f"f({p}) was used as the value at 0. It is the value at {p}.",
                    "rate-start",
                ),
                (
                    first + Fraction(at - p, m),
                    "The slope was taken upside down: it is the change in f over the change in x.",
                    "input-output",
                ),
                (
                    first + change * (at - p),
                    f"The change in f was not divided by the {q - p} units it covers.",
                    "partial-step",
                ),
            ],
        ),
        explanation=[
            paragraph("The slope is the change in f divided by the change in x:"),
            math(rf"\frac{{{second} - {c.paren(first)}}}{{{q} - {p}}} = {m}", display=True),
            paragraph(rf"Step from \(x = {p}\) to \(x = {at}\):"),
            math(f"f({at}) = {first} + {c.paren(m)} \\cdot {c.paren(at - p)} = {key}", True),
        ],
    )


def _table_numbers(rng: Random) -> tuple:
    """A table's numbers and the wrong slope. Which number of each pair is the smaller one is
    drawn first, so that the sizes say nothing."""
    smaller_slope, smaller_constant = rng.random() < 0.5, rng.random() < 0.5
    for _ in range(500):
        m, b = c.nonzero(rng, -8, 8), c.nonzero(rng, -24, 24)
        x0, step = rng.randint(1, 4), rng.randint(2, 4)
        first, wide = m * x0 + b, m * step
        if abs(m) < 2 or step == abs(m) or not first or abs(b) == abs(first):
            continue
        others = (
            (wide, f"The change in f is {wide} for every {step} units of x, so divide by {step}."),
            (step, f"{step} is how far x moves between rows. Divide the change in f by it."),
        )
        fitting = [row for row in others if (abs(m) < abs(row[0])) == smaller_slope]
        if fitting and (abs(b) < abs(first)) == smaller_constant:
            return m, b, x0, step, first, *rng.choice(fitting)
    raise Reject("the drawn order")


def _table_function(rng: Random) -> Draft:
    m, b, x0, step, first, other, slip = _table_numbers(rng)
    inputs = [x0 + step * i for i in range(3)]
    wide = m * step
    start = f"{first} is f({x0}), not the value at 0."

    def option(slope, constant: int, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(_rule("f", slope, constant)), feedback, correct, trap)

    return Draft(
        stem=[
            paragraph(r"The table gives values of the linear function \(f\)."),
            table([r"\(x\)", r"\(f(x)\)"], [[rf"\({x}\)", rf"\({m * x + b}\)"] for x in inputs]),
            paragraph(r"Which equation defines \(f\)?"),
        ],
        answer=Choices(
            (
                option(m, b, "Every row of the table fits this rule.", True),
                option(m, first, start, trap="rate-start"),
                option(other, b, slip, trap="input-output"),
                option(other, first, f"{slip} Also, {start}", trap="input-output"),
            )
        ),
        explanation=[
            paragraph(
                rf"From one row to the next, \(x\) goes up by {step} and \(f(x)\) by {wide}:"
            ),
            math(rf"\frac{{{wide}}}{{{step}}} = {m}", display=True),
            paragraph(
                rf"The row \(x = {x0}\) then gives the constant, "
                rf"\({first} - {c.paren(m)} \cdot {x0} = {b}\)."
            ),
        ],
        identity=f"table {m} {b} {x0} {step}",
    )


def _change(rng: Random) -> Draft:
    m, b, d = c.nonzero(rng, -9, 9), c.nonzero(rng, -15, 15), rng.randint(2, 12)
    if abs(m) == 1 or abs(m) == d or not m * d + b:
        raise Reject("numbers that stay apart")
    key = abs(m * d)
    word = "increase" if m > 0 else "decrease"
    return Draft(
        stem=[
            paragraph(_defined(_rule("f", m, b))),
            paragraph(
                rf"When the value of \(x\) increases by {d}, by how much does the value of "
                rf"\(f(x)\) {word}?"
            ),
        ],
        answer=c.typed(
            key,
            [
                (
                    abs(m * d + b),
                    "The constant is the same before and after, so it adds nothing to the change.",
                    "rate-start",
                ),
                (abs(m), f"This is the change for 1 unit of x. Here x moves {d}.", "partial-step"),
                (abs(m) + d, "The two numbers are multiplied, not added."),
            ],
        ),
        explanation=[
            paragraph(f"Each step of 1 in x changes f(x) by {m}, and there are {d} steps:"),
            math(f"{c.paren(m)} \\cdot {d} = {m * d}", display=True),
            *([paragraph(f"So f(x) goes down by {key}.")] if m < 0 else []),
        ],
    )


# -- t1, hard ----------------------------------------------------------------------


def _shifted_input(rng: Random) -> Draft:
    m, q = c.nonzero(rng, -6, 7), c.nonzero(rng, -15, 15)
    h, at = c.nonzero(rng, -7, 7), rng.randint(2, 14)
    if abs(m) == 1 or abs(h) == 1 or at == h or q == h:
        raise Reject("a shift that shows")
    key = m * (at - h) + q
    inner = f"x {_signed(h)}"
    return Draft(
        stem=[
            paragraph(
                rf"The function \(f\) is linear, and \(f({inner}) = {mathwrite.linear(m, q)}\) for "
                rf"all values of \(x\)."
            ),
            paragraph(rf"What is the value of \(f({at})\)?"),
        ],
        answer=c.typed(
            key,
            [
                (
                    m * at + q,
                    f"This puts x = {at}, which gives f({at + h}). The input is {inner}.",
                    "input-output",
                ),
                (
                    m * (at + h) + q,
                    f"The shift went the wrong way: {inner} = {at} gives x = {at - h}.",
                    "lost-sign",
                ),
                (
                    m * at + q - h,
                    "The shift belongs to the input, not to the output.",
                    "partial-step",
                ),
            ],
        ),
        explanation=[
            paragraph(rf"The input is \({at}\) when \({inner} = {at}\), that is \(x = {at - h}\):"),
            math(
                f"f({at}) = {m} \\cdot {c.paren(at - h)} {_signed(q)} = {key}",
                display=True,
            ),
        ],
    )


def _conditions(rng: Random) -> Draft:
    m, d = c.nonzero(rng, -6, 7), rng.randint(2, 6)
    p, at = rng.sample(range(1, 16), 2)
    start = c.nonzero(rng, -20, 30)
    whole = m * d
    if abs(m) == 1 or abs(at - p) < 2 or abs(at - p) == d:
        raise Reject("a step that must be divided")
    key = start + m * (at - p)
    return Draft(
        stem=[
            paragraph(
                rf"For the linear function \(f\), \(f({p}) = {start}\), and "
                rf"\(f(x + {d}) - f(x) = {whole}\) for all values of \(x\)."
            ),
            paragraph(rf"What is the value of \(f({at})\)?"),
        ],
        answer=c.typed(
            key,
            [
                (
                    start + whole * (at - p),
                    f"{whole} is the change over {d} units of x, not over 1.",
                    "partial-step",
                ),
                (
                    m * at + start,
                    f"f({p}) was used as the value at 0. It is the value at {p}.",
                    "rate-start",
                ),
                (
                    start - m * (at - p),
                    f"The step from {p} to {at} was counted the wrong way.",
                    "lost-sign",
                ),
            ],
        ),
        explanation=[
            paragraph(rf"The difference says that \(f\) changes by {whole} over {d} units:"),
            math(rf"\frac{{{whole}}}{{{d}}} = {m}", display=True),
            math(f"f({at}) = {start} + {c.paren(m)} \\cdot {c.paren(at - p)} = {key}", True),
        ],
    )


FAMILIES = {
    "easy": (_evaluate, _input_for, _which_function),
    "medium": (_two_values, _table_function, _change),
    "hard": (_shifted_input, _conditions),
}


def draw_rule(rng: Random, level: str) -> Draft:
    return c.drawn(FAMILIES[level], rng)


# -- t2, easy ----------------------------------------------------------------------

# (the sentence, the function, the unit of time, then the wordings: the rate, the start, the time
# to reach zero, one unit in)
MEANINGS = (
    (
        r"The function \(P(h) = {s} - {r}h\) gives the number of pages a reader has left in a book "
        r"\(h\) hours after starting it.",
        "P",
        "hour",
        "Each hour, the reader gets through {n} pages.",
        "The book has {n} pages left when the reader starts.",
        "The reader finishes the book {n} hours after starting.",
        "The reader has {n} pages left after 1 hour.",
    ),
    (
        r"The function \(L(t) = {s} - {r}t\) gives the height, in millimeters, of a candle \(t\) "
        r"hours after it is lit.",
        "L",
        "hour",
        "The candle gets {n} millimeters shorter each hour that it burns.",
        "The candle is {n} millimeters tall at the moment that it is lit.",
        "The candle burns out in {n} hours.",
        "The candle is {n} millimeters tall 1 hour after it is lit.",
    ),
    (
        r"The function \(C(d) = {s} - {r}d\) gives the number of cans of food left on a shelf "
        r"\(d\) days after it is filled.",
        "C",
        "day",
        "Each day, {n} cans are taken away.",
        "The shelf has {n} cans on it when it is first filled.",
        "The shelf is empty {n} days after it is filled.",
        "The shelf has {n} cans on it 1 day after it is filled.",
    ),
    (
        r"The function \(D(h) = {s} - {r}h\) gives the distance, in miles, that a bus still has "
        r"to travel \(h\) hours after it leaves.",
        "D",
        "hour",
        "Each hour, the bus gets {n} miles closer to the end of its trip.",
        "The whole trip is {n} miles long.",
        "The bus finishes its trip {n} hours after it leaves.",
        "The bus has {n} miles still to go 1 hour after it leaves.",
    ),
)
MEANT = r"What is the best interpretation of the number {n} in this function?"
STATED = r"In this context, what does \({name}({at}) = {value}\) mean?"


def _meaning(rng: Random) -> Draft:
    index = rng.randrange(len(MEANINGS))
    sentence, name, unit, *wordings = MEANINGS[index]
    r, whole = rng.randint(3, 25), rng.randint(6, 30)
    s = r * whole
    if whole in (r, s - r):
        raise Reject("two readings of one number")
    key = rng.randrange(4)
    n = (r, s, whole, s - r)[key]
    asked = (
        MEANT.format(n=n),
        MEANT.format(n=n),
        STATED.format(name=name, at=whole, value=0),
        STATED.format(name=name, at=1, value=s - r),
    )[key]
    truths = (
        (f"The number beside the variable, {r}, is the change in one {unit}.", "rate-start"),
        (f"The value at time 0 is the constant, {s}.", "rate-start"),
        (
            f"The value reaches zero after {whole} {unit}s, since {r} x {whole} = {s}.",
            "input-output",
        ),
        (f"After 1 {unit} the value is {s} - {r} = {s - r}.", "partial-step"),
    )
    options = []
    for i, words in enumerate(wordings):
        truth, trap = truths[i]
        feedback = truth if i == key else f"{truth} So this is not true of {n}."
        options.append(
            Option(
                [paragraph(words.format(n=n))],
                feedback,
                i == key,
                None if i == key else trap,
            )
        )
    return Draft(
        stem=[paragraph(sentence.format(s=s, r=r)), paragraph(asked)],
        answer=Choices(tuple(options)),
        explanation=[paragraph(truths[key][0])],
        identity=f"meaning {index} {s} {r} {key}",
    )


def _intercept_point(rng: Random) -> Draft:
    """The same four points serve both questions, so each is the key as often as the others."""
    steep = c.nonzero(rng, -6, 6)
    if abs(steep) == 1:
        raise Reject("a slope that shows")
    if rng.random() < 0.5:  # the value at 0 is the larger number
        m, x0 = steep, c.nonzero(rng, -9, 9)
    else:
        m, x0 = Fraction(1, steep), steep * c.nonzero(rng, -5, 5)
    b = int(-m * x0)
    if abs(x0) == 1 or abs(b) == 1 or abs(b) == abs(x0):
        raise Reject("four different points")
    axis = rng.choice("xy")
    key = (x0, 0) if axis == "x" else (0, b)
    said = {
        (x0, 0): ("The graph meets the x-axis where f(x) = 0.", "input-output"),
        (0, x0): (f"{x0} is where f(x) = 0, so it goes on the x-axis.", "input-output"),
        (0, b): ("The graph meets the y-axis where x = 0.", "input-output"),
        (b, 0): (f"{b} is f(0), so it goes on the y-axis.", "input-output"),
    }
    options = []
    for point, (words, trap) in said.items():
        correct = point == key
        feedback = words
        if not correct and (point[1] == 0) != (axis == "x"):
            feedback = f"{words} The {axis}-intercept is asked."
        options.append(
            Option(c.shown(_point(*point)), feedback, correct, None if correct else trap)
        )
    return Draft(
        stem=[
            paragraph(_defined(_rule("f", m, b))),
            paragraph(
                rf"In the xy-plane, what is the {axis}-intercept of the graph of \(y = f(x)\)?"
            ),
        ],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(rf"The graph meets the y-axis where \(x = 0\), and \(f(0) = {b}\)."),
            paragraph(rf"It meets the x-axis where \(f(x) = 0\), at \(x = {x0}\)."),
        ],
        identity=f"intercept {m} {x0} {axis}",
    )


# (the story, the unit of time, which way, the sentence that names a later amount)
AMOUNTS = (
    (
        "A warehouse has {s} boxes and ships {r} of them each hour.",
        "hours",
        -1,
        "the number of boxes in the warehouse",
        "{v} boxes are left.",
    ),
    (
        "A channel has {s} followers and gains {r} more each hour.",
        "hours",
        1,
        "the number of followers",
        "the channel has {v} followers.",
    ),
    (
        "A machine has made {s} labels and prints {r} more each minute.",
        "minutes",
        1,
        "the number of labels made",
        "the machine has made {v} labels in all.",
    ),
    (
        "A crate holds {s} apples, and a packer takes out {r} of them each minute.",
        "minutes",
        -1,
        "the number of apples in the crate",
        "{v} apples are left in the crate.",
    ),
)


def _amounts(rng: Random) -> tuple:
    story, unit, way, quantity, later = rng.choice(AMOUNTS)
    r, n = rng.randint(4, 18), rng.randint(6, 25)
    s = rng.randint(8, 40) * 10
    v = s + way * r * n
    if v <= 0 or v > 990:
        raise Reject("an amount that is left")
    return story.format(s=s, r=r), unit, way, quantity, later.format(v=v), s, r, n, v


# the story names the letters, so that the question line can be read
AMOUNT_THEN = r"What is the value of \(N\) when \(t = {}\)?"
HOW_LONG = r"What is the value of \(t\)?"


def _story_after(rng: Random) -> Draft:
    story, unit, way, quantity, _, s, r, n, v = _amounts(rng)
    return Draft(
        stem=[
            paragraph(rf"{story} Let \(N\) be {quantity} \(t\) {unit} later."),
            paragraph(AMOUNT_THEN.format(n)),
        ],
        answer=c.typed(
            v,
            [
                (r * n, f"This is the change alone. Start from {s}.", "rate-start"),
                (s - way * r * n, "The change went the wrong way.", "lost-sign"),
                (s + way * r, "This is the amount after just one unit of time.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph(
                f"Start with {s} and {'add' if way > 0 else 'take off'} {r} for each of the {n} "
                f"{unit}:"
            ),
            math(f"{s} {'+' if way > 0 else '-'} {r} \\cdot {n} = {v}", display=True),
        ],
    )


# -- t2, medium --------------------------------------------------------------------


def _zero(rng: Random) -> Draft:
    m, b = c.nonzero(rng, -9, 9), c.nonzero(rng, -36, 36)
    key = Fraction(-b, m)
    if abs(m) == 1 or key.denominator > 5 or abs(b) == abs(m):
        raise Reject("a crossing that can be typed")
    return Draft(
        stem=[
            paragraph(_defined(_rule("f", m, b))),
            paragraph(
                r"In the xy-plane, the graph of \(y = f(x)\) crosses the x-axis at \((a, 0)\). "
                r"What is the value of \(a\)?"
            ),
        ],
        answer=c.typed(
            key,
            [
                (b, "This is f(0), where the graph meets the y-axis.", "input-output"),
                (-key, "The constant changed sides without changing its sign.", "lost-sign"),
                (Fraction(-m, b), "The division is upside down.", "partial-step"),
            ],
        ),
        explanation=[
            paragraph(r"On the x-axis the value of the function is 0:"),
            math(f"{mathwrite.linear(m, b, 'a')} = 0", display=True),
            math(f"a = {mathwrite.number(key)}", display=True),
        ],
    )


def _story_when(rng: Random) -> Draft:
    story, unit, _, _, later, s, r, n, v = _amounts(rng)
    return Draft(
        stem=[
            paragraph(story),
            paragraph(rf"After \(t\) {unit}, {later}"),
            paragraph(HOW_LONG),
        ],
        answer=c.typed(
            n,
            [
                (
                    Fraction(v, r),
                    f"The starting {s} was left out: only the change takes time.",
                    "rate-start",
                ),
                (
                    Fraction(v + s, r),
                    "The starting amount was added where the difference is needed.",
                    "lost-sign",
                ),
                (
                    abs(v - s),
                    f"This is the change. Divide it by {r} to get the time.",
                    "partial-step",
                ),
            ],
        ),
        explanation=[
            paragraph(f"The amount changes by {r} each time, from {s} to {v}:"),
            math(rf"\frac{{{abs(v - s)}}}{{{r}}} = {n}", display=True),
        ],
    )


# -- t2, hard ----------------------------------------------------------------------


def _shifted_graph(rng: Random) -> Draft:
    m, b = c.nonzero(rng, -7, 7), c.nonzero(rng, -20, 20)
    k = rng.randint(2, 9)
    way = rng.choice(("left", "right"))
    if abs(m) == 1 or abs(b) == k:
        raise Reject("a shift that shows")
    opening = (
        rf"{_defined(_rule('f', m, b))} The graph of \(y = g(x)\) in the xy-plane is the graph of "
        rf"\(y = f(x)\) shifted {way} {k} units."
    )
    move = k if way == "right" else -k
    key = Fraction(b - m * move)
    inner = f"x {_signed(-move)}"
    line = r"What is the y-coordinate of the y-intercept of the graph of \(y = g(x)\)?"
    slips = [
        (b + m * move, f"The shift {way} was taken the other way.", "lost-sign"),
        (
            b - move,
            "The shift changes the input, so it is multiplied by the slope.",
            "partial-step",
        ),
        (b, f"A shift {way} moves the point where the graph meets the y-axis.", "rate-start"),
    ]
    return Draft(
        stem=[paragraph(opening), paragraph(line)],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(rf"Shifting {way} means \(g(x) = f({inner})\), so \(g(0) = f({-move})\):"),
            math(f"{m} \\cdot {c.paren(-move)} {_signed(b)} = {mathwrite.number(key)}", True),
        ],
    )


def _two_functions(rng: Random) -> Draft:
    a, n = c.nonzero(rng, 2, 9), c.nonzero(rng, -6, 7)
    b, x = c.nonzero(rng, -12, 20), rng.randint(2, 12)
    p, q = sorted(rng.sample([v for v in range(-5, 10) if v], 2))
    start = b + (a - n) * x  # g(0)
    first, second = start + n * p, start + n * q
    if a == n or abs(n) == 1 or a + n == 0 or not first or not second or q - p < 2:
        raise Reject("two lines that meet once")
    if x in (p, q) or abs(start) > 90:
        raise Reject("values that stay apart")
    return Draft(
        stem=[
            paragraph(
                rf"{_defined(_rule('f', a, b))} The function \(g\) is linear, with "
                rf"\(g({p}) = {first}\) and \(g({q}) = {second}\)."
            ),
            paragraph(r"For what value of \(x\) is \(f(x) = g(x)\)?"),
        ],
        answer=c.typed(
            x,
            [
                (
                    Fraction(first - b, a - n),
                    f"g({p}) was used as the value of g at 0. It is the value at {p}.",
                    "rate-start",
                ),
                (
                    Fraction(start - b, a + n),
                    "The x term of g changed sides without changing its sign.",
                    "lost-sign",
                ),
                (a * x + b, "This is the value both functions share, not x.", "input-output"),
            ],
        ),
        explanation=[
            paragraph(r"The two values of \(g\) give its slope, and one of them its constant:"),
            math(
                rf"\frac{{{second} - {c.paren(first)}}}{{{q} - {c.paren(p)}}} = {n}", display=True
            ),
            math(_rule("g", n, start), display=True),
            paragraph("Set the two rules equal:"),
            math(f"{mathwrite.linear(a, b)} = {mathwrite.linear(n, start)}", display=True),
            math(f"x = {x}", display=True),
        ],
    )


def _step_numbers(rng: Random) -> tuple:
    """As ``_table_numbers``: the sizes of the slopes and of the constants are drawn first. A
    wrong slope that is the larger one is often longer too, so the key is the smaller less often."""
    smaller_slope, smaller_constant = rng.random() < 0.4, rng.random() < 0.5
    for _ in range(500):
        k, m = rng.randint(2, 6), c.nonzero(rng, -8, 8)
        at, value = c.nonzero(rng, -7, 7), c.nonzero(rng, -20, 20)
        b, step = value - m * at, m * k
        if abs(m) < 2 or not b or abs(b) > 40 or abs(b) == abs(value):
            continue
        if (abs(b) < abs(value)) != smaller_constant:
            continue
        if smaller_slope:
            slip = f"{abs(step)} is the change over {k} units of x, not over 1."
            return k, m, at, value, b, step, step, slip
        if k < abs(m):
            slip = f"{k} is how far x moves. The slope is the change in f divided by it."
            return k, m, at, value, b, step, k if m > 0 else -k, slip
    raise Reject("the drawn order")


def _step_rule(rng: Random) -> Draft:
    """Two slopes by two constants: the text decides both."""
    k, m, at, value, b, step, other, slip = _step_numbers(rng)
    start = f"f({at}) = {value} is the value at {at}, not at 0."

    def option(slope: int, constant: int, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(_rule("f", slope, constant)), feedback, correct, trap)

    return Draft(
        stem=[
            paragraph(
                rf"The function \(f\) is linear. For all values of \(x\), "
                rf"\(f(x + {k}) = f(x) {_signed(step)}\). Also, \(f({at}) = {value}\)."
            ),
            paragraph(r"Which equation defines \(f\)?"),
        ],
        answer=Choices(
            (
                option(m, b, "The slope and the value given both fit.", True),
                option(m, value, start, trap="rate-start"),
                option(other, b, slip, trap="partial-step"),
                option(other, value, f"{slip} Also, {start}", trap="partial-step"),
            )
        ),
        explanation=[
            paragraph(rf"Over {k} units of \(x\) the function changes by {step}:"),
            math(rf"\frac{{{step}}}{{{k}}} = {m}", display=True),
            paragraph(
                rf"Then \(f({at}) = {value}\) gives the constant, "
                rf"\({value} - {c.paren(m)} \cdot {c.paren(at)} = {b}\)."
            ),
        ],
        identity=f"step {k} {m} {at} {value}",
    )


READING = {
    "easy": (_meaning, _intercept_point, _story_after),
    "medium": (_zero, _story_when),
    "hard": (_shifted_graph, _two_functions, _step_rule),
}


def draw_reading(rng: Random, level: str) -> Draft:
    return c.drawn(READING[level], rng)


# -- solvers ----------------------------------------------------------------------


def _function(tex: str, var: str = "x") -> Callable[[Fraction], Fraction]:
    """The rule printed after ``name(var) =``, refused if it is not linear."""
    found = re.fullmatch(rf"[A-Za-z]\({var}\) = (.+)", tex)
    if not found:
        raise ValueError(f"not a rule: {tex!r}")
    body = mathread.read_expr(found[1])

    def rule(at) -> Fraction:
        return c.value(body, **{var: Fraction(at)})

    if rule(7) != rule(0) + 7 * (rule(1) - rule(0)) or rule(-5) != 6 * rule(0) - 5 * rule(1):
        raise ValueError(f"{tex!r} is not linear")
    return rule


def _line_through(first: tuple, second: tuple) -> Callable:
    (p, y), (q, z) = first, second
    return lambda at: y + Fraction(z - y, q - p) * (at - p)


def _value_at(tex: str) -> tuple[Fraction, Fraction]:
    """``f(3) = -4`` as (3, -4)."""
    found = re.fullmatch(r"[a-z]\((-?\d+)\) = (-?\d+)", tex)
    if not found:
        raise ValueError(f"not a value: {tex!r}")
    return Fraction(found[1]), Fraction(found[2])


def _asked_input(tex: str) -> Fraction:
    found = re.fullmatch(r"f\((-?\d+)\)", tex)
    if not found:
        raise ValueError(f"not an input: {tex!r}")
    return Fraction(found[1])


def _judge_story(q: Printed) -> list[str]:
    opening = q.stem[0]["text"]
    start, rate = map(int, re.findall(r"\d+", opening))
    way = {"are added": 1, "goes up": 1, "falls": -1, "descends": -1, "sinks": -1}
    (step,) = [sign * rate for words, sign in way.items() if words in opening]
    (var,) = re.findall(r"after \\\(([a-z])\\\) ", q.stem[-2]["text"])
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        rule = _function(tex, var)
        if all(rule(t) == start + step * t for t in (0, 1, 5)):
            right.append(ident)
    return right


def _judge_table(q: Printed) -> list[str]:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    pairs = [tuple(Fraction(cell[2:-2]) for cell in row) for row in rows]
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        rule = _function(tex)
        if all(rule(x) == y for x, y in pairs):
            right.append(ident)
    return right


RULE_LINES = (
    r"What is the value of \(f(#)\)?",
    r"For what value of \(x\) is \(f(x) = #\)?",
    r"Which equation defines \(f\)?",
    r"Which equation defines this function?",
    r"When the value of \(x\) increases by #, by how much does the value of \(f(x)\) increase?",
    r"When the value of \(x\) increases by #, by how much does the value of \(f(x)\) decrease?",
)


def solve_rule(q: Printed):
    c.whole_question(q, RULE_LINES)
    asked = c.question(q)
    spans = formulas(q.stem)
    if asked == "Which equation defines this function?":
        return _judge_story(q)
    if q.stem[-1]["text"] == r"Which equation defines \(f\)?":
        return _judge_table(q)
    # The other forms are read whole: what is given, then what is asked.
    text = " ".join(block["text"] for block in q.stem)
    if re.fullmatch(
        r"The function .+ is defined by .+ What is the value of \\\(f\(-?\d+\)\\\)\?", text
    ):
        rule, wanted = spans[1], spans[2]
        return _function(rule)(_asked_input(wanted))
    if "For what value of" in text and "is defined by" in text:
        rule = _function(spans[1])
        target = Fraction(re.fullmatch(r"f\(x\) = (-?\d+)", spans[-1])[1])
        return c.only([c.root(lambda x: rule(x) - target)])
    if text.startswith(r"For the linear function \(f\), ") and "for all values" not in text:
        rule = _line_through(_value_at(spans[1]), _value_at(spans[2]))
        return rule(_asked_input(spans[3]))
    if "by how much" in text:
        rule = _function(spans[1])
        step = int(re.search(r"increases by (\d+),", text)[1])
        change = rule(3 + step) - rule(3)
        if (change > 0) != text.endswith(r"\(f(x)\) increase?"):
            raise ValueError("the direction asked does not fit the change")
        return abs(change)
    if found := re.search(r"and \\\(f\(x ([+-]) (\d+)\) = ([^\\]+)\\\) for all values", text):
        shift = int(found[2]) * (1 if found[1] == "+" else -1)
        body = mathread.read_expr(found[3])
        wanted = _asked_input(spans[-1])
        return c.value(body, x=wanted - shift)
    if found := re.search(r"\\\(f\(x \+ (\d+)\) - f\(x\) = (-?\d+)\\\) for all values", text):
        slope = Fraction(int(found[2]), int(found[1]))
        at, start = _value_at(spans[1])
        return start + slope * (_asked_input(spans[-1]) - at)
    raise ValueError(f"unknown question: {asked}")


def _judge_meaning(q: Printed) -> list[str]:
    (tex,) = formulas(q.stem[:1])[:1]
    name, var = re.fullmatch(r"([A-Z])\(([a-z])\) = .+", tex).groups()
    rule = _function(tex, var)
    asked = q.stem[-1]["text"]
    if found := re.fullmatch(
        r"What is the best interpretation of the number (\d+) in this function\?", asked
    ):
        n = int(found[1])
    elif found := re.fullmatch(
        rf"In this context, what does \\\({name}\((\d+)\) = (\d+)\\\) mean\?", asked
    ):
        at, value = int(found[1]), int(found[2])
        if rule(at) != value:
            raise ValueError("the equation asked about is not true")
        n = at if value == 0 else value
    else:
        raise ValueError(f"unknown question: {asked}")
    readings = (
        (
            r".+(gets through|shorter each|are taken away|closer to).+",
            lambda: rule(0) - rule(1) == n,
        ),
        (
            r".+(when the reader starts|moment that|first filled|whole trip is).+",
            lambda: rule(0) == n,
        ),
        (r".+\b1 (hour|day)\b.*", lambda: rule(1) == n),
        (r".+(finishes the book|burns out|is empty|finishes its trip).+", lambda: rule(n) == 0),
    )
    right = []
    for ident, content in q.options:
        words = content[0]["text"]
        (test,) = [test for pattern, test in readings if re.fullmatch(pattern, words)]
        if test():
            right.append(ident)
    return right


def _points(q: Printed, rule: Callable, axis: str) -> list[str]:
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        x, y = map(int, re.fullmatch(r"\((-?\d+), (-?\d+)\)", tex).groups())
        if (x if axis == "y" else y) == 0 and rule(x) == y:
            right.append(ident)
    return right


def _count(q: Printed) -> Fraction:
    """The story played forward one unit of time at a step."""
    opening, asked = q.stem[0]["text"], q.stem[-1]["text"]
    start, rate = map(int, re.findall(r"\d+", opening)[:2])
    way = {"ships": -1, "takes out": -1, "gains": 1, "prints": 1}
    (step,) = [sign * rate for words, sign in way.items() if words in opening]
    if then := re.fullmatch(r"What is the value of \\\(N\\\) when \\\(t = (\d+)\\\)\?", asked):
        unit = re.search(r" Let \\\(N\\\) be [a-z ]+ \\\(t\\\) (hours|minutes) later\.$", opening)[
            1
        ]
        times = then[1]
        amount = start
        for _ in range(int(times)):
            amount += step
        answer = Fraction(amount)
    elif asked == HOW_LONG:
        (unit,) = [name for name in ("hours", "minutes") if f"each {name[:-1]}" in opening]
        (value,) = map(int, re.findall(r"\d+", q.stem[1]["text"]))
        (time,) = [t for t in range(500) if start + step * t == value]
        answer = Fraction(time)
    else:
        raise ValueError(f"unknown question: {asked}")
    if f"each {unit[:-1]}" not in opening:
        raise ValueError("the unit asked is not the unit of the rate")
    return answer


def _solve_shifted(q: Printed) -> Fraction:
    opening = q.stem[0]["text"]
    rule = _function(formulas(q.stem[:1])[1])
    way, k = re.search(r"shifted (left|right) (\d+) units\.", opening).groups()
    across = {"left": -1, "right": 1}[way]

    def moved(x):
        return rule(x - across * int(k))

    asked = q.stem[-1]["text"]
    if "y-coordinate of the y-intercept" in asked:
        return moved(Fraction(0))
    raise ValueError(f"unknown question: {asked}")


def _judge_step(q: Printed) -> list[str]:
    given = re.fullmatch(
        r"The function \\\(f\\\) is linear\. For all values of \\\(x\\\), "
        r"\\\(f\(x \+ (\d+)\) = f\(x\) ([+-]) (\d+)\\\)\. Also, \\\(f\((-?\d+)\) = (-?\d+)\\\)\.",
        q.stem[0]["text"],
    )
    k, sign, size, at, value = given.groups()
    k, step, at, value = int(k), int(sign + size), int(at), int(value)
    if q.stem[-1]["text"] != r"Which equation defines \(f\)?":
        raise ValueError("another question is asked")
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        rule = _function(tex)
        if rule(at) == value and all(rule(x + k) - rule(x) == step for x in (0, 3, -8)):
            right.append(ident)
    return right


READING_LINES = (
    r"For what value of \(x\) is \(f(x) = g(x)\)?",
    r"What is the value of \(N\) when \(t = #\)?",
    HOW_LONG,
    r"In the xy-plane, the graph of \(y = f(x)\) crosses the x-axis at \((a, #)\). What is "
    r"the value of \(a\)?",
    r"In the xy-plane, what is the x-intercept of the graph of \(y = f(x)\)?",
    r"In the xy-plane, what is the y-intercept of the graph of \(y = f(x)\)?",
    r"In this context, what does \(C(#) = #\) mean?",
    r"In this context, what does \(D(#) = #\) mean?",
    r"In this context, what does \(L(#) = #\) mean?",
    r"In this context, what does \(P(#) = #\) mean?",
    r"What is the best interpretation of the number # in this function?",
    r"What is the y-coordinate of the y-intercept of the graph of \(y = g(x)\)?",
    r"Which equation defines \(f\)?",
)


def solve_reading(q: Printed):
    c.whole_question(q, READING_LINES)
    text = q.stem[-1]["text"]
    spans = formulas(q.stem)
    if text.startswith(("What is the best interpretation", "In this context")):
        return _judge_meaning(q)
    if found := re.fullmatch(
        r"In the xy-plane, what is the ([xy])-intercept of the graph of \\\(y = f\(x\)\\\)\?",
        text,
    ):
        return _points(q, _function(spans[1]), found[1])
    if "crosses the x-axis at" in text:
        return c.only([c.root(_function(spans[1]))])
    if text == HOW_LONG or text.startswith(r"What is the value of \(N\)"):
        return _count(q)
    if "intercept of the graph" in text:
        return _solve_shifted(q)
    if text.endswith(r"For what value of \(x\) is \(f(x) = g(x)\)?"):
        first = _function(spans[1])
        values = [s for s in spans if re.fullmatch(r"g\(-?\d+\) = -?\d+", s)]
        second = _line_through(*map(_value_at, values))
        return c.only([c.root(lambda x: first(x) - second(x))])
    if text == r"Which equation defines \(f\)?":
        return _judge_step(q)
    raise ValueError(f"unknown question: {text}")


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_rule,
        solve_rule,
        est_seconds={"easy": 45, "medium": 75, "hard": 105},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_reading,
        solve_reading,
        est_seconds={"easy": 45, "medium": 75, "hard": 105},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------------


def _graph(q) -> str:
    """The rule that passes through every point the figure's description names."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    points = re.findall(r"\((-?\d+), (-?\d+)\)", figure["long_description"])
    asked = r"Which equation defines the linear function \(f\)?"
    if len(points) < 2 or q.stem[-1]["text"] != asked:
        raise ValueError("the figure or the question is not what the check reads")

    def fits(content) -> bool:
        (tex,) = formulas(content)
        rule = _function(tex)
        return all(rule(int(x)) == int(y) for x, y in points)

    (found,) = [ident for ident, content in q.options.items() if fits(content)]
    return found


def _stack(q) -> Fraction:
    """One cup added at a time, from the two heights the text gives."""
    pairs = re.findall(r"stack of (\d+) cups is (\d+)", q.stem[0]["text"])
    (a, low), (b, high) = [(int(cups), int(height)) for cups, height in pairs]
    (asked,) = map(int, re.findall(r"stack of (\d+) cups\?", q.stem[-1]["text"]))
    rate = Fraction(high - low, b - a)
    height = Fraction(low)
    for _ in range(asked - a):
        height += rate
    return height


def _swapped(q) -> str:
    """f(p + q) for several pairs, with the line drawn through (p, q) and (q, p)."""
    if q.stem[-1]["text"] != r"What is the value of \(f(p + q)\)?":
        raise ValueError("another value is asked")
    pairs = ((2, 7), (3, 11), (9, 4))

    def fits(content) -> bool:
        (tex,) = formulas(content)
        option = mathread.read_expr(tex)
        return all(
            c.value(option, p=p, q=r) == _line_through((p, r), (r, p))(p + r) for p, r in pairs
        )

    (found,) = [ident for ident, content in q.options.items() if fits(content)]
    return found


def _sum_of_values(q) -> Fraction:
    rule = _function(formulas(q.stem[:1])[1])
    asked = re.fullmatch(
        r"What is the value of \\\(f\((\d+)\) \+ f\((\d+)\)\\\)\?", q.stem[-1]["text"]
    )
    return rule(int(asked[1])) + rule(int(asked[2]))


def _shifted_figure(q) -> Fraction:
    """The drawn line is y = f(x + h): its value where x + h is the asked number."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    described = figure["long_description"].replace("\u2212", "-")
    first, second = [
        (Fraction(x), Fraction(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", described)
    ]
    shift = int(re.search(r"labeled y = f\(x \+ (\d+)\),", described)[1])
    asked = re.fullmatch(
        r"The function \\\(f\\\) is linear\. What is the value of \\\(f\((-?\d+)\)\\\)\?",
        q.stem[-1]["text"],
    )[1]
    return _line_through(first, second)(Fraction(asked) - shift)


def _drawn_start(q) -> Fraction:
    """s07: the drawn line, followed back to no time at all."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    first, second = [
        (int(x), int(y)) for x, y in re.findall(r"\((\d+), (\d+)\)", figure["long_description"])
    ]
    asked = "How many liters of water were in the tank when it started to drain?"
    if q.stem[-1]["text"] != asked or "liters of water y" not in figure["caption"]:
        raise ValueError("the figure or the question is not what the check reads")
    return _line_through(first, second)(0)


def _table_rule(q) -> str:
    """s08: the one equation true in every row."""
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    if q.stem[-1]["text"] != r"Which equation defines \(f\)?":
        raise ValueError("another question is asked")
    points = [tuple(int(cell.strip("\\()")) for cell in row) for row in rows]

    def fits(content) -> bool:
        (tex,) = formulas(content)
        rule = _function(tex)
        return all(rule(x) == y for x, y in points)

    (found,) = [ident for ident, content in q.options.items() if fits(content)]
    return found


def _drawn_line(q) -> Callable:
    """The line through the first two points the description names, checked against the rest."""
    points = c.drawn_points(q)
    rule = _line_through(points[0], points[1])
    if any(rule(x) != y for x, y in points):
        raise ValueError("the described points are not on one line")
    return rule


def _series(q) -> dict[str, list[tuple[Fraction, Fraction]]]:
    """A line graph's series: the value at each category."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    found = {}
    for name, listed in re.findall(
        r"([A-Z][A-Za-z ]+) by [a-z]+ \([a-z]+\): ([^.]+)\.", figure["long_description"]
    ):
        found[name] = [(Fraction(x), Fraction(y)) for x, y in re.findall(r"(\d+): (\d+)", listed)]
    return found


def _steady(points: list) -> Fraction:
    """The change in the value for each step of 1, which must be the same along the whole series."""
    rates = {Fraction(v - u, b - a) for (a, u), (b, v) in zip(points, points[1:])}
    (rate,) = rates
    return rate


def _judged(q, fits: Callable[[str], bool]) -> str:
    (found,) = [ident for ident, content in q.options.items() if fits(formulas(content)[0])]
    return found


def _fare(q) -> str:
    c.page(q, r"Which statement about the fare is supported by the graph\?")
    ((_, points),) = _series(q).items()
    start, rate = points[0][1], _steady(points)

    def true(words: str) -> bool:
        if found := re.fullmatch(r"Each additional mile adds \$(\d+) to the fare\.", words):
            return rate == int(found[1])
        if found := re.fullmatch(r"Before the taxi moves, the fare is \$(\d+)\.", words):
            return start == int(found[1])
        raise ValueError(f"unknown statement: {words}")

    (right,) = [ident for ident, content in q.options.items() if true(plain_text(content))]
    return right


def _phone(q) -> str:
    said, _ = c.page(
        q,
        r"A phone is fully charged\. While it plays a video, the percent of its charge that is "
        r"left after \\\(t\\\) hours is modeled by \\\(B\(t\) = .+\\\)\. The phone shuts itself "
        r"off when the charge falls to (\d+) percent\.",
        r"Which inequality gives all values of \\\(t\\\) for which the model describes the phone "
        r"as it plays the video\?",
    )
    floor = int(said[1])
    (left,) = [tex for tex in formulas(q.stem[:1]) if tex.startswith("B(t) =")]
    charge = _function(left, "t")
    times = [Fraction(n, 64) for n in range(-640, 7041)]
    plays = [t >= 0 and charge(t) >= floor for t in times]
    return _judged(q, lambda tex: [c.holds(tex, t=t) for t in times] == plays)


def _quilt(q) -> Fraction:
    first, second = c.page(
        q,
        r"A quilter has (\d+) squares still to sew and sews (\d+) squares each day\.",
        r"Suppose the quilter had (\d+) squares still to sew instead and sewed the same number "
        r"each day\. How many more days would it take to finish\?",
    )

    def days(squares: int, daily: int) -> int:
        count = 0
        while squares > 0:
            squares, count = squares - daily, count + 1
        if squares:
            raise ValueError("a part of a day is left over")
        return count

    daily = int(first[2])
    return Fraction(days(int(second[1]), daily) - days(int(first[1]), daily))


def _glacier(q) -> str:
    said, _ = c.page(
        q,
        r"A glacier is shrinking: its lower edge moves back, away from a marker post, by (\d+) "
        r"meters every (\d+) days\. Today the edge is (\d+) meters from the post\.",
        r"Which function gives the distance \\\(s\(d\)\\\), in meters, from the post to the edge "
        r"\\\(d\\\) days from now\?",
    )
    back, days, start = map(int, said.groups())

    def fits(tex: str) -> bool:
        rule = _function(tex, "d")
        return all(rule(n * days) == start + n * back for n in range(4))

    return _judged(q, fits)


def _bamboo(q) -> str:
    said, _ = c.page(
        q,
        r"A bamboo shoot was (\d+) centimeters tall when it was first measured, and it grows "
        r"(\d+) centimeters every (\d+) weeks at a constant rate\.",
        r"Which table could give its height \\\(h\(w\)\\\), in centimeters, \\\(w\\\) weeks after "
        r"it was first measured\?",
    )
    start, grown, weeks = map(int, said.groups())

    def true(content) -> bool:
        ((_, *head), rows) = content[0]["columns"], content[0]["rows"]
        if head != [r"\(h(w)\)"]:
            raise ValueError("another table")
        pairs = [[int(cell[2:-2]) for cell in row] for row in rows]
        return all(height == start + Fraction(grown * w, weeks) for w, height in pairs)

    (right,) = [ident for ident, content in q.options.items() if true(content)]
    return right


def _twice_applied(q) -> Fraction:
    (asked,) = c.page(q, r"What is the value of \\\(f\(f\((-?\d+)\)\)\\\)\?")
    line = _drawn_line(q)
    return line(line(Fraction(asked[1])))


def _session(q) -> str:
    said, _ = c.page(
        q,
        r"A recording studio charges \$(\d+) for a session, which covers the first hour, and "
        r"\$(\d+) for each half hour after the first hour\.",
        r"Which function gives the charge \\\(C\(h\)\\\), in dollars, for a session of \\\(h\\\) "
        r"hours, where \\\(h\\\) is a positive whole number\?",
    )
    first, later = map(int, said.groups())

    def bill(hours: int) -> int:
        total = first
        for _ in range(2 * (hours - 1)):
            total += later
        return total

    def fits(tex: str) -> bool:
        rule = _function(tex, "h")
        return all(rule(h) == bill(h) for h in range(1, 7))

    return _judged(q, fits)


def _mural(q) -> str:
    said, _ = c.page(
        q,
        r"An artist has covered (\d+) square feet of a mural and covers (\d+) more square feet "
        r"each day\. The function \\\(f\(t\) = .+\\\) gives the number of square feet covered "
        r"after \\\(t\\\) more days\.",
        r"Which function \\\(g\\\) gives the number of square feet covered after \\\(w\\\) more "
        r"weeks\?",
    )
    start, daily = map(int, said.groups())

    (given,) = [tex for tex in formulas(q.stem[:1]) if tex.startswith("f(t) =")]
    if any(_function(given, "t")(t) != start + daily * t for t in (0, 1, 7)):
        raise ValueError("the function and the words disagree")

    def covered(weeks: int) -> int:
        total = start
        for _ in range(weeks):
            for _ in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"):
                total += daily
        return total

    def fits(tex: str) -> bool:
        rule = _function(tex, "w")
        return all(rule(w) == covered(w) for w in range(4))

    return _judged(q, fits)


def _wrong_entry(q) -> Fraction:
    """Leave out one row at a time: only without the wrong one do the rest lie on a line."""
    c.page(
        q,
        r"The function \\\(f\\\) is linear\. Exactly one value of \\\(f\(x\)\\\) in the table was "
        r"copied wrongly\.",
        r"What value should stand in the place of the wrong one\?",
    )
    points = [(Fraction(x), Fraction(y)) for x, y in c.cells(q)]
    mended = []
    for at, _ in points:
        rest = [point for point in points if point[0] != at]
        rule = _line_through(rest[0], rest[1])
        if all(rule(x) == y for x, y in rest):
            mended.append(rule(at))
    (value,) = mended
    return value


def _snow(q) -> Fraction:
    c.page(
        q,
        r"The graph shows the snow depth at two weather stations during a warm spell\. At each "
        r"station the depth fell at a constant rate\.",
        r"How many more centimeters of depth did the Ridge station lose each day than the Valley "
        r"station\?",
    )
    depths = _series(q)
    return _steady(depths["Valley station"]) - _steady(depths["Ridge station"])


def _borrowed(q) -> Fraction:
    _, asked = c.page(
        q,
        r"The graph shows the linear function \\\(f\\\), and the table gives values of the linear "
        r"function \\\(g\\\)\. The linear function \\\(h\\\) has the same rate of change as "
        r"\\\(g\\\), and its graph has the same y-intercept as the graph of \\\(f\\\)\.",
        r"What is the value of \\\(h\((-?\d+)\)\\\)\?",
    )
    rate = _steady([(Fraction(x), Fraction(y)) for x, y in c.cells(q)])
    return _drawn_line(q)(Fraction(0)) + rate * int(asked[1])


def _steeper(q) -> Fraction:
    c.page(
        q,
        r"The function \\\(f\\\) is linear\. The graph of \\\(y = g\(x\)\\\) is a line with the "
        r"same y-intercept as the graph of \\\(y = f\(x\)\\\) and twice its slope\.",
        r"At what value of \\\(x\\\) does the graph of \\\(y = g\(x\)\\\) cross the x-axis\?",
    )
    f = _drawn_line(q)
    return c.only([c.root(lambda x: f(0) + 2 * (f(x) - f(0)))])


def _cistern(q) -> str:
    (said,) = c.page(
        q,
        r"The graph reaches the horizontal axis at the point \\\(\((\d+), 0\)\\\)\. What does "
        r"this point mean\?",
    )
    ((_, points),) = _series(q).items()
    level, rate = dict(points), -_steady(points)
    if level[Fraction(int(said[1]))] != 0:
        raise ValueError("the graph is not at 0 there")

    def true(words: str) -> bool:
        if found := re.fullmatch(
            r"The cistern is (full|empty) (\d+) minutes after the pump is turned on\.", words
        ):
            needed = level[Fraction(int(found[2]))]
            # an empty cistern needs all it holds, at least as much as was needed at the start
            return needed == 0 if found[1] == "full" else needed >= level[0]
        if found := re.fullmatch(
            r"The cistern needs (\d+) more gallons when the pump is turned on\.", words
        ):
            return level[0] == int(found[1])
        if found := re.fullmatch(r"The pump adds (\d+) gallons of water each minute\.", words):
            return rate == int(found[1])
        raise ValueError(f"unknown statement: {words}")

    (right,) = [ident for ident, content in q.options.items() if true(plain_text(content))]
    return right


def _first_wrong(q) -> str:
    """Each step against the two given values: the first that states something false."""
    given, slope_step, form_step, constant_step, last_step, _ = c.page(
        q,
        r"A student is asked for \\\(f\((\d+)\)\\\), where \\\(f\\\) is a linear function with "
        r"\\\(f\((\d+)\) = (-?\d+)\\\) and \\\(f\((\d+)\) = (-?\d+)\\\)\. The student writes these "
        r"steps\.",
        r"Step 1: The slope is \\\(\\frac\{(-?\d+) - (-?\d+)\}\{(\d+) - (\d+)\} = (-?\d+)\\\)\.",
        r"Step 2: So \\\(f\(x\) = (-?\d+)x \+ b\\\) for a constant \\\(b\\\)\.",
        r"Step 3: Since \\\(f\((\d+)\) = (-?\d+)\\\), \\\(b = (-?\d+) - (\d+) = (-?\d+)\\\)\.",
        r"Step 4: \\\(f\((\d+)\) = (-?\d+)\((\d+)\) \+ (-?\d+) = (-?\d+)\\\)\.",
        r"In which step does the first mistake appear\?",
    )
    wanted, p, u, r, v = map(int, given.groups())
    slope = Fraction(v - u, r - p)
    a, b, hi, lo, stated = map(int, slope_step.groups())
    steps = [
        (a, b, hi, lo) == (v, u, r, p) and stated == slope,
        int(form_step[1]) == slope,
    ]
    at, value, left, right, constant = map(int, constant_step.groups())
    steps.append(left - right == constant and slope * at + constant == value)
    x, m, inside, added, result = map(int, last_step.groups())
    steps.append(x == wanted and m == slope and inside == wanted and m * inside + added == result)
    number = steps.index(False) + 1
    (found,) = [i for i, content in q.options.items() if plain_text(content) == f"Step {number}"]
    return found


def _wall(q) -> Fraction:
    _, asked = c.page(
        q,
        r"A mason is building a wall that already had some height at day 0\. The mason goes on "
        r"building at the same rate as in the graph\.",
        r"At the end of which day of work is the wall first at least (\d+) centimeters high\?",
    )
    ((_, points),) = _series(q).items()
    day, height = points[0]
    rate = _steady(points)
    while height < int(asked[1]):
        day, height = day + 1, height + rate
    return day


def _must(q) -> str:
    """Each claim against many linear functions that fall between 2 and 5."""
    said, _ = c.page(
        q,
        r"The function \\\(f\\\) is linear, and \\\(f\((\d+)\) > f\((\d+)\)\\\)\.",
        r"Which of these must be true\?",
    )
    p, r = map(int, said.groups())
    lines = [(m, b) for m in range(-6, 7) for b in range(-40, 41, 2) if m * p + b > m * r + b]

    def holds(tex: str, m: int, b: int) -> bool:
        filled = re.sub(r"f\((\d+)\)", lambda found: f"({m * int(found[1]) + b})", tex)
        if "=" in filled:
            left, right = (mathread.read_expr(part.strip()) for part in filled.split("="))
            return c.value(left) == c.value(right)
        return c.holds(filled)

    return _judged(q, lambda tex: all(holds(tex, m, b) for m, b in lines))


def _through_own_slope(q) -> Fraction:
    said, asked = c.page(
        q,
        r"In the xy-plane, the graph of \\\(f\(x\) = kx \+ (\d+)\\\), where \\\(k\\\) is a "
        r"positive constant, passes through the point \\\(\(k, (\d+)\)\\\)\.",
        r"What is the value of \\\(f\((\d+)k\)\\\)\?",
    )
    constant, height = map(int, said.groups())
    (k,) = [k for k in range(1, 200) if k * k + constant == height]
    return Fraction(k * (int(asked[1]) * k) + constant)


def _cricket(q) -> Fraction:
    """The estimate before and after the extra chirps, from two different starting counts."""
    _, asked = c.page(
        q,
        r"The number of times \\\(n\\\) that a cricket chirps in a minute is used to estimate the "
        r"temperature\. The estimate is \\\(F\\\) degrees Fahrenheit, and \\\(C\\\) is the same "
        r"temperature in degrees Celsius\.",
        r"By how many degrees Celsius does the estimate rise when the cricket chirps (\d+) more "
        r"times in a minute\?",
    )
    first, second = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    per, base = map(int, re.fullmatch(r"F = \\frac\{n\}\{(\d+)\} \+ (\d+)", first).groups())
    top, under, off = map(
        int, re.fullmatch(r"C = \\frac\{(\d+)\}\{(\d+)\}\(F - (\d+)\)", second).groups()
    )

    def celsius(n: int) -> Fraction:
        return Fraction(top, under) * (Fraction(n, per) + base - off)

    (rise,) = {celsius(n + int(asked[1])) - celsius(n) for n in (0, 140)}
    return rise


def _summed(q) -> Fraction:
    """The slope and the value at 0 from the two printed facts, by elimination."""
    said, asked = c.page(
        q,
        r"The function \\\(f\\\) is linear, \\\(f\((\d+)\) \+ f\((\d+)\) \+ f\((\d+)\) = "
        r"(\d+)\\\) and \\\(f\((\d+)\) = (\d+)\\\)\.",
        r"What is the value of \\\(f\((\d+)\)\\\)\?",
    )
    *inputs, total, at, value = map(int, said.groups())
    # total = sum(inputs) m + 3 b  and  value = at m + b
    slope = Fraction(3 * value - total, 3 * at - sum(inputs))
    return value + slope * (int(asked[1]) - at)


def _overtakes(q) -> Fraction:
    _, asked = c.page(
        q,
        r"The graph shows the lengths of two scarves that are being knitted\. Each scarf keeps "
        r"growing at the same rate\.",
        r"At the end of which day is the gray scarf (\d+) centimeters longer than the blue scarf\?",
    )
    lengths = _series(q)
    blue, gray = lengths["Blue scarf"], lengths["Gray scarf"]
    rates = _steady(blue), _steady(gray)
    day, low, high = blue[0][0], blue[0][1], gray[0][1]
    while high - low != int(asked[1]):
        day, low, high = day + 1, low + rates[0], high + rates[1]
        if day > 500:
            raise ValueError("never that far apart")
    return day


def _intercept_sum(q) -> Fraction:
    said, asked = c.page(
        q,
        r"The graph of the linear function \\\(f\\\) has slope \\\((-\d+)\\\), crosses the x-axis "
        r"at \\\(\(a, 0\)\\\) and crosses the y-axis at \\\(\(0, b\)\\\)\. The sum \\\(a \+ b\\\) "
        r"is (\d+)\.",
        r"What is the value of \\\(f\((\d+)\)\\\)\?",
    )
    slope, total = int(said[1]), int(said[2])

    def over(a: Fraction) -> Fraction:
        b = total - a
        return b + slope * a  # f(a) = 0

    a = c.only([c.root(over)])
    return total - a + slope * int(asked[1])


def _above_until(q) -> Fraction:
    said, asked = c.page(
        q,
        r"For the linear function \\\(f\\\), the solutions of \\\(f\(x\) > 0\\\) are exactly the "
        r"values of \\\(x\\\) with \\\(x < (\d+)\\\)\. Also, \\\(f\((\d+)\) = (\d+)\\\)\.",
        r"What is the value of \\\(f\((\d+)\)\\\)\?",
    )
    zero, at, value = map(int, (said[1], said[2], said[3]))
    f = _line_through((zero, 0), (at, value))
    if not all((f(x) > 0) == (x < zero) for x in range(-20, 40)):
        raise ValueError("the sign does not change that way")
    return f(int(asked[1]))


def _table_constant(q) -> Fraction:
    """The third value for two unrelated values of the constant, which must agree."""
    c.page(
        q,
        r"The table gives values of the linear function \\\(f\\\), where \\\(k\\\) is a constant\.",
        r"What is the value of \\\(m\\\)\?",
    )
    (first, u), (second, v), (third, name) = c.cells(q)
    if name != "m":
        raise ValueError("another unknown")
    values = set()
    for k in (Fraction(5), Fraction(-13, 3)):
        p, r, s = (c.value(mathread.read_expr(tex), k=k) for tex in (first, second, third))
        values.add(_line_through((p, int(u)), (r, int(v)))(s))
    (value,) = values
    return value


def _ice(q) -> Fraction:
    said, asked = c.page(
        q,
        r"A block of ice in a cooler weighed (\d+) pounds (\d+) minutes after it was put in, and "
        r"(\d+) pounds (\d+) hours after it was put in\. The block loses weight at a constant "
        r"rate\.",
        r"How many hours after it was put in does the block weigh (\d+\.\d+) pounds\?",
    )
    early, minutes, late, hours = map(int, said.groups())
    weight = _line_through((Fraction(minutes), early), (Fraction(60 * hours), late))
    return c.only([c.root(lambda t: weight(t) - Fraction(asked[1]))]) / 60


CHECKS = {
    "s02": _graph,
    "s03": _stack,
    "s04": _swapped,
    "s05": _sum_of_values,
    "s06": _shifted_figure,
    "s07": _drawn_start,
    "s08": _table_rule,
    "s09": _fare,
    "s10": _phone,
    "s11": _quilt,
    "s12": _glacier,
    "s13": _bamboo,
    "s14": _twice_applied,
    "s15": _session,
    "s16": _mural,
    "s17": _wrong_entry,
    "s18": _snow,
    "s19": _borrowed,
    "s20": _steeper,
    "s21": _cistern,
    "s22": _first_wrong,
    "s23": _wall,
    "s24": _must,
    "s25": _through_own_slope,
    "s26": _cricket,
    "s27": _summed,
    "s28": _overtakes,
    "s29": _intercept_sum,
    "s30": _above_until,
    "s31": _table_constant,
    "s32": _ice,
}
