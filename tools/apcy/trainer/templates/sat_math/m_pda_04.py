r"""Two-variable data: linear and exponential models.

``t1`` asks what kind of model fits: a change described in words, and the rate of a linear table
(easy); the kind of model and the equation that fit a table (medium); growth whose period is not one
unit, and a slope read with scaled units (hard). ``t2`` uses a model: a predicted value and the
input that gives one (easy); the value after several percent changes, and the function that fits a
description (medium); an exponential quantity known at two times, and the percent change in one
unit of time (hard).

``draw`` builds the description from the model it chose. The solvers read the printed words, table
or equation and go the other way: they run the change one period at a time, test each option at
values worked out from the story, or halve an interval until the printed facts hold.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import exp as math_exp
from math import log as math_log
from random import Random

from apcy.trainer import distract, mathread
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
from apcy.trainer.templates.sat_math._measure import (
    SECONDS,
    drawn,
    exact,
    exact_options,
    says,
    typed,
    walk,
)
from apcy.trainer.templates.sat_math._measure import match as _match
from apcy.trainer.templates.sat_math._measure import number as _f
from apcy.trainer.templates.sat_math._measure import tex as _d
from apcy.trainer.templates.sat_math._measure import words as _n

SKILL = "sat-m-pda-04"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# (the sentence about the start, the unit of time, the lowest and highest start)
STARTS = (
    ("The number of members of a club is {a} at first.", "month", 120, 400),
    ("The number of crates in a warehouse is {a} at first.", "week", 200, 900),
    ("The number of stamps in a collection is {a} at first.", "year", 100, 800),
    ("The balance of an account is ${a} at first.", "year", 300, 900),
)
KINDS = (
    ("linear", "increasing"),
    ("linear", "decreasing"),
    ("exponential", "increasing"),
    ("exponential", "decreasing"),
)


def _kind_name(shape: str, way: str) -> str:
    article = "An" if way == "increasing" else "A"
    return f"{article} {way} {shape} function"


def _kind_options(shape: str, way: str, notes) -> tuple:
    wrong = [
        (_kind_name(s, w), notes(s, w), "kind-mixed" if s != shape else "direction")
        for s, w in KINDS
        if (s, w) != (shape, way)
    ]
    return _kind_name(shape, way), wrong


# -- t1, easy: the kind of model in words, and the rate in a table -------------------


def _words_kind(rng: Random) -> Draft:
    opening, period, low, high = rng.choice(STARTS)
    start = 10 * rng.randint(low // 10, high // 10)
    shape, way = rng.choice(KINDS)
    up = way == "increasing"
    verb = "goes up" if up else "goes down"
    if shape == "linear":
        # Small enough that a falling amount lasts for eight steps or more.
        step = rng.choice([n for n in (8, 12, 15, 25, 30, 45) if 8 * n <= start])
        sign = "$" if "$" in opening else ""
        change = f"It {verb} by {sign}{step} each {period}."
    elif rng.random() < 0.6:
        percent = rng.choice((3, 4, 6, 8, 12, 15, 20))
        change = f"It {verb} by {percent}% each {period}."
    else:
        factor = rng.choice((("1.2", "1.5", "2") if up else ("0.5", "0.75", "0.9")))
        change = f"Each {period} it is multiplied by {factor}."
    story = f"{opening.format(a=start)} {change}"
    question = "Which kind of function best models how it changes over time?"

    def note(s: str, w: str) -> str:
        parts = []
        if s != shape:
            parts.append(
                "The same amount is added or taken away each time, which is linear."
                if shape == "linear"
                else "Each step multiplies the amount by the same number, so the steps are not "
                "equal. That is exponential."
            )
        if w != way:
            parts.append(f"The amount {'grows' if up else 'shrinks'} over time.")
        return " ".join(parts)

    key, wrong = _kind_options(shape, way, note)
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            key,
            wrong,
            why="Equal amounts mean linear; equal factors or percents mean exponential.",
        ),
        explanation=[
            paragraph(
                f"The change each {period} is "
                + ("the same amount" if shape == "linear" else "the same factor")
                + f", and the amount {'rises' if up else 'falls'}."
            )
        ],
        identity=f"words {start} {change}",
    )


# (the sentence, the x name, the y name, the unit of x, the y words)
TRENDS = (
    (
        "The table shows the height of a plant on several days.",
        "Day",
        "Height (cm)",
        "day",
        "height, in centimeters,",
    ),
    (
        "The table shows the mass of a calf in several weeks.",
        "Week",
        "Mass (kg)",
        "week",
        "mass, in kilograms,",
    ),
    (
        "The table shows the depth of water in a pool at several times.",
        "Hour",
        "Depth (cm)",
        "hour",
        "depth, in centimeters,",
    ),
    (
        "The table shows the cost of a rental for several numbers of days.",
        "Days",
        "Cost ($)",
        "day",
        "cost, in dollars,",
    ),
)

# For each table, by its second column: the rates it could have, and the lowest and highest start.
RATES = {
    "Height (cm)": ((2, 3, 4, 5), (3, 30)),
    "Mass (kg)": ((4, 5, 6, 7), (30, 45)),
    "Depth (cm)": ((3, 4, 5, 6, 7, 8), (5, 40)),
    "Cost ($)": ((8, 9, 12, 15, 18), (10, 40)),
}


def _table_rate(rng: Random) -> Draft:
    text, x_name, y_name, unit, quantity = rng.choice(TRENDS)
    step = rng.choice((2, 3, 4, 5))
    rates, (low, high) = RATES[y_name]
    rate = rng.choice(rates)
    start = rng.randint(low, high)
    first = rng.choice((0, 0, 2, 4))
    rows = [(first + i * step, start + rate * (first + i * step)) for i in range(4)]
    if start == rate:
        raise Reject("start and rate differ")
    story = f"{text} The values fit a linear model."
    question = f"By how much does the {quantity} increase for each increase of 1 {unit}?"
    slips = [
        (
            rate * step,
            f"This is the change between two rows, which are {step} {unit}s apart.",
            "per-step",
        ),
        (
            Fraction(rows[1][1], rows[1][0]),
            "This divides one value by its row's x. The line does not start at 0, so compare two "
            "rows.",
            "start-and-rate",
        ),
        (
            start,
            "This is the value where x is 0. The question asks how fast it changes.",
            "start-and-rate",
        ),
    ]
    x0, y0 = rows[0]
    x1, y1 = rows[1]
    return Draft(
        stem=[
            paragraph(story),
            table([x_name, y_name], [[str(x), str(y)] for x, y in rows]),
            paragraph(question),
        ],
        answer=typed(rate, slips),
        explanation=[
            paragraph("Divide the change in the second column by the change in the first:"),
            math(rf"\frac{{{y1} - {y0}}}{{{x1} - {x0}}} = {rate}", display=True),
        ],
        identity=f"rate {rows}",
    )


# -- t1, medium: the kind of model, and the equation, that fit a table ----------------


def _four_rows(values) -> dict:
    return table(["\\(x\\)", "\\(y\\)"], [[str(x), _n(v)] for x, v in enumerate(values)])


# Factors near 1, so that two rows look much like a line's.
NEAR = {
    "increasing": (Fraction(11, 10), Fraction(6, 5)),
    "decreasing": (Fraction(9, 10), Fraction(4, 5)),
}


def _table_kind(rng: Random) -> Draft:
    # A line and a power from the same start with the same first step: the third row decides.
    shape, way = rng.choice(KINDS)
    factor = rng.choice(NEAR[way])
    start = rng.randint(1, 8) * factor.denominator**3
    step = int(start * (factor - 1))
    if shape == "linear":
        values = [start + step * x for x in range(4)]
    else:
        values = [int(start * factor**x) for x in range(4)]
    gaps = [_n(abs(b - a)) for a, b in zip(values, values[1:], strict=False)]
    listed = f"{gaps[0]}, {gaps[1]} and {gaps[2]}"
    story = "The table shows four values of a quantity \\(y\\) at equal steps of \\(x\\)."
    question = "Which kind of function fits these values?"

    def note(s: str, w: str) -> str:
        parts = []
        if s != shape:
            parts.append(
                f"The first two rows could fit either kind. Every difference is {gaps[0]}, so "
                "the same amount is added or taken away each time."
                if shape == "linear"
                else f"The first two rows could fit either kind. The differences are {listed}, "
                "so they are not equal."
            )
        if w != way:
            parts.append(f"The values {'rise' if way == 'increasing' else 'fall'}.")
        return " ".join(parts)

    key, wrong = _kind_options(shape, way, note)
    if shape == "linear":
        how = f"The differences are {listed}: they are equal"
    else:
        how = (
            f"The differences are {listed}, which are not equal, and each value is "
            f"{_d(factor)} times the one before"
        )
    return Draft(
        stem=[paragraph(story), _four_rows(values), paragraph(question)],
        answer=distract.choices(
            key,
            wrong,
            why="Check every difference, and then the ratios of neighboring values.",
        ),
        explanation=[paragraph(f"{how}. So the function is {key[0].lower()}{key[1:]}.")],
        identity=f"kind {values}",
    )


# (the factor of a rising table, the starts that keep all four rows whole)
RATIOS = (
    (Fraction(2), tuple(range(8, 73, 8))),
    (Fraction(3), tuple(range(27, 244, 27))),
    (Fraction(3, 2), tuple(range(216, 1081, 216))),
)


def _table_model(rng: Random) -> Draft:
    # A fixed 2 by 2: a sum or a power, going up or down. The same start, difference and factor
    # serve all four tables, so the options alone say nothing about which one was drawn.
    shape, way = rng.choice(KINDS)
    ratio, starts = rng.choice(RATIOS)
    start = rng.choice(starts)
    # The difference of a rising or a falling power's first two rows, whichever table is drawn:
    # so one of the other kind's options often fits two rows.
    size = int(start * rng.choice((ratio - 1, 1 - 1 / ratio)))
    up = way == "increasing"
    factor = ratio if up else 1 / ratio
    if shape == "linear":
        values = [start + (size if up else -size) * x for x in range(4)]
    else:
        values = [int(start * factor**x) for x in range(4)]

    def total(rises: bool) -> str:
        return rf"y = {start} {'+' if rises else '-'} {size}x"

    def power(rises: bool) -> str:
        return rf"y = {start}\left({_d(ratio if rises else 1 / ratio)}\right)^x"

    build, other = (total, power) if shape == "linear" else (power, total)
    key = build(up)
    unlike = (
        "The differences are equal, so the amount is added or taken away: it is not a power."
        if shape == "linear"
        else "The ratios are equal, so the model multiplies: it is not a sum."
    )
    turned = f"The values {'rise' if up else 'fall'} as x grows."
    wrong = [
        (other(up), unlike, "kind-mixed"),
        (build(not up), turned, "direction"),
        (other(not up), f"{unlike} It also goes the wrong way.", "kind-mixed"),
    ]
    change = (
        f"{'adds' if up else 'takes away'} {size}"
        if shape == "linear"
        else f"multiplies by {_d(factor)}"
    )
    return Draft(
        stem=[
            paragraph("The table shows four values of \\(x\\) and \\(y\\)."),
            _four_rows(values),
            paragraph("Which equation fits all four rows?"),
        ],
        answer=distract.choices(
            math(key),
            [(math(value), note, trap) for value, note, trap in wrong],
            why="It gives all four values: the start at x = 0 and the same "
            f"{'difference' if shape == 'linear' else 'factor'} each step.",
            show=lambda block: [block],
        ),
        explanation=[
            paragraph(f"At x = 0 the value is {start}. Then each step {change}:"),
            math(key, display=True),
        ],
        identity=f"model {values}",
    )


# -- t1, hard: a period of several units, and scaled units ---------------------------

# (the sentences, the unit of time, the question, the verbs for a rise and a fall by a percent,
# the smaller unit and how many of it make one unit)
PERIODS = (
    (
        "A lab culture of {a} cells {change} {when}.",
        "hours",
        "Which function gives the number of cells after \\(t\\) hours?",
        ("grows", "shrinks"),
        ("minutes", 60),
    ),
    (
        "A tank holds {a} milligrams of algae. The amount {change} {when}.",
        "days",
        "Which function gives the amount, in milligrams, after \\(t\\) days?",
        ("rises", "falls"),
        ("hours", 24),
    ),
    (
        "The number of followers of an account is {a}. It {change} {when}.",
        "years",
        "Which function gives the number of followers after \\(t\\) years?",
        ("grows", "drops"),
        ("months", 12),
    ),
)


def _period(rng: Random) -> Draft:
    text, unit, question, verbs, (small, many) = rng.choice(PERIODS)
    start = 100 * rng.randint(2, 9)
    # A whole number of the smaller unit goes into each change, both ways of timing alike.
    count = rng.choice([n for n in (2, 3, 4, 5, 6) if many % n == 0])
    # Each change has its opposite among the options, and each way of timing it the other way.
    kind = rng.choice(("double", "halve", "up", "down"))
    often = rng.random() < 0.5  # ``count`` times in each unit, not once in ``count`` units
    if kind in ("double", "halve"):
        up = kind == "double"
        change = "doubles" if up else "halves"
        base, turned = (Fraction(2), Fraction(1, 2))[:: 1 if up else -1]
    else:
        up = kind == "up"
        percent = rng.choice((10, 20, 30, 40, 50))
        change = f"{verbs[0] if up else verbs[1]} by {percent}%"
        base = 1 + Fraction(percent if up else -percent, 100)
        turned = 2 - base
    when = f"every {many // count} {small}" if often else f"every {count} {unit}"
    story = text.format(a=start, change=change, when=when)

    def written(b: Fraction, many: bool) -> str:
        shown = rf"\left({_d(b)}\right)" if b.denominator != 1 else _d(b)
        exponent = f"{count}t" if many else rf"\frac{{t}}{{{count}}}"
        return rf"{start} \cdot {shown}^{{{exponent}}}"

    key = written(base, often)
    timed = (
        f"This changes once every {count} {unit}. It should change {when}, which is {count} times "
        f"every {unit[:-1]}."
        if often
        else f"This changes {count} times every {unit[:-1]}. It should change once every "
        f"{count} {unit}."
    )
    way = f"That base makes the amount {'shrink' if up else 'grow'}, but it does the opposite."
    wrong = [
        (written(base, not often), timed, "per-step"),
        (written(turned, often), way, "direction"),
        (written(turned, not often), f"{way} The exponent is also wrong.", "direction"),
    ]
    changes = f"{count}t" if often else f"t over {count}"
    timing = f"A change {when} is {count} changes every {unit[:-1]}. " if often else ""
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            math(key),
            [(math(value), note, trap) for value, note, trap in wrong],
            why=f"{timing}In t {unit} there are {changes} changes, and each multiplies by "
            f"{_d(base)}.",
            show=lambda block: [block],
        ),
        explanation=[
            paragraph(
                f"{timing}In t {unit} there are {changes} changes, and each multiplies by "
                f"{_d(base)}:"
            ),
            math(key, display=True),
        ],
        identity=f"period {start} {count} {change} {often}",
    )


# (the sentence, size of one x, size of one y, the x words, the y words, the question)
SCALED = (
    (
        "The equation \\(y = {b} + {m}x\\) models the yearly sales \\(y\\), in thousands of "
        "dollars, of a shop that mails \\(x\\) hundred catalogs.",
        100,
        1000,
        "catalogs",
        "According to the model, how many more dollars of sales go with {n} more catalogs?",
    ),
    (
        "The equation \\(y = {b} + {m}x\\) models the crop \\(y\\), in hundreds of kilograms, from "
        "a field that gets \\(x\\) thousand liters of water.",
        1000,
        100,
        "liters of water",
        "According to the model, how many more kilograms of crop go with {n} more liters of water?",
    ),
    (
        "The equation \\(y = {b} + {m}x\\) models the visitors \\(y\\), in thousands, to a fair "
        "that spends \\(x\\) hundred dollars on advertising.",
        100,
        1000,
        "dollars",
        "According to the model, how many more visitors go with {n} more dollars of advertising?",
    ),
)


def _scaled(rng: Random) -> Draft:
    text, x_size, y_size, noun, ask = rng.choice(SCALED)
    base = rng.randint(3, 40)
    slope = Fraction(rng.choice((12, 15, 24, 25, 35, 45, 6, 8)), 10)
    count = x_size * rng.randint(2, 9) // (10 if rng.random() < 0.5 else 1)
    story = text.format(b=base, m=_d(slope))
    question = ask.format(n=f"{count:,}")
    steps_of_x = Fraction(count, x_size)
    key = slope * steps_of_x * y_size
    if key.denominator != 1 or key >= 100_000 or steps_of_x == 1:
        raise Reject("a number that fits")
    slips = [
        (
            slope * steps_of_x,
            f"This is the change in y, which counts in units of {y_size:,}.",
            "per-step",
        ),
        (
            slope * count,
            f"{count:,} was put in as x. One unit of x is {x_size:,} {noun}, and y counts in "
            f"units of {y_size:,}.",
            "per-step",
        ),
        (
            (base + slope * steps_of_x) * y_size,
            "This is the whole predicted value. The question asks only for the increase.",
            "start-and-rate",
        ),
        (
            slope * count * y_size,
            f"{count:,} {noun} is {_n(steps_of_x)} units of x, not {count:,} units.",
            "per-step",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"{count:,} {noun} is {_n(steps_of_x)} units of x. Each unit adds {_d(slope)} to "
                f"y, and y counts in units of {y_size:,}:"
            ),
            math(rf"{_d(slope)} \cdot {_d(steps_of_x)} \cdot {y_size} = {key}", display=True),
        ],
        identity=f"scaled {base} {slope} {count} {x_size}",
    )


T1 = {
    "easy": (_words_kind, _table_rate),
    "medium": (_table_kind, _table_model),
    "hard": (_period, _scaled),
}


def draw_kinds(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2, easy: a predicted value and the input that gives one ------------------------

# (the sentence, output letter, input letter, output words, input words, rises)
MODELS = (
    (
        "The equation \\(h = {b} + {m}w\\) models the height \\(h\\), in centimeters, of a plant "
        "\\(w\\) weeks after it was planted.",
        "h",
        "w",
        "height, in centimeters,",
        "after how many weeks",
        True,
    ),
    (
        "The equation \\(C = {b} + {m}n\\) models the cost \\(C\\), in dollars, of renting a "
        "kayak for \\(n\\) hours.",
        "C",
        "n",
        "cost, in dollars,",
        "for how many hours",
        True,
    ),
    (
        "The equation \\(V = {b} - {m}t\\) models the sand \\(V\\), in kilograms, left in a hopper "
        "\\(t\\) minutes after a gate opens.",
        "V",
        "t",
        "amount of sand, in kilograms,",
        "after how many minutes",
        False,
    ),
)


# For each model, by its output letter: the rates it could have, and the lowest and highest
# start (of a falling model, the number of steps it could last).
RANGES = {
    "h": ((2, 3, 4, 5, 6, 7, 8), (5, 40)),
    "C": ((8, 10, 12, 15, 18), (10, 40)),
    "V": ((3, 4, 6, 8, 12, 15, 18, 25), (16, 40)),
}


def _model(rng: Random) -> tuple:
    row = rng.choice(MODELS)
    rises = row[5]
    rates, (low, high) = RANGES[row[1]]
    slope = rng.choice(rates)
    base = rng.randint(low, high) * (1 if rises else slope)
    at = rng.randint(3, 12)
    value = base + slope * at if rises else base - slope * at
    return row, row[0].format(b=base, m=slope), base, slope, at, value


def _predict(rng: Random) -> Draft:
    (_, out, into, what, _, rises), story, base, slope, at, value = _model(rng)
    question = f"What {what} does the model predict when \\({into} = {at}\\)?"
    slips = [
        (slope * at, "The starting amount was left out.", "start-and-rate"),
        (
            (base + slope) * at if rises else (base - slope) * at,
            "The starting amount was multiplied too. Only the rate is per unit.",
            "start-and-rate",
        ),
        (
            base - slope * at if rises else base + slope * at,
            f"The {'rate is added' if rises else 'rate is taken away'} in this model.",
            "direction",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(value, slips),
        explanation=[
            paragraph(f"Put {at} in place of {into}:"),
            math(rf"{base} {'+' if rises else '-'} {slope} \cdot {at} = {value}", display=True),
        ],
        identity=f"predict {base} {slope} {at} {rises}",
    )


def _input(rng: Random) -> Draft:
    (_, out, into, what, ask, rises), story, base, slope, at, value = _model(rng)
    question = f"According to the model, {ask} is the value of \\({out}\\) equal to {value}?"
    slips = [
        (
            Fraction(value, slope),
            f"{value} was divided by the rate before dealing with the starting amount.",
            "start-and-rate",
        ),
        (
            Fraction(value + base, slope),
            "The starting amount was added instead of taken off."
            if rises
            else "The sign of the starting amount was lost.",
            "direction",
        ),
        (
            base + slope * value if rises else base - slope * value,
            f"{value} was put in place of {into}. It is the value of {out}.",
            "start-and-rate",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(at, slips, negative=True),
        explanation=[
            paragraph(f"Set {out} equal to {value} and solve for {into}:"),
            math(rf"{value} = {base} {'+' if rises else '-'} {slope}{into}", display=True),
            paragraph(f"That gives {into} = {at}."),
        ],
        identity=f"input {base} {slope} {value} {rises}",
    )


# -- t2, medium: percent change over time --------------------------------------------

# (what it is, the sentence, the unit of time, rises, the unit sign)
DECAY = (
    ("value", "A van is bought for ${a}. Its value {verb} {change} each year.", "year", False, "$"),
    (
        "population",
        "A town has {a} people. The number {verb} {change} each year.",
        "year",
        True,
        "",
    ),
    ("balance", "An account holds ${a}. The balance {verb} {change} each year.", "year", True, "$"),
    (
        "number",
        "A forest has {a} old trees. The number {verb} {change} each decade.",
        "decade",
        False,
        "",
    ),  # fmt: skip
)


def _verb(rises: bool) -> str:
    return "rises by" if rises else "falls by"


def _exp_value(rng: Random) -> Draft:
    what, text, unit, rises, sign = rng.choice(DECAY)
    percent = rng.choice((5, 10, 15, 20, 25))
    periods = rng.choice((2, 2, 3))
    start = 400 * rng.randint(3, 70)
    factor = 1 + Fraction(percent if rises else -percent, 100)
    value = start * factor**periods
    if value.denominator != 1 or value >= 100_000:
        raise Reject("a whole number that fits")
    story = text.format(a=f"{start:,}", verb=_verb(rises), change=f"{percent}%")
    question = f"What is the {what} after {periods} {unit}s?"
    one = Fraction(percent, 100)
    flat = start * (1 + (one if rises else -one) * periods)
    slips = [
        (
            flat,
            f"This changes by the same amount every {unit}. Each {unit}'s {percent}% is of the "
            f"{what} at that time.",
            "kind-mixed",
        ),
        (start * factor, f"This is after only 1 {unit}.", "per-step"),
        (
            start * one**periods,
            f"This keeps {percent}% of the {what} each {unit}. The {what} "
            f"{'gains' if rises else 'loses'} {percent}%.",
            "direction",
        ),
        (
            start * (2 - factor) ** periods,
            f"The {what} went the wrong way. It {'rises' if rises else 'falls'}.",
            "direction",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(value, slips),
        explanation=[
            paragraph(f"Multiply by {_d(factor)} once for each {unit}:"),
            math(rf"{start} \cdot {_d(factor)}^{{{periods}}} = {value}", display=True),
        ],
        identity=f"exp {start} {percent} {periods} {rises}",
    )


def _exp_function(rng: Random) -> Draft:
    what, text, unit, rises, sign = rng.choice(DECAY)
    percent = rng.choice((2, 4, 5, 8, 10, 12, 20, 25))
    start = 100 * rng.randint(12, 90)
    amount = start * percent // 100
    linear = rng.random() < 0.5
    change = (f"${amount:,}" if sign else f"{amount:,}") if linear else f"{percent}%"
    story = text.format(a=f"{start:,}", verb=_verb(rises), change=change)
    question = f"Which function gives the {what} after \\(t\\) {unit}s?"
    one = Fraction(percent, 100)

    def grows(up: bool) -> str:
        return rf"{start} \cdot {_d(1 + (one if up else -one))}^{{t}}"

    def adds(up: bool) -> str:
        return rf"{start} {'+' if up else '-'} {amount}t"

    build = adds if linear else grows
    other = grows if linear else adds
    key = build(rises)
    steady = (
        f"The {what} changes by the same {change} each {unit}, so the model adds it: it does not "
        "multiply."
        if linear
        else f"The {what} changes by {percent}% of what it is at the time, so the model "
        "multiplies each year."
    )
    wrong = [
        (other(rises), steady, "kind-mixed"),
        (build(not rises), f"The {what} {'rises' if rises else 'falls'}.", "direction"),
        (other(not rises), f"{steady} It also goes the wrong way.", "kind-mixed"),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            math(key),
            [(math(value), note, trap) for value, note, trap in wrong],
            why="It starts at the given amount and changes in the way described.",
            show=lambda block: [block],
        ),
        explanation=[
            paragraph(
                "A fixed amount each time is linear."
                if linear
                else f"A fixed percent each time multiplies by {_d(1 + (one if rises else -one))}."
            ),
            math(key, display=True),
        ],
        identity=f"function {start} {percent} {linear} {rises} {unit}",
    )


# -- t2, hard: two known values, and the change in one unit of time -------------------


def _two_values(rng: Random) -> Draft:
    factor = rng.choice((Fraction(6, 5), Fraction(3, 2), Fraction(2), Fraction(3), Fraction(1, 2),
                         Fraction(4, 5), Fraction(11, 10)))  # fmt: skip
    start = rng.randint(2, 20) * factor.denominator**3 * rng.choice((1, 2))
    second, third = start * factor**2, start * factor**3
    if second.denominator != 1 or third.denominator != 1 or third >= 100_000 or start < 20:
        raise Reject("whole numbers")
    second, third = int(second), int(third)
    way = "grows" if factor > 1 else "shrinks"
    story = (
        f"A quantity {way} exponentially with time \\(t\\), in days. It is {start} when "
        f"\\(t = 0\\) and {second} when \\(t = 2\\)."
    )
    question = "What is the quantity when \\(t = 3\\)?"
    ratio = Fraction(second, start)
    slips = [
        (
            second + Fraction(second - start, 2),
            "This adds the same amount each day. In exponential change each day multiplies.",
            "kind-mixed",
        ),
        (
            second * ratio,
            "This applies the factor for 2 days to 1 day. The factor for 1 day is its square root.",
            "per-step",
        ),
        (
            second * ratio / 2,
            "The factor for 1 day is the square root of the factor for 2 days, not half of it.",
            "per-step",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(third, slips),
        explanation=[
            paragraph(
                f"Over 2 days the quantity is multiplied by {_d(ratio)}, so over 1 day by its "
                f"square root, {_d(factor)}. One more day after day 2:"
            ),
            math(rf"{second} \cdot {_d(factor)} = {third}", display=True),
        ],
        identity=f"two {start} {second}",
    )


def _unit_percent(rng: Random) -> Draft:
    percent = rng.choice((10, 20, 30, 40, 50))
    rises = rng.random() < 0.6
    period = rng.choice((2, 2, 3))
    start = 100 * rng.randint(3, 90)
    factor = 1 + Fraction(percent if rises else -percent, 100)
    base = factor**period
    if (base * 1000).denominator != 1:
        raise Reject("a base to print")
    name = rng.choice(("value of a painting, in dollars,", "number of subscribers to a channel",
                       "mass of a sample, in grams,"))  # fmt: skip
    story = (
        rf"The function \(f(t) = {start} \cdot {_d(base)}^{{\frac{{t}}{{{period}}}}}\) models the "
        f"{name} after \\(t\\) years."
    )
    word = "increase" if rises else "decrease"
    question = f"According to the model, by what percent does it {word} each year?"
    total = abs(base - 1) * 100
    slips = [
        (
            total,
            f"This is the change over {period} years, one full step of the exponent.",
            "per-step",
        ),
        (
            total / period,
            f"Dividing by {period} shares a factor as if it added up. Take the root: "
            f"{_d(factor)} to the power {period} is {_d(base)}.",
            "kind-mixed",
        ),
        (
            100 * factor,
            "This is the yearly factor written as a percent. The question asks for the change.",
            "direction",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(percent, slips),
        explanation=[
            paragraph(
                f"The exponent goes up by 1 every {period} years, so {_d(base)} is the factor for "
                f"{period} years. The yearly factor is its root:"
            ),
            math(rf"{_d(factor)}^{{{period}}} = {_d(base)}", display=True),
            paragraph(f"A factor of {_d(factor)} is a {percent}% {word}."),
        ],
        identity=f"unit {start} {percent} {period} {rises}",
    )


T2 = {
    "easy": (_predict, _input),
    "medium": (_exp_value, _exp_function),
    "hard": (_two_values, _unit_percent),
}


def draw_models(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers ------------------------------------------------------------------------


def _rows_in(q: Printed) -> tuple[list[str], list[tuple[Fraction, Fraction]]]:
    (block,) = [b for b in q.stem if b["type"] == "table"]
    return block["columns"], [(_f(x), _f(y)) for x, y in block["rows"]]


def _shape_of(values: list[Fraction]) -> tuple[str, str]:
    steps = {b - a for a, b in zip(values, values[1:], strict=False)}
    ratios = {b / a for a, b in zip(values, values[1:], strict=False)}
    if len(steps) == 1:
        shape = "linear"
    elif len(ratios) == 1:
        shape = "exponential"
    else:
        raise ValueError("neither linear nor exponential")
    way = "increasing" if values[-1] > values[0] else "decreasing"
    if values[-1] == values[0]:
        raise ValueError("no change")
    return shape, way


def _solve_words(q: Printed, story: str) -> list[str]:
    openings = "|".join(
        re.escape(text).replace(re.escape("{a}"), r"\d+") for text, _, _, _ in STARTS
    )
    found = re.fullmatch(
        rf"(?:{openings}) (?:It goes (up|down) by (\$?)(\d+)(%?) each (\w+)\.|Each (\w+) it is "
        r"multiplied by ([\d.]+)\.)",
        story,
    )
    if not found:
        raise ValueError(f"unknown sentence: {story!r}")
    way, dollar, amount, percent, period, other, factor = found.groups()
    if way and bool(dollar) != ("$" in story.split(". ")[0] and not percent):
        raise ValueError("another unit")
    unit = period or other
    if not any(unit == row[1] and story.startswith(row[0].split("{a}")[0]) for row in STARTS):
        raise ValueError("another unit of time")
    values = [Fraction(500)]
    for _ in range(3):
        last = values[-1]
        if factor:
            values.append(last * _f(factor))
        else:
            sign = 1 if way == "up" else -1
            change = last * _f(amount) / 100 if percent else _f(amount)
            values.append(last + sign * change)
    return _kind_ids(q, _shape_of(values))


def _kind_ids(q: Printed, kind: tuple[str, str]) -> list[str]:
    wanted = _kind_name(*kind)
    return [ident for ident, content in q.options if plain_text(content) == wanted]


def _solve_table(q: Printed, story: str, question: str):
    columns, rows = _rows_in(q)
    if question.startswith("By how much"):
        asked = r"By how much does the (.+) increase for each increase of 1 (\w+)\?"
        quantity, unit = _match(asked, question).groups()
        told = [(f"{t} The values fit a linear model.", [x, y], u, q) for t, x, y, u, q in TRENDS]
        if (story, columns, unit, quantity) not in told:
            raise ValueError("another story")
        rates = {(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(rows, rows[1:], strict=False)}
        (rate,) = rates
        if rate <= 0:
            raise ValueError("no increase")
        return rate
    if columns != ["\\(x\\)", "\\(y\\)"] or [x for x, _ in rows] != [0, 1, 2, 3]:
        raise ValueError("another table")
    values = [y for _, y in rows]
    if question == "Which kind of function fits these values?":
        if story != "The table shows four values of a quantity \\(y\\) at equal steps of \\(x\\).":
            raise ValueError("another story")
        return _kind_ids(q, _shape_of(values))
    if question != "Which equation fits all four rows?" or story != (
        "The table shows four values of \\(x\\) and \\(y\\)."
    ):
        raise ValueError("another question")

    def holds(tex: str) -> bool:
        expr = mathread.read_expr(tex.removeprefix("y = "))
        return all(expr.exact(x=x) == y for x, y in rows)

    return exact_options(q, holds)


def _solve_period(q: Printed, story: str, question: str) -> list[str]:
    for text, unit, asked, verbs, (small, many) in PERIODS:
        pattern = (
            re.escape(text)
            .replace(re.escape("{a}"), r"(\d+)")
            .replace(re.escape("{change}"), rf"(doubles|halves|(?:{verbs[0]}|{verbs[1]}) by \d+%)")
            .replace(
                re.escape("{when}"),
                rf"every (\d+) ({unit}|{small})",
            )
        )
        if found := re.fullmatch(pattern, story):
            break
    else:
        raise ValueError(f"unknown sentence: {story!r}")
    if question != asked:
        raise ValueError("another question")
    start, change, length = int(found[1]), found[2], int(found[3])
    if change in ("doubles", "halves"):
        factor = Fraction(2) if change == "doubles" else Fraction(1, 2)
    else:
        verb, percent = _match(r"(\w+) by N%", change).groups()
        factor = 1 + Fraction(int(percent), 100) * (1 if verb == verbs[0] else -1)
    # The time from one change to the next, in the unit of t.
    apart = Fraction(length) if found[4] == unit else Fraction(length, many)
    # Times at which a whole number of changes has passed either way of reading the sentence.
    step = max(apart, 1 / apart)
    if step.denominator != 1:
        raise ValueError("no whole number of changes")
    points = [(int(step * k), start * factor ** int(step * k / apart)) for k in (0, 1, 2)]

    def holds(tex: str) -> bool:
        expr = mathread.read_expr(tex)
        return all(expr.exact(t=Fraction(t)) == amount for t, amount in points)

    return exact_options(q, holds)


def _solve_scaled(story: str, question: str) -> Fraction:
    for text, x_size, y_size, noun, ask in SCALED:
        pattern = re.escape(text).replace(re.escape("{b}"), r"(\d+)")
        pattern = pattern.replace(re.escape("{m}"), r"([\d.]+)")
        asked = re.escape(ask).replace(re.escape("{n}"), r"([\d,]+)")
        found, wanted = re.fullmatch(pattern, story), re.fullmatch(asked, question)
        if found and wanted:
            break
    else:
        raise ValueError(f"unknown sentence: {story!r} {question!r}")
    base, slope = _f(found[1]), _f(found[2])
    more = _f(wanted[1])

    def sold(x_units: Fraction) -> Fraction:
        return (base + slope * x_units / x_size) * y_size

    return sold(5 * x_size + more) - sold(Fraction(5 * x_size))


def _model_of(story: str) -> tuple:
    for text, out, into, what, ask, rises in MODELS:
        pattern = re.escape(text).replace(re.escape("{b}"), r"(\d+)")
        pattern = pattern.replace(re.escape("{m}"), r"(\d+)")
        if found := re.fullmatch(pattern, story):
            return out, into, what, ask, int(found[1]), int(found[2]) * (1 if rises else -1)
    raise ValueError(f"unknown sentence: {story!r}")


def _solve_predict(story: str, question: str) -> Fraction:
    out, into, what, _, base, slope = _model_of(story)
    found = re.fullmatch(
        rf"What {re.escape(what)} does the model predict when \\\({into} = (\d+)\\\)\?", question
    )
    if not found:
        raise ValueError("another question")
    value = base
    for _ in range(int(found[1])):
        value += slope
    return Fraction(value)


def _solve_input(story: str, question: str) -> Fraction:
    out, into, _, ask, base, slope = _model_of(story)
    found = re.fullmatch(
        rf"According to the model, {ask} is the value of \\\({out}\\\) equal to (\d+)\?", question
    )
    if not found:
        raise ValueError("another question")
    return exact(walk(lambda t: base + slope * t - int(found[1]), 0.0, 1000.0))


def _decay_of(story: str) -> tuple:
    for what, text, unit, rises, sign in DECAY:
        pattern = re.escape(text).replace(re.escape("{a}"), r"([\d,]+)")
        pattern = pattern.replace(re.escape("{verb}"), "(rises by|falls by)")
        pattern = pattern.replace(re.escape("{change}"), r"(\$?[\d,]+%?)")
        if found := re.fullmatch(pattern, story):
            if (found[2] == "rises by") != rises:
                raise ValueError("another direction")
            return what, unit, _f(found[1]), 1 if rises else -1, found[3], sign
    raise ValueError(f"unknown sentence: {story!r}")


def _run(start: Fraction, way: int, change: str, sign: str, periods: int) -> Fraction:
    amount = start
    for _ in range(periods):
        if change.endswith("%"):
            amount += way * amount * _f(change[:-1]) / 100
        else:
            if change.startswith("$") != bool(sign):
                raise ValueError("another unit")
            amount += way * _f(change.lstrip("$"))
    return amount


def _solve_exp_value(story: str, question: str) -> Fraction:
    what, unit, start, way, change, sign = _decay_of(story)
    periods = int(_match(rf"What is the {what} after N {unit}s\?", question)[1])
    if not change.endswith("%"):
        raise ValueError("a percent is meant")
    return _run(start, way, change, sign, periods)


def _solve_exp_function(q: Printed, story: str, question: str) -> list[str]:
    what, unit, start, way, change, sign = _decay_of(story)
    if question != f"Which function gives the {what} after \\(t\\) {unit}s?":
        raise ValueError("another question")
    points = [(t, _run(start, way, change, sign, t)) for t in (0, 1, 2, 3)]

    def holds(tex: str) -> bool:
        expr = mathread.read_expr(tex)
        return all(expr.exact(t=Fraction(t)) == amount for t, amount in points)

    return exact_options(q, holds)


def _solve_two_values(story: str, question: str) -> Fraction:
    way, start, second = _match(
        r"A quantity (grows|shrinks) exponentially with time \\\(t\\\), in days\. It is N when "
        r"\\\(t = 0\\\) and N when \\\(t = 2\\\)\.",
        story,
    ).groups()
    start, second = _f(start), _f(second)
    if question != "What is the quantity when \\(t = 3\\)?" or (second > start) != (way == "grows"):
        raise ValueError("another question")
    factor = walk(lambda r: float(start) * r * r - float(second), 0.0, 100.0)
    return exact(float(second) * factor)


def _solve_unit_percent(story: str, question: str) -> Fraction:
    start, base, period = _match(
        r"The function \\\(f\(t\) = N \\cdot N\^\{\\frac\{t\}\{N\}\}\\\) models the (?:value of a "
        r"painting, in dollars,|number of subscribers to a channel|mass of a sample, in grams,) "
        r"after \\\(t\\\) years\.",
        story,
    ).groups()
    asked = r"According to the model, by what percent does it (increase|decrease) each year\?"
    word = _match(asked, question)[1]
    base, period = float(_f(base)), int(period)
    yearly = walk(lambda r: r**period - base, 0.0, 10.0)
    if (yearly > 1) != (word == "increase"):
        raise ValueError("the question names the wrong direction")
    return exact(abs(yearly - 1) * 100)


def solve_kinds(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if any(block["type"] == "table" for block in q.stem):
        return _solve_table(q, story, question)
    if question.startswith("Which kind of function"):
        if question != "Which kind of function best models how it changes over time?":
            raise ValueError("another question")
        return _solve_words(q, story)
    if question.startswith("Which function"):
        return _solve_period(q, story, question)
    return _solve_scaled(story, question)


def solve_models(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if question.startswith("Which function"):
        return _solve_exp_function(q, story, question)
    if story.startswith("The function "):
        return _solve_unit_percent(story, question)
    if story.startswith("A quantity "):
        return _solve_two_values(story, question)
    if "does the model predict" in question:
        return _solve_predict(story, question)
    if question.startswith("According to the model"):
        return _solve_input(story, question)
    return _solve_exp_value(story, question)


# -- checks of the hand-written questions ------------------------------------------


def _plot(q) -> tuple[list[tuple[int, int]], tuple | None]:
    """The points and the two points of the line, read from the figure's description."""
    text = q.stem[0]["long_description"]
    listed, _, line = text.partition("The line of best fit passes through ")
    pairs = [(int(x), int(y)) for x, y in re.findall(r"\((\d+), (\d+)\)", listed)]
    ends = [(int(x), int(y)) for x, y in re.findall(r"\((\d+), (\d+)\)", line)]
    return pairs, tuple(ends) if ends else None


