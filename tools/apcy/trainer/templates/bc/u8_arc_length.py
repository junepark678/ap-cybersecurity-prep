r"""Variants for Calculus BC, ``bc-u8-arc-length``.

``t1`` mixes typed lengths and choices of an integral. Easy: the length of a segment of a line
given as a curve; the integral for one of four curves built from a power. Medium: the length of a
curve whose slope is a root; the same four curves built from an exponential, a sine or a
logarithm. Hard: a curve for which 1 + (dy/dx)^2 is a perfect square; the integral for one of
four curves x = g(y).

In each choice form the curves are g with g' = f, f, f' and f'', the four options are their four
lengths, and the stem asks for each of them equally often, so the options alone say nothing.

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
from apcy.trainer.templates.bc._shared import drawn, match, work
from apcy.trainer.templates.bc._u5_u8 import asked
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, settled

SKILL = "bc-u8-arc-length"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SQUARE = "derivative-not-squared"
FUNCTION = "function-for-derivative"
CURVE = "wrong-curve"

LENGTH = r"What is the length of the curve \({}\) from \({} = {}\) to \({} = {}\)?"
CHAIN = r"Let \(f({v}) = {f}\)."
ASKED = r"Which integral gives the length of the graph of {curve} for \({a} \le {v} \le {b}\)?"
NAMES = (
    r"\(g\), where \(g'({v}) = f({v})\),",
    r"\(f\)",
    r"\(f'\)",
    r"\(f''\)",
)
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


def _chain(rng: Random, var: str, shown: str, slopes: tuple, a: int, b: int, identity: str):
    """``slopes`` are the derivatives of g, f, f' and f''."""
    asked = rng.randrange(4)
    expressions = [_length_of(a, b, s, var) for s in slopes]
    _apart(expressions)
    names = [n.format(v=var) for n in NAMES]
    told = [
        rf"For the graph of {n.rstrip(',')} the slope inside is \({slopes[i]}\)."
        for i, n in enumerate(names)
    ]
    rows = [(rf"\({expressions[asked]}\)", told[asked], None)]
    rows += [
        (
            rf"\({expressions[i]}\)",
            rf"This is the length of the graph of {names[i].rstrip(',')}.",
            FUNCTION if i == asked - 1 else CURVE,
        )
        for i in range(4)
        if i != asked
    ]
    return four(
        [CHAIN.format(v=var, f=shown), ASKED.format(curve=names[asked], a=a, b=b, v=var)],
        rows,
        work(
            "The length is the integral of the root of 1 plus the slope squared.",
            expressions[asked],
        ),
        identity=f"{identity} {var} {a} {b} {asked}",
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
        identity=f"line {rise} {run} {times}",
    )


def _e_four(rng: Random) -> Draft:
    c, n = rng.randint(1, 4), rng.randint(3, 6)
    shown = mathwrite.term(c, f"x^{{{n}}}")
    a = rng.choice((0, 1))
    b = a + rng.randint(1, 3)
    slopes = (
        shown,
        mathwrite.term(c * n, mathwrite.power("x", n - 1)),
        mathwrite.term(c * n * (n - 1), mathwrite.power("x", n - 2)),
        mathwrite.term(c * n * (n - 1) * (n - 2), mathwrite.power("x", n - 3)),
    )
    return _chain(rng, "x", shown, slopes, a, b, f"power {c} {n}")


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
        step = r"1 + (y')^{2} = \left(x^{2} + 1\right)^{2}"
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
        step = r"1 + (y')^{2} = 1 + x" if kind == "plain" else r"1 + (y')^{2} = 1 + (x - 1) = x"
    return number(
        [LENGTH.format(curve, "x", a, "x", b)],
        key,
        slips,
        work(
            "Differentiate, then simplify what stands under the root.",
            step,
            rf"\text{{length}} = {mathwrite.number(key)}",
        ),
        identity=f"root {kind} {a} {b}",
        places=True,
    )


def _transcendental(rng: Random) -> tuple:
    """(f, the four slopes, a, b, identity)."""
    kind = rng.choice(("exp", "sin", "log"))
    if kind == "log":
        a = rng.randint(1, 3)
        b = a + rng.randint(1, 3)
        return (
            r"\frac{1}{x}",
            (
                r"\frac{1}{x}",
                r"-\frac{1}{x^{2}}",
                r"\frac{2}{x^{3}}",
                r"-\frac{6}{x^{4}}",
            ),
            a,
            b,
            "over",
        )
    k = rng.randint(2, 4)
    a, b = 0, rng.randint(1, 2)
    if kind == "exp":
        e = f"e^{{{k}x}}"
        return e, tuple(mathwrite.term(k**i, e) for i in range(4)), a, b, f"exp {k}"
    s, c = rf"\sin {k}x", rf"\cos {k}x"
    return (
        s,
        (s, mathwrite.term(k, c), mathwrite.term(-(k**2), s), mathwrite.term(-(k**3), c)),
        a,
        b,
        f"sin {k}",
    )


