r"""What the unit 6 template modules share. The engine skips a name that starts with ``_``.

``solve_antiderivative`` judges every printed option by differentiating it numerically and
comparing with the integrand, so two options that differ by a constant are both found right and
the variant fails. It refuses options whose derivatives agree, right or wrong: antiderivative
choices differ by more than a constant.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    as_blocks,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import drawn, typed

INTEGRAL_IS = "Which of these is this integral?"
EQUAL_TO = "Which integral is equal to this one?"

# Where derivatives are compared: both signs, a few scales, none of them a likely singular point.
SAMPLES = tuple(
    Fraction(value)
    for value in (
        "-6.73 -4.71 -3.13 -2.29 -1.37 -0.73 -0.57 -0.21 0.17 0.39 0.61 0.87 1.13 1.63 2.19 "
        "2.87 3.71 4.63 5.77 7.31 8.69 9.83 11.57 13.21"
    ).split()
)


def u_power(base: str, exponent) -> str:
    """``base`` to a power, bracketed unless it is one letter."""
    body = base if len(base) == 1 else rf"\left({base}\right)"
    return body if exponent == 1 else rf"{body}^{{{mathwrite.number(exponent)}}}"


def scaled(coefficient, factor: str) -> str:
    """``coefficient`` times ``factor``, with a fraction's bottom under the whole: x^{3}/3."""
    value = Fraction(coefficient)
    sign = "-" if value < 0 else ""
    top, bottom = abs(value.numerator), value.denominator
    head = factor if top == 1 else mathwrite.term(top, factor)
    if bottom == 1:
        return sign + head
    return rf"{sign}\frac{{{head}}}{{{bottom}}}"


def power_of(coefficient, base: str, exponent, front: str = "") -> str:
    """``coefficient · front · base^exponent`` as a student writes it: a negative power goes
    under the fraction bar, a half power prints as a root."""
    value = Fraction(coefficient)
    exponent = Fraction(exponent)
    sign = "-" if value < 0 else ""
    top, bottom = abs(value.numerator), value.denominator
    if exponent < 0:
        size = -exponent
        below = rf"\sqrt{{{base}}}" if size == Fraction(1, 2) else u_power(base, size)
        if size == 1 and bottom == 1:
            below = base
        if bottom != 1:
            below = f"{bottom}{below}"
        above = (front if top == 1 else mathwrite.term(top, front)) if front else str(top)
        return rf"{sign}\frac{{{above}}}{{{below}}}"
    body = rf"\sqrt{{{base}}}" if exponent == Fraction(1, 2) else u_power(base, exponent)
    return scaled(value, front + body)


def plus_c(tex: str) -> str:
    return f"{tex} + C"


def linear_inside(slope, constant: int) -> str:
    """``3x + 2``, ``\\frac{x}{3} - 2``: an inner function with slope k or 1/k."""
    slope = Fraction(slope)
    if slope.denominator == 1:
        return mathwrite.linear(slope, constant)
    part = rf"\frac{{x}}{{{slope.denominator}}}"
    if not constant:
        return part
    return f"{part} {'+' if constant > 0 else '-'} {abs(constant)}"


def over(slope) -> str:
    """``dx = du/3`` or ``dx = 3 du``."""
    slope = Fraction(slope)
    if slope.denominator == 1:
        return rf"dx = \frac{{du}}{{{slope.numerator}}}"
    return rf"dx = {slope.denominator}\,du"


def quadrature(tex: str) -> mpmath.mpf:
    """The value of a printed definite integral, for ``draw`` to keep options apart."""
    try:
        return mathread.read_expr(tex)()
    except mathread.ReadError as error:
        raise Reject(str(error)) from None


def apart(values: list) -> None:
    """Refuses a draw in which two options have nearly the same value."""
    for i, first in enumerate(values):
        for second in values[i + 1 :]:
            if abs(first - second) <= mpmath.mpf("1e-6") * max(1, abs(first)):
                raise Reject("two options of one value")


