r"""Variants for Calculus BC, ``bc-u7-exponential-model``.

``t1`` chooses an expression, always from the answers to four related questions on the same
numbers: the rate constant or the formula from two values (easy), the time to reach a value or
what is left after a time from a half-life (medium), cooling toward the temperature around, or a
model that levels off (hard). ``t2`` types a number: after whole half-lives or doublings (easy),
two or three equal periods on (medium), the start from two later values, or two periods on when
the change is proportional to the distance from a level (hard).

``draw`` works with ratios. ``solve`` finds the rate constant numerically from the two facts in
the printed question and then evaluates the model.
"""

from __future__ import annotations

import re
from dataclasses import replace
from fractions import Fraction
from math import log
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
from apcy.trainer.templates.bc._u6 import by_level, options, unread, when_asked

SKILL = "bc-u7-exponential-model"
AUTHOR = "sonnet-5.6"

RATIO = "wrong-ratio"
SCALE = "time-scale"
LEVEL = "ignored-level"
LINEAR = "linear-growth"

K_ASKED = r"Which is the constant \(k\) in \(\frac{dN}{dt} = kN\)?"
FORMULA_ASKED = r"Which gives \(N\) at time \(t\)?"
TIME_ASKED = r"Which is the number of days until \(y = %d\)?"
LEFT_ASKED = r"Which is the mass, in milligrams, after %d days?"
COOL_ASKED = "Which is the number of minutes from the start until it reads %d degrees?"
MODEL_ASKED = r"Which is \(y\) at time \(t\)?"


def _ratio(value: Fraction) -> str:
    """A positive ratio as it stands after ``\\ln``."""
    if value.denominator == 1:
        return str(value.numerator)
    return rf"\left(\frac{{{value.numerator}}}{{{value.denominator}}}\right)"


def _four(rng: Random, cases: list, why: str, trap: str, note: str) -> Draft:
    """``cases`` holds four (stem blocks, answer, what the answer fits): one stem is shown, and
    the other three answers are the wrong options."""
    at = rng.randrange(4)
    stem, key, _ = cases[at]
    wrong = [
        (answer, f"That fits {fits}. {why}", trap)
        for n, (_, answer, fits) in enumerate(cases)
        if n != at
    ]
    return options(
        stem,
        key,
        wrong,
        note,
        [paragraph(note), math(key, display=True)],
        identity=f"{plain_text(stem)} {sorted(case[1] for case in cases)}",
    )


def _two_values(rng: Random) -> tuple:
    """(T, the four pairs of values at 0 and at T): up and down between one start and two ends."""
    base = rng.choice((100, 200, 300, 400, 500, 600, 800, 900))
    first, second = rng.sample(
        (Fraction(3, 2), Fraction(2), Fraction(5, 2), Fraction(3), Fraction(4), Fraction(5)), 2
    )
    one, two = base * first, base * second
    if one.denominator != 1 or two.denominator != 1:
        raise Reject("a whole number of cells")
    span = rng.choice((3, 4, 5, 6, 8, 10, 12))
    pairs = [(base, int(one)), (int(one), base), (base, int(two)), (int(two), base)]
    return span, pairs


def _cells(start: int, end: int, span: int, question: str) -> list:
    return [
        paragraph(
            rf"The number \(N\) of cells in a dish changes at a rate proportional to \(N\). It "
            rf"is {start} at \(t = 0\) and {end} at \(t = {span}\), with \(t\) in hours."
        ),
        paragraph(question),
    ]


def _rate_from(rng: Random) -> Draft:
    span, pairs = _two_values(rng)
    cases = [
        (
            _cells(a, b, span, K_ASKED),
            rf"\frac{{\ln {_ratio(Fraction(b, a))}}}{{{span}}}",
            f"{a} cells at the start and {b} later",
        )
        for a, b in pairs
    ]
    note = "From N = N(0) e^(kt), k is the natural log of the later value over the first, per hour."
    return _four(rng, cases, "Set up N(0) e^(kT) with the values as printed.", RATIO, note)


def _formula_from(rng: Random) -> Draft:
    span, pairs = _two_values(rng)
    cases = [
        (
            _cells(a, b, span, FORMULA_ASKED),
            rf"{a}\left({_plain(Fraction(b, a))}\right)^{{t/{span}}}",
            f"{a} cells at the start and {b} later",
        )
        for a, b in pairs
    ]
    note = "Start from the value at 0 and multiply by the whole ratio once in every span."
    return _four(rng, cases, "Check the values at t = 0 and at the later time.", RATIO, note)


