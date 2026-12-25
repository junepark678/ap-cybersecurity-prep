r"""Variants for Calculus BC, ``bc-u7-logistic``.

``t1`` types a number: the carrying capacity or a limit from an equation that does not print the
capacity (easy), where growth is fastest or how fast it is then (medium), the fastest growth that
is still to come, or the rate at a second size from the rate at a first (hard). ``t2`` chooses:
what happens in the long run, or which size grows fastest (easy), how a solution bends at the
start, or which start does what (medium), which of four numbers is asked for, or what the rate
does from then on (hard).

``draw`` works from the capacity and the rate constant. ``solve`` knows neither: it fits a
parabola to the printed right side and samples its sign, its vertex and its values along the way.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import typed, work
from apcy.trainer.templates.bc._u6 import by_level, options, two_by_two, unread, when_asked

SKILL = "bc-u7-logistic"
AUTHOR = "sonnet-5.6"

CAPACITY = "capacity-form"
HALF = "half-capacity"
REGION = "sign-region"

CAPACITY_ASKED = "What is the carrying capacity?"
LIMIT_ASKED = r"What is \(\lim_{t\to\infty} P(t)\)?"
FASTEST_ASKED = r"At what value of \(P\) is the population growing fastest?"
GREATEST_ASKED = "What is the greatest rate at which the population grows?"
AFTER_ASKED = r"What is the greatest rate of growth for \(t \ge 0\)?"
LONG_RUN = r"Which describes \(P\) as \(t\) increases from 0?"
FASTEST_OF = r"At which of these values of \(P\) is the population growing fastest?"
BEND = r"Which describes \(y\) at \(t = 0\)?"
STARTS = (
    r"From which of these starting values is \(P\) increasing at an increasing rate at \(t = 0\)?",
    r"From which of these starting values is \(P\) increasing at a decreasing rate at \(t = 0\)?",
    r"From which of these starting values is \(P\) decreasing at \(t = 0\)?",
    r"From which of these starting values does \(P\) stay the same?",
)
FOUR = (
    r"Which of these is \(\lim_{t\to\infty} P(t)\)?",
    r"Which of these is the value of \(P\) at which \(P\) grows fastest?",
    r"Which of these is the greatest value of \(\frac{dP}{dt}\)?",
    r"Which of these is the limit of \(\frac{1}{P}\cdot\frac{dP}{dt}\) as \(P\) approaches 0?",
)
AHEAD = r"Which describes \(\frac{dy}{dt}\) for \(t \ge 0\), for as long as the solution exists?"

_SIZES = (200, 400, 500, 800, 1000, 2000, 2500, 4000, 5000)
_RATES = (
    Fraction(1, 5),
    Fraction(2, 5),
    Fraction(1, 2),
    Fraction(3, 5),
    Fraction(4, 5),
    Fraction(6, 5),
    Fraction(3, 2),
    Fraction(2),
)


def _dec(value: Fraction) -> str:
    """A number as the decimal a test would print."""
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    if Fraction(text) != value:
        raise Reject("no short decimal")
    return text


def _model(rng: Random) -> tuple:
    """(capacity, rate constant)."""
    return rng.choice(_SIZES), rng.choice(_RATES)


def _hidden(rng: Random, size: int, rate: Fraction, letter: str = "P") -> str:
    """The equation in a form that does not print the capacity."""
    one, two = _dec(rate), _dec(rate / size)
    top = rf"\frac{{d{letter}}}{{dt}}"
    if rng.random() < 0.5:
        return rf"{top} = {one}{letter} - {two}{letter}^{{2}}"
    return rf"{top} = {letter}\left({one} - {two}{letter}\right)"


def _shown(rng: Random, size: int, rate: Fraction, letter: str = "P") -> str:
    """Any of the three forms."""
    if rng.random() < 0.34:
        top = rf"\frac{{d{letter}}}{{dt}}"
        return rf"{top} = {_dec(rate)}{letter}\left(1 - \frac{{{letter}}}{{{size}}}\right)"
    return _hidden(rng, size, rate, letter)


def _about(tex: str, question: str, start=None) -> list:
    given = "" if start is None else rf" Its size at \(t = 0\) is \(P(0) = {start}\)."
    return [
        paragraph(rf"A population \(P\) changes at the rate below, with \(t\) in years.{given}"),
        math(tex, display=True),
        paragraph(question),
    ]


def _typed(stem: list, key, mistakes: list, words: str, line: str, identity: str) -> Draft:
    """A typed number with a short decimal that the question does not print."""
    key = Fraction(key)
    text = _dec(key)
    unread(key, " ".join(plain_text([block]) for block in stem), mistakes)
    draft = typed(stem, key, mistakes, work(words, line), identity=identity)
    return replace(draft, answer=replace(draft.answer, accept=text))


# -- t1 ---------------------------------------------------------------------


def _capacity(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _hidden(rng, size, rate)
    wrong = [
        (Fraction(size, 2), "This is where growth is fastest. Growth stops at twice that.", HALF),
        (
            Fraction(1, size),
            "This is b over a. The right side is zero where P is a over b.",
            CAPACITY,
        ),
        (rate / size, "This is a coefficient. Set the whole right side to zero.", CAPACITY),
    ]
    return _typed(
        _about(tex, CAPACITY_ASKED),
        size,
        wrong,
        "The capacity is the positive size at which the rate is zero.",
        rf"{_dec(rate)} - {_dec(rate / size)}P = 0 \Rightarrow P = {size}",
        f"{tex} capacity",
    )


def _limit(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _hidden(rng, size, rate)
    start = Fraction(size, 20) * rng.choice((1, 3, 6, 14, 16, 24, 30))
    wrong = [
        (Fraction(size, 2), "Growth is fastest here, and goes on past it.", HALF),
        (Fraction(0), "The population does not die out from a positive start.", REGION),
        (rate / size, "This is a coefficient. Set the whole right side to zero.", CAPACITY),
        (start, "The rate is not zero at the start, so the population moves.", REGION),
    ]
    stem = _about(tex, LIMIT_ASKED, start)
    return _typed(
        stem,
        size,
        wrong,
        "From any positive start the population tends to the capacity.",
        rf"{_dec(rate)} - {_dec(rate / size)}P = 0 \Rightarrow P = {size}",
        f"{tex} limit {start}",
    )


def _fastest(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _hidden(rng, size, rate)
    wrong = [
        (size, "Growth has stopped there. It is fastest halfway to it.", HALF),
        (rate / 2, "The top of the parabola is at a over 2b. This leaves out b.", CAPACITY),
        (rate * size / 4, "This is the greatest rate itself. The question asks for P.", HALF),
    ]
    return _typed(
        _about(tex, FASTEST_ASKED),
        Fraction(size, 2),
        wrong,
        "The right side is a downward parabola in P, so its vertex is the fastest.",
        rf"P = \frac{{{_dec(rate)}}}{{2 \cdot {_dec(rate / size)}}} = {size // 2}",
        f"{tex} fastest",
    )


def _greatest(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _shown(rng, size, rate)
    wrong = [
        (Fraction(size, 2), "This is the size at which growth is fastest, not the rate.", HALF),
        (rate * size / 2, "At half the capacity the second factor is one half too.", HALF),
        (rate, "This is a coefficient. Put half the capacity into the whole right side.", CAPACITY),
        (size, "This is the capacity, where the rate is zero.", CAPACITY),
    ]
    return _typed(
        _about(tex, GREATEST_ASKED),
        rate * size / 4,
        wrong,
        "Put half the capacity into the right side.",
        rf"{_dec(rate)} \cdot {size // 2} \cdot \frac{{1}}{{2}} = {_dec(rate * size / 4)}",
        f"{tex} greatest",
    )


def _greatest_after(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _shown(rng, size, rate)
    start = Fraction(size, 20) * rng.choice((2, 4, 5, 12, 14, 15, 16))
    top = max(start, Fraction(size, 2))
    key = rate * top * (1 - top / size)
    if 2 * start > size:
        wrong = [
            (
                rate * size / 4,
                "The population is past half the capacity and only grows, so it "
                "never has this rate after t = 0.",
                HALF,
            ),
            (top, "This is a size of the population, not a rate.", CAPACITY),
            (rate * start, "The second factor slows the growth.", CAPACITY),
        ]
    else:
        wrong = [
            (
                rate * start * (1 - start / size),
                "This is the rate at the start. It rises until P is half the capacity.",
                HALF,
            ),
            (Fraction(size, 2), "This is the size at which growth is fastest, not the rate.", HALF),
            (rate * size / 2, "At half the capacity the second factor is one half too.", CAPACITY),
        ]
    return _typed(
        _about(tex, AFTER_ASKED, start),
        key,
        wrong,
        "Find which sizes the population still passes through.",
        rf"\text{{at }} P = {top}: \quad {_dec(rate)} \cdot {top} \cdot "
        rf"\left(1 - \frac{{{top}}}{{{size}}}\right) = {_dec(key)}",
        f"{tex} after {start}",
    )


def _from_rate(rng: Random) -> Draft:
    size = rng.choice((200, 300, 400, 500, 600, 800, 1000, 1200))
    first, second = (Fraction(size * n, 10) for n in rng.sample((1, 2, 3, 4, 6, 7, 8, 9), 2))
    pace = rng.choice((8, 9, 12, 16, 18, 24, 27, 32, 36, 48, 54, 64, 72))
    here, there = first * (size - first), second * (size - second)
    if here == there:
        raise Reject("the same rate at both")
    stem = [
        paragraph(
            rf"A population grows logistically with carrying capacity {size}. When it is "
            rf"{first}, it grows at {pace} per year."
        ),
        paragraph(rf"How fast is it growing, per year, when it is {second}?"),
    ]
    wrong = [
        (
            pace * second / first,
            "The rate is not in proportion to P alone: the room left counts too.",
            CAPACITY,
        ),
        (
            pace * (size - second) / (size - first),
            "The rate is not in proportion to the room left alone: the size counts too.",
            CAPACITY,
        ),
        (Fraction(pace), "The rate changes with the size of the population.", HALF),
        (
            pace * there / here * size,
            "This finds k for P(1 - P/M) and then uses it with P(M - P). Keep to one form.",
            CAPACITY,
        ),
    ]
    return _typed(
        stem,
        pace * there / here,
        wrong,
        "The rate is in proportion to P times the room left.",
        rf"{pace} \cdot \frac{{{second}({size} - {second})}}{{{first}({size} - {first})}} = "
        rf"{_dec(pace * there / here)}",
        f"{size} {first} {pace} {second}",
    )


T1 = {
    "easy": (_capacity, _limit),
    "medium": (_fastest, _greatest),
    "hard": (_greatest_after, _from_rate),
}


# -- t2 easy ----------------------------------------------------------------


def _behaviour(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _shown(rng, size, rate)
    above = rng.random() < 0.5
    share = rng.choice((22, 26, 30, 34) if above else (2, 4, 7, 13, 15, 18))
    start = Fraction(size, 20) * share
    other = size * rng.choice((Fraction(1, 2), Fraction(2)))

    def said(way: str, end) -> str:
        return rf"\(P\) {way} toward {end}."

    way, turned = ("decreases", "increases") if above else ("increases", "decreases")
    key, wrong = two_by_two(
        said,
        (way, turned, "Look at the sign of the right side at the start.", REGION),
        (size, other, "The population levels off where the right side is zero.", CAPACITY),
    )
    return options(
        _about(tex, LONG_RUN, start),
        key,
        wrong,
        "The sign of the rate gives the direction, and its zero the end.",
        [paragraph("Find where the right side is zero and its sign at the start."), paragraph(key)],
        identity=f"{tex} long run {start}",
        words=True,
    )


def _compare_rates(rng: Random) -> Draft:
    below = rng.randrange(4)  # how many options are smaller than the key: drawn first
    for _ in range(200):
        size, rate = _model(rng)
        step, half = Fraction(size, 20), Fraction(size, 2)
        key = half + step * rng.choice((-3, -2, -1, 1, 2, 3))
        reach = abs(key - half)
        lower = [half - step * n for n in range(1, 10)]
        upper = [half + step * n for n in range(1, 10)]
        lower = [v for v in lower if v < key and abs(v - half) > reach]
        upper = [v for v in upper if v > key and abs(v - half) > reach]
        if len(lower) < below or len(upper) < 3 - below:
            continue
        others = sorted(rng.sample(lower, below)) + sorted(rng.sample(upper, 3 - below))
        # Values of one length, so that a short one does not stand out as small.
        if len({len(str(value)) for value in (key, *others)}) == 1:
            break
    else:
        raise Reject("no four values of one length")
    tex = _shown(rng, size, rate)
    wrong = [
        (
            rf"P = {value}",
            "Its rate is smaller: compare how far each is from half the capacity.",
            HALF,
        )
        for value in others
    ]
    return options(
        [math(tex, display=True), paragraph(FASTEST_OF)],
        rf"P = {key}",
        wrong,
        "The nearest to half the capacity has the greatest rate.",
        work("The right side is a parabola with its top at half the capacity.", rf"P = {key}"),
        identity=f"{tex} {key} {others}",
    )


# -- t2 medium --------------------------------------------------------------


def _bend(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _shown(rng, size, rate, "y")
    region = rng.randrange(4)
    share = rng.choice(((-10, -6, -4, -2), (2, 4, 6, 8), (12, 14, 16, 18), (22, 26, 30))[region])
    start = Fraction(size, 20) * share
    words = (
        ("decreasing", "concave down"),
        ("increasing", "concave up"),
        ("increasing", "concave down"),
        ("decreasing", "concave up"),
    )
    rows = [rf"\(y\) is {way} and {bend} at \(t = 0\)." for way, bend in words]
    wrong = [
        (row, "Take the sign of the rate, then how the rate changes as y moves.", REGION)
        for n, row in enumerate(rows)
        if n != region
    ]
    stem = [
        paragraph(rf"The function \(y\) satisfies the equation below, with \(y(0) = {start}\)."),
        math(tex, display=True),
        paragraph(BEND),
    ]
    return options(
        stem,
        rows[region],
        wrong,
        "The rate gives the direction; the rate of the rate gives the bend.",
        [
            paragraph("The second derivative is the slope of the right side times the rate."),
            paragraph(rows[region]),
        ],
        identity=f"{tex} bend {start}",
        words=True,
    )


def _which_start(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _hidden(rng, size, rate)
    step = Fraction(size, 20)
    values = [
        step * rng.choice((2, 3, 4, 6, 8)),
        step * rng.choice((12, 14, 16, 17, 18)),
        step * rng.choice((22, 24, 28, 30, 36)),
        Fraction(size),
    ]
    asked = rng.randrange(4)
    happens = (
        "Below half the capacity the population rises, and its rate is still growing.",
        "Between half the capacity and the capacity it rises, but its rate is falling.",
        "Above the capacity the population falls.",
        "At the capacity the rate is zero, so the population stays.",
    )
    wrong = [
        (_dec(value), happens[n], CAPACITY if n == 3 else REGION)
        for n, value in enumerate(values)
        if n != asked
    ]
    why = happens[asked]
    key = _dec(values[asked])
    return options(
        [math(tex, display=True), paragraph(STARTS[asked])],
        key,
        wrong,
        why,
        work("Find the capacity and half of it.", rf"P(0) = {key}"),
        identity=f"{tex} {asked} {values}",
    )


# -- t2 hard ----------------------------------------------------------------


def _four_asked(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _hidden(rng, size, rate)
    values = [Fraction(size), Fraction(size, 2), rate * size / 4, rate]
    if len(set(values)) != 4:
        raise Reject("two of them alike")
    asked = rng.randrange(4)
    why = (
        "The limit of P is where the right side is zero.",
        "Growth is fastest at half the capacity, a value of P.",
        "The greatest rate is the right side at half the capacity.",
        "Divide by P and let P go to 0.",
    )
    names = (
        "the capacity, the limit of P",
        "the size at which growth is fastest",
        "the greatest rate of growth",
        "the relative rate when P is small",
    )
    traps = (CAPACITY, HALF, HALF, CAPACITY)
    wrong = [
        (_dec(value), f"This is {names[n]}. {why[asked]}", traps[n])
        for n, value in enumerate(values)
        if n != asked
    ]
    key = _dec(values[asked])
    return options(
        [math(tex, display=True), paragraph(FOUR[asked])],
        key,
        wrong,
        why[asked],
        work(why[asked], key),
        identity=f"{tex} four {asked}",
    )


def _ahead(rng: Random) -> Draft:
    size, rate = _model(rng)
    tex = _shown(rng, size, rate, "y")
    region = rng.randrange(4)
    share = rng.choice(((-10, -6, -4, -2), (2, 4, 6, 8), (12, 14, 16, 18), (22, 26, 30))[region])
    start = Fraction(size, 20) * share
    rows = [
        r"It is negative and keeps falling.",
        r"It is positive, rises, then falls.",
        r"It is positive and keeps falling.",
        r"It is negative and keeps rising.",
    ]
    wrong = [
        (row, "Follow y from its start and see which sizes it passes through.", REGION)
        for n, row in enumerate(rows)
        if n != region
    ]
    stem = [
        paragraph(rf"The function \(y\) satisfies the equation below, with \(y(0) = {start}\)."),
        math(tex, display=True),
        paragraph(AHEAD),
    ]
    return options(
        stem,
        rows[region],
        wrong,
        "The rate rises as y nears half the capacity and falls as y leaves it.",
        [
            paragraph("The solution moves toward or away from the zeros of the right side."),
            paragraph(rows[region]),
        ],
        identity=f"{tex} ahead {start}",
        words=True,
    )


T2 = {
    "easy": (_behaviour, _compare_rates),
    "medium": (_bend, _which_start),
    "hard": (_four_asked, _ahead),
}


def draw_value(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_choice(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------


def _parabola(tex: str) -> tuple[Callable, mpmath.mpf, mpmath.mpf]:
    """(the right side, a, b) with the right side a*u - b*u^2, checked at further points."""
    expr = mathread.read_ode(tex)
    (name,) = expr.variables

    def rate(u):
        return expr(**{name: u})

    zero, one, two = rate(0), rate(1), rate(2)
    b = -(two - 2 * one + zero) / 2
    a = one - zero + b
    if abs(zero) > 1e-20 or b <= 0 or abs(rate(7) - (7 * a - 49 * b)) > mpmath.mpf("1e-12"):
        raise ValueError("not a logistic right side")
    return rate, a, b


def _displayed(q: Printed) -> str:
    """The one formula on its own line."""
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _round(value) -> mpmath.mpf:
    return mpmath.nint(value * 10**7) / 10**7


def _numbers(text: str) -> list:
    return [mpmath.mpf(found) for found in re.findall(r"-?\d+(?:\.\d+)?", text)]


def _start_of(q: Printed):
    said = re.search(r"\((?:0)\) = (-?\d+(?:\.\d+)?)", plain_text(q.stem[:1]))
    return mpmath.mpf(said[1]) if said else None


def solve_value_form(q: Printed):
    question = plain_text(q.stem[-1:])
    with mpmath.workdps(40):
        asked = re.fullmatch(r"How fast is it growing, per year, when it is (\d+)\?", question)
        if asked:
            said = re.fullmatch(
                r"A population grows logistically with carrying capacity (\d+)\. When it is "
                r"(\d+), it grows at (\d+) per year\.",
                plain_text(q.stem[:1]),
            )
            size, first, pace = map(mpmath.mpf, said.groups())
            constant = mpmath.findroot(lambda k: k * first * (size - first) - pace, 0.01)
            then = mpmath.mpf(asked[1])
            return _round(constant * then * (size - then))
        tex = _displayed(q)
        rate, a, b = _parabola(tex)
        capacity, start = a / b, _start_of(q)
        if question == CAPACITY_ASKED:
            return _round(capacity)
        if question == FASTEST_ASKED:
            return _round(capacity / 2)
        if question == GREATEST_ASKED:
            return _round(rate(capacity / 2))
        if start is None or start <= 0:
            raise ValueError("a question this does not know")
        if question == LIMIT_ASKED:
            return _round(capacity)
        if question == AFTER_ASKED and start < capacity:
            # The population climbs from the start toward the capacity: the best size on the way.
            return _round(rate(min(max(capacity / 2, start), capacity)))
    raise ValueError("a question this does not know")


def _path(rate: Callable, a, b, start) -> list:
    """The rate at sizes that the solution passes through, in the order it does."""
    capacity = a / b
    if start < 0:
        sizes = [start - capacity * n / 50 for n in range(60)]
    else:
        sizes = [start + (capacity - start) * n / 200 for n in range(200)]
    return [rate(u) for u in sizes]


def solve_choice_form(q: Printed) -> list[str]:
    question = plain_text(q.stem[-1:])
    tex = _displayed(q)
    with mpmath.workdps(40):
        rate, a, b = _parabola(tex)
        capacity, start = a / b, _start_of(q)
        texts = {name: plain_text(content) for name, content in q.options}
        right = []
        if question == LONG_RUN:
            way = "increases" if rate(start) > 0 else "decreases"
            for name, text in texts.items():
                said = re.fullmatch(r"\\\(P\\\) (increases|decreases) toward (\d+)\.", text)
                if said[1] == way and abs(mpmath.mpf(said[2]) - capacity) < 1e-9:
                    right.append(name)
        elif question == FASTEST_OF:
            found = {name: rate(_numbers(text)[-1]) for name, text in texts.items()}
            right = [name for name, value in found.items() if value == max(found.values())]
        elif question in (BEND, AHEAD):
            if question == BEND:
                first = rate(start)
                second = mathread.derivative(rate, start) * first
                way = "increasing" if first > 0 else "decreasing"
                bend = "concave up" if second > 0 else "concave down"
                truth = rf"\(y\) is {way} and {bend} at \(t = 0\)."
            else:
                values = _path(rate, a, b, start)
                steps = [later - now for now, later in zip(values, values[1:])]
                if values[0] < 0 and all(step < 0 for step in steps):
                    truth = "It is negative and keeps falling."
                elif values[0] < 0 and all(step > 0 for step in steps):
                    truth = "It is negative and keeps rising."
                elif all(step < 0 for step in steps):
                    truth = "It is positive and keeps falling."
                elif steps[0] > 0 and steps[-1] < 0:
                    truth = "It is positive, rises, then falls."
                else:
                    raise ValueError("a course this cannot name")
            right = [name for name, text in texts.items() if text == truth]
        elif question in STARTS:
            kind = STARTS.index(question)

            def does(u) -> bool:
                first = rate(u)
                second = mathread.derivative(rate, u) * first
                if kind == 3:
                    return abs(first) < mpmath.mpf("1e-9")
                if kind == 2:
                    return first < -mpmath.mpf("1e-9")
                return first > mpmath.mpf("1e-9") and (second > 0) == (kind == 0)

            right = [name for name, text in texts.items() if does(_numbers(text)[-1])]
        elif question in FOUR:
            truth = (capacity, capacity / 2, rate(capacity / 2), a)[FOUR.index(question)]
            right = [
                name
                for name, text in texts.items()
                if abs(_numbers(text)[-1] - truth) < mpmath.mpf("1e-9")
            ]
        else:
            raise ValueError("a question this does not know")
    if len(right) != 1:
        raise ValueError("not one right option")
    return right


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_value,
        solve=solve_value_form,
        est_seconds={"easy": 50, "medium": 70, "hard": 120},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_choice,
        solve=solve_choice_form,
        est_seconds={"easy": 60, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
]


def _from_table(q) -> mpmath.mpf:
    """The parabola through the table, whose other zero is the capacity."""
    (table,) = [block for block in q.stem if block["type"] == "table"]
    sizes, rates = (
        [int(re.search(r"\d+", cell)[0]) for cell in row[1:]]
        for row in (table["columns"], table["rows"][0])
    )
    a, b = mpmath.lu_solve(
        mpmath.matrix([[u, -u * u] for u in sizes[:2]]), mpmath.matrix(rates[:2])
    )
    if any(abs(a * u - b * u * u - r) > mpmath.mpf("1e-9") for u, r in zip(sizes, rates)):
        raise ValueError("the table is not one parabola through 0")
    return _round(a / b)


def _rate_in_the_end(q) -> str:
    said = re.fullmatch(
        r"A population satisfies \\\((.*)\\\) with \\\(P\(0\) = (\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    rate, a, b = _parabola(said[1])
    # Steps of the equation itself until the size settles, then its rate there.
    size = mpmath.mpf(said[2])
    for _ in range(4000):
        size += rate(size) / 4
    (name,) = [
        name
        for name, content in q.options.items()
        if abs(mpmath.mpf(content[0]["tex"]) - rate(size)) < mpmath.mpf("1e-9")
    ]
    return name


def _inflects(q) -> str:
    """The option that holds at exactly the starts whose solution passes the top of the parabola."""
    said = re.fullmatch(
        r"The function \\\(y\\\) satisfies \\\(\\frac\{dy\}\{dt\} = y\((\d+) - y\)\\\)\.",
        plain_text(q.stem[:1]),
    )
    size = int(said[1])
    means = {
        "0 < y(0) < 3": lambda y: 0 < y < 3,
        "0 < y(0) < 6": lambda y: 0 < y < 6,
        "3 < y(0) < 6": lambda y: 3 < y < 6,
        "y(0) > 3": lambda y: y > 3,
    }

    def passes(start) -> bool:
        # Whether the sign of y'' = (M - 2y) y' changes along the way from the start.
        value, signs = mpmath.mpf(start), set()
        for _ in range(1500):
            speed = value * (size - value)
            bend = (size - 2 * value) * speed
            if abs(bend) > mpmath.mpf("1e-6"):
                signs.add(bend > 0)
            value += speed / 200
            if abs(value) > 10 * size:
                break
        return len(signs) == 2

    samples = [mpmath.mpf(n) / 4 for n in range(-12, 41) if n not in (0, 4 * size)]
    truths = [passes(start) for start in samples]
    (name,) = [
        name
        for name, content in q.options.items()
        if [means[content[0]["tex"]](start) for start in samples] == truths
    ]
    return name


def _constant_from_top(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"A population grows by \\\(\\frac\{dP\}\{dt\} = kP\\left\(1 - "
        r"\\frac\{P\}\{(\d+)\}\\right\)\\\)\. "
        r"At its fastest it grows by (\d+) per week\.",
        plain_text(q.stem[:1]),
    )
    size, top = map(mpmath.mpf, said.groups())

    def greatest(k):
        return max(k * u * (1 - u / size) for u in (size * n / 400 for n in range(401)))

    return _round(mpmath.findroot(lambda k: greatest(k) - top, mpmath.mpf("0.3")))


CHECKS = {
    "s02": when_asked("What is the carrying capacity?", _from_table),
    "s03": when_asked(r"What is \(\lim_{t\to\infty} \frac{dP}{dt}\)?", _rate_in_the_end),
    "s04": when_asked(
        r"Which describes all values of \(y(0)\) for which the graph of \(y\) has a point of "
        r"inflection at some \(t > 0\)?",
        _inflects,
    ),
    "s05": when_asked(r"What is \(k\)?", _constant_from_top),
}