# -- four options of one shape ----------------------------------------------


def visible(tex: str) -> int:
    return distract.lengths([[math(tex)]])[0]


def square(
    rng: Random,
    value: Fraction,
    right: Callable,
    constants: list,
    shapes: list,
    weak: tuple = (),
) -> tuple[str, list]:
    """The key and three slips as a 2 by 2: a right or wrong constant with a right or wrong form.

    ``right`` and each form in ``shapes`` print an antiderivative for a constant;
    ``constants`` are wrong ``(value, words, trap)`` and ``shapes`` wrong ``(form, words, trap)``.
    Whether the wrong constant is the larger or the smaller one is drawn first, and so is whether
    the wrong form prints longer or shorter, so that neither size nor length points at the key.
    A form whose words are in ``weak`` can be dropped at sight, so only one option shows it.
    """
    key = right(value)
    wrong = [row for row in constants if Fraction(row[0]) != value]
    sides: dict[int, list] = {}
    for row in wrong:
        size = abs(Fraction(row[0]))
        sides.setdefault((size > abs(value)) - (size < abs(value)), []).append(row)
    side = 1 if rng.random() < 0.5 else -1
    if side not in sides:
        # A sign slip leaves the sizes level; without one, draw another question.
        side = 0
    if side not in sides or not shapes:
        raise Reject("no constant on the drawn side")
    constant, words, trap = rng.choice(sides[side])
    # Longer, shorter or the same length as the right form: drawn first, for the same reason.
    pick = rng.random()
    wanted = 1 if pick < 0.4 else -1 if pick < 0.8 else 0
    lengths = [(row, visible(row[0](value)) - visible(key)) for row in shapes]
    fitting = [row for row, more in lengths if (more > 0) - (more < 0) == wanted]
    chosen = rng.choice(fitting or shapes)

    def alone(row) -> tuple:
        return (row[0](value), row[1], row[2])

    def with_constant(row) -> tuple:
        return (row[0](constant), f"{row[1]} {words}", row[2])

    slipped = (right(constant), words, trap)
    if chosen[1] not in weak:
        mistakes = [slipped, alone(chosen), with_constant(chosen)]
    else:
        strong = [row for row in shapes if row[1] not in weak]
        if not strong:
            raise Reject("only forms that can be dropped at sight")
        other = rng.choice(strong)
        # One weak option at most. The form shown twice is the right one or another one, so
        # that neither the repeated form nor the single one marks the key.
        if rng.random() < 0.5:
            first, second = (other, chosen) if rng.random() < 0.5 else (chosen, other)
            mistakes = [slipped, alone(first), with_constant(second)]
        else:
            mistakes = [alone(other), with_constant(other), with_constant(chosen)]
    if len({key, *(row[0] for row in mistakes)}) != 4:
        raise Reject("two options alike")
    return key, mistakes


def unread(key, stem: str, mistakes: list) -> None:
    """Refuses a typed question whose key is a number it prints, or that a slip also gives."""
    key = Fraction(key)
    if any(Fraction(row[0]) == key for row in mistakes):
        raise Reject("a slip gives the key")
    printed = re.findall(r"(?<![\w.])-?\d+", stem)
    if key.denominator == 1 and str(key.numerator) in printed:
        raise Reject("the key is printed in the question")


def unmarked(rng: Random, key: str, wrong: list) -> None:
    """Refuses, half of the time, a draw whose key is among the longest options or among those
    that share most with the others: in a 2 by 2 of two attributes one value often prints
    longer."""
    blocks = [as_blocks(math(tex)) for tex in (key, *wrong)]
    for rule in (distract.lengths, distract.sharing):
        scores = rule(blocks)
        if scores[0] == max(scores) and min(scores) != max(scores) and rng.random() < 0.5:
            raise Reject("the key stands out")


# -- graphs that hand-written questions print ----------------------------------