def _plain(value: Fraction) -> str:
    """A ratio inside brackets that are already there."""
    if value.denominator == 1:
        return str(value.numerator)
    return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


# -- t1 medium --------------------------------------------------------------


def _time_to(rng: Random) -> Draft:
    start = rng.choice((10, 20, 30, 40, 50, 60))
    first, second = rng.sample((3, 4, 5, 6, 8, 12), 2)
    one, two = rng.sample((2, 3, 4, 5, 6, 8), 2)
    if len({round(log(t) / p, 9) for t in (first, second) for p in (one, two)}) != 4:
        raise Reject("two of the times are one number")
    cases = []
    for pace in (one, two):
        for times in (first, second):
            stem = [
                paragraph(
                    rf"A quantity satisfies \(\frac{{dy}}{{dt}} = {_hundredth(pace)}y\) with "
                    rf"\(y(0) = {start}\), where \(t\) is in days."
                ),
                paragraph(TIME_ASKED % (start * times)),
            ]
            fits = f"a rate of {_hundredth(pace)} and a target of {start * times}"
            cases.append((stem, rf"\frac{{\ln {times}}}{{{_hundredth(pace)}}}", fits))
    note = "Solve y(0) e^(kt) = the target: divide by the start, take the log, divide by k."
    return _four(rng, cases, "Divide the target by the start, then by the rate.", SCALE, note)


def _hundredth(n: int) -> str:
    return f"{n / 100:g}"


def _power(top: int, bottom: int) -> str:
    value = Fraction(top, bottom)
    if value == 1:
        raise Reject("one half-life exactly")
    return str(value.numerator) if value.denominator == 1 else _plain(value)


def _left_after(rng: Random) -> Draft:
    mass = rng.choice((40, 60, 80, 120, 200, 240, 300))
    first, second = rng.sample((3, 4, 5, 6, 8, 9, 10, 12, 15), 2)
    one, two = rng.sample((14, 16, 18, 20, 24, 30, 36, 40, 45), 2)
    if len({Fraction(t, h) for t in (one, two) for h in (first, second)}) != 4:
        raise Reject("two of the counts of half-lives are one number")
    cases = []
    for half in (first, second):
        for days in (one, two):
            stem = [
                paragraph(rf"A radioactive sample of {mass} mg has a half-life of {half} days."),
                paragraph(LEFT_ASKED % days),
            ]
            answer = rf"{mass}\left(\frac{{1}}{{2}}\right)^{{{_power(days, half)}}}"
            cases.append((stem, answer, f"a half-life of {half} days and a wait of {days} days"))
    note = "The mass is halved once for every half-life that fits into the time."
    return _four(rng, cases, "Count the half-lives: the time over the half-life.", SCALE, note)


# -- t1 hard ----------------------------------------------------------------


def _cooling(rng: Random) -> Draft:
    hot = rng.choice((80, 84, 90, 100))
    then = rng.choice((50, 52, 60, 68))
    low, lower = rng.sample((25, 28, 30, 35, 40, 44), 2)
    span = rng.choice((4, 5, 6, 8, 10, 12, 15))
    cases = []
    for around in (0, 20):
        for target in (low, lower):
            first = Fraction(then - around, hot - around)
            last = Fraction(target - around, hot - around)
            stem = [
                paragraph(
                    rf"A metal bar is left in a place held at {around} degrees. It cools at a "
                    rf"rate proportional to the difference between its temperature and {around} "
                    rf"degrees. It reads {hot} degrees at the start and {then} degrees after "
                    rf"{span} minutes."
                ),
                paragraph(COOL_ASKED % target),
            ]
            answer = rf"\frac{{{span}\ln {_ratio(last)}}}{{\ln {_ratio(first)}}}"
            fits = f"surroundings at {around} degrees and a reading of {target}"
            cases.append((stem, answer, fits))
    note = "The difference from the surroundings, not the temperature, decays exponentially."
    return _four(rng, cases, "Work with the differences from the surroundings.", LEVEL, note)


