r"""Linear functions.

``t1`` works with a function's rule: a value, the input for a value, or the rule for a story
(easy); a value from two others, the rule for a table, or the change over a step (medium); a
shifted input, or a rule pinned by a value and a difference (hard). ``t2`` reads what a function
says: the meaning of a number and the y-intercept (easy), the x-intercept and a value in a story
(medium), a shifted graph and two functions that meet (hard).

``draw`` starts from the slope and the value asked for. The solvers read the print: a rule is
evaluated at chosen points, a story's numbers are counted through one step at a time, and each
wording of a meaning is tried against the function.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread, mathwrite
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
# whether the amount rises, the range of the start, the range of the rate)
STORIES = (
    (
        "A pool holds {s} gallons of water, and more is pumped in at {r} gallons per minute.",
        "the number of gallons of water in the pool",
        "V",
        "t",
        "minutes",
        True,
        (100, 900),
        (5, 40),
    ),
    (
        "A candle is {s} centimeters tall when it is lit, and it burns down {r} centimeters "
        "each hour.",
        "the height of the candle, in centimeters,",
        "L",
        "t",
        "hours",
        False,
        (18, 40),
        (2, 5),
    ),
    (
        "A jar has {s} coins in it, and {r} coins are added each week.",
        "the number of coins in the jar",
        "N",
        "w",
        "weeks",
        True,
        (5, 90),
        (3, 25),
    ),
    (
        "A phone battery is at {s} percent and loses {r} percent each hour.",
        "the battery level, in percent,",
        "B",
        "h",
        "hours",
        False,
        (55, 98),
        (3, 12),
    ),
    (
        "A hiker starts {s} meters above sea level and climbs {r} meters each minute.",
        "the height of the hiker above sea level, in meters,",
        "E",
        "m",
        "minutes",
        True,
        (120, 900),
        (4, 30),
    ),
)


def _which_function(rng: Random) -> Draft:
    opening, asked, name, var, units, rising, starts, rates = rng.choice(STORIES)
    s, r = rng.randint(*starts), rng.randint(*rates)
    if s == r:
        raise Reject("two different numbers")

    def rule(body: str) -> str:
        return f"{name}({var}) = {body}"

    if rising:
        key = rule(f"{r}{var} + {s}")
        why = "The rate multiplies the time, and the starting amount is added once."
        mistakes = [
            (
                rule(f"{s}{var} + {r}"),
                f"Here {s} is gained again and again. It is only the starting amount.",
                "rate-start",
            ),
            (
                rule(f"{r}{var} - {s}"),
                f"The starting amount is already there, so {s} is added.",
                "lost-sign",
            ),
            (
                rule(rf"\left({r} + {s}\right){var}"),
                f"This makes the starting {s} arrive again with every one of the {units}.",
                "rate-start",
            ),
            (
                rule(f"{r}{var}"),
                f"The starting {s} was left out: at time 0 this gives nothing.",
                "partial-step",
            ),
            (
                rule(rf"{r}\left({var} + {s}\right)"),
                f"This multiplies the starting amount by {r} as well.",
                "rate-start",
            ),
            (
                rule(f"{var} + {s}"),
                f"This adds 1 for each unit of time, not {r}.",
                "partial-step",
            ),
            (
                rule(f"{s}{var} - {r}"),
                f"{s} and {r} have changed places, and the {r} is taken off instead of added.",
                "rate-start",
            ),
            (
                rule(rf"{s}\left({var} + {r}\right)"),
                f"This gains {s} in each unit of time. {s} is what there is at the start.",
                "rate-start",
            ),
        ]
    else:
        key = rule(f"{s} - {r}{var}")
        why = "Start with the first amount and take off the rate for each unit of time."
        mistakes = [
            (
                rule(f"{r} - {s}{var}"),
                f"Here {r} is the start and {s} is lost each time. They are the other way round.",
                "rate-start",
            ),
            (
                rule(f"{s} + {r}{var}"),
                "The amount goes down, so the rate is taken away.",
                "lost-sign",
            ),
            (
                rule(rf"\left({s} - {r}\right){var}"),
                f"This gives nothing at the start, when there should be {s}.",
                "rate-start",
            ),
            (
                rule(f"{r}{var} - {s}"),
                "The two terms are the wrong way round: this starts below zero.",
                "lost-sign",
            ),
            (rule(f"{s} - {var}"), f"This takes 1 for each unit of time, not {r}.", "partial-step"),
            (
                rule(rf"{s} - {r}\left({var} + 1\right)"),
                "This has already taken one unit of time off at the start.",
                "partial-step",
            ),
            (
                rule(f"{r} + {s}{var}"),
                f"This starts at {r} and gains {s}. It should start at {s} and lose {r}.",
                "rate-start",
            ),
            (
                rule(f"{s}{var} - {r}"),
                f"{s} is the starting amount, so it does not multiply the time.",
                "rate-start",
            ),
        ]
    return Draft(
        stem=[
            paragraph(opening.format(s=s, r=r)),
            paragraph(rf"The function \({name}\) gives {asked} after \({var}\) {units}."),
            paragraph("Which equation defines this function?"),
        ],
        answer=distract.choices(key, mistakes, why=why, show=c.shown, rng=rng),
        explanation=[
            paragraph(
                f"At the start the amount is {s}, and it {'rises' if rising else 'falls'} by {r} "
                "for each unit of time:"
            ),
            math(key, display=True),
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


def _table_function(rng: Random) -> Draft:
    m, b = c.nonzero(rng, -8, 8), c.nonzero(rng, -12, 12)
    x0, step = rng.randint(1, 4), rng.randint(2, 4)
    inputs = [x0 + step * i for i in range(3)]
    first = m * x0 + b
    if abs(m) < 2 or step == m or not first or first == b:
        raise Reject("a slope and a start that show")
    wide = m * step
    start = f"{first} is f({x0}), not the value at 0."
    change = f"The change in f is {wide} for every {step} units of x, so divide."
    across = f"{step} is how far x moves between rows. Divide the change in f by it."
    turned = "The slope is upside down: it is the change in f over the change in x."

    def rule(slope, constant: int) -> str:
        return _rule("f", slope, constant)

    mistakes = [
        (rule(wide, b), change, "partial-step"),
        (rule(m, first), start, "rate-start"),
        (rule(wide, first), f"{change} Also, {start}", "partial-step"),
        (rule(step, b), across, "partial-step"),
        (rule(step, first), f"{across} Also, {start}", "partial-step"),
        (rule(-m, b), "The sign of the slope is turned round.", "lost-sign"),
        (rule(Fraction(1, m), b), turned, "input-output"),
        (rule(Fraction(1, m), first), f"{turned} Also, {start}", "input-output"),
    ]
    return Draft(
        stem=[
            paragraph(r"The table gives values of the linear function \(f\)."),
            table([r"\(x\)", r"\(f(x)\)"], [[rf"\({x}\)", rf"\({m * x + b}\)"] for x in inputs]),
            paragraph(r"Which equation defines \(f\)?"),
        ],
        answer=distract.choices(
            rule(m, b),
            mistakes,
            why="Every row of the table fits this rule.",
            show=c.shown,
            rng=rng,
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
            paragraph(
                rf"{_defined(_rule('f', m, b))} When the value of \(x\) increases by {d}, by how "
                rf"much does the value of \(f(x)\) {word}?"
            )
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

# (the sentence, then the wordings: the rate, the start, the time to reach zero, one unit in)
MEANINGS = (
    (
        r"The function \(V(t) = {s} - {r}t\) gives the number of liters of water left in a tank "
        r"\(t\) minutes after a drain is opened.",
        "Each minute, the amount of water in the tank drops by {n} liters.",
        "The tank starts with {n} liters of water in it.",
        "The tank is empty {n} minutes after the drain is opened.",
        "It holds {n} liters after 1 minute.",
    ),
    (
        r"The function \(L(t) = {s} - {r}t\) gives the height, in millimeters, of a candle \(t\) "
        r"hours after it is lit.",
        "The candle gets {n} millimeters shorter each hour that it burns.",
        "The candle is {n} millimeters tall at the moment that it is lit.",
        "The candle burns out in {n} hours.",
        "The candle is {n} millimeters tall 1 hour after it is lit.",
    ),
    (
        r"The function \(C(d) = {s} - {r}d\) gives the number of cans of food left on a shelf "
        r"\(d\) days after it is filled.",
        "Each day, {n} cans are taken away.",
        "The shelf has {n} cans on it when it is first filled.",
        "The shelf is empty {n} days after it is filled.",
        "The shelf has {n} cans on it 1 day after it is filled.",
    ),
    (
        r"The function \(D(h) = {s} - {r}h\) gives the distance, in miles, that a bus still has "
        r"to travel \(h\) hours after it leaves.",
        "Each hour, the bus gets {n} miles closer to the end of its trip.",
        "The whole trip is {n} miles long.",
        "The bus finishes its trip {n} hours after it leaves.",
        "The bus has {n} miles still to go 1 hour after it leaves.",
    ),
)


def _meaning(rng: Random) -> Draft:
    index = rng.randrange(len(MEANINGS))
    sentence, *wordings = MEANINGS[index]
    r, whole = rng.randint(3, 25), rng.randint(6, 30)
    s = r * whole
    rate = rng.random() < 0.5
    n = r if rate else s
    if whole == r:
        raise Reject("the amount is gone after as many units as it loses in one")
    feedback = (
        "The number beside the variable is the change in one unit of time.",
        "The constant is the value when the time is 0.",
        "The amount reaches zero when the whole expression is 0, not at this number.",
        f"After 1 unit of time the value is {s} - {r} = {s - r}, not this number.",
    )
    key = 0 if rate else 1
    traps = ("rate-start", "rate-start", "input-output", "partial-step")
    return Draft(
        stem=[
            paragraph(sentence.format(s=s, r=r)),
            paragraph(f"What is the best interpretation of the number {n} in this function?"),
        ],
        answer=Choices(
            tuple(
                Option(
                    [paragraph(words.format(n=n))],
                    feedback[i],
                    i == key,
                    None if i == key else traps[i],
                )
                for i, words in enumerate(wordings)
            )
        ),
        explanation=[
            paragraph(
                f"{r} multiplies the time, so it is the amount lost in each unit of time."
                if rate
                else f"At time 0 the term with {r} is zero, so {s} is the amount at the start."
            )
        ],
        identity=f"meaning {index} {s} {r} {rate}",
    )


def _intercept_point(rng: Random) -> Draft:
    m, b = c.nonzero(rng, -12, 12), c.nonzero(rng, -12, 12)
    if abs(m) == 1 or abs(b) == 1 or abs(m) == abs(b):
        raise Reject("four different points")

    def option(x: int, y: int, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(_point(x, y)), feedback, correct, trap)

    return Draft(
        stem=[
            paragraph(_defined(_rule("f", m, b))),
            paragraph(r"In the xy-plane, what is the y-intercept of the graph of \(y = f(x)\)?"),
        ],
        answer=Choices(
            (
                option(0, b, "On the y-axis x is 0, and f(0) is the constant.", True),
                option(
                    b,
                    0,
                    "The coordinates are exchanged: on the y-axis x is 0.",
                    False,
                    "input-output",
                ),
                option(
                    0,
                    m,
                    f"{m} is the slope of the line, not its value at x = 0.",
                    False,
                    "rate-start",
                ),
                option(
                    m,
                    0,
                    "This puts the slope on the x-axis. The y-intercept has x = 0.",
                    False,
                    "rate-start",
                ),
            )
        ),
        explanation=[
            paragraph(rf"The graph meets the y-axis where \(x = 0\), and \(f(0) = {b}\).")
        ],
        identity=f"intercept {m} {b}",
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


# (the story, the question for the time, the question for the amount, which way, the time unit)
AMOUNTS = (
    (
        "A tank holds {s} liters of water and drains at a steady {r} liters per minute.",
        "After how many minutes are {v} liters left?",
        "How many liters are left after {n} minutes?",
        -1,
        "minutes",
    ),
    (
        "A printer has {s} sheets of paper loaded and uses {r} sheets per minute.",
        "After how many minutes are {v} sheets left?",
        "How many sheets are left after {n} minutes?",
        -1,
        "minutes",
    ),
    (
        "A diver is {s} feet below the surface and goes {r} feet deeper each minute.",
        "After how many minutes is the diver {v} feet below the surface?",
        "How many feet below the surface is the diver after {n} minutes?",
        1,
        "minutes",
    ),
    (
        "A club has raised ${s} and raises ${r} more each week.",
        "After how many weeks has the club raised ${v} in all?",
        "How many dollars has the club raised in all after {n} weeks?",
        1,
        "weeks",
    ),
)


def _story_value(rng: Random) -> Draft:
    story, when, amount, way, unit = rng.choice(AMOUNTS)
    r, n = rng.randint(4, 18), rng.randint(6, 25)
    s = rng.randint(8, 40) * 10
    v = s + way * r * n
    if v <= 0 or v > 990:
        raise Reject("an amount that is left")
    timed = rng.random() < 0.5
    if timed:
        line, key = when.format(v=v), Fraction(n)
        slips = [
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
            (abs(v - s), f"This is the change. Divide it by {r} to get the time.", "partial-step"),
        ]
        why = [
            paragraph(f"The amount changes by {r} each time, from {s} to {v}:"),
            math(rf"\frac{{{abs(v - s)}}}{{{r}}} = {n}", display=True),
        ]
    else:
        line, key = amount.format(n=n), Fraction(v)
        slips = [
            (r * n, f"This is the change alone. Start from {s}.", "rate-start"),
            (s - way * r * n, "The change went the wrong way.", "lost-sign"),
            (s + way * r, "This is the amount after just one unit of time.", "partial-step"),
        ]
        why = [
            paragraph(
                f"Start with {s} and {'add' if way > 0 else 'take off'} {r} for each of the {n} "
                f"{unit}:"
            ),
            math(f"{s} {'+' if way > 0 else '-'} {r} \\cdot {n} = {v}", display=True),
        ]
    return Draft(
        stem=[paragraph(story.format(s=s, r=r)), paragraph(line)],
        answer=c.typed(key, slips),
        explanation=why,
    )


# -- t2, hard ----------------------------------------------------------------------


def _shifted_graph(rng: Random) -> Draft:
    m, b = c.nonzero(rng, -7, 7), c.nonzero(rng, -20, 20)
    k = rng.randint(2, 9)
    way = rng.choice(("up", "down", "left", "right"))
    if abs(m) == 1 or abs(b) == k:
        raise Reject("a shift that shows")
    opening = (
        rf"{_defined(_rule('f', m, b))} The graph of \(y = g(x)\) in the xy-plane is the graph of "
        rf"\(y = f(x)\) shifted {way} {k} units."
    )
    if way in ("up", "down"):
        move = k if way == "up" else -k
        key = Fraction(-(b + move), m)
        if not b + move or key.denominator > 5:
            raise Reject("a crossing that can be typed")
        line = r"What is the x-coordinate of the x-intercept of the graph of \(y = g(x)\)?"
        slips = [
            (
                Fraction(-b, m) + move,
                f"The graph moved {way}, which does not slide the x-intercept by {k}.",
                "partial-step",
            ),
            (Fraction(-(b - move), m), f"The shift {way} was taken the other way.", "lost-sign"),
            (b + move, "This is where the new graph meets the y-axis.", "input-output"),
        ]
        why = [
            paragraph(f"Shifting {way} changes the constant:"),
            math(_rule("g", m, b + move), display=True),
            math(f"{mathwrite.linear(m, b + move)} = 0", display=True),
            math(f"x = {mathwrite.number(key)}", display=True),
        ]
    else:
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
        why = [
            paragraph(rf"Shifting {way} means \(g(x) = f({inner})\), so \(g(0) = f({-move})\):"),
            math(f"{m} \\cdot {c.paren(-move)} {_signed(b)} = {mathwrite.number(key)}", True),
        ]
    return Draft(
        stem=[paragraph(opening), paragraph(line)],
        answer=c.typed(key, slips),
        explanation=why,
    )


def _two_functions(rng: Random) -> Draft:
    a, n = c.nonzero(rng, 2, 9), c.nonzero(rng, -6, 7)
    b, x = c.nonzero(rng, -12, 20), rng.randint(2, 12)
    q = rng.randint(2, 6)
    p = b + (a - n) * x
    r = p + n * q
    if a == n or abs(n) == 1 or a + n == 0 or not p or not r or q == x or abs(p) > 90:
        raise Reject("two lines that meet once")
    return Draft(
        stem=[
            paragraph(
                rf"{_defined(_rule('f', a, b))} The function \(g\) is linear, with \(g(0) = {p}\) "
                rf"and \(g({q}) = {r}\)."
            ),
            paragraph(r"For what value of \(x\) is \(f(x) = g(x)\)?"),
        ],
        answer=c.typed(
            x,
            [
                (
                    Fraction(p - b, a),
                    "Only one rate was used. Both functions change with x.",
                    "rate-start",
                ),
                (
                    Fraction(p - b, a + n),
                    "The x term of g changed sides without changing its sign.",
                    "lost-sign",
                ),
                (a * x + b, "This is the value both functions share, not x.", "input-output"),
            ],
        ),
        explanation=[
            paragraph(r"The values of \(g\) give its rule:"),
            math(rf"\frac{{{r} - {c.paren(p)}}}{{{q}}} = {n}", display=True),
            math(_rule("g", n, p), display=True),
            paragraph("Set the two rules equal:"),
            math(f"{mathwrite.linear(a, b)} = {mathwrite.linear(n, p)}", display=True),
            math(f"x = {x}", display=True),
        ],
    )


READING = {
    "easy": (_meaning, _intercept_point),
    "medium": (_zero, _story_value),
    "hard": (_shifted_graph, _two_functions),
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
    way = {"pumped in": 1, "added": 1, "climbs": 1, "burns down": -1, "loses": -1}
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


def solve_rule(q: Printed):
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
    var = re.fullmatch(r"[A-Z]\(([a-z])\) = .+", tex)[1]
    rule = _function(tex, var)
    n = int(
        re.fullmatch(
            r"What is the best interpretation of the number (\d+) in this function\?",
            q.stem[-1]["text"],
        )[1]
    )
    readings = (
        (r".+(drops by|shorter each|are taken away|closer to).+", lambda: rule(0) - rule(1) == n),
        (r".+(starts with|moment that|first filled|whole trip is).+", lambda: rule(0) == n),
        (r".+\b1 (minute|hour|day)\b.*", lambda: rule(1) == n),
        (r".+(is empty|burns out|finishes its trip).+", lambda: rule(n) == 0),
    )
    right = []
    for ident, content in q.options:
        words = content[0]["text"]
        (test,) = [test for pattern, test in readings if re.fullmatch(pattern, words)]
        if test():
            right.append(ident)
    return right


def _points(q: Printed, rule: Callable) -> list[str]:
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        x, y = map(int, re.fullmatch(r"\((-?\d+), (-?\d+)\)", tex).groups())
        if x == 0 and y == rule(0):
            right.append(ident)
    return right


def _count(q: Printed) -> Fraction:
    """The story played forward one unit of time at a step."""
    opening, asked = q.stem[0]["text"], q.stem[-1]["text"]
    start, rate = map(int, re.findall(r"\d+", opening))
    way = {"drains at": -1, "uses": -1, "deeper": 1, "more each": 1}
    (step,) = [sign * rate for words, sign in way.items() if words in opening]
    (number,) = map(int, re.findall(r"\d+", asked))
    if asked.startswith("After how many"):
        (time,) = [t for t in range(500) if start + step * t == number]
        return Fraction(time)
    if not asked.startswith("How many"):
        raise ValueError(f"unknown question: {asked}")
    amount = start
    for _ in range(number):
        amount += step
    return Fraction(amount)


def _solve_shifted(q: Printed) -> Fraction:
    opening = q.stem[0]["text"]
    rule = _function(formulas(q.stem[:1])[1])
    way, k = re.search(r"shifted (up|down|left|right) (\d+) units\.", opening).groups()
    across, up = {"up": (0, 1), "down": (0, -1), "left": (-1, 0), "right": (1, 0)}[way]

    def moved(x):
        return rule(x - across * int(k)) + up * int(k)

    asked = q.stem[-1]["text"]
    if "x-coordinate of the x-intercept" in asked:
        return c.only([c.root(moved)])
    if "y-coordinate of the y-intercept" in asked:
        return moved(Fraction(0))
    raise ValueError(f"unknown question: {asked}")


def solve_reading(q: Printed):
    text = q.stem[-1]["text"]
    spans = formulas(q.stem)
    if text.startswith("What is the best interpretation"):
        return _judge_meaning(q)
    if "what is the y-intercept of the graph" in text:
        return _points(q, _function(spans[1]))
    if "crosses the x-axis at" in text:
        return c.only([c.root(_function(spans[1]))])
    if text.startswith(("After how many", "How many")):
        return _count(q)
    if "intercept of the graph" in text:
        return _solve_shifted(q)
    if text.endswith(r"For what value of \(x\) is \(f(x) = g(x)\)?"):
        first = _function(spans[1])
        values = [s for s in spans if re.fullmatch(r"g\(\d+\) = -?\d+", s)]
        second = _line_through(*map(_value_at, values))
        return c.only([c.root(lambda x: first(x) - second(x))])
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


CHECKS = {"s02": _graph, "s03": _stack, "s04": _swapped, "s05": _sum_of_values}
