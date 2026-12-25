"""Average and instantaneous rates of change: the templates of ``bc-u2-average-vs-instant``.

An average rate is solved from the printed values: the change over the printed interval divided by
its width. An instantaneous rate comes from a numeric derivative of the printed formula, and an
estimate from a table takes the nearest entries on both sides of the time. A choice among
expressions in an unnamed f is solved with a particular f written in.

``_exceeds`` is marked hard and is medium: it asks for two rates and their difference, which is
more steps and no harder idea. The other family of its level is the hard one.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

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
from apcy.trainer.templates.bc._shared import (
    decimal,
    drawn,
    frac,
    graph_value,
    match,
    nonzero,
    operand,
    poly,
    segments,
    tidy,
    typed,
    unprinted,
    work,
)

SKILL = "bc-u2-average-vs-instant"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

NOT_DIVIDED = "change-not-divided"
VALUES = "values-averaged"
INSTANT = "average-for-instant"
INTERVAL = "wrong-interval"

# Quantities: (what, the printed name, unit of the quantity, unit of time). One for each form, so
# that no story comes twice and a solver reads few sentences.
TANK = ("The amount of water in a tank", "V", "liters", "minute")
OVEN = ("The temperature of an oven", "T", "degrees", "minute")
SHIP = ("The distance of a cargo ship from its port", "D", "kilometers", "hour")
MUSEUM = ("The number of visitors inside a museum", "N", "visitors", "hour")
AVERAGE_Q = r"What is the average rate of change of \(f\) on the interval \([{}, {}]\)?"
TABLE_INTRO = r"The table gives {} at several times \(t\), in {}s, where \({}(t)\) is in {}."
TABLE_AVERAGE = (
    r"What is the average rate of change of \({}\) from \(t = {}\) to \(t = {}\), in {} per {}?"
)
TABLE_ESTIMATE = (
    r"Use the two times in the table nearest to \(t = {}\), one on each side, to estimate "
    r"\({}'({})\), in {} per {}."
)
INSTANT_Q = r"What is the instantaneous rate of change of \(f\) at \(x = {}\)?"
EXCEEDS = (
    r"What is the instantaneous rate of change of \(f\) at \(x = {}\) minus its average rate "
    r"of change on \([{}, {}]\)?"
)
TWO_PARTS = (
    r"The function \(f\) has average rate of change \({}\) on \([{}, {}]\) and average rate of "
    r"change \({}\) on \([{}, {}]\)."
)
WHOLE_Q = r"What is its average rate of change on \([{}, {}]\)?"


# -- t1 -----------------------------------------------------------------------


def _curve(rng: Random) -> tuple:
    """(printed formula, f, f', the slip of the derivative's argument) for a simple formula."""
    kind = rng.choice(("square", "cube", "recip"))
    if kind == "square":
        p, q, r = rng.choice((1, 2, 3, -1, -2)), nonzero(rng, -7, 7), nonzero(rng, -9, 9)
        return (
            poly(p, q, r),
            lambda x: p * x * x + q * x + r,
            lambda x: 2 * p * x + q,
        )
    if kind == "cube":
        p, q = rng.choice((1, 2, -1)), nonzero(rng, -7, 7)
        return (
            mathwrite.polynomial({3: p, 1: q}),
            lambda x: p * x**3 + q * x,
            lambda x: 3 * p * x * x + q,
        )
    k = rng.choice((6, 12, 24, 30, 60))
    return frac(str(k), "x"), lambda x: Fraction(k) / x, lambda x: -Fraction(k) / (x * x)


def _interval(rng: Random) -> tuple[int, int]:
    a = rng.randint(1, 5)
    return a, a + rng.choice((2, 3, 4, 5))


def _average_formula(rng: Random) -> Draft:
    tex, f, df = _curve(rng)
    a, b = _interval(rng)
    change = Fraction(f(b) - f(a))
    key = change / (b - a)
    mistakes = [
        (change, "The change is not yet a rate: divide by the width of the interval.", NOT_DIVIDED),
        (Fraction(f(a) + f(b), 2), "That averages the two values, not the change.", VALUES),
        (
            Fraction(df(a) + df(b), 2),
            "Averaging the rates at the ends is not the average rate.",
            INSTANT,
        ),
        (Fraction(df(b)), "That is the instantaneous rate at the right end.", INSTANT),
    ]
    return typed(
        [math(rf"f(x) = {tidy(tex)}", display=True), AVERAGE_Q.format(a, b)],
        key,
        mistakes,
        work(
            "Divide the change of the function by the change of x.",
            rf"\frac{{f({b}) - f({a})}}{{{b} - {a}}} = {mathwrite.number(key)}",
        ),
    )


def _records(rng: Random) -> tuple[list, list]:
    """Times with unequal gaps and whole values that rise and fall."""
    times = [rng.choice((0, 1, 2))]
    for gap in rng.sample((1, 2, 3, 4, 5), 4):
        times.append(times[-1] + gap)
    values = [rng.randint(20, 60)]
    for before, after in zip(times, times[1:]):
        step = (after - before) * rng.choice((-3, -2, -1, 1, 2, 3, 4)) + rng.choice((0, 0, 1, -1))
        values.append(values[-1] + step)
    return times, values


def _sheet(name: str, times: list, values: list) -> dict:
    return table(["t", f"{name}(t)"], [[str(t), str(v)] for t, v in zip(times, values)])


def _average_table(rng: Random) -> Draft:
    what, name, unit, per = TANK
    times, values = _records(rng)
    i = rng.choice((0, 1, 2))
    j = i + rng.choice((2, 3) if i < 2 else (2,))
    j = min(j, 4)
    a, b = times[i], times[j]
    change = values[j] - values[i]
    key = Fraction(change, b - a)
    steps = [Fraction(values[n + 1] - values[n], times[n + 1] - times[n]) for n in range(i, j)]
    mistakes = [
        (Fraction(change), "That is the change. Divide it by the time it took.", NOT_DIVIDED),
        (
            sum(steps) / len(steps),
            "Parts of unequal length do not count equally: use the two ends only.",
            VALUES,
        ),
        (Fraction(change, j - i), "Divide by the time, not by the number of rows.", INTERVAL),
        (
            Fraction(sum(values[i : j + 1]), j - i + 1),
            "That averages the values, not their change.",
            VALUES,
        ),
    ]
    return typed(
        [
            TABLE_INTRO.format(what.lower(), per, name, unit),
            _sheet(name, times, values),
            TABLE_AVERAGE.format(name, a, b, unit, per),
        ],
        key,
        mistakes,
        work(
            "Only the values at the two ends of the interval count.",
            rf"\frac{{{values[j]} - {operand(values[i])}}}{{{b} - {a}}} = {mathwrite.number(key)}",
        ),
    )


def _instant(rng: Random) -> Draft:
    tex, f, df = _curve(rng)
    a = rng.randint(2, 6)
    key = Fraction(df(a))
    mistakes = [
        (Fraction(f(a) - f(1), a - 1), "That is an average rate, from 1 to the point.", INSTANT),
        (Fraction(f(a), a), "Dividing the value by x gives no rate of change here.", INSTANT),
        (Fraction(f(a)), "That is the value of the function, not its rate of change.", VALUES),
        (Fraction(f(a + 1) - f(a)), "That is the average rate over the next unit.", INSTANT),
    ]
    return typed(
        [math(rf"f(x) = {tidy(tex)}", display=True), INSTANT_Q.format(a)],
        key,
        mistakes,
        work(
            "An instantaneous rate is the derivative at the point.",
            rf"f'({a}) = {mathwrite.number(key)}",
        ),
    )


def _estimate(rng: Random) -> Draft:
    what, name, unit, per = OVEN
    times, values = _records(rng)
    i = rng.choice((1, 2))
    gap = times[i + 1] - times[i]
    if gap < 2:
        raise Reject("no time inside the step")
    c = times[i] + rng.randint(1, gap - 1)
    key = Fraction(values[i + 1] - values[i], gap)
    wide = Fraction(values[i + 1] - values[i - 1], times[i + 1] - times[i - 1])
    before = Fraction(values[i] - values[i - 1], times[i] - times[i - 1])
    mistakes = [
        (
            Fraction(values[i + 1] - values[i]),
            "Divide the change by the time between the two entries.",
            NOT_DIVIDED,
        ),
        (wide, "Those are not the nearest times on the two sides.", INTERVAL),
        (before, "That interval lies entirely on one side of the time.", INTERVAL),
        (
            Fraction(values[i + 1] + values[i], 2),
            "That estimates the value at the time, not its rate.",
            VALUES,
        ),
    ]
    return typed(
        [
            TABLE_INTRO.format(what.lower(), per, name, unit),
            _sheet(name, times, values),
            TABLE_ESTIMATE.format(c, name, c, unit, per),
        ],
        key,
        mistakes,
        work(
            "Take the average rate over the smallest interval in the table around the time.",
            rf"\frac{{{values[i + 1]} - {operand(values[i])}}}{{{times[i + 1]} - {times[i]}}} = "
            rf"{mathwrite.number(key)}",
        ),
    )


def _two_parts(rng: Random) -> Draft:
    a = rng.choice((0, 1, 2))
    first, second = rng.sample((1, 2, 3, 4, 5, 6), 2)
    c, b = a + first, a + first + second
    r1, r2 = nonzero(rng, -8, 9), nonzero(rng, -8, 9)
    if r1 == r2:
        raise Reject("one rate")
    total = r1 * first + r2 * second
    key = Fraction(total, b - a)
    mistakes = [
        (
            Fraction(r1 + r2, 2),
            "The two intervals have different widths, so they do not count equally.",
            VALUES,
        ),
        (
            Fraction(r1 * second + r2 * first, b - a),
            "Each rate is weighted by its own width.",
            INTERVAL,
        ),
        (Fraction(total), "That is the whole change. Divide by the whole width.", NOT_DIVIDED),
        (Fraction(r1 + r2), "Rates on neighboring intervals do not add.", VALUES),
    ]
    stem = [TWO_PARTS.format(r1, a, c, r2, c, b), WHOLE_Q.format(a, b)]
    return typed(
        stem,
        key,
        mistakes,
        work(
            "Turn each rate back into a change, add the changes, and divide by the whole width.",
            rf"\frac{{({r1})({first}) + ({r2})({second})}}{{{b - a}}} = {mathwrite.number(key)}",
        ),
    )


def _exceeds(rng: Random) -> Draft:
    tex, f, df = _curve(rng)
    a, b = _interval(rng)
    average = Fraction(f(b) - f(a)) / (b - a)
    key = Fraction(df(b)) - average
    if key == 0:
        raise Reject("equal rates")
    mistakes = [
        (
            Fraction(df(b)),
            "That is the instantaneous rate alone; subtract the average rate.",
            INSTANT,
        ),
        (average, "That is the average rate alone.", INSTANT),
        (-key, "The order of the subtraction is the other way.", INTERVAL),
        (
            Fraction(df(b)) - Fraction(f(b) - f(a)),
            "The average rate is the change divided by the width.",
            NOT_DIVIDED,
        ),
        (Fraction(df(b) - df(a)), "That compares two instantaneous rates.", INSTANT),
    ]
    return typed(
        [math(rf"f(x) = {tidy(tex)}", display=True), EXCEEDS.format(b, a, b)],
        key,
        mistakes,
        work(
            "Find both rates, then subtract.",
            rf"f'({b}) - \frac{{f({b}) - f({a})}}{{{b - a}}} = {mathwrite.number(key)}",
        ),
    )


# -- t2 -----------------------------------------------------------------------

WHICH_EXPRESSION = r"Which expression gives the average rate of change of \(f\) on \([{}, {}]\)?"
DIFFERENTIABLE = r"The function \(f\) is differentiable for all real \(x\)."
MEANS = r"Which of these says what happened, on average, from \(t = {}\) to \(t = {}\)?"
READINGS = r"{} is \({}\) {} at \(t = {}\) and \({}\) {} at \(t = {}\), with \(t\) in {}s."
BOTH_RATES = (
    r"Which of these gives the average rate of change of \(f\) on \([{}, {}]\) and its "
    r"instantaneous rate of change at \(x = {}\)?"
)
WINNERS = (
    r"On \([{}, {}]\), which function has the greater average rate of change, and at \(x = {}\), "
    r"which has the greater instantaneous rate of change?"
)
H_FORM = (
    r"Which expression equals the average rate of change of \(f\) on \([{}, {} + h]\), "
    r"for \(h > 0\)?"
)
GREATEST = r"Over which of these intervals is the average rate of change of \({}\) greatest?"


def _square(first: tuple, second: tuple, show, why: str) -> Choices:
    """Four options from two decisions, each ``(right, wrong, feedback, trap)``."""
    options = []
    for i, one in enumerate(first[:2]):
        for j, other in enumerate(second[:2]):
            said, traps = [], []
            for wrong, decision in ((i, first), (j, second)):
                if wrong:
                    said.append(decision[2])
                    traps.append(decision[3])
            options.append(
                Option(show(one, other), " ".join(said) or why, not said, (traps or [None])[0])
            )
    if len({str(option.content) for option in options}) != 4:
        raise Reject("two options alike")
    return Choices(tuple(options))


def _expression(rng: Random) -> Draft:
    a = rng.randint(-5, 6)
    b = a + rng.choice((3, 4, 5, 6, 7))  # not 2, the number of values

    def show(sign: str, bottom: int) -> dict:
        return math(rf"\frac{{f({b}) {sign} f({a})}}{{{bottom}}}")

    why = r"An average rate is the change of \(f\) divided by the width of the interval."
    answer = _square(
        ("-", "+", "A change is a difference of the two values, not their sum.", VALUES),
        (b - a, 2, "Divide by the width of the interval, not by the number of values.", INTERVAL),
        show,
        why,
    )
    return Draft(
        stem=[paragraph(DIFFERENTIABLE), paragraph(WHICH_EXPRESSION.format(a, b))],
        answer=answer,
        explanation=work(why, rf"\frac{{f({b}) - f({a})}}{{{b - a}}}"),
        identity=f"{a} {b}",
    )


def _means(rng: Random) -> Draft:
    what, name, unit, per = SHIP
    a = rng.randint(0, 6)
    gap = rng.choice((2, 3, 4, 5, 6))
    rate = rng.randint(11, 19)
    up = rng.random() < 0.5
    first = rng.randint(20, 40) + (0 if up else rate * gap)
    second = first + (rate * gap if up else -rate * gap)
    change = rate * gap

    # The wrong amount is larger or smaller than the rate, at random, and as long in print.
    other = Fraction(change, a + gap)
    if rng.random() < 0.5:
        slip = (str(change), "That is the whole change, not the change per unit of time.")
    elif a and other.denominator == 1 and other >= 10:
        slip = (str(other), "Divide by the time that passed, not by the later time.")
    else:
        raise Reject("no slip of the right length")
    if len(slip[0]) != len(str(rate)):
        raise Reject("the length would tell")

    def show(direction: str, amount: str) -> dict:
        return paragraph(f"It {direction} by {amount} {unit} per {per}.")

    right, wrong = ("rose", "fell") if up else ("fell", "rose")
    why = f"The change, {change} {unit}, is spread over {gap} {per}s."
    answer = _square(
        (right, wrong, "Compare the later reading with the earlier one.", INTERVAL),
        (str(rate), *slip, NOT_DIVIDED),
        show,
        why,
    )
    return Draft(
        stem=[
            paragraph(READINGS.format(what, first, unit, a, second, unit, a + gap, per)),
            paragraph(MEANS.format(a, a + gap)),
        ],
        answer=answer,
        explanation=work(why, rf"\frac{{{second} - {first}}}{{{gap}}}"),
        identity=f"{what} {first} {second} {a} {gap}",
    )


def _both_rates(rng: Random) -> Draft:
    p, q = rng.choice((1, 2, 3, -1)), nonzero(rng, -6, 6)
    a, b = _interval(rng)
    average = p * (a + b) + q
    instant = 2 * p * b + q
    wrong_average = rng.choice(
        (
            p * (b * b - a * a) + q * (b - a),  # not divided
            p * b + q * (b > 0),  # f(b) over b
        )
    )
    wrong_instant = rng.choice((p * b * b + q * b, p * b + q))
    if average == instant or wrong_average == average or wrong_instant == instant:
        raise Reject("alike")

    def show(one: int, other: int) -> dict:
        return paragraph(rf"Average: \({one}\). At \(x = {b}\): \({other}\).")

    why = "The average rate uses the two ends; the instantaneous rate is the derivative."
    answer = _square(
        (
            average,
            wrong_average,
            "An average rate is the change divided by the width.",
            NOT_DIVIDED,
        ),
        (instant, wrong_instant, "The instantaneous rate is the derivative at the point.", INSTANT),
        show,
        why,
    )
    formula = poly(p, q, 0)
    return Draft(
        stem=[
            math(rf"f(x) = {tidy(formula)}", display=True),
            paragraph(BOTH_RATES.format(a, b, b)),
        ],
        answer=answer,
        explanation=work(
            why,
            rf"\frac{{f({b}) - f({a})}}{{{b - a}}} = {average}, \qquad f'({b}) = {instant}",
        ),
        identity=formula + f"{a} {b}",
    )


def _winners(rng: Random) -> Draft:
    """Two curves: who leads on average, and who leads at the end."""
    a = rng.choice((0, 1, 2))
    b = a + rng.choice((2, 3, 4))
    n = rng.choice((0, 1, 2))
    r = rng.choice((1, 2, 3))
    s = nonzero(rng, -5, 5)
    # The answer first, so that each of the four is the key equally often. A curve that bends up
    # is steeper at the end than on average, so it cannot lead on average and trail at the end:
    # that answer takes a curve that bends down.
    on_average, at_end = rng.choice("fg"), rng.choice("fg")
    if (on_average, at_end) == ("g", "f"):
        r = -r
    low, high = sorted((r * (a + b) + s, 2 * r * b + s))
    if on_average != at_end:
        if high - low < 2:
            raise Reject("no room between the two rates")
        m = rng.randint(low + 1, high - 1)
    elif on_average == "f":
        m = high + rng.randint(1, 6)
    else:
        m = low - rng.randint(1, 6)
    if not m:
        raise Reject("a level line")
    average = {"f": m, "g": r * (a + b) + s}
    instant = {"f": m, "g": 2 * r * b + s}
    if on_average != max(average, key=average.get) or at_end != max(instant, key=instant.get):
        raise AssertionError("the line does not give the answer drawn")

    def other(name: str) -> str:
        return "g" if name == "f" else "f"

    def show(one: str, two: str) -> dict:
        return paragraph(rf"On average: \({one}\). At \(x = {b}\): \({two}\).")

    why = "Compare the average rates, then compare the derivatives at the end."
    answer = _square(
        (
            on_average,
            other(on_average),
            "Compare the change of each function over the interval.",
            INTERVAL,
        ),
        (at_end, other(at_end), f"Compare the derivatives at x = {b}.", INSTANT),
        show,
        why,
    )
    line = mathwrite.linear(m, n)
    curve = poly(r, s, 0)
    return Draft(
        stem=[
            math(rf"f(x) = {line}, \qquad g(x) = {tidy(curve)}", display=True),
            paragraph(WINNERS.format(a, b, b)),
        ],
        answer=answer,
        explanation=work(
            why,
            rf"\text{{average: }} {average['f']} \text{{ and }} {average['g']}; "
            rf"\quad \text{{at }} x = {b}: {instant['f']} \text{{ and }} {instant['g']}",
        ),
        identity=f"{line} {curve} {a} {b}",
    )


def _h_form(rng: Random) -> Draft:
    a = rng.randint(2, 6)
    if rng.random() < 0.5:
        p, q = rng.choice((2, 3, 4, 5, -2, -3)), nonzero(rng, -9, 9)
        formula = mathwrite.polynomial({2: p, 1: q})
        constant = 2 * p * a + q
        if constant == 0:
            raise Reject("no constant term")
        wrong = rng.choice((p * a + q, p * a * a + q * a))
        if wrong == constant or wrong == 0:
            raise Reject("alike")

        def build(c: int, step: int) -> str:
            return f"{c} {'+' if step > 0 else '-'} {mathwrite.term(abs(step), 'h')}"

        answer = _square(
            (constant, wrong, r"The terms without \(h\) after dividing are \(f'(a)\).", INTERVAL),
            (p, 2 * p, r"Dividing \(h^{2}\) by \(h\) leaves one \(h\).", INSTANT),
            lambda c, step: math(tidy(build(c, step))),
            "Expand, subtract, and divide by h.",
        )
        key = build(constant, p)
    else:
        k = rng.choice((2, 3, 4, 6, 8, 12))
        down = rng.choice((-1, 1))  # the sign of the rate
        formula = ("-" if down > 0 else "") + frac(str(k), "x")

        def build(sign: int, bottom: str) -> str:
            return ("-" if sign < 0 else "") + frac(str(k), bottom)

        factored = rf"{a}({a} + h)"
        answer = _square(
            (
                down,
                -down,
                r"Check the sign: see whether \(f\) rises or falls.",
                INTERVAL,
            ),
            (factored, rf"{a}^{{2}} + h", rf"\({factored} = {a}^{{2}} + {a}h\).", INSTANT),
            lambda sign, bottom: math(build(sign, bottom)),
            "Put the two fractions over one bottom, then divide by h.",
        )
        key = build(down, factored)
    return Draft(
        stem=[math(rf"f(x) = {tidy(formula)}", display=True), paragraph(H_FORM.format(a, a))],
        answer=answer,
        explanation=work(
            "Write the change over h and simplify before anything else.",
            rf"\frac{{f({a} + h) - f({a})}}{{h}} = {key}",
        ),
        identity=formula + str(a),
    )


def _greatest(rng: Random) -> Draft:
    what, name, unit, per = MUSEUM
    times = [0]
    for gap in rng.sample((1, 2, 3, 4, 6), 4):
        times.append(times[-1] + gap)
    rates = rng.sample((1, 2, 3, 4, 5, 6, 7), 4)
    values = [rng.randint(10, 30)]
    for n, rate in enumerate(rates):
        values.append(values[-1] + rate * (times[n + 1] - times[n]))
    changes = [values[n + 1] - values[n] for n in range(4)]
    best = max(range(4), key=rates.__getitem__)
    biggest = max(range(4), key=changes.__getitem__)
    if best == biggest and rng.random() < 0.8:
        raise Reject("the biggest change is also the fastest")
    options = []
    for n in range(4):
        said = (
            "The average rate is greatest where the change per unit of time is greatest."
            if n == best
            else "Its change is large, but it takes longer: divide by the time."
            if n == biggest
            else f"Its average rate is {rates[n]}, which is not the greatest."
        )
        options.append(
            Option(
                paragraph(rf"From \(t = {times[n]}\) to \(t = {times[n + 1]}\)"),
                said,
                n == best,
                None if n == best else NOT_DIVIDED,
            )
        )
    return Draft(
        stem=[
            paragraph(TABLE_INTRO.format(what.lower(), per, name, unit)),
            _sheet(name, times, values),
            paragraph(GREATEST.format(name)),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "Divide each change by its own time.",
            r", \quad ".join(
                rf"\frac{{{changes[n]}}}{{{times[n + 1] - times[n]}}} = {rates[n]}"
                for n in range(4)
            ),
        ),
        identity=str(values) + str(times),
    )


# -- solvers ------------------------------------------------------------------


def _read_table(block: dict) -> tuple[list, list]:
    rows = [(int(t), int(v)) for t, v in block["rows"]]
    return [t for t, _ in rows], [v for _, v in rows]


def _formula(tex: str):
    expr = mathread.read_expr(match(r"[fg]\(x\) = (.*)", tex)[1])
    return lambda x: expr(x=x)


def _rate(f, a, b):
    return (f(mpmath.mpf(b)) - f(mpmath.mpf(a))) / (b - a)


def _as_fraction(value) -> mpmath.mpf:
    found = Fraction(float(value)).limit_denominator(10000)
    return mpmath.mpf(found.numerator) / found.denominator


def _solve_t1(q: Printed) -> mpmath.mpf:
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(mathread.DPS):
        found = re.fullmatch(
            r"What is the average rate of change of \\\(f\\\) on the interval "
            r"\\\(\[(\d+), (\d+)\]\\\)\?",
            question,
        )
        if found:
            f = _formula(formulas([q.stem[0]])[0])
            return _rate(f, int(found[1]), int(found[2]))
        found = re.fullmatch(
            r"What is the instantaneous rate of change of \\\(f\\\) at \\\(x = (\d+)\\\)\?",
            question,
        )
        if found:
            f = _formula(formulas([q.stem[0]])[0])
            return _as_fraction(mpmath.diff(f, int(found[1])))
        found = re.fullmatch(
            r"What is the instantaneous rate of change of \\\(f\\\) at \\\(x = (\d+)\\\) "
            r"minus its average rate of change on \\\(\[(\d+), \1\]\\\)\?",
            question,
        )
        if found:
            f = _formula(formulas([q.stem[0]])[0])
            a, b = int(found[2]), int(found[1])
            return _as_fraction(mpmath.diff(f, b) - _rate(f, a, b))
        found = re.fullmatch(
            r"What is its average rate of change on \\\(\[(\d+), (\d+)\]\\\)\?", question
        )
        if found:
            parts = match(
                r"The function \\\(f\\\) has average rate of change \\\((-?\d+)\\\) on "
                r"\\\(\[(\d+), (\d+)\]\\\) and average rate of change \\\((-?\d+)\\\) on "
                r"\\\(\[\3, (\d+)\]\\\)\.",
                plain_text([q.stem[0]]),
            )
            r1, a, c, r2, b = map(int, parts.groups())
            if (a, b) != (int(found[1]), int(found[2])):
                raise ValueError("another interval")
            return mpmath.mpf(r1 * (c - a) + r2 * (b - c)) / (b - a)
        match(
            r"The table gives .* at several times \\\(t\\\), in \w+, where .*\.",
            plain_text([q.stem[0]]),
        )
        times, values = _read_table(q.stem[1])
        found = re.fullmatch(
            r"What is the average rate of change of \\\(\w\\\) from \\\(t = (\d+)\\\) to "
            r"\\\(t = (\d+)\\\), in .*\?",
            question,
        )
        if found:
            i, j = times.index(int(found[1])), times.index(int(found[2]))
            return mpmath.mpf(values[j] - values[i]) / (times[j] - times[i])
        found = match(
            r"Use the two times in the table nearest to \\\(t = (\d+)\\\), one on each side, to "
            r"estimate \\\(\w'\(\1\)\\\), in .*\.",
            question,
        )
        c = int(found[1])
        if c in times:
            raise ValueError("a time in the table")
        i = max(n for n, t in enumerate(times) if t < c)
        return mpmath.mpf(values[i + 1] - values[i]) / (times[i + 1] - times[i])


def _solve_t2(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(mathread.DPS):
        found = re.fullmatch(
            r"Which expression gives the average rate of change of \\\(f\\\) on "
            r"\\\(\[(-?\d+), (-?\d+)\]\\\)\?",
            question,
        )
        if found:
            a, b = int(found[1]), int(found[2])

            def f(x):  # no symmetry and not 0 at 0, so no two expressions agree by chance
                return mpmath.sin(x) + mpmath.mpf(x) ** 3 / 7 + mpmath.exp(mpmath.mpf(x) / 5)

            def df(x):
                return mpmath.diff(f, x)

            truth = _rate(f, a, b)
            right = []
            for identifier, content in q.options:
                (block,) = content
                if mathread.close(_written(block["tex"], f, df), truth):
                    right.append(identifier)
            return right
        found = re.fullmatch(
            r"Which of these says what happened, on average, from \\\(t = (\d+)\\\) to "
            r"\\\(t = (\d+)\\\)\?",
            question,
        )
        if found:
            story = match(
                r"(.*) is \\\((\d+)\\\) (\w+) at \\\(t = (\d+)\\\) and \\\((\d+)\\\) \3 at "
                r"\\\(t = (\d+)\\\), with \\\(t\\\) in (\w+)s\.",
                plain_text([q.stem[0]]),
            )
            _, first, unit, a, second, b, per = story.groups()
            if (a, b) != found.groups():
                raise ValueError("another interval")
            first, second, a, b = int(first), int(second), int(a), int(b)
            word = "rose" if second > first else "fell"
            wanted = (
                f"It {word} by {decimal(Fraction(abs(second - first), b - a))} {unit} per {per}."
            )
            return [i for i, content in q.options if plain_text(content) == wanted]
        found = re.fullmatch(
            r"Which of these gives the average rate of change of \\\(f\\\) on "
            r"\\\(\[(\d+), (\d+)\]\\\) and its instantaneous rate of change at "
            r"\\\(x = \2\\\)\?",
            question,
        )
        if found:
            a, b = int(found[1]), int(found[2])
            f = _formula(formulas([q.stem[0]])[0])
            truth = (_rate(f, a, b), mpmath.diff(f, b))
            right = []
            for identifier, content in q.options:
                said = match(
                    rf"Average: \\\((-?\d+)\\\)\. At \\\(x = {b}\\\): \\\((-?\d+)\\\)\.",
                    plain_text(content),
                )
                if all(mathread.close(int(x), y) for x, y in zip(said.groups(), truth)):
                    right.append(identifier)
            return right
        found = re.fullmatch(
            r"On \\\(\[(\d+), (\d+)\]\\\), which function has the greater average rate of "
            r"change, and at \\\(x = \2\\\), which has the greater instantaneous rate of change\?",
            question,
        )
        if found:
            a, b = int(found[1]), int(found[2])
            both = formulas([q.stem[0]])[0].split(r", \qquad ")
            f, g = (_formula(tex) for tex in both)
            on_average = "f" if _rate(f, a, b) > _rate(g, a, b) else "g"
            at_end = "f" if mpmath.diff(f, b) > mpmath.diff(g, b) else "g"
            wanted = rf"On average: \({on_average}\). At \(x = {b}\): \({at_end}\)."
            return [i for i, content in q.options if plain_text(content) == wanted]
        found = re.fullmatch(
            r"Which expression equals the average rate of change of \\\(f\\\) on "
            r"\\\(\[(\d+), \1 \+ h\]\\\), for \\\(h > 0\\\)\?",
            question,
        )
        if found:
            a = int(found[1])
            f = _formula(formulas([q.stem[0]])[0])
            right = []
            for identifier, content in q.options:
                (block,) = content
                expr = mathread.read_expr(block["tex"])
                if all(
                    mathread.close(
                        expr(h=mpmath.mpf(h)), (f(a + mpmath.mpf(h)) - f(a)) / mpmath.mpf(h)
                    )
                    for h in ("0.5", "2", "3.5")
                ):
                    right.append(identifier)
            return right
        match(
            r"Over which of these intervals is the average rate of change of \\\(\w\\\) greatest\?",
            question,
        )
        times, values = _read_table(q.stem[1])
        right = {}
        for identifier, content in q.options:
            said = match(r"From \\\(t = (\d+)\\\) to \\\(t = (\d+)\\\)", plain_text(content))
            i, j = (times.index(int(n)) for n in said.groups())
            right[identifier] = Fraction(values[j] - values[i], times[j] - times[i])
        top = max(right.values())
        return [identifier for identifier, rate in right.items() if rate == top]


def _written(tex: str, f, df) -> mpmath.mpf:
    """A printed expression in f(n) and f'(n), with a particular f."""
    text = re.sub(r"f'\((-?\d+)\)", lambda m: rf"D_{{{m[1]}}}", tex)
    text = re.sub(r"f\((-?\d+)\)", lambda m: rf"F_{{{m[1]}}}", text)
    found = match(r"\\frac\{([FD])_\{(-?\d+)\} ([+-]) ([FD])_\{(-?\d+)\}\}\{(\d+)\}", text)
    first, i, sign, second, j, bottom = found.groups()
    value = {"F": f, "D": df}
    one, two = value[first](int(i)), value[second](int(j))
    return (one + two if sign == "+" else one - two) / int(bottom)


