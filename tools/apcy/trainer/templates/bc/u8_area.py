r"""Variants for Calculus BC, ``bc-u8-area``.

``t1`` mixes typed areas and, at medium, a choice of an integral. Easy: the area enclosed by a
parabola and a line; the area between a parabola, a horizontal line and the y-axis. Medium: the
area between two parabolas; the area between x = y^2 and a line, taken in y; an area split at a
crossing with a level line; one of four quantities of two graphs that cross. Hard: the area
between a parabola and a sloped line that cross once or twice inside the interval, where the
crossings have to be solved for, or a region on both sides of one cubic.

In the choice form the four questions share one set of options, and each wrong one is a slip on
each question (the split left out, the other part, the crossing taken as a limit).

``draw`` works from the crossing points and integrates by formula. ``solve`` reads the printed
functions and finds the crossings and the areas by numbers, and evaluates each printed integral.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, plain_text
from apcy.trainer.templates.bc._shared import drawn, match, unprinted, work
from apcy.trainer.templates.bc._u5_u8 import asked, drawn_curve
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, grid, settled, sign_changes

SKILL = "bc-u8-area"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ORDER = "curves-swapped"
SPLIT = "no-split"
VARIABLE = "wrong-variable"
REGION = "wrong-region"

ENCLOSED = r"What is the area of the region enclosed by the graphs of \({}\) and \({}\)?"
ACROSS = r"What is the area between the graphs of \({}\) and \({}\) for \(0 \le x \le {}\)?"
PAIR = r"Let \(f({v}) = {f}\) and \(g({v}) = {g}\)."
CORNER = (
    r"What is the area of the region in the first quadrant bounded by the graph of \({}\), the "
    r"line \(y = {}\) and the \(y\)-axis?"
)


def _whole(terms: dict, low, high) -> Fraction:
    """The integral of the polynomial ``{power: coefficient}`` from ``low`` to ``high``."""
    return sum(
        (
            Fraction(c) * (Fraction(high) ** (p + 1) - Fraction(low) ** (p + 1)) / (p + 1)
            for p, c in terms.items()
        ),
        Fraction(0),
    )


def _minus(first: dict, second: dict) -> dict:
    return {p: first.get(p, 0) - second.get(p, 0) for p in first.keys() | second.keys()}


def _integral(low, high, body: str, var: str = "x") -> str:
    return rf"\int_{{{low}}}^{{{high}}} \left({body}\right)\,d{var}"


# -- easy -------------------------------------------------------------------


def _e_line(rng: Random) -> Draft:
    r, gap = rng.randint(-3, 1), rng.randint(2, 7)
    s = r + gap
    lead = rng.choice((1, -1))
    p, q = r + s, -r * s
    line = {1: lead * p, 0: lead * q}
    curve = {2: lead}
    key = Fraction(gap**3, 6)
    slips = [
        (-key, "An area is positive: subtract the lower graph from the upper one.", ORDER),
        (_whole(line, r, s), "This is the integral of the line alone.", REGION),
        (_whole(curve, r, s), "This is the integral of the parabola alone.", REGION),
    ]
    one = "y = " + mathwrite.polynomial(curve)
    two = "y = " + mathwrite.polynomial(line)
    return number(
        [ENCLOSED.format(one, two)],
        key,
        slips,
        work(
            "Find where the graphs meet, then integrate the upper one less the lower one.",
            rf"x = {r} \text{{ and }} x = {s}",
            rf"{_integral(r, s, mathwrite.polynomial({2: -1, 1: p, 0: q}))} = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"line {r} {s} {lead}",
        places=True,
    )


def _e_corner(rng: Random) -> Draft:
    b, c = rng.randint(0, 6), rng.randint(1, 6)
    curve = {2: 1, 1: b}
    top = c * c + b * c
    under = _whole(curve, 0, c)
    key = c * top - under
    slips = [
        (
            under,
            "This is the area under the parabola. The region lies between it and the line.",
            REGION,
        ),
        (c * top, "This is the whole rectangle. Take away the area under the parabola.", REGION),
        (-key, "An area is positive: subtract the lower graph from the upper one.", ORDER),
    ]
    shown = mathwrite.polynomial(curve)
    return number(
        [CORNER.format("y = " + shown, top)],
        key,
        slips,
        work(
            rf"The parabola reaches the line at \(x = {c}\), so integrate the line less the "
            "parabola from 0 to there.",
            rf"\int_{{0}}^{{{c}}} \left({top} - \left({shown}\right)\right)\,dx = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"corner {Fraction(b, c)}",
        places=True,
    )


# -- medium -----------------------------------------------------------------


def _m_two(rng: Random) -> Draft:
    r, gap = rng.randint(-3, 2), rng.randint(2, 5)
    s = r + gap
    b, c = rng.randint(-4, 4), rng.randint(-5, 6)
    times = rng.choice((2, 3))  # the difference of the graphs is times (x - r)(s - x)
    low = {2: 1, 1: b, 0: c}
    high = {2: 1 - times, 1: b + times * (r + s), 0: c - times * r * s}
    key = Fraction(times * gap**3, 6)
    slips = [
        (-key, "An area is positive: subtract the lower graph from the upper one.", ORDER),
        (
            Fraction(gap**3, 6),
            rf"The difference of the two graphs has \({times}x^{{2}}\) in it.",
            None,
        ),
        (_whole(high, r, s), "This is the integral of one graph. Subtract the other.", REGION),
        (_whole(low, r, s), "This is the integral of one graph. Subtract the other.", REGION),
    ]
    graphs = ["y = " + mathwrite.polynomial(low), "y = " + mathwrite.polynomial(high)]
    rng.shuffle(graphs)
    return number(
        [ENCLOSED.format(*graphs)],
        key,
        slips,
        work(
            "Find where the graphs meet, then integrate the upper one less the lower one.",
            rf"x = {r} \text{{ and }} x = {s}",
            rf"{_integral(r, s, mathwrite.polynomial(_minus(high, low)))} = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"two {r} {s}",
        places=True,
    )


def _m_dy(rng: Random) -> Draft:
    r, gap = rng.randint(-3, 1), rng.randint(2, 6)
    s = r + gap
    move = rng.randint(-4, 4)
    p, q = r + s, -r * s + move
    if not p:
        raise Reject("the line is x = a number")
    curve = {2: 1, 0: move}
    line = {1: p, 0: q}
    key = Fraction(gap**3, 6)
    between = _minus(line, curve)
    low, high = sorted((r * r + move, s * s + move))
    slips = [
        (-key, "An area is positive: subtract the left graph from the right one.", ORDER),
        (
            _whole(between, low, high),
            r"These limits are values of \(x\). The integral is in \(y\).",
            VARIABLE,
        ),
        (_whole(line, r, s), "This is the integral of the line alone.", REGION),
        (_whole(curve, r, s), "This is the integral of the parabola alone.", REGION),
    ]
    one = "x = " + mathwrite.polynomial(curve, "y")
    two = "x = " + mathwrite.polynomial(line, "y")
    return number(
        [ENCLOSED.format(one, two)],
        key,
        slips,
        work(
            "Integrate in y: the right graph less the left one, between the y-values where they "
            "meet.",
            rf"y = {r} \text{{ and }} y = {s}",
            rf"{_integral(r, s, mathwrite.polynomial(between, 'y'), 'y')} = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"dy {r} {s}",
        places=True,
    )


def _m_split(rng: Random) -> Draft:
    k = rng.randint(1, 6)
    b = k + rng.randint(1, 5)
    move = rng.choice((0, 0, rng.randint(1, 9)))
    curve = {2: 1, 0: move}
    level = {0: k * k + move}
    first = _whole(_minus(level, curve), 0, k)
    second = _whole(_minus(curve, level), k, b)
    key = first + second
    signed = _whole(_minus(curve, level), 0, b)
    slips = [
        (
            abs(signed),
            "The graphs cross, so one integral of the difference cancels area. Split it.",
            SPLIT,
        ),
        (first, "This is the part before the crossing only.", SPLIT),
        (second, "This is the part after the crossing only.", SPLIT),
    ]
    one = "y = " + mathwrite.polynomial(curve)
    two = "y = " + mathwrite.polynomial(level)
    return number(
        [ACROSS.format(one, two, b)],
        key,
        slips,
        work(
            rf"The graphs cross at \(x = {k}\): integrate the upper less the lower on each side.",
            rf"{_integral(0, k, f'{k * k} - x^{{2}}')} + {_integral(k, b, f'x^{{2}} - {k * k}')}",
            rf"{mathwrite.number(first)} + {mathwrite.number(second)} = {mathwrite.number(key)}",
        ),
        identity=f"split {Fraction(b, k)}",
        places=True,
    )


def _m_four(rng: Random) -> Draft:
    m, q = rng.randint(2, 7), rng.randint(0, 6)
    h = m + rng.randint(1, 3)
    curve = mathwrite.polynomial({2: 1, 0: q})
    line = mathwrite.linear(m, q)
    under = mathwrite.polynomial({2: -1, 1: m})
    over = mathwrite.polynomial({2: 1, 1: -m})
    integrals = (
        rf"{_integral(0, m, under)} + {_integral(m, h, over)}",
        _integral(0, m, under),
        _integral(m, h, over),
        _integral(0, h, under),
    )
    questions = (
        r"Which gives the total area between the graphs of \(f\) and \(g\) for "
        rf"\(0 \le x \le {h}\)?",
        rf"Which gives the area between the graphs over the part of \([0, {h}]\) where \(g\) is "
        r"above \(f\)?",
        rf"Which gives the area between the graphs over the part of \([0, {h}]\) where \(f\) is "
        r"above \(g\)?",
        rf"Which gives the area under the graph of \(g\) less the area under the graph of \(f\), "
        rf"for \(0 \le x \le {h}\)?",
    )
    told = (
        "The graphs cross, so each part is integrated upper less lower.",
        "The line is above the parabola only up to the crossing.",
        "The parabola is above the line only past the crossing.",
        "One integral of the difference takes the area past the crossing away.",
    )
    asked = rng.randrange(4)
    rows = [(rf"\({integrals[asked]}\)", told[asked], None)]
    rows += [
        (
            rf"\({integrals[i]}\)",
            (
                "This is for the total area between the graphs.",
                r"This is the part where \(g\) is above \(f\).",
                r"This is the part where \(f\) is above \(g\).",
                r"This is the area under \(g\) less the area under \(f\).",
            )[i],
            SPLIT if {i, asked} <= {0, 3} else REGION,
        )
        for i in range(4)
        if i != asked
    ]
    if len({mathread.read_expr(e)() for e in integrals}) != 4:
        raise Reject("two quantities of one value")
    return four(
        [PAIR.format(v="x", f=curve, g=line), questions[asked]],
        rows,
        work(told[asked], integrals[asked]),
        identity=f"crossed {m} {h} {asked}",
    )


# -- hard -------------------------------------------------------------------


def _crossing(rng: Random, r: int, s: int) -> tuple[dict, dict]:
    """A parabola and a sloped line with line - parabola = -(x - r)(x - s)."""
    b, c = rng.randint(-2, 2), rng.randint(0, 6)
    curve = {2: 1, 1: b, 0: c}
    line = {1: b + r + s, 0: c - r * s}
    if not line[1]:
        raise Reject("a level line")
    return curve, line


def _across(curve: dict, line: dict, end: int, key, slips: list, meet: str, parts: list, name: str):
    """The typed total area of the two graphs from 0 to ``end``, split at the ``parts``."""
    gap = _minus(line, curve)
    upper = []
    for low, high in zip([0, *parts], [*parts, end]):
        sign = 1 if _whole(gap, low, high) > 0 else -1
        upper.append(
            _integral(low, high, mathwrite.polynomial({p: sign * v for p, v in gap.items()}))
        )
    one = "y = " + mathwrite.polynomial(curve)
    two = "y = " + mathwrite.polynomial(line)
    return number(
        [ACROSS.format(one, two, end)],
        key,
        slips,
        work(
            meet,
            rf"{mathwrite.polynomial(gap)} = 0",
            " + ".join(upper) + f" = {mathwrite.number(key)}",
        ),
        identity=name,
        places=True,
    )


def _h_once(rng: Random) -> Draft:
    r, end = rng.randint(-6, -1), rng.randint(3, 7)
    s = rng.randint(1, end - 1)
    curve, line = _crossing(rng, r, s)
    gap = _minus(line, curve)
    first, second = _whole(gap, 0, s), -_whole(gap, s, end)
    key = first + second
    slips = [
        (
            abs(first - second),
            "The graphs cross, so one integral of the difference cancels area. Split it.",
            SPLIT,
        ),
        (first, "This is the part before the crossing only.", SPLIT),
        (second, "This is the part after the crossing only.", SPLIT),
    ]
    meet = (
        rf"Set the two equal. Of the solutions \(x = {r}\) and \(x = {s}\), only {s} lies in "
        "the interval: integrate the upper less the lower on each side of it."
    )
    return _across(curve, line, end, key, slips, meet, [s], f"once {r} {s} {end}")


def _h_twice(rng: Random) -> Draft:
    r = rng.randint(1, 4)
    s = r + rng.randint(1, 3)
    end = s + rng.randint(1, 3)
    if end > 7:
        raise Reject("a long interval")
    curve, line = _crossing(rng, r, s)
    gap = _minus(line, curve)
    first, middle, last = -_whole(gap, 0, r), _whole(gap, r, s), -_whole(gap, s, end)
    key = first + middle + last
    slips = [
        (
            abs(middle - first - last),
            "The graphs cross twice, so one integral of the difference cancels area.",
            SPLIT,
        ),
        (middle, "This is the part between the crossings only. The interval runs further.", REGION),
        (first + last, "The part between the crossings counts too.", SPLIT),
    ]
    meet = (
        rf"Set the two equal: \(x = {r}\) and \(x = {s}\), both in the interval. Integrate the "
        "upper less the lower on each of the three parts."
    )
    return _across(curve, line, end, key, slips, meet, [r, s], f"twice {r} {s} {end}")


def _h_odd(rng: Random) -> Draft:
    k, lead = rng.randint(1, 5), rng.randint(1, 5)
    move = rng.randint(-6, 6)
    cubic = {3: lead, 0: move}
    line = {1: lead * k * k, 0: move}
    key = Fraction(lead * k**4, 2)
    slips = [
        (0, "This adds the two parts with their signs. Both areas count as positive.", SPLIT),
        (key / 2, "This is one of the two parts.", SPLIT),
    ]
    one = "y = " + mathwrite.polynomial(cubic)
    two = "y = " + mathwrite.polynomial(line)
    return number(
        [ENCLOSED.format(one, two)],
        key,
        slips,
        work(
            rf"The graphs meet at \(x = -{k}\), \(0\) and \({k}\), and they change places at 0.",
            rf"2{_integral(0, k, mathwrite.polynomial(_minus(line, cubic)))} = "
            rf"2 \cdot {mathwrite.number(key / 2)} = {mathwrite.number(key)}",
        ),
        identity="odd",
    )


_T1 = {
    "easy": (_e_line, _e_corner, _e_corner),
    "medium": (_m_two, _m_dy, _m_split, _m_four),
    "hard": (_h_once, _h_twice, _h_odd),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T1[level]], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_PLACES = " Give a fraction or a decimal to three places."


def _area(first, second, low, high):
    """The area between two graphs from ``low`` to ``high``, split where they cross."""
    gap = lambda t: first(t) - second(t)  # noqa: E731
    cuts = [t for t, _ in sign_changes(gap, grid(low, high, 600))]
    ends = [low, *cuts, high]
    return sum(abs(mpmath.quad(gap, [a, b])) for a, b in zip(ends, ends[1:]))


def _meetings(first, second) -> list:
    gap = lambda t: first(t) - second(t)  # noqa: E731
    return [t for t, _ in sign_changes(gap, grid(-30, 30, 2400))]


def _graph(tex: str) -> tuple:
    """(variable, function) of a printed ``y = ...`` or ``x = ...``."""
    name, right = match(r"([xy]) = (.+)", tex).groups()
    other = "x" if name == "y" else "y"
    return other, function(right, other)


def _part(f, g, low, high, sign: int):
    """The area where ``sign`` times (g - f) is above 0."""
    gap = lambda t: max(sign * (g(t) - f(t)), 0)  # noqa: E731
    cuts = [t for t, _ in sign_changes(lambda t: g(t) - f(t), grid(low, high, 600))]
    return mpmath.quad(gap, [low, *cuts, high])


def _agreeing(q: Printed, truth) -> list[str]:
    return [
        identifier
        for identifier, content in q.options
        if abs(mathread.read_expr(formulas(content)[0])() - truth) < mpmath.mpf("1e-8")
    ]


def solve(q: Printed):
    last = plain_text([q.stem[-1]]).removesuffix(_PLACES)
    if found := re.fullmatch(
        r"What is the area of the region enclosed by the graphs of \\\(" + _TEX + r"\\\) and "
        r"\\\(" + _TEX + r"\\\)\?",
        last,
    ):
        (var, f), (other, g) = _graph(found[1]), _graph(found[2])
        if var != other:
            raise ValueError("two variables")
        meetings = _meetings(f, g)
        return Fraction(float(_area(f, g, meetings[0], meetings[-1]))).limit_denominator(1000)
    if found := re.fullmatch(
        r"What is the area between the graphs of \\\(" + _TEX + r"\\\) and \\\(" + _TEX + r"\\\) "
        r"for \\\(0 \\le x \\le (\d+)\\\)\?",
        last,
    ):
        (_, f), (_, g) = _graph(found[1]), _graph(found[2])
        return Fraction(float(_area(f, g, 0, int(found[3])))).limit_denominator(1000)
    if found := re.fullmatch(
        r"What is the area of the region in the first quadrant bounded by the graph of \\\("
        + _TEX
        + r"\\\), the line \\\(y = (\d+)\\\) and the \\\(y\\\)-axis\?",
        last,
    ):
        _, f = _graph(found[1])
        top = lambda t: mpmath.mpf(int(found[2]))  # noqa: E731
        end = _meetings(f, top)[-1]
        return Fraction(float(_area(f, top, 0, end))).limit_denominator(1000)
    given = match(
        r"Let \\\(f\(([xy])\) = " + _TEX + r"\\\) and \\\(g\([xy]\) = " + _TEX + r"\\\)\.",
        plain_text(q.stem[:1]),
    )
    var = given[1]
    f, g = function(given[2], var), function(given[3], var)
    if found := re.fullmatch(
        r"Which gives the total area between the graphs of \\\(f\\\) and \\\(g\\\) for "
        r"\\\(0 \\le x \\le (\d+)\\\)\?",
        last,
    ):
        return _agreeing(q, _area(f, g, 0, int(found[1])))
    if found := re.fullmatch(
        r"Which gives the area between the graphs over the part of \\\(\[0, (\d+)\]\\\) where "
        r"\\\(([fg])\\\) is above \\\(([fg])\\\)\?",
        last,
    ):
        return _agreeing(q, _part(f, g, 0, int(found[1]), 1 if found[2] == "g" else -1))
    found = match(
        r"Which gives the area under the graph of \\\(g\\\) less the area under the graph of "
        r"\\\(f\\\), for \\\(0 \\le x \\le (\d+)\\\)\?",
        last,
    )
    end = int(found[1])
    return _agreeing(q, mpmath.quad(g, [0, end]) - mpmath.quad(f, [0, end]))


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 60, "medium": 100, "hard": 120},
        # the crossed-twice and odd forms hold few questions
        count={"easy": 40, "medium": 40, "hard": 30},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------


def _exact(value) -> Fraction:
    return Fraction(float(value)).limit_denominator(100)


def _value_of(content) -> mpmath.mpf:
    return mathread.read_expr(formulas(content)[0])()


def _of_options(q, truth) -> str:
    (identifier,) = [
        identifier
        for identifier, content in q.options.items()
        if abs(_value_of(content) - truth) < mpmath.mpf("1e-8")
    ]
    return identifier


def _s01(q, found) -> Fraction:
    f = function(found[1])
    zero = lambda x: mpmath.mpf(0)  # noqa: E731
    meetings = _meetings(f, zero)
    return _exact(_area(f, zero, meetings[0], meetings[-1]))


def _drawn(q) -> tuple:
    """The two drawn graphs as functions, and where they cross."""
    graphs = []
    for name in ("f", "g"):
        points = drawn_curve(SKILL, q, name)

        def at(x, points=points):
            (x0, y0), (x1, y1) = next(
                pair for pair in zip(points, points[1:]) if pair[0][0] <= x <= pair[1][0]
            )
            return mpmath.mpf(y0) + (mpmath.mpf(x) - x0) * (y1 - y0) / (x1 - x0)

        graphs.append((at, points[0][0], points[-1][0]))
    low = max(g[1] for g in graphs) + 0.001
    high = min(g[2] for g in graphs) - 0.001
    first, second = graphs[0][0], graphs[1][0]
    cuts = [x for x, _ in sign_changes(lambda x: first(x) - second(x), grid(low, high, 800))]
    return first, second, cuts


def _drawn_area(q) -> Fraction:
    first, second, cuts = _drawn(q)
    total = 0
    for a, b in zip(cuts, cuts[1:]):
        points = [a + (b - a) * i / 400 for i in range(401)]
        heights = [abs(first(x) - second(x)) for x in points]
        total += (sum(heights) - (heights[0] + heights[-1]) / 2) * (b - a) / 400
    return Fraction(round(float(total), 1)).limit_denominator(10)


def _s02(q, found) -> str:
    return _of_options(q, mpmath.mpf(float(_drawn_area(q))))


def _s03(q, found) -> Fraction:
    return _drawn_area(q)


def _s04(q, found) -> str:
    _, f = _graph(found[1])
    _, g = _graph(found[2])
    meetings = _meetings(f, g)
    return _of_options(q, _area(f, g, meetings[0], meetings[-1]))


def _s07(q, found) -> int:
    f = function(found[1])
    a, b = int(found[2]), int(found[3])
    half = mpmath.quad(f, [a, b]) / 2
    h = mpmath.findroot(lambda h: mpmath.quad(f, [a, h]) - half, a + 1)
    return settled(h)


def _s08(q, found) -> Fraction:
    signed, total = int(found[1]), int(found[2])
    # above - below = signed and above + below = total
    below = mpmath.lu_solve([[1, -1], [1, 1]], [signed, total])[1]
    return _exact(below)


def _s09(q, found) -> Fraction:
    return _s01(q, found)


def _s10(q, found) -> Fraction:
    a, b = int(found[3]), int(found[4])
    top, bottom = (drawn_curve(SKILL, q, name) for name in ("f", "g"))

    def height(points, x):
        (x0, y0), (x1, y1) = next(p for p in zip(points, points[1:]) if p[0][0] <= x <= p[1][0])
        return y0 + (x - x0) * (y1 - y0) / (x1 - x0)

    steps = 2000
    width = (b - a) / steps
    middles = [a + (i + 0.5) * width for i in range(steps)]
    area = sum(abs(height(top, x) - height(bottom, x)) * width for x in middles)
    return Fraction(round(area, 2)).limit_denominator(100)


def _s11(q, found) -> str:
    truth = mpmath.quad(function(found[3]), [int(found[1]), int(found[2])])
    math = r"\\\(y = ((?:(?!\\\)).)*)\\\)"
    right = []
    for identifier, content in q.options.items():
        text = plain_text(content)
        curve, *rest = re.findall(math, text)
        f = function(curve)
        if "the \\(y\\)-axis" in text:
            level = function(rest[0])(0)
            end = mpmath.findroot(lambda x: f(x) - level, 1.5)
            area = mpmath.quad(lambda x: level - f(x), [0, end])
        elif "the line" in text:
            end = int(re.search(r"the line \\\(x = (\d+)\\\)", text)[1])
            area = mpmath.quad(f, [0, end])
        else:
            low, high = (mpmath.findroot(f, start) for start in (-3, 3))
            area = mpmath.quad(f, [low, high])
        if abs(area - truth) < mpmath.mpf("1e-7"):
            right.append(identifier)
    (identifier,) = right
    return identifier


def _s13(q, found) -> Fraction:
    curve, line = function(found[1]), function(found[2])
    meet = mpmath.findroot(lambda x: curve(x) - line(x), 0.7)
    end = mpmath.findroot(line, 1.5)
    return settled(mpmath.quad(curve, [0, meet]) + mpmath.quad(line, [meet, end]))


def _s15(q, found) -> str:
    curve, top = function(found[1]), int(found[2])

    def below(level):
        end = mpmath.sqrt(level)
        return mpmath.quad(lambda x: level - curve(x), [-end, end])

    half = below(top) / 2
    level = mpmath.findroot(lambda k: below(k) - half, top / 2)
    return _of_options(q, level)


def _s16(q, found) -> Fraction:
    curve, at = function(found[1]), int(found[2])
    slope = mpmath.diff(curve, at)
    cross = at - curve(at) / slope
    return settled(mpmath.quad(curve, [0, at]) - (at - cross) * curve(at) / 2)


CHECKS = {
    "s01": asked(
        r"What is the area of the region bounded by the graph of \(y = §\) and the \(x\)-axis?",
        check=_s01,
    ),
    "s02": asked(r"Which integral gives the area of the shaded region \(R\)?", check=_s02),
    "s03": asked(r"What is the area of the shaded region \(R\)?", check=_s03),
    "s04": asked(
        r"Which integral gives the area of the region enclosed by the graph of \(§\) and the line "
        r"\(§\)?",
        check=_s04,
    ),
    "s06": asked(
        r"What is the total area of the regions between the graph of \(y = §\) and the "
        r"\(x\)-axis for \(§ \le x \le §\)?",
        check=lambda q, found: _exact(
            _area(function(found[1]), lambda x: mpmath.mpf(0), int(found[2]), int(found[3]))
        ),
    ),
    "s07": asked(
        r"The line \(x = h\) cuts the region under the graph of \(y = §\), above the \(x\)-axis, "
        r"for \(§ \le x \le §\) into two parts of equal area. What is \(h\)?",
        check=_s07,
    ),
    "s08": asked(
        r"A continuous function \(f\) satisfies \(\int_{0}^{5} f(x)\,dx = §\) and "
        r"\(\int_{0}^{5} \left|f(x)\right|\,dx = §\). What is the total area between the graph of "
        r"\(f\) and the \(x\)-axis where the graph is below the axis?",
        check=_s08,
    ),
    "s09": asked(
        r"What is the total area of the regions enclosed by the graph of \(y = §\) and the "
        r"\(x\)-axis?",
        check=_s09,
    ),
    "s10": asked(
        r"The graphs of \(f\) and \(g\) are shown for \(§ \le x \le §\). What is the area of "
        r"the region between the two graphs from \(x = §\) to \(x = §\)?",
        check=_s10,
    ),
    "s11": asked(
        r"For which region is the area \(\int_{§}^{§} \left(§\right)\,dx\)?",
        check=_s11,
    ),
    "s13": asked(
        r"What is the area of the region in the first quadrant bounded by the graph of \(y = §\), "
        r"the line \(y = §\) and the \(x\)-axis? Give a fraction or a decimal to three places.",
        check=_s13,
    ),
    "s15": asked(
        r"The line \(y = k\) divides the region between the graphs of \(y = §\) and \(y = §\) "
        r"into two parts of equal area. What is \(k\)?",
        check=_s15,
    ),
    "s16": asked(
        r"The region \(R\) is bounded by the graph of \(y = §\), the line tangent to that "
        r"graph at \(x = §\), and the \(x\)-axis. What is the area of \(R\)?",
        check=_s16,
    ),
}
