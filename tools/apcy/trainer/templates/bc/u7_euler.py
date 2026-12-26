r"""Variants for Calculus BC, ``bc-u7-euler``.

``t1`` types a number: two steps with a slope in x or in y alone (easy), two steps with both, or
a step backward (medium), the constant that a given result fixes, or the second derivative that
says which side an estimate falls (hard). ``t2`` (medium) chooses the equation whose Euler values
rise or fall and fall short of or pass the solution, from four equations of one family: all four
such questions are asked.

``draw`` steps with fractions from the parts of the rate. ``solve`` reads the printed equation and
steps it itself; for the second derivative it differentiates along a short piece of the solution,
and for over and under it follows the solution with very small steps.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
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
from apcy.trainer.templates.bc._shared import nonzero, typed, work
from apcy.trainer.templates.bc._u6 import (
    _CONTENT,
    _X_TICK,
    _Y_TICK,
    _scale,
    by_level,
    joined,
    options,
    unread,
    when_asked,
)

SKILL = "bc-u7-euler"
AUTHOR = "sonnet-5.6"

SLOPE = "old-slope"
STEP = "step-size"
CONCAVE = "concave-side"

SIDES = ((True, True), (True, False), (False, True), (False, False))  # (rising, below)


def _ode(right: str) -> str:
    return rf"\frac{{dy}}{{dx}} = {right}"


def _dec(value) -> str:
    """A number as a short decimal."""
    value = Fraction(value)
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    if Fraction(text) != value:
        raise Reject("no short decimal")
    return "0" if text == "-0" else text


def _plus(term: str, constant: int) -> str:
    """The term and a constant, which is left out when it is 0."""
    return joined(term, mathwrite.number(constant)) if constant else term


def _march(rate: Callable, x: Fraction, y: Fraction, step: Fraction, count: int) -> Fraction:
    for _ in range(count):
        x, y = x + step, y + step * rate(x, y)
    return y


def _ask(tex: str, start: tuple, end: Fraction, count: int) -> list:
    x, y = start
    return [
        math(tex, display=True),
        paragraph(
            rf"Let \(y({_dec(x)}) = {_dec(y)}\). Use Euler's method with {count} steps of equal "
            rf"size to approximate \(y({_dec(end)})\)."
        ),
    ]


def _typed(stem: list, key, mistakes: list, words: str, line: str, identity: str) -> Draft:
    """A typed number with a short decimal that the question does not print."""
    key = Fraction(key)
    text = _dec(key)
    if abs(key) > 500:
        raise Reject("too large to carry")
    unread(key, " ".join(plain_text([block]) for block in stem), mistakes)
    draft = typed(stem, key, mistakes, work(words, line), identity=identity)
    return replace(draft, answer=replace(draft.answer, accept=text))


def _tame(start, first, key) -> None:
    """Refuses a walk that one step throws far off: its arithmetic is long and teaches nothing."""
    if abs(first - start) > 3 or abs(key - first) > 3:
        raise Reject("a step of more than 3 in y")


def _two_steps(tex: str, rate: Callable, x, y, step: Fraction) -> Draft:
    """Two steps and the slips on the way."""
    end = x + 2 * step
    first = y + step * rate(x, y)
    key = first + step * rate(x + step, first)
    _tame(y, first, key)
    wrong = [
        (first, "This is one step. The question takes two.", STEP),
        (y + 2 * step * rate(x, y), "The second step takes its slope at the new point.", SLOPE),
        (
            y + rate(x, y) + rate(x + step, y + rate(x, y)),
            "Each slope is multiplied by the step size.",
            STEP,
        ),
        (
            first + step * rate(x + step, y),
            "The second slope takes the new y as well as the new x.",
            SLOPE,
        ),
    ]
    if all(rate(u, y) == rate(u, y + 1) for u in (x, x + step)):
        wrong.pop()  # y does not enter the slope, so the last slip cannot be made
    line = (
        rf"y_1 = {_dec(first)}, \quad y_2 = {_dec(first)} + {_dec(step)} \cdot "
        rf"\left({_dec(rate(x + step, first))}\right) = {_dec(key)}"
    )
    return _typed(
        _ask(tex, (x, y), end, 2),
        key,
        wrong,
        "Each step adds the step size times the slope where the step begins.",
        line,
        f"{tex} {x} {y} {step}",
    )


def _start(rng: Random) -> tuple:
    step = rng.choice((Fraction(1, 2), Fraction(1, 5), Fraction(1, 10), Fraction(1)))
    return Fraction(rng.randint(0, 3)), Fraction(nonzero(rng, -5, 6)), step


# -- t1 ---------------------------------------------------------------------


def _x_only(rng: Random) -> Draft:
    x, y, step = _start(rng)
    a, b = nonzero(rng, -4, 5), rng.randint(-5, 5)
    shape = rng.randrange(2)
    if shape == 0:
        tex = _ode(mathwrite.linear(a, b))

        def rate(u, v):
            return a * u + b
    else:
        tex = _ode(_plus(mathwrite.term(a, "x^{2}"), b))

        def rate(u, v):
            return a * u * u + b

    return _two_steps(tex, rate, x, y, step)


def _y_only(rng: Random) -> Draft:
    x, y, step = _start(rng)
    a, b = nonzero(rng, -3, 4), rng.randint(-5, 5)
    if rng.random() < 0.5:
        tex = _ode(mathwrite.linear(a, b, "y"))

        def rate(u, v):
            return a * v + b
    else:
        tex = _ode(_plus(mathwrite.term(a, "y^{2}"), b))

        def rate(u, v):
            return a * v * v + b

    return _two_steps(tex, rate, x, y, step)


def _mixed_rate(rng: Random) -> tuple:
    a, b = nonzero(rng, -3, 3), nonzero(rng, -3, 3)
    shape = rng.randrange(3)
    if shape == 0:
        tex = joined(mathwrite.term(a, "x"), mathwrite.term(b, "y"))
        return _ode(tex), lambda u, v: a * u + b * v
    if shape == 1:
        tex = joined(mathwrite.term(a, "xy"), mathwrite.number(b))
        return _ode(tex), lambda u, v: a * u * v + b
    tex = joined(mathwrite.term(a, "x"), mathwrite.term(b, "y^{2}"))
    return _ode(tex), lambda u, v: a * u + b * v * v


def _mixed(rng: Random) -> Draft:
    x, y, step = _start(rng)
    tex, rate = _mixed_rate(rng)
    return _two_steps(tex, rate, x, y, step)


def _backward(rng: Random) -> Draft:
    x, y, step = _start(rng)
    step = -step
    x = x + 2
    tex, rate = _mixed_rate(rng)
    end = x + 2 * step
    first = y + step * rate(x, y)
    key = first + step * rate(x + step, first)
    _tame(y, first, key)
    ahead = y - step * rate(x, y)
    wrong = [
        (
            ahead - step * rate(x + step, ahead),
            "The x-values go down, so the step is negative.",
            STEP,
        ),
        (first, "This is one step. The question takes two.", STEP),
        (y + 2 * step * rate(x, y), "The second step takes its slope at the new point.", SLOPE),
        (
            first + step * rate(x - step, first),
            "The new x is smaller than the start.",
            STEP,
        ),
    ]
    line = (
        rf"y_1 = {_dec(first)}, \quad y_2 = {_dec(first)} + \left({_dec(step)}\right) "
        rf"\left({_dec(rate(x + step, first))}\right) = {_dec(key)}"
    )
    return _typed(
        _ask(tex, (x, y), end, 2),
        key,
        wrong,
        "Going left, the step size is negative.",
        line,
        f"{tex} {x} {y} {step} back",
    )


def _find_k(rng: Random) -> Draft:
    x, y, step = _start(rng)
    k = Fraction(nonzero(rng, -6, 6))
    b = nonzero(rng, -3, 3)
    other = rng.choice(("x", "y"))
    if other == "x":
        right = joined("kx", mathwrite.term(b, "y"))

        def rate(u, v, c):
            return c * u + b * v
    else:
        right = joined(mathwrite.term(b, "y"), "k")

        def rate(u, v, c):
            return b * v + c

    tex = _ode(right)

    def result(c) -> Fraction:
        return _march(lambda u, v: rate(u, v, c), x, y, step, 2)

    end = x + 2 * step
    total = result(k)
    zero, one = result(Fraction(0)), result(Fraction(1))
    if one == zero:
        raise Reject("the result does not depend on k")
    stem = [
        math(tex, display=True),
        paragraph(
            rf"Let \(y({_dec(x)}) = {_dec(y)}\). With 2 steps of equal size, Euler's method "
            rf"gives \(y({_dec(end)}) \approx {_dec(total)}\). What is \(k\)?"
        ),
    ]

    # A student who takes one step, or both slopes at the start, solves a different equation.
    def single(c):
        return y + step * rate(x, y, c)

    def flat(c):
        return y + 2 * step * rate(x, y, c)

    wrong = []
    for wrong_rule, words, trap in (
        (single, "This fits one step. The value given is after two.", STEP),
        (flat, "This takes both slopes at the start.", SLOPE),
        (
            lambda c: (
                _march(lambda u, v: rate(u, v, c), x, y, step, 1) + step * rate(x + step, y, c)
            ),
            "The second slope takes the new y.",
            SLOPE,
        ),
    ):
        low, high = wrong_rule(Fraction(0)), wrong_rule(Fraction(1))
        if low != high:
            found = (total - low) / (high - low)
            if len(f"{float(found):.6f}".rstrip("0")) <= 9:
                wrong.append((found, words, trap))
    if len(wrong) < 2:
        raise Reject("too few slips to tell apart")
    return _typed(
        stem,
        k,
        wrong,
        "Write the two steps with k and set the result equal to the value given.",
        rf"k = {_dec(k)}",
        f"{tex} {x} {y} {step} {k}",
    )


def _second(rng: Random) -> Draft:
    x, y = Fraction(rng.randint(-2, 3)), Fraction(nonzero(rng, -4, 4))
    a, b = nonzero(rng, -4, 4), nonzero(rng, -3, 3)
    shape = rng.randrange(3)
    if shape == 0:
        right = joined(mathwrite.term(a, "x"), mathwrite.term(b, "y^{2}"))
        rate = a * x + b * y * y
        key = a + 2 * b * y * rate
        slips = (a + 2 * b * y, 2 * b * y * rate, a + b * y * rate)
    elif shape == 1:
        right = joined(mathwrite.term(a, "x^{2}"), mathwrite.term(b, "y"))
        rate = a * x * x + b * y
        key = 2 * a * x + b * rate
        slips = (2 * a * x + b, b * rate, 2 * a * x + rate)
    else:
        right = mathwrite.term(a, "xy")
        rate = a * x * y
        key = a * y + a * x * rate
        slips = (a * y, a * x * rate, a * y + a * x)
    if not rate:
        raise Reject("a flat start hides the chain rule")
    tex = _ode(right)
    stem = [
        math(tex, display=True),
        paragraph(
            rf"Euler's method starts at the point \(({_dec(x)}, {_dec(y)})\). What is "
            rf"\(\frac{{d^{{2}}y}}{{dx^{{2}}}}\) there?"
        ),
    ]
    wrong = [
        (slips[0], "The derivative of a y term carries dy/dx.", CONCAVE),
        (slips[1], "Differentiate every term, those in x as well.", CONCAVE),
        (slips[2], "Differentiate both parts with their own rules.", CONCAVE),
        (rate, "This is the first derivative.", CONCAVE),
    ]
    return _typed(
        stem,
        key,
        wrong,
        "Differentiate the right side, with the chain rule for y, then put in the slope.",
        rf"\frac{{d^{{2}}y}}{{dx^{{2}}}} = {_dec(key)}",
        f"{tex} {x} {y} second",
    )


T1 = {
    "easy": (_x_only, _y_only),
    "medium": (_mixed, _backward),
    "hard": (_find_k, _second),
}


# -- t2 ---------------------------------------------------------------------


def _side_question(rising: bool, below: bool, start: int, end: int) -> str:
    way = "rise" if rising else "fall"
    side = "below" if below else "above"
    return (
        rf"For which of these equations, with \(y(0) = {start}\), do Euler's values {way} from "
        rf"\(x = 0\) to \(x = {end}\) and stay {side} the solution? The steps are small and "
        "positive."
    )


def _behaviour_of(rising: bool, below: bool) -> str:
    """What Euler's values do for the equation of one pair."""
    sign, way = ("positive", "rise") if rising else ("negative", "fall")
    bend, side = ("up", "below") if below else ("down", "above")
    return (
        f"Here the slope is {sign} and the solution is concave {bend}, so the values {way} and "
        f"stay {side} it."
    )


