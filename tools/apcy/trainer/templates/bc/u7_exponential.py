r"""Variants for Calculus BC, ``bc-u7-exponential-model``.

``t1`` chooses an expression or types three decimals: the rate constant or the formula from two
values (easy), the time to reach a value, or what is left or grown after a time (medium), the time
to cool to a temperature, or a model that levels off (hard). A chosen set is closed: its four
stems differ in two things and print the same numbers, so every wrong option is one that a slip
in reading gives. ``t2`` types a number: after whole half-lives or doublings (easy), two or three
equal periods on (medium), the rate at the start from two later values, or two periods on when the
change is proportional to the distance from a level (hard).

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
from apcy.trainer.templates.bc import _deep as deep
from apcy.trainer.templates.bc._shared import decimal, typed, work
from apcy.trainer.templates.bc._u6 import by_level, options, read_graph, unread, when_asked

SKILL = "bc-u7-exponential-model"
AUTHOR = "sonnet-5.6"

RATIO = "wrong-ratio"
SCALE = "time-scale"
LEVEL = "ignored-level"
LINEAR = "linear-growth"

K_ASKED = r"Which is the constant \(k\) in \(\frac{dN}{dt} = kN\)?"
FORMULA_ASKED = r"Which gives \(N\) at time \(t\)?"
TIME_ASKED = r"After how many days is \(y = %d\)? Give a decimal to three places."
LEFT_ASKED = r"Which is the mass, in milligrams, after %d days?"
COOL_ASKED = (
    "After how many minutes from the start does it read %d degrees? Give a decimal to three places."
)
MODEL_ASKED = r"Which is \(y\) at time \(t\)?"


def _ratio(value: Fraction) -> str:
    """A positive ratio as it stands after ``\\ln``."""
    if value.denominator == 1:
        return str(value.numerator)
    return rf"\left(\frac{{{value.numerator}}}{{{value.denominator}}}\right)"


def _four(rng: Random, cases: list, note: str) -> Draft:
    """``cases`` holds four (stem blocks, answer, two sides) in the order 00, 01, 10, 11 of two
    things that the stems differ in: one stem is shown, and the other three answers are the wrong
    options. A side is (how the shown stem reads in that thing, the trap of reading it the other
    way)."""
    at = rng.randrange(4)
    stem, key, sides = cases[at]
    wrong = []
    for n, (_, answer, _) in enumerate(cases):
        differs = [i for i, bit in enumerate((2, 1)) if (n ^ at) & bit]
        if differs:
            said = " ".join(sides[i][0] for i in differs)
            wrong.append((answer, said, sides[differs[0]][1]))
    return options(
        stem,
        key,
        wrong,
        note,
        [paragraph(note), math(key, display=True)],
        identity=f"{plain_text(stem)} {sorted(case[1] for case in cases)}",
    )


def _two_values(rng: Random) -> tuple:
    """(a, b): two counts of cells with a ratio that is not 1."""
    base = rng.choice((100, 200, 300, 400, 500, 600, 800, 900))
    other = base * rng.choice(
        (Fraction(3, 2), Fraction(2), Fraction(5, 2), Fraction(3), Fraction(4), Fraction(5))
    )
    if other.denominator != 1:
        raise Reject("a whole number of cells")
    return base, int(other)


def _cells(story: str, question: str) -> list:
    return [
        paragraph(
            r"The number \(N\) of cells in a dish changes at a rate proportional to \(N\). "
            rf"{story}, with \(t\) in hours."
        ),
        paragraph(question),
    ]


def _rate_from(rng: Random) -> Draft:
    one, two = _two_values(rng)
    early, late = rng.choice((1, 2, 3)), rng.choice((5, 6, 7, 8))
    cases = []
    for a, b in ((one, two), (two, one)):
        for first in (-early, early):
            span = late - first
            moved = "add" if first < 0 else "take the difference"
            sides = (
                (f"The later count, {b}, goes over the earlier one, {a}.", RATIO),
                (
                    f"From t = {first} to t = {late} is {span} hours: {moved}.",
                    SCALE,
                ),
            )
            story = rf"It is {a} at \(t = {first}\) and {b} at \(t = {late}\)"
            answer = rf"\frac{{\ln {_ratio(Fraction(b, a))}}}{{{span}}}"
            cases.append((_cells(story, K_ASKED), answer, sides))
    note = "k is the natural log of the later value over the earlier one, over the time between."
    return _four(rng, cases, note)


def _formula_from(rng: Random) -> Draft:
    one, two = _two_values(rng)
    span = rng.choice((3, 4, 5, 6, 8, 10, 12))
    cases = []
    for now, other in ((one, two), (two, one)):
        for then in (span, -span):
            if then > 0:
                story = rf"It is {now} at \(t = 0\) and {other} at \(t = {span}\)"
                ratio = Fraction(other, now)
                moved = f"From t = 0 to t = {span} it goes from {now} to {other}."
            else:
                story = rf"It is {now} at \(t = 0\), and it was {other} at \(t = -{span}\)"
                ratio = Fraction(now, other)
                moved = f"From t = -{span} to t = 0 it goes from {other} to {now}."
            sides = ((f"The value at t = 0 is {now}.", RATIO), (moved, SCALE))
            answer = rf"{now}\left({_plain(ratio)}\right)^{{t/{span}}}"
            cases.append((_cells(story, FORMULA_ASKED), answer, sides))
    note = "Start from the value at 0 and multiply by the ratio of one span once in every span."
    return _four(rng, cases, note)


def _plain(value: Fraction) -> str:
    """A ratio inside brackets that are already there."""
    if value.denominator == 1:
        return str(value.numerator)
    return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


# -- t1 medium --------------------------------------------------------------


def _rounded(
    text: str, question: str, value: float, mistakes: list, words: str, line: str
) -> Draft:
    """A typed logarithm to three places. The answer is stored to four."""
    key = Fraction(f"{value:.4f}")
    near = [(Fraction(f"{found:.4f}"), feedback, trap) for found, feedback, trap in mistakes]
    if any(abs(found - key) <= Fraction(1, 50) for found, _, _ in near) or not 0 < key < 1000:
        raise Reject("a slip too near the key")
    stem = [paragraph(text), paragraph(question)]
    draft = typed(stem, key, near, work(words, line), identity=f"{text} {question}")
    answer = replace(draft.answer, accept=decimal(key), tolerance="0.001")
    return replace(draft, answer=answer)


def _time_to(rng: Random) -> Draft:
    start = rng.choice((10, 20, 30, 40, 50, 60))
    times = rng.choice((3, 4, 5, 6, 8, 12))
    pace = rng.choice((2, 3, 4, 5, 6, 8))
    k, target = pace / 100, start * times
    wrong = [
        (log(target) / k, "Divide by the start before you take the logarithm.", RATIO),
        ((times - 1) / k, "This grows by the same amount each day.", LINEAR),
        (k * log(times), "Divide the logarithm by the rate.", SCALE),
        (times / k, "Take the logarithm of the ratio.", RATIO),
    ]
    return _rounded(
        rf"A quantity satisfies \(\frac{{dy}}{{dt}} = {_hundredth(pace)}y\) with "
        rf"\(y(0) = {start}\), where \(t\) is in days.",
        TIME_ASKED % target,
        log(times) / k,
        wrong,
        "Solve y(0) e^(kt) = the target: divide by the start, take the log, divide by k.",
        rf"t = \frac{{\ln {times}}}{{{_hundredth(pace)}}} \approx {log(times) / k:.3f}",
    )


def _hundredth(n: int) -> str:
    return f"{n / 100:g}"


def _power(top: int, bottom: int) -> str:
    value = Fraction(top, bottom)
    return str(value.numerator) if value.denominator == 1 else _plain(value)


def _left_after(rng: Random) -> Draft:
    mass = rng.choice((40, 60, 80, 120, 200, 240, 300))
    short, long = rng.choice((3, 4, 5, 6, 8, 9, 10, 12, 15)), rng.choice((16, 18, 20, 24, 30, 36))
    cases = []
    for factor, verb in ((r"\frac{1}{2}", "half-life of"), ("2", "doubling time of")):
        for period, days in ((short, long), (long, short)):
            if verb == "half-life of":
                story = rf"A radioactive sample of {mass} mg has a half-life of {period} days."
                turned = "A half-life halves the mass."
            else:
                story = rf"A culture with a mass of {mass} mg has a doubling time of {period} days."
                turned = "A doubling time doubles the mass."
            sides = (
                (turned, RATIO),
                (f"The number of periods is the time, {days}, over one period, {period}.", SCALE),
            )
            answer = rf"{mass}\left({factor}\right)^{{{_power(days, period)}}}"
            cases.append(([paragraph(story), paragraph(LEFT_ASKED % days)], answer, sides))
    note = "Multiply by the factor once for every period that fits into the time."
    return _four(rng, cases, note)


# -- t1 hard ----------------------------------------------------------------


def _cooling(rng: Random) -> Draft:
    around = rng.choice((15, 18, 20, 22, 25))
    hot = rng.choice((80, 84, 90, 95, 100))
    then = rng.choice((50, 52, 55, 60, 65, 68))
    target = rng.choice((28, 30, 32, 35, 40, 44))
    span = rng.choice((4, 5, 6, 8, 10, 12, 15))
    first = (then - around) / (hot - around)
    last = (target - around) / (hot - around)
    wrong = [
        (
            span * log(target / hot) / log(then / hot),
            "The temperature itself does not decay: its difference from the surroundings does.",
            LEVEL,
        ),
        (span * (hot - target) / (hot - then), "Cooling slows down: it is not linear.", LINEAR),
        (
            span * log(first) / log(last),
            "The two logarithms are the other way up: the target takes longer.",
            SCALE,
        ),
    ]
    value = span * log(last) / log(first)
    return _rounded(
        f"A metal bar is left in a place held at {around} degrees. It cools at a rate "
        f"proportional to the difference between its temperature and {around} degrees. It reads "
        f"{hot} degrees at the start and {then} degrees after {span} minutes.",
        COOL_ASKED % target,
        value,
        wrong,
        "The difference from the surroundings, not the temperature, decays exponentially.",
        rf"t = {span} \cdot \frac{{\ln {_ratio(Fraction(target - around, hot - around))}}}"
        rf"{{\ln {_ratio(Fraction(then - around, hot - around))}}} \approx {value:.3f}",
    )


def _levels_off(rng: Random) -> Draft:
    level = rng.choice((20, 30, 40, 50, 60))
    gap = rng.choice((2, 5, 8, 12, 15))
    k = rng.choice((2, 3, 4, 5, 6, 8))
    cases = []
    for toward in (True, False):
        for sign in (1, -1):
            change = rf"{level} - y" if toward else rf"y - {level}"
            start = level + sign * gap
            exponent = f"{'-' if toward else ''}{_hundredth(k)}t"
            joint = "+" if sign > 0 else "-"
            stem = [
                paragraph(
                    rf"A quantity satisfies \(\frac{{dy}}{{dt}} = {_hundredth(k)}\left({change}"
                    rf"\right)\) with \(y(0) = {start}\)."
                ),
                paragraph(MODEL_ASKED),
            ]
            moves = "shrinks" if toward else "grows"
            sides = (
                (f"Here the distance from {level} {moves}.", LEVEL),
                (f"At t = 0 the formula must give {start}.", LEVEL),
            )
            cases.append((stem, rf"{level} {joint} {gap}e^{{{exponent}}}", sides))
    note = "The distance from the level is exponential: it shrinks or grows as the sign says."
    return _four(rng, cases, note)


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
        rf"{start} \cdot \left({_plain(ratio)}\right)^{{{periods}}} = {decimal(key)}",
    )


def _twice(rng: Random) -> Draft:
    return _two_on(rng, 2)


def _thrice(rng: Random) -> Draft:
    return _two_on(rng, 3)


def _rate_at_start(rng: Random) -> Draft:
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
    k = log(ratio) / span
    wrong = [
        (
            float(two - one) / span,
            "This is the average rate between the two times, not the rate at t = 0.",
            LINEAR,
        ),
        (float(one) * k, f"This is the rate at t = {span}.", SCALE),
        (float(one - start) / span, "This is the average rate over the first span.", LINEAR),
        (k, "This is k. The rate is k times the value at t = 0.", RATIO),
    ]
    key = Fraction(f"{float(start) * k:.4f}")
    near = [(Fraction(f"{found:.4f}"), said, trap) for found, said, trap in wrong]
    if any(abs(found - key) <= Fraction(1, 50) for found, _, _ in near):
        raise Reject("a slip too near the key")
    text = (
        rf"A quantity \(y\) changes at a rate proportional to \(y\). It is {one} at "
        rf"\(t = {span}\) and {two} at \(t = {2 * span}\)."
    )
    question = r"What is \(\frac{dy}{dt}\) at \(t = 0\)? Give a decimal to three places."
    draft = typed(
        [paragraph(text), paragraph(question)],
        key,
        near,
        work(
            "Go back one span for the value at 0, then multiply it by k.",
            rf"y(0) = {start}, \quad k = \frac{{\ln {_ratio(ratio)}}}{{{span}}}, \quad "
            rf"k \, y(0) \approx {float(start) * k:.3f}",
        ),
        identity=f"{text} {question}",
    )
    return replace(draft, answer=replace(draft.answer, accept=decimal(key), tolerance="0.001"))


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
    "hard": (_rate_at_start, _toward),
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


def solve_choice_form(q: Printed):
    story, question = plain_text(q.stem[:1]), plain_text(q.stem[-1:])
    texts = {name: content[0]["tex"] for name, content in q.options}
    with mpmath.workdps(40):
        cells = re.fullmatch(
            r"The number \\\(N\\\) of cells in a dish changes at a rate proportional to "
            r"\\\(N\\\)\. It (?:is|was) (\d+) at \\\(t = (-?\d+)\\\)(?:,)? and (?:it was )?(\d+) "
            r"at \\\(t = (-?\d+)\\\), with \\\(t\\\) in hours\.",
            story,
        )
        if cells:
            first, when, second, then_when = map(int, cells.groups())
            k = _rate(first, second, then_when - when)
            if question == K_ASKED:
                right = [n for n, t in texts.items() if abs(_value_of(t) - k) < 1e-12]
            elif question == FORMULA_ASKED:
                at = [mpmath.mpf(n) / 3 for n in (0, 4, 11)]
                right = [
                    n
                    for n, t in texts.items()
                    if all(
                        abs(_value_of(t, t=x) - first * mpmath.exp(k * (x - when))) < 1e-9 * first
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
            asked = re.fullmatch(
                r"After how many days is \\\(y = (\d+)\\\)\? Give a decimal to three places\.",
                question,
            )
            k, start = mpmath.mpf(found[1]), int(found[2])
            goal = int(asked[1])
            return mpmath.findroot(
                lambda t: start * mpmath.exp(k * t) - goal, mpmath.log(goal / start) / k * 1.1
            )
        elif found := re.fullmatch(
            r"A (?:radioactive sample of|culture with a mass of) (\d+) mg has a "
            r"(half-life|doubling time) of (\d+) days\.",
            story,
        ):
            asked = re.fullmatch(r"Which is the mass, in milligrams, after (\d+) days\?", question)
            mass, period = int(found[1]), int(found[3])
            k = _rate(2, 1, period) if found[2] == "half-life" else _rate(1, 2, period)
            left = mass * mpmath.exp(k * int(asked[1]))
            right = [n for n, t in texts.items() if abs(_value_of(t) - left) < 1e-9 * left]
        elif found := re.fullmatch(
            r"A metal bar is left in a place held at (\d+) degrees\. It cools at a rate "
            r"proportional to the difference between its temperature and \1 degrees\. It reads "
            r"(\d+) degrees at the start and (\d+) degrees after (\d+) minutes\.",
            story,
        ):
            asked = re.fullmatch(
                r"After how many minutes from the start does it read (\d+) degrees\? "
                r"Give a decimal to three places\.",
                question,
            )
            around, start, then, span = map(int, found.groups())
            k = _rate(start, then, span, around)
            goal = mpmath.mpf(int(asked[1]) - around) / (start - around)
            return mpmath.findroot(lambda t: mpmath.exp(k * t) - goal, mpmath.log(goal) / k * 1.1)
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
            r"A quantity \\\(y\\\) changes at a rate proportional to \\\(y\\\)\. It is (\d+) at "
            r"\\\(t = (\d+)\\\) and (\d+) at \\\(t = (\d+)\\\)\.",
            story,
        ):
            one, first, two, second = map(int, found.groups())
            if question != (
                r"What is \(\frac{dy}{dt}\) at \(t = 0\)? Give a decimal to three places."
            ):
                raise ValueError("a question this does not know")
            k = _rate(one, two, second - first)

            def path(t):
                return one * mpmath.exp(k * (t - first))

            return mathread.derivative(path, 0)
        if found := re.fullmatch(
            r"A quantity changes at a rate proportional to its size\. It is (\d+) at "
            r"\\\(t = (\d+)\\\) and (\d+) at \\\(t = (\d+)\\\)\.",
            story,
        ):
            one, first, two, second = map(int, found.groups())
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


def _slope_of_the_log(q) -> mpmath.mpf:
    g, xs = read_graph(SKILL, q.stem[0])
    return (g(xs[-1]) - g(xs[0])) / (xs[-1] - xs[0])


def _doubling_equation(q) -> str:
    (curve,), _ = deep.drawn_points(SKILL, q.stem[0])
    start, end = curve[0], curve[-1]
    k = (mpmath.log(end[1]) - mpmath.log(start[1])) / (end[0] - start[0])

    def same(text):
        rate = text.split(" = ", 1)[1].removesuffix(r"\,y").removesuffix(r" \cdot y")
        return abs(deep.number(rate) - k) < 0.01

    return deep.pick(q, same)


def _doubled_rate(q) -> mpmath.mpf:
    (start,) = deep.shown(q, r"y\(0\) = (\d+)")
    (first,) = deep.shown(q, r"grows at (\d+) units per hour\. ")
    (later,) = deep.shown(q, r"grow at (\d+) units")
    k = mpmath.mpf(int(first)) / int(start)

    def gap(t):
        return k * int(start) * mpmath.exp(k * t) - int(later)

    return mpmath.nint(mpmath.findroot(gap, 3) * 1000) / 1000


def _percent_each_hour(q) -> mpmath.mpf:
    (half,) = deep.shown(q, r"half-life of (\d+) hours")
    k = mpmath.findroot(lambda k: mpmath.exp(-k * int(half)) - mpmath.mpf(1) / 2, 0.2)
    return mpmath.nint((1 - mpmath.exp(-k)) * 100 * 1000) / 1000


def _per_hour(q) -> mpmath.mpf:
    """The growth factor of one day, taken over 24 equal hours."""
    k = mpmath.mpf(deep.shown(q, r"k = (\d+\.\d+)")[0])
    if "in days" not in deep.said(q) or "in hours" not in deep.said(q):
        raise ValueError("other units")
    return mpmath.nint(mpmath.log(mpmath.exp(k) ** (mpmath.mpf(1) / 24)) * 10**8) / 10**8


def _time_to_triple(q) -> mpmath.mpf:
    g, xs = read_graph(SKILL, q.stem[0])
    deep.shown(q, r"three times its starting value")
    factor = 3
    k = g(xs[-1]) / xs[-1]
    time = mpmath.quad(lambda y: 1 / (k * y), [1, factor])
    return mpmath.nint(time * 1000) / 1000


def _room(q) -> mpmath.mpf:
    head, row = deep.rows(q)
    a, b, c = map(deep.number, row[1:])
    first, second, third = map(deep.number, head[1:])
    if second - first != third - second:
        raise ValueError("unequal times")
    return mpmath.findroot(lambda r: (b - r) ** 2 - (a - r) * (c - r), 20)


def _greatest_amount(q) -> mpmath.mpf:
    (body,) = deep.shown(q, r"Q\(t\) = (.*?)\\\) milligrams")
    f = deep.function(body)
    return mpmath.nint(mpmath.findroot(lambda t: mpmath.diff(f, t), 5) * 1000) / 1000


CHECKS = {
    "s02": when_asked(r"What is \(k\)?", _from_percent),
    "s03": when_asked(r"With \(t\) in hours, what is \(k\) in \(\frac{dN}{dt} = kN\)?", _per_cell),
    "s04": when_asked(
        "What is the least starting balance, in dollars, for which the balance never falls?",
        _fund_floor,
    ),
    "s05": when_asked(r"What value does \(S\) approach as \(t\) increases?", _salt_level),
    "s06": when_asked(r"What is \(k\)? Give a fraction or a decimal.", _slope_of_the_log),
    "s07": when_asked("Which equation does it satisfy?", _doubling_equation),
    "s09": when_asked(
        "After how many hours does it grow at 12 units per hour? Give a decimal to three places.",
        _doubled_rate,
        r"A quantity satisfies \(\frac{dy}{dt} = ky\) with \(y(0) = 40\). At \(t "
        r"= 0\) it grows at 6 units per hour.",
    ),
    "s11": when_asked(
        "What percent of the amount present is lost in one hour? Give a decimal to three places.",
        _percent_each_hour,
    ),
    "s12": when_asked(r"What is \(m\)? Give a fraction or a decimal.", _per_hour),
    "s13": when_asked(
        r"After how many days is \(y\) three times its starting value? Give a decimal to three "
        "places.",
        _time_to_triple,
    ),
    "s14": when_asked("What is the temperature of the hall, in degrees?", _room),
    "s15": when_asked(
        "After how many hours is the amount of dye greatest? Give a decimal to three places.",
        _greatest_amount,
    ),
}