def _m_four(rng: Random) -> Draft:
    shown, slopes, a, b, identity = _transcendental(rng)
    return _chain(rng, "x", shown, slopes, a, b, identity)


# -- hard -------------------------------------------------------------------


# (curve in x or y, the length's primitive as {power: coefficient})
SQUARES = (
    (r"\frac{%s^{3}}{6} + \frac{1}{2%s}", {3: Fraction(1, 6), -1: Fraction(-1, 2)}),
    (r"\frac{%s^{4}}{8} + \frac{1}{4%s^{2}}", {4: Fraction(1, 8), -2: Fraction(-1, 4)}),
    (r"\frac{%s^{3}}{3} + \frac{1}{4%s}", {3: Fraction(1, 3), -1: Fraction(-1, 4)}),
)


def _h_perfect(rng: Random) -> Draft:
    which = rng.randrange(3)
    pattern, primitive = SQUARES[which]
    var = rng.choice(("x", "x", "y"))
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
            rf"\text{{length}} = {mathwrite.number(key)}",
        ),
        identity=f"square {which} {var} {a} {b}",
        places=True,
    )


def _h_four(rng: Random) -> Draft:
    c, n = rng.randint(1, 4), rng.randint(3, 6)
    shown = mathwrite.term(c, f"y^{{{n}}}")
    a = rng.choice((1, 2))
    b = a + rng.randint(1, 2)
    slopes = (
        shown,
        mathwrite.term(c * n, mathwrite.power("y", n - 1)),
        mathwrite.term(c * n * (n - 1), mathwrite.power("y", n - 2)),
        mathwrite.term(c * n * (n - 1) * (n - 2), mathwrite.power("y", n - 3)),
    )
    asked = rng.randrange(4)
    expressions = [_length_of(a, b, s, "y") for s in slopes]
    _apart(expressions)
    curves = (
        r"\(x = g(y)\), where \(g'(y) = f(y)\),",
        r"\(x = f(y)\)",
        r"\(x = f'(y)\)",
        r"\(x = f''(y)\)",
    )
    rows = [(rf"\({expressions[asked]}\)", "The curve is read with x as a function of y.", None)]
    rows += [
        (
            rf"\({expressions[i]}\)",
            rf"This is the length of the curve {curves[i].rstrip(',')}.",
            FUNCTION if i == asked - 1 else CURVE,
        )
        for i in range(4)
        if i != asked
    ]
    return four(
        [
            CHAIN.format(v="y", f=shown),
            rf"Which integral gives the length of the curve {curves[asked]} for "
            rf"\({a} \le y \le {b}\)?",
        ],
        rows,
        work("Here x is a function of y, and the integral is in y.", expressions[asked]),
        identity=f"beside {c} {n} {a} {b} {asked}",
    )


_T1 = {
    "easy": (_e_line, _e_four),
    "medium": (_m_root, _m_four),
    "hard": (_h_perfect, _h_four),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn(_T1[level], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_PLACES = " Give a fraction or a decimal to three places."
_ORDER = {
    r"\(g\), where \(g'(x) = f(x)\),": 0,
    r"\(f\)": 1,
    r"\(f'\)": 2,
    r"\(f''\)": 3,
}
_BESIDE = {
    r"\(x = g(y)\), where \(g'(y) = f(y)\),": 0,
    r"\(x = f(y)\)": 1,
    r"\(x = f'(y)\)": 2,
    r"\(x = f''(y)\)": 3,
}


def _long(f, a, b):
    slope = lambda t: mpmath.diff(f, t)  # noqa: E731
    return mpmath.quad(lambda t: mpmath.sqrt(1 + slope(t) ** 2), [a, b], maxdegree=5)


def _length_of_order(f, order: int, a: int, b: int):
    """The length of the graph whose slope is the derivative of f of order ``order``."""
    slope = f if not order else lambda t: mpmath.diff(f, t, order)
    return mpmath.quad(lambda t: mpmath.sqrt(1 + slope(t) ** 2), [a, b], maxdegree=4)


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
    given = match(r"Let \\\(f\(([xy])\) = " + _TEX + r"\\\)\.", plain_text(q.stem[:1]))
    var, f = given[1], function(given[2], given[1])
    found = match(
        r"Which integral gives the length of the (graph of|curve) (.+) for \\\((-?\d+) \\le [xy] "
        r"\\le (-?\d+)\\\)\?",
        last,
    )
    table = _ORDER if found[1] == "graph of" and var == "x" else _BESIDE
    truth = _length_of_order(f, table[found[2]], int(found[3]), int(found[4]))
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