def _which(rng: Random, forms: dict, start: int, end: int) -> Draft:
    """``forms`` holds the equation for each pair (rising, below the solution)."""
    asked = rng.choice(SIDES)
    wrong = [(tex, _behaviour_of(*side), CONCAVE) for side, tex in forms.items() if side != asked]
    words = (
        "The values rise where the slope is positive. They lie below a curve that is concave up "
        "and above one that is concave down."
    )
    question = _side_question(*asked, start, end)
    return options(
        [paragraph(question)],
        forms[asked],
        wrong,
        words,
        [paragraph(words), math(forms[asked], display=True)],
        identity=f"{question} {sorted(forms.values())}",
    )


def _which_x(rng: Random) -> Draft:
    a, end = rng.randint(1, 5), rng.choice((1, 2, 3))
    c = a * end + rng.randint(1, 6)
    slope = mathwrite.term(a, "x")
    forms = {
        (True, True): _ode(f"{slope} + {c}"),
        (True, False): _ode(f"{c} - {slope}"),
        (False, True): _ode(f"{slope} - {c}"),
        (False, False): _ode(f"-{slope} - {c}"),
    }
    return _which(rng, forms, rng.randint(-5, 5), end)


def _which_y(rng: Random) -> Draft:
    k = rng.choice((1, 2, 3, 4, 5))
    top = rng.randint(4, 12)
    start = rng.randint(1, top - 1)
    end = rng.choice((1, 2, 3))
    lead = "" if k == 1 else str(k)
    forms = {
        (True, True): _ode(f"{lead}y"),
        (False, True): _ode(f"-{lead}y"),
        (True, False): _ode(rf"{lead}\left({top} - y\right)" if lead else f"{top} - y"),
        (False, False): _ode(rf"{lead}\left(y - {top}\right)" if lead else f"y - {top}"),
    }
    return _which(rng, forms, start, end)