def _line(ends) -> tuple[Fraction, Fraction]:
    (x0, y0), (x1, y1) = ends
    slope = Fraction(y1 - y0, x1 - x0)
    return slope, y0 - slope * x0


def _asked(q, question: str):
    return _match(question, plain_text(q.stem[-1:]))


def _option(q, test) -> str:
    (found,) = [ident for ident, content in q.options.items() if test(content)]
    return found


def _predicted(q) -> Fraction:
    """s01: the line through the two described points, at the asked hour."""
    hours = _asked(
        q,
        r"According to the line of best fit, what test score is predicted for a student who "
        r"studied N hours\?",
    )[1]
    slope, start = _line(_plot(q)[1])
    return slope * int(hours) + start


def _meaning(q) -> str:
    """s02: each statement is tried against the line."""
    slope, start = map(
        _f,
        _match(
            r"For the players of a team, a line of best fit is \\\(y = ([\d.]+)x \+ (\d+)\\\), "
            r"where \\\(x\\\) is the number of hours a player practiced and \\\(y\\\) is the "
            r"number of free throws the player made out of 50\.",
            q.stem[0]["text"],
        ).groups(),
    )
    _asked(q, r"Which statement best describes what the 1\.5 means\?")

    def true(content) -> bool:
        text = plain_text(content)
        if found := re.fullmatch(
            r"Each additional hour of practice goes with about ([\d.]+) more free throws made\.",
            text,
        ):
            return _f(found[1]) == (start + slope * 4) - (start + slope * 3)
        if found := re.fullmatch(
            r"A player who did not practice is predicted to make about ([\d.]+) free throws\.", text
        ):
            return _f(found[1]) == start
        if re.fullmatch(
            r"Every player who practices one more hour makes exactly [\d.]+ more free throws\.",
            text,
        ):
            return False  # a fitted line says nothing exact about one player
        raise ValueError(f"unknown statement: {text!r}")

    return _option(q, true)


