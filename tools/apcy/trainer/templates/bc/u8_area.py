r"""Variants for Calculus BC, ``bc-u8-area``.

``t1`` mixes typed areas and choices of an integral. Easy: the area enclosed by a parabola and a
line; one of four regions cut out by a parabola, a line and the axes, in x. Medium: the area
between two parabolas; the area between x = y^2 and a line, taken in y; one of the four regions in
y. Hard: an area between graphs that cross inside the interval, or a region on both sides of one
cubic; one of four quantities of two graphs that cross.

Each choice form has four options that give four different quantities of the same two graphs,
asked equally often, so the options alone say nothing.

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
from apcy.trainer.templates.bc._shared import drawn, match, work
from apcy.trainer.templates.bc._u5_u8 import asked, drawn_curve
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, grid, sign_changes

SKILL = "bc-u8-area"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ORDER = "curves-swapped"
SPLIT = "no-split"
VARIABLE = "wrong-variable"
REGION = "wrong-region"

ENCLOSED = r"What is the area of the region enclosed by the graphs of \({}\) and \({}\)?"
ACROSS = r"What is the area between the graphs of \({}\) and \({}\) for \(0 \le x \le {}\)?"
PAIR = r"Let \(f({v}) = {f}\) and \(g({v}) = {g}\)."
WHICH = "Which integral gives the area of the region {}?"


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
        (_whole(line, r, s), "This is the area under the line. Subtract the parabola.", REGION),
        (_whole(curve, r, s), "This is the area under the parabola. Subtract one graph.", REGION),
        (Fraction(gap**2, 2), "The difference of the two graphs is a parabola, not a line.", None),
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
            rf"\text{{area}} = {mathwrite.number(key)}",
        ),
        identity=f"line {r} {s} {lead}",
        places=True,
    )


_REGIONS = (
    r"enclosed by the graphs of {f} and {g}",
    r"between the graph of {f} and the \({v}\)-axis for \(0 \le {t} \le {m}\)",
    r"between the graph of {g} and the \({v}\)-axis for \(0 \le {t} \le {m}\)",
    r"between the graphs of {f} and {g} for \({m} \le {t} \le {h}\)",
)


def _four_regions(rng: Random, var: str) -> Draft:
    """A parabola f = v^2 + q and a line g = mv + q: the four regions of the module note. The
    variable is t, and the axis beside which a region lies is the t-axis."""
    m, q = rng.randint(2, 7), rng.randint(0, 6)
    h = m + rng.randint(1, 3)
    curve = mathwrite.polynomial({2: 1, 0: q}, var)
    line = mathwrite.linear(m, q, var)
    under = mathwrite.polynomial({2: -1, 1: m}, var)
    over = mathwrite.polynomial({2: 1, 1: -m}, var)
    integrals = (
        _integral(0, m, under, var),
        rf"\int_{{0}}^{{{m}}} \left({curve}\right)\,d{var}",
        rf"\int_{{0}}^{{{m}}} \left({line}\right)\,d{var}",
        _integral(m, h, over, var),
    )
    told = (
        "The line is past the parabola between their crossings.",
        "The area between the parabola and the axis.",
        "The area between the line and the axis.",
        "Past the crossing the parabola is past the line.",
    )
    asked = rng.randrange(4)
    names = (r"\(f\)", r"\(g\)") if var == "x" else (r"\(x = f(y)\)", r"\(x = g(y)\)")
    region = _REGIONS[asked].format(
        f=names[0], g=names[1], v="x" if var == "x" else "y", t=var, m=m, h=h
    )
    stem = [PAIR.format(v=var, f=curve, g=line), WHICH.format(region)]
    rows = [(rf"\({integrals[asked]}\)", told[asked], None)]
    rows += [
        (
            rf"\({integrals[i]}\)",
            rf"This is another region: {told[i][0].lower()}{told[i][1:]}",
            REGION,
        )
        for i in range(4)
        if i != asked
    ]
    if len({mathread.read_expr(e)() for e in integrals}) != 4:
        raise Reject("two regions of one area")
    return four(
        stem,
        rows,
        work(told[asked], integrals[asked]),
        identity=f"regions {var} {m} {q} {h} {asked}",
    )


def _e_four(rng: Random) -> Draft:
    return _four_regions(rng, "x")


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
        (_whole(high, r, s), "This is the area under one graph. Subtract the other.", REGION),
        (_whole(low, r, s), "This is the area under one graph. Subtract the other.", REGION),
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
            rf"\text{{area}} = {mathwrite.number(key)}",
        ),
        identity=f"two {r} {s} {b} {c} {times}",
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
        (_whole(line, r, s), r"This is the area from the \(y\)-axis to the line.", REGION),
        (_whole(curve, r, s), r"This is the area from the \(y\)-axis to the parabola.", REGION),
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
            rf"\text{{area}} = {mathwrite.number(key)}",
        ),
        identity=f"dy {r} {s} {move}",
        places=True,
    )


def _m_four(rng: Random) -> Draft:
    return _four_regions(rng, "y")


# -- hard -------------------------------------------------------------------


def _h_split(rng: Random) -> Draft:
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
            rf"{mathwrite.number(first)} + {mathwrite.number(second)} = {mathwrite.number(key)}",
        ),
        identity=f"split {k} {b}",
        places=True,
    )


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
            rf"\text{{area}} = 2 \cdot {mathwrite.number(key / 2)} = {mathwrite.number(key)}",
        ),
        identity=f"odd {k} {lead}",
    )


def _h_four(rng: Random) -> Draft:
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
        identity=f"crossed {m} {q} {h} {asked}",
    )


_T1 = {
    "easy": (_e_line, _e_four),
    "medium": (_m_two, _m_dy, _m_four),
    "hard": (_h_split, _h_odd, _h_four),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn(_T1[level], rng, level)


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


def _quantity(f, g, asked: str):
    zero = lambda t: mpmath.mpf(0)  # noqa: E731
    if re.fullmatch(r"enclosed by the graphs of .+", asked):
        meetings = _meetings(f, g)
        return _area(f, g, meetings[0], meetings[-1])
    if found := re.fullmatch(
        r"between the graph of \\\((?:x = )?([fg])(?:\(y\))?\\\) and the \\\([xy]\\\)-axis for "
        r"\\\(0 \\le [xy] \\le (\d+)\\\)",
        asked,
    ):
        return _area(f if found[1] == "f" else g, zero, 0, int(found[2]))
    found = match(
        r"between the graphs of .+ for \\\((\d+) \\le [xy] \\le (\d+)\\\)",
        asked,
    )
    return _area(f, g, int(found[1]), int(found[2]))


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
    given = match(
        r"Let \\\(f\(([xy])\) = " + _TEX + r"\\\) and \\\(g\([xy]\) = " + _TEX + r"\\\)\.",
        plain_text(q.stem[:1]),
    )
    var = given[1]
    f, g = function(given[2], var), function(given[3], var)
    if found := re.fullmatch(r"Which integral gives the area of the region (.+)\?", last):
        return _agreeing(q, _quantity(f, g, found[1]))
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
    return int(mpmath.nint(h))


def _s08(q, found) -> Fraction:
    signed, total = int(found[1]), int(found[2])
    # above - below = signed and above + below = total
    below = mpmath.lu_solve([[1, -1], [1, 1]], [signed, total])[1]
    return _exact(below)


def _s09(q, found) -> Fraction:
    return _s01(q, found)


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
}