def _levels_off(rng: Random) -> Draft:
    level = rng.choice((20, 30, 40, 50, 60))
    one, two = rng.sample((2, 5, 8, 12, 70, 85, 90, 95), 2)
    k = rng.choice((2, 3, 4, 5, 6, 8))
    cases = []
    for start in (one, two):
        for toward in (True, False):
            change = rf"{level} - y" if toward else rf"y - {level}"
            gap = start - level
            joint = "+" if gap > 0 else "-"
            exponent = f"{'-' if toward else ''}{_hundredth(k)}t"
            stem = [
                paragraph(
                    rf"A quantity satisfies \(\frac{{dy}}{{dt}} = {_hundredth(k)}\left({change}"
                    rf"\right)\) with \(y(0) = {start}\)."
                ),
                paragraph(MODEL_ASKED),
            ]
            fits = rf"\(\frac{{dy}}{{dt}} = {_hundredth(k)}\left({change}\right)\) from {start}"
            cases.append((stem, rf"{level} {joint} {abs(gap)}e^{{{exponent}}}", fits))
    note = "The distance from the level is exponential: it shrinks or grows as the sign says."
    return _four(rng, cases, "Check the value at 0 and which way it moves.", LEVEL, note)


T1 = {
    "easy": (_rate_from, _formula_from),
    "medium": (_time_to, _left_after),
    "hard": (_cooling, _levels_off),
}


# -- t2 ---------------------------------------------------------------------


def _typed(text: str, question: str, key, mistakes: list, words: str, line: str) -> Draft:
    """A typed number with a short decimal that the question does not print."""
    key = Fraction(key)
    shown = f"{float(key):.6f}".rstrip("0").rstrip(".")
    if Fraction(shown) != key or abs(key) > 5000:
        raise Reject("an awkward value")
    stem = [paragraph(text), paragraph(question)]
    unread(key, f"{text} {question}", mistakes)
    draft = typed(stem, key, mistakes, work(words, line), identity=f"{text} {question}")
    return replace(draft, answer=replace(draft.answer, accept=shown))


def _halved(rng: Random) -> Draft:
    half, n = rng.choice((3, 4, 5, 6, 8, 12, 15, 20)), rng.randint(2, 5)
    left = rng.choice((3, 5, 7, 9, 11, 13, 15, 25))
    mass = left * 2**n
    wrong = [
        (Fraction(mass, 2 * n), "Halving n times divides by 2 to the n, not by 2n.", LINEAR),
        (Fraction(mass, n), "The amount is halved again and again, not shared out.", LINEAR),
        (left * 2, "Count the half-lives in the time once more.", SCALE),
        (mass - left, "This is what has decayed.", RATIO),
    ]
    return _typed(
        rf"A radioactive substance has a half-life of {half} years. A sample weighs {mass} "
        "grams.",
        f"How many grams of it remain after {half * n} years?",
        left,
        wrong,
        "Halve once for each half-life.",
        rf"{mass} \cdot \left(\frac{{1}}{{2}}\right)^{{{n}}} = {left}",
    )


def _doubled(rng: Random) -> Draft:
    double, n = rng.choice((2, 3, 4, 5, 6, 8)), rng.randint(3, 6)
    start = rng.choice((15, 20, 25, 30, 40, 50, 60, 75))
    key = start * 2**n
    wrong = [
        (start * 2 * n, "Each doubling multiplies the number that is there by 2.", LINEAR),
        (start * 2 ** (n - 1), "Count the doublings: the time over the doubling time.", SCALE),
        (start * n, "Doubling is not adding the start again.", LINEAR),
        (start * 2 ** (n + 1), "The starting number is not doubled at time 0.", SCALE),
    ]
    return _typed(
        rf"The number of bacteria in a culture doubles every {double} hours. There are {start} "
        "at the start.",
        f"How many are there after {double * n} hours?",
        key,
        wrong,
        "Double once for each doubling time.",
        rf"{start} \cdot 2^{{{n}}} = {key}",
    )


def _two_on(rng: Random, periods: int) -> Draft:
    ratio = rng.choice(
        (
            Fraction(3, 2),
            Fraction(5, 4),
            Fraction(6, 5),
            Fraction(1, 2),
            Fraction(4, 5),
            Fraction(3, 5),
            Fraction(3, 4),
            Fraction(5, 2),
        )
    )
    start = rng.choice((8, 16, 20, 40, 50, 64, 80, 100, 125, 200, 250, 500))
    span = rng.choice((2, 3, 4, 5, 6))
    then = start * ratio
    if then.denominator != 1:
        raise Reject("a whole second value")
    key = start * ratio**periods
    step = then - start
    early = (
        (then, "This is the value after one span only.", SCALE)
        if periods == 2
        else (then * ratio, "This is the value after two spans, not three.", SCALE)
    )
    wrong = [
        (
            start + periods * step,
            "Equal times multiply by the same factor, they do not add the same amount.",
            LINEAR,
        ),
        early,
        (then * periods, "Multiply by the ratio once for each span.", RATIO),
    ]
    return _typed(
        rf"A quantity changes at a rate proportional to its size. It is {start} at \(t = 0\) "
        rf"and {then} at \(t = {span}\).",
        rf"What is it at \(t = {span * periods}\)?",
        key,
        wrong,
        "Each span of the same length multiplies by the same ratio.",
        rf"{start} \cdot \left({_plain(ratio)}\right)^{{{periods}}} = {float(key):g}",
    )