def _fit(q) -> str:
    """s03: the equation that takes the line's two points."""
    _asked(
        q,
        r"Which equation best describes the line of best fit, where \\\(x\\\) is the time in weeks "
        r"and \\\(y\\\) is the height in centimeters\?",
    )
    ends = _plot(q)[1]

    def through(content) -> bool:
        expr = mathread.read_expr(formulas(content)[0].removeprefix("y = "))
        return all(expr.exact(x=Fraction(x)) == y for x, y in ends)

    return _option(q, through)


def _above(q) -> Fraction:
    """s04: every point is compared with the line."""
    _asked(q, r"How many of the data points lie above the line of best fit\?")
    points, ends = _plot(q)
    slope, start = _line(ends)
    return Fraction(sum(1 for x, y in points if y > slope * x + start))


def _difference(q) -> Fraction:
    """s05: the point at the asked hour, less the line there."""
    hours = int(
        _asked(
            q,
            r"For the student who studied N hours, what is the actual score minus the score "
            r"predicted by the line\?",
        )[1]
    )
    points, ends = _plot(q)
    slope, start = _line(ends)
    (actual,) = [y for x, y in points if x == hours]
    return actual - (slope * hours + start)


def _curve(q) -> str:
    """s06: the equation that takes every point."""
    _asked(
        q,
        r"Which equation best models the data, where \\\(x\\\) is the horizontal distance in feet "
        r"and \\\(y\\\) is the height in inches\?",
    )
    points = _plot(q)[0]

    def through(content) -> bool:
        expr = mathread.read_expr(formulas(content)[0].removeprefix("y = "))
        return all(expr.exact(x=Fraction(x)) == y for x, y in points)

    return _option(q, through)