T2 = {"medium": (_which_x, _which_y)}


def draw_value(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_choice(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------


def _rate_of(tex: str, **constants) -> Callable:
    expr = mathread.read_ode(tex)

    def rate(x, y):
        given = {"x": x, "y": y, **constants}
        return expr(**{name: given[name] for name in expr.variables})

    return rate


def _stepped(rate: Callable, x, y, end, count: int):
    step = (end - x) / count
    for _ in range(count):
        x, y = x + step, y + step * rate(x, y)
    return y


def _round(value) -> mpmath.mpf:
    return mpmath.nint(value * 10**7) / 10**7


_NUMBER = r"(-?\d+(?:\.\d+)?)"


def solve_value_form(q: Printed):
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    said = plain_text(q.stem[-1:])
    with mpmath.workdps(40):
        found = re.fullmatch(
            rf"Let \\\(y\({_NUMBER}\) = {_NUMBER}\\\)\. Use Euler's method with (\d+) steps of "
            rf"equal size to approximate \\\(y\({_NUMBER}\)\\\)\.",
            said,
        )
        if found:
            x, y, end = (mpmath.mpf(found[n]) for n in (1, 2, 4))
            return _round(_stepped(_rate_of(tex), x, y, end, int(found[3])))
        found = re.fullmatch(
            rf"Let \\\(y\({_NUMBER}\) = {_NUMBER}\\\)\. With (\d+) steps of equal size, Euler's "
            rf"method gives \\\(y\({_NUMBER}\) \\approx {_NUMBER}\\\)\. What is \\\(k\\\)\?",
            said,
        )
        if found:
            x, y, end, value = (mpmath.mpf(found[n]) for n in (1, 2, 4, 5))
            count = int(found[3])

            def result(k):
                return _stepped(_rate_of(tex, k=k), x, y, end, count)

            zero, one, two = result(0), result(1), result(2)
            if abs((two - one) - (one - zero)) > mpmath.mpf("1e-20") or one == zero:
                raise ValueError("the result is not a line in k")
            return _round((value - zero) / (one - zero))
        found = re.fullmatch(
            rf"Euler's method starts at the point \\\(\({_NUMBER}, {_NUMBER}\)\\\)\. What is "
            r"\\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\) there\?",
            said,
        )
        if found:
            x, y = mpmath.mpf(found[1]), mpmath.mpf(found[2])
            rate = _rate_of(tex)

            def slope_at(t):
                # A third-order step along the solution is enough for its slope near the point.
                k1 = rate(x, y)
                k2 = rate(x + t / 2, y + t / 2 * k1)
                k3 = rate(x + t, y - t * k1 + 2 * t * k2)
                there = y + t / 6 * (k1 + 4 * k2 + k3)
                return rate(x + t, there)

            step = mpmath.mpf(10) ** -12
            return _round((slope_at(step) - slope_at(-step)) / (2 * step))
    raise ValueError("a question this does not know")


def solve_choice_form(q: Printed) -> list[str]:
    said = plain_text(q.stem[-1:])
    found = re.fullmatch(
        r"For which of these equations, with \\\(y\(0\) = (-?\d+)\\\), do Euler's values "
        r"(rise|fall) from \\\(x = 0\\\) to \\\(x = (\d+)\\\) and stay (below|above) the "
        r"solution\? The steps are small and positive\.",
        said,
    )
    if not found:
        raise ValueError("a question this does not know")
    start, end = mpmath.mpf(found[1]), mpmath.mpf(found[3])
    right = []
    for name, content in q.options:
        rate = _rate_of(content[0]["tex"])
        # Steps of one size, small enough that no value jumps past where the solution goes.
        x, value, path = mpmath.mpf(0), start, [start]
        for _ in range(64):
            value += end / 64 * rate(x, value)
            x += end / 64
            path.append(value)
        close = start
        for n in range(1024):
            here = end * n / 1024
            half = close + end / 2048 * rate(here, close)
            close += end / 1024 * rate(here + end / 2048, half)
        steps = [later - now for now, later in zip(path, path[1:])]
        rising = all(step > 0 for step in steps)
        falling = all(step < 0 for step in steps)
        if (rising if found[2] == "rise" else falling) and (
            path[-1] < close if found[4] == "below" else path[-1] > close
        ):
            right.append(name)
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
        est_seconds={"easy": 100, "medium": 120, "hard": 130},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("medium",),
        draw=draw_choice,
        solve=solve_choice_form,
        count=16,  # four questions on either family: more variants change only the numbers
        est_seconds={"medium": 90},
        author=AUTHOR,
    ),
]


