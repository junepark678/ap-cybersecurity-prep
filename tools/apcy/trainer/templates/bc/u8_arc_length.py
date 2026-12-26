r"""Variants for Calculus BC, ``bc-u8-arc-length``.

``t1`` mixes typed lengths and choices of an integral. Easy: the length of a segment of a line
given as a curve; the integral for a curve described through a power. Medium: the length of a
curve whose slope is a root; the integral through an exponential, a sine or a cosine. Hard: a
curve for which 1 + (dy/dx)^2 is a perfect square; the integral for a curve x = g(y) between two
points.

The easy and medium choice forms print one function P and say what it is: the curve itself, its
slope, or the square of its slope. The options put P'^2, P^2, P and P' beside the 1, so each of
the three readings has its own option and the other options are what a student gets who takes the
function for the slope, leaves a square out or differentiates a slope. In the hard one the stem
gives g or g' and two points; the two limits are the values of x or of y of the points, and the
root holds the given function or the other of g and g'. Both sets of stems use the same functions,
so the shape of an option does not say whether it is the derivative.

``draw`` integrates by formula. ``solve`` reads the printed curve, differentiates it by numbers
and integrates the root by quadrature.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction
from random import Random

import mpmath

from apcy import bc_calc_expr
from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, plain_text
from apcy.trainer.templates.bc._shared import drawn, match, unprinted, work
from apcy.trainer.templates.bc._u5_u8 import CONTENT, asked, drawn_curve
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, settled

SKILL = "bc-u8-arc-length"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SQUARE = "derivative-not-squared"
FUNCTION = "function-for-derivative"
CURVE = "wrong-curve"

LENGTH = r"What is the length of the curve \({}\) from \({} = {}\) to \({} = {}\)?"
OF_F = r"Let \(f(x) = {}\)."
SLOPE = r"Let \(g\) be a function with \(g'(x) = {}\)."
SQUARED_SLOPE = r"Let \(g\) be a function with \(\left(g'(x)\right)^{{2}} = {}\)."
ASKED = r"Which integral gives the length of the graph of \({}\) for \({} \le x \le {}\)?"
SLOPE_IN_Y = r"Let \(g\) be a function with \(g'(y) = {}\)."
TURNED = (
    r"Which integral gives the length of the curve \(x = {}\) from the point \(({}, {})\) to "
    r"the point \(({}, {})\)?"
)
# (rise, run, slant) of the lines
LINES = ((3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25))


def _squared(inside: str) -> str:
    if re.fullmatch(r"\d+|[xy]", inside):
        return f"{inside}^{{2}}"
    return rf"\left({inside}\right)^{{2}}"


def _length_of(a, b, inside: str, var: str) -> str:
    """The integral of the root of 1 plus ``inside``."""
    plus = f"1 - {inside[1:]}" if inside.startswith("-") else f"1 + {inside}"
    return rf"\int_{{{a}}}^{{{b}}} \sqrt{{{plus}}}\,d{var}"


def _apart(expressions: list) -> None:
    """Refuses options that the engine cannot evaluate or that have one value."""
    try:
        values = [mathread.read_expr(e)() for e in expressions]
    except mathread.ReadError as error:
        raise Reject("an integral too sharp to check") from error
    if any(abs(x - y) < mpmath.mpf("0.01") for i, x in enumerate(values) for y in values[:i]):
        raise Reject("two curves of one length")


def _one_function(
    rng: Random, stems: tuple, printed: str, slope: str, a: str, b: str, identity: str
) -> Draft:
    """One function P, which the stem calls the curve, its slope or the square of its slope.
    ``slope`` is P', and P >= 0 and P' >= -1 from a to b, so that all four roots are real."""
    asked = rng.choice(stems)
    insides = (_squared(slope), _squared(printed), printed, slope)
    expressions = [_length_of(a, b, inside, "x") for inside in insides]
    _apart(expressions)
    opening, letter, right, step = {
        "curve": (OF_F, "f", 0, "f is the curve itself: differentiate it and square the result."),
        "slope": (SLOPE, "g", 1, "The given function is the slope: square it."),
        "square": (SQUARED_SLOPE, "g", 2, "The square of the slope is given: add 1 to it."),
    }[asked]
    wrong = {
        "curve": {
            1: ("This puts the function itself where its derivative belongs.", FUNCTION),
            2: ("The function is neither differentiated nor squared.", FUNCTION),
            3: ("The derivative has to be squared.", SQUARE),
        },
        "slope": {
            0: ("This differentiates, but the slope is already given.", CURVE),
            2: ("The slope has to be squared.", SQUARE),
            3: ("This differentiates the slope and does not square it.", CURVE),
        },
        "square": {
            0: ("This differentiates and squares, but the square of the slope is given.", CURVE),
            1: ("The given function is the square already: do not square it again.", SQUARE),
            3: ("This differentiates, but the square of the slope is given.", CURVE),
        },
    }[asked]
    rows = [(rf"\({expressions[right]}\)", step, None)]
    rows += [(rf"\({expressions[i]}\)", *wrong[i]) for i in sorted(wrong)]
    return four(
        [opening.format(printed), ASKED.format(letter, a, b)],
        rows,
        work(step + " The length is the integral of the root of 1 plus it.", expressions[right]),
        identity=f"{identity} {asked}",
    )


# -- easy -------------------------------------------------------------------


def _e_line(rng: Random) -> Draft:
    rise, run, slant = rng.choice(LINES)
    times, a = rng.randint(1, 4), rng.choice((0, 0, 1, 2, -3))
    b = a + run * times
    sign = rng.choice((1, -1))
    start = rng.randint(-6, 7)
    line = mathwrite.linear(Fraction(sign * rise, run), start)
    wide, tall = run * times, rise * times
    slips = [
        (wide + tall, "This adds the run and the rise. The length is along the slant.", None),
        (tall, "This is only the change in height.", FUNCTION),
        (
            wide * (1 + Fraction(rise, run) ** 2),
            "The root is missing: integrate the root of 1 plus the slope squared.",
            SQUARE,
        ),
    ]
    return number(
        [LENGTH.format(f"y = {line}", "x", a, "x", b)],
        slant * times,
        slips,
        work(
            "The slope is constant, so the integrand is one number.",
            rf"\sqrt{{1 + \left({mathwrite.number(Fraction(sign * rise, run))}\right)^{{2}}}}"
            rf" \cdot {wide} = {slant * times}",
        ),
        identity=f"line {rise} {run}",
    )


def _e_one(rng: Random) -> Draft:
    shape = rng.choice(("2", "3", "4", "5", "6", "3/2", "5/2", "1/2", "-1", "-2"))
    m = rng.randint(1, 3)
    low, widest = rng.choice((0, 1)), 3
    if shape == "1/2":
        printed = mathwrite.term(m, r"\sqrt{x}")
        slope, low = rf"\frac{{{m}}}{{2\sqrt{{x}}}}", 1
    elif shape == "-1":
        # the slope stays above -1 from x = 2 on
        printed, slope, low = rf"\frac{{{m}}}{{x}}", rf"-\frac{{{m}}}{{x^{{2}}}}", 2
    elif shape == "-2":
        printed, slope, low = rf"\frac{{{m}}}{{x^{{2}}}}", rf"-\frac{{{2 * m}}}{{x^{{3}}}}", 2
    elif shape == "3/2":
        printed = mathwrite.term(m, r"x^{\frac{3}{2}}")
        slope = mathwrite.term(Fraction(3 * m, 2), r"\sqrt{x}")
    elif shape == "5/2":
        printed = mathwrite.term(m, r"x^{\frac{5}{2}}")
        slope = mathwrite.term(Fraction(5 * m, 2), r"x^{\frac{3}{2}}")
    else:
        n = int(shape)
        printed = mathwrite.term(m, f"x^{{{n}}}")
        slope = mathwrite.term(m * n, mathwrite.power("x", n - 1))
        widest = 3 if n < 5 else 1
    high = low + rng.randint(1, widest)
    identity = f"one power {shape}"
    readings = ("curve", "slope", "square")
    return _one_function(rng, readings, printed, slope, str(low), str(high), identity)


# -- medium -----------------------------------------------------------------


def _m_root(rng: Random) -> Draft:
    kind = rng.choice(("plain", "moved", "square"))
    if kind == "plain":
        a, b = sorted(rng.sample((0, 3, 8, 15, 24, 35), 2))
        curve = r"y = \frac{2}{3}x^{\frac{3}{2}}"
        low, high = 1 + a, 1 + b
    elif kind == "moved":
        a, b = sorted(rng.sample((1, 4, 9, 16, 25, 36), 2))
        curve = r"y = \frac{2}{3}\left(x - 1\right)^{\frac{3}{2}}"
        low, high = a, b
    else:
        a = rng.randint(0, 3)
        b = a + rng.randint(1, 4)
        curve = r"y = \frac{1}{3}\left(x^{2} + 2\right)^{\frac{3}{2}}"
    if kind == "square":
        key = Fraction(b**3 - a**3, 3) + (b - a)
        slips = [
            (Fraction(b**3 - a**3, 3), r"The root of \((x^{2} + 1)^{2}\) is \(x^{2} + 1\).", None),
            (
                Fraction(b**5 - a**5, 5) + Fraction(2 * (b**3 - a**3), 3) + (b - a),
                "The root is missing: take the root of 1 plus the slope squared.",
                SQUARE,
            ),
        ]
        step = r"y' = x\sqrt{x^{2} + 2},\quad 1 + (y')^{2} = \left(x^{2} + 1\right)^{2}"
        inside = r"\left(x^{2} + 1\right)"
    else:
        cube = lambda v: int(mpmath.nint(mpmath.sqrt(v))) ** 3  # noqa: E731
        key = Fraction(2 * (cube(high) - cube(low)), 3)
        slope = a if kind == "plain" else a - 1
        slips = [
            (
                cube(high) - cube(low),
                r"Integrating a root gives a factor of \(\frac{2}{3}\).",
                None,
            ),
            (
                (b - a) + Fraction((b - a) * (b + a - (0 if kind == "plain" else 2)), 2),
                "The root is missing: take the root of 1 plus the slope squared.",
                SQUARE,
            ),
        ]
        if slope == 0 and kind == "plain":
            slips.append(
                (Fraction(2 * cube(high), 3), "Subtract the value at the lower limit.", None)
            )
        step, inside = {
            "plain": (r"y' = \sqrt{x},\quad 1 + (y')^{2} = 1 + x", r"\sqrt{1 + x}"),
            "moved": (r"y' = \sqrt{x - 1},\quad 1 + (y')^{2} = 1 + (x - 1) = x", r"\sqrt{x}"),
        }[kind]
    return number(
        [LENGTH.format(curve, "x", a, "x", b)],
        key,
        slips,
        work(
            "Differentiate, then simplify what stands under the root.",
            step,
            rf"\int_{{{a}}}^{{{b}}} {inside}\,dx = {mathwrite.number(key)}",
        ),
        identity=f"root {kind} {a} {b}",
        places=True,
    )


def _m_one(rng: Random) -> Draft:
    kind = rng.choice(("exp", "sin", "cos"))
    k = rng.randint(2, 4 if kind == "exp" else 5)
    if kind == "exp":
        printed = f"e^{{{k}x}}"
        slope, a, b = mathwrite.term(k, printed), "0", str(rng.randint(1, 2) if k < 4 else 1)
    else:
        # up to a quarter of a wave on the side where the function is positive and the slope
        # never below -1
        quarter = rf"\frac{{\pi}}{{{2 * k}}}"
        if kind == "sin":
            printed, slope = rf"\sin {k}x", mathwrite.term(k, rf"\cos {k}x")
            a, b = "0", quarter
        else:
            printed, slope = rf"\cos {k}x", mathwrite.term(-k, rf"\sin {k}x")
            a, b = f"-{quarter}", "0"
    return _one_function(rng, ("curve", "slope", "square"), printed, slope, a, b, f"one {kind} {k}")


# -- hard -------------------------------------------------------------------


# (curve in x or y, the length's primitive as {power: coefficient}, the two terms of the slope)
SQUARES = (
    (
        r"\frac{%s^{3}}{6} + \frac{1}{2%s}",
        {3: Fraction(1, 6), -1: Fraction(-1, 2)},
        (r"\frac{%s^{2}}{2}", r"\frac{1}{2%s^{2}}"),
    ),
    (
        r"\frac{%s^{4}}{8} + \frac{1}{4%s^{2}}",
        {4: Fraction(1, 8), -2: Fraction(-1, 4)},
        (r"\frac{%s^{3}}{2}", r"\frac{1}{2%s^{3}}"),
    ),
    (
        r"\frac{%s^{3}}{3} + \frac{1}{4%s}",
        {3: Fraction(1, 3), -1: Fraction(-1, 4)},
        (r"%s^{2}", r"\frac{1}{4%s^{2}}"),
    ),
)


def _h_perfect(rng: Random) -> Draft:
    which = rng.randrange(3)
    pattern, primitive, slope = SQUARES[which]
    var = rng.choice(("x", "x", "y"))
    one, two = (part % var for part in slope)
    a = rng.randint(1, 2)
    b = a + rng.randint(1, 4)
    if which == 1 and b > 3:
        raise Reject("heavy numbers")
    name = "y" if var == "x" else "x"
    curve = f"{name} = " + pattern % (var, var)
    key = sum(c * (Fraction(b) ** p - Fraction(a) ** p) for p, c in primitive.items())
    height = sum(abs(c) * (Fraction(b) ** p - Fraction(a) ** p) for p, c in primitive.items())
    slips = [
        (height, "This is the change in the curve itself, not its length.", FUNCTION),
        (
            sum(
                abs(c) * (Fraction(b) ** p - Fraction(a) ** p)
                for p, c in primitive.items()
                if p > 0
            ),
            r"Both terms of the root \(u + \frac{1}{4u}\) have to be integrated.",
            None,
        ),
    ]
    return number(
        [LENGTH.format(curve, var, a, var, b)],
        key,
        slips,
        work(
            "1 plus the slope squared is the square of a sum, so the root comes out.",
            rf"1 + \left({one} - {two}\right)^{{2}} = \left({one} + {two}\right)^{{2}}",
            rf"\int_{{{a}}}^{{{b}}} \left({one} + {two}\right)\,d{var} = {mathwrite.number(key)}",
        ),
        identity=f"square {which} {a} {b}",
        places=True,
    )


# x = g(y), or g' alone: the same functions serve as either, so neither the root nor its
# derivative is the likelier one. (printed, derivative, value, integral, pairs of y for g,
# pairs of y whose integral is whole)
def _turned_shapes() -> tuple:
    steps = ((1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (2, 5), (3, 4), (3, 5))
    squares = ((1, 4), (1, 9), (1, 16), (4, 9), (4, 16), (9, 16))
    cubes = ((1, 8), (1, 27), (1, 64), (8, 27), (8, 64), (27, 64))
    return (
        (
            "y^{2}",
            "2y",
            lambda y: y**2,
            lambda y: Fraction(y**3, 3),
            steps,
            ((1, 4), (2, 5), (3, 6), (1, 7)),
        ),
        (
            "y^{3}",
            "3y^{2}",
            lambda y: y**3,
            lambda y: Fraction(y**4, 4),
            ((1, 2), (1, 3), (2, 3)),
            ((1, 3), (2, 4), (3, 5), (1, 5)),
        ),
        (
            r"\sqrt{y}",
            r"\frac{1}{2\sqrt{y}}",
            math.isqrt,
            lambda y: Fraction(2 * math.isqrt(y) ** 3, 3),
            squares,
            ((1, 16), (4, 25), (9, 36), (16, 49)),
        ),
        (
            r"y^{\frac{1}{3}}",
            r"\frac{1}{3y^{\frac{2}{3}}}",
            lambda y: round(y ** (1 / 3)),
            lambda y: Fraction(3 * round(y ** (1 / 3)) ** 4, 4),
            cubes,
            ((1, 27), (8, 64)),
        ),
    )


# The shapes a stem draws from, weighted against two rules of guessing: the shorter limits (a root
# has x-values below its y-values) and the shorter function.
CURVE_PICKS, GIVEN_PICKS = (2, 2, 3, 3, 0, 1), (0, 0, 0, 1, 2, 3)


def _h_turned(rng: Random) -> Draft:
    given = rng.random() < 0.5  # the stem gives g', not g
    shape = rng.choice(GIVEN_PICKS if given else CURVE_PICKS)
    printed, slope, value, total, points, whole = _turned_shapes()[shape]
    y1, y2 = rng.choice(whole if given else points)
    if given:
        x1 = rng.randint(0, 9)
        x2 = x1 + total(y2) - total(y1)
        derivative, other = printed, slope
        stem = [SLOPE_IN_Y.format(printed), TURNED.format("g(y)", x1, y1, x2, y2)]
    else:
        x1, x2 = value(y1), value(y2)
        derivative, other = slope, printed
        stem = [TURNED.format(printed, x1, y1, x2, y2)]
    inside, taken = _squared(derivative), _squared(other)
    in_y, in_x = (str(y1), str(y2)), (str(x1), str(x2))
    expressions = [
        _length_of(*ends, what, "y") for what in (inside, taken) for ends in (in_y, in_x)
    ]
    _apart(expressions)
    unlike = (
        ("This differentiates again, but the slope is already given.", CURVE)
        if given
        else ("This puts g itself where its derivative belongs.", FUNCTION)
    )
    told = (
        ("The limits are values of y, and the root holds the derivative.", None),
        ("These limits are values of x. The integral is in y.", CURVE),
        unlike,
        ("These limits are values of x, and the root does not hold g'.", CURVE),
    )
    rows = [(rf"\({text}\)", *why) for text, why in zip(expressions, told)]
    return four(
        stem,
        rows,
        work(
            rf"The curve is x as a function of y: integrate in y, from {y1} to {y2}, with the "
            r"derivative of x in the root.",
            expressions[0],
        ),
        identity=f"turned {'slope' if given else 'curve'} {printed} {y1} {y2}",
    )


_T1 = {
    "easy": (_e_line, _e_one),
    "medium": (_m_root, _m_one),
    "hard": (_h_perfect, _h_turned),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T1[level]], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_PLACES = " Give a fraction or a decimal to three places."


def _long(f, a, b):
    slope = lambda t: mpmath.diff(f, t)  # noqa: E731
    return mpmath.quad(lambda t: mpmath.sqrt(1 + slope(t) ** 2), [a, b], maxdegree=5)


def _slope(line: str) -> tuple:
    """(letter of the curve, its slope) from the paragraph that describes it."""
    if found := re.fullmatch(r"Let \\\(f\(x\) = " + _TEX + r"\\\)\.", line):
        f = function(found[1])
        return "f", lambda t: mpmath.diff(f, t)
    if found := re.fullmatch(
        r"Let \\\(g\\\) be a function with \\\(g'\(x\) = " + _TEX + r"\\\)\.", line
    ):
        return "g", function(found[1])
    found = match(
        r"Let \\\(g\\\) be a function with \\\(\\left\(g'\(x\)\\right\)\^\{2\} = "
        + _TEX
        + r"\\\)\.",
        line,
    )
    squared = function(found[1])

    def slope(t):
        value = squared(t)
        if value < -mpmath.mpf("1e-9"):
            raise ValueError("a square that is below 0")
        return mpmath.sqrt(max(value, 0))

    return "g", slope


def _chosen(q: Printed, slope, low, high) -> list:
    truth = mpmath.quad(lambda t: mpmath.sqrt(1 + slope(t) ** 2), [low, high], maxdegree=5)
    return [
        identifier
        for identifier, content in q.options
        if abs(mathread.read_expr(formulas(content)[0])() - truth)
        < mpmath.mpf("1e-4") * max(1, truth)
    ]


def solve(q: Printed):
    last = plain_text([q.stem[-1]]).removesuffix(_PLACES)
    if found := re.fullmatch(
        r"What is the length of the curve \\\([xy] = " + _TEX + r"\\\) from \\\(([xy]) = "
        r"(-?\d+)\\\) to \\\([xy] = (-?\d+)\\\)\?",
        last,
    ):
        f = function(found[1], found[2])
        length = _long(f, int(found[3]), int(found[4]))
        return Fraction(float(length)).limit_denominator(2000)
    if found := re.fullmatch(
        r"Which integral gives the length of the curve \\\(x = " + _TEX + r"\\\) from the point "
        r"\\\(\(" + _TEX + r", (\d+)\)\\\) to the point \\\(\(" + _TEX + r", (\d+)\)\\\)\?",
        last,
    ):
        low, high = int(found[3]), int(found[5])
        ends = [mathread.read_expr(found[i])() for i in (2, 4)]
        if found[1] == "g(y)":
            given = match(
                r"Let \\\(g\\\) be a function with \\\(g'\(y\) = " + _TEX + r"\\\)\.",
                plain_text(q.stem[:1]),
            )
            slope = function(given[1], "y")
            if not mathread.close(ends[1] - ends[0], mpmath.quad(slope, [low, high])):
                raise ValueError("two points that are not on one such curve")
            return _chosen(q, slope, low, high)
        g = function(found[1], "y")
        if not all(mathread.close(x, g(mpmath.mpf(y))) for x, y in zip(ends, (low, high))):
            raise ValueError("a point that is not on the curve")
        return _chosen(q, lambda y: mpmath.diff(g, y), low, high)
    letter, slope = _slope(plain_text(q.stem[:1]))
    found = match(
        r"Which integral gives the length of the graph of \\\(([fg])\\\) for \\\("
        + _TEX
        + r" \\le x \\le "
        + _TEX
        + r"\\\)\?",
        last,
    )
    if found[1] != letter:
        raise ValueError("a curve that the question did not describe")
    low, high = (mathread.read_expr(found[i])() for i in (2, 3))
    return _chosen(q, slope, low, high)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 60, "medium": 100, "hard": 120},
        # seven slopes make seven segments
        count={"easy": 17, "medium": 40, "hard": 40},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------


def _exact(value) -> Fraction:
    return Fraction(float(value)).limit_denominator(1000)


def _values(q) -> dict:
    return {i: mathread.read_expr(formulas(c)[0])() for i, c in q.options.items()}


def _only(found: list) -> str:
    (identifier,) = found
    return identifier


def _s01(q, found) -> str:
    wanted = mathread.read_expr(found[1])()
    a, b = int(found[2]), int(found[3])
    return _only(
        [
            identifier
            for identifier, content in q.options.items()
            if abs(_long(function(formulas(content)[0].split("=")[1]), a, b) - wanted)
            < mpmath.mpf("1e-6")
        ]
    )


def _s02(q, found) -> Fraction:
    slope = mathread.read_expr(found[1])()
    a, b = int(found[2]), int(found[3])
    return _exact(_long(lambda x: slope * x, a, b))


def _s03(q, found) -> Fraction:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    points = [(int(x), mpmath.sqrt(1 + mpmath.mpf(str(d)) ** 2)) for x, d in rows]
    return _exact(sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(points, points[1:])))


def _s04(q, found) -> str:
    f = function(found[1])
    a, b = 0, mpmath.pi / 4
    truth = _long(f, a, b)
    return _only([i for i, v in _values(q).items() if abs(v - truth) < mpmath.mpf("1e-6")])


def _s06(q, found) -> int:
    squared = function(found[2])
    start = int(found[1])
    slope = lambda x: mpmath.sqrt(squared(x) - 1)  # noqa: E731
    return settled(start + mpmath.quad(slope, [0, int(found[3])]))


def _s07(q, found) -> str:
    f = function(found[1], "y")
    truth = _long(f, int(found[2]), mpmath.e)
    return _only([i for i, v in _values(q).items() if abs(v - truth) < mpmath.mpf("1e-6")])


def _s08(q, found) -> Fraction:
    points = drawn_curve(SKILL, q, "f")
    a, b = int(found[1]), int(found[2])
    if (round(points[0][0]), round(points[-1][0])) != (a, b):
        raise ValueError("the graph does not span the interval")
    total = sum(math.dist(p, r) for p, r in zip(points, points[1:]))
    return Fraction(round(total, 2)).limit_denominator(100)


def _closest(q, value) -> str:
    (identifier,) = [
        identifier
        for identifier, content in q.options.items()
        if abs(_printed_value(plain_text(content)) - value) < 1e-6
    ]
    return identifier


def _printed_value(text: str):
    return mathread.read_expr(text.removeprefix("\\(").removesuffix("\\)"))()


def _s09(q, found) -> str:
    f = function(found[1])
    a, b = int(found[2]), int(found[3])
    length = mpmath.quad(lambda x: mpmath.sqrt(1 + mpmath.diff(f, x) ** 2), [a, (a + b) / 2, b])
    # the slope is unbounded at the end of a quarter circle, so compare to four places
    (identifier,) = [
        identifier
        for identifier, content in q.options.items()
        if abs(_printed_value(plain_text(content)) - length) < 1e-3
    ]
    return identifier


def _s10(q, found) -> str:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    spec = (CONTENT / SKILL / figure["src"]).with_suffix(".yaml").read_text(encoding="utf-8")
    graphs = dict(re.findall(r"^  ([A-D]): (.+)$", spec, re.M))
    a, left, b, right = (int(found[i]) for i in (1, 2, 3, 4))
    lengths = {}
    for letter, text in graphs.items():
        f = bc_calc_expr.compile_expr(text.strip("'"), ("x",))
        xs = [a + (b - a) * i / 4000 for i in range(4001)]
        points = [(x, f(x)) for x in xs]
        if abs(f(a) - left) > 1e-6 or abs(f(b) - right) > 1e-6:
            raise ValueError("a graph has other ends")
        lengths[letter] = sum(math.dist(p, r) for p, r in zip(points, points[1:]))
    longest = max(lengths, key=lengths.get)
    others = max(v for k, v in lengths.items() if k != longest)
    if lengths[longest] < 1.2 * others:
        raise ValueError("no graph is clearly longest")
    (identifier,) = [i for i, c in q.options.items() if plain_text(c) == f"Graph {longest}"]
    return identifier


def _s11(q, found) -> str:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    spec = (CONTENT / SKILL / figure["src"]).with_suffix(".yaml").read_text(encoding="utf-8")
    ends = [(int(found[1]), int(found[2])), (int(found[3]), int(found[4]))]
    low, high = ends[0][0], ends[1][0]
    truth = 0
    for text in re.findall(r"expr: (.+)", spec):
        f = bc_calc_expr.compile_expr(text.strip("'"), ("x",))
        if any(abs(f(x) - y) > 1e-9 for x, y in ends):
            raise ValueError("a side has other ends")
        truth += mpmath.quad(lambda x: mpmath.sqrt(1 + mpmath.diff(f, x) ** 2), [low, high])
    right = []
    option = r"\\\((?:(.+?) \+ )?\\int_\{(-?\d+)\}\^\{(\d+)\} \\sqrt\{1 \+ (.+?)\}\\,dx\\\)"
    for identifier, content in q.options.items():
        side, a, b, under = re.fullmatch(option, plain_text(content)).groups()
        inside = function(under)
        value = mpmath.quad(lambda x: mpmath.sqrt(1 + inside(x)), [int(a), int(b)])
        if side:
            value += mathread.read_expr(side)()
        if abs(value - truth) < 1e-6:
            right.append(identifier)
    (identifier,) = right
    return identifier


def _s12(q, found) -> Fraction:
    inner = function(found[3], "t")
    a, b = int(found[4]), int(found[5])
    return settled(mpmath.quad(lambda x: mpmath.sqrt(1 + inner(x) ** 2), [a, b]))


def _s13(q, found) -> str:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    values = {int(x): int(y) for x, y in table["rows"]}
    turn, after, level = int(found[1]), int(found[2]), int(found[3])
    xs = sorted(values)
    rises = [values[x] for x in xs if x <= turn]
    falls = [values[x] for x in xs if x >= after]
    if turn != after or rises != sorted(rises) or falls != sorted(falls, reverse=True):
        raise ValueError("the table does not rise and then fall")
    low, high = (x for x in xs if values[x] == level)
    option = (
        r"\\\(\\int_\{(\d+)\}\^\{(\d+)\} \\sqrt\{1 \+ \\left\((f'?)\(x\)\\right\)\^\{2\}\}\\,dx\\\)"
    )
    right = []
    for identifier, content in q.options.items():
        a, b, name = re.fullmatch(option, plain_text(content)).groups()
        if (int(a), int(b), name) == (low, high, "f'"):
            right.append(identifier)
    (identifier,) = right
    return identifier


def _s16(q, found) -> str:
    start, end, finish, again = (int(found[i]) for i in (1, 2, 3, 4))
    if end != again:
        raise ValueError("two different ends")
    shortest = math.dist((0, start), (end, finish))
    (identifier,) = [
        i
        for i, content in q.options.items()
        if _printed_value(plain_text(content)) < shortest - 1e-9
    ]
    return identifier


def _s17(q, found) -> Fraction:
    power = int(found[1])

    def left(k):
        # 1 + y'^2 less the square of (power x^2 + k x^-2), at a point of the curve
        x = mpmath.mpf("1.3")
        slope = power * x ** (power - 1) - k / x**2
        return 1 + slope**2 - (power * x**2 + k / x**2) ** 2

    return settled(mpmath.findroot(left, 0.1))


CHECKS = {
    "s01": asked(
        r"For which curve does \(§\) give the length from \(x = §\) to \(x = §\)?", check=_s01
    ),
    "s02": asked(
        r"A differentiable function \(f\) has \(f'(x) = §\) for every \(x\). What is the length of "
        r"the graph of \(f\) from \(x = §\) to \(x = §\)?",
        check=_s02,
    ),
    "s03": asked(
        r"Values of the derivative of \(f\) are given in the table.",
        r"Use a trapezoidal sum with these two subintervals to estimate the length of the graph "
        r"of \(f\) from \(x = 0\) to \(x = 6\).",
        check=_s03,
    ),
    "s04": asked(
        r"Which integral gives the length of the graph of \(y = §\) from \(x = 0\) to "
        r"\(x = \frac{\pi}{4}\)?",
        check=_s04,
    ),
    "s06": asked(
        r"An increasing function \(f\) has \(f(0) = §\), and for every \(b > 0\) the length of its "
        r"graph from \(x = 0\) to \(x = b\) is \(\int_{0}^{b} \sqrt{§}\,dx\). What is \(f(§)\)?",
        check=_s06,
    ),
    "s07": asked(
        r"Which is the length of the curve \(x = §\) from \(y = §\) to \(y = e\)?", check=_s07
    ),
    "s08": asked(
        r"The graph of \(f\) shown is made of three segments. What is the length of the graph "
        r"from \(x = §\) to \(x = §\)?",
        check=_s08,
    ),
    "s09": asked(
        r"What is the length of the graph of \(y = §\) from \(x = §\) to \(x = §\)?",
        check=_s09,
    ),
    "s10": asked(
        r"Each of the four graphs runs from \((§, §)\) to \((§, §)\). Which one is longest?",
        check=_s10,
    ),
    "s11": asked(
        r"The shaded region is bounded by the curve shown and the line segment from \((§, §)\) "
        r"to \((§, §)\). Which expression gives its perimeter?",
        check=_s11,
    ),
    "s12": asked(
        r"For \(x \ge §\), let \(f(x) = \int_{§}^{x} §\,dt\). What is the length of the graph "
        r"of \(f\) from \(x = §\) to \(x = §\)? Give a fraction or a decimal to three places.",
        check=_s12,
    ),
    "s13": asked(
        r"The function \(f\) has a continuous derivative, is increasing for \(x \le §\) and is "
        r"decreasing for \(x \ge §\). The table gives some of its values. Which integral gives "
        r"the length of the part of the graph of \(f\) that lies on or above the line "
        r"\(y = §\)?",
        check=_s13,
    ),
    "s16": asked(
        r"A function \(f\) has a continuous derivative, \(f(0) = §\) and \(f(§) = §\). Which "
        r"of these cannot be the length of the graph of \(f\) from \(x = 0\) to \(x = §\)?",
        check=_s16,
    ),
    "s17": asked(
        r"Let \(y = x^{§} + \frac{k}{x}\) for \(x > 0\), where \(k\) is a positive constant. "
        r"For which \(k\) is \(1 + \left(\frac{dy}{dx}\right)^{2}\) the square of a sum of "
        r"two terms, one in \(x^{2}\) and one in \(\frac{1}{x^{2}}\)? Give a fraction or a "
        r"decimal to three places.",
        check=_s17,
    ),
}