def _off_line(q) -> Fraction:
    """s07: the line is carried from its two points to the asked x."""
    x0, y0, x1, y1, at, actual = map(
        int,
        _match(
            r"A line of best fit passes through the points \(N, N\) and \(N, N\)\. In the data, "
            r"the value at \\\(x = N\\\) is N\.",
            q.stem[0]["text"],
        ).groups(),
    )
    asked = _asked(
        q,
        r"What is the actual value minus the value predicted by the line at \\\(x = N\\\)\?",
    )
    if int(asked[1]) != at:
        raise ValueError("another x")
    slope, start = _line(((x0, y0), (x1, y1)))
    return actual - (start + slope * at)


def _sales(q) -> Fraction:
    """s08: the line at both years, in dollars."""
    since, x0, y0, x1, y1 = map(
        int,
        _match(
            r"For a small company, a line of best fit gives yearly sales \\\(y\\\), in thousands "
            r"of dollars, against \\\(x\\\), the number of years after N\. The line passes through "
            r"\(N, N\) and \(N, N\)\.",
            q.stem[0]["text"],
        ).groups(),
    )
    first, second = map(
        int,
        _asked(
            q,
            r"According to the line, by how many dollars do yearly sales increase from N to N\?",
        ).groups(),
    )
    slope, start = _line(((x0, y0), (x1, y1)))
    return (start + slope * (second - since)) * 1000 - (start + slope * (first - since)) * 1000