def _from_slopes(q) -> mpmath.mpf:
    """Two steps with the slopes read from the table."""
    said = re.fullmatch(
        r"The function \\\(f\\\) has \\\(f\(1\) = (\d+)\\\)\. The table gives values of its "
        r"derivative\.",
        plain_text(q.stem[:1]),
    )
    (table,) = [block for block in q.stem if block["type"] == "table"]
    at, slopes = (
        [mpmath.mpf(re.search(r"\d+(?:\.\d+)?", cell)[0]) for cell in row[1:]]
        for row in (table["columns"], table["rows"][0])
    )
    value, step = mpmath.mpf(said[1]), mpmath.mpf(1) / 2
    for point in (1, 1 + step):
        value += step * slopes[at.index(point)]
    return _round(value)


def _size_of_step(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"The function \\\(y\\\) solves \\\((.*)\\\) with \\\(y\((\d+)\) = (\d+)\\\)\. One step of "
        r"Euler's method of size \\\(h\\\) gives the approximation \\\((\d+\.\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    rate = _rate_of(said[1])
    x, y, reached = mpmath.mpf(said[2]), mpmath.mpf(said[3]), mpmath.mpf(said[4])
    return _round(mpmath.findroot(lambda h: y + h * rate(x, y) - reached, mpmath.mpf("0.5")))


def _exact_start(q) -> mpmath.mpf:
    """The start from which one long step and two short ones end at the same value."""
    said = re.fullmatch(r"Consider \\\((.*)\\\)\.", plain_text(q.stem[:1]))
    rate = _rate_of(said[1])

    def gap(start):
        return _stepped(rate, 0, start, mpmath.mpf(1), 1) - _stepped(
            rate, 0, start, mpmath.mpf(1), 2
        )

    return _round(mpmath.findroot(gap, mpmath.mpf("0.3")))


def _tangent(q) -> str:
    """The line's value from the equation at the point, against the solution followed in very
    small steps."""
    said = re.fullmatch(
        r"Let \\\(y = f\(x\)\\\) be the solution of \\\((.*?)\\\) with "
        r"\\\(f\((\d+)\) = (\d+)\\\)\. The second derivative of \\\(f\\\) does not change sign for "
        r"\\\(\2 \\le x \\le (\d+\.\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    rate = _rate_of(said[1])
    x, y, end = mpmath.mpf(said[2]), mpmath.mpf(said[3]), mpmath.mpf(said[4])
    line = y + (end - x) * rate(x, y)
    truth = _stepped(rate, x, y, end, 4000)
    right = []
    for name, content in q.options.items():
        found = re.fullmatch(
            r"The approximation is \\\((.*?)\\\), and it is too (large|small)\.", content[0]["text"]
        )
        if abs(mpmath.mpf(found[1]) - line) < mpmath.mpf("1e-9") and (found[2] == "large") == (
            line > truth
        ):
            right.append(name)
    (name,) = right
    return name


def _euler(f, x0, y0, x1, n: int) -> mpmath.mpf:
    x, y = mpmath.mpf(x0), mpmath.mpf(y0)
    h = (mpmath.mpf(x1) - x) / n
    for _ in range(n):
        x, y = x + h, y + h * f(x, y)
    return y


def _rule_of_the_polygon(q) -> str:
    (curve,), _ = deep.drawn_points(SKILL, q.stem[0])
    points = [
        (mpmath.nint(mpmath.mpf(x) * 10) / 10, mpmath.nint(mpmath.mpf(y) * 10) / 10)
        for x, y in curve
    ]

    def same(text):
        f = deep.rate(text.split(" = ", 1)[1])
        return all(
            abs(_euler(f, x0, y0, x1, 1) - y1) < 1e-6
            for (x0, y0), (x1, y1) in zip(points, points[1:])
        )

    return deep.pick(q, same)


def _slope_of_the_step(q) -> mpmath.mpf:
    x0, y0, x1, y1 = map(
        mpmath.mpf,
        deep.shown(q, r"point \\\(\(([\d.]+), ([\d.]+)\)\\\) to \\\(\(([\d.]+), ([\d.]+)\)"),
    )
    return (y1 - y0) / (x1 - x0)


def _from_the_grid(q) -> mpmath.mpf:
    """The steps, each with its slope from the row and column of the point reached."""
    head, *body = deep.rows(q)
    across = [deep.number(cell.split("=")[1]) for cell in head[1:]]
    slope = {
        (x, deep.number(row[0].split("=")[1])): deep.number(value)
        for row in body
        for x, value in zip(across, row[1:])
    }
    x, y = mpmath.mpf(0), deep.number(deep.shown(q, r"y\(0\) = (\d+)")[0])
    step = mpmath.mpf(1) / int(deep.shown(q, r"with (\d+) steps")[0])
    while x < 1:
        x, y = x + step, y + step * slope[x, y]
    return y


def _limit_of_the_estimates(q) -> mpmath.mpf:
    (rate,) = deep.shown(q, r"\\frac\{dy\}\{dx\} = (.*?)\\\)")
    f = deep.rate(rate)
    (start,) = deep.shown(q, r"y\(0\) = (\d+)")
    row = [_euler(f, 0, int(start), 1, 50 * 2**j) for j in range(5)]
    for order in range(1, 5):
        row = [(2**order * b - a) / (2**order - 1) for a, b in zip(row, row[1:])]
    return mpmath.nint(row[0] * 1000) / 1000


def _tangent_less_curve(q) -> mpmath.mpf:
    (curve,), _ = deep.drawn_points(SKILL, q.stem[0])
    raw = (_CONTENT / SKILL / q.stem[0]["src"]).read_text()
    across = _scale(_X_TICK.findall(raw))
    up = _scale([(float(at) - 4, text) for at, text in _Y_TICK.findall(raw) if text != "0"])
    line = re.search(
        r'class="tangent" x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)"', raw
    )
    estimate, true = up(float(line[4])), curve[-1][1]
    (end,) = deep.shown(q, r"to \\\(x = (\d+)\\\)")
    if round(across(float(line[3]))) != int(end) or round(curve[-1][0]) != int(end):
        raise ValueError("the figure ends elsewhere")
    return mpmath.nint(mpmath.mpf(estimate - true) * 100) / 100


def _largest_step(q) -> mpmath.mpf:
    (rate,) = deep.shown(q, r"\\frac\{dy\}\{dx\} = (.*?)\\\)")
    f = deep.rate(rate)
    low, high = mpmath.mpf(0), mpmath.mpf(2)
    for _ in range(50):
        h = (low + high) / 2
        ok = all(_euler(f, 0, 4, n * h, n) >= 0 for n in range(1, 6))
        low, high = (h, high) if ok else (low, h)
    return mpmath.nint(low * 1000) / 1000


def _four_less_two(q) -> mpmath.mpf:
    values = deep.table(q)["g(x)"]

    def f(x, y):
        return values[x]

    (end,) = deep.shown(q, r"estimates \\\(y\((\d+)\)\\\)")
    return _euler(f, 0, 0, int(end), 4) - _euler(f, 0, 0, int(end), 2)


def _step_from_the_gap(q) -> mpmath.mpf:
    (rate,) = deep.shown(q, r"\\frac\{dy\}\{dx\} = (.*?)\\\)")
    f = deep.rate(rate)
    (start,) = deep.shown(q, r"y\(0\) = (\d+)")
    (gap,) = deep.shown(q, r"differ by ([\d.]+)\.")

    def apart(h):
        return abs(_euler(f, 0, int(start), h, 2) - _euler(f, 0, int(start), h, 1)) - mpmath.mpf(
            gap
        )

    return mpmath.nint(mpmath.findroot(apart, 1) * 10**6) / 10**6


CHECKS = {
    "s01": when_asked(
        r"Use Euler's method with 2 steps of equal size to approximate \(f(2)\).", _from_slopes
    ),
    "s03": when_asked(r"What is \(h\)?", _size_of_step),
    "s04": when_asked(
        r"For which value of \(y(0)\) does Euler's method give the exact value of the solution "
        "after every step, whatever the step size?",
        _exact_start,
    ),
    "s05": when_asked(
        r"The line tangent to the graph of \(f\) at \(x = 2\) is used to approximate \(f(2.2)\). "
        "Which gives the approximation and says how it compares with \\(f(2.2)\\)?",
        _tangent,
    ),
    "s07": when_asked(
        "Which equation was used?",
        _rule_of_the_polygon,
        r"The figure shows the points that Euler's method gives with step size 1, starting at "
        r"\((0, 1)\).",
    ),
    "s08": when_asked(r"What is the value of \(\frac{dy}{dx}\) at \((0, 2)\)?", _slope_of_the_step),
    "s10": when_asked(
        r"What does Euler's method with 2 steps of equal size give for \(y(1)\)?", _from_the_grid
    ),
    "s11": when_asked(
        r"What number do the estimates approach as \(n \to \infty\)? Give a decimal to three "
        "places.",
        _limit_of_the_estimates,
        r"Euler's method with \(n\) equal steps estimates \(y(1)\) for "
        r"\(\frac{dy}{dx} = y\), \(y(0) = 1\).",
    ),
    "s12": when_asked(
        r"What is \(E - f(3)\)?",
        _tangent_less_curve,
        r"The graph shows a solution \(f\) and its tangent line at \(x = 1\). One "
        r"step of Euler's method goes from \(x = 1\) to \(x = 3\) and gives the estimate "
        r"\(E\) of \(f(3)\).",
    ),
    "s13": when_asked(
        r"What is the largest \(h\) for which no value is negative? Give a decimal to three "
        "places.",
        _largest_step,
    ),
    "s15": when_asked(
        r"Euler's method estimates \(y(2)\). By how much does the value with 4 steps exceed the "
        "value with 2 steps? Give a fraction or a decimal.",
        _four_less_two,
        r"\(\frac{dy}{dx} = g(x)\) and \(y(0) = 0\). The table gives values of " r"\(g\).",
    ),
    "s16": when_asked(r"The two estimates differ by 0.32. What is \(h > 0\)?", _step_from_the_gap),
}