def _twice(rng: Random) -> Draft:
    return _two_on(rng, 2)


def _thrice(rng: Random) -> Draft:
    return _two_on(rng, 3)


def _back(rng: Random) -> Draft:
    ratio = rng.choice(
        (
            Fraction(3, 2),
            Fraction(2),
            Fraction(5, 4),
            Fraction(1, 2),
            Fraction(4, 5),
            Fraction(2, 5),
            Fraction(3, 4),
            Fraction(5, 2),
            Fraction(3),
        )
    )
    start = rng.choice((16, 32, 40, 64, 80, 100, 160, 200, 250, 400, 500))
    span = rng.choice((2, 3, 4, 5, 6))
    one, two = start * ratio, start * ratio**2
    if one.denominator != 1 or two.denominator != 1:
        raise Reject("whole later values")
    wrong = [
        (2 * one - two, "Equal times multiply by the same factor, so go back by dividing.", LINEAR),
        (two / ratio**3, "Count the periods back to 0.", SCALE),
        (one * ratio, "Going back divides by the ratio.", RATIO),
    ]
    return _typed(
        rf"A quantity changes at a rate proportional to its size. It is {one} at "
        rf"\(t = {span}\) and {two} at \(t = {2 * span}\).",
        r"What was it at \(t = 0\)?",
        start,
        wrong,
        "Divide by the ratio of one span.",
        rf"{one} \div {_plain(ratio)} = {start}",
    )


def _toward(rng: Random) -> Draft:
    level = rng.choice((10, 20, 30, 40, 50, 60, 100))
    gap = rng.choice((16, 32, 40, 64, 80, 100)) * rng.choice((1, -1))
    ratio = rng.choice((Fraction(1, 2), Fraction(3, 4), Fraction(1, 4), Fraction(3, 2)))
    span = rng.choice((2, 3, 4, 5, 6))
    start, then = level + gap, level + gap * ratio
    if start <= 0 or then.denominator != 1 or then <= 0:
        raise Reject("positive whole values")
    key = level + gap * ratio**2
    wrong = [
        (
            Fraction(then * then, start),
            "The distance from the level is what changes by a factor, not y itself.",
            LEVEL,
        ),
        (2 * then - start, "The change in the second span is not the change in the first.", LINEAR),
        (gap * ratio**2, "This is the distance from the level. Add the level back.", LEVEL),
    ]
    return _typed(
        rf"A quantity satisfies \(\frac{{dy}}{{dt}} = k\left(y - {level}\right)\) for a "
        rf"constant \(k\), with \(y(0) = {start}\) and \(y({span}) = {then}\).",
        rf"What is \(y({2 * span})\)?",
        key,
        wrong,
        "The distance from the level is multiplied by the same factor in each span.",
        rf"{level} {'+' if gap > 0 else '-'} {abs(gap)} \cdot "
        rf"\left({_plain(ratio)}\right)^{{2}} = {key}",
    )


T2 = {
    "easy": (_halved, _doubled),
    "medium": (_twice, _thrice),
    "hard": (_back, _toward),
}