def _axes(x: str, y: str) -> str:
    """How the description of a graph names its two axes."""
    return f"Horizontal axis: {x}. Vertical axis: {y}. "


def _cloud(points: int, x: str, y: str, line: bool = True) -> str:
    """The description of a scatterplot of so many points, with or without its line."""
    listed = ", ".join(["(#, #)"] * (points - 1)) + " and (#, #)"
    drawn_line = " The dashed line passes through (#, #) and (#, #)." if line else ""
    return _axes(x, y) + f"The points are {listed}.{drawn_line}"


def _two(numbers: list[Fraction]) -> list[tuple[Fraction, Fraction]]:
    return list(zip(numbers[::2], numbers[1::2], strict=True))


def _through(numbers: list[Fraction], points: int) -> tuple[list, Fraction, Fraction]:
    """The points, and the slope and start of the line, from the numbers of a ``_cloud``."""
    pairs = _two(numbers[: 4 + 2 * points])
    slope, start = _line(pairs[points:])
    return pairs[:points], slope, start


def _least_squares(pairs) -> tuple[float, float]:
    xs, ys = [float(x) for x, _ in pairs], [float(y) for _, y in pairs]
    mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True)) / sum(
        (x - mean_x) ** 2 for x in xs
    )
    return slope, mean_y - slope * mean_x


