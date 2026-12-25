r"""Variants for Calculus BC, ``bc-u5-implicit-behavior``.

``t1`` mixes typed numbers and choices about a curve given by an equation. Easy: which of four
points of a circle has a level, an upright, a rising or a falling tangent; the y-coordinate of the
point in a named quadrant where the tangent is horizontal. Medium: all the points of a tilted
ellipse with a horizontal or a vertical tangent; how many such points a curve y^2 = f(x) has.
Hard: the second derivative where the tangent is horizontal; the point of a tilted ellipse whose
tangent is parallel to a given line.

Each choice form has four options that answer four different questions on one curve, asked
equally often, so the options alone say nothing.

``draw`` starts from the points. ``solve`` reads the printed equation and works by numbers: it
takes the two partial derivatives numerically, and for the second derivative solves the curve for
y near the point.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, plain_text
from apcy.trainer.templates.bc._shared import drawn, match, nonzero, work
from apcy.trainer.templates.bc._u5_u8 import asked
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, grid, sign_changes

SKILL = "bc-u5-implicit-behavior"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SWAP = "dy-dx-flipped"
CHECK = "point-on-curve"

CURVE = r"A curve has the equation \({}\)."
CIRCLE_AT = r"At which of these points of the curve is the tangent line {}?"
LEVEL_Y = (
    r"What is the \(y\)-coordinate of the point in the {} quadrant where the tangent to the curve "
    r"is horizontal?"
)
ALL = r"Which gives all the points of the curve where the tangent line is {}?"
HOW_MANY = r"At how many points of the curve is the tangent line {}?"
SECOND = (
    r"What is the value of \(\frac{{d^{{2}}y}}{{dx^{{2}}}}\) at the point of the curve in the {} "
    r"quadrant where the tangent is horizontal?"
)
PARALLEL = (
    r"What is the \(y\)-coordinate of the point in the {} quadrant where the tangent to the curve "
    r"is parallel to the line \(y = {}\)?"
)
QUADRANTS = {(1, 1): "first", (-1, 1): "second", (-1, -1): "third", (1, -1): "fourth"}
# triples for points of a circle with whole coordinates
TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (7, 24, 25))


def _point(x: int, y: int) -> str:
    return rf"\(({x}, {y})\)"


def _squared_shift(var: str, by: int) -> str:
    return f"{var}^{{2}}" if not by else rf"\left({mathwrite.shift(var, by)}\right)^{{2}}"


# -- easy -------------------------------------------------------------------


def _e_circle(rng: Random) -> Draft:
    a, b, r = rng.choice(TRIPLES)
    if rng.random() < 0.5:
        a, b = b, a
    h, k = rng.randint(-6, 6), rng.randint(-6, 6)
    kinds = ("horizontal", "vertical", "rising", "falling")
    sign = rng.choice((1, -1))
    points = {
        "horizontal": (h, k + sign * r),
        "vertical": (h + sign * r, k),
        # opposite signs of the two offsets give a positive slope
        "rising": (h + sign * a, k - sign * b),
        "falling": (h - sign * a, k - sign * b),
    }
    asked = rng.choice(kinds)
    if asked in ("horizontal", "vertical"):
        wanted = asked
    else:
        wanted = f"{asked}, that is, of {'positive' if asked == 'rising' else 'negative'} slope"
    slope = rf"-\frac{{{mathwrite.shift('x', h)}}}{{{mathwrite.shift('y', k)}}}"
    told = {
        "horizontal": "Here the slope is 0.",
        "vertical": "Here the slope is not defined: the tangent is vertical.",
        "rising": "Here the slope is positive.",
        "falling": "Here the slope is negative.",
    }
    order = [asked, *(kind for kind in kinds if kind != asked)]
    rows = [
        (
            _point(*points[kind]),
            told[kind],
            None
            if kind == asked
            else SWAP
            if {kind, asked} <= {"horizontal", "vertical"}
            else None,
        )
        for kind in order
    ]
    equation = f"{_squared_shift('x', h)} + {_squared_shift('y', k)} = {r * r}"
    return four(
        [CURVE.format(equation), CIRCLE_AT.format(wanted)],
        rows,
        work(
            "Differentiate both sides and solve for the slope, then put each point into it.",
            rf"\frac{{dy}}{{dx}} = {slope}",
        ),
        identity=f"circle {h} {k} {a} {b} {sign} {asked}",
    )


def _ellipse(rng: Random, square: bool = False) -> tuple:
    """(m, n, t, equation) of x^2 - 2mxy + ny^2 = (n - m^2)t^2, whose tangent is horizontal at
    (mt, t) and (-mt, -t). With ``square``, n = s^2 and t = su, so that the upright tangents are
    at (s^2 u, mu) and its opposite."""
    m = nonzero(rng, -3, 3)
    if square:
        s = rng.randint(abs(m) + 1, abs(m) + 2)
        u = rng.randint(1, 3)
        n, t = s * s, s * u
    else:
        n = m * m + rng.randint(1, 6)
        t = rng.randint(1, 6)
    d = (n - m * m) * t * t
    if d > 400:
        raise Reject("large numbers")
    equation = mathwrite.signed_sum([(1, "x^{2}"), (-2 * m, "xy"), (n, "y^{2}")]) + f" = {d}"
    return m, n, t, equation


def _e_level(rng: Random) -> Draft:
    m, n, t, equation = _ellipse(rng)
    y = rng.choice((1, -1)) * t
    x = m * y
    quadrant = QUADRANTS[(1 if x > 0 else -1, 1 if y > 0 else -1)]
    slips = [
        (x, r"This is the \(x\)-coordinate of that point.", None),
        (-y, r"That point is in another quadrant: there \(y\) has the other sign.", None),
        (
            m * y * (n - m * m),
            r"Put \(x\) back into the equation of the curve and solve for \(y\).",
            CHECK,
        ),
        ((n - m * m) * t * t, "This is the right side of the equation.", None),
    ]
    return number(
        [CURVE.format(equation), LEVEL_Y.format(quadrant)],
        y,
        slips,
        [
            rf"The slope is 0 where the numerator of \(\frac{{dy}}{{dx}}\) is 0, which gives "
            rf"\(x = {mathwrite.term(m, 'y')}\).",
            rf"On the curve that means \(y^{{2}} = {t * t}\), and in the {quadrant} quadrant "
            rf"\(y = {y}\).",
        ],
        identity=f"level {m} {n} {t} {y > 0}",
    )


# -- medium -----------------------------------------------------------------


def _m_all(rng: Random) -> Draft:
    m, n, t, equation = _ellipse(rng, square=True)
    s = int(mpmath.sqrt(n))
    u = t // s
    level, upright = (m * t, t), (s * s * u, m * u)

    def pair(x: int, y: int) -> str:
        # left point first, so that the order of the two says nothing
        x, y = (x, y) if x < 0 else (-x, -y)
        return rf"{_point(x, y)} and {_point(-x, -y)}"

    asked = rng.choice(("horizontal", "vertical"))
    other = "vertical" if asked == "horizontal" else "horizontal"
    own, rest = (level, upright) if asked == "horizontal" else (upright, level)
    rows = [
        (pair(*own), r"The slope is as asked at both, and both are on the curve.", None),
        (pair(*rest), rf"These are the points where the tangent is {other}.", SWAP),
        (
            pair(own[0], -own[1]),
            "One coordinate has the wrong sign: these points are not on the curve.",
            CHECK,
        ),
        (
            pair(rest[0], -rest[1]),
            "One coordinate has the wrong sign: these points are not on the curve.",
            CHECK,
        ),
    ]
    top = mathwrite.signed_sum([(1, "x"), (-m, "y")])
    bottom = mathwrite.signed_sum([(m, "x"), (-n, "y")])
    return four(
        [CURVE.format(equation), ALL.format(asked)],
        rows,
        work(
            "Differentiate implicitly. The tangent is horizontal where the numerator is 0 and "
            "vertical where the denominator is 0; put the relation back into the equation.",
            rf"\frac{{dy}}{{dx}} = \frac{{{top}}}{{{bottom}}}",
        ),
        identity=f"all {m} {n} {t} {asked}",
    )


def _m_count(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3))
    edge = 2 * a**3
    level = rng.choice((-1, 0, 1))
    if level == -1:
        k = -edge - rng.randint(1, 9)
    elif level == 1:
        k = edge + rng.randint(1, 9)
    else:
        k = rng.randint(-edge + 1, edge - 1)
    asked = rng.choice(("horizontal", "vertical"))
    # y^2 = x^3 - 3a^2 x + k: f(a) = k - edge, f(-a) = k + edge
    above = (k - edge > 0) + (k + edge > 0)
    key = 2 * above if asked == "horizontal" else (3 if -edge < k < edge else 1)
    right = mathwrite.polynomial({3: 1, 1: -3 * a * a, 0: k})
    slips = [
        (
            2 if asked == "horizontal" else 2 * above,
            r"This counts the values of \(x\). Check for each whether \(y\) is real, and how many "
            "values it takes."
            if asked == "horizontal"
            else "This counts the points with a horizontal tangent.",
            CHECK,
        ),
        (
            above if asked == "horizontal" else 2,
            r"Each \(x\) with \(y^{2} > 0\) gives two points, one above and one below."
            if asked == "horizontal"
            else r"Count the zeros of the right side: there \(y = 0\).",
            CHECK,
        ),
        (4, r"Not every \(x\) found gives a real \(y\).", CHECK),
        (0, r"Some of these values of \(x\) do give points of the curve.", None),
        (1, r"Look for every point, above and below the \(x\)-axis.", None),
    ]
    if asked == "horizontal":
        why = [
            rf"The slope is \(\frac{{{mathwrite.polynomial({2: 3, 0: -3 * a * a})}}}{{2y}}\), "
            rf"which is 0 at \(x = \pm {a}\) if \(y \neq 0\).",
            rf"There \(y^{{2}}\) is \({k - edge}\) and \({k + edge}\): each positive value gives "
            "two points.",
        ]
    else:
        why = [
            r"The tangent is vertical where \(y = 0\) and the numerator of the slope is not 0.",
            rf"The right side is \({k + edge}\) at \(x = -{a}\) and \({k - edge}\) at \(x = {a}\), "
            rf"so it has {key} zero{'s' if key > 1 else ''}.",
        ]
    return number(
        [CURVE.format(f"y^{{2}} = {right}"), HOW_MANY.format(asked)],
        key,
        slips,
        why,
        identity=f"count {a} {k} {asked}",
    )


# -- hard -------------------------------------------------------------------


def _h_second(rng: Random) -> Draft:
    m, n, t, equation = _ellipse(rng)
    y = rng.choice((1, -1)) * t
    x = m * y
    quadrant = QUADRANTS[(1 if x > 0 else -1, 1 if y > 0 else -1)]
    below = (m * m - n) * y
    key = Fraction(1, below)
    slips = [
        (-key, r"The sign is wrong: the denominator \(mx - ny\) is taken at the point.", None),
        (Fraction(1, m * x), r"The denominator of the slope has two terms.", None),
        (0, r"The slope is 0 there, but the slope is still changing.", None),
        (Fraction(1, y), r"Put both coordinates into the denominator.", None),
        (below, "This is the denominator. The second derivative is 1 divided by it.", None),
    ]
    bottom = mathwrite.signed_sum([(m, "x"), (-n, "y")])
    top = mathwrite.signed_sum([(1, "x"), (-m, "y")])
    return number(
        [CURVE.format(equation), SECOND.format(quadrant)],
        key,
        slips,
        [
            rf"\(\frac{{dy}}{{dx}} = \frac{{{top}}}{{{bottom}}}\), which is 0 at \(({x}, {y})\).",
            rf"Differentiating the quotient there leaves \(\frac{{1}}{{{bottom}}}\), which is "
            rf"\({mathwrite.number(key)}\).",
        ],
        identity=f"second {m} {n} {t} {y > 0}",
    )


def _h_parallel(rng: Random) -> Draft:
    """The point with a given slope: the slope is read from a point drawn first."""
    m = nonzero(rng, -3, 3)
    n = m * m + rng.randint(1, 5)
    x, y = nonzero(rng, -6, 6), nonzero(rng, -5, 5)
    top, bottom = x - m * y, m * x - n * y
    if not top or not bottom or abs(x) == abs(y):
        raise Reject("a level or upright tangent, or equal coordinates")
    slope = Fraction(top, bottom)
    d = x * x - 2 * m * x * y + n * y * y
    if slope.denominator > 5 or abs(slope.numerator) > 6 or d > 400:
        raise Reject("an awkward slope")
    equation = mathwrite.signed_sum([(1, "x^{2}"), (-2 * m, "xy"), (n, "y^{2}")]) + f" = {d}"
    quadrant = QUADRANTS[(1 if x > 0 else -1, 1 if y > 0 else -1)]
    line = mathwrite.term(slope, "x")
    slips = [
        (x, r"This is the \(x\)-coordinate of that point.", None),
        (-y, r"That point is in another quadrant: there \(y\) has the other sign.", None),
        (
            y * slope,
            r"This puts the slope into the equation of the line. The point is on the curve.",
            CHECK,
        ),
        (x - m * y, r"This is the numerator of the slope, not a coordinate.", None),
    ]
    return number(
        [
            CURVE.format(equation),
            PARALLEL.format(quadrant, line),
        ],
        y,
        slips,
        [
            rf"The slope is \(\frac{{{mathwrite.signed_sum([(1, 'x'), (-m, 'y')])}}}"
            rf"{{{mathwrite.signed_sum([(m, 'x'), (-n, 'y')])}}}\). Setting it equal to "
            rf"\({mathwrite.number(slope)}\) gives a line through the origin.",
            rf"It meets the curve in the {quadrant} quadrant at \(({x}, {y})\).",
        ],
        identity=f"parallel {m} {n} {x} {y}",
    )


_T1 = {
    "easy": (_e_circle, _e_level),
    "medium": (_m_all, _m_count),
    "hard": (_h_second, _h_parallel),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn(_T1[level], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_CURVE = r"A curve has the equation \\\(" + _TEX + r"\\\)\."


def _curve(q: Printed):
    """F(x, y) with F = 0 the printed curve."""
    left, right = match(_CURVE, plain_text(q.stem[:1]))[1].split("=")
    first, second = mathread.read_expr(left), mathread.read_expr(right)
    return lambda x, y: first(x=x, y=y) - second(x=x, y=y)


def _partials(curve, x, y) -> tuple:
    return (
        mpmath.diff(lambda u: curve(u, y), x),
        mpmath.diff(lambda v: curve(x, v), y),
    )


def _points_of(content) -> list[tuple]:
    return [
        tuple(int(v) for v in match(r"\((-?\d+), (-?\d+)\)", tex).groups())
        for tex in formulas(content)
    ]


def _small(value) -> bool:
    return abs(value) < mpmath.mpf("1e-8")


def _tangent_points(curve, horizontal: bool) -> list[tuple]:
    """The points of a quadratic curve where one partial derivative is 0: that derivative is
    linear, so it is solved for one coordinate and the curve for the other."""
    index = 0 if horizontal else 1
    at = lambda x, y: _partials(curve, x, y)[index]  # noqa: E731
    base = at(0, 0)
    by_x, by_y = at(1, 0) - base, at(0, 1) - base
    if horizontal:
        line = lambda y: (-(base + by_y * y) / by_x, y)  # noqa: E731
    else:
        line = lambda x: (x, -(base + by_x * x) / by_y)  # noqa: E731
    f = lambda v: curve(*line(v))  # noqa: E731
    return [line(v) for v, _ in sign_changes(f, grid(-60, 60, 1200))]


def _sides(x, y) -> tuple:
    return (1 if x > 0 else -1, 1 if y > 0 else -1)


def solve(q: Printed):
    last = plain_text([q.stem[-1]])
    if found := re.fullmatch(
        r"At which of these points of the curve is the tangent line (horizontal|vertical|rising|"
        r"falling)(?:, that is, of (?:positive|negative) slope)?\?",
        last,
    ):
        curve, chosen = _curve(q), []
        for identifier, content in q.options:
            ((x, y),) = _points_of(content)
            if not _small(curve(x, y)):
                raise ValueError("a point that is not on the curve")
            fx, fy = _partials(curve, x, y)
            if _small(fx):
                kind = "horizontal"
            elif _small(fy):
                kind = "vertical"
            else:
                kind = "rising" if -fx / fy > 0 else "falling"
            if kind == found[1]:
                chosen.append(identifier)
        return chosen
    if found := re.fullmatch(
        r"Which gives all the points of the curve where the tangent line is "
        r"(horizontal|vertical)\?",
        last,
    ):
        curve = _curve(q)
        truth = _tangent_points(curve, found[1] == "horizontal")
        return [
            identifier
            for identifier, content in q.options
            if len(_points_of(content)) == len(truth)
            and all(
                any(_small(x - a) and _small(y - b) for a, b in truth)
                for x, y in _points_of(content)
            )
        ]
    if found := re.fullmatch(
        r"What is the \\\(y\\\)-coordinate of the point in the (\w+) quadrant where the tangent "
        r"to the curve is horizontal\?",
        last,
    ):
        (point,) = [
            p for p in _tangent_points(_curve(q), True) if QUADRANTS[_sides(*p)] == found[1]
        ]
        return int(mpmath.nint(point[1]))
    if found := re.fullmatch(
        r"At how many points of the curve is the tangent line (horizontal|vertical)\?", last
    ):
        right = match(_CURVE, plain_text(q.stem[:1]))[1].split("=")
        match(r"\s*y\^\{2\}\s*", right[0])
        f = function(right[1])
        points = grid(-12, 12, 4800)
        if found[1] == "vertical":
            return len(sign_changes(f, points))
        turns = sign_changes(lambda x: mpmath.diff(f, x), points)
        return 2 * sum(f(x) > 0 for x, _ in turns)
    if found := re.fullmatch(
        r"What is the value of \\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\) at the point of the curve "
        r"in the (\w+) quadrant where the tangent is horizontal\?",
        last,
    ):
        curve = _curve(q)
        (point,) = [p for p in _tangent_points(curve, True) if QUADRANTS[_sides(*p)] == found[1]]
        x0, y0 = point
        height = lambda x: mpmath.findroot(lambda y: curve(x, y), y0)  # noqa: E731
        return Fraction(float(mpmath.diff(height, x0, 2))).limit_denominator(400)
    found = match(
        r"What is the \\\(y\\\)-coordinate of the point in the (\w+) quadrant where the tangent "
        r"to the curve is parallel to the line \\\(y = " + _TEX + r"\\\)\?",
        last,
    )
    curve = _curve(q)
    slope = mathread.read_expr(found[2])(x=1)
    fx = lambda x, y: _partials(curve, x, y)  # noqa: E731
    base = fx(0, 0)
    by_x = [a - b for a, b in zip(fx(1, 0), base)]
    by_y = [a - b for a, b in zip(fx(0, 1), base)]
    # -Fx / Fy = slope is a line: Fx + slope Fy = 0
    u = by_x[0] + slope * by_x[1]
    v = by_y[0] + slope * by_y[1]
    w = base[0] + slope * base[1]
    along = lambda y: (-(w + v * y) / u, y)  # noqa: E731
    points = [along(y) for y, _ in sign_changes(lambda y: curve(*along(y)), grid(-60, 60, 1200))]
    (point,) = [p for p in points if QUADRANTS[_sides(*p)] == found[1]]
    return int(mpmath.nint(point[1]))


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


def _equation(tex: str):
    left, right = tex.split("=")
    first, second = mathread.read_expr(left), mathread.read_expr(right)
    return lambda x, y: first(x=x, y=y) - second(x=x, y=y)


def _s03(q, found) -> int:
    curve = _equation(found[1])
    (x, _), *_ = _tangent_points(curve, True)
    return int(mpmath.nint(x))


def _s05(q, found) -> int:
    """x as a function of y turns where the tangent is upright."""
    f = function(found[1].split("=")[1], "y")
    return len(sign_changes(lambda y: mpmath.diff(f, y), grid(-10, 10, 800)))


def _s06(q, found) -> Fraction:
    slope = mathread.read_expr(found[1])
    x, y = int(found[2]), int(found[3])
    along = lambda u: slope(x=u, y=y + slope(x=x, y=y) * (u - x))  # noqa: E731
    return Fraction(float(mpmath.diff(along, x))).limit_denominator(400)


def _s07(q, found) -> int:
    curve = _equation(found[1])
    total = 0
    # upright where the partial derivative in y is 0: solve it for y, then the curve for x
    for y, _ in sign_changes(lambda y: _partials(curve, 0, y)[1], grid(-20, 20, 800)):
        total += len(sign_changes(lambda x: curve(x, y), grid(-40, 40, 1600)))
    return total


def _s08(q, found) -> int:
    curve = _equation(found[1])
    return int(mpmath.nint(max(y for _, y in _tangent_points(curve, True))))


CHECKS = {
    "s03": asked(
        r"At what value of \(x\) does the circle \(§\) have its horizontal tangents?", check=_s03
    ),
    "s05": asked(
        r"At how many points does the curve \(§\) have a vertical tangent?",
        check=lambda q, found: _s05(q, found) if found[1].startswith("x =") else _s07(q, found),
    ),
    "s06": asked(
        r"On a curve, \(\frac{dy}{dx} = §\) wherever \(y \neq 0\). The point \((§, §)\) is on "
        r"the curve.",
        r"What is \(\frac{d^{2}y}{dx^{2}}\) at that point?",
        check=_s06,
    ),
    "s07": asked(
        r"At how many points does the curve \(§\) have a vertical tangent?",
        check=lambda q, found: _s05(q, found) if found[1].startswith("x =") else _s07(q, found),
    ),
    "s08": asked(r"What is the greatest value of \(y\) on the curve \(§\)?", check=_s08),
}