def draw_choice(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_value(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------


def _round(value) -> mpmath.mpf:
    return mpmath.nint(value * 10**7) / 10**7


def _rate(start, then, span, level=0):
    """k with level + (start - level) e^(k span) = then."""
    goal = mpmath.mpf(then - level) / (start - level)
    return mpmath.findroot(lambda k: mpmath.exp(k * span) - goal, mpmath.log(goal) / span * 1.1)


def _value_of(tex: str, **given):
    expr = mathread.read_expr(tex.replace("t/", "t / "))
    return expr(**{name: given[name] for name in expr.variables})


def _numbers(text: str) -> list:
    return [int(found) for found in re.findall(r"(?<![\w.])\d+", text)]


def solve_choice_form(q: Printed) -> list[str]:
    story, question = plain_text(q.stem[:1]), plain_text(q.stem[-1:])
    texts = {name: content[0]["tex"] for name, content in q.options}
    with mpmath.workdps(40):
        cells = re.fullmatch(
            r"The number \\\(N\\\) of cells in a dish changes at a rate proportional to "
            r"\\\(N\\\)\. It is (\d+) at \\\(t = 0\\\) and (\d+) at \\\(t = (\d+)\\\), with "
            r"\\\(t\\\) in hours\.",
            story,
        )
        if cells:
            start, then, span = map(int, cells.groups())
            k = _rate(start, then, span)
            if question == K_ASKED:
                right = [n for n, t in texts.items() if abs(_value_of(t) - k) < 1e-12]
            elif question == FORMULA_ASKED:
                at = [mpmath.mpf(n) / 3 for n in (0, 4, 11)]
                right = [
                    n
                    for n, t in texts.items()
                    if all(
                        abs(_value_of(t, t=x) - start * mpmath.exp(k * x)) < 1e-9 * start
                        for x in at
                    )
                ]
            else:
                raise ValueError("a question this does not know")
        elif found := re.fullmatch(
            r"A quantity satisfies \\\(\\frac\{dy\}\{dt\} = (\d+\.\d+)y\\\) with "
            r"\\\(y\(0\) = (\d+)\\\), where \\\(t\\\) is in days\.",
            story,
        ):
            asked = re.fullmatch(r"Which is the number of days until \\\(y = (\d+)\\\)\?", question)
            k, start = mpmath.mpf(found[1]), int(found[2])
            goal = int(asked[1])
            time = mpmath.findroot(
                lambda t: start * mpmath.exp(k * t) - goal, mpmath.log(goal / start) / k * 1.1
            )
            right = [n for n, t in texts.items() if abs(_value_of(t) - time) < 1e-9]
        elif found := re.fullmatch(
            r"A radioactive sample of (\d+) mg has a half-life of (\d+) days\.", story
        ):
            asked = re.fullmatch(r"Which is the mass, in milligrams, after (\d+) days\?", question)
            mass, half = int(found[1]), int(found[2])
            k = _rate(2, 1, half)
            left = mass * mpmath.exp(k * int(asked[1]))
            right = [n for n, t in texts.items() if abs(_value_of(t) - left) < 1e-9]
        elif found := re.fullmatch(
            r"A metal bar is left in a place held at (\d+) degrees\. It cools at a rate "
            r"proportional to the difference between its temperature and \1 degrees\. It reads "
            r"(\d+) degrees at the start and (\d+) degrees after (\d+) minutes\.",
            story,
        ):
            asked = re.fullmatch(
                r"Which is the number of minutes from the start until it reads (\d+) degrees\?",
                question,
            )
            around, start, then, span = map(int, found.groups())
            k = _rate(start, then, span, around)
            goal = mpmath.mpf(int(asked[1]) - around) / (start - around)
            time = mpmath.findroot(lambda t: mpmath.exp(k * t) - goal, mpmath.log(goal) / k * 1.1)
            right = [n for n, t in texts.items() if abs(_value_of(t) - time) < 1e-9]
        elif found := re.fullmatch(
            r"A quantity satisfies \\\(\\frac\{dy\}\{dt\} = (\d+\.\d+)\\left\((\d+ - y|y - \d+)"
            r"\\right\)\\\) with \\\(y\(0\) = (\d+)\\\)\.",
            story,
        ):
            if question != MODEL_ASKED:
                raise ValueError("a question this does not know")
            k, start = mpmath.mpf(found[1]), int(found[3])
            sides = found[2].split(" - ")
            level = int(sides[0] if sides[1] == "y" else sides[1])
            sign = -1 if sides[1] == "y" else 1
            right = []
            for name, text in texts.items():

                def y(t, text=text):
                    return _value_of(text, t=t)

                if abs(y(0) - start) < 1e-9 and all(
                    abs(mathread.derivative(y, t) - sign * k * (y(t) - level)) < 1e-9
                    for t in (1, 2, 5)
                ):
                    right.append(name)
        else:
            raise ValueError("a story this does not know")
    if len(right) != 1:
        raise ValueError("not one right option")
    return right


def solve_value_form(q: Printed):
    story, question = plain_text(q.stem[:1]), plain_text(q.stem[-1:])
    with mpmath.workdps(40):
        if found := re.fullmatch(
            r"A radioactive substance has a half-life of (\d+) years\. A sample weighs (\d+) "
            r"grams\.",
            story,
        ):
            asked = re.fullmatch(r"How many grams of it remain after (\d+) years\?", question)
            k = _rate(2, 1, int(found[1]))
            return _round(int(found[2]) * mpmath.exp(k * int(asked[1])))
        if found := re.fullmatch(
            r"The number of bacteria in a culture doubles every (\d+) hours\. There are (\d+) at "
            r"the start\.",
            story,
        ):
            asked = re.fullmatch(r"How many are there after (\d+) hours\?", question)
            k = _rate(1, 2, int(found[1]))
            return _round(int(found[2]) * mpmath.exp(k * int(asked[1])))
        if found := re.fullmatch(
            r"A quantity changes at a rate proportional to its size\. It is (\d+) at "
            r"\\\(t = (\d+)\\\) and (\d+) at \\\(t = (\d+)\\\)\.",
            story,
        ):
            one, first, two, second = map(int, found.groups())
            if question == r"What was it at \(t = 0\)?":
                goal = 0
            else:
                goal = int(re.fullmatch(r"What is it at \\\(t = (\d+)\\\)\?", question)[1])
            k = _rate(one, two, second - first)
            return _round(one * mpmath.exp(k * (goal - first)))
        if found := re.fullmatch(
            r"A quantity satisfies \\\(\\frac\{dy\}\{dt\} = k\\left\(y - (\d+)\\right\)\\\) for a "
            r"constant \\\(k\\\), with \\\(y\(0\) = (\d+)\\\) and \\\(y\((\d+)\) = (\d+)\\\)\.",
            story,
        ):
            asked = re.fullmatch(r"What is \\\(y\((\d+)\)\\\)\?", question)
            level, start, span, then = map(int, found.groups())
            k = _rate(start, then, span, level)
            return _round(level + (start - level) * mpmath.exp(k * int(asked[1])))
    raise ValueError("a question this does not know")


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_choice,
        solve=solve_choice_form,
        est_seconds={"easy": 60, "medium": 70, "hard": 120},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_value,
        solve=solve_value_form,
        est_seconds={"easy": 50, "medium": 80, "hard": 120},
        author=AUTHOR,
    ),
]