def _association(q) -> str:
    """s09: a line and a power are both fitted, and the closer one names the shape."""
    numbers = says(
        q,
        _cloud(9, "Outdoor temperature (°C)", "Cups sold", line=False),
        "Which best describes the association between the temperature and the number of cups sold?",
    )
    pairs = _two(numbers)
    slope, start = _least_squares(pairs)
    rate, at_zero = _least_squares([(x, math_log(y)) for x, y in pairs])
    straight = sum((float(y) - start - slope * float(x)) ** 2 for x, y in pairs)
    curved = sum((float(y) - math_exp(at_zero + rate * float(x))) ** 2 for x, y in pairs)
    shape = "linear" if straight < curved else "exponential"
    way = "positive" if slope > 0 else "negative"

    return _option(q, lambda content: plain_text(content) == f"A {way} {shape} association")


def _greatest_rise(q) -> Fraction:
    """s10: each reading is taken from the next one."""
    readings = says(
        q,
        _axes("Time of day (7 a.m. to 5 p.m.)", "Temperature (°C)")
        + "Temperature by time of day (7 a.m. to 5 p.m.): 7: #; 9: #; 11: #; 1: #; 3: #; 5: #.",
        "What was the greatest rise in temperature, in degrees Celsius, from one reading to the "
        "next?",
    )[-6:]
    return max(b - a for a, b in zip(readings, readings[1:], strict=False))


def _soap_claim(q) -> str:
    """s11: each claim is tried against the line."""
    numbers = says(
        q,
        _cloud(6, "Days of use", "Mass of a bar (grams)"),
        "Which statement does the line of best fit support?",
    )
    _, slope, start = _through(numbers, 6)
    days = {"second": 2, "fourth": 4, "sixth": 6, "eighth": 8, "tenth": 10}

    def mass(day: int) -> Fraction:
        return start + slope * day

    def true(content) -> bool:
        text = plain_text(content)
        if found := re.fullmatch(
            r"A bar that had never been used had a mass of about (\d+) grams\.", text
        ):
            return mass(0) == int(found[1])
        if found := re.fullmatch(r"Each day of use takes about (\d+) grams off a bar\.", text):
            return mass(3) - mass(4) == int(found[1])
        if found := re.fullmatch(
            r"After about (\d+) days of use, nothing is left of a bar\.", text
        ):
            return mass(int(found[1])) == 0
        found = re.fullmatch(r"By the (\w+) day of use, a bar has lost about (\d+) grams\.", text)
        if not found:
            raise ValueError(f"unknown statement: {text!r}")
        return mass(0) - mass(days[found[1]]) == int(found[2])

    return _option(q, true)


