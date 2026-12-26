r"""Variants for Calculus BC, ``bc-u8-arc-length``.

``t1`` mixes typed lengths and choices of an integral. Easy: the length of a segment of a line
given as a curve; the integral for a curve described through a power. Medium: the length of a
curve whose slope is a root; the integral through an exponential, a sine or a cosine. Hard: a
curve for which 1 + (dy/dx)^2 is a perfect square; the integral for a curve x = g(y).

A choice form prints one function and describes the curve in one of three ways: the graph is of
the printed function (differentiate it), the function is the derivative (use it), or it is the
second derivative (integrate it). The options put the four functions of that chain inside the
root, so the two neighbors of the right one are one slip away, and each of the three askable is
the key as often as the others.

``draw`` integrates by formula. ``solve`` reads the printed curve, differentiates it by numbers
and integrates the root by quadrature.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, plain_text
from apcy.trainer.templates.bc._shared import drawn, match, unprinted, work
from apcy.trainer.templates.bc._u5_u8 import asked
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, settled

SKILL = "bc-u8-arc-length"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SQUARE = "derivative-not-squared"
FUNCTION = "function-for-derivative"
CURVE = "wrong-curve"

LENGTH = r"What is the length of the curve \({}\) from \({} = {}\) to \({} = {}\)?"
OF_F = r"Let \(f({v}) = {f}\)."
SLOPE = r"Let \(g\) be a function with \(g'({v}) = {f}\)."
SECOND = r"Let \(g\) be a function with \(g''({v}) = {f}\) and \(g'(0) = {start}\)."
ASKED = r"Which integral gives the length of the {curve} for \({a} \le {v} \le {b}\)?"
# (rise, run, slant) of the lines
LINES = ((3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25))


def _length_of(a, b, slope: str, var: str) -> str:
    return rf"\int_{{{a}}}^{{{b}}} \sqrt{{1 + \left({slope}\right)^{{2}}}}\,d{var}"


def _apart(expressions: list) -> None:
    """Refuses options that the engine cannot evaluate or that have one value."""
    try:
        values = [mathread.read_expr(e)() for e in expressions]
    except mathread.ReadError as error:
        raise Reject("an integral too sharp to check") from error
    if any(abs(x - y) < mpmath.mpf("0.01") for i, x in enumerate(values) for y in values[:i]):
        raise Reject("two curves of one length")


def _chain(rng: Random, var: str, chain: tuple, start: int, a: int, b: int, identity: str):
    """``chain`` is an antiderivative of the printed function, the function, and its first and
    second derivative; ``start`` is the value of the antiderivative at 0."""
    whole, given, first, second = chain
    # 0: the printed function is g'', 1: it is g', 2: it is the function of the curve
    asked = rng.randrange(3)
    letter = "fg"[asked != 2]
    curve = rf"graph of \({letter}\)" if var == "x" else rf"curve \(x = {letter}(y)\)"
    opening = (
        SECOND.format(v=var, f=given, start=start),
        SLOPE.format(v=var, f=given),
        OF_F.format(v=var, f=given),
    )[asked]
    expressions = [_length_of(a, b, inside, var) for inside in chain]
    _apart(expressions)
    step = (
        rf"Integrate once and use \(g'(0) = {start}\): \(g'({var}) = {whole}\).",
        rf"The slope is given: \(g'({var}) = {given}\).",
        rf"Differentiate once: \(f'({var}) = {first}\).",
    )[asked]
    short = "Integrate once more to reach the slope."
    far = "This differentiates, where the slope needs an integral."
    slips = (
        {1: (short, FUNCTION), 2: (far, CURVE), 3: (far, CURVE)},
        {
            0: ("This integrates, but the slope is already given.", CURVE),
            2: ("This differentiates, but the slope is already given.", CURVE),
            3: ("This differentiates twice, but the slope is already given.", CURVE),
        },
        {
            0: ("This integrates, where the slope needs a derivative.", CURVE),
            1: ("This puts the function itself inside. The slope is its derivative.", FUNCTION),
            3: ("This differentiates once too often.", CURVE),
        },
    )[asked]
    rows = [(rf"\({expressions[asked + 0]}\)", step, None)]
    rows += [(rf"\({expressions[i]}\)", *slips[i]) for i in range(4) if i != asked]
    return four(
        [opening, ASKED.format(curve=curve, a=a, b=b, v=var)],
        rows,
        work(
            step + " The length is the integral of the root of 1 plus its square.",
            expressions[asked],
        ),
        identity=f"{identity} {a} {b} {asked}",
    )


def _powers(rng: Random, var: str) -> tuple:
    """(the chain of m var^(n+1), its value at 0, name)."""
    m, n = rng.randint(1, 3), rng.randint(2, 4)
    c = m * (n + 1)
    chain = (
        mathwrite.term(m, f"{var}^{{{n + 1}}}"),
        mathwrite.term(c, f"{var}^{{{n}}}"),
        mathwrite.term(c * n, mathwrite.power(var, n - 1)),
        mathwrite.term(c * n * (n - 1), mathwrite.power(var, n - 2)) if n > 2 else str(c * n),
    )
    return chain, 0, f"power {n}"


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


def _e_four(rng: Random) -> Draft:
    chain, start, name = _powers(rng, "x")
    a = rng.choice((0, 1))
    b = a + rng.randint(1, 3)
    return _chain(rng, "x", chain, start, a, b, name)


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


def _transcendental(rng: Random, var: str) -> tuple:
    """(chain, value of its first member at 0, name) of an exponential, a sine or a cosine."""
    kind, k = rng.choice(("exp", "sin", "cos")), rng.randint(2, 4)
    if kind == "exp":
        e = f"e^{{{k}{var}}}"
        return tuple(mathwrite.term(k**i, e) for i in range(4)), 1, f"exp {k}"
    s, c = rf"\sin {k}{var}", rf"\cos {k}{var}"
    if kind == "sin":
        chain = (s, mathwrite.term(k, c), mathwrite.term(-(k**2), s), mathwrite.term(-(k**3), c))
        return chain, 0, f"sin {k}"
    chain = (c, mathwrite.term(-k, s), mathwrite.term(-(k**2), c), mathwrite.term(k**3, s))
    return chain, 1, f"cos {k}"


def _m_four(rng: Random) -> Draft:
    chain, start, name = _transcendental(rng, "x")
    return _chain(rng, "x", chain, start, 0, rng.randint(1, 2), name)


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


def _h_four(rng: Random) -> Draft:
    if rng.random() < 0.5:
        chain, start, name = _powers(rng, "y")
        a = rng.choice((1, 2))
        b = a + rng.randint(1, 2)
    else:
        chain, start, name = _transcendental(rng, "y")
        a, b = 0, rng.randint(1, 2)
    return _chain(rng, "y", chain, start, a, b, name)


_T1 = {
    "easy": (_e_line, _e_four),
    "medium": (_m_root, _m_four),
    "hard": (_h_perfect, _h_four),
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
    """(letter of the curve, variable, its slope) from the paragraph that describes it."""
    if found := re.fullmatch(r"Let \\\(f\(([xy])\) = " + _TEX + r"\\\)\.", line):
        f = function(found[2], found[1])
        return "f", found[1], lambda t: mpmath.diff(f, t)
    if found := re.fullmatch(
        r"Let \\\(g\\\) be a function with \\\(g'\(([xy])\) = " + _TEX + r"\\\)\.", line
    ):
        return "g", found[1], function(found[2], found[1])
    found = match(
        r"Let \\\(g\\\) be a function with \\\(g''\(([xy])\) = " + _TEX + r"\\\) and "
        r"\\\(g'\(0\) = (-?\d+)\\\)\.",
        line,
    )
    second, start = function(found[2], found[1]), int(found[3])
    return "g", found[1], lambda t: start + mpmath.quad(second, [0, t], maxdegree=4)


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
    letter, var, slope = _slope(plain_text(q.stem[:1]))
    found = match(
        r"Which integral gives the length of the (?:graph of \\\(([fg])\\\)|curve "
        r"\\\(x = ([fg])\(y\)\\\)) for \\\((-?\d+) \\le ([xy]) \\le (-?\d+)\\\)\?",
        last,
    )
    if (found[1] or found[2]) != letter or found[4] != var or bool(found[1]) != (var == "x"):
        raise ValueError("a curve that the question did not describe")
    truth = mpmath.quad(
        lambda t: mpmath.sqrt(1 + slope(t) ** 2), [int(found[3]), int(found[5])], maxdegree=4
    )
    return [
        identifier
        for identifier, content in q.options
        if abs(mathread.read_expr(formulas(content)[0])() - truth)
        < mpmath.mpf("1e-4") * max(1, truth)
    ]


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
}