_CONTENT = Path(__file__).resolve().parents[5] / "trainer" / "content" / "bc"
_X_TICK = re.compile(r'<text x="([\d.]+)" y="[\d.]+">(−?\d+)</text>')
_Y_TICK = re.compile(r'<text x="[\d.]+" y="([\d.]+)" text-anchor="end">(−?\d+)</text>')
_CURVE = re.compile(r'<polyline class="curve" points="([^"]+)"')


def _scale(ticks: list) -> Callable:
    """Pixels to values, from two tick labels other than 0."""
    pairs = [(float(at), int(text.replace("−", "-"))) for at, text in ticks]
    pairs = [(at, value) for at, value in pairs if value]
    (at_a, a), (at_b, b) = pairs[0], pairs[-1]
    return lambda pixel: a + (b - a) * (pixel - at_a) / (at_b - at_a)


def read_graph(skill: str, block: dict) -> tuple:
    """The function a printed figure draws, read from the SVG itself, and its corners."""
    raw = (_CONTENT / skill / block["src"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != block["sha256"]:
        raise ValueError("the figure is not the one printed")
    svg = raw.decode()
    across = _scale(_X_TICK.findall(svg))
    # A y label sits 4 pixels under its grid line.
    up = _scale([(float(at) - 4, text) for at, text in _Y_TICK.findall(svg) if text != "0"])
    corners = [
        (round(across(float(x)), 6), round(up(float(y)), 6))
        for x, y in (pair.split(",") for pair in _CURVE.search(svg)[1].split())
    ]
    described = re.findall(r"\((−?\d+), (−?\d+)\)", block["long_description"])
    if corners != [tuple(float(v.replace("−", "-")) for v in pair) for pair in described]:
        raise ValueError("the description and the drawing differ")

    def f(t):
        for (x0, y0), (x1, y1) in zip(corners, corners[1:]):
            if x0 <= t <= x1:
                return y0 + (y1 - y0) * (t - x0) / mpmath.mpf(x1 - x0)
        raise ValueError("outside the graph")

    return f, [mpmath.mpf(x) for x, _ in corners]


def graph_area(f, xs: list, start, end):
    """The integral of a drawn graph, split at its corners."""
    if start > end:
        return -graph_area(f, xs, end, start)
    cuts = [start, *(x for x in xs if start < x < end), end]
    return mpmath.quad(f, cuts) if len(cuts) > 1 else mpmath.mpf(0)


# -- drafts -----------------------------------------------------------------


def by_level(rng: Random, levels: dict, level: str) -> Draft:
    """One of a level's families, each redrawn until it gives a question."""
    return drawn(levels[level], rng, level)


def definite(low, high, body: str, variable: str = "x") -> str:
    return rf"\int_{{{low}}}^{{{high}}} {body}\,d{variable}"


def options(
    stem: list, key: str, wrong: list, why: str, steps: list, identity=None, words=False
) -> Draft:
    """A choice among formulas in TeX, or among sentences with ``words``: the key and three
    ``(text, feedback, trap)`` rows."""
    if len(wrong) != 3 or len({key, *(row[0] for row in wrong)}) != 4:
        raise Reject("two options alike")
    stem = [paragraph(block) if isinstance(block, str) else block for block in stem]
    show = (lambda text: [paragraph(text)]) if words else math
    return Draft(
        stem=stem,
        answer=distract.choices(key, wrong, why=why, show=show),
        explanation=steps,
        identity=identity or plain_text(stem),
    )


def three(rng: Random, key: str, pool: list) -> list:
    """Three different wrong rows from a pool of ``(text, feedback, trap)``."""
    seen, rows = {key}, []
    for row in rng.sample(pool, len(pool)):
        if row[0] not in seen:
            seen.add(row[0])
            rows.append(row)
    if len(rows) < 3:
        raise Reject("fewer than three different slips")
    return rows[:3]


def seldom(rng: Random, key: str, wrong: list, *rules: str, odds: float = 0.65) -> None:
    """Refuses, more often than not, a draw whose key is picked by one of these rules of guessing:
    ``longest``, ``shared`` (most in common with the others) or ``number`` (the largest one)."""
    scores = {
        "longest": distract.lengths,
        "shared": distract.sharing,
        "number": distract.largest_numbers,
    }
    blocks = [
        [paragraph(text) if " " in text and "\\(" in text else math(text)] for text in (key, *wrong)
    ]
    for rule in rules:
        found = scores[rule](blocks)
        if found[0] == max(found) > min(found) and rng.random() < odds:
            raise Reject("the key stands out")


def value_typed(
    stem: list, key, mistakes: list, steps: list, *, printed: str = "", identity=None
) -> Draft:
    """A typed number that is small enough to type, that no slip gives and that the question does
    not print."""
    key = Fraction(key)
    if key.denominator > 60 or abs(key) > 500:
        raise Reject("an awkward value")
    unread(key, printed, mistakes)
    return typed(stem, key, mistakes, steps, identity=identity)


# -- solving ----------------------------------------------------------------


def when_asked(question: str, check: Callable) -> Callable:
    """``check``, refused when the last line of the question is not ``question``."""

    def read(q):
        said = plain_text(q.stem[-1:])
        if said != question:
            raise ValueError(f"a question this does not know: {said!r}")
        return check(q)

    return read


def _slopes(function: Callable, points: list) -> list:
    """The numeric derivative at each point, None where the function is not defined."""
    found = []
    for point in points:
        try:
            found.append(mathread.derivative(function, point))
        except (mathread.ReadError, ZeroDivisionError, ValueError):
            found.append(None)
    return found


def _agree(first: list, second: list) -> bool:
    """Whether two lists of slopes agree wherever both are defined, at three points or more."""
    both = [(a, b) for a, b in zip(first, second) if a is not None and b is not None]
    if len(both) < 3:
        raise ValueError("too few points where both are defined")
    return all(abs(a - b) <= mpmath.mpf("1e-7") * max(1, abs(a), abs(b)) for a, b in both)


def antiderivatives(integrand: Callable, options: dict) -> list[str]:
    """The options whose derivative is the integrand wherever the integrand is defined."""
    points, targets = [], []
    for point in SAMPLES:
        try:
            targets.append(integrand(point))
            points.append(point)
        except (mathread.ReadError, ZeroDivisionError, ValueError):
            continue
    if len(points) < 4:
        raise ValueError("too few points where the integrand is defined")
    slopes = {name: _slopes(function, points) for name, function in options.items()}
    names = list(slopes)
    for i, first in enumerate(names):
        for second in names[i + 1 :]:
            if all(a is None or b is None for a, b in zip(slopes[first], slopes[second])):
                continue  # no common point to compare them at
            if _agree(slopes[first], slopes[second]):
                raise ValueError("two options differ only by a constant")
    return [
        name
        for name in names
        # A right answer is defined wherever the integrand is: ln u does not replace ln |u|.
        if None not in slopes[name] and _agree(slopes[name], targets)
    ]


def _plus_c(tex: str) -> Callable:
    """An option ``F(x) + C`` as F, the constant set to 0."""
    if not tex.endswith(" + C"):
        raise ValueError("an antiderivative ends in + C")
    expr = mathread.read_expr(tex.removesuffix(" + C"))
    if expr.variables != ("x",):
        raise ValueError("an antiderivative in x")
    return lambda x: expr(x=x)


def solve_antiderivative(q: Printed) -> list[str]:
    """Solver for "which of these is this integral": every option is differentiated."""
    if plain_text([q.stem[-1]]) != INTEGRAL_IS:
        raise ValueError("a question this does not know")
    (tex,) = formulas(q.stem[:-1])
    expr, variable = mathread.read_integrand(tex)
    if variable != "x":
        raise ValueError("an integral in x")
    options = {}
    for name, content in q.options:
        (body,) = formulas(content)
        options[name] = _plus_c(body)
    return antiderivatives(lambda x: expr(x=x), options)