def _closest(q, pairs) -> str:
    """The option whose squared gaps to the points add to least."""

    def gap(content) -> Fraction:
        expr = mathread.read_expr(formulas(content)[0].removeprefix("y = "))
        return sum((y - expr.exact(x=x)) ** 2 for x, y in pairs)

    ranked = sorted(q.options.items(), key=lambda row: gap(row[1]))
    if gap(ranked[0][1]) == gap(ranked[1][1]):
        raise ValueError("two equations fit alike")
    return ranked[0][0]


def _nearest_equation(q) -> str:
    """s12: the equation that lies nearest to the points."""
    numbers = says(
        q,
        _cloud(7, "Pages (hundreds)", "Mass (grams)", line=False),
        "Which equation best models the data, where \\(x\\) is the number of pages in hundreds "
        "and \\(y\\) is the mass in grams?",
    )
    return _closest(q, _two(numbers))


def _bounce(q) -> Fraction:
    """s13: the fraction kept, applied bounce by bounce."""
    first, one, second, two, third, three, asked = says(
        q,
        "A ball is dropped. Each bounce reaches the same fraction of the height that the bounce "
        "before it reached.",
        "Bounce | Height (cm) / # | # / # | # / # | #",
        "How high, in centimeters, does the ball reach on the #th bounce?",
    )
    kept = two / one
    if (first, second, third) != (1, 2, 3) or three / two != kept or asked <= third:
        raise ValueError("not the same fraction")
    height = three
    for _ in range(int(asked - third)):
        height *= kept
    return height


def _age_at(q) -> Fraction:
    """s14: the line is halved until it reaches the asked length."""
    numbers = says(
        q,
        _cloud(7, "Age (weeks)", "Height (cm)"),
        "According to the line of best fit, at what age, in weeks, is a sunflower predicted to be "
        "# centimeters tall?",
    )
    _, slope, start = _through(numbers[:-1], 7)
    length = float(numbers[-1])
    return exact(walk(lambda t: float(start) + float(slope) * t - length, -100.0, 100.0))


def _far(q) -> Fraction:
    """s15: the distance of every point from the line."""
    numbers = says(
        q,
        _cloud(9, "Distance (km)", "Time (minutes)"),
        "For how many of the deliveries does the actual time differ from the time the line "
        "predicts by more than # minutes?",
    )
    pairs, slope, start = _through(numbers[:-1], 9)
    return Fraction(sum(abs(y - start - slope * x) > numbers[-1] for x, y in pairs))


def _copied_wrong(q) -> Fraction:
    """s16: the one row that leaves the other four on a line."""
    numbers = says(
        q,
        "A hiker climbs at a steady rate. The table shows the altitude every 10 minutes, but one "
        "altitude was copied wrong.",
        "Time (minutes) | Altitude (meters) / # | # / # | # / # | # / # | # / # | #",
        "What should the wrong altitude be, in meters?",
    )
    rows = _two(numbers)
    found = []
    for index, (time, _) in enumerate(rows):
        others = rows[:index] + rows[index + 1 :]
        slope, start = _line(others[:2])
        if all(y == start + slope * x for x, y in others):
            found.append(start + slope * time)
    (value,) = found
    return value


def _runs_out(q) -> Fraction:
    """s17: the line is followed past the window."""
    numbers = says(
        q,
        _cloud(7, "Flight time (minutes)", "Battery left (percent)"),
        "If the drone keeps following the line of best fit, after how many minutes of flight is "
        "the battery predicted to reach # percent?",
    )
    _, slope, start = _through(numbers[:-1], 7)
    return exact(walk(lambda t: float(start + slope * t - numbers[-1]), 0.0, 1000.0))


def _daily_fall(q) -> Fraction:
    """s18: the line one day later."""
    numbers = says(
        q,
        _cloud(6, "Time (days)", "Depth (cm)"),
        "According to the line of best fit, by about how many centimeters does the depth fall "
        "each day?",
    )
    _, slope, start = _through(numbers, 6)
    return (start + slope * 3) - (start + slope * 4)


def _boil_time(q) -> str:
    """s19: the line at the asked amount, and the option nearest to it."""
    numbers = says(
        q,
        _cloud(8, "Water (cups)", "Time to boil (seconds)"),
        "According to the line of best fit, the predicted time to boil # cups of water, in "
        "seconds, is closest to which of the following?",
    )
    _, slope, start = _through(numbers[:-1], 8)
    seconds = start + slope * numbers[-1]

    def gap(content) -> Fraction:
        return abs(Fraction(plain_text(content)) - seconds)

    ranked = sorted(q.options.items(), key=lambda row: gap(row[1]))
    return ranked[0][0]


def _sold_out(q) -> str:
    """s20: the day on which none is left is found by halving."""
    tickets, daily = says(
        q,
        "The equation \\(y = # - #x\\) models the number \\(y\\) of tickets to a school play "
        "that are still unsold \\(x\\) days after sales open.",
        "Which statement best describes the meaning of the point where the graph of this "
        "equation crosses the \\(x\\)-axis?",
    )
    day = walk(lambda t: float(tickets) - float(daily) * t, 0.0, 10_000.0)

    def true(content) -> bool:
        text = plain_text(content)
        if found := re.fullmatch(
            r"All the tickets are predicted to be sold after about (\d+) days\.", text
        ):
            return abs(int(found[1]) - day) < 0.5
        if not re.fullmatch(r"About \d+ tickets are predicted to be sold on each day\.", text):
            raise ValueError(f"unknown statement: {text!r}")
        return False  # a number sold each day does not say where the graph meets the axis

    return _option(q, true)


def _largest_gap(q) -> Fraction:
    """s21: each measured length against the model."""
    numbers = says(
        q,
        "Washers are hung on a spring. The model \\(L = # + #n\\) gives the length \\(L\\), in "
        "centimeters, with \\(n\\) washers. The table shows measured lengths.",
        "Washers | Length (cm) / # | # / # | # / # | # / # | #",
        "What is the greatest difference, in centimeters, between a measured length and the "
        "length the model gives?",
    )
    start, each = numbers[:2]
    return max(abs(length - (start + each * count)) for count, length in _two(numbers[2:]))


def _oil_line(q) -> str:
    """s22: the equation that lies nearest to the measured days."""
    numbers = says(
        q,
        _cloud(8, "Outdoor temperature (°C)", "Oil used in a day (liters)"),
        "Which equation could be the equation of the line of best fit, where \\(x\\) is the "
        "temperature and \\(y\\) is the number of liters?",
    )
    return _closest(q, _through(numbers, 8)[0])


def _first_wrong(q) -> str:
    """s23: each step is held against the figure and the steps before."""
    numbers = says(
        q,
        _cloud(6, "Days with rain", "Umbrellas sold"),
        "A student predicts the sales for a month with # days of rain from the line of best fit.",
        "Step 1: The line rises by # umbrellas for each day with rain.",
        "Step 2: The line starts at # umbrellas for # days with rain.",
        "Step 3: So the equation of the line is y = #x + #.",
        "Step 4: For # days of rain, y = # · # + # = #.",
        "Which step is the first one that is wrong?",
    )
    _, slope, start = _through(numbers[:16], 6)
    days, rate, begins, at_zero, m, b, at, m4, x4, b4, result = numbers[16:]
    right_steps = [
        rate == slope,
        at_zero == 0 and begins == start,
        (m, b) == (rate, begins),
        (m4, b4, x4, at) == (m, b, days, days) and result == m * days + b,
    ]
    wrong = right_steps.index(False) + 1
    return _option(q, lambda content: plain_text(content) == f"Step {wrong}")


def _cooling(q) -> str:
    """s24: the difference is halved step by step and each function held against it."""
    served, room, minutes = says(
        q,
        "A bowl of soup is served at #°C in a room that stays at #°C. The difference between the "
        "temperature of the soup and that of the room is cut in half every # minutes.",
        "Which function gives the temperature of the soup, in degrees Celsius, \\(t\\) minutes "
        "after it is served?",
    )
    readings, above = [], served - room
    for step in range(3):
        readings.append((step * minutes, room + above))
        above /= 2

    def holds(content) -> bool:
        expr = mathread.read_expr(formulas(content)[0])
        return all(expr.exact(t=t) == value for t, value in readings)

    return _option(q, holds)


def _nearer(q) -> Fraction:
    """s25: the two distances at every age."""
    numbers = says(
        q,
        "Model A gives the mass of a puppy, in kilograms, as \\(# + #w\\), and model B gives it "
        "as \\(# + #w\\), where \\(w\\) is its age in weeks.",
        "Age (weeks) | Mass (kg) / # | # / # | # / # | # / # | # / # | #",
        "At how many of the five ages is model B closer to the measured mass than model A is?",
    )
    a0, a1, b0, b1 = numbers[:4]
    return Fraction(
        sum(
            abs(mass - b0 - b1 * week) < abs(mass - a0 - a1 * week)
            for week, mass in _two(numbers[4:])
        )
    )