FAMILIES = {
    "t1": {
        "easy": (_average_formula, _average_table),
        "medium": (_instant, _estimate),
        "hard": (_two_parts, _exceeds),
    },
    "t2": {
        "easy": (_expression, _means),
        "medium": (_both_rates, _winners),
        "hard": (_h_form, _greatest),
    },
}


def _draw_t1(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t1"][level]], rng, level)


def _draw_t2(rng: Random, level: str) -> Draft:
    return drawn(FAMILIES["t2"][level], rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_t1,
        _solve_t1,
        est_seconds={"easy": 45, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 40, "medium": 60, "hard": 80},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _s01(q) -> str:
    match(
        r"For which number \\\(b\\\), with \\\(0 < b \\le 6\\\), is the average rate of change of "
        r"\\\(f\\\) on \\\(\[0, b\]\\\) greatest\?",
        plain_text([q.stem[-1]]),
    )
    pieces = segments(q.stem[0]["long_description"])
    start = graph_value(pieces, 0)
    rates = {
        Fraction(n, 20): (graph_value(pieces, Fraction(n, 20)) - start) / Fraction(n, 20)
        for n in range(1, 121)
    }
    top = max(rates.values())
    (best,) = [b for b, rate in rates.items() if rate == top]
    return str(best)


def _s03(q) -> str:
    found = match(
        r"For \\\(f\(x\) = x\^\{2\}\\\), the average rate of change on \\\(\[1, b\]\\\) equals "
        r"the instantaneous rate of change at \\\(x = (\d+)\\\)\.",
        plain_text([q.stem[0]]),
    )
    match(r"What is \\\(b\\\)\?", plain_text([q.stem[-1]]))
    with mpmath.workdps(mathread.DPS):
        rate = mpmath.diff(lambda x: x**2, int(found[1]))
        root = mpmath.findroot(lambda b: (b**2 - 1) / (b - 1) - rate, 10)
    return str(int(mpmath.nint(root)))


def _s04(q) -> str:
    found = match(
        r"The function \\\(f\\\) has \\\(f\((\d+)\) = (\d+)\\\), and its average rate of change "
        r"on \\\(\[\1, (\d+)\]\\\) is \\\((-?\d+)\\\)\.",
        plain_text([q.stem[0]]),
    )
    a, value, b, rate = map(int, found.groups())
    match(rf"What is \\\(f\({b}\)\\\)\?", plain_text([q.stem[-1]]))
    return str(value + rate * (b - a))


CHECKS = {"s01": _s01, "s03": _s03, "s04": _s04}