def _from_percent(q) -> str:
    said = re.fullmatch(
        r"A quantity \\\(y\\\) grows by (\d+) percent each year and satisfies "
        r"\\\(\\frac\{dy\}\{dt\} = ky\\\), with \\\(t\\\) in years\.",
        plain_text(q.stem[:1]),
    )
    k = _rate(100, 100 + int(said[1]), 1)
    (name,) = [
        name for name, content in q.options.items() if abs(_value_of(content[0]["tex"]) - k) < 1e-12
    ]
    return name


def _per_cell(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"Cells in a dish multiply at a rate proportional to their number\. When there are (\d+) "
        r"cells, the number is growing at (\d+) cells per hour\.",
        plain_text(q.stem[:1]),
    )
    cells, pace = map(mpmath.mpf, said.groups())
    return _round(mpmath.findroot(lambda k: k * cells - pace, 1))


def _fund_floor(q) -> mpmath.mpf:
    """The start from which the balance neither rises nor falls, found by following it."""
    said = re.fullmatch(
        r"A fund earns interest continuously at a rate of (\d+\.\d+) per year and pays out (\d+) "
        r"dollars per year, also continuously\. Its balance \\\(B\\\) satisfies .*",
        plain_text(q.stem[:1]),
    )
    interest, paid = mpmath.mpf(said[1]), mpmath.mpf(said[2])

    def after_ten_years(start):
        level = paid / interest
        return level + (start - level) * mpmath.exp(10 * interest)

    return _round(mpmath.findroot(lambda b: after_ten_years(b) - b, mpmath.mpf(1000)))


def _salt_level(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"The salt \\\(S\\\) in a tank, in grams, satisfies \\\((.*)\\\), where \\\(t\\\) is in "
        r"minutes\.",
        plain_text(q.stem[:1]),
    )
    rate = mathread.read_ode(said[1])
    return _round(mpmath.findroot(lambda s: rate(S=s), 1))


CHECKS = {
    "s02": when_asked(r"What is \(k\)?", _from_percent),
    "s03": when_asked(r"With \(t\) in hours, what is \(k\) in \(\frac{dN}{dt} = kN\)?", _per_cell),
    "s04": when_asked(
        "What is the least starting balance, in dollars, for which the balance never falls?",
        _fund_floor,
    ),
    "s05": when_asked(r"What value does \(S\) approach as \(t\) increases?", _salt_level),
}