def _undone(q) -> Fraction:
    """s26: the start that puts the point so far above the line, found by halving."""
    slope, x, y, above = says(
        q,
        "A line of best fit has slope #. The data point \\((#, #)\\) lies # units above the line.",
        "What is the \\(y\\)-intercept of the line?",
    )
    gap = walk(lambda c: float(y) - (float(slope) * float(x) + c) - float(above), -1e4, 1e4)
    return exact(gap)


def _factor_read(q) -> Fraction:
    """s27: the factor that, used over the days between two points, gives the second; the third
    point has to agree."""
    x0, y0, x1, y1, x2, y2 = says(
        q,
        _axes("time in days", "mass in grams")
        + "The horizontal axis runs from 0 to 5 and the vertical axis from 0 to 10. A curve "
        "starts at (#, #), passes through (#, #) and (#, #), and keeps falling above the "
        "horizontal axis.",
        "The mass is multiplied by the same number \\(b\\) each day. What is the value of \\(b\\)?",
    )
    days = float(x2 - x0)
    factor = exact(walk(lambda b: float(y0) * b**days - float(y2), 0.0, 100.0))
    if y0 * factor ** int(x1 - x0) != y1:
        raise ValueError("the points are not on one curve of this kind")
    return factor


COUNTS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


def _tree_claim(q) -> str:
    """s28: each claim is read against the points and the line."""
    numbers = says(
        q,
        _cloud(6, "Age (decades)", "Trunk width (cm)"),
        "Which statement is true according to the graph?",
    )
    trees, slope, start = _through(numbers, 6)

    def true(content) -> bool:
        text = plain_text(content)
        if found := re.fullmatch(
            r"Of the (\w+) trees older than (\d+) years, (\w+) lie below the line\.", text
        ):
            named = [(x, y) for x, y in trees if x * 10 > int(found[2])]
            below = sum(y < start + slope * x for x, y in named)
            return (len(named), below) == (COUNTS[found[1]], COUNTS[found[3]])
        if found := re.fullmatch(
            r"The (\d+)-year-old tree is about (\d+) cm (wider|narrower) than the line predicts\.",
            text,
        ):
            ((x, y),) = [(x, y) for x, y in trees if x * 10 == int(found[1])]
            sign = 1 if found[3] == "wider" else -1
            return y - (start + slope * x) == sign * int(found[2])
        if text == "The oldest of the trees also has the widest trunk of all.":
            return max(trees)[1] == max(y for _, y in trees)
        found = re.fullmatch(r"By the line, each year of age adds about (\d+) cm of width\.", text)
        if not found:
            raise ValueError(f"unknown statement: {text!r}")
        return int(found[1]) == slope / 10

    return _option(q, true)


def _levels_off(q) -> str:
    """s32: k + a·b^x is fitted to the points, b by search and k and a by least squares."""
    numbers = says(
        q,
        _cloud(7, "Time (tens of minutes)", "Temperature (°C)", line=False),
        "The data can be modeled by \\(y = k + a \\cdot b^x\\), where \\(a\\), \\(b\\) and "
        "\\(k\\) are constants and \\(b\\) is positive. Which of the following must be true?",
    )
    pairs = _two(numbers)

    def fit(b: float) -> tuple[float, float, float]:
        moved = [(b ** float(x), y) for x, y in pairs]
        a, k = _least_squares(moved)
        return sum((float(y) - k - a * u) ** 2 for u, y in moved), a, k

    tries = [i / 100 for i in range(5, 400) if i != 100]
    b = min(tries, key=lambda value: fit(value)[0])
    _, a, k = fit(b)
    found = {"a": a, "b": b, "k": k}

    def true(content) -> bool:
        name, sign, bound = formulas(content)[0].split()
        if sign not in ("<", ">"):
            raise ValueError(f"unknown claim: {sign!r}")
        return found[name] < float(bound) if sign == "<" else found[name] > float(bound)

    return _option(q, true)


def _lichen_growth(q) -> Fraction:
    """s33: the line's growth is added up year by year."""
    slope, start, first, last = says(
        q,
        "A line of best fit for the width \\(y\\), in millimeters, of a patch of lichen \\(x\\) "
        "years after a rock is exposed has equation \\(y = #x + #\\).",
        "According to this equation, by how many millimeters is the width predicted to grow from "
        "year # to year #?",
    )
    return sum(
        (
            (start + slope * (year + 1)) - (start + slope * year)
            for year in range(int(first), int(last))
        ),
        Fraction(0),
    )


def _overtakes(q) -> Fraction:
    """s29: both games are run forward week by week."""
    numbers = says(
        q,
        "The table shows weekly downloads of two games. Game A gains the same number each week, "
        "and Game B is multiplied by the same number each week.",
        "Week | Game A | Game B / # | # | # / # | # | # / # | # | # / # | # | #",
        "If both patterns go on, what is the number of the first week in which Game B has more "
        "downloads than Game A?",
    )
    weeks, a, b = numbers[::3], numbers[1::3], numbers[2::3]
    steps = {y - x for x, y in zip(a, a[1:], strict=False)}
    factors = {y / x for x, y in zip(b, b[1:], strict=False)}
    if weeks != [0, 1, 2, 3] or len(steps) != 1 or len(factors) != 1:
        raise ValueError("other patterns")
    (step,), (factor,) = steps, factors
    week, first, second = 0, a[0], b[0]
    while second <= first and week < 1000:
        week, first, second = week + 1, first + step, second * factor
    return Fraction(week)


def _curved(q) -> str:
    """s30: the shape of the points decides, not the line."""
    numbers = says(
        q,
        _cloud(9, "Speed (tens of km/h)", "Distance per liter (km)"),
        "Which statement best describes how well the line models the data?",
    )
    points, _, _ = _through(numbers, 9)
    values = [y for _, y in sorted(points)]
    bends = [a - 2 * b + c for a, b, c in zip(values, values[1:], values[2:], strict=False)]
    peak = values.index(max(values))
    if 0 < peak < len(values) - 1 and all(bend <= 0 for bend in bends):
        shape = "rise and then fall, so a curve that opens downward"
    else:
        raise ValueError("another shape")

    def true(content) -> bool:
        text = plain_text(content)
        if text.startswith("Poorly: the values "):
            return text == f"Poorly: the values {shape} fits better."
        if text not in (
            "Well: the line has some of the points above it and others below it.",
            "Well: the line is level, so it shows that speed has no effect on the distance.",
        ):
            raise ValueError(f"unknown statement: {text!r}")
        return False  # a line that misses a bend in the data does not model it well

    return _option(q, true)


def _percent_more(q) -> Fraction:
    """s31: the line at both counts, and the second as parts of the first."""
    numbers = says(
        q,
        _cloud(6, "Number of panels", "Energy (kilowatt-hours)"),
        "According to the line of best fit, by what percent is the predicted energy for # panels "
        "greater than for # panels?",
    )
    _, slope, start = _through(numbers[:-2], 6)
    more, fewer = numbers[-2:]
    return (start + slope * more) / (start + slope * fewer) * 100 - 100


CHECKS = {
    "s01": _predicted,
    "s02": _meaning,
    "s03": _fit,
    "s04": _above,
    "s05": _difference,
    "s06": _curve,
    "s07": _off_line,
    "s08": _sales,
    "s09": _association,
    "s10": _greatest_rise,
    "s11": _soap_claim,
    "s12": _nearest_equation,
    "s13": _bounce,
    "s14": _age_at,
    "s15": _far,
    "s16": _copied_wrong,
    "s17": _runs_out,
    "s18": _daily_fall,
    "s19": _boil_time,
    "s20": _sold_out,
    "s21": _largest_gap,
    "s22": _oil_line,
    "s23": _first_wrong,
    "s24": _cooling,
    "s25": _nearer,
    "s26": _undone,
    "s27": _factor_read,
    "s28": _tree_claim,
    "s29": _overtakes,
    "s30": _curved,
    "s31": _percent_more,
    "s32": _levels_off,
    "s33": _lichen_growth,
}

TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_kinds,
        solve_kinds,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_models,
        solve_models,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
